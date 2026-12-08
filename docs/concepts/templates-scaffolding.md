---
title: Templates and scaffolding
summary: "Generating a page that already satisfies the contract, and the gate a helpful template quietly weakens."
description: "Generating a page that already satisfies the contract, and the gate a helpful template quietly weakens."
diataxis: how-to
audience: developer
concept: templates-scaffolding
tags: [gp, core]
---

# Templates and scaffolding

*Generating a page that already satisfies the contract, and the gate a helpful template quietly weakens.*

`core` · difficulty 2 · 3h

> Encoding team standards into templates and scaffolds, so the right shape is the default.

**Prerequisites:** [Content models](content-model.md)

**Leads to:** [Agent skills and context kits](agent-skills.md), [Guided workflows](guided-workflows.md)

## What it is

A command that produces a new page already shaped correctly: the required
front matter present, the required sections in the required order, the
cross-references computed, and a prompt in each section saying what belongs
there.
A scaffolded page arrives at [review](docs-review.md) with its structure already settled, so review can be about content.

The difference between a template and scaffolding is that a template is a file
you copy and scaffolding is a program that generates one. The program can fill
in what it knows, which on a corpus with a
[content model](content-model.md) is most of the metadata.

## Overview

Every documentation team has standards, and most of them live in a style guide
that authors read once. The next page an author writes is usually copied from
whichever neighboring page looked closest, so the standard that actually spreads
is the one in that neighbor. Templates and scaffolding change the starting
point. Instead of describing the right shape, they hand the author a file that
already has it, so following the standard is the easiest thing to do.

**The idea came to documentation from software engineering.** Project generators
such as Cookiecutter create a new project from a template, asking a few
questions and filling in the answers. Developer portals took the same step for
whole services: Backstage's software templates load a code skeleton, fill in
variables and publish the result to a repository. Repository hosts added the
lightweight version, and GitHub's issue and pull request templates standardize
what a contributor writes before anyone reviews it. Documentation projects such
as The Good Docs Project apply the pattern to page types.

**There are three levels, and each removes one kind of drift while adding a
program to maintain.** A template is a file you copy, and nothing ensures you
copied the current one. A scaffold is a program that generates a new file and
can fill in what it already knows, which on a corpus with a [content
model](content-model.md) is most of the metadata. A generator produces whole
pages from data, which is the [single-sourcing](single-sourcing.md) end of the
range. The reference table below sets these side by side.

**A good scaffold computes what it can and asks only for the real work.**
Titles, tags, required sections, prerequisites from the [knowledge
graph](knowledge-architecture.md) and dates can all come from data, and every
field an author types by hand is a field they can get wrong. The summary and the
body cannot be computed, and a scaffold that fills them with plausible
placeholder text produces pages that look finished and are not. The prompts in
each section matter more than the structure, and the most useful sentence in a
prompt names the mistake the author is about to make.

**Scaffolding sits beside validation, not in place of it.** A scaffold gives an
author a correctly shaped page on the first day; a validator, usually in
[documentation CI](documentation-ci.md), checks the page is still correctly
shaped after every edit. They are separate programs with separate ideas of a
valid page, so they can disagree, and the cheapest test in this area checks that
scaffolded output passes the validator. [Guided workflows](guided-workflows.md)
are the next step up: they walk a person through a whole process, calling
validators and sometimes scaffolding as they go.

**The surprising failure is that a helpful template can weaken a gate.** The
golden path below finds a word-count threshold that a scaffold mostly satisfied
by itself, because the prompts were counted as prose. Any metric that counts a
generated artifact has to be rederived when a generator is added, or it starts
measuring the generator.

**The limits are versioning and adoption.** When the standard changes, pages
generated from the old template are out of date, and a plain template gives no
way to know which ones. Some project generators address this: Copier, for
example, records the answers used to generate a project and can reapply a newer
template version over local changes. Adoption is the other limit. A scaffold
nobody runs is just a template, so it has to be the documented way to start a
page.

For documentation teams, templates and scaffolding matter because they move the
standard to the moment of writing. A [style guide](style-guide.md) explains why
a page has its shape; a scaffold makes that shape the default. The same move
works for [security guidance](security-documentation.md), [release
readiness](release-readiness.md) checklists and pull request expectations.

## How this applies to your role

The point is templates **rather than static documents**, which is the whole
argument. A [style guide](style-guide.md) tells an author what a page should contain, and
is read once. A scaffold hands them a page that already contains it, and is
used every time.

