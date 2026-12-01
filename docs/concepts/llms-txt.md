---
title: llms.txt and llms-full.txt
summary: A map of your corpus for a model that has not read it yet, and the whole corpus for one that wants it in a single fetch.
description: A map of your corpus for a model that has not read it yet, and the whole corpus for one that wants it in a single fetch.
diataxis: explanation
audience: developer
concept: llms-txt
tags: [ai, core]
---

# llms.txt and llms-full.txt

*A map of your corpus for a model that has not read it yet, and the whole corpus for one that wants it in a single fetch.*

`core` · difficulty 1 · 2h

> Publishing machine-readable entry points to your docs, such as llms.txt, for AI tools to consume.


**Prerequisites:** [Agent-ready content](agent-ready-content.md)

## What it is

`/llms.txt` is a Markdown file at the root of a site giving a language model a
map of what is there: a name, a one-line description, and sections of annotated
links. `/llms-full.txt` is the other artifact, the whole corpus concatenated
into one document for a model that would rather make one request than thirty.
Because it is generated from the corpus, it is only as current as the pages it lists, which is why it sits downstream of [freshness monitoring](freshness-monitoring.md).

They are a community convention proposed by Jeremy Howard of Answer.AI in
September 2024. **Not a standard**, and that distinction matters when you
present it internally.

## Overview

An assistant asked about your product often starts with nothing but a URL and a
question. It has no index of your site and a limited context window, and the
rendered HTML it can fetch is mostly navigation, scripts and footers. The
llms.txt convention gives that assistant a starting point: one small Markdown
file that says what the site is and which pages answer which questions, with
links to clean Markdown versions of those pages.

**The proposal came from Jeremy Howard in September 2024, and it has been
revised since.** The current version on llmstxt.org is labeled v2.1 and says it
was updated from two years of adoption experience. The Answer.AI projects nbdev
and FastHTML follow it, and community directories now list sites that publish
the file. The only required element is an H1 with the project name; a blockquote
summary and sections of annotated links carry the useful content. The proposal
also asks sites to serve a Markdown version of each useful page alongside the
HTML.

**llms-full.txt is a companion rather than part of the proposal.** The proposal
page does not define it. It grew up as the obvious second artifact: the whole
corpus concatenated into one file, for a model that would rather make one
request than many. Documentation platforms such as Mintlify now generate both
files automatically from page front matter. The two serve different moments, as
this page's reference section shows, and only the map scales to a large corpus.

**It is easiest to understand next to the files it is often confused with.**
robots.txt, standardized by the IETF as RFC 9309 in 2022, tells crawlers what
they may fetch; it is about permission, not meaning. A sitemap lists every URL
for search engines to crawl, which is too much for a context window and says
nothing about what each page answers. The llms.txt proposal itself describes the
file as complementing robots.txt and not replacing a sitemap. For deep access,
[retrieval](rag.md) and an [MCP](mcp.md) server go further than any static file
can, and llms.txt is the cheap entry point that sits in front of them.

**The limits are about status and quality.** It is a community proposal, not a
ratified standard, and you cannot count on any particular assistant or crawler
reading it. A file whose annotations restate page titles gives a model almost
nothing to choose with, and published files vary widely here: some large
projects publish flat link lists with few descriptions. A hand-maintained file
goes stale silently, and nothing on the site contradicts it.

**For documentation teams the value is partly indirect.** The file is a small,
visible piece of [agent-ready content](agent-ready-content.md), and it can be
generated in an afternoon. Generating it well forces every page to carry a
one-sentence summary written in the reader's words, which improves search
snippets and [metadata](metadata.md) for human readers too. Seeing every summary
in one list is also a quick review of which pages nobody has described clearly.
Whether or not the convention lasts, that discipline does, and it connects
directly to [findability](findability.md) and [freshness
monitoring](freshness-monitoring.md).

## How this applies to your role

It is one of the standard AI-ready outputs, and it is a `core` concept for
a cheaper reason than most: it takes an afternoon and it is the single most visible signal that a
documentation team has thought about machine consumers at all.

On a Tuesday it is a generation step in your build, and the only interesting
part is what the annotations say. A map whose descriptions are page titles
restated is useless, because a model reading it still cannot tell which of your
forty pages answers the question in front of it. A map whose descriptions say
what question each page answers is genuinely useful.

