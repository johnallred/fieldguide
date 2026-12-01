---
title: Single-sourcing and content reuse
summary: "Writing a fact once, and the new silent failure that reuse introduces."
description: "Writing a fact once, and the new silent failure that reuse introduces."
diataxis: explanation
audience: developer
concept: single-sourcing
tags: [ia, supporting]
---

# Single-sourcing and content reuse

*Writing a fact once, and the new silent failure that reuse introduces.*

`supporting` · difficulty 2 · 3h

> Writing a fact once and reusing it wherever it appears, so documentation scales across products.

**Prerequisites:** [Content models](content-model.md)

**Leads to:** [Localization and translation pipelines](localization.md), [Multi-platform parity](multi-platform-parity.md)

## What it is

Writing a fact in one place and referencing it everywhere else, rather than
copying it. Three mechanisms, in increasing order of power: **includes**, which
pull a block of text into several pages; **variables**, which substitute a
value such as a version number; and **generation**, which renders many pages
from one template and one data source.
Includes change what a retriever sees as well as what a reader sees, so a reuse change should be followed by a [retrieval evaluation](retrieval-evaluation.md) run.

The reason it is worth a page of its own is that reuse introduces a failure
mode that copied prose does not have. A duplicated paragraph goes stale. A
broken include can make a page disappear, and the build may not mention it.

## Overview

A fact written in five places will eventually be true in four of them.
Single-sourcing is the discipline of writing it once and having every page that
needs it point at that one copy, so a change happens in one place and reaches
every reader. It is less about saving keystrokes than about making inconsistency
impossible by construction.

**It grew up in structured authoring.** Technical publishing teams producing
manuals for many product variants needed reuse long before docs-as-code existed,
and standards such as DITA built it into the markup. In DITA 1.3, an OASIS
standard from 2015, an element with a `conref` attribute is a placeholder for
content defined elsewhere, and `conkeyref` adds a level of indirection through
keys defined in a map. Lightweight-markup toolchains later copied the idea in
simpler forms: Asciidoctor's include directive, reStructuredText's includes and
substitutions, and the snippets extension used with [MkDocs](mkdocs.md).

**The mechanisms differ in what they reuse.** Includes reuse a block of text,
variables reuse a value, and generation reuses a whole page structure from data,
as the reference table sets out. A fourth mechanism, conditional text, keeps
variants for different products or audiences in one source and filters them at
build time. It is powerful and the hardest to review, because the source no
longer reads like any page a reader will see.

**The cheapest reuse is a link.** Before including a block on five pages, ask
whether four of them could link to the one page that owns it. A link keeps one
copy, needs no tooling and shows the reader where the fact lives. Inclusion is
for content the reader genuinely needs in place, such as a prerequisite or a
warning inside a procedure.

**Reuse changes how failures look.** Duplicated text fails slowly and visibly:
copies drift and someone eventually notices a contradiction. Reused text fails
quickly and sometimes silently. What happens when an include target is missing
depends on the tool. Asciidoctor warns and leaves an unresolved-directive line
in the output. The snippets extension only fails the build if `check_paths` is
turned on, and it is off by default. The same edit can therefore break forty
pages, or none visibly.

**Reuse also changes what non-rendering consumers see.** Anything that reads
source rather than built output, such as a retrieval pipeline, a linter or a
translation tool, sees the directive instead of the text unless it expands
includes itself. In an [agent-ready](agent-ready-content.md) corpus, that makes
include expansion part of the pipeline, not a rendering detail.

**The limits are about meaning.** Single-sourcing assumes two passages are the
same thing. Facts, values and procedures often are. Explanations usually are
not, because the right framing depends on the reader and the page. Forcing them
together produces parameterized fragments that serve no page well.

For documentation teams, single-sourcing is the main lever on the cost of
[localization](localization.md), on [multi-platform
parity](multi-platform-parity.md) and on consistency across a large corpus. It
turns content into something closer to code, with the benefits and the
obligations: dependencies, integrity checks and a [content
model](content-model.md) that says what may be shared.

## How this applies to your role

Rarely by name. It is here because so many goals in this work depend on it: a
small team of educators operating with the reach of an organization ten times
larger, or documentation, standards and tribal knowledge turned into tooling,
templates and self-service paths. Both are statements about leverage, and leverage in a documentation
corpus means not writing the same thing N times.

