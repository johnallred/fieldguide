"""A Model Context Protocol server that lets an agent search and read this guide.

    fieldguide mcp

Register it with an MCP client by command, for example
`claude mcp add fieldguide -- fieldguide mcp` from the repository root.

It speaks JSON-RPC 2.0 over stdio, newline-delimited, and implements the
subset of MCP a read-only guide needs: `server/discover`, `tools/list` and
`tools/call`, plus `initialize` for older clients. Four tools:

- `search_guide`  the retriever `fieldguide eval` scores, with the registry's
  metadata as filters: section role, tier, category, learning path, and
  whether working code backs the concept
- `get_page`      one page's Markdown, by concept id or docs path
- `list_concepts` the curriculum, filterable by category, tier and path
- `get_path`      one learning path, in order, with each step's summary

**Which protocol revisions.** A dual-era server, in the terms of the MCP
versioning page. The current revision, 2026-07-28, has no handshake: every
request carries its protocol version and the client's capabilities in
`_meta`, and the server answers each request on its own, so nothing here
depends on what an earlier request said. A request that names an unsupported
version gets `UnsupportedProtocolVersionError` (-32022) listing the versions
this server speaks, and one missing a required `_meta` field gets -32602, as
the revision requires.

A client of an earlier, handshake-based revision (up to 2025-11-25) opens
with `initialize` instead, and is served under that revision for the life of
the process. The spec allows a dual-era server to serve both on one stdio
process, and the request itself says which era it belongs to: modern
`_meta`, or not.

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

#: The per-request ("modern") revisions this server speaks, newest last.
MODERN_VERSIONS = ("2026-07-28",)
#: Handshake-based ("legacy") revisions, served after an `initialize`.
LEGACY_VERSIONS = ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25")
#: Everything, newest first, as `server/discover` and the version error list them.
SUPPORTED_VERSIONS = tuple(reversed(LEGACY_VERSIONS + MODERN_VERSIONS))

PROTOCOL_VERSION = "io.modelcontextprotocol/protocolVersion"
CLIENT_CAPABILITIES = "io.modelcontextprotocol/clientCapabilities"
SERVER_INFO = "io.modelcontextprotocol/serverInfo"

#: Error codes. -32022 is defined by the 2026-07-28 revision.
METHOD_NOT_FOUND, INVALID_PARAMS, UNSUPPORTED_VERSION = -32601, -32602, -32022

INSTRUCTIONS = (
    "A training manual for documentation engineering, developer education and "
    "KnowledgeOps. Every concept page has the same ten sections; search_guide's "
    "role filter picks one (the_golden_path for commands to run, further_reading "
    "for sources). Use list_concepts or get_path to see what exists, then get_page "
    "to read a whole page."
)

ROLES = ["introduction", "what_it_is", "overview", "how_this_applies_to_your_role",
         "the_golden_path", "reference", "building_it_for_real",
         "explaining_it_to_your_team", "putting_it_into_practice", "further_reading",
         "related"]


class ToolError(Exception):
    """A tool could not do what was asked; reported with `isError: true`."""


class UnknownTool(Exception):
    """A protocol error, not a tool error: the spec answers it with -32602."""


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
        raise UnknownTool(f"Unknown tool: {name}; expected one of "
                          f"{', '.join(t['name'] for t in self.tools)}")

    # ------------------------------------------------------------ dispatch

    def handle(self, request: dict[str, Any]) -> dict[str, Any] | None:
        """One JSON-RPC message in, one response out, or None for a notification.

        The request decides its own era. `initialize` is the legacy
        handshake; a request whose `_meta` names a protocol version is
        modern and is answered from that request alone; anything else is a
        legacy request on a process that has (or has not yet) shaken hands.
        """
        method, req_id = request.get("method"), request.get("id")
        if req_id is None:
            return None
        params = request.get("params") or {}
        meta = params.get("_meta") or {}

        if method == "initialize":
            return self._initialize(req_id, params)
        if PROTOCOL_VERSION in meta or method == "server/discover":
            return self._modern(req_id, method, params, meta)
        return self._legacy(req_id, method, params)

    @staticmethod
    def _error(req_id: Any, code: int, message: str, data: Any = None) -> dict[str, Any]:
        error = {"code": code, "message": message}
        if data is not None:
            error["data"] = data
        return {"jsonrpc": "2.0", "id": req_id, "error": error}

    def _initialize(self, req_id: Any, params: dict) -> dict[str, Any]:
        asked = params.get("protocolVersion")
        version = asked if asked in LEGACY_VERSIONS else LEGACY_VERSIONS[-1]
        return {"jsonrpc": "2.0", "id": req_id, "result": {
            "protocolVersion": version,
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "fieldguide", "version": _version()},
            "instructions": INSTRUCTIONS,
        }}

    def _tools_call(self, params: dict) -> dict[str, Any]:
        try:
            text = self.call_tool(params.get("name", ""), params.get("arguments") or {})
        except ToolError as exc:
            return {"content": [{"type": "text", "text": str(exc)}], "isError": True}
        return {"content": [{"type": "text", "text": text}], "isError": False}

    def _legacy(self, req_id: Any, method: str, params: dict) -> dict[str, Any]:
        def ok(result: Any) -> dict[str, Any]:
            return {"jsonrpc": "2.0", "id": req_id, "result": result}

        if method == "ping":
            return ok({})
        if method == "tools/list":
            return ok({"tools": self.tools})
        if method == "tools/call":
            try:
                return ok(self._tools_call(params))
            except UnknownTool as exc:
                return self._error(req_id, INVALID_PARAMS, str(exc))
        return self._error(req_id, METHOD_NOT_FOUND, f"method not found: {method}")

    def _modern(self, req_id: Any, method: str, params: dict, meta: dict) -> dict[str, Any]:
        """A 2026-07-28 request: validate its `_meta`, then answer it alone."""
        version = meta.get(PROTOCOL_VERSION)
        if version is None:
            return self._error(req_id, INVALID_PARAMS,
                               f"missing required _meta field {PROTOCOL_VERSION}")
        if version not in MODERN_VERSIONS:
            # Includes a legacy version sent the modern way: those revisions
            # are only served after `initialize`, which this request skipped.
            return self._error(req_id, UNSUPPORTED_VERSION, "Unsupported protocol version",
                               {"supported": list(SUPPORTED_VERSIONS), "requested": version})
        if CLIENT_CAPABILITIES not in meta:
            return self._error(req_id, INVALID_PARAMS,
                               f"missing required _meta field {CLIENT_CAPABILITIES}")

        def ok(result: dict[str, Any]) -> dict[str, Any]:
            result = {"resultType": "complete", **result,
                      "_meta": {SERVER_INFO: {"name": "fieldguide", "version": _version()}}}
            return {"jsonrpc": "2.0", "id": req_id, "result": result}

        if method == "server/discover":
            return ok({"supportedVersions": list(SUPPORTED_VERSIONS),
                       "capabilities": {"tools": {}},
                       "instructions": INSTRUCTIONS})
        if method == "tools/list":
            return ok({"tools": self.tools})
        if method == "tools/call":
            try:
                return ok(self._tools_call(params))
            except UnknownTool as exc:
                return self._error(req_id, INVALID_PARAMS, str(exc))
        return self._error(req_id, METHOD_NOT_FOUND, f"method not found: {method}")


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
