---
title: Time to first success
summary: "The best metric in this field, and worth exactly as much as the path you instrumented: a cold-start test passed in nine seconds while a real reader never succeeded at all."
description: "The best metric in this field, and worth exactly as much as the path you instrumented: a cold-start test passed in nine seconds while a real reader never succeeded at all."
diataxis: explanation
audience: developer
concept: time-to-first-success
tags: [meas, core]
---

# Time to first success

*The best metric in this field, and worth exactly as much as the path you instrumented: a cold-start test passed in nine seconds while a real reader never succeeded at all.*

`core` · difficulty 2 · 3h

> Measuring how long a new developer takes to reach a working result, and shortening it.

**Prerequisites:** [Documentation analytics](docs-analytics.md), [Golden paths](golden-paths.md)

## What it is

The elapsed time between a developer deciding to try something and that
developer having it work. Developer-education teams state it as a design
goal, "from a [clean environment](coldstart-testing.md) to a working result", and KnowledgeOps teams
state it as a metric. It is the same quantity from two sides.
When it is long, the [repeat questions](repeat-questions.md) usually say where the time went.

It is the best single number in developer documentation, because it is the only
one that cannot be satisfied by a well-written page. Prose quality, link
health, sample correctness and search ranking are all inputs to it, and none of
them substitutes for it.

Defining it requires two decisions, and both are where the metric usually goes
wrong: when the clock starts, and what counts as success.

## Overview

Most documentation metrics describe the documentation: how many pages exist, how
many links resolve, how many samples pass, how often a page is viewed. None of
them says whether a developer who arrived with an intention left with something
working. Time to first success measures exactly that, which is why it is the
hardest metric in this area to game and the most uncomfortable to adopt.

**The idea has roots in two places.** In API developer relations it is usually
called time to first call or time to first "hello world", and Postman's
developer relations team has argued it is the most important metric for a public
API: the time from discovering an API to making a first call. In user experience
research it is a form of task success. Google's HEART framework, published at
CHI in 2010, lists task success beside happiness, engagement, adoption and
retention, and pairs the framework with a goals, signals and metrics process for
choosing what to measure. Time to first success is the task success measure for
one particular task: getting started.

**The number is only as good as its two endpoints.** The clock has to start
somewhere, and the reference tables below show how different starting points
measure different things, from the whole funnel to the API's learnability alone.
Success has to be defined, and every definition trades honesty against ease of
measurement. An exit code is trivial to collect and says nothing about whether
the reader understood what happened. A result the reader recognizes is the real
thing and needs a judgment for every task. Most teams get the metric wrong by
choosing these endpoints for convenience and then forgetting they chose them.

**There are three ways to collect it, and they see different things.** An
automated run, such as a [cold-start test](coldstart-testing.md) with
timestamps, measures the documented route on a clean machine; it repeats cheaply
and never sees a confused reader. Product telemetry measures real readers at
scale, but only on the surfaces that emit events. Watching people measures
everything that matters for a handful of readers. Jakob Nielsen's well-known
argument for small usability studies is the practical case for doing the last
one often, with a few people at a time. The golden path below shows why one of
the three is not enough: the automated number was excellent on a route the
reader never took.

**Reducing it is mostly a matter of removing things.** Deleting a step or a
choice before first success moves the number more than any rewrite, which is why
the metric belongs with the [golden path](golden-paths.md) decision and the
[quickstart](quickstarts.md) rather than with prose review. Showing expected
output, supplying working defaults and leading with a command that produces
something help too. Vendor measurements point the same way. Postman reported
that developers made a first successful call between 1.7 and 56 times faster
with a ready-made collection, though that is a vendor measuring its own product.

**The limits matter as much as the number.** A fast first success says nothing
about whether the reader understood it, whether the second task was easy, or
whether they came back; those need [assessment](assessment.md), retention data
and a second measurement. Postman's own article warns against hiding the hard
parts of an API to shorten the first call, because the friction reappears at
implementation. And a single average across audiences hides everything
actionable, so the number has to be segmented by entry point and by reader.

