---
title: Designing tutorials
summary: "Measuring how long a tutorial leaves the reader without feedback, which is where its defects hide."
description: "Measuring how long a tutorial leaves the reader without feedback, which is where its defects hide."
diataxis: how-to
audience: developer
concept: tutorial-design
tags: [gp, core]
---

# Designing tutorials

*Measuring how long a tutorial leaves the reader without feedback, which is where its defects hide.*

`core` · difficulty 2 · 4h

> Designing tutorials that teach by having the reader build something real.

**Prerequisites:** [Diátaxis](diataxis.md)

**Leads to:** [Sample walkthroughs](sample-walkthroughs.md), [Screencasts and video](screencasts.md)

## What it is

[A lesson](instructional-design.md). The reader follows it to learn, and the working thing at the end is
evidence that they learned rather than the point of the exercise. That is what
separates it from a [quickstart](quickstarts.md), which optimizes for the
working thing and teaches as little as it can get away with.
It is the format where [learning science](learning-science.md) applies most directly, and it should end with an [assessment](assessment.md) rather than only a working result.

A tutorial has to "assume no prior context", which is the hard constraint. The
design question this page is built on is narrower and measurable: **how long
does your tutorial leave the reader with no way to tell whether it is
working?**

## Overview

A tutorial is the page where a newcomer decides whether a product is worth
learning. It has to take someone with no context to a working result, and leave
them able to do something they could not do before. Those two goals pull in
different directions. The working result argues for the fastest route; the
learning argues for doing things in an order that builds understanding. Tutorial
design is the craft of serving both, and its central decision is sequencing.

**The modern approach to software tutorials starts with minimalism.** John
Carroll's research at IBM, published by MIT Press in 1990 as *The Nurnberg
Funnel*, argued that new users should start on real tasks right away, with less
passive reading and explicit support for recognizing and recovering from errors.
That idea runs through most current advice: get the reader doing something real
at once, cut what does not serve the task, and support recovery from errors.

**Diátaxis gives the current vocabulary.** Daniele Procida's framework defines a
tutorial as a lesson for someone acquiring a skill, distinct from a [how-to guide](how-to-guides.md)
for someone who already has it and needs a task done. Its tutorial principles
include showing the learner where they are going, delivering visible results
early and often, and keeping options and alternatives off the path. The
blind-run measurement on this page is a way to check the "early and often"
principle with a number instead of a reading.

**Learning science explains why the principles work.** A tutorial is a worked
example the reader performs. Each step demonstrates one idea and lets the reader
apply it, which is the demonstration and application cycle in [learning
science](learning-science.md). Visible output after each step does two jobs. It
confirms the step worked, and it ties an action to its effect while both are
still in working memory. Seven steps without output means seven actions held in
mind with no confirmation, which is the [cognitive load](cognitive-load.md)
argument for a short blind run.

**The main design choice is between building in architectural order and building
in observable order.** Architectural order follows how the author understands
the system: configuration, then logic, then interface, then run. It feels
principled, and it defers all feedback to the end, so defects accumulate and
surface together, as the golden path shows. Observable order gets something
running in step 1 and changes it in each later step. It is harder to write,
because the author must find a version of the program that is small enough to
run first.

**Tutorials sit among neighboring formats, and confusing them is the most common
failure.** A [quickstart](quickstarts.md) optimizes for a working thing and
teaches as little as possible. A how-to guide assumes skill and solves one task.
A [sample walkthrough](sample-walkthroughs.md) explains code that already
exists. A [screencast](screencasts.md) can show a tutorial but not let the
reader verify their own work. A tutorial that tries to be all of these, with
alternatives, deep explanation and production hardening, becomes a page nobody
finishes.

**Explanation is where advice seems to conflict.** Diátaxis tells authors to
minimize explanation and link to it instead; this page lists explanation as
essential. Both hold once the scope is clear. Each step needs enough explanation
to say what it does and what the reader should notice. Why the system is
designed that way belongs on an [explanation page](explanation-docs.md), as the "What to cut" table
says.

**The limits of tutorial design are reliability and evidence.** A tutorial
depends on a product, a toolchain and an environment, all of which change, and a
tutorial that fails for some readers teaches them distrust. Structural checks,
such as blind-run length and [cold-start testing](coldstart-testing.md), show
where defects can hide and whether the steps still run. Only a reader who does
not know the product shows whether the explanation lands, which is why
[assessment](assessment.md) closes the loop.

