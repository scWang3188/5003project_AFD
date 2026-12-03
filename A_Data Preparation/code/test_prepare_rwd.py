"""Verify the pairwise rules and the included real-world handoff."""

import csv
import tempfile
import unittest
from pathlib import Path

from prepare_rwd import DATASETS, pair_statistics, prepare

ROOT = Path(__file__).resolve().parent


def read_records(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


class RealWorldPreparationTests(unittest.TestCase):
    def test_pairwise_missing_and_direction(self):
        left = ["01", "01", "01", "", "02", "03"]
        right = ["a", "a", "b", "a", "", "c"]
        self.assertEqual(pair_statistics(left, right), (4, 1))
        self.assertEqual(pair_statistics(right, left), (4, 0))
        self.assertEqual(pair_statistics(["x", ""], ["", "y"]), (0, 0))

    def test_real_data_rebuild(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "prepared"
            prepare(ROOT / "data" / "raw", output, tuple(DATASETS))
            expected = ROOT / "data" / "prepared"
            for file in sorted(path for path in expected.rglob("*.csv") if path.is_file()):
                self.assertEqual(file.read_bytes(), (output / file.relative_to(expected)).read_bytes())

            candidates = read_records(output / "candidate_fds.csv")
            labels = {(r["table"], r["lhs"], r["rhs"]): int(r["label"]) for r in candidates}
            self.assertEqual(len(labels), len(candidates))
            self.assertTrue(all(r["is_exact_fd"] == "0" and int(r["n_complete_rows"]) > 0
                                for r in candidates))
            self.assertEqual(sum(labels.values()), 4)
            self.assertEqual(len(labels), 752)
            self.assertEqual(labels["claims.csv", "Status", "Disposition"], 1)
            self.assertEqual(labels["dblp10k.csv", "p2booktitlefull", "p2booktitle"], 1)
            self.assertEqual(labels["dblp10k.csv", "p2title", "p2type"], 0)
            self.assertNotIn(("claims.csv", "AirportCode", "AirportName"), labels)


if __name__ == "__main__":
    unittest.main()

