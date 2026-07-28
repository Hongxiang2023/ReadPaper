from __future__ import annotations

import re
from dataclasses import replace

from .models import Paper


def _contains(text: str, phrase: str) -> bool:
    pattern = r"(?<!\w)" + re.escape(phrase.casefold()) + r"(?!\w)"
    return re.search(pattern, text.casefold()) is not None


def rank(
    paper: Paper,
    topics: tuple[str, ...],
    exclude: tuple[str, ...] = (),
) -> Paper:
    title = paper.title.casefold()
    abstract = paper.abstract.casefold()
    if any(_contains(f"{title} {abstract}", phrase) for phrase in exclude):
        return replace(paper, score=-100)
    matches: list[str] = []
    score = 0.0
    for phrase in topics:
        title_hit = _contains(title, phrase)
        abstract_hit = _contains(abstract, phrase)
        if title_hit or abstract_hit:
            matches.append(phrase)
            score += (3 if title_hit else 0) + (1 if abstract_hit else 0)
    if len(matches) >= 2:
        score += min(3, len(matches) - 1)
    return replace(paper, score=score, matches=tuple(matches))