**For documentation teams, the metric matters because it is the one number
writing alone cannot satisfy.** Prose, link health, sample correctness and
search ranking all feed it, and none substitutes for it. When it is long,
[repeat questions](repeat-questions.md) and [developer
feedback](developer-feedback-loops.md) usually say where the time went, and
[cognitive load](cognitive-load.md) explains why. It sits in [documentation
analytics](docs-analytics.md) as an outcome measure, not an activity measure,
which is the reason to put it at the top of a dashboard.

## How this applies to your role

This matters because every other documentation metric can be green while nobody can get
started.

A corpus can be complete, correct, linked, linted, searchable, fully tested,
and still leave a competent developer with nothing working after twenty
minutes. Time to first success is the metric that refuses to be fooled by that,
which is precisely why it is uncomfortable to adopt: it is the one number that
can make a quarter of good work look insufficient.

It belongs first of the four outcome measures, ahead of [deflection](support-deflection.md), [repeat
questions](repeat-questions.md) and [answer quality](ai-answer-quality.md), and that ordering is defensible. Deflection measures the load you removed from someone
else. First success measures whether the thing works for the person in front of
you.

## The golden path

Measure it on a real repository, discover the measurement passed while a real
reader failed, and work out why. About thirty minutes, and the finding is the
most useful thing in this category.

**Step 1: instrument it properly**

A cold-start test is time to first success, automated. The companion repository
has one: it creates an empty directory, builds a fresh virtual environment,
installs the package the way a reader would, and runs the tutorial's commands
in order, asserting the output the tutorial promises.

```bash
bash scripts/coldstart.sh
```

```
==> Cold environment at /tmp/tmp.7SDBOfrJoQ
==> Tutorial step 1: create a virtual environment and install
==> Tutorial step 1: verify the CLI is on PATH
docpack --help works
==> Tutorial step 3: pack it
packed 2 pages into 4 chunks -> dist
output matches what the tutorial promises
==> Tutorial step 4: inspect the artifacts
dist/llms.txt present
dist/chunks.jsonl present
dist/llms-full.txt present
chunks.jsonl has the documented shape
==> COLD START PASSED: a reader following the tutorial reaches the documented result

EXIT=0  ELAPSED_S=9
```

**Nine seconds, exit zero.** A reader goes from an empty directory to three
artifacts whose shape is asserted. By any reasonable reading, time to first
success is nine seconds and the metric is excellent.

Time the steps individually, though, and the nine seconds turns out to be
almost entirely one step. A second run on a different machine, with each
`==>` banner timestamped:

```
  [+   0.0s  step  0.0s]  Cold environment at /tmp/tmp.XqTcyx6tJH
  [+   0.0s  step  0.0s]  Tutorial step 1: create a venv and install
  [+  11.6s  step 11.6s]  Tutorial step 1: verify the CLI is on PATH
  [+  11.7s  step  0.1s]  Tutorial step 2: create the documentation tree
  [+  11.7s  step  0.0s]  Tutorial step 3: pack it
  [+  11.8s  step  0.1s]  Tutorial step 4: inspect the artifacts
  [+  11.8s  step  0.0s]  Tutorial step 5: break it on purpose
  [+  12.6s  step  0.7s]  COLD START PASSED
TOTAL 12.7s
```

**Of 12.7 seconds, 11.6 are `pip install`: 91 percent.** Everything the
tutorial actually teaches, creating a tree, packing it, inspecting the
artifacts and breaking it on purpose, takes under a second in total.

Two things follow, and the second is the one worth keeping. The headline figure
is machine-dependent, nine seconds here and 12.7 there, so quoting it to two
significant figures is false precision; the composition is stable and the total
is not. And the only lever on this number is the dependency install, because
rewriting every word of the tutorial could not move the last second.
A metric whose single component you cannot influence by doing your own job well
is a metric about somebody else's work.

**Step 2: a real reader arrives**

The same day, the project's first real reader worked through the repository.
Every command he ran exited zero. He then reported that he had no idea what the
library did or what he should be looking at.

```
commands run:        9
commands failing:    0
first success:       never reached
```

Both measurements are correct. The cold-start test is not lying, and neither is
the reader.

**Step 3: find out why the instrument missed it**

The cold-start script runs **the tutorial's** command sequence. The reader
followed **the README's [quick start](quickstarts.md)**, which is a different sequence entirely:

```
quick start, in the order a reader meets it:
   1. docpack docs --check                   report
   2. python -m pytest -q                    report
   3. python scripts/check_links.py          report
   4. vale docs/                             report
   5. mkdocs build --strict                  artifact: site/
   6. docpack eval evals/golden.yaml         report
   7. bash scripts/coldstart.sh              report
   8. docpack new how-to --title ...         artifact: a page
   9. docpack docs --out dist                artifact: 3 files
  10. python mcp_server/server.py            artifact: a running server

commands that produce something: 4/10, at positions 5, 8, 9, 10
the first four, consecutively, produce nothing but reports
```

The command that makes the library's actual output is **ninth of ten**. The
first four are validators that print "ok". A reader working down that list in
order spends their entire first impression watching a corpus check itself.

So the repository had two front doors, instrumented one of them, and the metric
was silently absent on the other. Not wrong: absent. There was no number for
the README path at all, and nothing to notice.

**Step 4: instrument the other door**

The README's quick start cannot be executed end to end (one step needs a
separately installed prose linter), but the property that failed is checkable
without running anything:

```python
#: Commands that leave the reader holding something.
PRODUCES_SOMETHING = ("docpack docs --out", "docpack search",
                      "docpack new", "mcp_server/server.py")

first = [c for c in commands if not c.startswith("pip install")][0]
assert any(first.startswith(p) or p in first for p in PRODUCES_SOMETHING), (
    f"the first quick-start command after install is {first!r}, which only "
    "reports. Lead with a command that leaves the reader holding something."
)
```

Run against the README as the reader found it:

```
old README first command: 'docpack docs --check'
would the gate pass? False
```

And against the rewritten one, where the quick start is split into commands
that make something and commands that check something:

```
6 passed
```

A test that would have caught the failure before a human had to. Cheap, and it
exists only because somebody said something.

**Step 5: what the two numbers mean together**

```
instrumented path:    9 seconds
unmeasured path:      never
```

Time to first success is not a property of a product. It is a property of a
**route through** a product, and a product has as many of those as it has entry
points: the README, the tutorial, the package registry page, the `--help`
output, the first search result, whatever an assistant says when asked.

Reporting a single number means having chosen a route, usually the one you
wrote the test for, which is the route you understand best and therefore the
one least likely to fail.

**Step 6: the definitions that decide the number**

Two choices do most of the work, and defaults tend to flatter.

| Decision | Flattering default | Honest version |
|---|---|---|
| Clock starts | First command of the tutorial | Arrival at the front door |
| Success means | The command exits zero | The reader has a result they recognize |

The second row is this whole page. Nine of nine commands exited zero, and the
reader had no result he recognized, because exit codes are a property of
programs and recognition is a property of people.

**What you built.** An automated cold-start measurement at nine seconds, a
documented case of that measurement passing while a real reader never
succeeded, a diagnosis naming the uninstrumented entry point, and a test that
closes it.

## Reference

### Defining the two endpoints

| Clock starts at | Measures | Use when |
|---|---|---|
| Arrival at the docs | The whole funnel, including navigation | The honest default |
| First command of a quickstart | Quickstart quality alone | Comparing quickstarts |
| After install | The API's own learnability | Install is somebody else's problem |
| Account creation | Onboarding including provisioning | There is a signup |

| Success means | Strength | Weakness |
|---|---|---|
| A result the reader recognizes | The real thing | Needs a judgment per task |
| An asserted output | Automatable | Can pass with no comprehension |
| Exit code zero | Trivial to measure | See step 2 |
| The reader says they are done | Honest | Needs a reader |
| A telemetry event | Scales | Instruments one surface only |

### How the metric fails

| Failure | What it looks like | Fix |
|---|---|---|
| One route instrumented | A good number and unhappy readers | Instrument every entry point |
| Success defined as exit zero | Green runs, confused people | Define success as a recognized result |
| Measured only on the author's machine | Passes forever | A clean environment per run |
| Measured once | Passes forever | In CI, on every change |
| Averaged across audiences | Nothing actionable | Segment, or pick one |
| Measured and not acted on | A dashboard | Cut steps before first success |

