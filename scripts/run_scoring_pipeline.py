"""Run lead scoring pipeline over a CSV and write scored output."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.scoring import score_leads


def main() -> None:
    parser = argparse.ArgumentParser(description="Score synthetic leads and recommend actions.")
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/raw/leads.csv"),
        help="Input lead CSV path.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed/scored_leads.csv"),
        help="Output scored CSV path.",
    )
    args = parser.parse_args()

    with args.input.open("r", newline="", encoding="utf-8") as fp:
        rows = list(csv.DictReader(fp))

    scored = score_leads(rows)
    args.output.parent.mkdir(parents=True, exist_ok=True)

    output_rows = []
    for row in scored:
        serialized = dict(row)
        serialized["score_breakdown"] = json.dumps(row["score_breakdown"], sort_keys=True)
        serialized["weights_snapshot"] = json.dumps(row["weights_snapshot"], sort_keys=True)
        output_rows.append(serialized)

    with args.output.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(output_rows[0].keys()))
        writer.writeheader()
        writer.writerows(output_rows)

    segment_counts = dict(Counter(row["segment"] for row in scored))
    print(f"Scored {len(scored)} leads -> {args.output}")
    print(f"Segments: {segment_counts}")


if __name__ == "__main__":
    main()