The reason it earns its place alongside much harder concepts: it serves a
consumer the other artifacts cannot. [Chunks](chunking.md) serve a retriever
that already has a query. An assistant deciding *where to look* has no query
embedding and no index; it has a URL and a question. `llms.txt` is the only
thing in the stack built for that moment.

## The golden path

Generate both files from a corpus and see what each one is for. Twenty-five
minutes.

**Step 1: a corpus with real summaries**

The summaries are the content here. A generator over pages with bad summaries
produces a bad map.

```bash
mkdir -p llms-drill/docs && cd llms-drill
cat > docs/install.md <<'EOF'
---
title: Install the widget CLI
summary: Install the CLI with pip and confirm it runs.
kind: how-to
updated: 2026-10-26
---
# Install the widget CLI

Run `pip install widget`. Requires Python 3.10 or newer.
EOF

cat > docs/batch-size.md <<'EOF'
---
title: Choose a batch size
summary: Pick a batch size from latency targets, GPU memory and quantisation.
kind: how-to
updated: 2026-10-26
---
# Choose a batch size

The default is 32. If latency matters, use 1 or 2.
EOF

cat > docs/cli.md <<'EOF'
---
title: CLI reference
summary: Every command, flag, default and exit code.
kind: reference
updated: 2026-10-26
---
# CLI reference

## Exit codes

`0` success, `1` configuration error, `2` bad arguments.
EOF

cat > docs/upgrade-1x.md <<'EOF'
---
title: Upgrading from 1.x
summary: Migration steps from the 1.x client, which reached end of life in 2024.
kind: how-to
updated: 2024-03-01
---
# Upgrading from 1.x

Replace the client import and rename two arguments.
EOF
ls docs/
```

**Step 2: generate both files**

```bash
cat > gen.py <<'PY'
"""Generate llms.txt and llms-full.txt from front matter.

Generated, never hand-written, for the same reason the API reference is
generated: a hand-maintained index of forty pages is accurate for about a
week, and it is the file a model trusts most.
"""
import datetime as dt
from pathlib import Path

import yaml

SITE = "Widget platform docs"
TAGLINE = "Client library and CLI for the widget inference platform."
BASE = "https://widget.example"
STALE_DAYS = 365

GROUPS = [
    ("how-to", "How-to guides", "Task-oriented. Assume familiarity with the platform."),
    ("reference", "Reference", "Factual description of the interface."),
    ("explanation", "Explanation", "Design reasoning and tradeoffs."),
]


def pages(docs: Path):
    for path in sorted(docs.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        front, _, body = text.partition("---\n")[2].partition("\n---\n")
        yield path, yaml.safe_load(front), body


def is_stale(meta) -> bool:
    updated = meta["updated"]
    if isinstance(updated, str):
        updated = dt.date.fromisoformat(updated)
    return (dt.date.today() - updated).days > STALE_DAYS


def main() -> None:
    docs = Path("docs")
    out = Path("dist")
    out.mkdir(exist_ok=True)
    everything = list(pages(docs))

    # --- llms.txt: the map -------------------------------------------
    lines = [f"# {SITE}", "", f"> {TAGLINE}", ""]
    lines.append(
        "Each link points to the Markdown source rather than the rendered page. "
        "Sections group pages by what kind of question they can answer."
    )
    lines.append("")

    for kind, label, blurb in GROUPS:
        group = [(p, m) for p, m, _ in everything
                 if m["kind"] == kind and not is_stale(m)]
        if not group:
            continue
        lines += [f"## {label}", "", blurb, ""]
        for path, meta in group:
            lines.append(f"- [{meta['title']}]({BASE}/docs/{path.name}): {meta['summary']}")
        lines.append("")

    # Version 1 of the proposal reserved `## Optional` for content a model
    # may skip; v2 dropped that meaning and v2.1 dropped the convention, so
    # stale pages get a heading that says what they are instead.
    # Still true enough to cite, not what you want a model reaching for first.
    stale = [(p, m) for p, m, _ in everything if is_stale(m)]
    if stale:
        lines += ["## Not recently reviewed", "",
                  "Not reviewed in over a year. Treat with lower confidence.", ""]
        for path, meta in stale:
            lines.append(f"- [{meta['title']}]({BASE}/docs/{path.name}): {meta['summary']}")
        lines.append("")

    (out / "llms.txt").write_text("\n".join(lines), encoding="utf-8")

    # --- llms-full.txt: everything, once -----------------------------
    full = [f"# {SITE}: complete documentation", ""]
    for path, meta, body in everything:
        full += [
            "---", "",
            f"# {meta['title']}", "",
            f"*{meta['kind']} · updated {meta['updated']}*", "",
            meta["summary"], "",
            body.strip(), "",
        ]
    (out / "llms-full.txt").write_text("\n".join(full), encoding="utf-8")

    print(f"{len(everything)} pages, {len(stale)} stale")
    for name in ("llms.txt", "llms-full.txt"):
        print(f"  {name:<16} {(out / name).stat().st_size:>6} bytes")


