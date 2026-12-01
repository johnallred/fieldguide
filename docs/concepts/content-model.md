---
title: Content models
summary: "A schema for your content, judged by the specific lies it makes impossible."
description: "A schema for your content, judged by the specific lies it makes impossible."
diataxis: explanation
audience: developer
concept: content-model
tags: [ia, core]
---

# Content models

*A schema for your content, judged by the specific lies it makes impossible.*

`core` · difficulty 2 · 4h

> Defining the types of content your team writes and the fields each one must carry.

**Prerequisites:** [Information architecture](information-architecture.md)

**Leads to:** [Agent-ready content](agent-ready-content.md), [Content lifecycle and governance](content-lifecycle.md), [Localization and translation pipelines](localization.md), [Metadata for navigation and retrieval](metadata.md), [Single-sourcing and content reuse](single-sourcing.md), [Taxonomy and controlled vocabularies](taxonomy.md), [Templates and scaffolding](templates-scaffolding.md), [Transforming content as data](content-data-transformation.md)

## What it is

A schema for your content: what kinds of page exist, what fields each kind
carries, which of those fields are required, and which draw from a
[closed vocabulary](taxonomy.md). In a [docs-as-code](docs-as-code.md) project it usually lives in
front matter plus a validator.
When a rule spans fields or pages, a schema alone cannot express it, and it becomes a [custom linter](custom-linters.md).

The way to judge one is not by how elegant the schema is. It is by asking **what
specific lies it makes impossible**, and then checking that each of those lies
actually fails a build. The golden path does exactly that, eleven times.

## Overview

Every documentation set has an implicit model. Writers know that a how-to page
starts with a goal, that reference pages list options, that each page has a
title and a summary. A content model makes that knowledge explicit: it names the
kinds of page, the fields each kind carries, which fields are required, which
take values from a [closed vocabulary](taxonomy.md), and how pages relate. Once
it is explicit, a machine can check it, and a pipeline can rely on it.

**The problem it solves is silent inconsistency.** A corpus without a model
drifts. Summaries go missing, page types are labeled three different ways,
prerequisites point at pages that were renamed. None of this breaks a build, so
none of it is noticed until something downstream depends on the field and
quietly gets nothing. A content model turns those conventions into rules, and a
validator turns the rules into build failures.

The idea grew up in two places. Structured authoring for technical publications
built typed documents with enforced structure; OASIS DITA is the best-known
standard, with topic-oriented document types and mechanisms for extending and
constraining them. Web content strategy applied the same idea to content
management systems, where a content model lists the content types for a project,
their elements and how they relate, so that designers, developers and authors
work from the same structure. Rachel Lovinger's article on the subject is a good
starting point. In a [docs-as-code](docs-as-code.md) project the model usually
lives in front matter, a registry file and a validator, rather than in a CMS.

**A content model has a small number of parts.** Page types say what kinds of
page exist; [Diátaxis](diataxis.md) is a common source for them. Required fields
say what every page must carry. Closed vocabularies restrict a field to a known
list, which is what makes filtering and grouping reliable. Relationships connect
pages, such as prerequisites, and those need rules that span pages, such as "no
cycles" and "every reference resolves". A structural contract can require
sections and a minimum length. And underneath all of it, the serialization has
to be valid, or no other rule can be checked.

**The useful test of a model is what lies it makes impossible.** An elegant
schema that nothing enforces is a convention, and conventions decay. A good
model is judged by listing the specific defects it should prevent (an unknown
page type, a dangling prerequisite, a page nobody registered) and then breaking
a copy of the corpus once per defect to confirm each one fails the build. The
golden path below does exactly that, and finds the defect class the model did
not cover.

**How it is written down is a tradeoff.** JSON Schema on front matter gives
standard tooling and editor support, and validates one page at a time. A linter
with custom rules, such as [Vale](prose-linting.md), fits teams that already run
one, and is also per-field. Rules that span pages (prerequisites resolve, the
graph is acyclic, every page has a registry entry) need code, which is why many
documentation teams end up with a small validator module and use schemas only
for the per-page parts. Rules that span fields within a page become [custom
linters](custom-linters.md).

**Its limits are the limits of what can be checked.** A model can require a
summary and cannot make it a good one. It can require a page type and cannot
stop an author choosing the wrong one. And an optional field is absent often
enough that nothing can depend on it, so a model full of optional fields is a
model that has decided not to use them.

