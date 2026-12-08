---
title: Metadata for navigation and retrieval
summary: "Two audiences read your front matter, they want different fields, and a field with no reader is already wrong."
description: "Two audiences read your front matter, they want different fields, and a field with no reader is already wrong."
diataxis: explanation
audience: developer
concept: metadata
tags: [ia, core]
---

# Metadata for navigation and retrieval

*Two audiences read your front matter, they want different fields, and a field with no reader is already wrong.*

`core` · difficulty 2 · 3h

> Tagging content so navigation, search and AI retrieval can all find the right page.

**Prerequisites:** [Content models](content-model.md)

**Leads to:** [Agent-ready content](agent-ready-content.md), [Documentation for partners and internal teams](partner-documentation.md), [Findability and search design](findability.md), [SEO for documentation](seo-for-docs.md), [Structured data and JSON-LD](structured-data.md)

## What it is

The structured data attached to each page, usually in front matter. It is worth
stating precisely: metadata **for both navigation and machine retrieval**. Those are two audiences with different
needs, and a single field set rarely serves both well.
Typical fields include the [Diátaxis](diataxis.md) type, an owner, and a date that [freshness monitoring](freshness-monitoring.md) reads, and the retrieval fields end up as filters in a [vector store](vector-stores.md).

Navigation metadata answers "where does this page belong and what do I call
it in a sidebar". Retrieval metadata answers "which subset of the corpus
should a query search". They overlap and they are not the same, and the
mistake is designing one and assuming it covers the other.

## Overview

A documentation page carries more than its prose. Somewhere it records what kind
of page it is, who it is for, which product version it describes, who owns it
and when it was last checked. That record is metadata. Every system that does
more with pages than display them depends on it: the sidebar that groups them,
the search that filters them, the freshness report that flags them and the
retrieval system that decides which passages an assistant may use.

**The discipline is much older than documentation sites.** Libraries built
catalog records long before the web, and the web inherited that work as
standards such as Dublin Core, a small vocabulary of properties like title,
creator, subject and date. Schema.org later did the same for web pages that
search engines read, including a type for technical articles with properties
such as prerequisites and proficiency level. Docs-as-code tools brought metadata
into the source file itself, as front matter at the top of each page. Hugo, for
example, accepts it as YAML, TOML or JSON, reserves fields such as title, date
and weight, and puts custom fields under a separate key.

**This page divides metadata by its reader, not by its format.** Navigation
metadata serves people moving through a site: a label, a position, a section.
Retrieval metadata serves machines selecting content: page type, audience,
version, component. The two overlap in a few fields, such as title and summary,
and diverge everywhere else. A team that designs one and assumes it covers the
other ends up with a tidy sidebar and a search that cannot be filtered, or the
reverse.

**Retrieval raised the stakes.** When a page is split into [chunks](chunking.md)
for a [vector store](vector-stores.md), each chunk travels without the page
around it. Vector databases filter on key-value metadata attached to each
record, so a filter on version or audience only works if those fields were
copied onto every chunk. Page-level fields that are not carried down simply stop
existing at query time, which is why filtered search often works in a prototype
and fails in production.

**The hard problem is keeping fields true, not adding them.** A field nobody
reads is never checked, and a field never checked drifts. Defaults get copied,
generators write placeholders, and the field stays fully populated with legal
values that are wrong. The guide's rule is that every field needs a named
consumer before it is added, and that anything derivable, such as a heading
trail or a last-modified date, should be computed at build time instead of
stored.

**Metadata sits between two neighboring ideas.** A [content
model](content-model.md) defines which types of content exist and what fields
each type has. A [taxonomy](taxonomy.md) supplies the controlled values those
fields draw from. Metadata is where both are applied to a specific page. When it
works, it feeds [findability](findability.md), [structured
data](structured-data.md) for search engines, and [freshness
monitoring](freshness-monitoring.md) from the same few fields.

**Compared with the alternatives, explicit metadata is cheap and brittle.**
Inferring page type or audience from the text with a classifier avoids author
effort and produces guesses that are hard to audit. Encoding facts in the file
path is reliable but makes them expensive to change, because paths become URLs.
Explicit fields in front matter are reliable only while something reads and
validates them.

