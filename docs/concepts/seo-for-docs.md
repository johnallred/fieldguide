---
title: SEO for documentation
summary: Making a page findable by someone searching the problem rather than the product.
description: Making a page findable by someone searching the problem rather than the product.
diataxis: explanation
audience: developer
concept: seo-for-docs
tags: [ai, supporting]
---

# SEO for documentation

*Making a page findable by someone searching the problem rather than the product.*

`supporting` · difficulty 2 · 3h

> Making documentation rank for the searches developers actually run.


**Prerequisites:** [Metadata for navigation and retrieval](metadata.md)

**Leads to:** [Crawlability and the agent-ready front door](crawlability.md), [Generative engine optimization](geo.md)

## What it is

Making a documentation page [findable](findability.md) by someone who searches the problem rather
than the product. Most developers do not navigate to your docs; they search an
error message, a symptom, or a task, and land deep inside.

Documentation SEO is a narrow and unglamorous subset of SEO. There is no link
building and no content marketing. It is mostly titles, descriptions, headings
and URLs, done consistently, derived from a [content model](content-model.md)
rather than hand-tuned per page.

## Overview

Most developers meet your documentation through a search result, not your home
page. They type an error message, a symptom or a task, click whatever looks most
likely, and land deep inside a site they have never navigated. Documentation SEO
is the work of making that result yours, and making it look like the answer it
is.

**It is a narrow subset of a large field.** General SEO includes link building,
content marketing and competition for commercial queries. Documentation needs
almost none of that. Its problem is a vocabulary mismatch: pages are titled from
the product's structure and searched from the reader's situation. Google's own
SEO Starter Guide is a good baseline precisely because it is plain: descriptive
titles, useful URLs, one canonical address per page, and content written for
people.

**The search engine assembles the result from your page, and it does not have to
use what you wrote.** Google builds a result's title link from the `<title>`
element, but also from headings, `og:title`, prominent text and the anchor text
of links to the page. It rewrites titles that are boilerplate, inaccurate or
half empty. Snippets come mainly from page content, and a meta description is
used only when it summarizes the page better. Google sets no fixed length for
either and truncates to fit the screen, which is why the reference's advice is
to put the distinctive part first.

**Canonicalization is the documentation-specific mechanism.**
[Versioned](versioning.md) docs, trailing-slash variants and mirrored paths
produce several URLs for one page, and they compete with each other. Google
treats a redirect and a `rel="canonical"` link as strong signals and sitemap
inclusion as a weak one, and combining them makes the preferred URL more likely
to win. Getting this wrong does not lose a page; it splits its ranking across
copies, usually in favor of an old version.

**What no longer matters is as useful to know.** Google does not use the
keywords meta tag. Duplicate content is not a spam violation, though it wastes
crawling and confuses readers. And changes are slow: some show in hours, others
take months, and Google suggests waiting weeks before judging an effect. That
lag is the main reason documentation SEO has to be a build step derived from the
[content model](content-model.md), not a per-page campaign.

**It is converging with generative engine optimization.** Assistants that answer
from the web, covered in [GEO](geo.md), reward the same things: a page that
states its answer early, in the reader's words, with exact identifiers present
as text. A good `summary` field improves the search snippet, the
[llms.txt](llms-txt.md) entry and the [embedding](embeddings.md) at once, which
is why this guide treats SEO and GEO as one task.

**SEO has hard limits.** It cannot rank a page a crawler cannot read, which is
[crawlability](crawlability.md). It cannot rank content that does not exist,
which [search logs](search-log-analysis.md) reveal. And it has little influence
over the authority of a domain, which a documentation team inherits rather than
builds. Within those limits, the gains are real and cheap: titles, headings and
summaries that use the words readers type.

For a documentation team the payoff is distribution. Every page is a possible
[landing page](landing-pages.md), and the [metadata](metadata.md) already required for navigation
and retrieval is most of what search needs. Wiring it into the HTML, and
checking that the reader's vocabulary appears where it counts, turns an existing
discipline into traffic.

## How this applies to your role

Optimizing technical content for search (SEO and [GEO](geo.md)) and for [AI assistants](ai-assistants.md) is
part of developer-facing documentation work. That is unusual for
engineering-adjacent work, and it tells you something about the job: the front
door is a search result page you do not own.

