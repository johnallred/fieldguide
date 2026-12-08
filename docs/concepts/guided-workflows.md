---
title: Guided workflows
summary: "A checklist that verifies each item instead of asking, and the sequencing mistake that doubles the round trips."
description: "A checklist that verifies each item instead of asking, and the sequencing mistake that doubles the round trips."
diataxis: how-to
audience: developer
concept: guided-workflows
tags: [gp, core]
---

# Guided workflows

*A checklist that verifies each item instead of asking, and the sequencing mistake that doubles the round trips.*

`core` · difficulty 3 · 5h

> Replacing static instructions with workflows that guide a person through a standard.

**Prerequisites:** [Templates and scaffolding](templates-scaffolding.md)

## What it is

The third way to encode a standard, after templates and validators, and the
most ambitious. A
[template](templates-scaffolding.md) gives you a correctly shaped artifact. A
validator tells you whether an artifact is correct. A guided workflow **walks
you through a process**, checking as it goes, so that completing it is the same
act as satisfying the standard.

The concrete form is usually a command rather than a page: `release-check`,
`onboard`, `new-integration`. It replaces a checklist page where a human reads
an item, decides whether it is done, and ticks it.

## Overview

Most standards in a documentation team live as pages: a release checklist, a
[contributor onboarding](contributor-onboarding.md) guide, a list of steps for adding an integration. A page
can describe a standard but cannot tell whether anyone met it. The person
following it decides each item is done, usually under time pressure, and the
record that results is self-reported. A guided workflow moves the standard out
of the page and into a process that checks each step as the person goes, so
finishing the process and meeting the standard become the same thing.

**It is the third of three ways to encode a standard.** A
[template](templates-scaffolding.md) produces an artifact with the right shape.
A validator, such as a [custom linter](custom-linters.md) or a [documentation
CI](documentation-ci.md) check, says whether an artifact is right. A guided
workflow walks a person through a process, calling validators at each step and
sometimes scaffolding. It is the most ambitious of the three because it owns the
order of work as well as the result, and it usually takes the form of a command,
such as a release check or an onboarding command, rather than a page.

**The idea has close relatives in interface design.** The wizard pattern in
software walks a user through a rare or unfamiliar process one step at a time.
Nielsen Norman Group's guidance recommends wizards for novices and infrequent
tasks, and warns against them for experts and repeated work. The GOV.UK service
manual's "one thing per page" advice for forms applies the same thinking to
public services. Command-line design guidelines add the conventions a terminal
workflow needs: suggest the next command, write errors that say what to do, and
never make a prompt the only way to provide input.

**A guided workflow differs from a wizard in one important way.** A wizard
collects input, so a fixed order makes sense: later questions depend on earlier
answers. A guided workflow mostly verifies, and verification steps are usually
independent of one another. The golden path below shows what happens when a
workflow treats a written order as a dependency: it stops at the first failure,
and the person learns about one problem per run. The fix is to separate sequence
from dependency, keep an explicit and short list of steps that genuinely gate
the rest, and run everything else.

**What makes the result trustworthy is the step design.** Each step needs a name
that reads like a checklist item, a specific detail when it passes, a specific
remedy when it fails, and deterministic behavior. A flaky step does more damage
than a missing one, because it teaches people to rerun until green and to
distrust the record. The blocking message is also documentation: it is read at
exactly the moment the reader is stuck and motivated, which makes it the most
reliably read text the team will write.

**The alternatives are the checklist page and the [playbook](playbooks.md).** A
checklist is cheap to change and honest about nothing. A playbook routes a
person through decisions that depend on judgment, which a linear workflow cannot
do. The workflow wins where the steps are mechanical and checkable, such as
[release readiness](release-readiness.md), [contributor onboarding](contributor-onboarding.md) and [content
audits](content-lifecycle.md). It loses where the next step depends on interpreting what was observed,
as in much of incident response.

**The limits are cost and coverage.** Every checklist line becomes a function
that must be written, tested and maintained, and steps that need human judgment,
such as whether a release note is clear, cannot be fully checked. A workflow
that claims to verify those is self-reporting again, just with better
formatting.

For documentation work the payoff is a record that is true. A release that
passed a guided workflow has evidence attached to each claim, and a new writer
who ran the onboarding workflow has been taught the standard by the places it
stopped them.

## How this applies to your role

This matters because a checklist asks a question the reader is badly placed to answer.

"Every page has a summary" is an item on a release checklist. The person
reading it has to decide whether that is true, which means either checking 121
pages or guessing. Under deadline they guess, and the checklist records a yes
that means "I did not look". A guided workflow answers the question instead of
asking it, and the difference is not convenience: it is whether the record is
true.