**For documentation work, it is the most load-bearing decision in the corpus.**
Navigation, [metadata](metadata.md) for retrieval, section-aware
[chunking](chunking.md), [single-sourcing](single-sourcing.md), generated
indexes such as [`llms.txt`](llms-txt.md) and every [agent-ready
content](agent-ready-content.md) technique read fields from the model. When the
model is weak, those failures look like a bad retriever or a bad template, and
the real cause is a schema nobody enforced.

## How this applies to your role

Content modeling comes first in information architecture work, ahead of
taxonomy and metadata, which is the right order: the
model is the thing the other two attach to.

The reason it is engineering rather than documentation theory is that a model
without a validator is a convention, and conventions decay silently. Every
corpus has a [style guide](style-guide.md) saying how pages should be structured. Very few can
tell you which pages currently violate it.

It is also the foundation of everything in the
[AI-ready](agent-ready-content.md) category. Filtering retrieval by page type,
[chunking](chunking.md) by section, assembling an [`llms.txt`](llms-txt.md) by audience: all of those read
fields. If the fields are optional, inconsistent or unparseable, none of it
works, and the failure looks like a bad retriever rather than a bad schema.

## The golden path

Take a real content model and attack it. Eleven defects, one at a time, and
check what survives. About forty minutes.

**Step 1: the model under test**

This guide's own registry is a content model with a validator. Its closed
vocabularies and its page contract:

```python
TIERS      = ("core", "supporting", "context")
PROVENANCE = ("quoted", "derived", "adjacent")
STATUSES   = ("planned", "drafted", "complete")

REQUIRED_SECTIONS = (
    "What it is", "How this applies to your role", "The golden path",
    "Reference", "Explaining it to your team", "Putting it into practice",
)
MIN_COMPLETE_WORDS = 450
```

Plus structural rules: every concept needs at least one `demanded_by` entry,
prerequisites must resolve to real concepts, and the prerequisite graph must be
acyclic.

**Step 2: attack the vocabularies and the graph**

Mutate a copy of the registry, once per defect, and record where each is
caught:

```python
def attempt(label, mutate):
    data = copy.deepcopy(base)
    mutate(data)
    Path("mutated.yaml").write_text(yaml.safe_dump(data, sort_keys=False))
    try:
        registry = load_registry(Path("mutated.yaml"))
    except RegistryError as e:
        print(f"  CAUGHT at parse  {label}")
        return
    findings = validate_against_tree(registry, Path("docs"))
    print(f"  {'CAUGHT at check' if not findings.ok else 'MISSED'}  {label}")
```

```
  CAUGHT at parse  tier outside the vocabulary
  CAUGHT at parse  status outside the vocabulary
  CAUGHT at parse  provenance outside the vocabulary
  CAUGHT at parse  prerequisite that does not exist
  CAUGHT at parse  prerequisite cycle
  CAUGHT at parse  duplicate concept id
  CAUGHT at parse  concept with no demanded_by
```

Seven for seven, all at parse time, with messages that name the offender:

```
concepts[5] (metadata): tier must be one of ['core', 'supporting', 'context']
prerequisite cycle: content-model -> metadata -> content-model
duplicate concept id 'metadata'
```

**Step 3: attack the page contract**

The remaining defects are about the relationship between the registry and the
files, so they are caught later, by a validator that reads both:

```
  CAUGHT at check  complete concept, page deleted
  CAUGHT at check  complete page truncated below 450 words
  CAUGHT at check  complete page missing a required section
  CAUGHT at check  an orphan page with no concept
```

Four for four. Note the last one: a page nobody registered is as much a model
violation as a registry entry with no page. A model that only validates in one
direction lets the corpus grow pages that no index knows about.

**Step 4: find the defect the model did not cover**

Eleven caught is a good result, and it is not the interesting part. The
interesting part is what was missing from the list.

Parse the front matter of every page with a real YAML parser:

```python
for p in sorted(Path("docs").rglob("*.md")):
    m = re.match(r"^---\n(.*?)\n---\n", p.read_text(), re.S)
    if not m:
        continue
    try:
        yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        bad.append(p)
```

```
front matter parses: 75 pages
front matter INVALID: 46 pages
```

Forty-six of 121 pages had front matter that **no YAML parser could read**. The
placeholder generator assembled it with f-strings, so the generated summary
read `summary: Outline only: Measuring AI answer quality is ...` and the
unquoted colon started a mapping.

Every check above passed on that corpus. The build passed too, because [MkDocs](mkdocs.md)'
own metadata parser is more forgiving than YAML. The visible consequence was
silent:

```
meta description: A validated curriculum for documentation engineering, ...
```