**For documentation work, a good tutorial is the cheapest adoption lever
available.** It is a single page that decides whether a reader continues to the
rest of the docs. Its quality is also measurable: steps before first output,
longest blind run, completion and [time to first
success](time-to-first-success.md).

## How this applies to your role

This matters because a tutorial is where a reader decides whether the product is for them,
and because its failures are structural rather than stylistic.

The common structural failure is sequencing. An author who knows the
architecture builds it in architectural order: configuration module, then
domain logic, then the interface, then run it. That is how you would build it
if you already understood it, and it means the reader types for twenty minutes
before anything can possibly produce output. Every mistake they make in those
twenty minutes surfaces at once, at the end, attributed to the wrong place.

That is a measurable property, not a matter of taste, which is what the golden
path demonstrates.

## The golden path

Measure blind-run length on two tutorials, then watch what a long one hides.
About forty minutes.

**Step 1: the same tutorial, sequenced two ways**

The architectural ordering, eight steps, output only at the end:

````bash
mkdir -p tut-demo && cd tut-demo
cat > tut-bad.md <<'MDEOF'
# Build a sync tool

## Step 1
```bash
mkdir sync && cd sync
```
## Step 2
```bash
python3 -m venv .venv && source .venv/bin/activate
```
## Step 3
```bash
pip install widget click
```
## Step 4
```bash
mkdir src tests
```
## Step 5
```bash
cat > src/config.py <<'EOF'
DEFAULTS = {"retries": 5}
EOF
```
## Step 6
```bash
cat > src/sync.py <<'EOF'
from .config import DEFAULTS
def run(): return DEFAULTS
EOF
```
## Step 7
```bash
cat > src/cli.py <<'EOF'
import click
@click.command()
def main(): print(run())
EOF
```
## Step 8
```bash
python -m src.cli
```
```
{'retries': 5}
```
MDEOF
````

And the same lesson sequenced so that something runs immediately, then grows:
step 1 gets a working command-line tool that prints a message, step 2 adds the
configuration.

**Step 2: measure the blind run**

A step gives feedback when it shows expected output, which by this guide's
convention is an untagged fence alongside the commands:

```python
OPEN = re.compile(r"^```(\w*)\s*$", re.M)

def has_output_block(step):
    openers = OPEN.findall(step)[::2]   # fences alternate open/close
    return any(t == "" for t in openers)

fb = [has_output_block(s) for s in steps]
longest = cur = 0
for f in fb:
    cur = 0 if f else cur + 1
    longest = max(longest, cur)
```

```
tut-bad.md     steps= 8 feedback_at=[8] first=8 longest_blind_run=7
tut-good.md    steps= 2 feedback_at=[1, 2] first=1 longest_blind_run=0
```

Seven steps on faith against zero. The first number to care about is
`first`: the reader of the bad tutorial has no evidence anything works until
step 8.

**Step 3: follow the bad tutorial exactly and see what happens**

```bash
python -m src.cli; echo "exit=$?"
```

```
exit=0
```

Nothing. No output, no error, exit zero. The reader has done eight steps and
the tutorial's final command produces silence, so they cannot tell whether they
succeeded, mistyped something, or are looking at a broken tutorial.

The cause is that step 7 wrote a `click` command and no `if __name__ ==
"__main__"` guard, so `python -m` imports the module and exits.

**Step 4: add the guard, and find the next defect**

```bash
cat >> src/cli.py <<'EOF'
if __name__ == "__main__":
    main()
EOF
python -m src.cli
```

```
    def main(): print(run())
                      ^^^
