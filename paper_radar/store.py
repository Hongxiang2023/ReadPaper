from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path


class Store:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(path)
        self.connection.execute(
            "CREATE TABLE IF NOT EXISTS seen "
            "(uid TEXT PRIMARY KEY, first_seen TEXT NOT NULL)"
        )
        self.connection.commit()

    def unseen(self, uids: list[str]) -> set[str]:
        if not uids:
            return set()
        found: set[str] = set()
        for offset in range(0, len(uids), 900):
            batch = uids[offset : offset + 900]
            marks = ",".join("?" for _ in batch)
            found.update(
                row[0]
                for row in self.connection.execute(
                    f"SELECT uid FROM seen WHERE uid IN ({marks})", batch
                )
            )
        return set(uids) - found

    def mark_seen(self, uids: list[str]) -> None:
        timestamp = datetime.now(timezone.utc).isoformat()
        self.connection.executemany(
            "INSERT OR IGNORE INTO seen(uid, first_seen) VALUES (?, ?)",
            ((uid, timestamp) for uid in uids),
        )
        self.connection.commit()

    def close(self) -> None:
        self.connection.close()