The page's own `summary` was unreadable, so the description fell back to the
site default on all 46 pages.

**Step 5: fix the cause, not the pages**

```python
def _front_matter(title, summary, audience="new-user"):
    data = {"title": title, "summary": summary, "diataxis": "reference",
            "audience": audience, "generated": True}
    body = yaml.safe_dump(data, sort_keys=False, default_flow_style=False)
    return f"---\n{body}---\n\n"
```

```
front matter parses: 118   invalid: 3
```

The remaining three were hand-written pages with the same mistake, including
this one's own summary. Quote them, and add the check so the class cannot
return:

```
ok: every page's front matter parses as YAML
```

**What you built.** A set of attacks on a content model. A content model is
judged by the lies it prevents, and
the useful question about any model is which lie is still possible. This one
prevented eleven and was blind to the twelfth, which was the one that
mattered most for machine readability.

## Reference

### The parts of a content model

| Part | Example here | Enforced by |
|---|---|---|
| Page types | `diataxis: tutorial / how-to / reference / explanation` | Closed vocabulary |
| Required fields | `title`, `summary`, `diataxis`, `audience` | Parse-time check |
| Closed vocabularies | `category`, `tier`, `status` | Membership test |
| Relationships | `prerequisites`, acyclic | Graph check |
| Structural contract | Seven required sections, 450 words | File check |
| Both-directions coverage | No page without a concept, no concept without a page | File check |
| Serialization validity | Front matter parses as YAML | The check added in step 5 |

The last row is the one most models omit, and it is the cheapest of all of
them.

### Where each class of defect is caught

| Caught at | Defects |
|---|---|
| Parse | Vocabulary violations, dangling references, cycles, duplicates, missing required fields |
| Validation against files | Status disagreeing with reality, contract violations, orphan pages |
| Build | Nothing structural; the build is not your content model |
| Never, without the step 5 check | Front matter that is not valid YAML |

### How to write the model down

| Option | Good for | Cost |
|---|---|---|
| A data file plus a validator | A corpus with structure worth enforcing | You write the validator |
| JSON Schema on front matter | Standard tooling, editor integration | Awkward for cross-page rules |
| A linter with custom rules | Teams already running [Vale](prose-linting.md) | Rules are per-field, not relational |
| A documented convention | Nothing; it decays | Zero to write, high to maintain |

Cross-page rules are the deciding factor. A schema validates one page at a
time, so prerequisite resolution, cycle detection and orphan detection need
code. That is why this guide's model is a Python module rather than a JSON
Schema.

### Designing one for a real corpus

| Question | Why it matters |
|---|---|
| What page types exist, really? | Count what you have before inventing categories |
| Which fields would change a reader's path? | Those belong in navigation |
| Which fields would filter a retrieval query? | Those belong in [metadata](metadata.md) |
| What is required versus optional? | An optional field is absent half the time, so nothing can depend on it |
| What vocabulary is closed? | Open vocabularies drift; see [taxonomy](taxonomy.md) |
| What relationships exist between pages? | These need code, not a schema |

The fourth row is the one with teeth. A field that is optional is a field your
pipeline cannot rely on, so "optional metadata" is usually a decision not to
use it for anything.

## Building it for real

The golden path attacks one model, owned by one author, over one corpus, with
the validator already written. A real content model is shared by many writers,
changes as the product does, feeds several consumers and has existing content
that does not fit it. These are the questions that come up, with the answer this
guide would give.

**Starting: how do you design a model for an existing corpus?** Inventory before
you invent. Sample the pages you have, list the types they actually are and the
fields they actually carry, and design the model from that, adding only the
fields a consumer will read. A model designed in a workshop without an inventory
produces categories nobody can apply consistently.

**Enforcement: where should the model be checked?** In three places, with one
validator: an editor or pre-commit hook for fast feedback, [documentation
CI](documentation-ci.md) as the gate that blocks a merge, and the build, which
should refuse to publish a page the model rejects. Parse front matter with a
strict YAML parser in CI, because site generators are often more forgiving than
the data format, and that forgiveness hides broken fields.

**Evolution: how do you change the model without breaking the corpus?** Version
it, and change it in two steps. First add the new field or value as optional,
backfill every page with a script, and only then make it required in a separate
change. Never rename a vocabulary value in place; add the new one, migrate, then
remove the old. [Python for content](python-for-content.md) covers the
scripting.

**Required or optional: how do you decide?** A field is required if any consumer
depends on it, and dropped if none does. Optional fields are where models rot:
they are absent often enough that nothing can rely on them, and present often
enough that nobody removes them. When in doubt, leave the field out until a
consumer needs it.

