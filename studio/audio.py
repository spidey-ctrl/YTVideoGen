"""Studio audio mixer: resamples Kokoro 24 kHz voice to 48 kHz stereo, renders
commercial-safe procedural score + synced Foley/SFX hits, and applies soft limiting.
All waveforms are synthesized locally via NumPy with zero external samples (CC0/original).
"""

from pathlib import Path

import numpy as np
import soundfile

OUT_RATE = 48000


def resample_2x_stereo(audio: np.ndarray, src_rate: int) -> np.ndarray:
    """Upsample mono/stereo voice smoothly to 48 kHz stereo via anti-aliased sinc filter."""
    mono = audio.mean(axis=1) if audio.ndim > 1 else np.asarray(audio, dtype=np.float32)
    if src_rate == OUT_RATE:
        out = mono
    elif src_rate == 24000:
        n = len(mono)
        # 33-tap Hamming-windowed half-band interpolation for odd samples
        k = np.arange(-16, 17, dtype=np.float64)
        sinc = np.sinc(k + 0.5) * np.hamming(len(k))
        sinc /= sinc.sum()
        padded = np.pad(mono.astype(np.float64), 16, mode="edge")
        odd = sum(padded[16 - i:16 - i + n] * w for i, w in enumerate(sinc, -16))
        out = np.empty(n * 2, dtype=np.float32)
        out[0::2] = mono
        out[1::2] = odd.astype(np.float32)
    else:
        n_out = int(round(len(mono) * OUT_RATE / src_rate))
        out = np.interp(np.linspace(0, len(mono) - 1, n_out), np.arange(len(mono)), mono).astype(np.float32)
    # Gentle 80 Hz DC/subsonic cleanup
    y = np.empty_like(out)
    prev_x = 0.0
    prev_y = 0.0
    rc = 0.990
    for i, x in enumerate(out):
        prev_y = rc * (prev_y + float(x) - prev_x)
        prev_x = float(x)
        y[i] = prev_y
    return np.column_stack([y, y])


def _lp(sig: np.ndarray, cutoff_hz: float) -> np.ndarray:
    """Fast 1-pole exponential lowpass smoothing."""
    rc = 1.0 / (2.0 * np.pi * max(20.0, cutoff_hz))
    dt = 1.0 / OUT_RATE
    a = dt / (rc + dt)
    out = np.empty_like(sig)
    acc = 0.0
    b = 1.0 - a
    for i, s in enumerate(sig):
        acc = a * float(s) + b * acc
        out[i] = acc
    return out


def _bp(noise: np.ndarray, lo_hz: float, hi_hz: float) -> np.ndarray:
    return _lp(noise, hi_hz) - _lp(noise, lo_hz)


