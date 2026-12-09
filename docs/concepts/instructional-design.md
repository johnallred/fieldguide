---
title: Instructional design for developers
summary: "The structural commitments that make a page teach rather than inform, and why auditing your own corpus for them is harder than writing them."
description: "The structural commitments that make a page teach rather than inform, and why auditing your own corpus for them is harder than writing them."
diataxis: explanation
audience: developer
concept: instructional-design
tags: [edu, core]
---

# Instructional design for developers

*The structural commitments that make a page teach rather than inform, and why auditing your own corpus for them is harder than writing them.*

`core` · difficulty 2 · 5h

> Designing curriculum so a developer learns what they need, in the order they need it.

**Prerequisites:** [Learning science for developer education](learning-science.md), [Learner and task analysis](learner-task-analysis.md)

**Leads to:** [Assessment and checks for understanding](assessment.md), [Cognitive load in technical content](cognitive-load.md), [Learning paths and curriculum](learning-paths.md)

## What it is

The practice of designing content so that a reader can *do* something
afterward, rather than having read about it. For developer documentation that
reduces to a small number of structural commitments: say what the reader will
be able to do, say what they need first, give them something to practice on,
and give them a way to know it worked.

The reason this is not obvious is that documentation and instruction are
different jobs sharing one medium. A reference page is finished when it is
accurate. A tutorial is finished when a stranger reaches a working result,
which is a claim about the *reader* rather than about the page.

## Overview

Most developer documentation is written to inform: it states what is true about
a product and stops. A reader who needs to change what they can do, such as call
an API for the first time or migrate a configuration, needs something different.
Instructional design is the discipline that plans for that change. It starts
from what the reader should be able to do afterward and works back to the
content, rather than starting from what the author knows and working forward.

**The field grew out of large-scale training, and its core habits have stayed
stable.** Systematic models such as ADDIE (analyze, design, develop, implement,
evaluate) treat a course as something to specify and test, not something to
write and hope. The habit most worth taking from that tradition is the
behavioral objective: a statement of what a learner will do, in terms someone
could observe. The Reference table on this page is a set of examples of that
habit applied to developer tasks.

**Backward design gives the order of work.** Grant Wiggins and Jay McTighe
describe three stages in their Understanding by Design framework. First identify
the desired results, then decide what evidence would show they were reached, and
only then plan the learning activities. The evidence comes before the activities
on purpose. A team that writes the tutorial first and asks how to check it
afterward usually discovers the tutorial does not produce anything checkable.
The four commitments on this page are the same sequence: name the result, state
the entry state, provide practice, and give a way to verify it.

**Merrill's first principles say what good instruction contains.** M. David
Merrill surveyed instructional theories and distilled what they shared. Learning
is promoted when learners work on real problems, when prior knowledge is
activated, when new knowledge is demonstrated, applied by the learner, and then
integrated into their own work. For documentation, that is a working sample
application rather than a toy, a prerequisites line that recalls what the reader
already knows, a [golden path](golden-paths.md) that shows before it asks, and
an exercise the reader completes themselves.

**For complex skills, Jeroen van Merriënboer's four-component model scales the
same ideas to a whole curriculum.** It separates whole learning tasks, the
supportive information that explains how a domain works, procedural information
given just in time, and part-task practice for routines that must become
automatic. The mapping to a documentation set is close: tutorials, explanation,
reference and focused drills. That is one reason the [Diataxis](diataxis.md)
split feels natural to people trained in instructional design.

**The main alternative is to document and let the reader assemble the
learning.** Comprehensive reference plus search works well for experts with a
specific question, and it is the right default for most of a product's surface.
It fails at the moments that decide adoption: a newcomer's first hour, a major
version migration, a concept with no analog in what the reader already knows.
Instructional design is the targeted response to those moments, not a style for
every page.

