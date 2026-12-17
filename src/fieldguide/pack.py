"""Pack the guide for machines: one record per section, and the whole guide as one file.

    fieldguide pack site

Writes two files next to `llms.txt` in the built site:

- `chunks.jsonl`, one JSON record per heading-bounded section, for a search
  index or a vector store.
- `llms-full.txt`, every published page as plain Markdown in the order
  `llms.txt` lists them, for a model with a long context window.

`llms.txt` is the map; these are the territory. The `agent-ready-content` page
argues that three consumers need three files, and this guide published only
the map until 2026-12-16.

**Why the chunks carry more than the page's front matter.** The richest
metadata in this guide is not on the pages. It is in `concepts.yaml`: a
concept's category, tier, difficulty, prerequisites and the learning paths it
sits on, and in `demonstrations.yaml`: whether working code backs it. Every
concept page also has the same ten sections, so a section's heading says what
kind of answer it holds. A generic packer reads front matter and headings and
loses all of that; this one attaches it to every chunk, so a retriever can ask
for "the golden path of a core concept on the knowledge engineer's path"
rather than for whatever shares the most words with the question.

**What a chunk is.** A run of text under one `##` or `###` heading, with the
headings above it as its breadcrumb. Headings inside fenced code are content,
not structure (several pages show Markdown samples with headings in them), so
fence state is tracked with the same `fences` module the build gate uses. A
section longer than `MAX_TOKENS` is split at blank lines outside fences; a
single code block is never cut, because half a heredoc is a broken example.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .fences import fence_spans, heredoc_body_lines
from .llms import site_config
from .registry import REQUIRED_SECTIONS, Registry, load_registry

#: Roughly the size a retriever hands a model several of. Estimated as
#: characters / 4, which is close enough for English prose and Markdown.
MAX_TOKENS = 450

HEADING = re.compile(r"^(#{1,3})\s+(.+?)\s*#*\s*$")
HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)

#: Concept-page sections, by heading, as the short keys a filter uses.
SECTION_ROLES = {name: re.sub(r"[^a-z]+", "_", name.lower()).strip("_")
                 for name in REQUIRED_SECTIONS}


@dataclass(frozen=True)
class Page:
    """One published page: its location, front matter and body."""

    source: str
    url: str
    meta: dict
    body: str

    @property
    def title(self) -> str:
        return str(self.meta.get("title") or self.source)


@dataclass
class Chunk:
    """One heading-bounded section of one page, with everything a filter needs."""

    source: str
    url: str
    trail: tuple[str, ...]
    text: str
    ordinal: int
    meta: dict = field(default_factory=dict)

    @property
    def id(self) -> str:
        """Stable across rebuilds while the page path and headings stay the same."""
        key = "\x1f".join((self.source, *self.trail, str(self.ordinal)))
        return hashlib.sha256(key.encode()).hexdigest()[:16]

    @property
    def tokens(self) -> int:
        return max(1, len(self.text) // 4)

    def to_record(self) -> dict:
        return {"id": self.id, "source": self.source, "url": self.url,
                "breadcrumb": " > ".join(self.trail), **self.meta,
                "tokens": self.tokens, "text": self.text}


# --------------------------------------------------------------------- loading


def split_front_matter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    _, front, body = text.split("---", 2)
    return yaml.safe_load(front) or {}, body.lstrip("\n")


def published_pages(root: Path) -> list[Page]:
    """Every page the site publishes, in a stable order.

    The site excludes `docs/agents/` (`exclude_docs` in mkdocs.yml), and so
    does this: those pages instruct coding agents working on the repository,
    and a reader's search should never land on them.
    """
    config = site_config(root / "mkdocs.yml")
    docs = root / config["docs_dir"]
    excluded = [line.strip().rstrip("/") for line in
                str(config.get("exclude_docs") or "").splitlines() if line.strip()]
    base = config["site_url"]
    pages = []
    for path in sorted(docs.rglob("*.md")):
        source = path.relative_to(docs).as_posix()
        if any(source == e or source.startswith(e + "/") for e in excluded):
            continue
        meta, body = split_front_matter(path.read_text(encoding="utf-8"))
        url = base + source.removesuffix("index.md").removesuffix(".md")
        pages.append(Page(source, url if url.endswith("/") else url + "/", meta, body))
    return pages


# -------------------------------------------------------------------- chunking


def sections(body: str) -> list[tuple[tuple[str, ...], str]]:
    """Split a page body at `#`, `##` and `###` headings outside fenced code.

    Returns (heading trail, text) pairs. The `#` title opens the trail; text
    before the first `##` belongs to the title alone.

    >>> body = "# T\\n\\nintro\\n\\n## A\\n\\n```md\\n## not a heading\\n```\\n\\n### B\\n\\nb\\n"
    >>> [(t, len(x) > 0) for t, x in sections(body)]
    [(('T',), True), (('T', 'A'), True), (('T', 'A', 'B'), True)]
    """
    body = HTML_COMMENT.sub("", body)
    lines = body.splitlines()
    fenced: set[int] = set()
    for span in fence_spans(lines, heredoc_body_lines(lines)):
        fenced.update(range(span.open_line, span.close_line + 1))

    out: list[tuple[tuple[str, ...], list[str]]] = []
    trail: list[str] = []
    current: list[str] = []
    for number, line in enumerate(lines, 1):
        match = None if number in fenced else HEADING.match(line)
        if match:
            if current and any(l.strip() for l in current):
                out.append((tuple(trail), current))
            level, title = len(match.group(1)), match.group(2).strip()
            trail = trail[: level - 1] + [title]
            current = []
            continue
        current.append(line)
    if current and any(l.strip() for l in current):
        out.append((tuple(trail), current))
    return [(t, "\n".join(c).strip()) for t, c in out if t]


def split_oversized(text: str, max_tokens: int = MAX_TOKENS) -> list[str]:
    """Split at blank lines outside fences, keeping each code block whole.

    >>> parts = split_oversized("a " * 300 + "\\n\\n" + "b " * 300, max_tokens=200)
    >>> len(parts)
    2
    """
    if len(text) // 4 <= max_tokens:
        return [text]
    lines = text.splitlines()
    fenced: set[int] = set()
    for span in fence_spans(lines, heredoc_body_lines(lines)):
        fenced.update(range(span.open_line, span.close_line + 1))
    blocks, block = [], []
    for number, line in enumerate(lines, 1):
        if not line.strip() and number not in fenced:
            if block:
                blocks.append("\n".join(block))
            block = []
        else:
            block.append(line)
    if block:
        blocks.append("\n".join(block))

    parts, part = [], ""
    for block in blocks:
        joined = f"{part}\n\n{block}" if part else block
        if part and len(joined) // 4 > max_tokens:
            parts.append(part)
            part = block
        else:
            part = joined
    if part:
        parts.append(part)
    return parts


# ------------------------------------------------------------------- metadata


def concept_context(root: Path, registry: Registry) -> dict[str, dict]:
    """What the registry and the demonstration map know about each concept."""
    on_paths: dict[str, list[str]] = {}
    for path in registry.paths:
        for cid in path.concepts:
            on_paths.setdefault(cid, []).append(path.id)

    demos_file = root / "demonstrations.yaml"
    extent: dict[str, str] = {}
    if demos_file.exists():
        raw = yaml.safe_load(demos_file.read_text(encoding="utf-8")) or {}
        for entry in raw.get("demonstrates") or []:
            cid, level = entry.get("concept"), entry.get("extent")
            if extent.get(cid) != "full":
                extent[cid] = level

    return {c.id: {
        "concept": c.id,
        "category": c.category,
        "category_name": registry.categories.get(c.category, c.category),
        "tier": c.tier,
        "difficulty": c.difficulty,
        "prerequisites": list(c.prerequisites),
        "paths": on_paths.get(c.id, []),
        "demonstrated": extent.get(c.id),
    } for c in registry.concepts}


def page_kind(source: str) -> str:
    first = source.split("/")[0]
    return {"concepts": "concept", "paths": "path", "explanation": "about"}.get(
        first, "front" if "/" not in source else first)


def chunk_page(page: Page, concepts: dict[str, dict],
               max_tokens: int = MAX_TOKENS) -> list[Chunk]:
    kind = page_kind(page.source)
    cid = page.source.removeprefix("concepts/").removesuffix(".md") if kind == "concept" else None
    base = {
        "title": page.title,
        "summary": " ".join(str(page.meta.get("summary") or "").split()),
        "kind": kind,
        "diataxis": page.meta.get("diataxis"),
        "audience": page.meta.get("audience"),
        "tags": list(page.meta.get("tags") or []),
        "generated": bool(page.meta.get("generated")),
    }
    if cid and cid in concepts:
        base.update(concepts[cid])

    chunks: list[Chunk] = []
    for trail, text in sections(page.body):
        section = trail[1] if len(trail) > 1 else None
        role = SECTION_ROLES.get(section) if kind == "concept" else None
        meta = {**base, "section": section,
                "role": role or ("introduction" if section is None and kind == "concept" else None)}
        for ordinal, part in enumerate(split_oversized(text, max_tokens)):
            chunks.append(Chunk(page.source, page.url, trail, part, ordinal, meta))
    return chunks


def chunk_guide(root: Path, max_tokens: int = MAX_TOKENS) -> list[Chunk]:
    registry = load_registry(root / "concepts.yaml")
    concepts = concept_context(root, registry)
    chunks = []
    for page in published_pages(root):
        chunks += chunk_page(page, concepts, max_tokens)
    return chunks


# ------------------------------------------------------------------- outputs


def reading_order(root: Path, pages: list[Page]) -> list[Page]:
    """The order `llms.txt` lists pages in, then anything it does not list."""
    registry = load_registry(root / "concepts.yaml")
    wanted = ["index.md", "paths/index.md", "demonstrated.md", "coverage.md"]
    wanted += [f"paths/{p.id}.md" for p in registry.paths]
    for key in registry.categories:
        wanted += [c.page for c in registry.in_category(key)]
    wanted += ["study-plan.md", "explanation/why-a-registry.md",
               "explanation/the-page-contract.md", "explanation/provenance.md"]
    by_source = {p.source: p for p in pages}
    ordered = [by_source[s] for s in dict.fromkeys(wanted) if s in by_source]
    return ordered + [p for p in pages if p.source not in set(wanted)]


def llms_full(root: Path) -> str:
    config = site_config(root / "mkdocs.yml")
    pages = reading_order(root, published_pages(root))
    out = [f"# {config['site_name']}", "",
           f"> {' '.join(str(config.get('site_description') or '').split())}", "",
           f"Every published page of the guide, {len(pages)} in all, in the order "
           "llms.txt lists them. Each starts with a line giving its address.", ""]
    for page in pages:
        body = HTML_COMMENT.sub("", page.body).strip()
        out += ["", "---", "", f"Source: {page.url}", "", body, ""]
    return "\n".join(out)


def write(root: Path, site: Path) -> tuple[Path, Path, int]:
    """Write chunks.jsonl and llms-full.txt into the built site."""
    chunks = chunk_guide(root)
    jsonl = site / "chunks.jsonl"
    jsonl.write_text("".join(json.dumps(c.to_record(), ensure_ascii=False) + "\n"
                             for c in chunks), encoding="utf-8")
    full = site / "llms-full.txt"
    full.write_text(llms_full(root), encoding="utf-8")
    return jsonl, full, len(chunks)