The words that matter are **rather than static documents**. The standard that
exists as a page is a standard whose compliance is self-reported.

## The golden path

Build a release workflow, then discover that the obvious sequencing doubles
the author's round trips. About thirty-five minutes.

**Step 1: steps that verify instead of asking**

```python
class Blocked(Exception): pass

@step("every page has a summary")
def check_summaries(root):
    bad = [p.name for p in (root / "docs").glob("*.md")
           if "summary:" not in p.read_text()]
    if bad:
        raise Blocked(f"missing summary: {', '.join(bad)}")
    return f"{len(list((root / 'docs').glob('*.md')))} pages have a summary"


@step("the changelog mentions this version")
def check_changelog(root):
    version = (root / "VERSION").read_text().strip()
    if version not in (root / "CHANGELOG.md").read_text():
        raise Blocked(f"CHANGELOG.md does not mention {version}")
    return f"changelog covers {version}"
```

Three properties make these workflow steps rather than tests. Each has a
**human-readable name** that reads like a checklist item. Each returns a
**detail on success**, so the output is a record rather than a row of ticks.
And each raises `Blocked` with the specific thing to fix, not an assertion
failure.

**Step 2: run it against a repository with three real problems**

```bash
python3 release.py .
```

```
  [1/3] BLOCKED  every page has a summary
           missing summary: b.md

stopped at step 1. Fix the above and re-run.
exit=1
```

Precise and actionable. It names the file.

**Step 3: count what that costs**

Fix exactly what it reports, re-run, repeat, the way an author would:

```
  [1/3] BLOCKED  every page has a summary
  [2/3] BLOCKED  the changelog mentions this version
  [3/3] BLOCKED  no TODO markers in published pages
  all steps passed; ready to release
  runs needed: 4
```

Four runs for three defects. The workflow stopped at the first failure each
time, so the author learned about one problem per round trip.

This is the `&&` problem from [documentation CI](documentation-ci.md) wearing
different clothes, and it is harder to see here because a *workflow* feels like
it ought to be sequential. It is a workflow; steps come in an order; stopping
at a failure looks like correctness.

**Step 4: ask which steps actually gate**

A step gates when later steps genuinely cannot run without it. Checking the
changelog does not depend on page summaries. Checking for TODO markers does
not depend on either. All three are independent, and the sequence was an
accident of how they were written down.

```python
# A step gates when later steps genuinely cannot run without it.
GATES = set()

for i, fn in enumerate(STEPS, 1):
    try:
        results.append((i, fn.step_name, "ok", fn(root)))
    except Blocked as e:
        results.append((i, fn.step_name, "BLOCKED", str(e)))
        blocked.append(fn)
        if fn in GATES:
            break   # later steps depend on this one; stop here honestly
```

```
  blocked this run: 3
  blocked this run: 0
  runs needed: 2
```

**Two runs instead of four**, same defects, same fixes. The author saw all
three problems at once and fixed them in one pass.

And `GATES` is empty here, which is the finding. Three steps in a sequence,
and none of them actually gated anything.

**Step 5: when a gate is real**

Gates do exist. A workflow that creates a resource before configuring it
genuinely cannot continue past a failed creation, and pretending otherwise
produces a cascade of confusing secondary failures. The rule is that `GATES`
is an explicit, short, justified list, and everything not in it runs.

The default most people write is the opposite: everything gates, because
`break` on failure is the shortest code.

**What you built.** A workflow whose steps verify rather than ask, and an
explicit distinction between sequence and dependency that halved the round
trips.

## Reference

### The three forms an encoded standard takes

| Form | Gives you | Tells you | Walks you |
|---|---|---|---|
| [Template](templates-scaffolding.md) | A correct artifact | No | No |
| Validator | No | Whether it is correct | No |
| Guided workflow | Sometimes | Yes, per step | Yes |

A guided workflow is usually built on the other two: its steps call the
validators, and some of them scaffold.

### Checklist against guided workflow

| | Checklist page | Guided workflow |
|---|---|---|
| Who determines done | The reader | The step |
| Record | Self-reported | Observed |
| Under deadline | Guessed | Unchanged |
| Cost to add an item | A line of prose | A function |
| Catches a regression | No | Yes |
| Teaches the standard | By being read | By blocking |

The bottom row is the sneaky benefit. A workflow that blocks with a specific
message is the most reliably read documentation you will ever write, because
the reader is stuck and motivated.

### What makes a step a good workflow step

| Property | Why |
|---|---|
| A name that reads as a checklist item | The output is a record people trust |
| A detail on success, not just a tick | "121 pages have a summary" beats "ok" |
| The specific thing to fix on failure | A finding you cannot act on is a chore |
| Deterministic | A flaky step destroys the whole workflow's credibility |
| Fast, or explicitly slow | A step that takes four minutes needs saying so |
| Independent unless genuinely gating | See steps 3 and 4 |

