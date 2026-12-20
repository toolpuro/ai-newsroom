import unittest
from pathlib import Path

from newsroom import contract, recording, storyboard


ROOT = Path(__file__).resolve().parents[1] / "examples"


def build(edition):
    return storyboard.build(edition, recording.align(contract.narration_text(edition), 12), 12)


class DemoTests(unittest.TestCase):
    def test_examples(self):
        for path in ROOT.glob("*.json"):
            with self.subTest(path=path):
                build(contract.validate(contract.load(path)))

    def test_misplaced_number(self):
        edition = contract.load(ROOT / "sample-edition.json")
        edition["scenes"][2]["metric"]["anchor"] = "Good morning"
        with self.assertRaisesRegex(storyboard.StoryboardError, "metric"):
            build(edition)

    def test_reversed_bullets(self):
        edition = contract.load(ROOT / "lesson.json")
        edition["scenes"][1]["items"].reverse()
        with self.assertRaisesRegex(storyboard.StoryboardError, "spoken order"):
            build(edition)

    def test_wrong_illustration(self):
        edition = contract.load(ROOT / "lesson.json")
        edition["scenes"][0]["illustration"] = "typo"
        with self.assertRaises(contract.ContractError):
            contract.validate(edition)

    def test_timing_input(self):
        marks = recording.align("One two", 2)
        self.assertEqual(recording.align("One two", 2, marks), marks)
        for bad in ([], marks[::-1], [marks[0], dict(marks[1], start=0)],
                    [marks[0], dict(marks[1], end=3)]):
            with self.assertRaises(ValueError):
                recording.align("One two", 2, bad)
