"""In a list whose items are linked, every item that has a page is linked.

A reader of "a gate: [link checking], [prose linting], [code-sample
validation], metadata schemas, freshness dates" reasonably reads the unlinked
items as lesser. They were not: metadata schemas and freshness dates have
pages (the content model and freshness monitoring). The links came from a pass
that linked the first mention of each concept a review had flagged, so which
list items got one depended on review notes and word matching, not on the
list. A sweep on 2026-12-07 fixed the lists; this keeps them fixed.

The rule is narrow on purpose. It looks at inline lists of short items where
at least one item links to a concept page, and fails only for an unlinked item
whose wording is a concept's name or one of its aliases in `terms.yaml`. A
series of clauses is not a list of things, and an item that names nothing with
a page (`no_page` in `terms.yaml`) is allowed to stay plain.
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml

from fieldguide.fences import fence_spans, heredoc_body_lines
from fieldguide.registry import load_registry

ROOT = Path(__file__).resolve().parent.parent
CONCEPTS = ROOT / "docs" / "concepts"
LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
ITEM_MAX_WORDS = 5
SKIPPED_SECTIONS = ("Further reading", "Related")
ARTICLES = re.compile(r"^(the|a|an|every|your|its|any)\s+", re.IGNORECASE)


def _paragraphs(text: str):
    lines = text.split("\n")
    skip: set[int] = set()
    for span in fence_spans(lines, skip=heredoc_body_lines(lines)):
        skip.update(range(span.open_line - 1, span.close_line))
    start = lines.index("---", 1) + 1 if lines and lines[0] == "---" else 0
    para: list[str] = []
    first = None
    section = ""
    for i in range(start, len(lines)):
        line = lines[i]
        if line.startswith("## "):
            section = line[3:].strip()
        bad = (i in skip or line.startswith(("#", "|", "    ", "```")) or not line.strip()
               or section in SKIPPED_SECTIONS)
        starts_item = line.lstrip().startswith(("- ", "* ")) or re.match(r"^\d+\. ", line.lstrip())
        if bad or starts_item:
            if para:
                yield first, " ".join(para)
            para, first = [], None
            if bad:
                continue
        if first is None:
            first = i + 1
        para.append(line.strip())
    if para:
        yield first, " ".join(para)


def lists_in(sentence: str) -> list[list[str]]:
    """Inline lists of three or more items in one sentence.

    >>> lists_in("A gate: [link checking](link-checking.md), metadata schemas, freshness dates.")
    [['[link checking](link-checking.md)', 'metadata schemas', 'freshness dates']]
    """
    masked = LINK.sub(lambda m: "\x00" * len(m.group(0)), sentence)
    spans = [(m.start(), m.end()) for m in re.finditer(
        r"(?:[^,:;.()]+,\s+){1,}[^,:;.()]*?\b(?:and|or)\b\s+[^,:;.()]+", masked)]
    spans += [(m.start(1), m.end(1)) for m in re.finditer(
        r":\s+((?:[^,:;.()]+,\s+){2,}[^,:;.()]+)", masked)]
    found = []
    for a, b in spans:
        parts = re.split(r",\s+(?:and\s+|or\s+)?|\s+(?:and|or)\s+", sentence[a:b])
        parts = [p.strip() for p in parts if p.strip()]
        if len(parts) < 3:
            continue
        width = max(len(LINK.sub(r"\1", p).split()) for p in parts[1:])
        first = parts[0].split(": ")[-1]
        if not LINK.search(first):
            first = " ".join(first.split()[-width:])
        parts[0] = first
        if all(len(LINK.sub(r"\1", p).split()) <= ITEM_MAX_WORDS for p in parts):
            found.append(parts)
    return found


def _is_concept_link(item: str) -> bool:
    return any(not m.group(2).startswith("http") and m.group(2).split("#")[0].endswith(".md")
               for m in LINK.finditer(item))


def _terms() -> dict:
    return yaml.safe_load((ROOT / "terms.yaml").read_text(encoding="utf-8"))


def _names() -> dict[str, str]:
    """Every wording that names a concept, lowercased, mapped to its id."""
    registry = load_registry(ROOT / "concepts.yaml")
    names = {c.name.lower(): c.id for c in registry.concepts}
    for concept_id, aliases in _terms()["aliases"].items():
        for alias in aliases:
            names.setdefault(alias.lower(), concept_id)
    return names


def unlinked_concepts(text: str, page_id: str, names: dict[str, str]) -> list[str]:
    problems = []
    for line, para in _paragraphs(text):
        for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z\[*`\"(])", para):
            if "](" not in sentence:
                continue
            for items in lists_in(sentence):
                if not any(_is_concept_link(i) for i in items):
                    continue
                for item in items:
                    if LINK.search(item):
                        continue
                    key = ARTICLES.sub("", item.strip().strip("*`")).lower()
                    target = names.get(key)
                    problem = f"{page_id}.md:{line}: '{item}' -> {target}.md"
                    if target and target != page_id and problem not in problems:
                        problems.append(problem)
    return problems


def test_every_list_item_with_a_page_is_linked():
    names = _names()
    problems = []
    for page in sorted(CONCEPTS.glob("*.md")):
        problems += unlinked_concepts(page.read_text(encoding="utf-8"), page.stem, names)
    assert not problems, (
        "list items that name a concept but are not linked, beside items that are:\n  "
        + "\n  ".join(problems))


def test_the_rule_catches_the_case_that_prompted_it():
    page = ("# Docs-as-code\n\nAny rule a script can check becomes a gate: "
            "[link checking](link-checking.md), [prose linting](prose-linting.md), "
            "metadata schemas, freshness dates.\n")
    found = unlinked_concepts(page, "docs-as-code", _names())
    assert [f.split("'")[1] for f in found] == ["metadata schemas", "freshness dates"]


def test_a_series_of_clauses_or_an_item_with_no_page_passes():
    page = ("# X\n\nStandards live in tests, defaults and [guided workflows](guided-workflows.md).\n\n"
            "It moved, was split, was renamed or was [retired](content-retirement.md).\n")
    assert unlinked_concepts(page, "x", _names()) == []


def test_every_alias_names_a_real_concept():
    ids = {c.id for c in load_registry(ROOT / "concepts.yaml").concepts}
    assert set(_terms()["aliases"]) <= ids


def test_no_page_terms_really_have_no_page():
    """If a term on the no-page list gets a page or an alias, the list must change."""
    names = _names()
    clashes = [t for t in _terms()["no_page"] if t.lower() in names]
    assert not clashes, f"listed as having no page, but they name a concept: {clashes}"
