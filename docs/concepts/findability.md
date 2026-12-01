---
title: Findability and search design
summary: "Auditing what your search index actually contains, which is usually less than you think."
description: "Auditing what your search index actually contains, which is usually less than you think."
diataxis: how-to
audience: developer
concept: findability
tags: [ia, supporting]
---

# Findability and search design

*Auditing what your search index actually contains, which is usually less than you think.*

`supporting` · difficulty 2 · 3h

> Making sure developers and AI assistants can both find and use the page they need.

**Prerequisites:** [Metadata for navigation and retrieval](metadata.md)

**Leads to:** [Search and query log analysis](search-log-analysis.md)

## What it is

Whether a reader who knows what they want can get to it. On a documentation
site that means three overlapping mechanisms: navigation, on-site search, and
external search engines. This page is about the middle one, which is the one
nobody audits.

The useful move is to stop treating search as a feature your generator
provides and start treating the search index as an artifact you are
responsible for. It is a file. You can open it.

## Overview

A reader who knows what they want, and cannot get to it, experiences the same
thing as a reader whose page does not exist. Findability is the property that
closes that gap. It covers every route from a need to a page, and on a
documentation site the route most often taken, and least often checked, is the
search box.

**The idea comes from information architecture.** Peter Morville's *Ambient
Findability* (2005) made the word common, arguing that being findable is a
property you design for rather than a side effect of publishing. The related
idea of information scent explains how readers move: before clicking, they judge
from labels, snippets and context how likely a result is to answer them, and
they follow the strongest scent. A result list with vague titles has no scent,
however good the pages behind it.

**On-site search has three parts, and only one of them is the engine.** The
*index* decides what text is matchable: which fields go in, at what granularity,
with what left out. The *ranking* decides order, and on most static docs sites
that is lexical scoring with extra weight on titles and headings. The
*presentation* decides whether the reader recognizes the right result: the
title, the location and the snippet. Most teams tune the engine and inherit the
other two from defaults, which is backward, because index content and result
titles are where the failures on this page come from.

**Lexical search matches words, not meaning.** A page about access tokens does
not match a search for "API key" unless those words appear on it. Semantic
search over [embeddings](embeddings.md) narrows that gap and opens another,
since it can miss exact identifiers that keyword search catches. That is the
same tradeoff [RAG](rag.md) faces, and the same hybrid answer applies. For a
docs site, the cheapest fix is still putting the reader's words on the page,
which is also what [SEO](seo-for-docs.md) asks for.

**There are three ways to host search on a static site.** A client-side index,
such as the lunr-based search in Material for [MkDocs](mkdocs.md), is one file
every searching visitor downloads; it is private and works offline, and it grows
with the corpus. A chunked static index, such as Pagefind, splits the index so a
search loads only the parts it needs. A hosted search service moves the index to
a server, adding analytics, synonym lists and permission filtering, at the cost
of a vendor and of readers' queries leaving your site.

**Navigation and search serve different readers.** [Information
architecture](information-architecture.md) and navigation serve people who are
browsing and do not yet know the vocabulary. Search serves people who know
roughly what they want and can type it. A site needs both, and each covers the
other's failure: search rescues a bad hierarchy, and a clear hierarchy rescues a
reader whose words the index lacks.

**Findability has hard limits.** It cannot surface content that does not exist,
and it cannot match a word no page contains. Neither failure is visible from the
search box, which returns results either way. The only direct evidence of both
is what readers typed, which is why [search log
analysis](search-log-analysis.md) is the natural next step after an index audit.

For documentation work, the reason to treat the index as an artifact is that
developers and [AI assistants](ai-assistants.md) now search the same corpus.
Both depend on [metadata](metadata.md) reaching the index, on sensible
[chunk](chunking.md) granularity and on headings that name what a reader would
type. Fixing one usually fixes the other.

## How this applies to your role

Documentation has to be discoverable by developers and by [AI assistants](ai-assistants.md), and
those belong together: both are retrieval
over the same corpus, and both fail for the same reasons.

The reason this is engineering rather than a content concern is that the
failure is invisible from the outside. A search box that returns results looks
like it works. Whether it returns the *right* results depends on what went
into the index, and what went into the index is a function of your
[metadata](metadata.md), your [chunking](chunking.md) granularity, and
defaults you probably never looked at.