On a Tuesday it is a specific recurring decision. An engineer titles a page
"Configuration Options Reference". Nobody searches that. The developer who needs
it is searching "widget server out of memory" or "how to set batch size", and
your page ranks for neither because it contains the word "configuration" where
the reader used the word "memory".

The reason this is `supporting` rather than `core`: once the content model
requires a real `title` and `summary`, most of the mechanical work is a build
step, and the rest is a writing habit covered by
[technical writing](technical-writing.md). But the habit is worth a page because
the default failure is systematic. Documentation gets titled from the
*structure of the product* and searched from the *state of the reader*, and
nothing in a normal review catches the mismatch.

## The golden path

Generate the search-visible surface from the content model, then find the pages
whose vocabulary does not match their readers'. Thirty minutes.

**Step 1: a corpus with the usual problem**

```bash
mkdir -p seo-drill/docs && cd seo-drill
cat > docs/configuration-reference.md <<'EOF'
---
title: Configuration Options Reference
summary: Reference for configuration options.
kind: reference
updated: 2026-10-26
---
# Configuration Options Reference

| Flag | Default |
|---|---|
| `max_memory_gb` | 16 |
| `batch_size` | 32 |

Setting `max_memory_gb` too low causes the server to exit during load rather
than at startup.
EOF

cat > docs/getting-started.md <<'EOF'
---
title: Getting Started
summary: Get started with the widget platform.
kind: tutorial
updated: 2026-10-26
---
# Getting Started

Install the CLI with `pip install widget`, then run your first inference.
EOF

cat > docs/troubleshooting-oom.md <<'EOF'
---
title: Fix an out-of-memory error under load
summary: Diagnose and fix a widget server that runs out of GPU memory under load but starts fine.
kind: how-to
updated: 2026-10-26
---
# Fix an out-of-memory error under load

If the server starts cleanly and dies under traffic, it is sized for startup
memory rather than peak.
EOF
ls docs/
```

**Step 2: generate the search surface, do not hand-write it**

```bash
cat > seo.py <<'PY'
"""Generate the search-visible surface from the content model.

Every field here is derived from front matter the content model already
requires. The reason to generate rather than hand-write: a per-page SEO
description written once at publication describes a page that no longer
exists, and nothing in the site contradicts it.
"""
import datetime as dt
from pathlib import Path

import yaml

BASE = "https://widget.example/docs"
SITE = "Widget platform"


def pages(docs: Path):
    for path in sorted(docs.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        front, _, body = text.partition("---\n")[2].partition("\n---\n")
        yield path, yaml.safe_load(front), body


def head_tags(path: Path, meta) -> str:
    url = f"{BASE}/{path.stem}/"
    # The title tag is NOT the page title: it carries the site name for
    # recognition in a result list, and search engines truncate around 60
    # characters, so the distinctive part goes first.
    title_tag = f"{meta['title']} | {SITE}"
    return "\n".join([
        f"<title>{title_tag}</title>",
        f'<meta name="description" content="{meta["summary"]}">',
        f'<link rel="canonical" href="{url}">',
        f'<meta property="og:title" content="{meta["title"]}">',
        f'<meta property="og:description" content="{meta["summary"]}">',
        f'<meta property="og:url" content="{url}">',
    ])


def audit(path: Path, meta, body: str):
    """Report the mechanical problems, which are the ones worth automating."""
    problems = []
    title = meta["title"]
    summary = meta["summary"]

    if len(f"{title} | {SITE}") > 60:
        problems.append(f"title tag is {len(title) + len(SITE) + 3} chars, over 60")
    if len(summary) < 50:
        problems.append(f"description is {len(summary)} chars, under 50")
    if len(summary) > 160:
        problems.append(f"description is {len(summary)} chars, over 160")

    # The highest-value check: does the summary repeat the title and add
    # nothing? That is a description with no search surface of its own.
    title_words = {w.lower() for w in title.split() if len(w) > 3}
    summary_words = {w.lower() for w in summary.split() if len(w) > 3}
    new = summary_words - title_words
    if len(new) < 3:
        problems.append(
            f"description adds only {len(new)} new word(s) beyond the title"
        )

    if not body.strip().startswith("#"):
        problems.append("no H1")
    return problems


for path, meta, body in pages(Path("docs")):
    print(f"=== {path.name} ===")
    print(head_tags(path, meta))
    problems = audit(path, meta, body)
    if problems:
        for problem in problems:
            print(f"  SEO  {problem}")
    else:
        print("  SEO  ok")
    print()
PY
python3 seo.py
```

