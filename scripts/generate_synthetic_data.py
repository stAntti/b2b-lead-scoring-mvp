"""Generate synthetic inbound/outbound lead data for MVP."""

from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path


def weighted_choice(rng: random.Random, values: list[str], weights: list[float]) -> str:
    return rng.choices(values, weights=weights, k=1)[0]


def generate_dataset(n_rows: int, seed: int) -> list[dict[str, object]]:
    rng = random.Random(seed)
    rows: list[dict[str, object]] = []

    for i in range(1, n_rows + 1):
        row = {
            "lead_id": f"LD-{i:05d}",
            "company_id": f"AC-{rng.randint(1, max(10, n_rows // 2)):04d}",
            "channel": weighted_choice(rng, ["inbound", "outbound"], [0.55, 0.45]),
            "icp_tier": weighted_choice(rng, ["A", "B", "C"], [0.35, 0.4, 0.25]),
            "company_size_band": weighted_choice(
                rng,
                ["SMB", "mid-market", "enterprise"],
                [0.4, 0.4, 0.2],
            ),
            "tech_stack_match": rng.random() < 0.5,
            "visited_pricing_page": rng.random() < 0.35,
            "requested_demo": rng.random() < 0.12,
            "content_downloads": rng.randint(0, 5),
            "email_clicks": rng.randint(0, 5),
            "last_30d_events": rng.randint(0, 8),
            "unsubscribed": rng.random() < 0.08,
        }
        rows.append(row)

    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic lead dataset CSV.")
    parser.add_argument("--rows", type=int, default=200, help="Number of synthetic leads.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/raw/leads.csv"),
        help="Output CSV path.",
    )
    args = parser.parse_args()

    dataset = generate_dataset(n_rows=args.rows, seed=args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)

    with args.output.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(dataset[0].keys()))
        writer.writeheader()
        writer.writerows(dataset)

    print(f"Wrote {len(dataset)} rows to {args.output}")


if __name__ == "__main__":
    main()