The deeper reason is that it makes the standard the path of least resistance,
or, put another way, it builds a system where the right way is easier than the
wrong way. An author who runs `fieldguide new` gets the contract for
free. An author who copies a neighboring page gets whatever that page had.

The failure mode this page is really about is more interesting: a scaffold is
so helpful that it can accidentally satisfy the checks that were supposed to
hold the author to a standard.

## The golden path

Scaffold a page, check it against the validator, then find out what the
scaffold is doing to your own quality gate. About twenty-five minutes.

**Step 1: generate a page from the registry**

```bash
fieldguide new docs-analytics --dry-run
```

```
---
title: Documentation analytics
summary: 'TODO: one sentence on what documentation analytics is and where the work needs it.'
diataxis: explanation
audience: developer
concept: docs-analytics
tags: [meas, core]
---

# Documentation analytics

`core` · difficulty 2 · 4h

> Instrumenting documentation and turning what the data shows into fixes to docs, samples and tooling.

**Prerequisites:** [Documentation CI](documentation-ci.md)

**Leads to:** [Measuring AI answer quality](ai-answer-quality.md), [Search and query log analysis](search-log-analysis.md), [Support deflection](support-deflection.md), [Time to first success](time-to-first-success.md), [Turning developer feedback into changes](developer-feedback-loops.md)
...
```

That page exists now, so the command refuses with `already exists`; run it on a
concept you have just added to the registry. The output above is what the same
scaffold produces today.

Four things were computed rather than typed: the tags from category and tier,
the work line verbatim from the registry, the prerequisites, and the
concepts that depend on this one. None of them can be wrong, because none of
them were transcribed.

**Step 2: the prompts, which are the interesting part**

```markdown
## What it is

<!-- Define it in two sentences, for someone who has heard the
term in a meeting and not admitted they do not know it. No history, no
motivation, no list of benefits.

The failure mode here is writing the Wikipedia opening: a definition so
careful it is useless. Prefer the sentence you would actually say out loud.
-->
```

Each section carries a prompt **and a named failure mode**. That is the part
worth copying. "Define it in two sentences" is a brief; "the failure mode is
the Wikipedia opening" is the thing that actually changes what gets written,
because it names the mistake the author is about to make.

**Step 3: check the scaffold against the validator**

A scaffold and a validator are separate programs with separate ideas of a
valid page. If they drift, your tooling tells contributors to run a command
whose output your own CI rejects. So test every one:

```python
for c in reg.concepts:
    text = render_concept_page(reg, c.id)
    heads = _headings_outside_fences(text)
    missing = [s for s in REQUIRED_SECTIONS if s not in heads]
    order = [heads[s] for s in REQUIRED_SECTIONS if s in heads]
    assert not missing and order == sorted(order)
```

```
concepts scaffolded: 125
scaffolded pages failing the section contract: 0
```

All 125 pass. When this first ran it scaffolded only the 27 concepts still
planned; every concept is written now, so it scaffolds all of them, which is
the stronger test. This check belongs in CI, not in a one-off
script, because the two modules are edited independently.

**Step 4: now measure what the scaffold did to your word gate**

The contract says a page marked `complete` must be at least 450 words, which
exists to stop a stub wearing a label. Measure a fresh scaffold against it:

```
scaffold word count: min=372 max=402   (complete minimum is 450)
```

Comfortable, apparently: no scaffold can pass as complete. But count where
those words are:

```python
COMMENT = re.compile(r"<!--.*?-->", re.S)
total    = len(text.split())
stripped = len(COMMENT.sub(" ", text).split())
```

```
concept                     total  outside comments  in comments
sample-apps                   376                87          289
templates-scaffolding         385                96          289
docs-analytics                400               111          289
```

**289 of about 380 words are prompt text inside HTML comments**, and the gate
was counting them. So the arithmetic an author faced was:

```
real prose required to cross the 450-word gate: ~74 words
```

Seventy-four. A gate meant to require a substantial page was 84 percent
pre-satisfied by the template's own instructions, so two paragraphs and a
status change would mark a page complete with most of its prompts unanswered.

Two good ideas, a helpful template and a word-count gate, combining into a
weak gate. Neither is wrong on its own.

**Step 5: fix the measurement, not the template**

```python
HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)

def prose_words(text: str) -> int:
    """Count words a reader would see, excluding HTML comments."""
    return len(HTML_COMMENT.sub(" ", text).split())
```

```
scaffold raw words:   376
scaffold prose words: 87
real prose needed:    363 (was 74)
```

