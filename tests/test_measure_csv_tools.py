#!/usr/bin/env python3
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from measure_csv_tools import (
    index_by_key,
    main,
    read_csv,
    summarize_deltas,
    to_float,
)

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


class TestHelpers(unittest.TestCase):
    def test_to_float(self):
        self.assertEqual(to_float("1.5"), 1.5)
        self.assertIsNone(to_float(""))
        self.assertIsNone(to_float("abc"))

    def test_read_examples(self):
        fields, rows = read_csv(EXAMPLES / "baseline.csv")
        self.assertIn("part_id", fields)
        self.assertEqual(len(rows), 3)


class TestCompare(unittest.TestCase):
    def test_missing_keys_and_deltas(self):
        _, rows_a = read_csv(EXAMPLES / "baseline.csv")
        _, rows_b = read_csv(EXAMPLES / "recheck.csv")
        a = index_by_key(rows_a, "part_id")
        b = index_by_key(rows_b, "part_id")
        self.assertIn("part-003", set(a) - set(b))
        self.assertIn("part-004", set(b) - set(a))
        stats = summarize_deltas(a, b, ["length_mm", "diameter_mm"])
        self.assertEqual(int(stats["length_mm"]["n"]), 2)
        # |100.05-100|=0.05, |50.40-50.50|=0.10 -> mean_abs=0.075
        self.assertAlmostEqual(stats["length_mm"]["mean_abs"], 0.075)
        self.assertAlmostEqual(stats["length_mm"]["max_abs"], 0.10)

    def test_duplicate_key(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("part_id,v\npart-001,1\npart-001,2\n")
            path = Path(f.name)
        try:
            _, rows = read_csv(path)
            with self.assertRaises(ValueError):
                index_by_key(rows, "part_id")
        finally:
            path.unlink()


class TestCLI(unittest.TestCase):
    def test_cli_examples(self):
        rc = main(
            [
                str(EXAMPLES / "baseline.csv"),
                str(EXAMPLES / "recheck.csv"),
                "--key",
                "part_id",
                "--columns",
                "length_mm",
                "diameter_mm",
            ]
        )
        self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