It also decides how expensive your [localization](localization.md) is, since
every duplicated paragraph is translated once per copy, and how coherent your
corpus looks, since N copies of a fact diverge in N directions.

## The golden path

Measure duplication, set up includes, then find the silent failure. About
thirty minutes.

**Step 1: measure what is actually duplicated**

Before adopting a mechanism, find out whether you have the problem. Normalize
prose sentences outside code fences and count the ones that appear on more than
one page:

```python
norm = lambda s: re.sub(r"\s+", " ", s.strip().lower())
seen = collections.defaultdict(list)
for p in sorted(Path("docs").rglob("*.md")):
    # ... skip fenced lines, tables and headings ...
    for s in re.split(r"(?<=[.!?])\s+", prose):
        if len(norm(s).split()) >= 8:
            seen[norm(s)].append(p.name)

dupes = {k: v for k, v in seen.items() if len(set(v)) > 1}
```

When this ran, forty concepts were still generated placeholders:

```
prose sentences (8+ words): 3654
appearing on more than one page: 27

   40 pages: this concept is on the curriculum and the prose is not written yet
   40 pages: everything below comes from the registry, so it is accurate as far
   40 pages: the [page contract](../explanation/the-page-contract.md) applies t
    5 pages: few teams name it; all of them describe the problem it solves.
    4 pages: you will be asked to do it; it is not the centre of the work.
```

Read that carefully, because the top three are not a problem. They appear on 40
pages each because they come from **one generator template**, which is
single-sourcing working correctly: one definition, forty renders, and changing
the sentence changes all forty.

The 5-page and 4-page entries are the real duplication: hand-written sentences
copied between pages. Twenty-seven duplicated sentences out of 3,654 is a low
rate, which is itself the answer for this corpus. Measure before you build.

**Step 2: set up includes**

```bash
mkdir -p ss-demo/docs ss-demo/snippets && cd ss-demo
cat > mkdocs.yml <<'EOF'
site_name: SS
markdown_extensions:
  - pymdownx.snippets:
      base_path: ["snippets"]
      check_paths: true
EOF
printf 'You need Python 3.10 or later and an access token.\n' > snippets/prereqs.md
```

```bash
cat > docs/a.md <<'EOF'
# Install

--8<-- "prereqs.md"

Then run the installer.
EOF
cat > docs/b.md <<'EOF'
# Upgrade

--8<-- "prereqs.md"

Then run the upgrade.
EOF
```

```bash
python3 -m mkdocs build -q
grep -c 'Python 3.10' site/a/index.html site/b/index.html
```

```
site/a/index.html:1
site/b/index.html:1
```

One source, two pages. The prerequisite now changes in one place.

**Step 3: break the include, with the check on**

```bash
printf '# Configure\n\n--8<-- "nonexistent.md"\n' > docs/c.md
python3 -m mkdocs build -q; echo "exit=$?"
```

```
ERROR - Error reading page 'c.md': Snippet at path 'nonexistent.md' could not be found
exit=1
```

Good. A missing include fails the build.

**Step 4: break it again, with the default configuration**

Remove `check_paths: true`, which is **not** the default:

```bash
python3 -m mkdocs build -q; echo "exit=$?"
```

```
exit=0
```

Exit zero. And the page that ships:

```
   page text: ''
```

**Empty.** The missing include was silently dropped, so `docs/c.md` published
with nothing in its body, and the build said nothing at all.

That is the failure mode reuse introduces. A copied paragraph can go stale; a
broken include can delete a page's content, and by default nobody is told.
`check_paths: true` is not an optimization, it is the thing that makes the
mechanism safe.

**What you built.** A duplication measurement and an include, broken twice to
see which configuration notices. Measure duplication before adopting a
mechanism, and when you adopt one, turn on its integrity check in the same
commit.

## Reference

### The three mechanisms

| Mechanism | Reuses | Good for | Cost |
|---|---|---|---|
| Includes | A block of text | Prerequisites, warnings, shared procedures | A page's content can vanish; see step 4 |
| Variables | A value | Version numbers, product names, URLs | Substitution is invisible in source |
| Generation | A whole page | Indexes, API reference, matrices | The generator becomes software you own |

