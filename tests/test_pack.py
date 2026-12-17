"""Packing, searching and evaluating the guide, and serving it over MCP.

The chunker and the retriever are tested against small inputs where the right
answer is obvious, and then against the real guide, because the failure that
matters is the real guide quietly becoming harder to search.
"""

from __future__ import annotations

import io
import json
from pathlib import Path

import pytest

from fieldguide.evaluate import Case, below_floor, load, run
from fieldguide.mcp_server import (
    LEGACY_VERSIONS,
    MODERN_VERSIONS,
    SUPPORTED_VERSIONS,
    GuideServer,
    serve,
)
from fieldguide.pack import (
    MAX_TOKENS,
    SECTION_ROLES,
    chunk_guide,
    llms_full,
    published_pages,
    sections,
    split_oversized,
    write,
)
from fieldguide.registry import REQUIRED_SECTIONS, load_registry
from fieldguide.retrieve import Index

REPO = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def chunks():
    return chunk_guide(REPO)


@pytest.fixture(scope="module")
def index(chunks):
    return Index([c.to_record() for c in chunks])


@pytest.fixture(scope="module")
def server():
    return GuideServer(REPO)


# ------------------------------------------------------------------ chunking


def test_a_heading_inside_a_fence_is_not_a_section():
    body = "# Page\n\n## Real\n\ntext\n\n````md\n## Not a section\n````\n\nmore\n"
    trails = [trail for trail, _ in sections(body)]
    assert trails == [("Page", "Real")]
    assert "## Not a section" in sections(body)[0][1]


def test_a_heading_inside_a_heredoc_inside_a_fence_is_not_a_section():
    body = ("# Page\n\n## Real\n\n```bash\ncat > a.md <<'EOF'\n```\n## Sample heading\n"
            "```\nEOF\n```\n\n## Next\n\nx\n")
    assert [t for t, _ in sections(body)] == [("Page", "Real"), ("Page", "Next")]


def test_html_comments_are_not_indexed():
    body = "# P\n\n## A\n\nkept <!-- a hidden note --> text\n"
    assert "hidden" not in sections(body)[0][1]


def test_an_oversized_section_splits_between_blocks_and_never_inside_code():
    code = "```bash\n" + "\n".join(f"echo {i}" for i in range(400)) + "\n```"
    text = "para one " * 200 + "\n\n" + code + "\n\n" + "para two " * 200
    parts = split_oversized(text, max_tokens=300)
    assert len(parts) == 3
    assert parts[1].startswith("```bash") and parts[1].endswith("```")


def test_every_published_concept_page_yields_every_contract_section(chunks):
    concepts = {c.id for c in load_registry(REPO / "concepts.yaml").concepts}
    roles = {}
    for c in chunks:
        if c.meta.get("concept") in concepts:
            roles.setdefault(c.meta["concept"], set()).add(c.meta["role"])
    missing = {cid: sorted(set(SECTION_ROLES.values()) - got)
               for cid, got in roles.items() if set(SECTION_ROLES.values()) - got}
    assert set(roles) == concepts
    assert not missing, missing


def test_chunks_carry_the_registry_metadata(chunks):
    rag = next(c for c in chunks if c.meta.get("concept") == "rag"
               and c.meta["role"] == "the_golden_path")
    record = rag.to_record()
    assert record["tier"] == "core"
    assert record["category"] and record["category_name"]
    assert "chunking" in record["prerequisites"]
    assert record["paths"], "rag sits on at least one learning path"
    assert record["demonstrated"] in ("full", "partial")
    assert record["breadcrumb"] == "RAG pipelines > The golden path"


def test_chunk_ids_are_unique_and_stable(chunks):
    ids = [c.id for c in chunks]
    assert len(ids) == len(set(ids))
    assert [c.id for c in chunk_guide(REPO)][:50] == ids[:50]


def test_excluded_docs_are_not_published():
    sources = {p.source for p in published_pages(REPO)}
    assert not any(s.startswith("agents/") for s in sources)
    assert "index.md" in sources and "concepts/rag.md" in sources


def test_only_a_single_code_block_may_exceed_the_size_limit(chunks):
    """A chunk over the limit is allowed only when it is one unbroken fence."""
    over = [c for c in chunks if c.tokens > MAX_TOKENS]
    for c in over:
        blocks = [b for b in c.text.split("\n\n") if b.strip()]
        assert len(blocks) == 1 or c.text.count("```") >= 2, (c.source, c.trail)