**Step 3: the check that actually finds the real problem**

The mechanical checks above catch lengths. The real failure is vocabulary, and
it needs the reader's words as input.

```bash
cat > vocabulary.py <<'PY'
"""Find pages whose searchable text lacks the words readers actually use.

The queries are the input that makes this work, and they are not invented:
they come from search logs, support tickets and the zero-click queries nobody
exports. See docs-prioritization.
"""
from pathlib import Path

import yaml

# Real reader phrasings, with the page that should win each one.
QUERIES = [
    ("widget server out of memory", "troubleshooting-oom.md"),
    ("how to set batch size", "configuration-reference.md"),
    ("max_memory_gb default", "configuration-reference.md"),
    ("install widget cli", "getting-started.md"),
]


def surface(path: Path):
    """The text a search engine weights most: title, description, H1, headings."""
    text = path.read_text(encoding="utf-8")
    front, _, body = text.partition("---\n")[2].partition("\n---\n")
    meta = yaml.safe_load(front)
    headings = [l.lstrip("# ").strip() for l in body.splitlines() if l.startswith("#")]
    return f"{meta['title']} {meta['summary']} {' '.join(headings)}".lower()


surfaces = {p.name: surface(p) for p in sorted(Path("docs").glob("*.md"))}

for query, expected in QUERIES:
    terms = [t for t in query.lower().split() if len(t) > 2]
    scores = {
        name: sum(1 for t in terms if t in text) for name, text in surfaces.items()
    }
    best = max(scores, key=scores.get)
    hit = scores[best] > 0 and best == expected
    missing = [t for t in terms if t not in surfaces[expected]]
    print(f"  {'OK ' if hit else '   '} {query:<32} -> {best} ({scores[best]}/{len(terms)})")
    if missing:
        print(f"         {expected} is missing: {missing}")
PY
python3 vocabulary.py
```

**Step 4: fix one page and re-measure**

```bash
cat > docs/configuration-reference.md <<'EOF'
---
title: Server configuration flags
summary: Every server flag with its default, including batch_size and max_memory_gb, and what happens when each is set too low.
kind: reference
updated: 2026-10-26
---
# Server configuration flags

## batch_size

| Flag | Default |
|---|---|
| `batch_size` | 32 |

## max_memory_gb

| Flag | Default |
|---|---|
| `max_memory_gb` | 16 |

Setting `max_memory_gb` too low causes the server to exit during load rather
than at startup.
EOF
python3 vocabulary.py
```

**What you built.** A generated search surface, a length audit, and a
vocabulary check driven by real reader phrasings.

Step 4 is the point, and the numbers are unambiguous:

| | Before | After |
|---|---|---|
| Queries routed to the right page | 2 of 4 | **4 of 4** |
| `how to set batch size` | 0 of 4 terms matched | 3 of 4 |
| `max_memory_gb default` | 0 of 2 | 2 of 2 |
| Length audit on that page | 2 problems | ok |

The page did not get better documentation. **It got the reader's words into the
places a search engine weights**, by naming the flags in H2 headings and in the
summary rather than only inside a table cell.

Two honest residuals. `install widget cli` still wins on 1 of 3 terms, because
`getting-started.md` never says "install" or "CLI" in its title, summary or
headings: it wins by default rather than by merit, and a competing page would
take it. And `how` is missing from the fixed page, which is correct, since
reference pages should not be titled as questions. The check reports it; you
decide it does not matter. That is the right division of labor between a linter
and a person.

## Reference

### The fields that matter, and where they come from

