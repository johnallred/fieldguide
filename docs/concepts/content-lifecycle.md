---
title: Content lifecycle and governance
summary: "The states a page moves through, and making the state a field something checks rather than a label."
description: "The states a page moves through, and making the state a field something checks rather than a label."
diataxis: explanation
audience: developer
concept: content-lifecycle
tags: [ia, supporting]
---

# Content lifecycle and governance

*The states a page moves through, and making the state a field something checks rather than a label.*

`supporting` · difficulty 2 · 3h

> Running content from draft to update to audit to retirement, increasingly with LLM help at each stage.

**Prerequisites:** [Content models](content-model.md)

**Leads to:** [Freshness monitoring](freshness-monitoring.md), [LLMs in the content lifecycle](llm-content-lifecycle.md), [Retiring content](content-retirement.md)

## What it is

The states a page moves through from proposal to retirement, who owns it in
each state, and what has to be true before it moves. Governance is the part
that says who decides.

The work breaks into four activities: drafting, updating, auditing, and human
review where judgment matters. That last clause is the governance
question, and it is the one that determines whether the first three are worth
automating.

## Overview

Every documentation set starts small enough that one person knows the state of
every page. That stops being true within a year or two. Pages are added faster
than anyone reviews them, product behavior changes underneath them, and authors
move to other teams. Without a lifecycle the corpus has one state, published,
and the only direction it moves is larger. Content lifecycle management is the
answer to that drift: a small set of states, a rule for entering and leaving
each one, and a named person who moves pages between them.

**The idea comes from content strategy, not from software.** Web content teams
in the 2000s and 2010s, faced with sprawling intranets and government sites,
developed the content inventory, the content audit and the owner table as their
basic tools. Public sector publishers such as GOV.UK turned these into routine
practice, with review dates, audits by organization and explicit rules for
withdrawing pages. Documentation teams inherited the vocabulary and added
something those teams rarely had: a repository, where a state can live in a
front matter field and a build can check it.

**A lifecycle has three parts that are easy to confuse.** The *states* say where
a page is: proposed, drafted, in review, published, due for review, deprecated,
retired. The *transitions* say what has to be true to move, such as a passing
review or a freshness signal. *Governance* says who is allowed to make each move
and who is accountable when a page sits still. Most teams define the states,
some define entry conditions, and few define exit conditions or owners, which is
why so many lifecycles move pages in and never out.

**The central claim of this page is that a state is only real if something
checks it.** A status field that nothing validates is a label, and labels drift
away from the files they describe. That is the same argument [docs as
code](docs-as-code.md) makes about prose in general: if a claim can be tested in
[documentation CI](documentation-ci.md), test it; if it cannot, say so and
assign it to a person. The golden path shows both halves, a set of checkable
states and one claim that rests on discipline.

**Maintenance needs a date as well as a state.** A page can satisfy every
structural check and still be wrong, because the product moved. The lifecycle
hook for that is a review date that a person sets on purpose, paired with
[freshness monitoring](freshness-monitoring.md) that compares the date with
changes in the thing the page documents. File system timestamps are a poor
substitute, since a bulk formatting commit makes every page look new.

**Alternatives exist, and each has a cost.** Some teams run governance entirely
through a ticket tracker, which keeps the process visible but separates the
state from the file, so the two disagree. Others rely on a periodic big audit, a
spreadsheet of every page reviewed once a year, which finds problems in bulk and
then produces a backlog nobody finishes. A lifecycle in the repository is
cheaper to keep honest, though it still needs a tracker for the work its
findings create.

**The limits are organizational.** Tooling can tell you a page is overdue; it
cannot make anyone review it. A lifecycle with eight states on a few hundred
pages becomes overhead that authors route around. Retirement is the transition
most often missing, because nobody is rewarded for deleting, and [content
retirement](content-retirement.md) covers how to make that exit safe.

**For documentation work, the lifecycle is what makes every other quality
practice schedulable.** [Docs review](docs-review.md), freshness checks,
[terminology drift](terminology-drift.md) scans and [LLM-assisted
updates](llm-content-lifecycle.md) all need to know which pages are in scope and
who acts on a finding. A lifecycle supplies both answers, and it is the
difference between a corpus that is maintained and one that is only added to.

## How this applies to your role

This matters because a corpus without a lifecycle has exactly one state, which is
"published", and therefore no mechanism for anything. A page cannot be known to
be a draft, cannot be flagged for review, and cannot be retired, so the corpus
only ever grows.

