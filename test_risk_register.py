import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from risk_register import read_register, score


ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / "sample" / "risks.csv"


class RiskRegisterTests(unittest.TestCase):
    def test_score_boundaries(self):
        self.assertEqual(score("1", "1"), 1)
        self.assertEqual(score("5", "5"), 25)
        for invalid in ("0", "6", "2.5", "invalid"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                score(invalid, "3")

    def test_sample_scores_and_order(self):
        records = read_register(SAMPLE)
        self.assertEqual(
            [(r["id"], r["inherent_score"], r["residual_score"]) for r in records],
            [("R-001", 20, 10), ("R-002", 6, 6)],
        )

    def test_rejects_duplicate_id(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "duplicate.csv"
            original = SAMPLE.read_text(encoding="utf-8")
            source.write_text(original + original.splitlines()[1] + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate risk ID R-001"):
                read_register(source)

    def test_cli_writes_register_and_preserves_existing_output(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "register.csv"
            command = [sys.executable, str(ROOT / "risk_register.py"), str(SAMPLE), str(output)]
            subprocess.run(command, check=True, capture_output=True, text=True)
            with output.open(encoding="utf-8", newline="") as handle:
                records = list(csv.DictReader(handle))
            self.assertEqual(records[0]["owner"], "Infrastructure Lead")
            self.assertEqual(records[0]["residual_score"], "10")
            original = output.read_bytes()
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(output.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
