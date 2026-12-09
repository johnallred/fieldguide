---
title: Learning paths and curriculum
summary: "A path is a route through a graph rather than a self-contained course, and the gap between those two things is what the reader pays for."
description: "A path is a route through a graph rather than a self-contained course, and the gap between those two things is what the reader pays for."
diataxis: how-to
audience: developer
concept: learning-paths
tags: [edu, core]
---

# Learning paths and curriculum

*A path is a route through a graph rather than a self-contained course, and the gap between those two things is what the reader pays for.*

`core` · difficulty 3 · 5h

> Sequencing content into structured learning paths a reader can follow start to finish.

**Prerequisites:** [Instructional design for developers](instructional-design.md), [Diátaxis](diataxis.md)

**Leads to:** [LMS administration](lms-administration.md), [Workshops and hands-on labs](workshops.md)

## What it is

An ordered sequence through existing content, aimed at one audience and one
outcome. A path adds no new material. It makes two claims about material that
already exists: that this is the right subset, and that this is the right
order.

Both claims are checkable, which is what separates a learning path from a
list of links with a heading, and almost all published learning paths are
lists of links with a heading.

## Overview

A documentation set grows one page at a time, and each page is written to stand
on its own. Readers do not arrive that way. A new hire, a partner engineer or a
developer adopting a product arrives with a job that spans many pages, and with
no way to know which pages matter or in what order. A learning path answers that
by choosing a subset of existing content and putting it in order for one
audience and one outcome.

**The underlying idea is old: skills depend on other skills.** Instructional
design has long modeled a subject as a hierarchy in which some capabilities must
be learned before others make sense. Knowledge space theory, set out by
Jean-Paul Doignon and Jean-Claude Falmagne, made the idea mathematical. It
describes a field as a structure of possible knowledge states, which adaptive
systems such as ALEKS use to work out what a learner knows and is ready for. A
documentation registry with prerequisite links is a modest version of the same
structure: a directed graph of concepts.

**A path is one route through that graph, and the graph is what makes its claims
testable.** The subset claim says the path includes what its audience needs. The
order claim says every step comes after the steps it depends on. With
prerequisites held as data, the order claim is a mechanical check, a topological
sort that fails on a cycle or a step placed too early. The subset claim is
partly mechanical too: count the prerequisites a path relies on but never
teaches. What no check can say is whether the subset is the right one for its
audience.

**There are three ways to sequence a corpus, and they answer different needs.**
A curated path is written by judgment for one audience and omits most of the
corpus on purpose. A generated study plan sorts everything by dependency, which
is complete and too long for anyone to follow. An adaptive path chooses the next
step from what the reader has shown they know, which is powerful and needs
[assessment](assessment.md) data most documentation teams do not have. The
Reference table compares the first two with the [Diátaxis](diataxis.md)
quadrants, which file content by kind and deliberately encode no reading order.

**Paths sit between a single page and a course.** A [quickstart](quickstarts.md)
gets a reader to one result. A path gets them to a capability across several
days, which is why it needs a stated total time and an entry state. A course in
an [LMS](lms-administration.md) adds enrollment, tracking and completion
records. Those are worth adding only when someone needs proof that a learner
finished, as with certification or compliance training.

**The central tension is between closure and length.** A path that teaches every
prerequisite it relies on becomes too long to finish. A path short enough to
finish relies on material it does not teach. Neither failure is visible on a
list of links. The practical resolution is to measure both gaps and state the
untaught prerequisites before step 1, so a reader can decide whether to start
rather than discover the gap partway through.

**Its limits are mostly about evidence and maintenance.** An order consistent
with the prerequisite graph is not necessarily a good order; that needs readers
who finish and show they can do the work. Paths also rot more quietly than
pages. A page can be updated without anyone noticing that a path now points past
a new prerequisite, or at a page that was merged. And a path that is the only
route to much of a corpus is doing navigation work that
[findability](findability.md) should do.

**For documentation work, paths turn a filing system into a curriculum without
new writing.** They make [instructional design](instructional-design.md)
commitments at the scale of a role: an audience, an outcome, an entry state and
an order. They also expose gaps that page-level review cannot see, such as
essential concepts no path reaches. [Learner task
analysis](learner-task-analysis.md) supplies the audiences and outcomes, and
[cognitive load](cognitive-load.md) explains why forward links on a path cost
the reader.

