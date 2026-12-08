---
title: Information architecture
summary: Deciding what the units of your content are, what they are called, and how someone finds the one they need.
description: Deciding what the units of your content are, what they are called, and how someone finds the one they need.
diataxis: explanation
audience: developer
concept: information-architecture
tags: [ia, core]
---

# Information architecture

*Deciding what the units of your content are, what they are called, and how someone finds the one they need.*

`core` · difficulty 2 · 4h

> Deciding how content is modeled, classified and tagged so people can navigate it and machines can retrieve it.

**Leads to:** [Content models](content-model.md), [Diátaxis](diataxis.md), [Knowledge architecture](knowledge-architecture.md), [Landing pages](landing-pages.md)

## What it is

Deciding what the units of your content are, what each unit is called, and how
someone looking for one of them finds it. It is the structural layer underneath
writing: not what a page says, but what the set of pages *is*.
The same structure is what makes content [agent-ready](agent-ready-content.md), because a machine relies on the labels even more than a person does.

Three decisions make up almost all of it. **What is a page?** **What is a page
about, formally, in a way a machine can read?** **How does a reader get from
not knowing to the right page?**

## Overview

A documentation set can be well written page by page and still fail its readers,
because they cannot find the page they need, or find three that each answer part
of the question. Information architecture is the work that prevents that. It
decides what the units of content are, what each is called, and how a reader, or
now a machine, gets from a question to the right unit.

**The discipline grew up with the web.** As sites grew past what a single menu
could hold, practitioners borrowed from library science and from interface
design to organize them. The standard text is Rosenfeld, Morville and Arango's
*Information Architecture*, now in its fourth edition. For most of that history
the audience was a person clicking through a site, and the methods matched: card
sorting, sitemaps, breadcrumbs, menus.

**The three decisions this page names map onto that tradition.** *What is a
page* is the [content model](content-model.md): page types, their boundaries and
their required fields. *What is it about* is classification, done with a
[taxonomy](taxonomy.md) of closed vocabularies. *How is it found* is navigation,
search and filtering, built on [metadata](metadata.md) and the techniques in
[findability](findability.md). Each decision constrains the next, so a weak
content model produces taxonomies that cannot discriminate and menus that hide
the problem.

**Two kinds of structure have to be organized, and they are easy to confuse.**
Hierarchy puts each page in one place, like a folder tree or a sidebar. Facets
classify pages along independent axes such as audience, product and version.
Hierarchy is natural for navigation and breaks down when a page belongs in
several places. Facets handle that case and need disciplined vocabularies. Deep
navigation trees are often a sign that faceting was needed.

**The shift that makes this concept core is a second audience.** A retrieval
system or an [AI assistant](ai-assistants.md) never sees your menu. It matches
passages and carries along whatever context was attached to them. Structure that
exists only as folders and navigation configuration is invisible to it, while
structure recorded in fields and headings survives. The practical rule on this
page follows: if a structural fact matters, it belongs in a field. That rule
also connects information architecture to [agent-ready
content](agent-ready-content.md) and [knowledge
architecture](knowledge-architecture.md).

**Documentation has a specific lineage inside the field.** Topic-based writing
treats each page as a self-contained unit that a reader may land on from search,
without passing through a table of contents. Mark Baker's *Every Page is Page
One* argues this case for technical communication, and frameworks like
[Diátaxis](diataxis.md) supply a small set of page types. Both are answers to
the first decision, what a page is.

**The research methods still matter, and they test different things.** Card
sorting asks people to group content, which reveals the categories they expect.
Tree testing gives people a text-only hierarchy and a task, and measures whether
they find the right place. The first informs a new structure; the second checks
an existing one before anyone builds it. Neither tells you whether a retrieval
system can find a passage, which needs [retrieval
evaluation](retrieval-evaluation.md).

**The limits are mostly organizational.** Structure is cheap to design and
expensive to change, because paths become URLs and categories become habits. A
structure designed by one team rarely matches how readers or other teams think,
which is why categories like "advanced" or "misc" appear. Information
architecture cannot fix pages whose content is wrong. It can only make wrong
pages easier to find.

**For documentation teams, information architecture is where content work and
retrieval work meet.** Good structure helps a reader browsing the sidebar, a
search engine indexing the site, and an assistant filtering by audience and
version, from the same few decisions. Poor structure makes each of those depend
on the prose alone.

## How this applies to your role

Information architecture now has two purposes at once: content modeling,
taxonomy and metadata "for both navigation and machine retrieval". That second
half is the whole reason this concept is `core` rather than historical.

For thirty years information architecture meant navigation design: menus,
breadcrumbs, sitemaps, card sorting, where things go so humans can click to
them. That work still exists. But a documentation corpus in 2026 has a second
audience that does not navigate at all. A retrieval system never sees your menu.
An [assistant](ai-assistants.md) answering a developer's question does not traverse your hierarchy;
it matches a fragment of text and returns it with whatever context traveled
alongside. **Structure that only exists in the navigation is invisible to that
reader.**