def test_pack_writes_both_files(tmp_path):
    jsonl, full, count = write(REPO, tmp_path)
    lines = jsonl.read_text(encoding="utf-8").splitlines()
    assert len(lines) == count > 1000
    first = json.loads(lines[0])
    assert {"id", "source", "url", "breadcrumb", "text", "kind", "role"} <= set(first)
    text = full.read_text(encoding="utf-8")
    assert text.startswith("# ")
    assert text.count("\nSource: https://") == len(published_pages(REPO))


def test_llms_full_follows_llms_txt_order():
    text = llms_full(REPO)
    start = text.index("Source: https://johnallred.github.io/fieldguide/\n")
    first_concept = text.index("/concepts/")
    assert start < first_concept


def test_section_roles_name_every_contract_section():
    assert set(SECTION_ROLES) == set(REQUIRED_SECTIONS)


# ----------------------------------------------------------------- retrieval


def test_bm25_prefers_the_chunk_about_the_query():
    records = [
        {"id": "a", "title": "Link checking", "breadcrumb": "Link checking", "summary": "",
         "text": "Find broken links in CI before readers do."},
        {"id": "b", "title": "Style", "breadcrumb": "Style", "summary": "",
         "text": "Voice and tone for the docs."},
    ]
    hits = Index(records).search("broken links")
    assert [h.record["id"] for h in hits] == ["a"]


def test_filters_narrow_by_role_tier_and_path(index):
    hits = index.search("golden set", role="the_golden_path", tier="core",
                        path="knowledgeops", limit=10)
    assert hits
    for h in hits:
        assert h.record["role"] == "the_golden_path"
        assert h.record["tier"] == "core"
        assert "knowledgeops" in h.record["paths"]


def test_generated_pages_can_be_left_out(index):
    hits = index.search("first week", include_generated=False, limit=20)
    assert hits and not any(h.record["generated"] for h in hits)


# ---------------------------------------------------------------- evaluation


def test_the_golden_set_points_at_pages_that_exist():
    cases, floors = load(REPO / "evals" / "golden.yaml")
    assert len(cases) >= 30
    published = {p.source for p in published_pages(REPO)}
    assert not [c.source for c in cases if c.source not in published]
    assert floors, "a golden set without floors measures nothing in CI"


def test_the_guide_meets_its_retrieval_floors(index):
    cases, floors = load(REPO / "evals" / "golden.yaml")
    _, scores = run(index, cases)
    assert not below_floor(scores, floors), scores


def test_the_scoring_is_right_on_a_known_index():
    records = [
        {"id": "1", "source": "concepts/a.md", "title": "Alpha", "breadcrumb": "Alpha",
         "summary": "", "text": "alpha widgets explained", "role": "overview"},
        {"id": "2", "source": "concepts/b.md", "title": "Beta", "breadcrumb": "Beta",
         "summary": "", "text": "beta gadgets", "role": "overview"},
    ]
    cases = [Case("alpha widgets", "a", role="overview", terms=("widgets",)),
             Case("beta gadgets", "a"),
             Case("nothing matches zzz", "b")]
    _, scores = run(Index(records), cases)
    assert scores["hit@1"] == pytest.approx(1 / 3)
    assert scores["section@1"] == 1.0
    assert scores["grounded@1"] == 1.0
    assert below_floor(scores, {"hit@1": 0.5}) == ["hit@1 0.33 < floor 0.50"]


# ----------------------------------------------------------------------- MCP


MODERN = {"io.modelcontextprotocol/protocolVersion": "2026-07-28",
          "io.modelcontextprotocol/clientInfo": {"name": "test", "version": "1"},
          "io.modelcontextprotocol/clientCapabilities": {}}


def modern(server, method, meta=MODERN, **params):
    return server.handle({"jsonrpc": "2.0", "id": "m1", "method": method,
                          "params": {**params, "_meta": meta}})


def call(server, name, **arguments):
    """A tool call in the current revision: per-request _meta, no handshake."""
    return modern(server, "tools/call", name=name, arguments=arguments)["result"]


def test_discover_names_the_versions_capabilities_and_server(server):
    result = modern(server, "server/discover")["result"]
    assert result["resultType"] == "complete"
    assert result["supportedVersions"][0] == MODERN_VERSIONS[-1]
    assert set(LEGACY_VERSIONS) <= set(result["supportedVersions"])
    assert result["capabilities"] == {"tools": {}}
    assert result["_meta"]["io.modelcontextprotocol/serverInfo"]["name"] == "fieldguide"
    assert result["instructions"]