**Its limits come from the setting it was built for.** Classic instructional
design assumes a known audience who starts at the beginning and stays to the
end. Developers arrive from a search result in the middle of a sequence, skip
whatever looks familiar, and leave as soon as they have what they need.
Objectives also decay into ritual: a "you will learn" line can satisfy a checker
and still describe nothing observable. And design produces a hypothesis about
learning, not proof of it; only [assessment](assessment.md) or reader behavior
can confirm the hypothesis.

**For documentation work, the payoff is a defense against expertise.** Authors
know the product too well to see the steps they skip. Structural commitments
make those assumptions visible: an author who must write the entry state has to
decide what the reader already knows. [Learner task
analysis](learner-task-analysis.md) supplies the objectives, [learning
science](learning-science.md) explains why the commitments work, and [cognitive
load](cognitive-load.md) explains what they protect.

## How this applies to your role

A good objective for this work fits in one line: take a developer "from a
clean environment to a working result". That is an instructional objective written in behavioral
terms, with its starting state named. It describes design, not writing.

It matters on an ordinary Tuesday because most developer documentation is
written by people who already know the thing, and expertise is the enemy of
instruction. An expert cannot see which of their steps are inferential leaps,
having stopped making those leaps years ago. Structural commitments are the
defense: if every page must declare its prerequisites, the author is forced to
notice what they were assuming.

## The golden path

Audit a corpus for four structural commitments, and find out what auditing
your own writing actually costs. About thirty-five minutes.

**Step 1: four commitments, chosen because a script can check them**

| Commitment | In this corpus | Checkable as |
|---|---|---|
| Objective | What the exercise produces | A stated result at its end |
| Entry state | What the reader must already know | A prerequisites line |
| Practice | Something to do, not to read | The [golden path](golden-paths.md) itself |
| Verification | How the reader knows it worked | A "Putting it into practice" section |

These are not the only possible commitments. They are four that a program can
verify, which is what makes them worth adopting over good intentions.

**Step 2: audit the corpus**

```python
for c in [x for x in reg.concepts if x.status == "complete"]:
    t = (docs / c.page).read_text()
    if c.prerequisites and "**Prerequisites:**" in t:   has["prereq"] += 1
    if DURATION.search(t):                              has["dur"] += 1
    if re.search(r"\*\*What you (?:built|learned)", t):  has["result"] += 1
    if "## Putting it into practice" in t:                       has["proof"] += 1
```

```
complete pages: 82

  prereq stated      55/73   (75%)
  duration stated    75/82   (91%)
  closing result     78/82   (95%)
  proof section      82/82   (100%)
```

(The audit below ran when the corpus was 82 pages. At version 0.2.0, with 120
pages, the same four commitments stand at 103/103, 120/120, 120/120 and
120/120.)

Two of those four numbers are wrong, and working out which is the real lesson
of this page.

**Step 3: the prerequisite number was counting labels, not commitments**

```
prerequisite markers in use:
  **Prerequisites:**   46
  **Read first:**      28
concepts with no prerequisites at all: 9
```

Coverage was already complete. The corpus was using **two labels for one
structural element**: hand-written pages said "Prerequisites", pages that began
in the [scaffold](templates-scaffolding.md) said "Read first", because that is the string the scaffold
emitted.

A real defect, just not the one the number suggested. A reader meeting both
labels does not infer two conventions, they experience inconsistency, and the
entry-state commitment stops being recognizable as a commitment at all. Fixed
by standardizing on one label, changing the scaffold, and asserting it in a
test so it cannot drift back.

```
labels in use after the pass: {'Prerequisites:': 74}
prereq coverage: 73/73
```

On the corpus as it stands: 106 occurrences, 103 of 103 concepts that have
prerequisites. The other three are the label quoted in prose or code, on this
page and on the templates page, which the check rightly ignores.

**What this fix got wrong**, which took a while to see. It standardized the
label that had surfaced and asserted that one label in a test, and that is
exactly as far as it went. Three more elements were carrying two wordings each
at the time, in other sections, and the test written here could not have seen
any of them, because it was a test about prerequisites rather than about
labels.