**The limits are human and mechanical.** Every required field is a small tax on
every contributor, so the honest number of fields is small. Front matter also
has to be valid YAML for every tool that reads it, and some site generators are
more forgiving than a real parser, so broken metadata can build cleanly and fail
silently elsewhere.

**For documentation teams, metadata is the cheapest lever on AI readiness.** A
corpus with a few accurate, consumed fields can be filtered, versioned, audited
and safely retrieved. A corpus with many decorative fields cannot, and it looks
as if it can.

## How this applies to your role

This matters because retrieval metadata is the new half, and most corpora do
not have it.

Navigation metadata is well understood: a title, a position, a section. It has
existed as long as documentation sites have. Retrieval metadata is what makes a
filtered search possible, what lets a chunk carry its context into a vector
store, and what an assistant uses to decide where to look. Naming both together is a reminder that the second is a separate design
problem.

The uncomfortable part, and the subject of the golden path, is that adding
fields is easy and keeping them true is not. A field written by a generator and
read by nothing will be wrong within weeks, and nothing will report it.

## The golden path

Audit a real corpus's metadata, find the field that is lying, and work out why
nobody noticed. About thirty minutes.

**Step 1: measure coverage, not existence**

```
121 pages

field        pages  coverage
title          121      100%
summary        121      100%
diataxis       121      100%
audience       121      100%
concept         64       52%
tags           64       52%
generated      53       43%
```

Coverage is the first question because an optional field cannot be built on. A
filter on `tags` here would silently exclude 47 percent of the corpus, and the
result would look like a retrieval problem rather than a metadata problem.

**Step 2: check that the populated fields are true**

Full coverage is necessary and not sufficient. Split each field's values by
whether the page was generated:

```
generated pages by diataxis: {'reference': 53}
hand-written by diataxis:    {'how-to': 22, 'explanation': 46}
```

`diataxis` had 100 percent coverage, three legal values, and was **wrong on 53
pages**. The placeholder generator hardcoded `reference`, so that value meant
"not written yet" while no real page used it.

A filter for [reference documentation](reference-docs.md) would have returned exclusively stubs.

**Step 3: count the readers**

```bash
grep -rn "diataxis" src/fieldguide/*.py hooks/*.py mkdocs.yml
```

```
src/fieldguide/generate.py:144:        "diataxis": "reference",
src/fieldguide/scaffold.py:102:        "diataxis: explanation",
```

Two writers, zero readers. That is the explanation for step 2: nothing
consumed the field, so nothing could notice it was wrong.

**The reader count is the diagnostic.** Write it down for every field you have.
A field with more writers than readers is decoration, and decoration rots.

**Step 4: check the field is even parseable**

```python
m = re.match(r"^---\n(.*?)\n---\n", p.read_text(), re.S)
try:
    yaml.safe_load(m.group(1))
except yaml.YAMLError:
    bad.append(p)
```

```
front matter parses: 75 pages
front matter INVALID: 46 pages
```

Forty-six pages whose front matter no YAML parser could read, because a
generated summary contained an unquoted colon. [MkDocs](mkdocs.md)' own metadata parser is
more forgiving than YAML, so the build was green and the pages looked fine.

The visible symptom was in the wrong place entirely:

```
meta description: A validated curriculum for documentation engineering, ...
```

Every one of those 46 pages fell back to the site description, because its own
`summary` was unreadable. A navigation-and-SEO symptom caused by a
serialization bug, which is why this check belongs next to the metadata work
rather than in the SEO work.

**Step 5: fix all three classes**

| Problem | Fix |
|---|---|
| Unparseable front matter | Serialize with `yaml.safe_dump`, never f-strings |
| A field that lies | Add the honest value: `diataxis: placeholder` |
| A field with no reader | Give it one, so drift fails a build |

```
ok: every page's front matter parses as YAML
all pages by diataxis: {'how-to': 22, 'explanation': 46, 'placeholder': 53}
  FIRES: diataxis is 'refrence', which is not one of [...]
```