### Sequence against dependency

| Situation | Behavior |
|---|---|
| Later steps read what this one creates | A real gate; stop |
| Later steps need this one's credentials or state | A real gate; stop |
| Steps check unrelated properties | Not a gate; run them all |
| Steps are ordered by convention | Not a gate; run them all |

The third and fourth rows are the common case and the one people get wrong.

### Where guided workflows pay

| Process | Workflow replaces |
|---|---|
| [Release readiness](release-readiness.md) | A checklist page |
| Writer onboarding | "Getting started for contributors" |
| New integration or service | A wiki page of steps |
| Incident response | A [playbook](playbooks.md), when the steps are mechanical |
| Content audit | A spreadsheet |

The incident row has a boundary worth respecting. When the steps are
mechanical, automate them; when the next step depends on judgment about
observations, that is a [playbook](playbooks.md), and forcing it into a linear
workflow loses the routing that made it valuable.

### What this is not

It is not a test suite, even though it calls the same checks. A test suite
answers "is the repository correct" for a machine; a guided workflow answers
"what do I do next" for a person, with names, details and a record. The same
function can serve both, and the presentation is the difference.

## Building it for real

The golden path builds a three-step workflow over one repository and shows that
sequence is not dependency. A real workflow is run by many people, on several
machines and in CI, changes as the standard changes, and has to handle steps
that need a person. These are the questions a team building one has to answer,
with the answer this guide would give.

**Interactive and CI use: one workflow or two?** One workflow with two modes.
Every step must run unattended, with prompts only when a person is at a terminal
and a flag equivalent for every prompt, as the command-line guidelines
recommend. CI runs the same steps with no input, so the local record and the CI
record cannot disagree.

**Human judgment: how do you include a step a machine cannot check?** Make it an
explicit attestation step that records who confirmed it and when, and present it
differently from verified steps in the output. Keep these few and name them
honestly. When an attestation is regularly wrong, that is the signal to find a
partial automated check for it.

**Gates: who decides what is on the gate list?** The workflow's owner, in
review, with a one-line reason per gate in the code. Default to no gate. A step
belongs on the list only when later steps read what it creates or need its
state, as the reference table says. Review the list whenever a step is added,
because new steps tend to arrive with `break` attached.

**Change: how does the workflow keep up with the standard?** Treat the workflow
as the standard. A change to the standard is a pull request to the workflow,
reviewed by the people who own the standard, and the prose description of the
standard is generated from the step names and reasons. If a separate standards
page exists, it will drift from the workflow, and readers will trust the wrong
one.

**Resume: what if a run takes a long time or is interrupted?** Make steps
idempotent and record results per step, so a rerun can skip what already passed
on the same inputs. Wizard guidance makes the same point for interfaces: let
people leave and resume. Never cache a pass across a change to the files the
step reads.

**Flakiness: what do you do with a step that sometimes fails?** Fix it or remove
it the same week, and never add an automatic retry that hides the cause. A
workflow's value is that a pass means something, and one nondeterministic step
makes every pass doubtful. Track failure rates per step so the flaky one is
visible.

**Audiences: do contributors outside the team run it too?** Yes, and that is
where it pays most, because outside contributors know the standard least. Ship
it with the repository, document how to run it in the contributing guide, and
make each failure message link to the page that explains the rule. [Partner
documentation](partner-documentation.md) programs benefit the same way.

**Records: is the output evidence?** Store the output of every release run with
the release, including step names, details and versions. When someone later asks
whether a release met the standard, the answer is a file, not a memory. Do not
store anything sensitive that a step happened to print.

**Measuring it: how do you know the workflow helps?** Count runs per completed
release and the time from first run to pass. A rising run count usually means a
new gate that should not be one, or failure messages that do not say what to
fix.

## Explaining it to your team

**Lead with the self-report problem.** "A checklist asks the reader to decide
whether an item is done, which means checking 121 pages or guessing, and under
deadline it is a guess. A guided workflow answers the question instead of
asking it, so the record means something. That is why the standard
should be a workflow rather than a static document."

**The follow-up is sequencing, and it is the measurement worth bringing.** The
obvious implementation stops at the first failure, which looks like
correctness and cost me four runs for three defects. Separating sequence from
dependency, and finding that none of my three steps actually gated anything,
took it to two. Everything not in an explicit `GATES` list runs.

**The tradeoff to name.** A guided workflow is a program with a user
interface, and that is a bigger commitment than a checklist page. It needs
maintaining, its failure messages are documentation that will go stale, and a
flaky step poisons trust in the whole thing. On a process run twice a year by
one person, the page is the right answer; it starts paying when the process is
frequent, or when the cost of a skipped step is high.