NameError: name 'run' is not defined
```

A second defect: step 7's `cli.py` never imports `run` from `sync.py`.

**Two independent defects, stacked across seven unverified steps, and the
first symptom was silence.** Any one of them would have been obvious the moment
the reader ran something. The sequencing is what let them accumulate.

**Step 5: the rule that follows**

Order the tutorial so that something observable happens as early as possible,
and keep the blind run short:

| Metric | Target |
|---|---|
| Steps before first observable output | 1 |
| Longest run of steps with no output | 1, or 2 at most |
| Final step produces something | Always; silence is not success |

The reordering is not cosmetic. The good version reaches a working
command-line tool in step 1 and then *changes* it in step 2, which is more
work to write and strictly better to follow, because every defect is
attributable to the step that introduced it.

**What you built.** A measurement that turns tutorial sequencing from a
stylistic preference into a number, and a demonstration of what the number
predicts.

## Reference

### Tutorial against its neighbors

| | Tutorial | [Quickstart](quickstarts.md) | How-to | [Walkthrough](sample-walkthroughs.md) |
|---|---|---|---|---|
| Goal | Learning | Working, fast | One task done | Understanding existing code |
| Reader builds | Yes, incrementally | Minimal | Nothing new | Nothing |
| Explanation | Essential | Almost none | Brief | Essential |
| Detours | If they teach | Never | No | Not applicable |
| Length | As long as the lesson | Shortest possible | One task | One sample |

### Design rules that hold up

| Rule | Why |
|---|---|
| Something runs in step 1 | See the golden path |
| Every step is verifiable | So defects are attributable |
| One new idea per step | Two ideas per step means an ambiguous failure |
| Build up, do not reveal | A finished file dropped in teaches nothing |
| The reader types, you explain | Not the other way round |
| Nothing unexplained | "Assume no prior context" |
| State the time and the result up front | So the reader can decide to start |

The "build up, do not reveal" rule is where architectural ordering comes from
and where it goes wrong. Building up is right; building up in the order *you*
would build it is not, because that order defers running anything.

### What to cut

| Cut | Where it goes |
|---|---|
| Alternatives and platform variants | A how-to |
| Why the design is the way it is | An explanation |
| Every option on every command | Reference |
| Error handling the lesson does not need | A later tutorial |
| Production concerns | An operations guide |

A tutorial that handles errors properly is a tutorial nobody finishes. Say that
you are deliberately omitting it, and link where it is covered.

### Testing a tutorial

| Check | Catches |
|---|---|
| [Cold-start test](coldstart-testing.md) | Undeclared dependencies, missing steps |
| Output assertion per step | The silent-success failure in step 3 |
| Blind-run measurement | Sequencing that hides defects |
| A reader who does not know the product | Everything else, and nothing else can |

The last row is irreplaceable. Blind-run length tells you where defects *can*
hide; only a real learner tells you whether the explanation lands.

## Building it for real

The golden path measures two short tutorials in one clean environment, with a
product that does not change. Real tutorials run against moving dependencies on
several platforms, are written by many authors, and are followed by readers who
stop halfway. These are the questions a team has to answer, with the answer this
guide would give.

**Testing: how do you keep a tutorial working?** Run it in CI, end to end, from
a clean environment, on every change to the tutorial and on a schedule against
the product. Assert the expected output of every step, not just a zero exit
code, because the golden path's worst failure was silence. A [doc test
harness](doc-test-harness.md) and [cold-start testing](coldstart-testing.md) are
the tools; [code sample validation](code-sample-validation.md) covers the
samples inside it.

**Platforms: how do you handle Windows, macOS and Linux?** Pick one environment
for the tutorial and state it, and provide a hosted or containerized environment
for readers who are on something else. Inline platform variants double the
reader's decisions at every step. If the audience is genuinely split, write the
variant steps as tabs that show one platform at a time, and test each tab.

**Environments: should the reader install anything at all?** For a first
tutorial, prefer a browser sandbox or a container where the product is already
installed, so the lesson starts with the product rather than the toolchain. Keep
a local-install tutorial as a second step for readers who will build with it.
[Reproducible environments](reproducible-environments.md) and [ephemeral
environments](ephemeral-environments.md) cover the options.

**Versions: what happens when the product changes behavior?** Pin dependency
versions in the tutorial, test against the next release before it ships, and
update the tutorial in the same release as the change. A tutorial pinned to an
old version with no warning is worse than none. [Versioning](versioning.md)
covers versioned pages when several releases are supported.

**Long tutorials: how do you handle a lesson that takes more than an hour?**
Split it into parts that each end in a working state and can be resumed. Provide
the finished code for each part, so a reader who stops can start the next part
without redoing earlier ones. If a lesson is long because it covers alternatives
or production concerns, cut those instead, as the Reference section advises.

**Errors: how much troubleshooting belongs in a tutorial?** Only the mistakes
you have seen readers make, placed at the step where they happen, with the
symptom they will see. A general troubleshooting section at the end is too far
from the error. Collect those mistakes from [developer feedback
loops](developer-feedback-loops.md) and support tickets, and remove entries once
the product stops producing the error.

**Authors: how do you keep many authors consistent?** Give them a template with
the structure fixed: stated result and time, prerequisites, steps with expected
output, and a closing check. Enforce blind-run length and expected output in
review and CI. [Templates and scaffolding](templates-scaffolding.md) is where
those rules live.

**Evidence: how do you know a tutorial teaches?** Track where readers stop with
[docs analytics](docs-analytics.md), compare completion against stated time, and
watch one newcomer follow it each major release. Measure [time to first
success](time-to-first-success.md) for the product overall. A tutorial that is
completed but followed by the same support questions is producing working code
without understanding.

## Explaining it to your team

**Lead with the measurement.** "The structural failure in tutorials is
sequencing. An author who knows the architecture builds it in architectural
order, so the reader types for twenty minutes before anything can produce
output. I measure the longest run of steps with no observable result: on an
eight-step tutorial written that way it was seven, and two independent
defects were hiding in it with silence as the only symptom."

**The follow-up is the difference from a quickstart**, and the answer is the
goal: a tutorial optimizes for learning and may take a longer route if the
detour teaches; a quickstart optimizes for working and teaches as little as it
can. Merging them produces a page too long to be one and too thin to be the
other.

**The tradeoff to name.** Keeping the blind run short costs you
refactoring inside the tutorial: the good version builds a working thing in
step 1 and then rewrites part of it in step 2, which is more words and feels
less elegant than building the final structure once. Some readers notice and
object. It is still right, because attributable failure is worth more than
elegance in a document whose readers are guaranteed to make mistakes.

**One sharper point.** Silence is not success. A tutorial whose final command
produces no output cannot tell the reader anything, and it will hide real
defects indefinitely: mine exited zero with two bugs in it. Every step that
runs something should show what the reader will see, and the final step most of
all.

## Putting it into practice

**The work product.** A tutorial with output shown at every step, a cold-start
test, and a measured blind-run length.

**Three things to do, in order:**

1. Run the blind-run measurement over a tutorial you own. Anything above 2 is
   worth reordering.
2. Follow your own tutorial in a fresh environment and note the first point at
   which you could tell it was working. That number is the one readers feel.
3. Check that your final step produces output. Silent final steps are common
   and they make the whole tutorial unfalsifiable.

**How to tell it is working.** `docpack`'s
`docs/tutorials/getting-started.md` is the demonstration, recorded on the
[demonstrated](../demonstrated.md) page: five steps, nine code blocks, one
route, no choice offered before first success, with `scripts/coldstart.sh`
running the whole thing in a fresh virtual environment and asserting the exact
output it promises. What is missing is a reader: nobody has yet run it blind,
so the blind-run count is zero. That number is the claim worth making, because
it is checkable by anyone who disagrees.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Tutorials](https://diataxis.fr/tutorials/), Daniele Procida, Diátaxis. The
  clearest statement of what a tutorial is for and how to write one, including
  visible results early and perfect reliability. The principles this page
  measures.
- [The difference between a tutorial and how-to
  guide](https://diataxis.fr/tutorials-how-to/), Daniele Procida, Diátaxis. Why
  two formats that look alike serve different readers, and what goes wrong when
  they are merged.
- [The tutorial template](https://www.thegooddocsproject.dev/template/tutorial),
  The Good Docs Project. A practical template guide covering objectives,
  prerequisites, step writing, working code samples and next steps. A good
  starting template for a team.
- [Minimalism at
  30](https://www.tcworld.info/e-magazine/column/minimalism-at-30-1103),
  Nicoletta A. Bleiel and John Carroll, tcworld, 2021. A retrospective on
  minimalist instruction three decades after *The Nurnberg Funnel*, coauthored
  by its originator. Part of the article sits behind a login.

## Related

- [Diátaxis](diataxis.md), which separates this from the other three types
- [Quickstarts that survive contact](quickstarts.md), the page this is often confused with
- [Sample walkthroughs](sample-walkthroughs.md), the inverse: explaining code that exists
- [Cold-start testing](coldstart-testing.md), what verifies the steps