if __name__ == "__main__":
    main()
PY
python3 gen.py
echo
cat dist/llms.txt
```

**Step 3: check it against the only test that matters**

A map is good if a model reading *only the map* can pick the right page.

```bash
python3 - <<'PY'
"""Can a reader pick the right page from the map alone?

This stands in for asking a model. The point is that the test uses only
llms.txt, never the pages, which is exactly the situation the file exists
for.
"""
import re

MAP = open("dist/llms.txt").read()
QUESTIONS = [
    ("my p99 latency is too high", "batch-size.md"),
    ("what does exit code 2 mean", "cli.md"),
    ("how do I get started", "install.md"),
]

entries = re.findall(r"- \[(.+?)\]\((.+?)\): (.+)", MAP)
print(f"{len(entries)} entries in the map\n")

for question, expected in QUESTIONS:
    terms = [t for t in re.findall(r"[a-z0-9]+", question.lower()) if len(t) > 2]
    best, score = None, 0
    for title, url, summary in entries:
        hay = f"{title} {summary}".lower()
        hits = sum(1 for t in terms if t in hay)
        if hits > score:
            best, score = url, hits
    ok = best and best.endswith(expected)
    print(f"  {'OK ' if ok else '   '} {question:<32} -> {best or 'no match'}")
PY
```

**Step 4: see what a bad summary costs**

```bash
python3 - <<'PY'
import pathlib
# Replace one good summary with the kind most corpora actually have.
p = pathlib.Path("docs/batch-size.md")
p.write_text(p.read_text().replace(
    "summary: Pick a batch size from latency targets, GPU memory and quantisation.",
    "summary: Information about batch size configuration."))
PY
python3 gen.py >/dev/null
grep "Choose a batch size" dist/llms.txt
python3 - <<'PY'
import re
MAP = open("dist/llms.txt").read()
entries = re.findall(r"- \[(.+?)\]\((.+?)\): (.+)", MAP)
terms = ["p99", "latency", "high", "too"]
best, score = None, 0
for title, url, summary in entries:
    hay = f"{title} {summary}".lower()
    hits = sum(1 for t in terms if t in hay)
    if hits > score:
        best, score = url, hits
print(f"  'my p99 latency is too high' -> {best or 'NO MATCH'} (score {score})")
PY
```

**What you built.** Both artifacts, generated, with stale pages routed to a
`## Not recently reviewed` section, and a test that uses only the map.

Step 4 is the point of the whole exercise, and the result is stark: with a good
summary, "my p99 latency is too high" routes correctly to the batch-size page.
Replace that one summary with "Information about batch size configuration" and
the same question returns **no match at all**. The page is unchanged, the file
still looks complete, and the map has stopped working.

**The summary is the entire payload of `llms.txt`.** Most published ones restate
the title, which produces exactly this failure invisibly.

Two honest notes on the step 3 output. It scores **2 of 3**: "how do I get
started" routes to the batch-size page rather than to install, because "started"
appears in neither summary and the crude term overlap latches onto something
else. That is a real finding about the install summary rather than about the
method, and the fix is to write the summary in the words a new reader would use.
And the test is a stand-in for asking a model, not a substitute for it: it
measures whether the vocabulary is there, which is necessary and not sufficient.

## Reference

### The format

```markdown
# Project name

> One-line description of what this is.

Optional prose giving a model orientation it cannot get from the links.

## Section name

Optional blurb explaining what this section's pages can answer.

- [Page title](https://example.com/docs/page.md): what question it answers.

## Not recently reviewed

Pages that are still accurate enough to cite but have not been checked lately.
```