Generation is the most powerful and the most underused. This guide's coverage
matrix, study plan, learning paths and demonstration register are all
generated from one registry, which is why `fieldguide build --check` can fail when a
committed view is stale.

### When reuse is wrong

| Situation | Why copying is better |
|---|---|
| The two pages will diverge | An include forces them to stay identical |
| The shared text is one sentence | The indirection costs more than the duplication |
| The copies have different audiences | Same facts, different framing, is not duplication |
| It is an example | Examples should suit their context |

The first row is the one that bites. An include is a commitment that these
passages are the same thing forever, and when one page needs a variation you
get a parameterized include, then a conditional, and eventually a templating
language inside your documentation.

### What reuse does to the rest of the pipeline

| Concern | Effect |
|---|---|
| [Chunking](chunking.md) | A source consumer sees the include directive, not the text |
| [Localization](localization.md) | Reuse cuts translation cost proportionally; it is the biggest single lever |
| [Link checking](link-checking.md) | Links inside an include resolve relative to the including page |
| [Review](docs-review.md) | A reviewer sees a one-line diff whose effect is on 40 pages |
| [Freshness](freshness-monitoring.md) | An included block's age is not the page's age |

The chunking row deserves attention in an [AI-ready](agent-ready-content.md) corpus. Anything reading
your Markdown source rather than your built HTML sees `--8<-- "prereqs.md"`
instead of the prerequisite, so retrieval pipelines should be built on the
rendered output when includes are in play.

### Integrity checks that are not optional

| Mechanism | Check | Default |
|---|---|---|
| `pymdownx.snippets` | `check_paths: true` | Off, and silent when off |
| Sphinx `.. include::` | Warns on a missing file | On, fails with `-W` |
| Variables | A check for undefined references | Usually absent; write it |
| Generation | Regenerate in CI and fail if output differs | You implement it |

The last row is the one that makes generation trustworthy. Generating pages is
easy; the hard part is guaranteeing that the committed output matches what the
generator produces today, and that is a `--check` mode plus a CI step.

## Building it for real

The golden path measures duplication in one corpus and shows a missing include
passing silently. A real team has shared fragments used by dozens of pages,
several versions, translators, reviewers who see one-line diffs and retrieval
pipelines that read source. These are the questions a team doing reuse for real
has to answer, with the answer this guide would give.

**Choosing: which mechanism for which content?** Variables for values such as
versions, product names and limits. Generation for anything with a regular
structure and a data source, such as reference pages and matrices. Includes for
short procedures, prerequisites and warnings that must appear in place.
Everything else gets a link. Measure duplication first, and adopt only the
mechanism the measurement justifies.

**Layout: where do shared fragments live?** In one directory outside the
navigation, excluded from the site's search index and from any page list, with a
short header comment naming the owner. Generate a where-used report from the
sources so anyone editing a fragment can see which pages it lands on.

**Review: how does a reviewer see the real change?** Make CI list every page
affected by a changed fragment or variable, and link the [preview
deployment](preview-deployments.md) for each. A one-line diff that changes forty
pages should not look like a one-line change in [review](docs-review.md).

**Integrity: what stops a broken reference shipping?** Turn on the strictest
setting each tool has, such as `check_paths` for snippets or warnings-as-errors
for Sphinx, in the same commit that introduces the mechanism. Then also scan the
built output for leftover directive text, because some tools report a missing
include without failing.

**Variation: what happens when one page needs a different version?** Copy the
fragment and let the two diverge. Allow at most one simple parameter, such as a
product name; once a fragment needs conditions, it has stopped being one thing.
Conditional text is worth its cost only for genuinely parallel products, with a
build of every variant in CI.

**Source consumers: how do retrieval and linting see reused text?** Expand
includes and substitute variables before anything reads the content, using the
same code as the site build, and fail if an expansion fails. Add a test that no
directive syntax appears in the retrieval artifacts. See [chunking](chunking.md)
and [content and data transformation](content-data-transformation.md).

