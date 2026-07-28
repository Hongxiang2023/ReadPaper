from __future__ import annotations

import html
from datetime import date
from pathlib import Path

from .models import Paper


def render(papers: list[Paper], generated: date | None = None) -> str:
    day = generated or date.today()
    items = []
    for paper in papers:
        title = html.escape(paper.title)
        link = html.escape(paper.url, quote=True)
        authors = html.escape(", ".join(paper.authors[:8]) or "Authors unavailable")
        venue = html.escape(f"{paper.journal} · {paper.published or 'date unavailable'}")
        matches = html.escape(", ".join(paper.matches))
        abstract = html.escape(paper.abstract[:600])
        if len(paper.abstract) > 600:
            abstract += "…"
        items.append(
            f'<article><h2><a href="{link}">{title}</a></h2>'
            f'<p class="meta">{authors}<br>{venue}</p>'
            f'<p><strong>Matched:</strong> {matches} · score {paper.score:g}</p>'
            f"<p>{abstract or 'No abstract was supplied by the publisher.'}</p></article>"
        )
    body = "\n".join(items) or "<p>No new relevant papers today.</p>"
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Paper Radar — {day.isoformat()}</title>
<style>
body{{font:16px/1.55 system-ui,sans-serif;max-width:780px;margin:40px auto;padding:0 20px;color:#202124}}
h1{{font-size:28px}} h2{{font-size:20px;margin-bottom:4px}} a{{color:#1458a6}}
article{{border-top:1px solid #ddd;padding:18px 0}} .meta{{color:#666}}
</style></head><body><h1>Paper Radar</h1>
<p>{len(papers)} new relevant paper{"s" if len(papers) != 1 else ""} · {day.isoformat()}</p>
{body}</body></html>"""


def write_digest(output_dir: Path, content: str, generated: date | None = None) -> Path:
    day = generated or date.today()
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / f"{day.isoformat()}.html"
    destination.write_text(content)
    return destination

