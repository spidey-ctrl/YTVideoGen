"""Speak script lines with Kokoro, locally, with a start and end time for every word."""

from dataclasses import dataclass

import numpy as np
from kokoro import KModel, KPipeline

SAMPLE_RATE = 24000
REPO_ID = "hexgrad/Kokoro-82M"
LINE_GAP_S = 0.12
SHORT_LINE_WORDS = 5  # Kokoro is weak on lines shorter than this
SILENCE_PEAK = 0.01
EDGE_PAD_S = 0.03
PUNCTUATION = set(".,!?;:\"'()[]-—–…“”‘’")

_model = None
_pipelines = {}


@dataclass
class Clip:
    audio: np.ndarray
    words: list  # {"word", "start", "end"}, in seconds from the start of audio


def spoken_words(text: str) -> list:
    """The words of a line as written, without free-standing punctuation."""
    return [word for word in text.split() if any(c.isalnum() for c in word)]


def _pipeline(voice: str) -> KPipeline:
    global _model
    if _model is None:
        _model = KModel(repo_id=REPO_ID).eval()
    lang = voice[0]  # "a" American, "b" British
    if lang not in _pipelines:
        _pipelines[lang] = KPipeline(lang_code=lang, model=_model, repo_id=REPO_ID)
    return _pipelines[lang]


def _speak(text: str, voice: str, speed: float) -> Clip:
    """Synthesise text and match Kokoro's token times to the written words."""
    audio, tokens, offset = [], [], 0.0
    for result in _pipeline(voice)(text, voice=voice, speed=speed):
        chunk = result.audio.numpy()
        for token in result.tokens:
            start = None if token.start_ts is None else token.start_ts + offset
            end = None if token.end_ts is None else token.end_ts + offset
            tokens.append((token.text, start, end))
        audio.append(chunk)
        offset += len(chunk) / SAMPLE_RATE

    joined = "".join(text.split())
    spans, cursor = [], 0
    for token_text, start, end in tokens:
        bare = "".join(token_text.split())
        at = joined.find(bare, cursor)
        if at < 0:
            raise RuntimeError(f"Kokoro changed the text near {token_text!r} in: {text}")
        cursor = at + len(bare)
        if start is not None and end is not None and not set(bare) <= PUNCTUATION:
            spans.append((at, cursor, start, end))

    words, position = [], 0
    for word in text.split():
        first, last = position, position + len(word)
        position = last
        if not any(c.isalnum() for c in word):
            continue
        times = [(start, end) for a, b, start, end in spans if a < last and b > first]
        if not times:
            raise RuntimeError(f"No timing for {word!r} in: {text}")
        words.append({"word": word, "start": min(t[0] for t in times), "end": max(t[1] for t in times)})
    return Clip(np.concatenate(audio), words)


def _cut(clip: Clip, begin: float, finish: float, words: list) -> Clip:
    """Keep begin..finish seconds, drop the silence at both edges and move the word times with it."""
    audio = clip.audio[int(begin * SAMPLE_RATE):int(finish * SAMPLE_RATE)]
    loud = np.flatnonzero(np.abs(audio) > SILENCE_PEAK)
    if not len(loud):
        raise RuntimeError(f"Silent audio for: {' '.join(w['word'] for w in words)}")
    pad = int(EDGE_PAD_S * SAMPLE_RATE)
    head, tail = max(loud[0] - pad, 0), min(loud[-1] + pad, len(audio))
    shift = begin + head / SAMPLE_RATE
    length = (tail - head) / SAMPLE_RATE
    moved = [{"word": w["word"], "start": max(w["start"] - shift, 0.0), "end": min(w["end"] - shift, length)}
             for w in words]
    return Clip(audio[head:tail], moved)


def speak_line(texts: list, index: int, voice: str, speed: float) -> Clip:
    """Speak texts[index]. A short line is spoken after (or before) its neighbour and cut out."""
    first = last = index
    if len(spoken_words(texts[index])) < SHORT_LINE_WORDS and len(texts) > 1:
        if index > 0:
            first = index - 1
        else:
            last = index + 1
    clip = _speak(" ".join(texts[first:last + 1]), voice, speed)

    skip = sum(len(spoken_words(t)) for t in texts[first:index])
    words = clip.words[skip:skip + len(spoken_words(texts[index]))]
    begin, finish = 0.0, len(clip.audio) / SAMPLE_RATE
    if skip:
        begin = (clip.words[skip - 1]["end"] + words[0]["start"]) / 2
    if skip + len(words) < len(clip.words):
        finish = (words[-1]["end"] + clip.words[skip + len(words)]["start"]) / 2
    return _cut(clip, begin, finish, words)


def join(clips: list) -> Clip:
    """Put clips one after another with a short gap, keeping word times correct."""
    gap = np.zeros(int(LINE_GAP_S * SAMPLE_RATE), dtype=np.float32)
    audio, words, offset = [], [], 0.0
    for number, clip in enumerate(clips):
        if number:
            audio.append(gap)
            offset += len(gap) / SAMPLE_RATE
        words += [{**w, "start": w["start"] + offset, "end": w["end"] + offset} for w in clip.words]
        audio.append(clip.audio)
        offset += len(clip.audio) / SAMPLE_RATE
    return Clip(np.concatenate(audio), words)


def words_per_second(clip: Clip) -> float:
    return len(clip.words) / (len(clip.audio) / SAMPLE_RATE)