Lifecycle automation is downstream of the states. You cannot automate
auditing without a definition of what is due for audit, and that definition is
a lifecycle state plus a date. Teams that try to add the automation first end
up with a script producing a list nobody owns.

The sharper version, and the subject of the golden path: a lifecycle state is
only real if something checks it. A `status` field that nothing validates is a
label, and labels drift.

## The golden path

Define a lifecycle, then make each state claim falsifiable. About thirty
minutes. This uses this guide's own registry, where the lifecycle is three
states and every one of them is checked.

**Step 1: the states, as a [closed vocabulary](taxonomy.md)**

```python
STATUSES = ("planned", "drafted", "complete")
```

Three states, deliberately few. `planned` means the concept is on the
curriculum with no prose; `drafted` means prose exists and has not been
verified; `complete` means it satisfies the page contract.

**Step 2: decide what each state claims**

This is the design work, and it is the whole concept. For each state, write
down what a reader is entitled to assume:

| State | The claim | Falsifiable by |
|---|---|---|
| `planned` | A placeholder exists, carrying its registry metadata | A generated page exists |
| `drafted` | Prose exists; nothing is promised about it | A file exists |
| `complete` | Seven required sections, 450+ words, every golden path executed | Section and length check |

A state whose claim you cannot write down is a state that does nothing.

**Step 3: make each claim fail**

```
  CAUGHT check  complete concept, page deleted
  CAUGHT check  complete page truncated below 450 words
  CAUGHT check  complete page missing a required section
  CAUGHT check  an orphan page with no concept
```

Each of those is a lifecycle lie: a page claiming a state it has not earned.
With the checks in place, `status: complete` is a statement about the file
rather than an opinion.

Note what is **not** checked, and say so out loud: nothing verifies that the
golden path on a `complete` page was actually executed. That part of the claim
rests on the author's discipline, and pretending otherwise would be the sort of
thing this page argues against.

**Step 4: the state that needs a date, not a check**

Three states are enough for authoring and not enough for maintenance, because
a page can be `complete` and wrong. That is the
[freshness](freshness-monitoring.md) problem, and the lifecycle hook for it is
a review date rather than another state:

```yaml
reviewed: 2026-01-10
documents: src/client.py
```

Measured on the freshness page: comparing a page's edit date against its
subject's finds nothing after a bulk commit, and comparing against an explicit
`reviewed:` date finds the real drift. So the lifecycle field that matters for
maintenance is a date somebody sets deliberately, not a timestamp the file
system supplies.

**Step 5: governance, which is the part with no code**

Write down, in the repository, who decides:

```markdown
## Ownership

| Area            | Owner        | Review cadence |
|-----------------|--------------|----------------|
| Install & setup | Platform     | Each release   |
| API reference   | Generated    | Automatic      |
| Concepts        | Docs lead    | Annual         |
| Playbooks       | Service team | Each incident  |
```

Four rows and a cadence beat a governance document nobody reads. The useful
test is whether a page in your corpus can be traced to a person; if it cannot,
the lifecycle has no actor and the states will not move.

**What you built.** Three states whose claims are checkable, a review date for
the one claim a state cannot carry, and a named owner per area.

## Reference

### A lifecycle that is worth having

| State | Means | Entry condition | Who |
|---|---|---|---|
| Proposed | Someone asked for it | A request, or a gap in a coverage matrix | Anyone |
| Planned | It is on the roadmap | Accepted, with a named owner | Docs lead |
| Drafted | Prose exists | A file in the repository | Author |
| In review | Awaiting judgment | Gates green; see [docs review](docs-review.md) | Reviewer |
| Published | Readers can rely on it | Contract satisfied, merged | Author plus reviewer |
| Due for review | Its subject moved, or the clock ran out | [Freshness](freshness-monitoring.md) signal | Owner |
| Deprecated | Still true for old versions | Superseded | Owner |
| Retired | Gone, with a redirect | See [retirement](content-retirement.md) | Docs lead |

Most corpora need fewer than this. The test for each state is whether
something different happens because a page is in it.

### What to automate and what not to

The four activities, with the honest division:

| Activity | Automatable | What stays human |
|---|---|---|
| Drafting | Partly; an LLM can produce a first pass against a [template](templates-scaffolding.md) | Whether the page should exist |
| Updating | Partly; a mechanical change can be proposed | Whether the change is correct |
| Auditing | Yes; freshness, drift, [code accuracy](reading-code-to-verify.md) are all measurable | Which findings matter |
| Review | No | All of it |
| Retiring | The mechanics | The decision |

The pattern across every row: **measurement automates, judgment does not.**
That is what "human review where judgment matters" means in practice, and this
division is the clearest way to explain it to a stakeholder.

### Making a state real

| Requirement | Without it |
|---|---|
| Closed vocabulary | States accumulate: "mostly done", "needs a look" |
| A written claim per state | Nobody knows what the label asserts |
| A check per claim | The label drifts from the file |
| An owner per area | No actor, so nothing moves between states |
| A trigger out of each state | Pages enter "published" and never leave |

The last row is the one that produces 4,000-page corpora where a third is
wrong. Entry conditions are usually defined and exit conditions almost never
are.

### Governance artifacts that actually get used

| Artifact | Why it works |
|---|---|
| An owner table in the repository | Short, versioned, reviewable |
| A review cadence per area, not per page | Per-page dates are never maintained |
| A coverage matrix with states | Makes the gaps visible, which is what drives work |
| A standing queue of audit findings | Converts measurement into a work item |
| A retirement policy | Permits deletion, which otherwise never happens |

## Building it for real

The golden path runs a lifecycle on one author's repository, where every page
has the same owner, nothing is urgent and nobody disagrees about a state. A real
corpus has many authors, several products, reviewers with other jobs, and pages
that matter very differently. These are the questions a team has to answer once
the lifecycle is shared, with the answer this guide would give.