**What you built.** A metadata audit that asks all three questions of
metadata health: is it present, is it true, and does anything read it. Most
audits ask only the first.

## Reference

### The two audiences, and what each wants

| Field | Navigation | Retrieval |
|---|---|---|
| `title` | Essential, it is the label | Useful, it is high-signal text |
| `summary` | Sidebar hints, meta description | Essential, it is what a map lists |
| `diataxis` or page type | Section grouping | Essential filter: "how-to only" |
| `audience` | Sometimes a separate route | Essential filter |
| `position` or `order` | Essential | Useless |
| `product_version` | A version switcher | Essential filter |
| `component` or area | Grouping | Essential filter |
| `updated` or `reviewed` | A date in the footer, with caveats | Staleness filter |
| `tags` | Weak; a tag index few people use | Weak unless closed and required |
| `canonical` | Not used | Deduplication across versions |

The asymmetry in the `position` row is the clearest illustration of the two
audiences. Navigation needs ordering and retrieval does not care. Retrieval
needs filters and navigation can live without most of them.

### What a chunk needs that a page does not

When a page is [chunked](chunking.md) for retrieval, each chunk leaves home
without its context. The metadata a chunk has to carry:

| Field | Why the chunk needs it |
|---|---|
| Source page and anchor | So an answer can cite a link a reader can follow |
| Page title | A chunk from the middle of a page has no title of its own |
| Heading trail | Which section this is, so the chunk is placeable |
| Page type and audience | So a filtered query still works at chunk level |
| Version | So a 2.3 chunk is not returned to a 2.4 reader |

Page-level metadata that is not copied onto chunks is metadata that stops
existing the moment retrieval starts, which is the most common reason filtered
search works in a prototype and not in production.

### How many fields

| Count | Outcome |
|---|---|
| Three or four, required, all consumed | Reliable, and the common good answer |
| Eight or more, half optional | Half-populated, nothing depends on it |
| Any number with no consumers | Decorative, and already wrong |

Start from the filter you want and add the field that makes it possible. Fields
added because they seem like good practice are the ones that end up lying.

### Where metadata lives

| Location | Good for | Watch out |
|---|---|---|
| Front matter | Per-page facts authors control | Must be valid YAML; see step 4 |
| A registry or data file | Relationships, ordering, cross-page rules | Must not disagree with the pages |
| Derived at build time | Word count, last modified, heading trail | Cheap, and invisible to source consumers |
| The file path | Section, product area | Encoded in a URL, so expensive to change |

Deriving is underrated. A heading trail, a word count or a reading time
computed at build time cannot drift, because nothing stores it.

## Building it for real

The golden path audits one small corpus with a script and finds a field that is
complete, legal and wrong. Running metadata for real means a schema that many
writers follow, several consumers that depend on it, and values that have to
stay true as pages change. These are the questions to answer, with the answer
this guide would give.

**Schema: where is the list of fields defined?** In one machine-readable schema
file in the repository, with each field's type, allowed values, whether it is
required and which consumer reads it. A wiki page describing fields is not a
schema, because nothing enforces it.

**Validation: when are fields checked?** On every pull request, in
[documentation CI](documentation-ci.md), with a real YAML parser and the schema.
Fail the build on a missing required field, an unknown value or unparseable
front matter. A warning that does not block will be ignored by the second week.

**Vocabularies: who controls allowed values?** The documentation lead, through
the same review as code. Values for audience, page type and component should
come from a closed list kept in one file, which is the practical form of a
[taxonomy](taxonomy.md). Free-text values in a filter field produce
near-duplicates that split results.

**Retrieval: how do fields reach the index?** The ingestion step copies
page-level fields onto every chunk, along with the source path, anchor and
heading trail, and stores the schema version. When a field changes on a page,
that page is reindexed in full; see [RAG](rag.md) for the update pattern.