## The golden path

Open your own search index, find out what is missing from it, and fix the
cause. About thirty-five minutes. The measurement in step 3 was wrong the
first time, which is part of the lesson. The figures are from one run, when
the site held 121 pages and forty of them were placeholders.

**Step 1: open the index**

```python
import json
from pathlib import Path

data = json.loads(Path("site/search/search_index.json").read_text())
docs = data["docs"]
print(f"{len(docs)} entries, {Path('site/search/search_index.json').stat().st_size/1024:.0f} KB")
print(f"keys: {sorted(docs[0].keys())}")
```

```
1201 entries, 1177 KB
keys: ['location', 'text', 'title']
```

Two facts immediately. The index is **1.1 megabytes**, downloaded by every
visitor who uses search. And each entry has three fields, which tells you what
can be matched.

**Step 2: find the granularity**

```python
by_page = collections.Counter(d["location"].split("#")[0] for d in docs)
print(f"pages: {len(by_page)}  entries per page: "
      f"min={min(by_page.values())} max={max(by_page.values())} "
      f"mean={sum(by_page.values())/len(by_page):.1f}")
```

```
pages: 121  entries per page: min=3 max=19 mean=9.9
```

Section-level, not page-level: roughly ten entries per page, one per heading.
That is good news, and it means your heading structure *is* your search
granularity. Headings that are vague or inconsistent degrade search directly,
which is a concrete reason the [accessibility](accessibility.md) heading
structure work pays twice.

**Step 3: check whether your metadata is in there**

This is the audit worth running, and my first attempt at it was broken. I
tested whether three stopword-stripped words from each summary appeared
contiguously in the index text, which they essentially never would, so it
reported 83 failures that were an artifact of the test.

The correct test is simpler: normalize both sides and look for the whole
summary.

```python
def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", s)).strip().lower()

if norm(summary) in norm(" ".join(index_text_for_page)):
    found += 1
```

```
pages with a real summary: 73
summary present in the search index: 1
absent: 72
```

**Seventy-two of 73.** Every written page in this guide carried a one-line
`summary` in its front matter, and on all but one of them that sentence was not
searchable, because front matter is not page content and the search plugin
never saw it.

The summary is the single most retrieval-useful sentence on a page. It had
been written 73 times and indexed once.

**Step 4: find out who else was not reading it**

```bash
grep -rn "summary" src/fieldguide/*.py hooks/*.py mkdocs.yml
```

Nothing consumed it. Not the search index, not the page body, and not the meta
description, because Material falls back to `site_description` unless a page
sets `description` explicitly. So the field had **zero readers** while two
generators wrote it.

**Step 5: one field, three readers**

The fix is a hook that puts the summary into the Markdown, early enough for
the search plugin to index it:

```python
def on_page_markdown(markdown, page, config, files):
    summary = page.meta.get("summary")
    if not summary or page.meta.get("diataxis") == "placeholder":
        return markdown
    match = TITLE.search(markdown)
    lead = f"\n*{summary.strip()}*\n"
    return markdown[:match.end()] + lead + markdown[match.end():]


def on_page_context(context, page, config, nav):
    summary = page.meta.get("summary")
    if summary and not page.meta.get("description"):
        page.meta["description"] = summary
    return context
```

```
summary present in the search index: 73 / 73
distinct meta descriptions:         121 / 121 pages
```

And the reader now sees it as a standfirst under the title. One field, three
consumers, where it previously had none.

**Step 6: assert it in [CI](documentation-ci.md), because the unit tests cannot**

A hook's tests pass whether or not it is wired into `mkdocs.yml`. So the gate
has to read the built output:

```python
assert len(descriptions) > pages * 0.9, (
    f"only {len(descriptions)} distinct descriptions across {pages} pages; "
    f"the summary hook is not wired in")
```

Verified in both directions: with the hook, 121 distinct descriptions across
121 pages. With the `hooks:` key removed, 1 across 121, and the assertion
fails.

This guide no longer uses the hook. On 30 November 2026 a test build under
Zensical, the successor the Material for MkDocs team is building, produced a
site with one shared meta description and no standfirsts, because Zensical does
not run MkDocs hooks; the same crawl gate caught it. The same logic now runs in
`fieldguide build` (`src/fieldguide/standfirst.py`), which writes the summary
into each page as its `description` and its standfirst, and `build --check`
fails if either drifts from the summary. The lesson carries over: logic that
lives in one generator's extension point moves with that generator, and logic
that writes the source survives a change of generator.

