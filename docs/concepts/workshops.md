---
title: Workshops and hands-on labs
summary: "A three-hour workshop covers about one step of a thirty-four-hour path, so the design question is which step genuinely needs a room."
description: "A three-hour workshop covers about one step of a thirty-four-hour path, so the design question is which step genuinely needs a room."
diataxis: how-to
audience: developer
concept: workshops
tags: [edu, supporting]
---

# Workshops and hands-on labs

*A three-hour workshop covers about one step of a thirty-four-hour path, so the design question is which step genuinely needs a room.*

`supporting` · difficulty 2 · 4h

> Running hands-on workshops and labs, a standard developer-relations deliverable.

**Prerequisites:** [Learning paths and curriculum](learning-paths.md), [Reproducible environments](reproducible-environments.md)

**Leads to:** [Field enablement](field-enablement.md)

## What it is

A fixed block of time in which a group works through material together, with
someone present who can unblock them. The defining constraint is not the
content, it is **synchrony**: everyone has to be at the same place at the same
time, so the slowest person sets the pace and any environment failure strands
one attendee while the room moves on without them.

Everything that makes workshop design different from writing a [tutorial](tutorial-design.md)
follows from that constraint.

## Overview

A workshop puts a group of developers in a room, physical or virtual, for a
fixed block of time, with someone present who can help when they get stuck. It
is the most expensive way to deliver technical material per person, and it
survives because it does something no page or video can: it lets you watch
people try your material and fail, live, while you can still help them and learn
from it.

**Synchrony is the constraint that shapes everything.** Everyone starts together
and ends together. The slowest attendee sets the pace, and an environment
problem on one laptop strands that person while the room moves on. A
[tutorial](tutorial-design.md) that takes an hour alone may take three in a
room, because of setup, questions and the spread between the fastest and slowest
finishers. Most workshop failures are a failure to budget for that spread, which
is why the reference section starts with a time budget rather than with content.

**The strongest body of practice comes from the Carpentries.** Software
Carpentry began as a short course at US national laboratories and grew into a
volunteer network running workshops worldwide; Greg Wilson's "Lessons Learned"
paper describes what that scale taught them. Their instructor training, and
Wilson's book *Teaching Tech Together*, codified habits that developer workshops
now borrow: participatory live coding, in which the instructor types and
attendees follow; going slowly and narrating each action; treating the
instructor's own mistakes as teaching; and colored sticky notes so attendees can
signal "done" or "stuck" without interrupting. These are formative
[assessment](assessment.md) built into the room.

**A workshop has four parts that have to work together.** The *environment* must
be ready in minutes for every attendee, which in practice means a container, a
pre-built package cache or a [hosted environment](ephemeral-environments.md), as
the strategies table compares. The *material* is a written path that exists
before any slides, so the handout outlives the day. The *pacing plan* includes
checkpoints, stretch tasks for fast finishers and a planned point to move on.
The *helpers*, enough that a stuck attendee waits a minute rather than ten,
unblock individuals so the instructor can keep the room together.

**Compared with the alternatives, workshops trade reach for signal.** A tutorial
page or a [screencast](screencasts.md) reaches anyone, at any time, at no
marginal cost. A workshop reaches a few dozen people once. In exchange it shows
you exactly where people get stuck, which is why the reference table argues that
the material most worth a room is the material that confuses people, not the
material you are most comfortable teaching.

**The limits are cost, scale and the conference calendar.** Each delivery costs
a day of several people's time. Results do not transfer cleanly from one
audience to the next. And because many workshops are booked for events, the date
and abstract often exist before the content, which produces the characteristic
failure of material scoped like a learning path and delivered as a sprint.

**For documentation teams, the workshop is a research instrument as much as a
teaching format.** Every place a room stalls is a defect in the underlying
tutorial, quickstart or environment. Teams that record those stalls and fix the
written material get better docs for every reader who never attends. Workshops
also lead directly into [field enablement](field-enablement.md), where the
people in the room are the ones who will run the next workshop.

## How this applies to your role

Two reasons, and only one of them is about teaching.

The honest teaching reason is that a room is the only place you can watch
people fail. [Assessment](assessment.md) over a corpus tells you whether your
tasks are well formed; it cannot tell you where readers get stuck. Twenty
people attempting your [quickstart](quickstarts.md) in front of you produces that information in
forty minutes, and it is the highest-quality signal available anywhere in this
job.

The other reason is that workshops are a [developer-relations](developer-advocacy.md) deliverable with a
conference schedule attached, which means the date is fixed before the content
exists. Worth naming, because it drives the characteristic failure: a workshop
scoped as though it were a tutorial, discovered on the morning to be three
times too long.

## The golden path