**Vocabularies: who controls the closed lists?** One owner, usually the
documentation lead, with changes made by pull request to the file that holds the
list. Keep the list in one place that both the validator and the site read.
[Taxonomy](taxonomy.md) covers how to keep the terms themselves from drifting.

**Consumers: how do you avoid breaking the tools that read the model?** Treat
the model as an interface. List every consumer (navigation, search, the
retrieval pipeline, generated indexes, analytics) and give each a test that runs
on a model change. Announce breaking changes the way you would for an API, and
prefer additions to changes.

**Migration: what about content that cannot meet the model yet?** Mark it
explicitly, with a status such as draft or legacy that the validator knows,
rather than exempting it silently. Track the count and drive it down. A list of
exemptions that only grows is a second, unwritten model.

**Coverage: how do you know what the model misses?** Do what the golden path
does: list the defects it should catch, break a copy of the corpus once per
defect, and record where each is caught. Repeat it whenever the model changes,
and add a case each time a defect reaches production. The most valuable result
is always the defect nobody listed.

## Explaining it to your team

**Lead with lies, not schemas.** "I judge a content model by the specific lies
it makes impossible. On this guide's own registry I could not mark a concept
complete without a page, could not add a prerequisite that does not exist,
could not create a cycle, and could not ship a complete page under 450 words or
missing a required section. Eleven defect classes, each one a failing build."

**The follow-up is about contributor friction**, and the honest answer is that
every required field is a tax and the right number is small. Four required
fields that everything depends on beats twelve that half the corpus omits,
because an optional field cannot be built on.

**The tradeoff to name.** Cross-page rules need code, which means your
content model becomes software you maintain, with its own tests and its own
bugs. My own validator had a counting bug that double-reported demonstrations
and a generator that emitted invalid YAML for 38% of the corpus. A model with a
validator is better than a convention, and it is not free.

**One sharper point.** Front matter is the
machine-readable half of a page, and almost nobody checks that it parses.
MkDocs' metadata parser is more forgiving than YAML, so a page with an
unquoted colon builds cleanly and is invisible to every tool that uses a real
parser. I shipped 46 such pages. That check is four lines and it is the
cheapest AI-readiness work available, because a corpus that cannot be parsed
cannot be filtered, chunked or retrieved.

## Putting it into practice

**The work product.** A content model with a validator, plus the list of defects it
catches, each with a test.

**Three things to do, in order:**

1. Run step 4 against a corpus you own. Parse every page's front matter with a
   real YAML parser and count the failures. This finds something surprisingly
   often.
2. Write down the lies your current model prevents. If the list is short or you
   cannot name one, you have a convention rather than a model.
3. Pick the most consequential lie that is still possible and make it fail. One
   check, with a test that proves it fires.

**How to tell it is working.** `docpack` validates five
required front-matter fields, two of them closed vocabularies, and
`docpack docs --check` rejects a page that breaks them. This guide's registry adds the relational rules a
per-page schema cannot express. The part worth explaining to your team is
step 4: the model that caught eleven things and missed the twelfth, and how
the twelfth was found.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Content Modelling: A Master
  Skill](https://alistapart.com/article/content-modelling-a-master-skill/),
  Rachel Lovinger, A List Apart, 2012. A short, clear introduction to what a
  content model is and how it connects design, development and authoring in a
  CMS project.
- [Darwin Information Typing Architecture (DITA) Version 1.3 Part 0: Overview
  Plus Errata
  02](https://docs.oasis-open.org/dita/dita/v1.3/dita-v1.3-part0-overview.html),
  OASIS DITA Technical Committee, Robert D. Anderson and Kristen James Eberlein
  (editors), 2018. The entry point to the main structured-authoring standard,
  worth reading for how it types, extends and constrains documents.
- [What is a schema?](https://json-schema.org/understanding-json-schema/about),
  JSON Schema. The opening of the project's own introductory guide, with a
  worked example of validating a record; the right next step for writing
  per-page rules on front matter.
- [Diátaxis](https://diataxis.fr/), Daniele Procida. The four-part framework
  that many documentation projects use as the page-type vocabulary in their
  content model.

## Related

- [Taxonomy and controlled vocabularies](taxonomy.md), where the closed vocabularies come from
- [Metadata for navigation and retrieval](metadata.md), which fields exist and who reads them
- [Information architecture](information-architecture.md), the discipline this sits inside
- [Agent-ready content](agent-ready-content.md), which depends entirely on this working