## How this applies to your role

This matters because [Diátaxis](diataxis.md) organizes content by its kind, and a reader
does not arrive with a kind. They arrive with a job.

A corpus sorted into [tutorials](tutorial-design.md), [how-to guides](how-to-guides.md), [reference](reference-docs.md) and [explanation](explanation-docs.md) is
navigable and gives no answer to "I started on Monday, what do I read first".
The four quadrants are an authoring discipline and a filing system; a path is
the reading order that the filing system deliberately does not encode. Structured
learning paths sit next to [golden paths](golden-paths.md) and [quickstarts](quickstarts.md) because those are the
three shapes of the same obligation at three scales: one
command, one page, a newcomer's first fortnight.

The failure mode is specific and nearly universal: a path that is a table of
contents, ordered by the order someone wrote the pages in, with no claim about
prerequisites that anything verifies.

## The golden path

Validate a real curriculum: twelve paths over 126 concepts. Find that the
ordering claim holds, that coverage did not hold until it was measured, and
that the promise made at the top of every path page was false. About thirty-five minutes.

**Step 1: the paths as data, not as pages**

```yaml
paths:
  - id: first-week
    name: The first week
    audience: Someone who has just started in this kind of work and needs to be useful by Friday.
    concepts: [technical-writing, docs-as-product, docs-as-code, markdown,
               git-authoring, diataxis, static-site-generators, mkdocs,
               link-checking, documentation-ci]
```

A path is a list of concept ids. That is the whole structure, and it is the
reason any of what follows is possible: the path page is generated, so a path
cannot link to a concept that does not exist, and the sequence can be checked
against the [prerequisite graph](knowledge-architecture.md).

```
  first-week              10 steps  34h
  prove-it                15 steps  59h
  content-architect       18 steps  63h
  docs-engineer           19 steps  72h
  reference-and-releases   9 steps  32h
  knowledgeops            18 steps  87h
  answer-engines           8 steps  24h
  developer-educator      19 steps  77h
  lab-engineer            10 steps  46h
  writer-who-builds       17 steps  61h
  prove-the-outcomes      11 steps  40h
  domain-context           6 steps  24h
```

**Step 2: check the ordering claim**

Every path page says the order matters. For each step, every prerequisite
appearing in the same path must appear earlier:

```python
for learning_path in reg.paths:
    pos = {c: i for i, c in enumerate(learning_path.concepts)}
    for concept in learning_path.concepts:
        for prerequisite in reg.by_id[concept].prerequisites:
            if prerequisite in pos and pos[prerequisite] > pos[concept]:
                findings.path_order_violations.append(...)
```

```
learning paths that teach a concept before its prerequisite: 0
```

Zero across twelve paths and 160 steps, and not because the paths were written
carefully. They were reordered twice to satisfy this check when it was first
added. That is the check paying for itself: a curriculum nobody validates
drifts out of order the first time a concept gains a prerequisite.

**Step 3: check the claim the validator deliberately does not make**

The validator contains this comment:

```python
# A prerequisite outside the path is fine: a path is a route
# through the graph, not a self-contained curriculum.
if prerequisite in learning_path.concepts and prerequisite not in seen:
```

A defensible decision, and an unmeasured one. Count the pairs it permits:

```
  first-week              steps assuming something the path never teaches:  1
  prove-it                                                                 10
  content-architect                                                         4
  docs-engineer                                                             6
  reference-and-releases                                                    7
  knowledgeops                                                              3
  answer-engines                                                            2
  developer-educator                                                        3
  lab-engineer                                                              5
  writer-who-builds                                                         4
  prove-the-outcomes                                                        6
  domain-context                                                            0

total step-prerequisite pairs pointing outside their path: 53
```

Ten of `prove-it`'s fifteen steps depend on something the path does not cover.
A reader finishing it has been walked through fifteen concepts and quietly
assumed to know seven more.

**Step 4: what the path page actually promised**

