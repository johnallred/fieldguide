---
title: Diátaxis
summary: Four kinds of documentation that serve different needs and must not be mixed on one page.
description: Four kinds of documentation that serve different needs and must not be mixed on one page.
diataxis: explanation
audience: developer
concept: diataxis
tags: [ia, core]
---

# Diátaxis

*Four kinds of documentation that serve different needs and must not be mixed on one page.*

`core` · difficulty 1 · 2h

> Deciding whether a page is a tutorial, a how-to, reference or explanation, and keeping it to one of them.

**Prerequisites:** [Information architecture](information-architecture.md)

**Leads to:** [Designing tutorials](tutorial-design.md), [Golden paths](golden-paths.md), [Landing pages](landing-pages.md), [Learning paths and curriculum](learning-paths.md), [Writing explanation](explanation-docs.md), [Writing how-to guides](how-to-guides.md), [Writing reference documentation](reference-docs.md)

## What it is

A claim that documentation serves four separate needs, and that a page trying
to serve more than one serves none of them well. The four are
**[tutorials](tutorial-design.md)** (learning by doing), **[how-to
guides](how-to-guides.md)** (achieving a goal), **[reference](reference-docs.md)**
(finding a fact), and **[explanation](explanation-docs.md)** (understanding
why).
The type label is also useful to machines, which is part of what makes content [agent-ready](agent-ready-content.md).

Before you write anything, answer two questions: does the reader need **action
or knowledge**, and are they **studying or working**?

| | Studying | Working |
|---|---|---|
| **Action** | Tutorial | How-to guide |
| **Knowledge** | Explanation | Reference |

A page that is two of these serves neither. If you cannot pick one, the page is two pages.

It is attributed to Daniele Procida and has been adopted as the organizing
framework by Canonical, Django, Gatsby, Cloudflare and a long list of others.
It is the closest thing this field has to a standard.

## Overview

Documentation fails in a familiar way. Every page grows toward the same shape:
some motivation, some steps, a table of options and a paragraph of design
philosophy. Each part is reasonable, and together they make a page that nobody
can use, because a reader arrives with one need and has to dig through three
others to meet it. Diátaxis is a way to stop that drift by deciding, before
writing, which need a page serves.

**The framework rests on two questions about the reader, not the subject.**
Procida's own site frames them as a compass. Is the content about action or
about cognition, practical steps or theoretical knowledge? And does it serve the
acquisition of a skill or its application, studying or working? The two answers
place the content in one of four quadrants: tutorial, how-to guide, reference or
explanation. The point is that the type follows from the reader's situation,
which is why the test works on a paragraph as well as on a page.

**It grew out of practice rather than research.** An earlier version circulated
as Divio's "The Documentation System", with a talk at PyCon Australia in 2017,
and the framework now lives at its own site under Daniele Procida's name.
Adoption came from projects that tried it and kept it. Canonical's 2021
announcement is a representative case: it treated the four types as both a map
of its documentation and a standard to measure existing pages against, and it
expected the exercise to expose weak material before it improved anything.

**The four types differ in who sets the goal and how the page is read.** A
[tutorial](tutorial-design.md) is a lesson whose goal belongs to the author,
read start to finish by someone who cannot yet choose. A [how-to
guide](how-to-guides.md) is a recipe for a goal the reader already has.
[Reference](reference-docs.md) is consulted, not read, and
its structure mirrors the product it describes, which is why so much of it can
be [generated](api-reference-generation.md). [Explanation](explanation-docs.md) is the one type meant
to be read away from the keyboard, and the one teams most often skip, because
nothing breaks when it is missing.

**The useful comparison is with organizing by product structure.** Most corpora
that never chose a model are organized by feature: a folder per component, each
holding whatever its authors wrote. That arrangement is easy to maintain and
hard to read, because a reader's need cuts across components. Topic-based
authoring systems such as DITA also type their content, with concept, task and
reference topics, but they add formal validation and reuse machinery that
Diátaxis does not attempt. Diátaxis is lighter: it is a set of judgments a
writer can apply with no tooling at all, and that is both its appeal and its
weakness.

**Its limits are real and well known.** It has no slot for some content people
need, such as [release notes](release-notes.md), [troubleshooting indexed by
symptom](playbooks.md) and [landing pages](landing-pages.md). It multiplies pages and links, which costs more than
it returns on a small product. It is not validated in any formal sense, and
critics such as Tom Johnson have asked what evidence sits behind the four types.
Procida's answer is that the types describe an analysis of user needs, not rigid
buckets, and that is the right way to hold it: as a diagnostic, not a filing
scheme.

