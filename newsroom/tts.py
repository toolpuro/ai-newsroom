"""Narration audio and word timings.

Backends
- "kokoro": local speech with the Apache-2.0 Kokoro-82M model (pip install -r requirements-tts.txt).
  No API key, no network after the first model download.
- "estimate": no speech. Writes silence and estimates word timings from reading speed. Lets you
  test the whole pipeline in seconds, anywhere.

Both return the same thing: a WAV file and one timing per narration word, in narration order.
"""
import json
import struct
import wave

from .text import norm, words

SAMPLE_RATE = 24000


def _write_wav(path, samples, rate=SAMPLE_RATE):
    """samples: iterable of floats in [-1, 1]."""
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s)) * 32767)) for s in samples))


def estimate(text, wav_path, wpm=160):
    """Timings at `wpm`, longer words take longer, pauses after punctuation. Audio is silence."""
    tokens = words(text)
    base = 60.0 / wpm
    mean_len = sum(len(t) for t in tokens) / max(1, len(tokens))
    timings, t, pos = [], 0.3, 0
    for tok in tokens:
        dur = base * (0.55 + 0.45 * len(tok) / mean_len)
        timings.append({"word": tok, "start": round(t, 3), "end": round(t + dur * 0.92, 3)})
        t += dur
        pos = text.find(tok, pos) + len(tok)
        nxt = text[pos:pos + 2]
        if nxt[:1] in ".!?":
            t += 0.35
        elif nxt[:1] in ",;:":
            t += 0.15
    total = t + 0.6
    with wave.open(wav_path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(b"\0\0" * int(total * SAMPLE_RATE))
    return timings, total


def _align(narration_words, timed_tokens):
    """Map timed TTS tokens onto narration words in order. Unmatched words are interpolated."""
    out = [None] * len(narration_words)
    j = 0
    for i, w in enumerate(narration_words):
        target = norm(w)
        for k in range(j, min(j + 6, len(timed_tokens))):
            if norm(timed_tokens[k]["word"]) == target:
                out[i] = {"word": w, "start": timed_tokens[k]["start"], "end": timed_tokens[k]["end"]}
                j = k + 1
                break
    known = [i for i, x in enumerate(out) if x]
    if not known:
        raise RuntimeError("TTS timings could not be aligned with the narration")
    for i, x in enumerate(out):
        if x:
            continue
        before = max((k for k in known if k < i), default=None)
        after = min((k for k in known if k > i), default=None)
        a = out[before]["end"] if before is not None else 0.0
        b = out[after]["start"] if after is not None else a + 0.4
        span = (b - a) / ((after or i + 1) - (before if before is not None else -1))
        start = a + span * (i - (before if before is not None else -1) - 1)
        out[i] = {"word": narration_words[i], "start": round(start, 3),
                  "end": round(start + span * 0.9, 3), "interpolated": True}
    return out


def kokoro(text, wav_path, voice="af_heart", lang_code="a", speed=1.0):
    """Speak `text` with Kokoro and return word timings. Requires requirements-tts.txt."""
    import numpy as np
    from kokoro import KPipeline

    pipe = KPipeline(lang_code=lang_code)
    chunks, timed, offset = [], [], 0.0
    for result in pipe(text, voice=voice, speed=speed):
        audio = np.asarray(result.audio, dtype=np.float32).reshape(-1)
        for tok in result.tokens or []:
            if tok.start_ts is None or tok.end_ts is None or not words(tok.text):
                continue
            timed.append({"word": tok.text, "start": round(offset + tok.start_ts, 3),
                          "end": round(offset + tok.end_ts, 3)})
        chunks.append(audio)
        offset += len(audio) / SAMPLE_RATE
    if not chunks:
        raise RuntimeError("Kokoro returned no audio")
    _write_wav(wav_path, np.concatenate(chunks).tolist())
    return _align(words(text), timed), offset


def synthesize(text, wav_path, words_path, backend="estimate", **kw):
    if backend == "estimate":
        timings, duration = estimate(text, wav_path, **kw)
    elif backend == "kokoro":
        timings, duration = kokoro(text, wav_path, **kw)
    else:
        raise ValueError(f"unknown TTS backend {backend!r}")
    with open(words_path, "w", encoding="utf-8") as fh:
        json.dump({"backend": backend, "duration": round(duration, 3), "words": timings}, fh, indent=1)
    return timings, duration
