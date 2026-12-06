#!/usr/bin/env python3
"""Compare two measurement/inspection CSV files: keys, row counts, numeric deltas."""

from __future__ import annotations

import argparse
import csv
import math
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple


def read_csv(path: Path) -> Tuple[List[str], List[Dict[str, str]]]:
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError(f"{path}: missing header row")
        fieldnames = list(reader.fieldnames)
        rows = [dict(row) for row in reader]
    return fieldnames, rows


def index_by_key(
    rows: List[Dict[str, str]], key: str
) -> Dict[str, Dict[str, str]]:
    out: Dict[str, Dict[str, str]] = {}
    for i, row in enumerate(rows):
        if key not in row:
            raise ValueError(f"key column {key!r} missing in row {i}")
        k = row[key]
        if k in out:
            raise ValueError(f"duplicate key {k!r} in column {key!r}")
        out[k] = row
    return out


def to_float(value: str) -> Optional[float]:
    s = value.strip()
    if s == "":
        return None
    try:
        return float(s)
    except ValueError:
        return None


def summarize_deltas(
    a: Dict[str, Dict[str, str]],
    b: Dict[str, Dict[str, str]],
    columns: Sequence[str],
) -> Dict[str, Dict[str, float]]:
    """For each column: min/max/mean of absolute deltas on shared keys with numeric values."""
    stats: Dict[str, Dict[str, float]] = {}
    shared = sorted(set(a) & set(b))
    for col in columns:
        abs_deltas: List[float] = []
        signed: List[float] = []
        for k in shared:
            va = to_float(a[k].get(col, ""))
            vb = to_float(b[k].get(col, ""))
            if va is None or vb is None:
                continue
            d = vb - va
            signed.append(d)
            abs_deltas.append(abs(d))
        if not abs_deltas:
            continue
        stats[col] = {
            "n": float(len(abs_deltas)),
            "min_abs": min(abs_deltas),
            "max_abs": max(abs_deltas),
            "mean_abs": sum(abs_deltas) / len(abs_deltas),
            "mean_signed": sum(signed) / len(signed),
        }
    return stats


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="measure-csv-tools",
        description="Compare two measurement CSV files (row counts, missing keys, numeric deltas).",
    )
    p.add_argument("file_a", type=Path, help="Baseline / first CSV")
    p.add_argument("file_b", type=Path, help="Second CSV")
    p.add_argument(
        "--key",
        default="part_id",
        help="Key column name (default: part_id)",
    )
    p.add_argument(
        "--columns",
        nargs="+",
        help="Numeric columns to delta (default: all shared non-key columns that parse as float)",
    )
    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        fields_a, rows_a = read_csv(args.file_a)
        fields_b, rows_b = read_csv(args.file_b)
        map_a = index_by_key(rows_a, args.key)
        map_b = index_by_key(rows_b, args.key)

        only_a = sorted(set(map_a) - set(map_b))
        only_b = sorted(set(map_b) - set(map_a))
        shared = sorted(set(map_a) & set(map_b))

        print(f"file_a: {args.file_a}  rows={len(rows_a)}  cols={len(fields_a)}")
        print(f"file_b: {args.file_b}  rows={len(rows_b)}  cols={len(fields_b)}")
        print(f"key: {args.key}")
        print(f"shared keys: {len(shared)}")
        print(f"only in a ({len(only_a)}): {', '.join(only_a) if only_a else '(none)'}")
        print(f"only in b ({len(only_b)}): {', '.join(only_b) if only_b else '(none)'}")

        if args.columns:
            columns = args.columns
        else:
            candidates = [
                c for c in fields_a if c in fields_b and c != args.key
            ]
            columns = []
            for c in candidates:
                # keep if at least one shared row has numeric values in both
                for k in shared:
                    if to_float(map_a[k].get(c, "")) is not None and to_float(
                        map_b[k].get(c, "")
                    ) is not None:
                        columns.append(c)
                        break

        stats = summarize_deltas(map_a, map_b, columns)
        print()
        print("numeric deltas (b - a), absolute summary on shared keys:")
        if not stats:
            print("  (no numeric columns compared)")
        else:
            for col, s in stats.items():
                print(
                    f"  {col}: n={int(s['n'])}  "
                    f"min_abs={s['min_abs']:.6g}  "
                    f"max_abs={s['max_abs']:.6g}  "
                    f"mean_abs={s['mean_abs']:.6g}  "
                    f"mean_signed={s['mean_signed']:.6g}"
                )
    except (OSError, ValueError, csv.Error) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