**For documentation work now, the strongest argument is machine use.** A page
that declares one type gives a retriever something to filter on, and a page with
four jobs produces [chunks](chunking.md) with four jobs. Once the type is a
field in the [content model](content-model.md) rather than a folder name, it can
drive navigation, [CI checks](documentation-ci.md), [retrieval](rag.md) filters
and [llms.txt](llms-txt.md) grouping. That is the version of Diátaxis worth
building: a declared, validated property of every page that something downstream
reads.

## How this applies to your role

Few teams say "Diátaxis", but nearly all of them describe the problem it
solves. Developer-education work produces [golden paths](golden-paths.md), [curriculum](learning-paths.md), [tutorials](tutorial-design.md),
[sample walkthroughs](sample-walkthroughs.md) and reference documentation as *separate deliverables*,
which is a Diátaxis decomposition written out without the name. KnowledgeOps
work models content and structures it for machine retrieval, and the type of a
page is the single most useful field in that model.

The reason it earns `core` status is that it answers the
first question anyone asks when they open an unfamiliar corpus: **what is a
page?** Without an answer, every page drifts toward being the same page: a bit
of motivation, some steps, a table of options, and a paragraph about design
philosophy. That page is comfortable to write and bad to read, because the
reader arrived with exactly one of those four needs and has to filter out three
quarters of what is in front of them.

On a Tuesday this shows up as a specific recurring decision. An engineer gives
you a page that says "Getting started with the inference server" and it contains
an installation sequence, a conceptual overview of the serving architecture, a
full table of configuration flags, and three worked examples. Diátaxis is how
you explain, without it sounding like an aesthetic preference, that this is four
pages, and which four.

The retrieval argument is the newer and stronger one. A page with four jobs
produces [chunks](chunking.md) with four jobs, and a retriever that returns the
architecture-overview paragraph to someone who asked "how do I set the batch
size" has failed in a way no ranking improvement will fix. **Type separation is
retrieval hygiene**, not just navigation hygiene.

## The golden path

Take one page that does four jobs and split it, then feel the difference. Thirty
minutes, no tooling.

**Step 1: write the page everybody writes**

```bash
mkdir -p diataxis-demo && cd diataxis-demo
cat > before.md <<'EOF'
# Getting started with the widget queue

The widget queue exists because synchronous processing could not keep up with
burst traffic during launches. We chose an at-least-once delivery model rather
than exactly-once because exactly-once requires distributed transactions, and
the cost of a duplicate widget is lower than the cost of a dropped one.

## Installation

Run `pip install widget-queue`. You need Python 3.10 or newer and a running
Redis instance.

## Configuration options

| Flag | Default | Description |
|---|---|---|
| `--workers` | 4 | Number of worker processes |
| `--batch-size` | 100 | Items pulled per poll |
| `--visibility-timeout` | 30s | How long a claimed item stays hidden |

## Your first queue

Create a queue, push an item, and consume it. By the end you will have seen a
widget travel end to end.

## Draining a queue before a deploy

Call `widget-queue drain --wait`. This stops new claims and waits for in-flight
items. Always do this before a deploy that changes the item schema.
EOF
wc -l before.md
```

That page is not badly written. It is five pages.

**Step 2: sort the content by the reader's state**

The test is not "what is this paragraph about". It is two questions about the
person reading it:

```bash
cat > sorting-test.md <<'EOF'
                 |  Studying            |  Working
-----------------|----------------------|------------------------
Practical steps  |  TUTORIAL            |  HOW-TO GUIDE
Theory, facts    |  EXPLANATION         |  REFERENCE
EOF
cat sorting-test.md
```

Apply it to each section above:

| Section in `before.md` | Studying or working? | Steps or facts? | Type |
|---|---|---|---|
| Why at-least-once | Studying | Theory | Explanation |
| Installation | Working | Steps | How-to |
| Configuration options | Working | Facts | Reference |
| Your first queue | Studying | Steps | Tutorial |
| Draining before a deploy | Working | Steps | How-to |

**Step 3: split it**

````bash
mkdir -p tutorials how-to reference explanation

cat > explanation/delivery-guarantees.md <<'EOF'
# Why the queue is at-least-once

