"""Use an existing recording. Keep the original file untouched."""
import json
import math
import subprocess
import wave
from pathlib import Path

from .text import words, norm


def align(text, duration, marks=None):
    tokens = words(text)
    if marks is None:
        weights = [len(t) + 5 for t in tokens]
        step = duration / sum(weights)
        result, pos = [], 0
        for token, weight in zip(tokens, weights):
            result.append(dict(word=token, start=pos * step, end=(pos + weight - .5) * step))
            pos += weight
        return result

    if not isinstance(marks, list) or len(marks) != len(tokens):
        raise ValueError(f"Expected {len(tokens)} word timestamps")
    previous = 0
    for i, (token, mark) in enumerate(zip(tokens, marks)):
        if not isinstance(mark, dict) or norm(str(mark.get("word", ""))) != norm(token):
            raise ValueError(f"Expected word {i + 1} to be {token}")
        a, b = mark.get("start"), mark.get("end")
        if not (all(type(v) in (float, int) and math.isfinite(v) for v in (a, b))
                and previous <= a < b <= duration + .001):
            raise ValueError(f"Invalid timestamps for word {i + 1}")
        previous = b
    return marks


def load(text, audio, timing_file, wav, output):
    source = Path(audio).resolve(strict=True)
    if source == Path(wav).resolve():
        raise ValueError("Choose an output directory separate from the recording")
    marks = None
    if timing_file:
        data = json.loads(Path(timing_file).read_text(encoding="utf-8"))
        marks = data.get("words") if isinstance(data, dict) else data
        if marks is None:
            raise ValueError("Missing words array")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-protocol_whitelist", "file",
                    "-i", str(source), "-vn", "-ac", "1", "-ar", "24000", "-c:a", "pcm_s16le", wav],
                   check=True)
    with wave.open(wav) as track:
        duration = track.getnframes() / track.getframerate()
    if duration < .1:
        raise ValueError("Recording too short")
    timings = align(text, duration, marks)
    mode = "recorded" if marks is not None else "recorded-estimate"
    if marks is None:
        print("Estimated word times from track length. Supply --timings for precise sync.")
    Path(output).write_text(json.dumps(dict(backend=mode, duration=duration, words=timings),
                                       indent=2), encoding="utf-8")
    return timings, duration