```
**15 concepts, roughly 59 hours.** The order matters:
each step assumes the ones above it.
```

"Each step assumes the ones above it" was false for ten of those fifteen steps,
and the generator no longer prints it.
Each step did disclose its own outside prerequisites further down the page, so
the information was present and arrived after the reader had committed.

This is the entry-state commitment from
[instructional design](instructional-design.md), applied to a path rather than
a page, and it had been applied at step level and skipped at path level. The
fix is to compute the assumed set and state it before step 1:

```python
assumed = []
for concept_id in learning_path.concepts:
    for prerequisite in by_id[concept_id].prerequisites:
        if prerequisite not in learning_path.concepts and prerequisite not in assumed:
            assumed.append(prerequisite)
```

```
**Assumed before step 1.** This path does not teach Information architecture,
Choosing a static site generator, Git authoring workflows for writers, Style
guides and terminology management, Reproducible environments, Agent-ready
content, RAG pipelines. Each step below repeats what it assumes.
```

Seven named concepts, before the hours are committed rather than after. A test
asserts it appears above the first step, because the useful version of this
information is the one the reader sees while deciding.

**Step 5: check the coverage claim, which is the worse number**

A path makes a claim about a subset. Ask what the subsets add up to:

```
concepts reachable through some path: 123/126
concepts in no path at all:             3
   of those, core tier:                 0
   of those, with a recorded reason:    3
```

**No core concept is outside every path, and the three that are say why.**
MDX, Docusaurus and Antora are alternatives to the toolchain the paths teach,
and `concepts.yaml` lists each under `off_path` with the reason a reader is
told. Tests fail if a concept is on no path without a reason, or if a core
concept is off every path.

It took three runs to get here. The first, over seven paths, found eleven core
concepts among thirty-seven unreached. Two more paths brought that to four
among twenty-two, while this page described its figures as current. Placing
the rest, and writing down why three stay off, is what closed the gap; the
tests are what stop it reopening. That is the hazard of a page whose subject is
a measurement of the thing it lives in.

Then the mirror image:

```
concepts in exactly one path: 98
most reused: diataxis 4, documentation-ci 4, docs-as-product 3, docs-as-code 3
```

Ninety-eight concepts carry one path each. A path that is the sole route to
three quarters of the corpus is doing navigation work, not curriculum work, and
that is the honest reading of what twelve paths over 126 concepts produce.

**Step 6: which of the two gaps to fix**

They want opposite things. Closing the prerequisite gaps means lengthening
paths, and `prove-it` at 59 hours would become unrecommendable. Closing the
coverage gap means adding paths or widening them, which worsens the
prerequisite gaps.

The resolution is to stop treating them as the same defect. Prerequisite gaps
are a **disclosure** problem, fixed in step 4 at the cost of one computed
paragraph. Coverage is a **curriculum** problem: whether every core concept
deserves a route is a judgment the numbers inform and do not make. This guide
decided that it does, and the coverage tests hold it there.

What is not defensible is the state before this exercise: both gaps present,
neither measured, and a promise at the top of every page that the data
contradicted.

**What you built.** Twelve validated paths, an ordering check at zero
violations, an entry state stated before step 1 and asserted by a test, and two
measured gaps that pull in opposite directions.

## Reference

### Path against the alternatives

| | Diátaxis quadrant | Path | Study plan |
|---|---|---|---|
| Ordered by | Kind of content | One audience's job | The dependency graph |
| Covers | Everything, filed | A chosen subset | Everything |
| Written by | The content model | Judgment | A topological sort |
| Claims | This is a how-to | This subset, this order | No cycles |
| Fails by | Miscategorising | Omitting, or over-including | Being 126 steps long |

This guide generates all three from one registry, which is the argument for
keeping a path as data. The study plan is the honest fallback for the three
concepts no path reaches, and for a reader who wants all of it.

### What a path has to declare

| Field | Why |
|---|---|
| Audience, in one sentence | A path for everyone is a table of contents |
| Outcome | What the reader can do at the end |
| Entry state | See step 4; the one most often skipped |
| Step order | And a check that prerequisites precede their dependents |
| Total time | A reader commits hours, not steps |
| Per-step time | So a path can be paused |