### Reducing it, in order of effect

| Change | Why it works |
|---|---|
| Delete a step before first success | The only reliable lever |
| Remove a choice before first success | A decision costs more than a command |
| Show expected output after each command | Removes "did that work?" |
| Lead with the command that produces something | See step 4 |
| Defer configuration until after first success | Most of it is not needed yet |
| Supply a working default | A placeholder the reader must replace is a step |
| Shorten the install | Usually the largest single block |

The first two are the whole list in practice. Prose improvements move this
number much less than people expect, which is unwelcome news for a writing
team and the reason the metric belongs next to the tooling.

### What it does not tell you

| Not measured | Needs |
|---|---|
| Whether they understood it | [Assessment](assessment.md) |
| Whether they came back | Retention |
| Whether the second task was easy | A second measurement |
| Whether they needed help | [Support deflection](support-deflection.md) |
| Why they gave up | A person, or a session recording |

A fast first success followed by a wall is a real pattern, and this metric
reports the good half of it.

## Building it for real

The golden path times one tutorial on one machine and finds the unmeasured
second front door through one reader. A real measurement program has many entry
points, real readers who cannot be watched, privacy rules, and a dashboard that
people will try to make look good. These are the questions a team doing this for
real has to answer, with the answer this guide would give.

**Definition: which start and which success do you publish?** Publish arrival at
the docs to a result the reader recognizes, for each named entry point, and
write the definition next to the number. Use the narrower definitions in the
reference table for diagnosis, not for the headline. A number without its
definition will be compared with somebody else's number that measures something
different.

**Entry points: how do you find every front door?** List them from analytics and
search logs: the README, the docs home, the quickstart, the package index page,
a sample repository, a search result that lands mid-tutorial. Give each its own
measurement or an explicit "not measured" line. The failure in the golden path
was a door with no number at all, and absence is the failure no dashboard will
show you.

**Telemetry: what can you instrument without overreaching?** Instrument the
product's own first meaningful event, such as a first successful API call or a
first build, and join it to docs sessions only through consent and an anonymous
identifier. Do not fingerprint readers or put identifiers in URLs. Where
telemetry is not allowed, as in many self-hosted and regulated deployments, rely
on automated runs and scheduled observation instead.

**Observation: how often do you watch real people?** Every quarter at least, and
after any large change to the first experience, with a few new readers per
audience. Recruit people who have never used the product, give them the goal
rather than the page, and time them. A handful of sessions will explain more of
the number than a month of telemetry.

**Automation: where do the automated timings run?** In the [cold-start
test](coldstart-testing.md) job, with each step timestamped, on every release
candidate and nightly. Store the per-step times so you can see which step grew.
Report the composition rather than the headline seconds, because the total
varies by machine and the shares do not.

**Segments: how do you keep the average from lying?** Split by entry point,
platform and audience at minimum, and never average across them on the main
dashboard. A slow segment hidden inside a good average is the most common reason
a team believes its first experience is fine. If you can only afford one
segment, pick the largest audience and say that is what you measured.

**Targets and gaming: should there be a goal number?** Set a target per entry
point and pair it with a guard: success must be a recognized result, and the
second task must not get slower. Without the guard, the easiest way to hit the
target is to hide the hard parts, which moves the friction to implementation.
Review the definition whenever someone proposes changing it to hit the number.

**Ownership: who acts when the number gets worse?** The team that owns the first
experience, which is usually product and documentation together. The reference
table's levers are mostly product changes, such as fewer steps, working defaults
and a faster install, so a documentation team that owns the metric alone will
own a number it cannot move. Agree before launch who changes what.

**AI assistants: does an assistant-guided start count?** Yes; measure it as its
own entry point. A reader who asks an [assistant](ai-assistants.md) to set up
the product takes a different route, and success depends on [answer
quality](ai-answer-quality.md) as much as on the quickstart. If you cannot
measure that route, list it as unmeasured.

## Explaining it to your team

**Lead with why it is the best metric and what it costs.** "It is the only
documentation number that cannot be satisfied by a well-written page. Prose
quality, link health, sample correctness and search ranking are all inputs; none
substitutes. Which is also why it is uncomfortable: it can make a quarter of
good work look insufficient."

