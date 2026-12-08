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
class Speech:
    audio: np.ndarray
    words: list  # {"word", "start", "end"}, in seconds from the start of audio


def spoken_words(text: str) -> list:
    """The words of a line as written ("&" is one), without free-standing punctuation."""
    return [word for word in text.split() if not set(word) <= PUNCTUATION]


def _pipeline(voice: str) -> KPipeline:
    global _model
    if _model is None:
        _model = KModel(repo_id=REPO_ID).eval()
    lang = voice[0]  # "a" American, "b" British
    if lang not in _pipelines:
        _pipelines[lang] = KPipeline(lang_code=lang, model=_model, repo_id=REPO_ID)
    return _pipelines[lang]


def _speak(text: str, voice: str, speed: float) -> Speech:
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
    spoken = set(spoken_words(text))
    for word in text.split():
        first, last = position, position + len(word)
        position = last
        if word not in spoken:
            continue
        times = [(start, end) for a, b, start, end in spans if a < last and b > first]
        if not times:
            raise RuntimeError(f"No timing for {word!r} in: {text}")
        words.append({"word": word, "start": min(t[0] for t in times), "end": max(t[1] for t in times)})
    return Speech(np.concatenate(audio), words)


def _cut(speech: Speech, begin: float, finish: float, words: list) -> Speech:
    """Keep begin..finish seconds, drop the silence at both edges and move the word times with it."""
    audio = speech.audio[int(begin * SAMPLE_RATE):int(finish * SAMPLE_RATE)]
    loud = np.flatnonzero(np.abs(audio) > SILENCE_PEAK)
    if not len(loud):
        raise RuntimeError(f"Silent audio for: {' '.join(w['word'] for w in words)}")
    pad = int(EDGE_PAD_S * SAMPLE_RATE)
    head, tail = max(loud[0] - pad, 0), min(loud[-1] + pad, len(audio))
    shift = begin + head / SAMPLE_RATE
    length = (tail - head) / SAMPLE_RATE
    moved = [{"word": w["word"], "start": max(w["start"] - shift, 0.0), "end": min(w["end"] - shift, length)}
             for w in words]
    return Speech(audio[head:tail], moved)


def context(texts: list, index: int) -> tuple:
    """The first and last line that must be spoken together to speak texts[index] well."""
    first = last = index
    # Take earlier lines, then later ones, until there is enough text.
    while len(spoken_words(" ".join(texts[first:last + 1]))) < SHORT_LINE_WORDS:
        if first > 0:
            first -= 1
        elif last < len(texts) - 1:
            last += 1
        else:
            break
    return first, last


def speak_line(texts: list, index: int, voice: str, speed: float) -> Speech:
    """Speak texts[index]. A short line is spoken along with its neighbours and cut out."""
    first, last = context(texts, index)
    speech = _speak(" ".join(texts[first:last + 1]), voice, speed)

    skip = sum(len(spoken_words(t)) for t in texts[first:index])
    words = speech.words[skip:skip + len(spoken_words(texts[index]))]
    begin, finish = 0.0, len(speech.audio) / SAMPLE_RATE
    if skip:
        begin = (speech.words[skip - 1]["end"] + words[0]["start"]) / 2
    if skip + len(words) < len(speech.words):
        finish = (words[-1]["end"] + speech.words[skip + len(words)]["start"]) / 2
    return _cut(speech, begin, finish, words)


def join(parts: list, align: int = 1) -> Speech:
    """Put parts one after another with a short gap, keeping word times correct.

    Each part starts on a multiple of align samples. With one video frame of samples, a change to
    one line moves the later lines by whole frames, and their timing against the picture holds.
    """
    audio, words, position = [], [], 0
    for number, speech in enumerate(parts):
        if number:
            start = -(-(position + int(LINE_GAP_S * SAMPLE_RATE)) // align) * align
            audio.append(np.zeros(start - position, dtype=np.float32))
            position = start
        offset = position / SAMPLE_RATE
        words += [{**w, "start": w["start"] + offset, "end": w["end"] + offset} for w in speech.words]
        audio.append(speech.audio)
        position += len(speech.audio)
    return Speech(np.concatenate(audio), words)


def words_per_second(speech: Speech) -> float:
    return len(speech.words) / (len(speech.audio) / SAMPLE_RATE)


def speed_correction(whole: Speech, lines: int, target: float) -> float:
    """What to multiply the speed by so that these joined lines read at target words per second."""
    # The gaps between lines stay the same length at any speed, so scale only the speech.
    gaps = LINE_GAP_S * (lines - 1)
    return (len(whole.audio) / SAMPLE_RATE - gaps) / (len(whole.words) / target - gaps)
