"""Fetch new papers from arXiv (free) + PubMed (free).

arXiv: https://export.arxiv.org/api/query — Atom feed
PubMed: NCBI E-utilities (esearch + efetch)
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import feedparser
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

ARXIV = "https://export.arxiv.org/api/query"
USER_AGENT = "arxiv-digest/0.1 (research)"


@dataclass
class Paper:
    source: str            # "arxiv" | "pubmed"
    id: str
    title: str
    authors: list[str]
    abstract: str
    published: str         # ISO date
    url: str
    categories: list[str]


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def fetch_arxiv(*, query: str, max_results: int = 25) -> list[Paper]:
    params = {
        "search_query": query,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
        "max_results": max_results,
    }
    with httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=30.0) as c:
        r = c.get(ARXIV, params=params)
        r.raise_for_status()
        feed = feedparser.parse(r.text)

    out: list[Paper] = []
    for entry in feed.entries:
        out.append(Paper(
            source="arxiv",
            id=entry.id,
            title=entry.title.strip(),
            authors=[a.name for a in entry.get("authors", [])],
            abstract=entry.summary.strip(),
            published=entry.published,
            url=entry.id,
            categories=[t.term for t in entry.get("tags", [])],
        ))
    return out
