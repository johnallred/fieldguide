"""Search the packed guide: BM25 over its chunks, with the registry's metadata as filters.

One retriever, used by `fieldguide search`, `fieldguide eval` and the MCP
server, so the score the evaluation reports is the score of the code an agent
actually queries. A private copy of the ranking inside the evaluator would
measure something nobody ships.

**Lexical, on purpose.** No embeddings, no vector store, no reranker, no
network and no API key, so it runs in CI in well under a second. It is the
baseline the `retrieval-evaluation` page says to establish before adding an
embedding model: if keyword search cannot find an answer in this guide, the
page is usually badly structured or badly titled, and vectors would hide that
rather than fix it.

**Filters do the work vectors are often bought for.** Every chunk carries its
concept's tier, category, learning paths and demonstration extent, and its
section's role in the page contract, so "the golden path of a core concept"
or "only concepts with working code behind them" is a filter, not a hope.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

TOKEN = re.compile(r"[a-z0-9]+")

#: Words too common in this corpus to discriminate. Short on purpose: BM25's
#: inverse document frequency already discounts common words, and a long list
#: removes words that are sometimes the whole question ("how", "why").
STOPWORDS = frozenset(
    "a an and are as at be by can do does for from has have i in is it its of on "
    "or our should that the their this to we what when which with you your".split()
)

#: Fields that say what a chunk is about count more than its body text. The
#: title and breadcrumb are a few words chosen by the author; the body is
#: hundreds chosen by the topic.
FIELD_WEIGHTS = {"title": 3, "breadcrumb": 2, "summary": 2, "text": 1}

#: Filters a search accepts, and the record key each one tests.
FILTERS = ("kind", "role", "tier", "category", "concept", "diataxis", "demonstrated")


def stem(word: str) -> str:
    """A deliberately small stemmer: plurals and the commonest verb endings.

    >>> [stem(w) for w in ["links", "linking", "linked", "status", "class"]]
    ['link', 'link', 'link', 'status', 'class']
    """
    for suffix in ("ing", "ed"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            return word[: -len(suffix)]
    if word.endswith("s") and not word.endswith(("ss", "us", "is")) and len(word) > 3:
        return word[:-1]
    return word


def tokens(text: str) -> list[str]:
    return [stem(t) for t in TOKEN.findall(text.lower()) if t not in STOPWORDS]


@dataclass(frozen=True)
class Hit:
    score: float
    record: dict


class Index:
    """BM25 over chunk records, as produced by `fieldguide.pack`."""

    def __init__(self, records: list[dict], k1: float = 1.5, b: float = 0.75) -> None:
        self.records = records
        self.k1, self.b = k1, b
        self.terms: list[Counter] = []
        for record in records:
            counts: Counter = Counter()
            for name, weight in FIELD_WEIGHTS.items():
                for token in tokens(str(record.get(name) or "")):
                    counts[token] += weight
            self.terms.append(counts)
        self.lengths = [sum(c.values()) for c in self.terms]
        self.average = sum(self.lengths) / max(1, len(self.lengths))
        frequency: Counter = Counter()
        for counts in self.terms:
            frequency.update(counts.keys())
        total = len(records)
        self.idf = {t: math.log(1 + (total - n + 0.5) / (n + 0.5))
                    for t, n in frequency.items()}

    @staticmethod
    def matches(record: dict, filters: dict) -> bool:
        for key, wanted in filters.items():
            if wanted in (None, ""):
                continue
            if key == "path":
                if wanted not in (record.get("paths") or []):
                    return False
            elif key == "include_generated":
                if not wanted and record.get("generated"):
                    return False
            elif record.get(key) != wanted:
                return False
        return True

    def search(self, query: str, limit: int = 5, **filters) -> list[Hit]:
        """The best `limit` chunks for `query` that pass every filter given.

        Filters: any of `FILTERS` by exact value, `path` for a learning path
        id the concept is on, and `include_generated=False` to leave out
        generated pages (the path pages and the coverage tables).
        """
        wanted = tokens(query)
        hits = []
        for record, counts, length in zip(self.records, self.terms, self.lengths):
            if not self.matches(record, filters):
                continue
            score = 0.0
            for term in wanted:
                tf = counts.get(term)
                if not tf:
                    continue
                norm = tf + self.k1 * (1 - self.b + self.b * length / self.average)
                score += self.idf[term] * tf * (self.k1 + 1) / norm
            if score > 0:
                hits.append(Hit(score, record))
        hits.sort(key=lambda h: (-h.score, h.record["id"]))
        return hits[:limit]
