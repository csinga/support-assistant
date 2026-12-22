import json
from pathlib import Path
import unittest

import assistant as model


class TestAnalysis(unittest.TestCase):
    def setUp(self):
        self.sample = json.loads(Path(__file__).with_name('example.json').read_text(encoding="utf-8"))

    def test_evaluation(self):
        r=model.analyze(self.sample)
        self.assertEqual(r["correct"],r["total"])

    def test_unknown(self):
        desk=model.HelpDesk(self.sample)
        self.assertIsNone(desk.answer("", "fr")["article"])
        with self.assertRaises(ValueError):
            desk.answer("Hello","es")

    def test_ambiguous(self):
        self.sample["articles"][1]["questions"]=self.sample["articles"][0]["questions"]
        desk=model.HelpDesk(self.sample)
        self.assertIsNone(desk.answer("route history","en")["article"])


if __name__ == "__main__":
    unittest.main()
