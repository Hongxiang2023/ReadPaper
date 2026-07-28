from __future__ import annotations

import argparse
import sys
from datetime import date

from .config import load_config
from .crossref import fetch_all
from .digest import render, write_digest
from .emailer import send
from .ranking import rank
from .store import Store


def run(
    config_path: str,
    include_seen: bool = False,
    dry_run: bool = False,
    require_email: bool = False,
) -> int:
    config = load_config(config_path)
    try:
        fetched = fetch_all(config)
    except Exception as error:
        print(f"Paper retrieval failed: {error}", file=sys.stderr)
        return 2
    ranked = [rank(paper, config.topics, config.exclude) for paper in fetched]
    relevant = [paper for paper in ranked if paper.score >= config.minimum_score]
    relevant.sort(key=lambda paper: (paper.score, paper.published), reverse=True)

    store = Store(config.database)
    try:
        if not include_seen:
            new_uids = store.unseen([paper.uid for paper in relevant])
            relevant = [paper for paper in relevant if paper.uid in new_uids]
        relevant = relevant[: config.max_results]
        content = render(relevant)
        if dry_run:
            print(f"Found {len(relevant)} new relevant papers")
            for paper in relevant:
                print(f"[{paper.score:g}] {paper.title} — {paper.url}")
            return 0
        path = write_digest(config.output_dir, content)
        emailed = send(
            f"Paper Radar — {date.today().isoformat()}",
            content,
            config.delivery_to,
        )
        if require_email and not emailed:
            print(
                "Email delivery is required but SMTP_HOST, DIGEST_FROM, or the "
                "recipient is not configured",
                file=sys.stderr,
            )
            return 3
        store.mark_seen([paper.uid for paper in relevant])
        print(f"Wrote {len(relevant)} papers to {path}")
        print("Email sent" if emailed else "Email skipped (SMTP variables are not configured)")
        return 0
    finally:
        store.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Find relevant new journal papers")
    parser.add_argument("--config", default="config.json")
    parser.add_argument("--include-seen", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--require-email",
        action="store_true",
        help="fail instead of silently skipping when email is not configured",
    )
    args = parser.parse_args()
    raise SystemExit(
        run(args.config, args.include_seen, args.dry_run, args.require_email)
    )