### How paths fail

| Failure | Detected by |
|---|---|
| A step precedes its prerequisite | The ordering check |
| Steps assume material the path omits | The closure count, step 3 |
| The entry state is stated only per step | Reading the top of the page |
| Core concepts in no path | The coverage count, step 5 |
| A path is the sole route to a third of the corpus | The reuse count |
| Links to pages that do not exist | Generating the page from the registry |
| Ordered by authoring date | Nothing; this needs a person |

The last row is the common case in the wild, and no check catches it, because
authoring order is a valid order. It is just never the right one.

### Sizing

| Length | Reads as | Risk |
|---|---|---|
| Under 5 steps | A reading list | Not worth the page |
| 8 to 15 steps | A path | Right for most audiences |
| Over 18 steps | A syllabus | Abandoned partway, invisibly |
| Over 60 hours | A qualification | Needs checkpoints and a reason |

This guide's longest paths are 19 steps (the developer educator) and 87
hours (KnowledgeOps), both over the line, and the mitigation is that every step
is independently useful. That is a weaker answer than splitting, which is what
happened twice. When the developer educator path reached 25 steps and 108
hours, its lab concepts became the lab engineer path. When placing every
concept on a path would have taken the documentation engineer to 26 steps and
KnowledgeOps to 24, the reference and release concepts became their own path,
and so did search and answer-engine discoverability.

### Keeping it honest

| Rule | Because |
|---|---|
| Paths live in the registry, not in prose | Pages generated from data cannot link to nothing |
| Ordering is checked in CI | A new prerequisite silently invalidates an order |
| The entry state is computed, not written | Hand-written assumptions go stale |
| Coverage is reported | Orphaned core concepts are invisible otherwise |
| A concept on no path says why | Twenty-two had dropped off every path, four of them core, and nothing said so |
| Reuse is reported | A concept in four paths is load-bearing |

## Building it for real

The golden path checks a set of paths held in one registry, at one moment, with
no readers. Real paths have to survive pages being added, renamed and retired,
serve several audiences and product versions, and show some evidence that people
finish them. These are the questions a team has to answer, with the answer this
guide would give.

**Storage: where does a path live?** In data beside the content, in the same
repository, with pages generated from it. A path written as prose on a landing
page cannot be checked, and it will link to a renamed page within a release.
Keep audience, outcome, steps and times as fields, as the Reference table lists,
and fail the build on any reference to a missing concept.

**Change: what happens when a prerequisite is added to a step?** The ordering
check in [documentation CI](documentation-ci.md) fails, and the author who added
the prerequisite fixes the affected paths in the same change. Recompute the
entry state on every build rather than editing it by hand. When a page is
[retired](content-retirement.md) or merged, remove or replace it in every path
in the same pull request.

**Length: when do you split a path?** Split once a path passes about fifteen
steps or a working week of hours, along a boundary where the second part has its
own audience or outcome. Splitting is better than marking steps optional,
because optional steps leave the reader to make the judgment the path was
supposed to make for them.

**Audiences: how many paths do you need?** One per audience whose job differs,
not one per job title. Share concepts across paths freely; a concept appearing
on several paths is a sign of a sound core. Report concepts on no path and
decide for each whether it needs a path, belongs only in search, or should be
retired.

**Versions: what if the product has several supported releases?** Keep one path
definition and filter steps by version metadata, so a reader on an older release
sees the steps that apply to them. Fork a path only when a major version changes
the job itself. [Versioning](versioning.md) covers the metadata.

**Tracking: do you need an LMS to run paths?** No, unless someone needs a
completion record. Static pages with stated times and a visible position serve
most developers. When completion matters, export the path to the LMS from the
same data, using a standard such as SCORM or xAPI described in [learning content
standards](learning-content-standards.md), rather than rebuilding it there by
hand.

**Evidence: how do you know a path works?** Measure where readers leave it.
Step-to-step continuation from [docs analytics](docs-analytics.md), time spent
against stated time, and support questions from people partway through tell you
which step fails. A short check at the end, in the sense of
[assessment](assessment.md), is the only direct evidence the outcome was
reached.

