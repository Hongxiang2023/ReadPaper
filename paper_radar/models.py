from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Paper:
    uid: str
    doi: str
    title: str
    abstract: str
    authors: tuple[str, ...]
    journal: str
    published: str
    url: str
    score: float = 0
    matches: tuple[str, ...] = ()