The [assessment](assessment.md) page found the second pair independently,
months later, by measuring something else entirely. All four are standardized
now, against `STRUCTURAL_LABELS` in `registry.py` rather than against a string
written into a test. **A fix applied to the instance is not applied to the
class**, and the way to tell the difference is whether the check you add
afterward could find a defect you had not already found.

**Step 4: the duration number was the line-wrapping bug**

Seven pages appeared to state no duration. All seven state one:

```
docs/concepts/content-lifecycle.md:  "... falsifiable. About thirty
                                      minutes. This uses this guide's own ..."
```

The number and its unit were separated by a line break, and the pattern's
`[- ]?` does not match a newline. Normalizing whitespace before searching:

```
duration stated: 82/82
```

This is the third time in this project that measuring wrapped prose per line
has produced a confident wrong answer, which is worth more than the result.

**Step 5: count the real failures, then fix them**

With both measurements corrected, exactly one commitment was genuinely
incomplete:

```
golden paths with no stated result: 4/82
   diataxis, antora, github-actions, mcp
```

Four exercises that ended without telling the reader what they now had.
Writing those four closings took ten minutes, and each one forced the useful
question: what *did* this exercise produce? On `diataxis` the answer came out
sharper than the page's own introduction.

```
golden paths with no stated result: 0/82
```

**Step 6: the finding worth carrying out of here**

Count the attempts. Across this corpus, eight successive audits of my own
writing returned plausible wrong numbers:

| Attempt | Wrong because |
|---|---|
| Golden path structure | Split sections on `## `, which golden paths write inside heredocs |
| Duration, first try | Matched only "About N minutes" |
| Duration, second try | Matched per line, and prose wraps |
| Duration, third try | Word list omitted the hyphenated numbers |
| Sentence length | Front matter counted as prose |
| Sentence length, again | `."` not treated as a sentence ending |
| Sentence length, third | A naive fence toggle counted shell commands as prose |
| Prerequisites | Two labels for one element |

Every one produced a number a reasonable person would have published. Five of
the eight would have gone into this guide as findings.

The instructional-design point is not "be careful". It is that **the audit is
an artifact with the same defect profile as the corpus it measures**, and it
needs the same treatment: a fixture with a known answer before you believe any
number it gives you about something you care about.

**What you built.** Four structural commitments, measured honestly, four pages
repaired, one label standardized, and a calibrated distrust of your own first
number.

## Reference

### Objectives in behavioral terms

| Weak | Behavioral |
|---|---|
| "Understand authentication" | "Obtain a token and make an authenticated call" |
| "Learn about retries" | "Configure a retry policy and observe a backoff" |
| "Get familiar with the CLI" | "Install the CLI and list your widgets" |
| "Know the architecture" | "Trace one request through all three services" |

The test is whether you could watch someone and tell whether they had done it.
"Understand" fails that test, which is why "to a working result" is better written than most objectives in
actual curricula.

### Where expertise hurts

| Expert behavior | Consequence for the reader |
|---|---|
| Omitting a step that is automatic for them | A silent prerequisite |
| Using the internal name for a thing | Unfindable and unsearchable |
| Explaining why before what | The reader has nothing to attach it to |
| Choosing the elegant path over the common one | Correct and not useful |
| Assuming the goal is obvious | The reader does not know what they are building |

[Cold-start testing](coldstart-testing.md) is the mechanical defense against
the first row. The others need a human reader, which is why
[assessment](assessment.md) is a separate concept.

### What instructional design is not

| Not | Because |
|---|---|
| Making content friendlier | Tone is not structure |
| Adding more explanation | Usually raises [load](cognitive-load.md) |
| A [learning management system](lms-administration.md) | That is delivery |
| Quizzes | One kind of [assessment](assessment.md), often the weakest |
| Writing for beginners | It applies at every level of expertise |

### The commitments, and what each one costs