| Element | Length | Source | Notes |
|---|---|---|---|
| `<title>` | No limit; aim under ~60 chars | `title` + site name | Google sets no limit and truncates to fit the device, so put the distinctive part first |
| `<meta name="description">` | No limit; aim 50 to 160 chars | `summary` | Not a ranking factor; decides the click. Also truncated to fit the device |
| `<link rel="canonical">` | n/a | page URL | Essential with [versioned docs](versioning.md) |
| H1 | one per page | the page title | Must match the title's intent |
| H2/H3 | n/a | the page's own structure | Where task phrasing belongs |
| URL slug | short | filename | Stable; a renamed URL loses its ranking |
| `og:` tags | n/a | `title` and `summary` | Link previews in Slack and chat |

Deriving all of these from two required fields is the whole trick. It means
nobody writes a separate SEO description, which is the artifact that always goes
stale.

### Where to put the reader's vocabulary

In order of weight:

1. **Title.** "Fix an out-of-memory error under load" beats "Memory configuration".
2. **H2 headings.** One per task or symptom. This is where "out of memory under load" lives.
3. **Description.** The sentence that decides the click, in the reader's words.
4. **First paragraph.** Answer the question; do not introduce the topic.
5. **The exact identifiers.** `max_memory_gb` must appear as text, not only in a table cell nobody indexes well.

### Documentation-specific concerns

| Concern | Why it is different here |
|---|---|
| Versioned docs | Multiple URLs per page; canonical must point at the current version or you split your own ranking |
| Deep landing | Most arrivals are on an interior page, so every page needs orientation and a route onward |
| Error messages | Developers search the literal string. A page containing the exact message outranks a general one |
| [Generated reference](api-reference-generation.md) | Thousands of near-identical pages; thin-content risk, and canonicalisation matters |
| Retired versions | [Retired pages](content-retirement.md) that stay indexed outrank current ones |

The error-message row is the cheapest high-value action in documentation SEO and
almost nobody does it: put the literal text of common errors in the page that
fixes them.

### What does not apply

| Not relevant | Why |
|---|---|
| Keyword density | Write for the reader; the vocabulary check above is sufficient |
| Link building | Your docs rank on relevance and site authority you already have |
| Content refresh for its own sake | An `updated` date you bumped without changing anything is dishonest |
| Long-form padding | A reference page should be exactly as long as the interface |

## Building it for real

The golden path generates head tags for a handful of pages and checks them
against a short list of queries. A real documentation site has versions,
thousands of generated pages, URLs that change, several languages and a feedback
loop measured in weeks. These are the questions a team doing documentation SEO
for real has to answer, with the answer this guide would give.

**Versions: which URL should rank?** A stable, unversioned URL for the current
version, with every versioned copy carrying a canonical link to it where an
equivalent page exists. List only current URLs in the sitemap. Old versions stay
readable and indexable for people who need them, but they stop competing with
the page you want found. See [versioning](versioning.md).

**Generated reference: what do you do with thousands of near-identical pages?**
Generate a distinct title and description for each from the specification, using
the operation's purpose rather than its path. Merge tiny pages, such as one per
enum, into their parent. A page with nothing on it but a heading should not be
published as a separate URL. See [API reference
generation](api-reference-generation.md).

**Migration: how do you move URLs without losing ranking?** Permanent redirects
from every old URL, in one hop, kept indefinitely, with internal links updated
to the new URLs and the sitemap regenerated in the same release. Then watch
impressions for the moved pages for several weeks before calling it done. Most
lost ranking in [content migrations](content-migration.md) comes from redirects
that were dropped later.

**Measurement: how do you know it is working?** Use Search Console's queries and
pages reports. Many impressions with few clicks means the title or snippet is
wrong; a query you expected and never see means the page lacks the words.
Compare four-week windows, not days, because of the lag. Feed the query list
into the vocabulary check.

**Error messages: how do you rank for them?** Put the literal text of each
common error on the page that fixes it, in a heading or the first paragraph.
Where the product has an error catalog in source, generate a troubleshooting
entry from it so new errors get pages without anyone remembering. This is the
highest-value action on this page.

**Community answers: what if a forum thread outranks your page?** Do not fight
it. Make sure your page states the fix in the same words, link to it from the
thread if you can, and fix the documentation gap the thread exposes. A
third-party answer ranking well is a signal the official page was missing or
unclear.

**Localization: how do translated pages rank?** Give each language its own URL,
mark the versions as alternates of each other, and translate the title and
summary rather than only the body. A translated page with an English title tag
ranks for neither audience. See [localization](localization.md).