That is the practical shift, and it is what you deal with on a Tuesday,
whatever your title. The decision that used to be "which section does this page go in"
is now "what does this page declare about itself, such that both a sidebar and a
retriever can act on it". A folder name is a fact about one of those audiences.
A metadata field is a fact about both.

The second reason this is `core`: information architecture is the concept that
makes every later concept in this guide tractable. [Chunking](chunking.md) is a
structural decision. Packaging for [RAG](rag.md) is a structural decision with
embeddings attached. [llms.txt](llms-txt.md) is a navigation artifact for
machines. If the corpus has no structure, all of those are operating on mush,
and no amount of retrieval sophistication recovers from it.

## The golden path

Take an unstructured pile of pages and give it a structure, then prove the
structure is real by querying it. About forty minutes, no dependencies beyond
Python.

**Step 1: make the mess**

This is the realistic starting state: pages that are individually fine and
collectively unnavigable.

```bash
mkdir -p ia-demo/pages && cd ia-demo
cat > pages/install.md <<'EOF'
# Installing the widget CLI
Run `pip install widget`. Requires Python 3.10 or newer.
EOF
cat > pages/rotate-keys.md <<'EOF'
# Rotating an API key
Call `widget keys rotate`. The old key stays valid for one hour.
EOF
cat > pages/why-keys-expire.md <<'EOF'
# Why keys expire
A long-lived credential is a long-lived risk. One hour of overlap is
the shortest window that does not break deployments mid-rollout.
EOF
cat > pages/cli-reference.md <<'EOF'
# CLI reference
`widget keys rotate` rotates the signing key. `widget keys list` lists them.
EOF
cat > pages/first-deploy.md <<'EOF'
# Your first deploy
By the end of this you will have a running widget. Start by installing.
EOF
ls pages/
```

Five pages, one flat folder. A reader asking "how do I rotate a key" has to
read filenames and guess.

**Step 2: decide what a page declares about itself**

This is the actual architecture work, and it takes judgment rather than
typing. For this corpus, three facts are worth declaring: what kind of page it
is, who it is for, and what it is about.

```bash
python3 - <<'PY'
import pathlib, json

# The architecture, written down. Deciding this IS the work; the code below
# just applies it.
MODEL = {
    "install.md":        ("how-to",      "new-user",  ["installation"]),
    "first-deploy.md":   ("tutorial",    "new-user",  ["installation", "deployment"]),
    "rotate-keys.md":    ("how-to",      "operator",  ["keys", "security"]),
    "why-keys-expire.md":("explanation", "operator",  ["keys", "security"]),
    "cli-reference.md":  ("reference",   "developer", ["keys", "cli"]),
}

for name, (kind, audience, topics) in MODEL.items():
    path = pathlib.Path("pages") / name
    body = path.read_text()
    title = body.splitlines()[0].lstrip("# ").strip()
    front = (
        "---\n"
        f"title: {title}\n"
        f"kind: {kind}\n"
        f"audience: {audience}\n"
        f"topics: [{', '.join(topics)}]\n"
        "---\n\n"
    )
    path.write_text(front + body)
print("structure applied to", len(MODEL), "pages")
PY
head -8 pages/rotate-keys.md
```

**Step 3: prove the structure is real by querying it**

Structure you cannot query is decoration. This is the test:

```bash
python3 - <<'PY'
import pathlib, re

def meta(path):
    text = path.read_text()
    block = text.split("---")[1]
    out = {}
    for line in block.strip().splitlines():
        key, _, value = line.partition(":")
        value = value.strip()
        if value.startswith("["):
            value = [v.strip() for v in value[1:-1].split(",")]
        out[key.strip()] = value
    return out

pages = {p.name: meta(p) for p in sorted(pathlib.Path("pages").glob("*.md"))}

print("Q: I am an operator, what should I read about keys?")
for name, m in pages.items():
    if m["audience"] == "operator" and "keys" in m["topics"]:
        print(f"   {m['kind']:<12} {m['title']}")

print("\nQ: I want instructions, not background.")
for name, m in pages.items():
    if m["kind"] in ("how-to", "tutorial"):
        print(f"   {m['kind']:<12} {m['title']}")

print("\nQ: is anything missing?")
kinds = {m["kind"] for m in pages.values()}
topics = {t for m in pages.values() for t in m["topics"]}
for topic in sorted(topics):
    present = {m["kind"] for m in pages.values() if topic in m["topics"]}
    gaps = kinds - present
    if gaps:
        print(f"   {topic}: no {', '.join(sorted(gaps))} page")
PY
```