**Ownership: who maintains a path?** One named owner per path, responsible for
its outcome, its order and its evidence. Page owners keep pages correct; only a
path owner notices that the sequence stopped making sense. Review each path when
its owner changes or once a year, whichever comes first.

## Explaining it to your team

**Lead with why Diátaxis is not enough.** "Diátaxis sorts content by kind, and
a reader does not arrive with a kind, they arrive with a job. The four
quadrants are an authoring discipline; a path is the reading order the filing
system deliberately does not encode. So I keep paths as data in the registry
and generate the pages, which means a path cannot point at a concept that does
not exist, and the order can be checked against the prerequisite graph."

**The follow-up is what the check actually caught, and here the numbers are
worth stating precisely.** Ordering came out at zero violations across twelve
paths and 160 steps, and only because two paths were reordered when the check
was added. The interesting number is the one the validator deliberately does
not check: 53 step-prerequisite pairs point outside their path, and on
`prove-it` ten of fifteen steps depend on something it never teaches.

**Then the finding that changed the generator.** Every path page promised that
each step assumes the ones above it, which was false for those ten steps. The
information existed, disclosed per step, further down the page, after the
reader had already committed to 59 hours. So the generator now computes the
assumed set and states it before step 1, and a test asserts it appears above
the first heading, because the useful version of that information is the one
visible while deciding whether to start.

**The tradeoff to name.** The two gaps pull in opposite directions.
Closing the prerequisite gaps lengthens paths past the point anyone finishes
them; closing the coverage gap means more or wider paths, which worsens the prerequisite gaps. I do not think there
is a clean answer. What I would not defend is where this started, with both
gaps unmeasured and a promise on every page that the data contradicted.

**One sharper point.** Ninety-eight of the 126 concepts sit in exactly one path.
A path that is the sole route to most of a corpus is doing navigation work
rather than curriculum work, and calling it curriculum obscures that the real
need was [findability](findability.md).

## Putting it into practice

**The work product.** Paths held as data, pages generated from them, an ordering
check and a coverage report in CI, and an entry state computed per path.

**Three things to do, in order:**

1. Take your longest learning path and count how many steps depend on
   something it never teaches. If that number is not zero, the page's promise
   about ordering is false, and the fix is one computed paragraph.
2. Count the concepts your paths do not reach, split by whether you consider
   them essential. The essential ones in no path are your real finding.
3. Count how many paths each item appears in. Anything appearing once is
   navigation, not curriculum, and should probably be solved by search instead.

**How to tell it is working.** This guide holds twelve paths over 126 concepts in `concepts.yaml`, generates every path page from them, and
fails CI on an ordering violation; the entry-state paragraph and its test were
added by the exercise above. The honest limits: no reader has completed any of
these paths, so there is no evidence the orders are *good*, only that they are
consistent with the prerequisite graph, and the
[demonstrated](../demonstrated.md) page records that distinction.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Diátaxis](https://diataxis.fr/), Daniele Procida. The framework that sorts
  documentation into tutorials, how-to guides, reference and explanation. Read
  it to see why the four quadrants deliberately leave reading order to something
  else, such as a path.
- [Knowledge Space
  Theory](https://www.aleks.com/about_aleks/knowledge_space_theory), McGraw Hill
  (ALEKS). A short introduction to the mathematical model of knowledge states
  behind an adaptive learning system, with references to Doignon and Falmagne's
  books. Useful for seeing where prerequisite graphs lead when taken seriously.
- [graphlib: Functionality to operate with graph-like
  structures](https://docs.python.org/3/library/graphlib.html), Python Software
  Foundation. The standard library's topological sorter, including the error it
  raises on a cycle. Enough to build the ordering check for a path registry in a
  few lines.

## Related

- [Instructional design for developers](instructional-design.md), where the entry-state commitment comes from
- [Diátaxis](diataxis.md), the filing system a path deliberately cuts across
- [Knowledge architecture](knowledge-architecture.md), the prerequisite graph underneath
- [Cognitive load in technical content](cognitive-load.md), the cross-reference census over these paths
- [Workshops and hands-on labs](workshops.md), a path compressed into a room
- [Findability and search](findability.md), what a single-path concept actually needed
