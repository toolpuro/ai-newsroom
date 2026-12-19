import copy
import json
import os
import shutil
import subprocess
import tempfile
import unittest

from newsroom import contract, storyboard, tts
from newsroom.text import norm_words

HERE = os.path.dirname(__file__)
SAMPLE = os.path.join(HERE, "..", "examples", "sample-edition.json")


def sample():
    return contract.load(SAMPLE)


class ContractTests(unittest.TestCase):
    def test_sample_is_valid(self):
        contract.validate(sample())

    def test_anchor_must_exist(self):
        e = sample()
        e["scenes"][1]["items"][0]["anchor"] = "words nobody says"
        with self.assertRaises(contract.ContractError) as cm:
            contract.validate(e)
        self.assertIn("found 0", str(cm.exception))

    def test_anchor_must_be_unique(self):
        e = sample()
        e["scenes"][1]["items"][0]["anchor"] = "the"
        with self.assertRaises(contract.ContractError) as cm:
            contract.validate(e)
        self.assertIn("exactly once", str(cm.exception))

    def test_sources_must_be_https(self):
        e = sample()
        e["stories"][0]["sources"][0]["url"] = "http://example.com"
        with self.assertRaises(contract.ContractError):
            contract.validate(e)

    def test_metric_needs_known_story_and_source(self):
        e = sample()
        e["scenes"][2]["source"] = 5
        with self.assertRaises(contract.ContractError):
            contract.validate(e)

    def test_reports_every_problem_at_once(self):
        e = sample()
        e["title"] = "x" * 200
        e["scenes"][0]["type"] = "spinner"
        with self.assertRaises(contract.ContractError) as cm:
            contract.validate(e)
        self.assertGreaterEqual(len(cm.exception.problems), 2)


class TextTests(unittest.TestCase):
    def test_normalisation(self):
        self.assertEqual(norm_words("Open-weight, 82 million!"), ["open-weight", "82", "million"])
        self.assertEqual(norm_words("Café’s"), norm_words("cafe's"))


class TimingTests(unittest.TestCase):
    def test_estimate_is_monotonic(self):
        with tempfile.TemporaryDirectory() as d:
            timings, duration = tts.estimate("One, two. Three four!", os.path.join(d, "a.wav"))
        starts = [t["start"] for t in timings]
        self.assertEqual(starts, sorted(starts))
        self.assertLess(timings[-1]["end"], duration)
        self.assertGreater(timings[2]["start"] - timings[1]["end"], 0.3)  # sentence pause

    def test_align_interpolates_missing_words(self):
        tokens = [{"word": "Hello", "start": 0.0, "end": 0.4}, {"word": "world", "start": 1.0, "end": 1.4}]
        out = tts._align(["Hello", "big", "world"], tokens)
        self.assertTrue(out[1]["interpolated"])
        self.assertTrue(out[0]["end"] <= out[1]["start"] < out[2]["start"])


class StoryboardTests(unittest.TestCase):
    def setUp(self):
        self.e = contract.validate(sample())
        self.tmp = tempfile.mkdtemp()
        self.timings, self.duration = tts.estimate(contract.narration_text(self.e), os.path.join(self.tmp, "a.wav"))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_items_appear_in_spoken_order_inside_their_scene(self):
        sb = storyboard.build(self.e, self.timings, self.duration)
        for sc in sb["scenes"]:
            starts = [it["start"] for it in sc["items"]]
            self.assertEqual(starts, sorted(starts))
            for s in starts:
                self.assertTrue(sc["start"] <= s < sc["end"])
        self.assertEqual(sb["scenes"][0]["start"], 0.0)
        self.assertEqual(sb["scenes"][-1]["end"], self.duration)

    def test_scenes_out_of_order_fail(self):
        e = copy.deepcopy(self.e)
        e["scenes"][1], e["scenes"][2] = e["scenes"][2], e["scenes"][1]
        with self.assertRaises(storyboard.StoryboardError):
            storyboard.build(e, self.timings, self.duration)

    def test_captions_cover_every_word_once(self):
        caps = storyboard.captions(self.timings)
        self.assertEqual(sum(len(c["words"]) for c in caps), len(self.timings))


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg not installed")
class EndToEndTests(unittest.TestCase):
    def test_build_both_formats(self):
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run(["python3", "-m", "newsroom", "build", SAMPLE, "--out", d],
                               capture_output=True, text=True, cwd=os.path.join(HERE, ".."))
            self.assertEqual(r.returncode, 0, r.stderr)
            for fmt, size in (("landscape", "1920x1080"), ("portrait", "1080x1920")):
                path = os.path.join(d, f"sample-0001-{fmt}.mp4")
                probe = json.loads(subprocess.run(
                    ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration",
                     "-of", "json", path], capture_output=True, text=True, check=True).stdout)
                video = next(s for s in probe["streams"] if s["codec_type"] == "video")
                self.assertEqual(f"{video['width']}x{video['height']}", size)
                self.assertTrue(any(s["codec_type"] == "audio" for s in probe["streams"]))
                self.assertGreater(float(probe["format"]["duration"]), 30)


if __name__ == "__main__":
    unittest.main()