**What you built.** An audited index, a field with three readers instead of
zero, and a gate that fails if the wiring is removed.

## Reference

### What to audit in a search index

| Question | How |
|---|---|
| How big is it? | File size; it is downloaded by every searching visitor |
| What granularity? | Entries per page |
| Which fields are matchable? | The keys on an entry |
| Is page metadata in it? | The step 3 comparison |
| Are code samples in it? | Search for an identifier only present in a fence |
| Are generated pages in it? | They may dominate results while saying nothing |

The last row is worth checking on any corpus with stubs or auto-generated
indexes. When this guide still had forty placeholder pages, they were a third
of a 121-page index, competing with real content.

### The three findability mechanisms

| Mechanism | Serves | Fails when |
|---|---|---|
| Navigation | Browsers who do not know the vocabulary | Deep or inconsistent hierarchies |
| On-site search | Readers who know roughly what they want | The index lacks the text they will type |
| External search | Readers who start on a search engine | See [SEO for docs](seo-for-docs.md) and [GEO](geo.md) |
| Assistant retrieval | Readers who ask a question | See [RAG](rag.md) and [chunking](chunking.md) |

Developers and AI assistants are the second and fourth. They share an index-quality
problem and differ in what they do with the results.

### What makes a page findable on-site

| Factor | Why |
|---|---|
| Headings that name what a reader would type | Headings are the index's unit |
| A summary in the body | What a reader would type is often the summary, not the prose |
| Real terms rather than internal names | Your search cannot match a word nobody uses |
| Synonyms somewhere on the page | [Lexical](vector-stores.md) search has no concept of similarity |
| Code identifiers present as text | So searching a flag name finds the page |

The synonym row is the one lexical search makes unavoidable. A page about
`access token` does not match a search for "API key" unless the string "API
key" appears on it, which is a reason to name deprecated terms once on the page
rather than purging them.

### Index size

| Corpus | Index | Consequence |
|---|---|---|
| ~120 pages, section-level | ~1.1 MB | Noticeable on a slow connection |
| ~1,000 pages | ~10 MB | Prohibitive; use a hosted search |

Material supports prebuilding and compressing the index, and beyond roughly a
thousand pages the answer is a hosted search service rather than a client-side
one. Knowing the crossover exists, and where yours sits, is the point.

## Building it for real

The golden path audits one site's built index, once, for one field. A real
documentation site has several products and versions, an index that grows every
release, readers whose vocabulary drifts from yours, and a search box that
nobody is assigned to. These are the questions a team running search has to
answer, with the answer this guide would give.

**Engine choice: client-side, chunked static or hosted?** Start with the
client-side search your generator ships, and measure the index size every
release. When the download becomes noticeable on a slow connection, move to a
chunked static index if you want to stay on static hosting. Move to hosted
search when you need query logs, synonym lists or results filtered by
permission, not before.

**Versions: how should search treat several versions of the same page?** Scope
results to the version the reader is viewing by default, with an explicit
control to widen the search. Never mix versions in one unlabeled result list;
two near-identical titles with different answers is worse than one result. See
[versioning](versioning.md).

**Vocabulary: where do synonyms live?** On the page first. Put a deprecated or
common alternative name in the text once, where lexical search will find it, and
record the mapping in the [style guide](style-guide.md). Use an engine-level
synonym list only for terms that cannot reasonably appear on the page, and take
its entries from search logs rather than from guesses.

**Ranking: how much should you tune it?** Little. Weight titles and headings
above body text, demote or exclude generated index pages and stubs, and stop
there. Pin a result by hand only for a few high-volume queries, with a written
reason and an owner, because pinned results go stale silently when pages move.

**Testing: how do you know a change helped?** Keep a short list of real queries,
each with the page that should come first, and run it against the built index in
[CI](documentation-ci.md). Take the queries from logs where you have them. A
hand-written list is a start, and [retrieval
evaluation](retrieval-evaluation.md) explains why it is not a measurement until
real queries replace it.