| Element | Required | Notes |
|---|---|---|
| `# Name` | Yes | The only required line in the convention |
| `> Description` | Recommended | One line, what the project is |
| Prose after it | Optional | Orientation, not marketing |
| `## Sections` | Optional | Group by what kind of question, not by product area |
| `Base URL:` line | Optional | New in v2.1 (November 2026); lets the file's links be relative |
| `## Optional` | No longer defined | Version 1 reserved it for skippable links; v2 removed that meaning and v2.1 removed it from the specification. Use a descriptive heading |

### The two files, and who each is for

| | `llms.txt` | `llms-full.txt` |
|---|---|---|
| Consumer | A model deciding where to look | A model reading everything at once |
| Size | Kilobytes | Megabytes |
| Scales to a large corpus | Yes | No |
| Contains page content | No | Yes |
| Breaks when the corpus grows | No | Yes, into the context window |

For a corpus beyond a few hundred pages, `llms-full.txt` stops being useful and
`llms.txt` plus [MCP](mcp.md) or [retrieval](rag.md) is the answer.

### What makes a good annotation

| Bad | Better |
|---|---|
| "Information about batch size configuration" | "Pick a batch size from latency targets, GPU memory and quantisation" |
| "Installation guide" | "Install the CLI with pip and confirm it runs" |
| "CLI reference" | "Every command, flag, default and exit code" |
| "Advanced topics" | Split it; this describes nothing |

The test: does the annotation contain the words a reader would use when they
have the problem? "Latency" and "memory" are those words. "Configuration" is
not.

### Linking to Markdown, not HTML

The convention points at Markdown sources. Serving them alongside the rendered
site is a one-line build step and it matters: a model fetching an HTML page
spends most of its context on navigation, cookie banners and footers.

```bash
# in your publish job, after building the site
cp -r docs site/docs
```

### The honest status of this convention

| Claim | Reality |
|---|---|
| "It is a standard" | It is a community proposal from September 2024 |
| "Models read it automatically" | Some tools do. Most crawlers do not, and support is uneven |
| "It replaces a sitemap" | No. Different consumer, different format. Keep both |
| "It replaces RAG" | No. It is a map, not a retrieval system |

Adoption is real, including by several developer-tools companies, and
scepticism about it is also real. Present it internally as cheap and
low-risk rather than as an established standard, because somebody in the room
will know it is contested and a claim of standardization will cost you their
trust.

## Building it for real

The golden path generates both files from three pages with good summaries, once.
A real site has hundreds or thousands of pages, several products and versions,
pages with no summary, private sections, and a build that already does a dozen
other things. These are the questions that come up, with the answer this guide
would give.

**Generation: hand-written or built?** Built, always, in the same job that
renders the site, from front matter fields every page is required to have. A
curated header (the name, the description and any orientation prose) can live in
a small template file under review like any other page. If your docs platform
generates the file for you, check what field it reads descriptions from and fill
that field properly, rather than overriding the output by hand.

**Annotation quality: how do you keep summaries useful?** Make the summary a
required field validated in CI, with a length range and a rule that it cannot
repeat the title. Add a [prose lint](prose-linting.md) rule for empty phrases
such as "information about". Review the generated file in pull requests that
change many summaries, since the side-by-side view is where vague ones stand
out.

**Scale: what goes in the map when the site is large?** Not every page. List the
pages a model most needs to choose between, grouped by the kind of question they
answer, and link section-level files for the rest. The proposal allows a file at
any subpath to cover the URLs under it, so a large site can publish one map per
product area with a short root file pointing to them.

**Versions: which version does the map describe?** The current release, by
default, with links to version-specific maps for supported older releases. Never
mix versions in one list; a model will pick whichever page reads best, not the
one matching the reader's install. [Versioning](versioning.md) covers the URL
scheme.

**llms-full.txt: when do you stop publishing it?** When it no longer fits
comfortably in a typical context window, which for most documentation sites
arrives at a few hundred pages. At that point publish per-section full files, or
drop the full file and point readers and tools at search or an [MCP](mcp.md)
server instead.

**Markdown copies: how do you serve them?** Publish a Markdown version at a
predictable URL next to each HTML page, generated from the same source in the
same build, and link the map to those. Check them with the same [link
checker](link-checking.md) as the HTML. A map that links to Markdown files the
build forgot to publish is worse than one linking to HTML.

**Private content: what belongs in the file?** Only pages that are already
public. The file is publicly fetchable by design; keep partner and internal
pages out of it entirely and serve them through authenticated retrieval instead;
see [partner documentation](partner-documentation.md).