Measure the two things that decide whether a workshop works: what the
environment costs, and how much material fits. About thirty minutes, and both
numbers are worse than people expect.

The second half is committed as `drills/workshop_arithmetic.py`, which computes
it from the registry rather than quoting a figure. The first half is not, and
cannot be: it needs a network, a stopwatch and a particular machine, and the
numbers below are one run on one of them. Treat the shape as the claim and the
seconds as an anecdote.

**Step 1: time the setup, in ideal conditions**

This is a quiet cloud machine with a warm package index and a fast link, which
no attendee will have. Nothing checks these seconds, so do not reuse them:

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install mkdocs mkdocs-material pyyaml pytest
```

```
venv_create_s=3
pip_upgrade_s=3
deps_install_s=14
packages_installed=34
bytes_on_disk=94697572
first_build_s=0  rc=0
total_s=21
```

Twenty-one seconds. The number that matters is underneath it:

```
requested=4   installed=34
```

**Four packages asked for, thirty-four installed.** The failure surface of this
workshop is thirty-four independent resolutions, not four, and every one can
resolve differently on an attendee's laptop depending on their Python version,
their existing site-packages, their corporate proxy, and what pip decides is
newest that morning.

Ninety-five megabytes per attendee, times a room.

**Step 2: remove the network from the room**

The mitigation is to resolve the dependency graph once, in advance, and ship
the result:

```bash
pip download --dest wheelhouse mkdocs mkdocs-material pyyaml pytest
pip install --no-index --find-links wheelhouse mkdocs mkdocs-material pyyaml pytest
```

```
wheelhouse_build_s=2   files=33   bytes=28411989
offline_install_s=6    rc=0       packages=34
```

Six seconds instead of fourteen, 28 MB on a stick or on a laptop serving the
room, and, more importantly, **the same thirty-four packages for everybody**.
The resolution happened once, on a machine you could inspect.

That last property is the whole value. Speed is a bonus; determinism is the
reason, because a workshop where two attendees have different transitive
dependencies is a workshop where you debug one laptop while eighteen people
watch.

**Step 3: the arithmetic that kills most workshop plans**

This guide's [first-week path](../paths/first-week.md) is ten concepts.
`drills/workshop_arithmetic.py` reads them out of the registry, so the numbers
below are the current ones rather than the ones that were true when this page
was written:

```
  Technical writing as a craft                     8h
  Treating docs, setup and samples as one product  3h
  Docs-as-code                                     2h
  Markdown and its dialects                        2h
  Git authoring workflows for writers              4h
  Diátaxis                                         2h
  Choosing a static site generator                 3h
  MkDocs and Material                              4h
  Link checking                                    2h
  Documentation CI                                 4h
                                            total 34h
```

A three-hour workshop, after setup and questions, offers perhaps two hours of
hands-on time.

```
two hours against the 34-hour first-week path: 6%
shortest path in the guide: answer-engines, 8 concepts, 24h (8%)
concepts in this corpus of 3h or less: 54/123
```

That second line is here because of a mistake. This page used to call
first-week the shortest path in the guide, which it was, until a six-concept
domain path was added and took the title by ten hours. The claim was prose, the
answer was in `concepts.yaml`, and nothing connected them, so the page was
wrong for as long as it took somebody to compute it. The drill now prints the
shortest path by name and a test compares it to this block, which is the only
reason the sentence you are reading is true. It has already moved once more:
the answer-engines path, added later, ties the domain path at twenty-four
hours and is listed first, so the drill now names it.

Note which direction the correction goes. The shortest path in the guide is
twenty-four hours, so two hours of hands-on time is eight percent of it rather
than six. The superlative was wrong and the argument got worse.

**A three-hour workshop covers about one step of a ten-step path.** Not a
compressed version of the path. One step of it.

Most workshop abstracts promise the path. The abstract is written in June for a
conference in October, it says "learn to build and ship a documentation
pipeline", and in October somebody tries to deliver thirty-four hours in three.

**Step 4: the design consequence**

If a workshop is one step, the only question worth asking is **which step needs
a room**, and the answer is not the most important step.

```
Needs a room:   failure is confusing, recovery needs judgment, and
                seeing the person next to you helps
