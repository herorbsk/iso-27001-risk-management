"""Build a prioritized risk register from a CSV of assessed risks."""

import argparse
import csv
import sys
from datetime import date
from pathlib import Path


FIELDS = (
    "id", "asset", "scenario", "owner", "treatment", "review_date",
    "likelihood", "impact", "residual_likelihood", "residual_impact",
)
TREATMENTS = {"modify", "retain", "avoid", "share"}


def score(likelihood, impact):
    values = (int(likelihood), int(impact))
    if any(value not in range(1, 6) for value in values):
        raise ValueError("likelihood and impact must be integers between 1 and 5")
    return values[0] * values[1]


def read_register(path):
    register = {}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not set(FIELDS).issubset(reader.fieldnames or ()):
            raise ValueError("input CSV is missing required risk register columns")
        for row in reader:
            try:
                record = {field: (row[field] or "").strip() for field in FIELDS}
                if not all(record.values()):
                    raise ValueError("every field is required")
                if record["id"] in register:
                    raise ValueError(f"duplicate risk ID {record['id']}")
                if record["treatment"] not in TREATMENTS:
                    raise ValueError("treatment must be modify, retain, avoid, or share")
                if date.fromisoformat(record["review_date"]).isoformat() != record["review_date"]:
                    raise ValueError("review_date must use YYYY-MM-DD")
                record["inherent_score"] = score(record["likelihood"], record["impact"])
                record["residual_score"] = score(
                    record["residual_likelihood"], record["residual_impact"]
                )
            except ValueError as error:
                raise ValueError(f"line {reader.line_num}: {error}") from error
            register[record["id"]] = record
    return sorted(register.values(), key=lambda row: (
        -row["residual_score"], -row["inherent_score"], row["id"]
    ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        register = read_register(args.input)
        with args.output.open("x", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=(*FIELDS, "inherent_score", "residual_score"))
            writer.writeheader()
            writer.writerows(register)
    except (OSError, ValueError, csv.Error) as error:
        print(f"Risk register failed: {error}", file=sys.stderr)
        return 1
    print(f"Wrote {len(register)} risks to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
