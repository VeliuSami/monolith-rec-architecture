#!/usr/bin/env python3
from __future__ import annotations

import csv
import random
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "interactions.csv"


def main() -> None:
    random.seed(42)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    total = 120_000

    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "user_id", "item_id", "dwell_ms", "action"])
        for idx in range(total):
            user_id = random.randint(1, 8000)
            item_id = random.randint(1, 12000)
            dwell_ms = int(max(50, random.gauss(1800, 650)))
            if idx % 5000 == 0:
                dwell_ms = random.randint(7000, 12000)
            action = "like" if random.random() < 0.22 else "view"
            writer.writerow([f"2026-03-01T00:{idx % 60:02d}:{(idx * 7) % 60:02d}Z", user_id, item_id, dwell_ms, action])

    print(f"generated {total} records at {OUT}")


if __name__ == "__main__":
    main()
