#!/usr/bin/env python3
"""
Distributed Data Pipeline Platform (compact demo)

Features:
- Candidate generation from interaction events
- Training example generation (positive/negative labels)
- Streaming-style anomaly detection
- Release safeguard decision with manifest output
"""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import mean, pstdev


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "interactions.csv"
OUTPUT_DIR = ROOT / "output"


@dataclass
class Event:
    ts: str
    user_id: int
    item_id: int
    dwell_ms: int
    action: str


def read_events(path: Path) -> list[Event]:
    events: list[Event] = []
    with path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            events.append(
                Event(
                    ts=row["timestamp"],
                    user_id=int(row["user_id"]),
                    item_id=int(row["item_id"]),
                    dwell_ms=int(row["dwell_ms"]),
                    action=row["action"],
                )
            )
    return events


def generate_candidates(events: list[Event]) -> list[dict]:
    user_item_score: dict[tuple[int, int], float] = defaultdict(float)
    for e in events:
        action_bonus = 1.5 if e.action == "like" else 1.0
        dwell_score = min(e.dwell_ms / 1000.0, 6.0)
        user_item_score[(e.user_id, e.item_id)] += dwell_score * action_bonus

    candidates = [
        {"user_id": u, "item_id": i, "score": round(score, 3)}
        for (u, i), score in user_item_score.items()
    ]
    candidates.sort(key=lambda c: (-c["score"], c["user_id"], c["item_id"]))
    return candidates


def generate_training_examples(events: list[Event]) -> list[dict]:
    examples: list[dict] = []
    for e in events:
        label = 1 if (e.action == "like" or e.dwell_ms >= 2500) else 0
        examples.append(
            {
                "timestamp": e.ts,
                "user_id": e.user_id,
                "item_id": e.item_id,
                "dwell_ms": e.dwell_ms,
                "action": e.action,
                "label": label,
            }
        )
    return examples


def detect_anomalies(events: list[Event]) -> dict:
    dwells = [e.dwell_ms for e in events]
    if not dwells:
        return {"anomaly_count": 0, "anomaly_rate": 0.0, "anomaly_threshold_ms": 0}

    avg = mean(dwells)
    sigma = pstdev(dwells) if len(dwells) > 1 else 0.0
    threshold = int(avg + 2.5 * sigma)
    anomalies = [d for d in dwells if d > threshold]

    return {
        "anomaly_count": len(anomalies),
        "anomaly_rate": round(len(anomalies) / len(dwells), 4),
        "anomaly_threshold_ms": threshold,
    }


def release_safeguard(stats: dict, event_count: int, candidate_count: int) -> dict:
    checks = {
        "enough_events": event_count >= 100_000,
        "anomaly_rate_safe": stats["anomaly_rate"] <= 0.02,
        "candidate_volume_ok": candidate_count >= int(event_count * 0.15),
    }
    return {"pass": all(checks.values()), "checks": checks}


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    events = read_events(DATA_PATH)
    candidates = generate_candidates(events)
    examples = generate_training_examples(events)
    anomaly_stats = detect_anomalies(events)
    safeguard = release_safeguard(anomaly_stats, len(events), len(candidates))

    write_csv(OUTPUT_DIR / "candidates.csv", candidates)
    write_csv(OUTPUT_DIR / "training_examples.csv", examples)

    manifest = {
        "event_count": len(events),
        "candidate_count": len(candidates),
        "training_example_count": len(examples),
        "anomaly_stats": anomaly_stats,
        "release_safeguard": safeguard,
    }
    (OUTPUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    status = "PASS" if safeguard["pass"] else "BLOCK"
    print(f"[pipeline] events={len(events)} candidates={len(candidates)} examples={len(examples)}")
    print(f"[pipeline] anomalies={anomaly_stats['anomaly_count']} rate={anomaly_stats['anomaly_rate']}")
    print(f"[pipeline] release_safeguard={status}")


if __name__ == "__main__":
    main()
