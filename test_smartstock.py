import csv
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from shelf_model import classify
from smartstock import evaluate

ROOT = Path(__file__).resolve().parent


class SmartStockTests(unittest.TestCase):
    def test_sample_cases(self):
        with (ROOT / "sample.csv").open(newline="") as source:
            actual = [evaluate(row)[0] for row in csv.DictReader(source)]
        self.assertEqual(actual, [
            "physical count", "routine replenishment", "physical count",
            "no empty-shelf action", "verify data", "physical count", "verify data",
        ])

    def test_classifier_handles_novel_and_uncertain_notes(self):
        self.assertEqual(classify("shelf looks completely bare"), "empty")
        self.assertEqual(classify("some units are left"), "stock visible")
        for note in ("maybe empty", "shelf is not empty", "", "check later"):
            with self.subTest(note=note):
                self.assertIsNone(classify(note))

    def test_bad_quantity(self):
        for count in ("-1", "many", "3.5", ""):
            with self.subTest(count=count):
                record = {"product": "Milk", "shelf": "empty",
                          "recorded_count": count, "minimum": "8"}
                self.assertEqual(evaluate(record)[0], "verify data")

    def test_review_preserves_evidence_and_override(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "review.csv"
            cmd = [sys.executable, "smartstock.py", "sample.csv", "--review", str(output)]
            result = subprocess.run(cmd, cwd=ROOT, input="99\n2\n" + "\n" * 6,
                                    text=True, capture_output=True, check=True)
            self.assertIn("Choose a listed number", result.stdout)
            with output.open(newline="") as source:
                rows = list(csv.DictReader(source))
            self.assertEqual(len(rows), 7)
            self.assertEqual(rows[0]["recorded_count"], "12")
            self.assertEqual(rows[0]["recommendation"], "physical count")
            self.assertEqual(rows[0]["decision"], "stock found")
            original = output.read_bytes()
            retry = subprocess.run(cmd, cwd=ROOT, input="\n" * 7,
                                   text=True, capture_output=True)
            self.assertNotEqual(retry.returncode, 0)
            self.assertEqual(output.read_bytes(), original)

    def test_missing_headers(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "invalid.csv"
            source.write_text("product,shelf\nMilk,empty\n", encoding="utf-8")
            result = subprocess.run([sys.executable, "smartstock.py", str(source)],
                                    cwd=ROOT, text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("CSV needs the columns", result.stderr)