def _sfx_wave(kind: str, dur: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = max(1, int(round(dur * OUT_RATE)))
    t = np.arange(n, dtype=np.float64) / OUT_RATE
    noise = rng.normal(0.0, 1.0, n)

    if kind == "hood_whoosh":
        env = np.sin(np.pi * np.clip(t / max(dur, 0.05), 0, 1)) ** 1.4
        body = _bp(noise, 180, 950) * env * 0.45 + _lp(noise, 240) * np.exp(-t * 8.0) * 0.35
        return np.column_stack([body, body * 0.94])

    if kind == "gas_hiss":
        env = np.sin(np.pi * t / max(dur, 0.1)) ** 0.7 * (0.7 + 0.3 * np.sin(2 * np.pi * 1.8 * t))
        hiss = _bp(noise, 1500, 4400) * env * 0.22
        return np.column_stack([hiss * 0.92, hiss * 1.08])

    if kind == "paper_slide":
        rustle = _bp(noise, 1200, 5200) * np.exp(-t * 14.0) * 0.28
        thock = np.sin(2 * np.pi * np.linspace(190, 85, n) * t) * np.exp(-t * 28.0) * 0.38
        w = rustle + thock
        return np.column_stack([w, w])

    if kind == "doubt_pluck":
        s1 = np.sin(2 * np.pi * 146.8 * t) * np.exp(-t * 10.0)
        t2 = np.maximum(0.0, t - 0.18)
        s2 = np.sin(2 * np.pi * 130.8 * t2) * np.exp(-t2 * 9.0) * (t >= 0.18)
        w = (s1 + s2) * 0.28
        return np.column_stack([w, w])

    if kind == "clock_tick":
        w = np.zeros(n, dtype=np.float64)
        step = 0.25
        idx = 0
        pos = 0.0
        while pos < dur - 0.04:
            k0 = int(pos * OUT_RATE)
            tk = np.arange(min(1800, n - k0), dtype=np.float64) / OUT_RATE
            f = 3400.0 if idx % 2 == 0 else 2850.0
            ping = (np.sin(2 * np.pi * f * tk) * 0.55 + np.sin(2 * np.pi * 920.0 * tk) * 0.45) * np.exp(-tk * 85.0)
            w[k0:k0 + len(tk)] += ping * 0.36
            idx += 1
            pos += step
        return np.column_stack([w, w])

    if kind == "water_sub":
        drone = np.sin(2 * np.pi * 65.4 * t) * np.sin(np.pi * t / max(dur, 0.1)) * 0.22
        rush = _lp(noise, 420) * np.sin(np.pi * t / max(dur, 0.1)) * 0.25
        w = drone + rush
        return np.column_stack([w, w * 0.95])

    if kind == "pickaxe_clink":
        w = np.zeros(n, dtype=np.float64)
        for offset in (0.10, max(0.25, dur - 0.35)):
            k0 = int(offset * OUT_RATE)
            if k0 >= n:
                continue
            tk = np.arange(min(int(0.45 * OUT_RATE), n - k0), dtype=np.float64) / OUT_RATE
            clang = (np.sin(2 * np.pi * 1840 * tk) * 0.5 + np.sin(2 * np.pi * 2960 * tk) * 0.35
                     + np.sin(2 * np.pi * 4320 * tk) * 0.2) * np.exp(-tk * 16.0)
            w[k0:k0 + len(tk)] += clang * 0.42
        return np.column_stack([w, w])

    if kind == "explosion_boom":
        crack = _bp(noise, 900, 6200) * np.exp(-t * 36.0) * 0.95
        freq = 32.0 + 95.0 * np.exp(-t * 11.0)
        phase = 2.0 * np.pi * np.cumsum(freq) / OUT_RATE
        sub = np.sin(phase) * np.exp(-t * 2.1) * 0.95
        rumble = _lp(noise, 340) * np.exp(-t * 1.45) * 0.88
        debris_hits = np.zeros(n, dtype=np.float64)
        for off, amp in ((0.18, 0.40), (0.34, 0.32), (0.58, 0.24), (0.88, 0.18)):
            k0 = int(off * OUT_RATE)
            if k0 < n:
                tk = np.arange(min(int(0.22 * OUT_RATE), n - k0), dtype=np.float64) / OUT_RATE
                clatter = _bp(rng.normal(0.0, 1.0, len(tk)), 350, 2200) * np.exp(-tk * 22.0) * amp
                debris_hits[k0:k0 + len(tk)] += clatter
        l_ch = np.tanh((crack + sub + rumble + debris_hits) * 1.15)
        r_ch = np.tanh((crack * 0.96 + sub + rumble * 1.04 + np.roll(debris_hits, 240)) * 1.15)
        return np.column_stack([l_ch, r_ch])

    if kind == "door_knock":
        w = np.zeros(n, dtype=np.float64)
        for off in (0.12, 0.32, 0.52):
            k0 = int(off * OUT_RATE)
            if k0 < n:
                tk = np.arange(min(int(0.14 * OUT_RATE), n - k0), dtype=np.float64) / OUT_RATE
                f = 185.0 * np.exp(-tk * 16.0) + 75.0
                thud = np.sin(2 * np.pi * np.cumsum(f) / OUT_RATE) * np.exp(-tk * 28.0)
                w[k0:k0 + len(tk)] += thud * 0.65
        return np.column_stack([w, w])

    if kind == "valve_vent":
        pop_f = 340.0 + 520.0 * (1.0 - np.exp(-t * 45.0))
        pop = np.sin(2 * np.pi * np.cumsum(pop_f) / OUT_RATE) * np.exp(-t * 32.0) * 0.45
        air = _bp(noise, 900, 3800) * np.sin(np.pi * np.clip(t / max(dur, 0.1), 0, 1)) ** 1.1 * 0.36
        w = pop + air
        return np.column_stack([w, w * 0.95])

    if kind == "hero_swell":
        env = np.sin(np.pi * np.clip(t / max(dur, 0.2), 0, 1)) ** 0.8
        chord = (np.sin(2 * np.pi * 293.66 * t) * 0.35 + np.sin(2 * np.pi * 440.0 * t) * 0.30
                 + np.sin(2 * np.pi * 587.33 * t) * 0.25) * env * 0.25
        return np.column_stack([chord, chord * 0.96])

    return np.zeros((n, 2), dtype=np.float64)


def _music_bed(n: int, voice_mono: np.ndarray, shot_times: dict, sound_cfg: dict) -> np.ndarray:
    t = np.arange(n, dtype=np.float64) / OUT_RATE
    # Smooth speech RMS envelope for clean ducking
    sq = np.minimum(1.0, voice_mono.astype(np.float64) ** 2 * 18.0)
    win = max(1, int(0.18 * OUT_RATE))
    env_speech = np.convolve(np.sqrt(sq), np.ones(win) / win, mode="same")
    duck = 1.0 - 0.56 * np.clip(env_speech, 0.0, 1.0)

    sections = sound_cfg.get("music_sections", [])
    pad_roots = np.full(n, 73.42, dtype=np.float64)   # D2 default
    pulse_rates = np.full(n, 2.0, dtype=np.float64)   # beats/s
    bright = np.full(n, 0.35, dtype=np.float64)
    for sec in sections:
        s_t = shot_times.get(sec.get("from_shot"), (0.0, 0.0))[0]
        e_t = shot_times.get(sec.get("to_shot"), (t[-1], t[-1]))[1]
        mask = (t >= s_t) & (t <= e_t + 0.05)
        pad_roots[mask] = float(sec.get("root_hz", 73.42))
        pulse_rates[mask] = float(sec.get("bpm", 120.0)) / 60.0
        bright[mask] = float(sec.get("brightness", 0.35))

    phase_root = 2.0 * np.pi * np.cumsum(pad_roots) / OUT_RATE
    phase_fifth = phase_root * 1.5
    phase_oct = phase_root * 2.0
    # Warm low string-pad fifths (filtered harmonics, zero harsh square edge)
    pad_l = (np.sin(phase_root) * 0.55 + np.sin(phase_fifth) * 0.35
             + np.sin(phase_oct) * bright * 0.25)
    pad_r = (np.sin(phase_root * 1.002) * 0.55 + np.sin(phase_fifth * 0.998) * 0.35
             + np.sin(phase_oct) * bright * 0.25)

    # Gentle felt bass/marimba pulse following rhythm
    beat_phase = np.cumsum(pulse_rates) / OUT_RATE
    beat_frac = beat_phase % 1.0
    pulse_env = np.exp(-beat_frac * 9.5) * np.clip(beat_frac / 0.015, 0.0, 1.0)
    pulse = np.sin(phase_oct) * pulse_env * (0.25 + 0.35 * bright)

    bed = np.column_stack([(pad_l + pulse) * duck, (pad_r + pulse) * duck])
    fade_n = min(n // 10, int(0.45 * OUT_RATE))
    if fade_n > 0:
        bed[:fade_n] *= np.linspace(0.0, 1.0, fade_n)[:, None]
        bed[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)[:, None]
    return bed * float(sound_cfg.get("music_level", 0.14))


def mix(voice_wav: Path, shot_spans: list, sound_cfg: dict, out_wav: Path) -> Path:
    """Render mixed 48 kHz stereo track (voice + ducked music + timed SFX hits)."""
    raw, src_rate = soundfile.read(voice_wav, dtype="float32")
    voice_st = resample_2x_stereo(raw, src_rate)
    total_len = float(sound_cfg.get("length_s", 0.0))
    n = max(len(voice_st), int(round(total_len * OUT_RATE)))
    if len(voice_st) < n:
        voice_st = np.pad(voice_st, ((0, n - len(voice_st)), (0, 0)))

    shot_times = {sid: (s0, s1) for sid, s0, s1 in shot_spans}
    music = _music_bed(n, voice_st[:, 0], shot_times, sound_cfg)
    sfx = np.zeros((n, 2), dtype=np.float64)

    for idx, cue in enumerate(sound_cfg.get("cues", [])):
        sid = cue.get("shot")
        if sid not in shot_times:
            continue
        t0, t1 = shot_times[sid]
        start_s = t0 + float(cue.get("offset", 0.0))
        dur = float(cue.get("duration", max(0.3, t1 - t0)))
        gain = float(cue.get("gain", 0.55))
        wave = _sfx_wave(cue["kind"], dur, seed=1916 + idx)
        k0 = max(0, int(round(start_s * OUT_RATE)))
        k1 = min(n, k0 + len(wave))
        if k1 > k0:
            sfx[k0:k1] += wave[:k1 - k0] * gain

    combined = voice_st.astype(np.float64) * 0.94 + music + sfx
    # Soft saturation ceiling (prevents hard digital clip on loud explosion + voice)
    peak = float(np.abs(combined).max())
    if peak > 0.92:
        combined = np.tanh(combined * (0.90 / peak) * 1.12) / np.tanh(1.12)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    soundfile.write(out_wav, combined.astype(np.float32), OUT_RATE, format="WAV", subtype="PCM_16")
    return out_wav