**Several products: one search box or many?** One, across all public
documentation, with the product as a filter and as a label on every result.
Readers do not know which site holds the answer, and a search that only covers
one property sends them to a general search engine instead.

**Privacy: what happens to readers' queries?** Decide on purpose. A client-side
index logs nothing, which is private and leaves you blind. A hosted service
records queries on a vendor's servers, which needs a retention setting and a
line in your privacy notice. Readers paste tokens and hostnames into search
boxes, so store aggregates, not transcripts.

**Ownership: who owns search quality?** The documentation team, with the index
treated as a build output it is responsible for. The engine may belong to a
platform team, but what goes into the index, how results are titled and which
queries fail are content decisions. A search box with no owner degrades one
release at a time.

**Assistants: should search and the assistant share an index?** Share the
corpus, the [metadata](metadata.md) and the section boundaries, and keep
separate indexes tuned for each, since a person scanning results and a model
reading passages want different units. Evaluate both against the same real
questions so a fix to one is checked against the other.

## Explaining it to your team

**Lead with the index as an artifact.** "I treat the search index as something
I am responsible for rather than a feature the generator provides. It is a JSON
file; you can open it and find out what is actually matchable. On this corpus
it was 1.1 MB, section-level at about ten entries per page, and missing the one
field I most wanted searchable."

**The follow-up is what you found**, and the number is the answer: 72 of 73
page summaries were absent from the index, because front matter is not page
content. The fix gave one field three readers, the page body, the search index
and the meta description, and the CI gate reads the built output because a
hook's unit tests pass whether or not it is wired in.

**The tradeoff to name.** Putting the summary in the body means every page
opens with a sentence that partly repeats its title, which is a small cost in
polish for a large gain in findability. And it is a client-side index, so
everything that improves matching also grows a file every searching visitor
downloads. At this corpus size that trade is clearly worth it; at ten times the
size it is not, and the answer becomes hosted search.

**One sharper point.** Your heading structure is your search granularity. The
index here is section-level at roughly ten entries per page, so a vague heading
is a bad search result, and the heading-level work that an accessibility audit
produces improves search at the same time. Those are usually treated as
unrelated chores.

## Putting it into practice

**The work product.** An audit of your own index with numbers: size, granularity,
and one concrete thing you found missing and fixed.

**Three things to do, in order:**

1. Open `site/search/search_index.json` and run steps 1 and 2. Most people
   have never looked.
2. Run the step 3 comparison for your most important metadata field. Be
   careful how you test it; my first attempt produced a plausible wrong number.
3. If you fix it with a hook, add the CI assertion from step 6. Otherwise one
   `mkdocs.yml` edit silently reverts the whole thing.

**How to tell it is working.** `docpack` exposes its corpus
through an [MCP](mcp.md) server with a BM25 index, recorded as a partial demonstration of
this concept, and its [retrieval evaluation](retrieval-evaluation.md) caught `summary` being unindexed
there too. The same defect existed in this guide, which is the part worth telling. I
wrote the page about metadata having no readers while shipping a field with no
readers, and found it by auditing the index. Every page now carries its own
description, with a gate proving it.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Ambient
  Findability](https://www.oreilly.com/library/view/ambient-findability/0596007655/),
  Peter Morville, O'Reilly Media, 2005. The book that made findability a design
  goal. Read the opening chapters for the framing; the technology examples have
  dated.
- [Information Scent: How Users Decide Where to Go
  Next](https://www.nngroup.com/articles/information-scent/), Raluca Budiu,
  Nielsen Norman Group, 2020. A short explanation of information scent and
  foraging, and why labels and snippets decide whether the right result gets
  clicked.
- [Setting up site
  search](https://squidfunk.github.io/mkdocs-material/setup/setting-up-site-search/),
  Material for MkDocs, Martin Donath, undated. The configuration of the
  client-side index this page audits, including what it puts in
  `search_index.json`.
- [Pagefind](https://pagefind.app/), Pagefind project, undated (version 1.6.0
  shown). A chunked static search index, and a concrete answer to what to do
  when a single client-side index file gets too large.

## Related

- [Metadata for navigation and retrieval](metadata.md), the fields this indexes
- [Chunking](chunking.md), the same granularity question for assistants
- [SEO for documentation](seo-for-docs.md), the external-search half
- [Search log analysis](search-log-analysis.md), finding out what readers actually type
