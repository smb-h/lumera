import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "work"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from ask import ask
from shore.extract import build_graph


class AskTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.facts = build_graph(ROOT / "data").facts()

    def test_october_bill_is_spoken_with_its_source(self):
        result = ask("What did we pay for electricity in October?", self.facts)
        self.assertIn("56238.89 USD", result["answer"])
        self.assertIn("IMG_4471.jpg", result["answer"])
        self.assertEqual(result["claims"][0]["status"], "read")

    def test_november_estimate_is_not_spoken_as_the_amount(self):
        result = ask("What did we pay for electricity in November?", self.facts)
        self.assertNotIn("54956", result["answer"])
        self.assertEqual(len(result["claims"]), 1)
        self.assertEqual(result["claims"][0]["status"], "estimated")
        self.assertEqual(result["claims"][0]["source_file"], "IMG_4502.jpg")

    def test_cover_rules_are_not_collapsed(self):
        result = ask("What is the glass cover rule?", self.facts)
        self.assertGreaterEqual(len(result["claims"]), 2)
        self.assertTrue(all(row["status"] == "contradicted" for row in result["claims"]))
        self.assertNotIn("2 weeks", result["answer"])

    def test_unknown_question_is_refused(self):
        result = ask("What is the can seam diameter?", self.facts)
        self.assertEqual(result["answer"], "I do not know.")
        self.assertEqual(result["claims"], [])
