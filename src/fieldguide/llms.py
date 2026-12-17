"""Write llms.txt into a built site: a map of the guide for language models.

The `llms-txt` page argues that a corpus should publish one, generated from
data it already holds so it cannot go stale. The file is built from
`concepts.yaml` and each page's own `summary`, and written next to the site it
describes by `fieldguide llms site` after the site generator has run.

This was a MkDocs hook (`hooks/llms.py`) until a test build under Zensical,
which does not run MkDocs hooks, produced a site with no llms.txt and no error.
As a step of its own it works after any generator that writes the site
directory.

Sections follow the current llms.txt proposal (v2.1): one line saying what the
guide is, a short orientation, then H2 sections of annotated links. Version 1
reserved `## Optional` for links a model could skip; v2.1 dropped that
convention, so the background pages sit under a heading that says what they
are.
"""

from __future__ import annotations

from pathlib import Path

import yaml

from .registry import REQUIRED_SECTIONS, load_registry


class _Loader(yaml.SafeLoader):
    """mkdocs.yml carries `!!python/name:` tags; this reader only needs strings."""


_Loader.add_multi_constructor("", lambda loader, suffix, node: None)


def site_config(path: Path) -> dict:
    """The few `mkdocs.yml` settings llms.txt needs, with MkDocs' defaults."""
    config = yaml.load(path.read_text(encoding="utf-8"), Loader=_Loader) or {}
    config.setdefault("docs_dir", "docs")
    config.setdefault("site_dir", "site")
    return config


def _summary(docs: Path, relative: str) -> str:
    text = (docs / relative).read_text(encoding="utf-8")
    if not text.startswith("---"):
        return ""
    front = yaml.safe_load(text.split("---", 2)[1]) or {}
    return " ".join(str(front.get("summary", "")).split())


def _item(base: str, docs: Path, relative: str, title: str) -> str:
    url = base + relative.removesuffix("index.md").removesuffix(".md")
    url = url if url.endswith("/") else url + "/"
    summary = _summary(docs, relative)
    return f"- [{title}]({url})" + (f": {summary}" if summary else "")


def build(config: dict, root: Path) -> str:
    """Render llms.txt for the site described by `config`, rooted at `root`."""
    docs = root / config["docs_dir"]
    base = config["site_url"]
    registry = load_registry(root / "concepts.yaml")
    count = len(REQUIRED_SECTIONS)
    words = {10: "ten", 7: "seven"}.get(count, str(count))

    lines = [
        f"# {config['site_name']}",
        "",
        f"> {' '.join(str(config.get('site_description') or '').split())}",
        "",
        f"Each concept page has the same {words} sections, including an overview, a "
        "golden path with commands to run and their output, the questions a real "
        "deployment raises, and checked further reading. Learning paths order the "
        "concepts for a role.",
        "",
        "## Start here",
        "",
        _item(base, docs, "index.md", "Start here"),
        _item(base, docs, "paths/index.md", "Learning paths"),
        _item(base, docs, "demonstrated.md", "Demonstrated"),
        _item(base, docs, "coverage.md", "Coverage"),
        "",
        "## Learning paths",
        "",
    ]
    lines += [_item(base, docs, f"paths/{p.id}.md", p.name) for p in registry.paths]
    for key, label in registry.categories.items():
        concepts = registry.in_category(key)
        if not concepts:
            continue
        lines += ["", f"## {label}", ""]
        lines += [_item(base, docs, f"concepts/{c.id}.md", c.name) for c in concepts]
    lines += [
        "",
        "## How this guide is built",
        "",
        _item(base, docs, "study-plan.md", "Everything in order"),
        _item(base, docs, "explanation/why-a-registry.md", "Why a registry"),
        _item(base, docs, "explanation/the-page-contract.md", "The page contract"),
        _item(base, docs, "explanation/provenance.md", "Provenance"),
        "",
        "## The guide as data",
        "",
        f"- [The whole guide, one file]({base}llms-full.txt): every published page as "
        "Markdown, in the order this file lists them. Written by `fieldguide pack`.",
        f"- [One record per section]({base}chunks.jsonl): JSON Lines, each section with "
        "its concept's category, tier, prerequisites, learning paths and demonstration "
        "extent, and its role in the page contract. Written by `fieldguide pack`.",
        "",
    ]
    return "\n".join(lines)


def write(root: Path, site: Path | None = None) -> Path:
    """Build llms.txt from `root/mkdocs.yml` and write it into the built site."""
    config = site_config(root / "mkdocs.yml")
    target = (site or root / config["site_dir"]) / "llms.txt"
    target.write_text(build(config, root), encoding="utf-8")
    return target