def test_every_modern_result_says_it_is_complete_and_who_sent_it(server):
    for method, params in (("tools/list", {}),
                           ("tools/call", {"name": "list_concepts", "arguments": {}})):
        result = modern(server, method, **params)["result"]
        assert result["resultType"] == "complete"
        assert "io.modelcontextprotocol/serverInfo" in result["_meta"]


def test_an_unsupported_version_lists_the_supported_ones(server):
    meta = {**MODERN, "io.modelcontextprotocol/protocolVersion": "1900-01-01"}
    error = modern(server, "tools/list", meta=meta)["error"]
    assert error["code"] == -32022
    assert error["data"] == {"supported": list(SUPPORTED_VERSIONS), "requested": "1900-01-01"}


def test_a_request_missing_required_meta_is_invalid_params(server):
    no_caps = {k: v for k, v in MODERN.items() if not k.endswith("clientCapabilities")}
    assert modern(server, "tools/list", meta=no_caps)["error"]["code"] == -32602
    bare = server.handle({"jsonrpc": "2.0", "id": 5, "method": "server/discover"})
    assert bare["error"]["code"] == -32602


def test_an_unknown_tool_is_a_protocol_error_in_both_eras(server):
    assert modern(server, "tools/call", name="nope", arguments={})["error"]["code"] == -32602
    legacy = server.handle({"jsonrpc": "2.0", "id": 6, "method": "tools/call",
                            "params": {"name": "nope", "arguments": {}}})
    assert legacy["error"]["code"] == -32602


def test_a_legacy_client_still_shakes_hands_and_is_served(server):
    for asked, expected in (("2025-06-18", "2025-06-18"), ("1900-01-01", LEGACY_VERSIONS[-1])):
        result = server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                                "params": {"protocolVersion": asked}})["result"]
        assert result["protocolVersion"] == expected
        assert result["capabilities"] == {"tools": {}}
    listed = server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})["result"]
    assert "resultType" not in listed and len(listed["tools"]) == 4


def test_notifications_get_no_reply(server):
    assert server.handle({"jsonrpc": "2.0", "method": "notifications/initialized"}) is None


def test_the_tools_listed_are_the_tools_served(server):
    names = [t["name"] for t in modern(server, "tools/list")["result"]["tools"]]
    assert names == ["search_guide", "get_page", "list_concepts", "get_path"]


def test_search_returns_sections_with_addresses(server):
    result = call(server, "search_guide", query="golden set", role="the_golden_path", limit=2)
    assert result["isError"] is False
    text = result["content"][0]["text"]
    assert "> The golden path" in text and "https://johnallred.github.io/fieldguide/" in text


def test_get_page_by_concept_id_and_errors_are_flagged(server):
    assert call(server, "get_page", page="rag")["content"][0]["text"].startswith("# RAG pipelines")
    missing = call(server, "get_page", page="no-such-concept")
    assert missing["isError"] is True
    assert call(server, "search_guide")["isError"] is True, "a missing argument is a tool error"


def test_list_concepts_and_get_path_follow_the_registry(server):
    registry = load_registry(REPO / "concepts.yaml")
    listed = call(server, "list_concepts")["content"][0]["text"].splitlines()
    assert len(listed) == len(registry.concepts)
    first_week = next(p for p in registry.paths if p.id == "first-week")
    text = call(server, "get_path", path="first-week")["content"][0]["text"]
    assert text.count("\n1. ") == 1 and f"{len(first_week.concepts)}. " in text


def test_serve_speaks_newline_delimited_json():
    class Tiny:
        def handle(self, request):
            return None if "id" not in request else {"jsonrpc": "2.0", "id": request["id"],
                                                     "result": {}}

    out = io.StringIO()
    serve(Tiny(), io.StringIO('{"jsonrpc":"2.0","id":1,"method":"ping"}\nnot json\n'
                              '{"jsonrpc":"2.0","method":"note"}\n'), out)
    lines = [json.loads(line) for line in out.getvalue().splitlines()]
    assert lines[0] == {"jsonrpc": "2.0", "id": 1, "result": {}}
    assert lines[1]["error"]["code"] == -32700
    assert len(lines) == 2
