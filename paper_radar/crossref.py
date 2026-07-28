from __future__ import annotations

import html
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from typing import Any

from .config import Config, Journal
from .models import Paper

API = "https://api.crossref.org/works"
TAG_RE = re.compile(r"<[^>]+>")


def _date(message: dict[str, Any]) -> str:
    for key in ("published-online", "published-print", "published", "issued", "created"):
        parts = message.get(key, {}).get("date-parts", [])
        if parts and parts[0]:
            values = list(parts[0]) + [1, 1]
            return f"{values[0]:04d}-{values[1]:02d}-{values[2]:02d}"
        if key == "created" and message.get(key, {}).get("date-time"):
            return message[key]["date-time"][:10]
    return ""


def _paper(item: dict[str, Any], fallback_journal: str) -> Paper:
    doi = str(item.get("DOI", "")).strip()
    title = " ".join(item.get("title", [])).strip() or "(untitled)"
    abstract = html.unescape(TAG_RE.sub(" ", str(item.get("abstract", ""))))
    abstract = " ".join(abstract.split())
    authors = tuple(
        " ".join(filter(None, (person.get("given", ""), person.get("family", ""))))
        for person in item.get("author", [])
    )
    journal = next(iter(item.get("container-title", [])), fallback_journal)
    url = str(item.get("URL", "")).strip() or (f"https://doi.org/{doi}" if doi else "")
    uid = doi.lower() or url or f"{journal}:{title.lower()}"
    return Paper(uid, doi, title, abstract, authors, journal, _date(item), url)


def fetch_journal(
    journal: Journal,
    since: datetime,
    contact_email: str = "",
    timeout: int = 30,
) -> list[Paper]:
    # Date precision is deliberate: the overlap plus the seen-paper store makes
    # the job resilient to scheduler delays and publisher indexing lag.
    created_since = since.astimezone(timezone.utc).date().isoformat()
    filters = f"issn:{journal.issn},from-created-date:{created_since}"
    params = {
        "filter": filters,
        "select": "DOI,title,abstract,author,container-title,published-online,published-print,published,issued,created,URL,type",
        "rows": "1000",
        "sort": "created",
        "order": "desc",
    }
    if contact_email:
        params["mailto"] = contact_email
    request = urllib.request.Request(
        f"{API}?{urllib.parse.urlencode(params)}",
        headers={"User-Agent": f"paper-radar/0.1 (mailto:{contact_email or 'unknown'})"},
    )
    payload = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                payload = json.load(response)
            break
        except urllib.error.HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504) or attempt == 3:
                raise
            retry_after = error.headers.get("Retry-After", "")
            delay = int(retry_after) if retry_after.isdigit() else 2**attempt
            time.sleep(min(delay, 30))
    assert payload is not None
    items = payload.get("message", {}).get("items", [])
    return [
        _paper(item, journal.name)
        for item in items
        if item.get("type") == "journal-article"
    ]


def fetch_all(config: Config, now: datetime | None = None) -> list[Paper]:
    current = now or datetime.now(timezone.utc)
    since = current - timedelta(days=config.lookback_days)
    papers: dict[str, Paper] = {}
    for journal in config.journals:
        for paper in fetch_journal(journal, since, config.contact_email):
            papers[paper.uid] = paper
    return list(papers.values())