**Translation: how does reuse interact with localization?** Translate each
fragment once and reuse the translation, which is where reuse saves the most
money. Keep variables to values that do not change grammar, such as version
numbers; a product name substituted into a sentence may need a different article
or case in another language. See [localization](localization.md).

**Versions: is a fragment shared across documentation versions?** No. Fragments
are versioned with the docs that include them. A prerequisite true for version 3
may be false for version 2, and a fragment shared across versions forces one of
them to be wrong. See [versioning](versioning.md).

**Generators: who maintains them?** Treat a generator as software with an owner,
tests and a `--check` mode that fails CI when committed output differs from what
it produces today. A generator nobody owns turns into the hand-edited pages it
was built to replace.

## Explaining it to your team

**Lead with measurement.** "I measure duplication before adopting a mechanism.
On this corpus, 27 of 3,654 prose sentences appeared on more than one page, and
the biggest clusters were generated from one template, which is reuse working.
The actual hand-copied duplication was tiny, so includes would have added
indirection for very little."

**The follow-up is about the risk**, and this is the strong answer: reuse
introduces a failure copying does not have. With `pymdownx.snippets` at its
default settings, a missing include is silently dropped and the page ships with
an empty body at exit zero. So the integrity check goes in with the mechanism,
in the same commit.

**The tradeoff to name.** An include is a commitment that two passages are
the same thing permanently, and the pressure is always toward parameterizing it
when one page needs a variation. That road ends in a templating language inside
your prose, which is worse than the duplication you started with. Reuse facts
and procedures; do not reuse explanations, which legitimately differ by
audience.

**One sharper point.** Generation is the mechanism people underuse. Includes
reuse a paragraph; generation reuses a page's entire structure, and it is what
makes an index, a coverage matrix or an API reference impossible to leave
stale. It costs you a generator that is real software, and the discipline that
makes it safe is a `--check` mode that fails when committed output has drifted.

## Putting it into practice

**The work product.** A corpus with one reuse mechanism, its integrity check
enabled, and a duplication measurement that justified choosing it.

**Three things to do, in order:**

1. Run step 1 on your own corpus. The number will probably surprise you in one
   direction or the other, and either way it tells you what to do.
2. If you already use includes, check whether path validation is on. For
   `pymdownx.snippets` it is off by default, and off means silent.
3. Find the fact in your corpus that is copied the most times and single-source
   that one. Start with a version number or a prerequisite, not an
   explanation.

**How to tell it is working.** `docpack` single-sources
page summaries through `hooks/seo.py`, so one front-matter field feeds the
page, the meta description and the retrieval artifacts. It now has topic-level
reuse too, and it met the failure mode this page warns about. The allowed
values of its two closed vocabularies became one snippet included in two
pages, with the build set to fail on a missing include. The site rendered it,
but the retrieval artifacts are built from the Markdown, not the site, so every
chunk and the published sources would have carried the include line instead of
the text. The packer now expands includes the same way, a missing snippet
raises, and a test holds the snippet to the vocabularies the code enforces.
Moving the values into the explanation page also lifted the retrieval
evaluation's hit@1 from 65% to 70%. This guide's own generation is the
generation example: sixteen generated pages from one registry, with
`fieldguide build --check` failing in CI when committed output is stale.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Conref
  overview](https://docs.oasis-open.org/dita/dita/v1.3/os/part1-base/archSpec/base/conref-overview.html),
  DITA Version 1.3 Part 1: Base, OASIS, December 2015. The structured-authoring
  model of content reuse, including indirect references through keys, which most
  lightweight tools reinvent in part.
- [Snippets](https://facelessuser.github.io/pymdown-extensions/extensions/snippets/),
  PyMdown Extensions documentation, Isaac Muse, undated. The include mechanism
  this page uses, and the `check_paths` option that makes a missing snippet fail
  the build.
- [Includes](https://docs.asciidoctor.org/asciidoc/latest/directives/include/),
  Asciidoctor Docs, undated. The AsciiDoc include directive, and what happens
  when a target is missing or marked optional.

## Related

- [Content models](content-model.md), which is what generation reads
- [Localization and translation pipelines](localization.md), where reuse pays most
- [Chunking](chunking.md), which sees include directives rather than text
- [Content lifecycle and governance](content-lifecycle.md), the process around all of this
