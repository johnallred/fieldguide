"""Give each page's `summary` its three readers in the source, not in a hook.

Every page carries a one-line `summary` in its front matter. For most of this
guide's life a MkDocs hook (`hooks/summary.py`) gave it three readers at build
time: an italic standfirst under the title, which also put it in the search
index, and the page's meta description. The findability page tells that story.

Hooks are a MkDocs feature. Zensical, the successor the Material for MkDocs
team is building, does not run them, and a build there silently dropped both
the standfirst and the descriptions. So `fieldguide build` now writes both into
the page source, from the summary, and `fieldguide build --check` fails when
either has drifted. Any generator that reads front matter and Markdown gets the
same result, and a reader of the raw file sees what the site shows.
"""

from __future__ import annotations

import re

import yaml

#: Generated placeholder pages already say what they are.
PLACEHOLDER = "placeholder"

TITLE = re.compile(r"^# .+\n", re.M)


def _split(text: str) -> tuple[list[str], str] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end == -1:
        return None
    return text[4:end].split("\n"), text[end + 5 :]


def with_standfirst(text: str) -> str:
    """Return the page with its description and standfirst in place.

    Example:
        >>> page = "---\\ntitle: A\\nsummary: Short.\\n---\\n\\n# A\\n\\nBody.\\n"
        >>> print(with_standfirst(page))
        ---
        title: A
        summary: Short.
        description: Short.
        ---
        <BLANKLINE>
        # A
        <BLANKLINE>
        *Short.*
        <BLANKLINE>
        Body.
        <BLANKLINE>
        >>> with_standfirst(with_standfirst(page)) == with_standfirst(page)
        True
    """
    parts = _split(text)
    if parts is None:
        return text
    lines, body = parts
    meta = yaml.safe_load("\n".join(lines)) or {}
    summary = " ".join(str(meta.get("summary") or "").split())
    if not summary or meta.get("generated") or meta.get("diataxis") == PLACEHOLDER:
        return text

    # The description copies the summary's own YAML, quoting included, so the
    # two cannot parse to different strings.
    raw = next(line for line in lines if line.startswith("summary:"))
    wanted = "description:" + raw[len("summary:"):]
    lines = [line for line in lines if not line.startswith("description:")]
    at = next(i for i, line in enumerate(lines) if line.startswith("summary:"))
    lines.insert(at + 1, wanted)

    match = TITLE.search(body)
    if match:
        lead = f"\n*{summary}*\n"
        rest = body[match.end():]
        if not rest.startswith(lead):
            body = body[: match.end()] + lead + rest
    return "---\n" + "\n".join(lines) + "\n---\n" + body