**What you built.** The same five files answer three questions they could not
answer before, and the third one is the payoff: **the structure found gaps in
the content.** It reports that `installation` has no reference or explanation
page, that `keys` has no tutorial, and eight more besides. Nobody had to notice
any of that by reading.

Two caveats worth holding onto, because this is where a naive coverage check
turns into busywork. Not every gap is a gap: `security` almost certainly does
not need its own tutorial, and a checker that demands all four types for every
topic will generate a backlog of pages nobody wants. And the gaps it found are
only as good as the vocabulary: `topics` here was assigned by hand, so the
report reflects the architecture, not the truth. What the structure gives you is
a question worth asking about each cell, which is still far more than a flat
folder gives you.

## Reference

### The three decisions, and what each one governs

| Decision | Artifact | Governs |
|---|---|---|
| What is a unit of content? | [Content model](content-model.md) | Page boundaries, required fields, what may not be mixed |
| What is it about? | [Taxonomy](taxonomy.md) | The closed vocabularies, their terms, who may add one |
| How is it found? | [Metadata](metadata.md), [findability](findability.md) | Navigation, facets, search, retrieval filters |

### Two kinds of structure, and which audience sees them

| Structure | Humans see it | Machines see it |
|---|---|---|
| Folder layout | Yes, via navigation | Only as a path string |
| Navigation config | Yes | No |
| Front-matter fields | Rarely, as rendered facets | Yes, directly |
| Headings | Yes | Yes, if your [chunker keeps them](chunking.md) |
| Prose that implies structure | Yes | No |

The lesson in that table is the one claim worth remembering from this page:
**structure expressed only as folders and menus does not survive retrieval.**
If it matters, it belongs in a field.

### Vocabulary

| Term | Meaning |
|---|---|
| Content model | The schema a page must satisfy |
| Taxonomy | A controlled set of terms, often hierarchical |
| Facet | One independent axis of classification (audience, product, version) |
| Controlled vocabulary | A closed list; adding a term is a deliberate act |
| Folksonomy | An open tag field. Drifts into `howto`, `how-to` and `How To` within a year |
| Information scent | How well a link predicts what is behind it |
| Card sorting | Research method: users group content, you learn their categories |
| Polyhierarchy | A topic belonging in more than one place at once |

### Where information architecture is usually wrong

| Symptom | Underlying mistake |
|---|---|
| A `misc/` or `advanced/` folder | A category defined by what it is not |
| Pages titled "Overview" in six places | No content model; "overview" is doing four different jobs |
| Navigation six levels deep | Hierarchy used where faceting was needed |
| Search works better than the menu | The structure is in the prose, not in the model |
| Everything tagged `api` | A vocabulary with no discrimination is not a vocabulary |

## Building it for real

The golden path restructures a small corpus once, with a clear owner and no
readers depending on the old URLs. Real information architecture changes slowly,
across teams and products, with search engines, bookmarks and retrieval indexes
all pointing at the current structure. These are the questions to answer, with
the answer this guide would give.

**Ownership: who decides the structure?** One person or a small group owns the
content model and the top-level structure, and changes to either go through
review. Teams own the pages inside their area. Structure decided separately by
each team produces a site that mirrors the org chart rather than the reader's
tasks.

**Evidence: how do you decide on a structure before building it?** Use open card
sorting when the categories are unknown, then tree testing to check the proposed
hierarchy against real tasks. Add [search log analysis](search-log-analysis.md)
for the words readers actually use. Run a [retrieval
evaluation](retrieval-evaluation.md) as well, because a structure that tests
well with people can still give machines nothing to filter on.

**Restructuring: how do you move pages without breaking things?** Redirect every
old URL to its new home in the same change, keep a redirect map in the
repository, and check it with [link checking](link-checking.md) in CI. Reindex
moved pages for search and retrieval. Treat a large restructure as a [content
migration](content-migration.md), with a plan and a rollback.

**Growth: how do you stop the structure decaying as content is added?** Require
every new page to declare a page type and its facet values, validated in
[documentation CI](documentation-ci.md). Review the structure once a year
against analytics and search logs. Categories that collect unrelated pages, or
that nobody visits, are the signal to change.

**Multiple products: one information architecture or several?** One shared
content model and shared facets such as audience and page type, with a product
facet on every page. Product-specific navigation can sit on top. Separate
architectures per product make cross-product search and retrieval inconsistent,
and readers who use two products notice.

**Versions: where do versions fit?** As a facet on every page, not as a separate
tree per release copied by hand. The site can still present a version switcher,
but retrieval needs the version as a field so it can filter; see
[versioning](versioning.md).

**Measurement: how do you know the structure works?** Watch search exits,
zero-result searches and pages reached mostly from external search rather than
navigation, through [docs analytics](docs-analytics.md). For machine readers,
track whether filtered retrieval returns the expected pages. A structure that
readers bypass with search is telling you something.