**Ownership at scale: who owns a page when its author leaves?** The area owns
it, not the person. Keep the owner table keyed by area or directory, name a team
rather than an individual where a team exists, and make CODEOWNERS (or your
platform's equivalent) enforce it so reviews route automatically. When someone
leaves, one row changes instead of hundreds of front matter fields.

**Review cadence: how often should a page be reviewed?** Set the cadence by area
and by risk, not one rule for everything. Installation, security and pricing
pages get reviewed every release; concept pages can go a year. A per-page date
that nobody chose is worse than none, so set dates in bulk by area and let
[freshness monitoring](freshness-monitoring.md) pull individual pages forward
when their subject changes.

**Stuck pages: what happens to a page that sits in review past its deadline?**
Escalate once, then decide. After one missed cycle the page goes to the area
owner's queue; after two, the owner either reviews it, marks it deprecated with
a banner, or starts [retirement](content-retirement.md). A due-for-review state
with no exit is how a corpus ends up with most of its pages permanently overdue.

**Enforcement: should a lifecycle check ever block a merge?** Block on
structural claims, warn on dates. A page marked complete that is missing a
required section should fail [documentation CI](documentation-ci.md), because
that claim is false today. An overdue review date should open an issue or post a
report, because blocking an unrelated fix on someone else's backlog teaches
people to bypass the check.

**Generated and shared content: does reference material need a lifecycle?**
Generated [API reference](api-reference-generation.md) inherits its lifecycle
from the source it is built from, so its state is the release state and it needs
no review date. [Single-sourced](single-sourcing.md) fragments need an owner of
their own, because a change to one fragment changes every page that includes it;
review the fragment, not each page.

**Multiple versions: how does the lifecycle work across product releases?**
Treat each supported version as its own branch of the lifecycle. Pages for a
release that is still supported stay published and get fixes; pages for an
unsupported release become deprecated, with a banner pointing at the current
version, and retire on the product's end of life date.
[Versioning](versioning.md) covers the mechanics.

**AI-assisted updates: can a model move a page between states?** A model can
propose; a person moves the state. Let an LLM draft an update or flag a stale
claim, and record its output as a review finding, but keep the transition to
published as a human approval in [docs review](docs-review.md). [LLMs in the
content lifecycle](llm-content-lifecycle.md) covers where the line sits for each
activity.

**Measurement: how do you know the lifecycle is working?** Track three numbers
per quarter: pages entering review, pages leaving it, and pages retired. If the
first is much larger than the second, review is a holding area, not a process.
Pair those numbers with [docs analytics](docs-analytics.md), so that review
effort goes first to the pages readers actually use.

## Explaining it to your team

**Lead with falsifiability.** "A lifecycle state is only real if something
checks it. In my own registry, `complete` claims seven required sections and a
minimum length, and all of those fail a build if they are not true. Before the
checks existed, `complete` was an opinion."

**The follow-up is usually where the human review goes**, and the division to
offer is that measurement automates and judgment does not.
[Freshness](freshness-monitoring.md), [terminology drift](terminology-drift.md) and [code accuracy](reading-code-to-verify.md) are all measurable; whether a
page should exist, and whether a proposed correction is right, are not.

**The tradeoff to name.** Every state is overhead, and a lifecycle with
eight states on a corpus of two hundred pages means authors spend their time
in a workflow instead of writing. Three states that are checked beat eight that
are aspirational. Add a state when something different will actually happen
because a page is in it.

**One sharper point, and the honest one.** Not every claim a state makes is
checkable. My `complete` state asserts that the page's golden path was
executed, and nothing verifies that. I can check the section headings and the
word count; I cannot check that I ran the code. Being able to say which part of
your own claim rests on discipline rather than on a gate is worth more than
claiming the gate covers everything.

## Putting it into practice

**The work product.** A closed state vocabulary, a written claim per state, a check
per claim, and an owner table.

**Three things to do, in order:**

1. Write down what each of your current states asserts. Any state you cannot
   write a claim for should be deleted.
2. Pick the most load-bearing claim and make it fail a build. One check.
3. Write the owner table. Four rows is enough, and a page that cannot be traced
   to a person has no lifecycle.

**How to tell it is working.** Neither of this guide's
repositories implements a governance process, which the
[demonstrated](../demonstrated.md) page records, because process needs an
organization. What does exist is the falsifiable half: three states, a written
claim each, and twelve defect classes that fail a build, plus an explicit note
about the one part of the `complete` claim that no check covers.

### How this would be demonstrated elsewhere

The mechanism is here and the process is not. This repository has three
lifecycle states, a written claim behind each, and a validator that checks
them, which is the falsifiable half. What it cannot have is a year of the
states actually being applied by people with other priorities.

**What you need.** An organization, a corpus with more than one owner, and
twelve months. Nothing technical.

**What a learner would do.** Pick the state transition your team already gets
wrong, usually "current" to "needs review", and instrument only that one.
Record, for three months, how many pages entered it, how many left, and how
many were still there at the end. Those three numbers are the whole
demonstration.

**What you would see.**

| Observation | Typical | What it tells you |
|---|---|---|
| Pages entering review | Steady, driven by a date | The trigger works |
| Pages leaving review | Far fewer | The usual finding |
| Pages stuck past a quarter | The majority | Review is a state, not a process |
| Pages retired | Almost none | Nobody is rewarded for deleting |

The gap between rows one and two is the measurement. A lifecycle that moves
pages in and not out is a backlog with a vocabulary, and the number makes that
arguable rather than a matter of opinion.

**Why it does not commit.** The states commit; the transitions are events in
people's weeks. A reader of this repository sees three states correctly
enforced and cannot tell whether anything ever moved between them, because with
one author and no readers nothing has.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Content Inventory and Auditing
  101](https://www.nngroup.com/articles/content-audits/), Anna Kaley, Nielsen
  Norman Group, 2020. The clearest short explanation of the difference between
  an inventory and an audit, and of giving each item a keep, update or remove
  decision with an owner.
- [Manage existing GOV.UK
  content](https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/plan-manage-content/manage-existing-govuk-content/),
  Government Digital Service, undated. A working public sector process for
  auditing, monitoring and fixing content across many publishing organizations,
  including what to do when a page is shared between owners.
- [Workflows](https://docs.gitlab.com/development/documentation/workflow/),
  GitLab, undated. A large engineering organization's written division of
  documentation ownership among product managers, developers and technical
  writers, including what happens when a change merges without writer review.
- [Docs for Developers: An Engineer's Field Guide to Technical
  Writing](https://link.springer.com/book/10.1007/978-1-4842-7217-6), Jared
  Bhatti, Sarah Corleissen, Jen Lambourne, David Nunez and Heidi Waterhouse,
  Apress, 2021. A book written for engineers whose chapters run from planning
  documentation to maintaining and deprecating it; the final chapter is the one
  for this page.

## Related

- [Content models](content-model.md), where the state vocabulary lives
- [Freshness monitoring](freshness-monitoring.md), the signal that moves a page out of published
- [Retiring content](content-retirement.md), the exit nobody builds
- [Reviewing documentation](docs-review.md), the human stage this schedules