**Ownership: who maintains it?** The documentation team, through the build and
review, not a marketing SEO tool. The title and summary are required fields,
reviewed like prose in [docs review](docs-review.md), and CI fails on missing or
duplicate descriptions. Marketing may own the domain; the docs team owns whether
its pages are findable.

## Explaining it to your team

**How to explain it.** Lead with the vocabulary mismatch,
because it is the documentation-specific insight. "Documentation gets titled
from the structure of the product and searched from the state of the reader.
A page called 'Configuration Options Reference' does not rank for 'server out
of memory', and no review catches that because the page is correct. So I derive
the title tag, description, canonical and Open Graph tags from the content
model's required fields, and then run a separate check that takes real search
queries and reports which pages lack the reader's words in their title,
headings and summary."

**The follow-up is "how do you get the real queries",** and the honest answer is
that most teams have them and nobody exports them. Site [search logs](search-log-analysis.md), support
ticket subject lines, and the zero-click queries from Search Console are all
cheap and all underused. A list of fifty real phrasings is worth more than any
amount of SEO advice, and gathering it is an afternoon.

**The tradeoff to name.** Optimizing for search vocabulary pulls titles
toward symptoms and away from structure, and a corpus titled entirely by symptom
is hard to navigate for someone browsing rather than searching. "Fix an
out-of-memory error under load" is a better search result and a worse table-of-
contents entry than "Memory". The resolution is usually that reference pages stay
structural and how-to pages go symptomatic, which is
[Diátaxis](diataxis.md) deciding an SEO question, but it is a real tension rather
than a free win.

**One sharper point.** The strongest observation is that **documentation SEO and
[retrieval](rag.md) want the same thing for the same reason.** Both are
vocabulary-matching problems between a reader's phrasing and an author's. A
summary written in the reader's words improves the search snippet, the retrieval
snippet, the [llms.txt](llms-txt.md) annotation and the [embedding](embeddings.md), all at once,
from one edit. That is why the content model's `summary` field is load-bearing
far out of proportion to its size, and why "optimize for SEO and GEO" is one task rather than two.

## Putting it into practice

**The work product.** A generated head-tag build step, plus the vocabulary check run
against real queries, plus one before-and-after page.

**Three things to do, in order:**

1. **Export fifty real queries** from any documentation site you can access,
   especially the ones with no click. Ten minutes, and it is the input
   everything else needs.
2. **Run the vocabulary check** and list the pages whose surface lacks their own
   readers' words. That list is a prioritized backlog nobody else has.
3. **Generate the head tags from front matter** and add a CI check that the
   descriptions are not all identical. The commonest real-world failure is a
   site serving one site-wide description on every page, which looks fine and
   destroys every snippet.

**How to tell it is working.** A vocabulary check driven by exported queries, a list
of mismatched pages, and a measured before-and-after on one of them. Findability
is being treated as measurable, and the mismatched pages start to rank.

## Further reading

Each source was opened and checked on 30 November 2026.

- [SEO Starter Guide: The
  Basics](https://developers.google.com/search/docs/fundamentals/seo-starter-guide),
  Google Search Central, updated 2025. The plain baseline, including what Google
  ignores and how long changes take to show.
- [Influencing Title Links in Google
  Search](https://developers.google.com/search/docs/appearance/title-link),
  Google Search Central, updated 2025. Where result titles come from, when
  Google rewrites them, and how to write ones it keeps.
- [How to Write Meta
  Descriptions](https://developers.google.com/search/docs/appearance/snippet),
  Google Search Central, updated 2026. How snippets are chosen, why identical
  descriptions across a site are wasted, and which pages to describe first.
- [How to Specify a Canonical with rel="canonical" and Other
  Methods](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls),
  Google Search Central, updated 2026. The canonicalization signals and their
  relative strength, which is the core of SEO for versioned documentation.

## Related

- [Generative engine optimization](geo.md), the same problem for assistants
- [Crawlability and the agent-ready front door](crawlability.md), being reachable at all
- [Structured data and JSON-LD](structured-data.md), the machine-readable layer
- [Metadata for navigation and retrieval](metadata.md), where the fields come from