**Change: how do you add, rename or retire a field?** Add a field only with a
named consumer and a backfill plan. Rename by supporting both names for one
release, migrating with a script, then removing the old one. Retire a field when
its last consumer goes, and delete it from pages rather than leaving it to rot.

**Accuracy: how do you know values are still true?** Measure reader count and
value distribution per field, as the Putting it into practice section describes,
on a schedule. A heavy skew toward one value usually means a default is being
copied. For dates, prefer values derived from version control over values typed
by hand.

**Scale: what changes across many repositories or products?** Share the schema
and vocabularies as a versioned package that each repository depends on, rather
than copying them. Product-specific fields live in a clearly marked extension,
so the shared core stays small and every product can be filtered the same way.

**Migration: what happens when you change site generators?** Fields that belong
to the content, such as type, audience and owner, move unchanged. Fields that
belong to the generator, such as ordering keys and layout names, need mapping.
Keeping the two groups separate in the schema makes a
[migration](content-migration.md) far less risky.

## Explaining it to your team

**Take "navigation and machine retrieval" literally.** "Navigation metadata and retrieval
metadata are different field sets. Navigation needs ordering and a label;
retrieval needs filters, and it needs them copied onto every chunk, because a
chunk leaves the page without its context. A corpus with good navigation
metadata and no retrieval metadata looks fine until you put a search in front
of it."

**The follow-up is how you keep it honest**, and the answer is reader count. A
field with more writers than readers will be wrong and nothing will report it.
I had a fully populated, closed-vocabulary field that was wrong on 44 percent
of pages for exactly that reason.

**The tradeoff to name.** Every required field is a tax on contribution
and a thing reviewers have to check, so the right number is small. The pressure
runs the other way, because each new filter suggests a new field, and the way
to resist it is to require a named consumer before adding one.

**One sharper point.** Check that your front matter is valid YAML. MkDocs'
metadata parser is more forgiving than YAML, so an unquoted colon builds
cleanly and is invisible to every tool using a real parser. I shipped 46 such
pages, and the only visible symptom was their meta descriptions falling back to
the site default. Four lines of check, and it is the cheapest
[AI-readiness](agent-ready-content.md) work available.

## Putting it into practice

**The work product.** A metadata audit of a corpus you own: coverage per field,
value distribution per field, and reader count per field.

**Three things to do, in order:**

1. Print coverage and value distribution for every field in your corpus. Heavy
   skew toward one value usually means a default is being written somewhere.
2. Count readers for each field. Anything with none is either removable or
   needs a consumer.
3. Parse all your front matter with a real YAML parser. This takes four lines
   and finds something more often than it should.

**How to tell it is working.** `docpack` carries metadata
through into its retrieval artifacts, so each chunk keeps its source, heading
trail and page type, and `summary` is indexed for search after an evaluation
showed it was being ignored. The more useful story is the audit above: a field
at 100 percent coverage, legal values, zero readers, wrong on 44 percent of
pages, and the serialization bug underneath it.

## Further reading

Each source was opened and checked on 30 November 2026.

- [DCMI Metadata
  Terms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/),
  Dublin Core Metadata Initiative Usage Board, issued January 2020. The
  long-standing general vocabulary for describing resources. Useful as a check
  on field names before inventing your own.
- [TechArticle](https://schema.org/TechArticle), Schema.org, development version
  30.1, September 2026. The schema.org type for technical articles, including
  properties for prerequisites and proficiency level that map onto common front
  matter fields.
- [Front matter](https://gohugo.io/content-management/front-matter/), Hugo
  Authors, last updated November 2026. A clear reference for how a site
  generator reads front matter: formats, reserved fields and where custom fields
  belong.
- [Filter by
  metadata](https://docs.pinecone.io/guides/search/filter-by-metadata), Pinecone
  documentation (undated). How a vector database filters records on metadata,
  which shows why fields must be copied onto every chunk.

## Related

- [Taxonomy and controlled vocabularies](taxonomy.md), which constrains the values
- [Content models](content-model.md), which declares the fields
- [Chunking](chunking.md), where retrieval metadata has to be carried
- [Findability and search design](findability.md), what the filters are for