The threshold did not move. What the threshold *means* changed, from 74 words
of prose to 363.

**What you built.** A scaffold that computes what it can and names the failure
modes, a CI check that it agrees with the validator, and a word gate that
measures prose rather than instructions.

## Reference

### What a scaffold should compute rather than ask for

| Field | Source |
|---|---|
| Tags, category, tier | The registry entry |
| Title | The registry entry |
| Required sections | The page contract |
| Prerequisites and dependents | The [knowledge graph](knowledge-architecture.md) |
| A source quotation | The registry's `in_practice` line |
| Date fields | The clock |
| Summary, body | The author; these are the actual work |

Anything on the top half that an author types is something they can get wrong.
The bottom two rows are where human effort belongs, and a scaffold that
pre-fills them with plausible text is worse than one that leaves a `TODO`.

### What makes a prompt work

| Weak prompt | Better |
|---|---|
| "Describe the concept" | "Two sentences, for someone who heard it in a meeting" |
| "Add examples" | "The shortest exercise that produces a working result" |
| "Keep it concise" | "The failure mode is the Wikipedia opening" |
| "Explain the benefits" | Delete; nobody needs a benefits section |

Naming the failure mode is the highest-leverage sentence in a template,
because an author about to make a mistake rarely knows which mistake it is.

### Template, scaffold, generator

| | Is | Drifts because |
|---|---|---|
| Template | A file you copy | Nothing enforces that you copied the current one |
| Scaffold | A program producing a new file | It can disagree with the validator |
| [Generator](single-sourcing.md) | A program producing pages from data | Committed output can go stale |

Each step up removes a class of drift and adds a program to maintain. The
scaffold-versus-validator agreement from step 3 is the drift you take on by
moving from a template to a scaffold, and it is cheap to check.

### Mechanisms worth encoding this way

| Standard | Scaffolded as |
|---|---|
| Page contract | `fieldguide new <concept>` |
| [Content model](content-model.md) | Front matter pre-filled and validated |
| [Security guidance](security-documentation.md) | Approved patterns in the sample stub |
| [Release readiness](release-readiness.md) | A checklist issue template |
| [Playbooks](playbooks.md) | A node-and-outcome skeleton |
| Pull request expectations | A template asking the judgment questions |

### Keeping it honest

| Rule | Why |
|---|---|
| CI asserts the scaffold satisfies the validator | They are separate programs |
| Prompts live in comments, not placeholder prose | Placeholder prose gets published |
| Comments are excluded from word counts | See step 4 |
| `TODO` markers fail a `complete` status | Otherwise they ship |
| The scaffold is the documented way to start | A scaffold nobody runs is a template |

## Building it for real

The golden path generates pages from one registry, in one repository, with one
page contract that does not change while you work. A real scaffold serves
several page types and teams, outlives several versions of the standard, and
competes with copy-and-paste. These are the questions a team building one has to
answer, with the answer this guide would give.

**Distribution: where does the scaffold live?** In the documentation repository,
as a command the [contributing guide](contributor-onboarding.md) names as the way to start a page. A scaffold
in a separate tool that authors must install will be skipped. For several
repositories that share a standard, publish the templates as one versioned
package and pin it in each repository.

**Contract changes: what happens to pages built from the old template?** Record
the template version in each page's front matter when it is generated, and let
the validator report pages built from older versions after a contract change.
That turns "which pages are now non-conforming" into a query. For whole
projects, a generator with an update command, such as Copier, can carry template
changes into existing output; for pages, a migration script plus the validator
is usually enough.

**Validator agreement: how do you keep the two from drifting?** Generate every
page type in CI on every build and run the validator over the result, as the
golden path does. Share the list of required sections and fields between the two
programs, in one module or file, rather than writing it twice. A disagreement is
a build failure, not a ticket.

**Page types: one template or many?** One per content type in the [content
model](content-model.md), and no more. A template for every slight variation
multiplies maintenance and lets authors pick the one with the fewest
requirements. Variation inside a type belongs in optional sections the validator
allows, not in a separate template.

**Placeholder text: how do you stop prompts from shipping?** Keep prompts in
comments, exclude comments from every count, and fail a page marked complete if
it contains a `TODO` marker or an unanswered prompt. Check the rendered site as
well as the source, since some toolchains render comments in ways the source
check misses.