| Commitment | Costs | Buys |
|---|---|---|
| Every page states its entry state | One line, and a real decision | Silent prerequisites become visible |
| Every exercise states its duration | One phrase | Readers can decide whether to start |
| Every exercise names its result | Two sentences | The author must know what it produced |
| Every page says how to verify | A section | Separates informing from teaching |
| One label per element | A standardization pass, once | The commitments stay recognizable |

The last row is the one this page learned the hard way, and the one most
corpora get wrong without noticing, because each author is individually
consistent.

## Building it for real

The golden path audits one corpus written by one author for one imagined reader.
Real instructional content has several authors, several audiences and a product
that changes under it, and almost no direct evidence about whether anyone
learned. These are the questions a team has to answer, with the answer this
guide would give.

**Objectives: who writes them, and where do they live?** The writer drafts them
from [learner task analysis](learner-task-analysis.md), and a subject matter
expert confirms they match real work. Store each objective in the page's front
matter or as the first line of the exercise, where a check can find it.
Objectives kept in a planning document drift away from the pages within one
release.

**Entry points: what if readers arrive in the middle?** Assume they will,
because search sends them there. Every page states its own entry state and links
its prerequisites, and no page depends on "as you saw earlier" without a link.
[Learning paths](learning-paths.md) give the intended order; the page must still
work when the order is ignored.

**Product change: how do you keep exercises true as the product moves?** Treat
each golden path as a test. Run it from a clean environment in CI with a [doc
test harness](doc-test-harness.md) and [cold-start
testing](coldstart-testing.md), and fail the build when its stated result stops
appearing. An exercise that silently breaks teaches the reader that the docs
cannot be trusted.

**Audiences: one curriculum or several?** Several, when the tasks differ. An
administrator and an application developer need different objectives even for
the same feature. Share reference and explanation across them, and write
separate tutorials and paths only where the task analysis shows different work.
Do not fork content just because job titles differ.

**Ritual: how do you stop the commitments becoming boxes to tick?** Check the
structure automatically and read the substance by hand. Each quarter, sample a
few pages and ask whether the objective is observable and the verification step
would catch a failure. A [docs review](docs-review.md) checklist item that asks
"could you watch someone do this?" catches more than another linter rule.

**Evidence: how do you know the design teaches?** Measure what readers do, not
what the pages contain. Completion of exercises, [time to first
success](time-to-first-success.md), repeat support questions and [implementation
feedback](implementation-feedback.md) are the signals available without a
classroom. Where a course justifies the cost, add real
[assessment](assessment.md) with a check the learner can fail.

**Formats: do the commitments change for workshops, labs and video?** No; the
delivery changes and the commitments do not. A [workshop](workshops.md) still
needs an entry state and a result, a lab still needs a verification step, and a
[screencast](screencasts.md) still needs an objective stated at the start.
Delivery decisions, including an [LMS](lms-administration.md), come after the
design rather than before it.

**Ownership: who owns a learning experience that spans many pages?** Give each
path or course one named owner who is responsible for its objectives and its
evidence. Page authors own their pages; the path owner owns whether the sequence
produces the result. Without that owner, every page can meet its commitments
while the whole path fails.

## Explaining it to your team

**Lead with the difference between the two jobs.** "A reference page is done
when it is accurate. A tutorial is done when a stranger finishes with a working
result, which is a claim about the reader rather than the page. So I hold pages
to structural commitments: declare the entry state, state the duration, name
the result, say how to verify. Four things a script can check, which is why I
chose those four."

**The follow-up is usually about expertise.** The honest answer is that authors
cannot see their own inferential leaps, so this needs mechanisms rather than
care. Cold-start testing catches undeclared prerequisites; a required
prerequisites line forces the author to decide what they are assuming; the rest
needs a real reader, which is the limit of what tooling buys you.