**Then the story, because it is the strongest thing I have in measurement.** I
automated it as a cold-start test: empty directory, fresh environment, install
the way a reader would, run the tutorial's commands, assert the promised
output. Nine seconds, exit zero. The same day, the first real reader ran nine
commands, had every one exit zero, and told me he could not tell what the
library did. Both measurements were correct.

**The diagnosis is the part worth remembering.** The cold-start test ran the
tutorial's sequence; he followed the README's quick start, where the first four
commands are validators that print "ok" and the command producing the library's
actual output is ninth of ten. The repository had two front doors and I had
instrumented one, so on the other the metric was not wrong, it was absent. An
uninstrumented entry point is where this number silently does not exist, and
that is the general lesson: time to first success is a property of a route
through a product, not of the product, and a product has as many routes as
entry points.

**The fix, and the tradeoff.** I added a test that reads the README's quick
start and fails unless the first command after install produces something; it
fails on the old README and passes on the rewritten one. The tradeoff is that
this is a proxy. It checks the ordering of a list, not whether a human
recognizes the result, and the only instrument that checks the second one is a
human. So the proxy goes in CI and the human channel stays open, because the
proxy exists only because a person spoke up first.

## Putting it into practice

**The work product.** A cold-start script in CI that runs from an empty
environment and asserts a promised output, plus a check on whichever entry
point it does not cover.

**Three things to do, in order:**

1. Run your quickstart in a fresh container, timing it, and write the number
   down. Predict it first. The gap between your prediction and the measurement
   is the finding, not the measurement.
2. List your entry points: README, tutorial, registry page, `--help`, first
   search result. Mark which ones have ever been tested. One of five is the
   usual answer, and the untested four are where the metric is absent rather
   than bad.
3. Count how many commands a reader runs before anything they can look at
   appears. If the answer is more than one, reorder the list; it is the cheapest
   improvement available in this entire category.

**How to tell it is working.** `scripts/coldstart.sh` is in
the companion repository, runs in CI, and passed in nine seconds with exit zero
on the run quoted above. The reader failure is equally real, reported by the
first person to follow the README, and the test added in step 4 is in
`tests/test_doc_samples.py` and verified to fail against the previous README.
What is missing is any measurement over more than one reader: n is one, so
nothing here supports a claim about distributions, medians or trends, and the
[demonstrated](../demonstrated.md) page records the cold-start half as
demonstrated and the reader-side half as not.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Measuring the User Experience on a Large Scale: User-Centered Metrics for Web
  Applications](https://research.google/pubs/measuring-the-user-experience-on-a-large-scale-user-centered-metrics-for-web-applications/),
  Kerry Rodden, Hilary Hutchinson and Xin Fu, Google, CHI 2010. The HEART
  framework and the goals, signals and metrics process; the best general method
  for choosing what a metric like this should count.

- [The Most Important API Metric Is Time to First
  Call](https://blog.postman.com/the-most-important-api-metric-is-time-to-first-call/),
  Postman, 2021. The developer relations version of the idea: definition, how to
  measure it in segments, and a warning against hiding complexity to shorten it.

- [Improve your time to first API call by
  20x](https://blog.postman.com/improve-your-time-to-first-api-call-by-20x/),
  Postman, 2023. Measurements from API publishers comparing first calls with and
  without a ready-made collection; useful evidence, from a vendor measuring its
  own product.

- [Why You Only Need to Test with 5
  Users](https://www.nngroup.com/articles/why-you-only-need-to-test-with-5-users/),
  Jakob Nielsen, Nielsen Norman Group, 2000. The argument for frequent, small
  observation studies, with its own caveats about distinct user groups.

## Related

- [Documentation analytics](docs-analytics.md), where this metric sits among the others
- [Golden paths](golden-paths.md), the route being measured
- [Cold-start testing](coldstart-testing.md), the automated form of this measurement
- [Turning developer feedback into changes](developer-feedback-loops.md), the channel that caught what the metric missed
- [Cognitive load in technical content](cognitive-load.md), the mechanism behind a slow first success
- [Assessment and checks for understanding](assessment.md), the question this metric cannot answer