Exactly-once delivery requires distributed transactions across the queue and
the consumer's datastore. At-least-once requires only that consumers be
idempotent.

## What this costs you

Every consumer must tolerate seeing the same item twice. That is real work
pushed onto every team that uses the queue, and it is the honest price of the
decision.
EOF

cat > how-to/install.md <<'EOF'
# Install the widget queue

```bash
pip install widget-queue
```

Requires Python 3.10 or newer and a reachable Redis instance.
EOF

cat > reference/configuration.md <<'EOF'
# Configuration reference

| Flag | Default | Description |
|---|---|---|
| `--workers` | 4 | Number of worker processes |
| `--batch-size` | 100 | Items pulled per poll |
| `--visibility-timeout` | 30s | How long a claimed item stays hidden |
EOF

cat > tutorials/first-queue.md <<'EOF'
# Your first queue

By the end of this you will have pushed a widget through a queue and seen a
consumer handle it. About ten minutes.
EOF

cat > how-to/drain-before-deploy.md <<'EOF'
# Drain a queue before a deploy

```bash
widget-queue drain --wait
```

Do this before any deploy that changes the item schema.

## If it hangs

A consumer holding an item past its visibility timeout blocks the drain. Find
it with `widget-queue inspect --claimed`.
EOF

find . -name "*.md" -not -name before.md -not -name sorting-test.md | sort
````

**Step 4: see what the split bought you**

```bash
echo "--- A reader mid-deploy, who needs one command ---"
cat how-to/drain-before-deploy.md
echo
echo "--- The same question against the original ---"
grep -n -A3 "Draining" before.md
```

The how-to guide is the whole answer and nothing else. In `before.md` the same
answer is four paragraphs down a page that opens with distributed-transaction
theory. **The content is identical; only the boundaries changed.**

One more thing the split bought, which is easy to miss: writing
`explanation/delivery-guarantees.md` as its own page made it obvious that it was
missing a "what this costs you" section. A page whose only job is to explain a
decision invites the question "and what is the downside", and a page where that
argument is buried under an installation command does not.

**What you built.** One mixed page split into five pages across the four
types, and the evidence for why:
each piece became checkable in a way the combined page was not, and one of
them revealed a section that had been missing all along.

## Reference

### The four types

| Type | Reader's state | Answers | Must not contain |
|---|---|---|---|
| **[Tutorial](tutorial-design.md)** | Learning, no context | "Can I get something working?" | Options, alternatives, edge cases |
| **[How-to guide](how-to-guides.md)** | Working, competent | "How do I achieve X?" | Teaching, motivation, background |
| **[Reference](reference-docs.md)** | Working, needs a fact | "What are the parameters?" | Narrative, opinion, tasks |
| **[Explanation](explanation-docs.md)** | Studying, wants to understand | "Why is it like this?" | Instructions |

### The distinguishing tests

| Question | Tutorial | How-to | Reference | Explanation |
|---|---|---|---|---|
| Who chooses the goal? | Author | Reader | Neither | Neither |
| Can the reader fail? | No, never | Yes | n/a | n/a |
| Are alternatives offered? | Never | Sometimes | Exhaustively | Discussed |
| Is it read start to finish? | Yes | No | No | Yes |
| Structure mirrors | A lesson | A task | The code | An argument |

The "who chooses the goal" row is the sharpest tool here. **A tutorial's goal
belongs to the author**; the reader does not know enough to have a goal yet, and
offering them a choice is the commonest way tutorials fail. A how-to guide's
goal belongs to the reader, who arrived with it already.

### Common failures and their fix

| Symptom | Diagnosis | Fix |
|---|---|---|
| Tutorial offers three ways to install | Reference leaking into tutorial | One way; link the rest |
| How-to guide opens with two paragraphs of context | Explanation leaking into how-to | Move it; link it |
| Reference page has a worked example with narration | Tutorial leaking into reference | Keep the example, drop the narration |
| Explanation page lists every flag | Reference leaking into explanation | Link the reference |
| A page called "Overview" | Usually all four | Split, then decide if the overview is needed at all |
| A `guides/` folder | Tutorials and how-tos conflated | The most common corpus-level error |

### What Diátaxis does not cover

Worth knowing, because being asked is likely:

- **[Release notes](release-notes.md) and changelogs.** Chronological, not topical. Outside the model.
- **Troubleshooting pages.** Usually a how-to guide indexed by symptom rather than goal, which the model handles awkwardly.
- **[API reference](api-reference-generation.md) generated from source.** Reference, but the type is determined by the generator rather than a choice.
- **[Landing](landing-pages.md) and orientation pages.** Navigation, not content.

## Building it for real

The golden path splits one page in a scratch directory. A real corpus has
hundreds of pages, links pointing into them from outside, several writers with
different habits, and content that refuses to fit any of the four types. These
are the questions a team adopting Diátaxis has to answer, with the answer this
guide would give.

**Migration: do you restructure the whole corpus at once?** No. Classify
everything first, because the audit is cheap and tells you where the mixing is
worst, then split pages in order of traffic. Canonical's announcement made the
same choice, adapting as the work revealed problems rather than mapping the
route in advance. Keep every old URL working with a redirect, and treat each
split as a [content migration](content-migration.md) with its own link check,
because a split page breaks inbound anchors as well as paths.

**Folders or fields: where does the type live?** In front matter, as a required
field in the [content model](content-model.md), with folders as a convenience
that follows from it. A folder is invisible once content leaves the site, in
search indexes, retrieval chunks and exports. A field travels with the page, can
be validated in [documentation CI](documentation-ci.md), and lets the same
corpus be navigated by product and filtered by type.

**Troubleshooting: where does symptom-indexed content go?** Treat each fix as a
how-to guide whose title is the symptom the reader sees, such as "Builds fail
with a certificate error", and collect them on a troubleshooting index page that
is navigation, not content. Do not invent a fifth type. The [search
logs](search-log-analysis.md) tell you which symptoms deserve their own page;
the rest belong as a short "if it fails" section at the end of the relevant
how-to.

**Enforcement: how do you stop pages drifting back?** Give writers
[templates](templates-scaffolding.md) per type, so the starting shape is already
right, and add a [review](docs-review.md) question that asks what type a page is
and whether anything on it belongs elsewhere. Lint for the cheap signals: a
tutorial with the word "alternatively", a reference page with numbered steps, a
how-to that opens with more than one paragraph before its first step. Automation
catches the drift; review catches the judgment.

**Ambiguity: who decides when a page could be two types?** One named owner of
the [information architecture](information-architecture.md), with a short
decision log in the repository. The common disputes, such as a quickstart that
is half tutorial and half how-to, recur across teams, and a written ruling saves
the argument the second time. When a page genuinely needs both, split it and
link the halves rather than labeling a hybrid.

**Several audiences: does each need its own four types?** Usually not. Reference
and explanation are shared; tutorials and how-to guides are where audiences
diverge, because the goals differ. Add an audience field next to the type field
and filter on both, rather than building parallel trees that drift apart.
[Partner documentation](partner-documentation.md) is the case where a separate
tree is worth its cost.

**Retrieval: how should an AI layer use the type?** Store the type on every
chunk as [metadata](metadata.md) and route by question shape: "how do I"
questions to how-to content first, "what is the default" to reference, "why" to
explanation. Measure it with a [retrieval evaluation](retrieval-evaluation.md)
set that includes questions of each shape, because the gain shows up as fewer
wrong-type answers, not as higher similarity scores.

**Measurement: how do you know the restructuring worked?** Compare before and
after on the signals the split was meant to change: time on how-to pages falling
while task completion holds, fewer searches that end on a mixed page, and fewer
repeat questions about tasks the docs cover. [Docs analytics](docs-analytics.md)
and [repeat questions](repeat-questions.md) supply the numbers. If nothing
moves, the corpus probably had a findability problem that type separation does
not fix.

## Explaining it to your team

**How to explain it.** Name the four, then immediately give
the discriminating test rather than definitions, because the definitions are
googleable and the test is what you use. "The useful question is what state the
reader is in: studying or working, and do they want steps or facts. That gives
you the four quadrants, and it tells you which of two plausible-looking pages a
piece of content belongs on."

**The follow-up you will get is "isn't this just rigid?"** or some version of
an objection to the purity of it. Do not defend the framework as doctrine. The
honest answer is that the value is almost entirely in the *separation of
tutorial from how-to* and *reference from explanation*, because those are the
two pairs people conflate by default. Whether a particular page is a how-to
guide or a tutorial matters much less than whether anyone asked the question.

**The tradeoffs to volunteer, and there are three real ones:**