Does not:       mechanical, well documented, succeeds first time
```

On this path, "Documentation CI" needs a room, because its failures are
environmental and a stuck attendee cannot read their way out. "Markdown and its
dialects" does not, however foundational, because a page explains it perfectly
and nobody gets stuck.

That inverts the usual instinct, which is to start at step 1 and get as far as
possible. Starting at step 1 spends the room's scarce resource, a person who
can unblock you, on the material least likely to need one.

**Step 5: what to do with the other nine steps**

Send them. A workshop that covers one step well and hands out a path for the
rest is honest; a workshop that gallops through ten produces twenty people with
a broken environment and a folder they will not reopen.

The handout is the artifact that survives the room, which is the argument for
having the written path exist first. A workshop built on top of a curriculum is
an afternoon's work. A workshop that *is* the curriculum gets rebuilt every
time it is delivered.

**What you built.** A measured setup cost of 34 packages and 95 MB per
attendee, an offline wheelhouse making it deterministic in six seconds, and the
arithmetic showing a three-hour workshop is one step of a ten-step path.

## Reference

### A three-hour block, honestly budgeted

| Minutes | Spent on | Notes |
|---|---|---|
| 20 | Environment, including the two people it fails for | Always; plan it rather than absorb it |
| 10 | What we are building and why | Shorter than you want it to be |
| 100 | The hands-on material | The entire teaching budget |
| 20 | Questions, and the slowest finishers | Not optional |
| 30 | Overrun nobody planned | Something will go wrong |

The last row is the one people leave out, and it is why workshops overrun,
rather than any individual mistake inside them.

### Environment strategies

| Strategy | Cost in the room | Determinism | Fails when |
|---|---|---|---|
| "Install these four packages" | 15 to 40 minutes | None | Always, for somebody |
| Wheelhouse on a stick or local server | Under a minute | High | Someone has the wrong Python |
| Container image, pre-pulled | Under a minute | Very high | Docker is absent or disallowed |
| [Hosted environment](ephemeral-environments.md) per attendee | Zero | Total | The venue wifi dies |
| Attendees set up beforehand | Zero, for the prepared | None | Half of them do not |

The last row is the plan most workshops actually have, and the honest reading
is that it is not a plan. Pair it with one of the others.

### What needs a room

| Needs it | Does not |
|---|---|
| Failure modes that are confusing | Anything that works first time |
| Judgment calls with no single right answer | Mechanical procedure |
| Work people will not start alone | Work they will happily read |
| Anything where watching a neighbor helps | Reference material |
| Material where *you* need to watch them | Material you already have feedback on |

The bottom-right cell is the trap: well-understood material is the most
comfortable thing to teach and the least worth the room.

### Workshop against the alternatives

| | Tutorial page | Screencast | Workshop |
|---|---|---|---|
| Pace | The reader's | The video's | The slowest attendee's |
| Scales | Indefinitely | Indefinitely | 20 to 30 |
| Cost per delivery | Nothing | Nothing | A day |
| Shows where people stick | No | No | Yes, immediately |
| Survives the day | Yes | Yes | Only the handout does |

The fourth row is why workshops earn their cost even when the teaching is
mediocre, and the fifth is why the handout matters more than the slides.

### Failure modes

| Failure | Prevention |
|---|---|
| Setup eats an hour | Step 2, plus a greeter who starts people early |
| Scoped as a path, delivered as a sprint | Step 3's arithmetic, before the abstract |
| One broken laptop stops the room | A spare hosted environment, and permission to move on |
| Everyone finishes at a different time | A stated stretch task for the fast |
| Nobody asks anything | A planted checkpoint question, not an invitation |
| The material exists only as slides | Write the path first |

## Building it for real

The golden path times one setup on a quiet cloud machine and does the arithmetic
for one session. A real workshop program runs at conferences and customer sites,
online and in person, with instructors who did not write the material and
attendees on locked-down corporate laptops. These are the questions to answer,
with the answer this guide would give.

**Environment at scale: what do you give attendees?** A hosted environment per
attendee for anything with more than a handful of dependencies, with a container
image as the offline fallback. Pre-workshop setup instructions are fine as a
bonus, never as the plan. Test the exact environment on the venue's network or a
network like it, the day before.

**Corporate laptops: what if attendees cannot install anything?** Assume some
cannot. Browser-based environments avoid the problem; containers do not, because
many managed machines block Docker. Say in the registration page what the
workshop needs, and have spare hosted seats for the people it surprises.

**Instructors who did not write it: how do you make the material deliverable by
others?** Write an instructor guide alongside the attendee handout: timings per
section, the known places people stall, what to cut if behind and the fix for
each common error. Require a dry run, timed, by the new instructor before their
first delivery. This is where workshops meet [field
enablement](field-enablement.md).

**Online delivery: what changes when the room is virtual?** Everything about
visibility. You cannot see who is stuck, so replace sticky notes with a status
channel or reaction emoji, run breakout rooms with a helper in each and check in
at fixed points. Plan for shorter blocks and more breaks; attention fails sooner
on a call.

**Product changes: how do you keep workshop material current?** Keep it in a
repository with the environment definition, and run the workshop's steps in CI
on a schedule like any [code sample](code-sample-validation.md). Pin the product
version the workshop teaches and say so on the first page. A workshop that broke
since the last delivery is found by the CI job, not by the first attendee.

**Cost: what does a hosted environment program cost, and how do you control
it?** Per-attendee compute for the session length plus a buffer, which is
usually small next to staff time. The real risk is environments left running, so
create them with an expiry and tear them down automatically. Set a budget alert
per event.

**Accessibility: who does the default setup exclude?** Attendees using screen
readers, magnification or keyboard-only navigation, and those on slow
connections. Provide the handout as accessible text, not slides, check the
hosted environment with a screen reader and avoid instructions that depend on
color. [Accessibility](accessibility.md) covers the checks.

**Measurement: how do you know a workshop worked?** Record where the room
stalled and how many attendees reached each checkpoint, which the helpers can
note during the session. Completion of the final task is the outcome; the
post-session survey is useful for logistics and little else. Feed the stall
points back into the written material within a week.

## Explaining it to your team

**Lead with the arithmetic, because it is the thing nobody has done.** "A
three-hour workshop has about two hours of hands-on time, and the first-week
path through my curriculum is thirty-four hours; even the shortest is
twenty-four. So a workshop is one step of a
ten-step path rather than a compressed version of it, and the design question
becomes which step needs a room, not how fast I can go."

**The follow-up is usually environments, and this is where the numbers are.** I
asked for four packages and got thirty-four installed, 95 MB per attendee:
thirty-four independent resolutions that can differ on somebody's laptop. So I
resolve once in advance and ship a wheelhouse, 28 MB, six seconds, offline, and
the same thirty-four packages for everybody. Speed is a bonus; determinism is
the reason, because the alternative is debugging one laptop while eighteen
people watch.

**The non-obvious design point.** The step that needs the room is rarely the
most important one. It is the one where failure is confusing and recovery needs
judgment. Foundational material that a page explains perfectly is the most
comfortable thing to teach and the worst use of the only resource a workshop
has.

**The tradeoff to name.** A workshop costs a day and reaches twenty
people; a page costs a day and reaches thousands. The honest justification is
not teaching efficiency, it is that a room is the only place I get to watch
people fail, and that is feedback no analytics produce. A team running one
workshop a quarter purely to collect it, and publishing a page from what it
learned, would be making the right trade.

## Putting it into practice

**The work product.** A wheelhouse or image that installs offline, a timed run of
it, and a workshop plan whose hands-on minutes are written next to the hours of
material it claims to cover.

**Three things to do, in order:**

1. Run `pip download` against your own workshop's dependencies and count the
   files. Write your prediction down first; the gap between four and thirty-four
   is this page's whole subject.
2. Take your next workshop abstract and divide its promised scope by two hours
   of hands-on time. A ratio much over one means the abstract is already wrong,
   and it is far cheaper to fix in June than in October.
3. Ask which step of your material genuinely needs a person in the room. If the
   answer is "all of it", the material has not been written down yet, and
   writing it is the actual task.

**How to tell it is working.** The setup measurements were
executed: 34 packages and 94,697,572 bytes from four requested, a wheelhouse of
33 files and 28 MB built in two seconds, an offline install in six. The path
arithmetic comes from this guide's own registry. What has not happened is a
workshop, so the claims about what needs a room are reasoning from the design
rather than observation, and the [demonstrated](../demonstrated.md) page
records workshops as a partial demonstration: the arithmetic in
`drills/workshop_arithmetic.py`, with no room and no attendees.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Teaching Tech Together](https://teachtogether.tech/), Greg Wilson, Taylor &
  Francis, 2019, free online. The practical handbook for people who teach
  programming in workshops, written from Software Carpentry's experience; read
  it before designing a first workshop.
- [Software Carpentry: Lessons Learned](https://arxiv.org/abs/1307.5448), Greg
  Wilson, arXiv, 2013, revised 2014. How a short training course grew into a
  global workshop program, and what it learned about scale, volunteers and what
  attendees actually needed.
- [Instructor Training: Key
  Points](https://carpentries.github.io/instructor-training/key-points.html),
  The Carpentries, undated. The condensed curriculum for Carpentries
  instructors, including live coding, formative assessment and how to open and
  close a workshop.
- [10 tips and tricks for instructing and teaching by means of live
  coding](https://carpentries.org/blog/2016/04/tips-tricks-live-coding/), Lex
  Nederbragt, The Carpentries blog, 2016. Concrete room habits, from font size
  and pace to sticky notes as status flags.

## Related

- [Learning paths and curriculum](learning-paths.md), the thing a workshop takes one step from
- [Reproducible environments](reproducible-environments.md), the mechanism behind step 2
- [Assessment and checks for understanding](assessment.md), what the room is really for
- [Screencasts and video](screencasts.md), the asynchronous substitute and its limits
- [Developer advocacy](developer-advocacy.md), where the fixed conference date comes from