**Metrics: what must be rederived after adding a scaffold?** Every gate that
counts something in the generated file: word counts, section counts, link counts
and "has a summary" checks. Rerun each one on a fresh scaffold and confirm it
fails; if a blank scaffold passes a gate, the gate is measuring the template.
Add that test to CI so the next template change cannot reopen the hole.

**AI authoring: should the scaffold call a model to fill sections?** Not for the
body or the summary. Let the scaffold compute metadata and let the author, or an
author working with an assistant, write the prose against the prompts. Generated
filler that looks finished defeats the review the scaffold was meant to make
easier; [agent skills](agent-skills.md) cover giving an assistant the same
standard the scaffold encodes.

**Ownership: who changes the template?** The owner of the page contract, by pull
request, with the validator change in the same pull request. Announce template
changes in the place authors already read, and include what existing pages need
to do. A template that changes quietly produces pages nobody can explain.

**Contributors outside the team: do they get the same scaffold?** Yes, plus
issue and pull request templates that ask the judgment questions a scaffold
cannot. Issue forms with required fields work better than free-text templates
when the information has to be structured.

## Explaining it to your team

**Lead with least resistance.** "A template rather than a static document means
the standard arrives as a working file instead of as a page somebody read once.
The scaffold computes everything it can from the content model, so metadata
cannot be mistyped, and each section carries a prompt that names the failure
mode rather than restating the requirement."

**The follow-up is drift**, and the answer is that a scaffold and a validator
are two programs with two ideas of a valid page, so CI asserts that scaffolded
output passes validation. Twenty-seven for twenty-seven, checked on every
build rather than once.

**The tradeoff to name.** A scaffold is code you own, and it has to be
version-aware: when the page contract changes, every page generated by the old
scaffold is now non-conforming and nothing tells you which ones. A template has
the same problem and no way to detect it, which is the argument for the
scaffold, but neither solves it.

**One sharper point.** A helpful template can quietly
weaken your quality gates. Mine put 289 of roughly 380 words into prompt
comments, and because the word-count gate counted raw words, an author needed
only 74 words of real prose to mark a page complete. The fix was to count
prose rather than instructions, which left the threshold unchanged and changed
what it meant from 74 words to 363. The lesson generalizes: when you add a
generator, re-derive every metric that counts the generated artifact.

## Putting it into practice

**The work product.** A `new` command in a repository of yours, a CI step asserting
its output passes your validator, and a word count that excludes the template's
own text.

**Three things to do, in order:**

1. Run the golden path. Step 4 is the one worth doing on your own tooling.
2. Check whether your scaffold's output passes your own validator. If nobody
   has checked, assume it does not.
3. Add a named failure mode to the three prompts in your template that produce
   the worst writing. It is the cheapest editorial intervention available.

**How to tell it is working.** `docpack` has
`docpack new <type> --title`, which serializes front matter with
`yaml.safe_dump` after an f-string version broke on its own default
placeholder, and this guide's `fieldguide new` is checked against the
validator in CI. The story to tell is step 4: the
scaffold was quietly supplying 84 percent of a gate meant to hold authors to
a standard, and nothing was wrong with either piece on its own.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Cookiecutter: Better Project
  Templates](https://cookiecutter.readthedocs.io/en/stable/), Audrey M. Roy
  Greenfeld, Cookiecutter documentation (version 2.7.1). The best-known project
  generator; start here to see how prompts, templated files and hooks fit
  together.

- [Updating a project](https://copier.readthedocs.io/en/stable/updating/),
  Copier project, Copier documentation (no date on the page). How one generator
  carries a newer template version into an already generated project, and how it
  handles conflicts; the clearest answer to template versioning.

- [Backstage Software
  Templates](https://backstage.io/docs/features/software-templates/), Backstage
  Project Authors, current documentation (no date on the page). Scaffolding at
  the scale of whole services, with input forms, skeletons and per-step logs.

- [About issue and pull request
  templates](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/about-issue-and-pull-request-templates),
  GitHub Docs (no date on the page). Where issue templates, issue forms and pull
  request templates live and when a structured form beats free text.

- [Quickstart Guide](https://www.thegooddocsproject.dev/template/quickstart),
  The Good Docs Project (no date on the page). An example of a documentation
  page template with a guide to each section, written as a template authors
  copy.

## Related

- [Guided workflows](guided-workflows.md), the next step up from a scaffold
- [Content models](content-model.md), what the scaffold reads
- [Single-sourcing and content reuse](single-sourcing.md), generation at the page level
- [Security guidance as encoded standard](security-documentation.md), the same move for security