**It multiplies page count.** One page becomes four, navigation gets wider,
and a reader who wanted the old all-in-one page now follows links. For a small
product that is a net loss, and Diátaxis applied to a corpus of fifteen pages is
overhead with no payoff.

**It fragments the thing a reader is holding.** Some readers genuinely do want
installation, concept, and example in one scroll, and the framework's answer,
which is "link them clearly", is weaker than its proponents admit. A good
landing page partly compensates. Partly.

**The boundaries are genuinely ambiguous in practice.** Troubleshooting is the
clearest case: it is tasks indexed by symptom instead of by goal, which the
model has no slot for. Anyone who tells you the four types partition all
documentation cleanly has not migrated a large corpus.

**One sharper point.** The strongest modern argument for Diátaxis is not
navigational at all, and it is the one most people miss: type separation is
what makes retrieval filterable. If every page declares one of four types, a
retrieval system can be told to return only how-to content for a "how do I"
question, which is a hard constraint rather than a hope that the embedding
noticed the genre. Diátaxis was proposed years before anyone was packaging docs
for language models, and it turned out to be the most useful [metadata](metadata.md) field in
the corpus. That is worth saying out loud.

## Putting it into practice

**The work product.** A corpus organized by type, where the type is a declared
field and not only a folder name, and something that uses the field.

**Three things to do, in order:**

1. **Run the golden path.** Keep both files. `before.md` next to the split
   tree is a two-minute explanation for your team, and showing the before is
   what makes the after land.
2. **Audit a real corpus by type.** Take a project's documentation, classify
   thirty pages into the four types, and count how many are more than one.
   The number is usually between a third and a half, and reporting it with the
   examples is a genuinely useful piece of analysis. Do it on your own team's docs
   first, and share the count with whoever owns the navigation.
3. **Make the type do work.** Add it as a required field, validate it in
   [documentation CI](documentation-ci.md), and then use it for something: a
   faceted navigation, a filter in your [retrieval](rag.md) layer, or grouping
   in [llms.txt](llms-txt.md). A type field nothing reads is a convention; a
   type field that filters a search is architecture.

**How to tell it is working.** Everyone in this field can name the four types.
The sign it is working is the migration: real pages taken apart, a type field
that something reads, and a recorded decision about which boundary was
genuinely ambiguous and how you settled it. Everyone who does this work has
fought with the troubleshooting question; a team with a written answer to it
has done the work.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Diátaxis](https://diataxis.fr/), Daniele Procida. The framework's own site
  and the primary source: the four types, a chapter on each, and guidance on
  applying it to an existing corpus. Read the pages on tutorials and how-to
  guides first, since that is the boundary teams blur most.
- [The compass](https://diataxis.fr/compass/), Daniele Procida. The two-question
  decision aid (action or cognition, acquisition or application) as a single
  table. The fastest tool for settling an argument about which type a paragraph
  is.
- [The Documentation System](https://docs.divio.com/documentation-system/),
  Divio, with a PyCon Australia 2017 talk. The earlier form of the same idea.
  Useful for the talk, which explains the four types to an audience of
  developers in their own terms.
- [Diátaxis, a new foundation for Canonical
  documentation](https://canonical.com/blog/diataxis-a-new-foundation-for-canonical-documentation),
  Daniele Procida, Canonical, December 2021. A large organization explaining why
  it adopted the framework and what it expected the transition to cost. Good
  material for making the case to your own team.
- [What is Diátaxis and should you be using it with your
  documentation?](https://idratherbewriting.com/blog/what-is-diataxis-documentation-framework),
  Tom Johnson, October 2023. A skeptical practitioner's review, with Procida's
  replies and a comparison with DITA. Read it for the objections you will hear.

## Related

- [Information architecture](information-architecture.md), the layer this sits inside
- [Content models](content-model.md), how to make the type a validated field
- [Designing tutorials](tutorial-design.md), the hardest of the four to write well
- [Writing how-to guides](how-to-guides.md), the type most pages already are, and the one that can be tested by running it
- [Writing reference documentation](reference-docs.md), the type that has to mirror the product and be checked against it
- [Writing explanation](explanation-docs.md), the type teams skip because nothing breaks without it
- [Landing pages](landing-pages.md), the navigation that sits outside the four types and routes readers to them
- [Golden paths](golden-paths.md), the tutorial done properly
