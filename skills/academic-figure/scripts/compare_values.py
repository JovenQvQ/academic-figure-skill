#!/usr/bin/env python3
"""Compare two keyed CSVs from a plot before and after a style or label edit."""
import argparse
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
import sys


def read(path, keys, numeric, missing):
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        fields = next(reader, [])
        if not fields or any(not x.strip() for x in fields) or len(fields) != len(set(fields)):
            raise ValueError(f"{path}: empty or duplicate header")
        absent = (set(keys) | set(numeric)) - set(fields)
        if absent:
            raise ValueError(f"{path}: missing columns {sorted(absent)}")
        for values in reader:
            loc = f"{path}:{reader.line_num}"
            if len(values) != len(fields):
                raise ValueError(f"{loc}: expected {len(fields)} fields")
            row = dict(zip(fields, values))
            key = tuple(row[k] for k in keys)
            if any(not k.strip() or k == missing for k in key) or key in rows:
                raise ValueError(f"{loc}: empty or duplicate key {key}")
            for col in numeric:
                if row[col] == missing:
                    row[col] = None
                    continue
                try:
                    number = Decimal(row[col])
                except InvalidOperation as exc:
                    raise ValueError(f"{loc}: invalid number in {col}") from exc
                if not number.is_finite():
                    raise ValueError(f"{loc}: non-finite number in {col}")
                row[col] = number
            rows[key] = row
    if not rows:
        raise ValueError(f"{path}: no observations")
    return set(fields), rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--key", required=True, nargs="+", help="Unique textual ID columns")
    parser.add_argument("--numeric", required=True, nargs="+", help="Finite decimal columns")
    parser.add_argument("--missing", help="An explicit numeric missing-value token, e.g. NA")
    args = parser.parse_args()
    if set(args.key) & set(args.numeric):
        parser.error("use separate key and numeric columns")
    try:
        (fields, old), (other, new) = [read(p, args.key, args.numeric, args.missing)
                                       for p in (args.before, args.after)]
    except (OSError, ValueError, csv.Error) as exc:
        print(exc, file=sys.stderr)
        return 2
    if fields != other:
        print("Different columns:", sorted(fields ^ other), file=sys.stderr)
        return 1
    count = 0
    for key in sorted(old.keys() | new.keys()):
        if key not in old or key not in new:
            diff = "added" if key in new else "removed"
        elif old[key] != new[key]:
            diff = ", ".join(f"{f} {old[key][f]!r} -> {new[key][f]!r}"
                             for f in sorted(fields) if old[key][f] != new[key][f])
        else:
            continue
        if count < 10:
            print(key, diff, file=sys.stderr)
        count += 1
    print(f"{len(old)} baseline rows, {len(new)} candidate rows, {count} differences")
    return int(count > 0)


if __name__ == "__main__":
    sys.exit(main())