**Measurement: is anyone reading it?** Check your server or CDN logs for
requests to the map, the full file and the Markdown copies, grouped by user
agent, and review them monthly. Low traffic does not mean the work was wasted,
since the summaries help human search too, but it should stop anyone claiming
the file is driving assistant answers without evidence from [docs
analytics](docs-analytics.md).

## Explaining it to your team

**How to explain it.** Say what it is for, say what it is not,
and lead with the summary quality. "It is a map for a model that has not read
your corpus yet: a name, a description, and annotated links grouped by what kind
of question each page answers. The only thing that matters is the annotations.
A summary that restates the title makes the file useless while leaving it
looking done, which is the state most published llms.txt files are in. I
generate it from the required summary field so it cannot drift, and I route
stale pages to a clearly labeled section of their own."

**The follow-up is usually "is this actually a standard",** and it is a test.
The answer is no: it is a community convention proposed by Jeremy Howard in
September 2024, adoption is partial, and some people think it is unnecessary
because a well-structured sitemap and clean HTML do much the same job. The
reason to do it anyway is that it costs an afternoon, it is generated so it
cannot rot, and it forces you to write a real one-sentence summary for every
page, which is worth having regardless of whether any model ever reads the file.

**The tradeoff to name.** A hand-written `llms.txt` is worse than none.
Committed once and forgotten, it actively misinforms a model about what your
corpus contains, and unlike a stale page nothing in your site contradicts it.
So the real commitment is a build step and a [CI](documentation-ci.md) gate that fails when the
committed file does not match the corpus. A team not ready for that should skip
the file.

**One sharper point.** The most valuable thing about adopting `llms.txt` usually
has nothing to do with models. **It makes the quality of your page summaries
suddenly legible.** Forty summaries in one file, side by side, is a brutal
review: the vague ones are obvious at a glance in a way they never are
scattered across forty pages of front matter. Several teams have found their
[content model](content-model.md)'s weakest field this way, and that is a real benefit independent
of whether the convention survives.

## Putting it into practice

**The work product.** A generated `llms.txt` with annotations that pass the
reader-vocabulary test, plus the CI gate against staleness.

**Three things to do, in order:**

1. **Run the golden path, including step 4.** The before-and-after on one bad
   summary is the demonstration, and it takes two minutes.
2. **Generate it in CI and fail on drift.** Regenerate, compare against the
   committed file, fail if they differ. Ten lines, and it is what separates this
   from a file somebody added once.
3. **Review all your summaries in one sitting**, in the generated file.
   Rewrite every one that does not contain the words a reader with that
   problem would use. This is the step with value beyond the convention.
   Predict how many will need rewriting before you start. The gap between that
   guess and the count is the measurement, and it is usually in the same
   direction.

**How to tell it is working.** A hand-written `llms.txt` goes stale within a
release. A generated one, gated against staleness, with annotations written in
reader vocabulary, and a recorded position on the convention's contested
status, is one the team has actually thought about.

## Further reading

Each source was opened and checked on 30 November 2026.

- [The /llms.txt file](https://llmstxt.org/), Jeremy Howard, 2024 (v2.1, updated
  2026). The proposal itself: format, location rules, Markdown page versions and
  how the file relates to robots.txt and sitemaps. Read it before trusting any
  summary of it, including this page's.
- [llms.txt](https://www.mintlify.com/docs/ai/llmstxt), Mintlify documentation
  (undated). How one docs platform generates both llms.txt and llms-full.txt
  from page front matter, and how to override them. A concrete picture of the
  generated approach this page recommends.
- [RFC 9309: Robots Exclusion
  Protocol](https://www.rfc-editor.org/rfc/rfc9309.html), Martijn Koster, Gary
  Illyes, Henner Zeller and Lizzi Sassman, IETF, 2022. The standards-track
  specification for robots.txt. Useful for seeing what a ratified web convention
  looks like, and why llms.txt is not one yet.
- [Sitemaps XML format](https://www.sitemaps.org/protocol.html), sitemaps.org,
  last updated 2016. The sitemap protocol, with its tags and size limits. Read
  it to explain clearly why a sitemap and an llms.txt file serve different
  readers.

## Related

- [Agent-ready content](agent-ready-content.md), the three consumers this serves one of
- [Metadata for navigation and retrieval](metadata.md), where the summary comes from
- [Model Context Protocol](mcp.md), the answer when the corpus outgrows one file
- [Crawlability and the agent-ready front door](crawlability.md), the adjacent concern