**One sharper point.** The failure messages are the most-read documentation you
will ever write. A reader hitting a blocked step is stuck and motivated, which
is a state no documentation page ever gets its audience into. Treat those
strings as prose, name the specific file, and say what to do, because that is
the sentence that actually teaches the standard.

## Putting it into practice

**The work product.** A workflow command in a repository of yours, with named
steps, details on success, specific failures, and an explicit `GATES` list.

**Three things to do, in order:**

1. Run the golden path and count the runs in step 3 before reading step 4.
2. Take your most-used checklist and convert the two items most often
   self-reported as done. Those are the two that are least true.
3. Audit any multi-step script you own for the sequence-versus-dependency
   distinction. Expect most `break`-on-failure loops to be gating nothing. In this guide's own release workflow
   exactly one step of seven genuinely gates the rest, and the other six were
   sequential by accident.

### The same measurement, on a real command

`fieldguide release-check` is this design built for this repository: seven
named steps, each returning a detail on success and a specific remedy on
failure, with an explicit `GATES` set in `src/fieldguide/release.py`.

```
  [1/7] ok       the registry parses
           120 concepts and 12 paths loaded from concepts.yaml
  [4/7] ok       every generated page is up to date
           16 generated pages match the registry
  [7/7] ok       every committed drill still prints what its page quotes
           62 page-and-drill contract(s) hold

all 7 steps passed; ready to release
```

`drills/release_rounds.py` runs the round-trip experiment against it, by the
method above: copy the repository, plant three independent defects (a
hand-edited generated page, an unclosed fence, unparseable front matter), then
fix exactly what each run reports and count the runs.

```
everything gates, which is what break-on-failure does:
  run 1: blocked 1 of 6
  run 2: blocked 1 of 6
  run 3: blocked 1 of 6
  run 4: blocked 0 of 6
  runs needed: 4

one real gate, which is what fieldguide release-check does:
  run 1: blocked 3 of 6
  run 2: blocked 0 of 6
  runs needed: 2
```

**Four against two, on the real command, for the same reason.** The toy
workflow above and a seven-step command over a hundred-page corpus produce the
same ratio, because the ratio is a property of the gating decision rather than
of the workflow's size.

One thing came out differently, and it is the more useful result. `GATES` is
not empty here. Exactly one step gates: every other step calls
`load_registry`, so a registry that will not parse turns the remaining six
into six secondary failures about a file none of them could read. Gates are
real. They are just far rarer than sequential code implies, and the honest
number for this workflow is one in seven rather than zero in three.

Writing that step also produced a small lesson in naming. The step is called
"the registry parses" and its first version caught the registry's own
validation error and not `yaml.YAMLError`, so the commonest way a registry
fails to parse walked straight past the step named after it. A test caught it.
A step's name is a claim about what it checks, and the two drift apart as
quietly as anything else on a page.

**How to tell it is working.** The command exists, runs in
CI, and its steps check real properties of a real corpus; the
[demonstrated](../demonstrated.md) page records it. The distinction from
`fieldguide check` is the point: that is a validator, which reports everything
at once and says nothing about what to do next, and both are worth having for
different readers. What travels beyond this repository is the measurement, four
runs against two for the same three defects, and the finding that six of seven
steps in an apparently sequential process do not gate the next one.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Wizards: Definition and Design
  Recommendations](https://www.nngroup.com/articles/wizards/), Raluca Budiu,
  Nielsen Norman Group, 2017. When step-by-step guidance helps, when it gets in
  the way of experts and repeated tasks, and how to show progress and allow
  resuming.

- [Command Line Interface Guidelines](https://clig.dev/), Aanand Prasad, Ben
  Firshman, Carl Tashian and Eva Parish (no date on the page). The conventions a
  terminal workflow should follow: prompts only at a terminal, a flag for every
  prompt, actionable errors and suggested next steps.

- [Structuring forms](https://www.gov.uk/service-manual/design/form-structure),
  Government Digital Service, GOV.UK Service Manual, 2018. The "one thing per
  page" approach and the discipline of justifying every question before asking
  it.

- [Backstage Software
  Templates](https://backstage.io/docs/features/software-templates/), Backstage
  Project Authors, current documentation (no date on the page). A production
  example of a guided multi-step process that collects input, runs steps and
  shows per-step logs when one fails.

## Related

- [Templates and scaffolding](templates-scaffolding.md), the step below this one
- [Documentation CI](documentation-ci.md), where the independence lesson first appears
- [Playbooks and decision guides](playbooks.md), the branching alternative
- [Release readiness](release-readiness.md), the checklist this most often replaces
