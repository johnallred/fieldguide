"""A Model Context Protocol server that lets an agent search and read this guide.

    fieldguide mcp

Register it with an MCP client by command, for example
`claude mcp add fieldguide -- fieldguide mcp` from the repository root.

It speaks JSON-RPC 2.0 over stdio, newline-delimited, and implements the
subset of MCP a read-only guide needs: `initialize`, `tools/list` and
`tools/call`. Four tools:

- `search_guide`  the retriever `fieldguide eval` scores, with the registry's
  metadata as filters: section role, tier, category, learning path, and
  whether working code backs the concept
- `get_page`      one page's Markdown, by concept id or docs path
- `list_concepts` the curriculum, filterable by category, tier and path
- `get_path`      one learning path, in order, with each step's summary

**Which protocol revisions.** This is a handshake-based ("legacy") server in
the terms of the MCP versioning page: it answers `initialize` and negotiates
one of the revisions up to 2025-11-25. The 2026-07-28 revision dropped the
handshake for per-request metadata and a mandatory `server/discover`. This
server answers `server/discover` with "method not found", which a dual-era
client takes as the sign of a legacy server and falls back to `initialize`;
a client that speaks only the 2026-07-28 revision cannot use it. Supporting
that revision too is a change to make once the clients that matter need it.

Standard library only, beyond this package, so it runs wherever `fieldguide`
is installed.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from .pack import chunk_guide, published_pages, split_front_matter
from .registry import TIERS, load_registry
from .retrieve import Index

#: Handshake-based revisions this server can speak, oldest first.
SUPPORTED_VERSIONS = ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25")

ROLES = ["introduction", "what_it_is", "overview", "how_this_applies_to_your_role",
         "the_golden_path", "reference", "building_it_for_real",
         "explaining_it_to_your_team", "putting_it_into_practice", "further_reading",
         "related"]


class ToolError(Exception):
    """A tool could not do what was asked; reported with `isError: true`."""


def tools(categories: list[str], paths: list[str]) -> list[dict[str, Any]]:
    return [
        {
            "name": "search_guide",
            "description": (
                "Keyword search over the guide's sections. Each result names its page, its "
                "heading trail and its address. Narrow with filters: role picks a section of "
                "the page contract ('the_golden_path' for commands to run, "
                "'explaining_it_to_your_team' for the argument to make, 'further_reading' "
                "for sources); tier, category and path narrow by curriculum; "
                "demonstrated='full' keeps only concepts with working code behind them."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "What to look for, in plain words"},
                    "role": {"type": "string", "enum": ROLES},
                    "tier": {"type": "string", "enum": list(TIERS)},
                    "category": {"type": "string", "enum": categories},
                    "path": {"type": "string", "enum": paths,
                             "description": "Only concepts on this learning path"},
                    "demonstrated": {"type": "string", "enum": ["full", "partial"]},
                    "limit": {"type": "integer", "default": 5, "minimum": 1, "maximum": 20},
                },
                "required": ["query"],
            },
        },
        {
            "name": "get_page",
            "description": "One page's Markdown, by concept id (for example 'rag') or docs path.",
            "inputSchema": {
                "type": "object",
                "properties": {"page": {"type": "string",
                                        "description": "e.g. 'chunking' or 'paths/first-week.md'"}},
                "required": ["page"],
            },
        },
        {
            "name": "list_concepts",
            "description": (
                "The curriculum: each concept's id, name, category, tier and one-line summary. "
                "Use it to see what the guide covers before searching."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "category": {"type": "string", "enum": categories},
                    "tier": {"type": "string", "enum": list(TIERS)},
                    "path": {"type": "string", "enum": paths},
                },
            },
        },
        {
            "name": "get_path",
            "description": "One learning path: who it is for, then its concepts in order.",
            "inputSchema": {
                "type": "object",
                "properties": {"path": {"type": "string", "enum": paths}},
                "required": ["path"],
            },
        },
    ]


class GuideServer:
    """Serves one checkout of the guide over MCP."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.registry = load_registry(root / "concepts.yaml")
        self.pages = {p.source: p for p in published_pages(root)}
        self.index = Index([c.to_record() for c in chunk_guide(root)])
        self.tools = tools(list(self.registry.categories),
                           [p.id for p in self.registry.paths])

    def _summary(self, source: str) -> str:
        page = self.pages.get(source)
        return " ".join(str(page.meta.get("summary") or "").split()) if page else ""

    def search_guide(self, query: str, limit: int = 5, **filters: Any) -> str:
        limit = max(1, min(int(limit), 20))
        hits = self.index.search(query, limit=limit, **filters)
        if not hits:
            return "No sections match. Try fewer filters or different words."
        blocks = []
        for hit in hits:
            r = hit.record
            blocks.append(f"## {r['breadcrumb']}\n{r['url']} ({r['source']})\n\n{r['text']}")
        return "\n\n---\n\n".join(blocks)

    def get_page(self, page: str) -> str:
        source = page if page.endswith(".md") else f"concepts/{page}.md"
        if source not in self.pages:
            raise ToolError(f"no published page {source!r}; list_concepts shows the concept ids")
        found = self.pages[source]
        return f"# {found.title}\n{found.url}\n\n{found.body}"

    def list_concepts(self, category: str | None = None, tier: str | None = None,
                      path: str | None = None) -> str:
        members = None
        if path:
            match = next((p for p in self.registry.paths if p.id == path), None)
            if match is None:
                raise ToolError(f"no learning path {path!r}")
            members = set(match.concepts)
        rows = []
        for key in self.registry.categories:
            if category and key != category:
                continue
            for c in self.registry.in_category(key):
                if (tier and c.tier != tier) or (members is not None and c.id not in members):
                    continue
                rows.append(f"- {c.id}: {c.name} [{key}, {c.tier}] {self._summary(c.page)}")
        return "\n".join(rows) if rows else "No concepts match those filters."

    def get_path(self, path: str) -> str:
        match = next((p for p in self.registry.paths if p.id == path), None)
        if match is None:
            raise ToolError(f"no learning path {path!r}")
        by_id = self.registry.by_id
        lines = [f"# {match.name}", f"For: {match.audience}", match.summary, ""]
        lines += [f"{i}. {cid}: {by_id[cid].name}. {self._summary(by_id[cid].page)}"
                  for i, cid in enumerate(match.concepts, 1) if cid in by_id]
        return "\n".join(lines)

    def call_tool(self, name: str, arguments: dict[str, Any]) -> str:
        if name == "search_guide":
            if not arguments.get("query"):
                raise ToolError("search_guide requires a 'query' argument")
            filters = {k: arguments[k] for k in ("role", "tier", "category", "path",
                                                 "demonstrated") if arguments.get(k)}
            return self.search_guide(arguments["query"], arguments.get("limit", 5), **filters)
        if name == "get_page":
            if not arguments.get("page"):
                raise ToolError("get_page requires a 'page' argument")
            return self.get_page(arguments["page"])
        if name == "list_concepts":
            return self.list_concepts(arguments.get("category"), arguments.get("tier"),
                                      arguments.get("path"))
        if name == "get_path":
            if not arguments.get("path"):
                raise ToolError("get_path requires a 'path' argument")
            return self.get_path(arguments["path"])
        raise ToolError(f"unknown tool {name!r}; expected one of "
                        f"{', '.join(t['name'] for t in self.tools)}")

    def handle(self, request: dict[str, Any]) -> dict[str, Any] | None:
        """One JSON-RPC message in, one response out, or None for a notification."""
        method, req_id = request.get("method"), request.get("id")
        if req_id is None:
            return None

        def ok(result: Any) -> dict[str, Any]:
            return {"jsonrpc": "2.0", "id": req_id, "result": result}

        if method == "initialize":
            asked = (request.get("params") or {}).get("protocolVersion")
            version = asked if asked in SUPPORTED_VERSIONS else SUPPORTED_VERSIONS[-1]
            return ok({"protocolVersion": version,
                       "capabilities": {"tools": {}},
                       "serverInfo": {"name": "fieldguide", "version": _version()}})
        if method == "ping":
            return ok({})
        if method == "tools/list":
            return ok({"tools": self.tools})
        if method == "tools/call":
            params = request.get("params") or {}
            try:
                text = self.call_tool(params.get("name", ""), params.get("arguments") or {})
            except ToolError as exc:
                return ok({"content": [{"type": "text", "text": str(exc)}], "isError": True})
            return ok({"content": [{"type": "text", "text": text}], "isError": False})
        return {"jsonrpc": "2.0", "id": req_id,
                "error": {"code": -32601, "message": f"method not found: {method}"}}


def _version() -> str:
    from . import __version__

    return __version__


def serve(server: GuideServer, stdin=sys.stdin, stdout=sys.stdout) -> None:
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            stdout.write(json.dumps({"jsonrpc": "2.0", "id": None,
                                     "error": {"code": -32700, "message": "parse error"}}) + "\n")
            stdout.flush()
            continue
        response = server.handle(request)
        if response is not None:
            stdout.write(json.dumps(response) + "\n")
            stdout.flush()