**The tradeoff to name.** Structural commitments are a tax on every page
and they can decay into ritual. A prerequisites line reading "none" on forty
pages is noise, and a "what you built" paragraph written to satisfy a checker
is worse than none at all. They work while they force a decision and fail once
they become a form to fill in, and the only way to tell which has happened is
to read what they produced.

**One sharper point.** Auditing your own corpus
is harder than it looks, and the failure is silent. Eight successive measurements of mine returned confident wrong numbers. Front
matter counted as prose. A duration pattern defeated by line wrapping. A fence
parser that counted shell commands as sentences. And two labels for one
structural element, which looked like a quarter of the corpus failing a
commitment it had already met. Five would have been published as findings. An audit script has the same
defect profile as the corpus it measures, so it gets a fixture with a known
answer before any of its numbers are believed.

## Putting it into practice

**The work product.** A corpus whose structural commitments are checked in [CI](documentation-ci.md),
plus the audit and the fixtures that make the audit trustworthy.

**Three things to do, in order:**

1. Pick one commitment, audit a corpus you own for it, then verify the
   measurement by hand against three pages. The hand-check is the step people
   skip and the only one that catches a wrong number.
2. Rewrite your three weakest learning objectives in behavioral terms. "Could
   I watch someone and tell?" is the entire test. The test is falsifiable or
   the objective is not rewritten: if you cannot name the observation that
   would show a reader had failed, the words changed and the objective did
   not.
3. Find an exercise that never says what it produced, and write that sentence.
   It is the fastest way to discover an exercise that produces nothing.

**How to tell it is working.** `fieldguide audit` prints
the four commitments on demand, which is the whole of the claim: a
seven-section page contract enforced in CI, a prerequisite graph with no
cycles, 109 of 109 prerequisite lines, and 126 of 126 golden paths stating a
duration and naming a result. Every figure in this page's golden path comes
from that command rather than from a transcript, and its test fixtures pin the
three measurement bugs described above so they cannot come back.

What that does **not** establish is the thing the concept is actually about.
The commitments are met; whether meeting them teaches anybody is a claim about
readers, and there are none. The [demonstrated](../demonstrated.md) page
records this as `partial` for that reason.

## Further reading

Each source was opened and checked on 30 November 2026.

- [First principles of
  instruction](https://link.springer.com/content/pdf/10.1007/bf02505024.pdf), M.
  David Merrill, Educational Technology Research and Development, 2002. A short
  synthesis of what instructional theories agree on: real problems, activation,
  demonstration, application and integration. The best single paper for a writer
  new to the field.
- [Understanding by Design
  Framework](https://files.ascd.org/staticfiles/ascd/pdf/siteASCD/publications/UbD_WhitePaper0312.pdf),
  Jay McTighe and Grant Wiggins, ASCD, 2012. A brief white paper on backward
  design and its three stages. Read it for why evidence is planned before
  activities.
- [4C/ID](https://www.4cid.org/), maintained by Jimmy Frèrejean and Iwan
  Wopereis. The home of the four-component instructional design model, with
  publications, examples and the book *Ten Steps to Complex Learning*. Useful
  when the goal is a whole curriculum rather than a single tutorial.
- [Cognitive Architecture and Instructional Design: 20 Years
  Later](https://core.ac.uk/download/237588613.pdf), John Sweller, Jeroen J. G.
  van Merriënboer and Fred Paas, Educational Psychology Review, 2019. Explains
  the memory research these design rules rest on, and describes 4C/ID as the
  extension of that work to whole courses.

## Related

- [Learning science for developer education](learning-science.md), the research these commitments come from
- [Learner and task analysis](learner-task-analysis.md), where the objectives come from
- [Learning paths and curriculum](learning-paths.md), sequencing across pages
- [Cognitive load in technical content](cognitive-load.md), the mechanism behind first success
- [Assessment and checks for understanding](assessment.md), how you find out it worked
- [Tutorial design](tutorial-design.md), the page-level craft
- [Cold-start testing](coldstart-testing.md), the mechanical half of the entry-state commitment