**Audiences: what about internal or partner content?** Keep audience and access
as fields, enforced at publication and at retrieval, rather than as separate
folders alone. Folder-based separation leaks the moment content is reused or
indexed together, as [partner documentation](partner-documentation.md)
describes.

## Explaining it to your team

**How to explain it.** Do not define the term. Describe a
decision you made and what it cost. "The corpus had a `guides/` folder that
contained tutorials, task instructions and background, so readers mid-task had
to wade through motivation. I split the type out as a declared field rather
than a folder, which meant the navigation and the retrieval filters could both
use it."

**The follow-up is almost always hierarchy versus facets**, and it is the
question that separates people who have done this from people who have read
about it. The answer: hierarchy is for one primary reading order; facets are for
independent axes. Audience, product, version and page type are facets, because
a page has a value on all four simultaneously and no nesting order is right for
every reader. Forcing facets into a tree is the single most common
information-architecture failure, and the symptom is a deep menu with the same
leaf repeated in four branches.

**The tradeoff to name.** Structure costs authoring friction, permanently.
Every required field is a thing a contributor must decide before they can
publish, and every closed vocabulary is an occasional argument about whether a
term should be added. On a corpus of twenty pages that overhead is not worth
paying; the structure is in your head and your head is big enough. The crossover
is somewhere around fifty pages or the second author, whichever comes first.
Saying this before anyone asks shows your team you have counted the cost as
well as the benefit.

**One sharper point.** The strongest version of the "navigation and machine retrieval" point is that
navigation and retrieval have different failure modes, so structure designed
only for one fails the other quietly. Navigation fails visibly: a reader cannot
find the page and complains. Retrieval fails invisibly: a model returns a
plausible wrong chunk and the reader never knows there was a better page. That
asymmetry is why machine-readable structure is now the more urgent half, and it
is a genuinely good thing to say out loud.

## Putting it into practice

**The work product.** A corpus with a declared content model, and something that
queries it. The query is what makes it real: anyone can add front matter.

**Three things to do, in order:**

1. **Run the golden path** and keep the gap-finding script. Twenty lines that
   report "this topic has no reference page" is more useful to your team than any
   diagram of a hierarchy.
2. **Take a real corpus you did not design** and write a one-page audit: what
   the units are, what facets are implicit in the folder names, what is
   mixed that should be split. Your own team's docs, another team's, or an
   open-source project's. The skill being practiced is seeing the structure
   that is already there and unstated.
3. **Add a validator** that rejects a page violating the model, and wire it
   into [documentation CI](documentation-ci.md). The step from "we have a
   convention" to "the convention is enforced" is the one that distinguishes
   information architecture as a practice from information architecture as a
   document nobody reads.

**How to tell it is working.** A diagram of a proposed hierarchy tells you
little; every team has one. A script that reads the real corpus and reports
what is structurally wrong with it, run regularly, with its findings shrinking
over time, means the structure is being worked on content nobody designed,
which is the actual job.

This guide's own `concepts.yaml` is the worked example, recorded on the
[demonstrated](../demonstrated.md) page: 120 units, a closed vocabulary for
category, tier and Diátaxis type, a prerequisite graph with a cycle check, and
every route generated from it rather than hand-maintained. The honest limit is
the third decision. Whether a reader actually gets from not knowing to the
right page is a question about readers, and there are none yet.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Information Architecture, 4th
  Edition](https://www.oreilly.com/library/view/information-architecture-4th/9781491913529/),
  Louis Rosenfeld, Peter Morville and Jorge Arango, O'Reilly Media, 2015. The
  standard book-length introduction to the field. Read it for the vocabulary
  practitioners share.
- [Every Page is Page One: Topic-based Writing for Technical Communication and
  the Web](https://xmlpress.net/publications/eppo/), Mark Baker, XML Press (year
  not shown on the publisher's page). The case for self-contained topics in
  documentation that readers reach through search rather than a table of
  contents.
- [Card Sorting: Uncover Users' Mental Models for Better Information
  Architecture](https://www.nngroup.com/articles/card-sorting-definition/),
  Samhita Tankala and Katie Sherwin, Nielsen Norman Group, February 2024. How to
  run open, closed and hybrid sorts, with guidance on participant numbers and
  limits.
- [Tree Testing: Evaluate Menu Labels and
  Categories](https://www.nngroup.com/articles/tree-testing/), Page Laubheimer,
  Nielsen Norman Group, August 2023. How to check a proposed hierarchy with
  tasks before building it, and what the method cannot tell you.

## Related

- [Diátaxis](diataxis.md), the best-known answer to "what is a unit of content"
- [Content models](content-model.md), the schema layer
- [Taxonomy and controlled vocabularies](taxonomy.md), the naming layer
- [Knowledge architecture](knowledge-architecture.md), what this becomes when the consumers are systems
