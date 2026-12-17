"""Score the guide's own retrievability against a fixed set of questions.

    fieldguide eval

`evals/golden.yaml` holds questions a practitioner might bring to this guide,
each with the page that should answer it, sometimes the section of the page
contract that should, and terms a grounded answer would have to contain. The
evaluation runs each question through the same retriever the MCP server uses
and reports:

- **hit@1, hit@3, hit@5**: the right page is among the top k chunks.
- **MRR**: mean reciprocal rank of the first chunk from the right page.
- **section@1**: for questions that name a section, the top chunk is that
  section of the right page.
- **grounded@1**: the top chunk contains every term the answer must cite. A
  floor on whether the retrieved text could support an answer at all.

The floors in `golden.yaml` were set from the first run, a little below what
it measured, so a change that makes the guide harder to search fails CI. They
are not targets: the `retrieval-evaluation` page warns that a golden set tuned
until it passes measures the tuning.

The questions were written before the evaluation first ran, and the expected
answers checked against the pages, not against the results.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .retrieve import Index

METRICS = ("hit@1", "hit@3", "hit@5", "mrr", "section@1", "grounded@1")


@dataclass(frozen=True)
class Case:
    question: str
    answer: str
    role: str | None = None
    terms: tuple[str, ...] = ()
    filters: dict = field(default_factory=dict)

    @property
    def source(self) -> str:
        """A bare concept id means its concept page."""
        return self.answer if self.answer.endswith(".md") else f"concepts/{self.answer}.md"


@dataclass
class Result:
    case: Case
    rank: int | None
    top: dict | None

    @property
    def section_ok(self) -> bool | None:
        if self.case.role is None:
            return None
        return bool(self.top and self.top["source"] == self.case.source
                    and self.top.get("role") == self.case.role)

    @property
    def grounded(self) -> bool | None:
        if not self.case.terms:
            return None
        text = (self.top or {}).get("text", "").lower()
        return all(term.lower() in text for term in self.case.terms)


def load(path: Path) -> tuple[list[Case], dict[str, float]]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    cases = [Case(question=c["question"], answer=c["answer"], role=c.get("role"),
                  terms=tuple(c.get("terms") or ()), filters=dict(c.get("filters") or {}))
             for c in raw.get("cases") or []]
    return cases, {k: float(v) for k, v in (raw.get("floors") or {}).items()}


def run(index: Index, cases: list[Case]) -> tuple[list[Result], dict[str, float]]:
    results = []
    for case in cases:
        hits = index.search(case.question, limit=5, **case.filters)
        rank = next((i for i, h in enumerate(hits, 1)
                     if h.record["source"] == case.source), None)
        results.append(Result(case, rank, hits[0].record if hits else None))

    def share(values):
        values = [v for v in values if v is not None]
        return sum(values) / len(values) if values else 0.0

    scores = {
        "hit@1": share(r.rank == 1 for r in results),
        "hit@3": share(r.rank is not None and r.rank <= 3 for r in results),
        "hit@5": share(r.rank is not None for r in results),
        "mrr": share(1 / r.rank if r.rank else 0.0 for r in results),
        "section@1": share(r.section_ok for r in results),
        "grounded@1": share(r.grounded for r in results),
    }
    return results, scores


def below_floor(scores: dict[str, float], floors: dict[str, float]) -> list[str]:
    return [f"{m} {scores[m]:.2f} < floor {f:.2f}" for m, f in floors.items()
            if scores.get(m, 0.0) + 1e-9 < f]


def render(results: list[Result], scores: dict[str, float], floors: dict[str, float]) -> str:
    lines = []
    for r in results:
        mark = "ok " if r.rank == 1 else ("~  " if r.rank else "MISS")
        got = r.top["source"] if r.top else "nothing"
        where = f"rank {r.rank}" if r.rank else f"top was {got}"
        lines.append(f"{mark} {r.case.question}\n     expected {r.case.source}, {where}")
    lines.append("")
    for metric in METRICS:
        floor = floors.get(metric)
        tail = f"   (floor {floor:.2f})" if floor is not None else ""
        lines.append(f"{metric:<11} {scores[metric]:.2f}{tail}")
    return "\n".join(lines)
