from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Journal:
    name: str
    issn: str


@dataclass(frozen=True)
class Config:
    journals: tuple[Journal, ...]
    topics: tuple[str, ...]
    exclude: tuple[str, ...]
    minimum_score: float
    lookback_days: int
    max_results: int
    contact_email: str
    delivery_to: str
    output_dir: Path
    database: Path


def load_config(path: str | Path) -> Config:
    config_path = Path(path)
    raw: dict[str, Any] = json.loads(config_path.read_text())
    base = config_path.parent
    journals = tuple(
        Journal(name=item["name"].strip(), issn=item["issn"].strip())
        for item in raw["journals"]
    )
    if not journals:
        raise ValueError("At least one journal is required")
    topics = tuple(str(value).strip() for value in raw["topics"] if str(value).strip())
    if not topics:
        raise ValueError("At least one topic is required")
    return Config(
        journals=journals,
        topics=topics,
        exclude=tuple(str(value).strip() for value in raw.get("exclude", [])),
        minimum_score=float(raw.get("minimum_score", 2)),
        lookback_days=max(1, int(raw.get("lookback_days", 3))),
        max_results=max(1, int(raw.get("max_results", 30))),
        contact_email=str(raw.get("contact_email", "")).strip(),
        delivery_to=str(raw.get("delivery_to", "")).strip(),
        output_dir=base / raw.get("output_dir", "digests"),
        database=base / raw.get("database", "data/paper-radar.sqlite3"),
    )
