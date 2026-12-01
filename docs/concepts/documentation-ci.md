---
title: Documentation CI
summary: The pipeline that decides what counts as a broken page, and fails a pull request over it.
description: The pipeline that decides what counts as a broken page, and fails a pull request over it.
diataxis: how-to
audience: developer
concept: documentation-ci
tags: [qa, core]
---

# Documentation CI

*The pipeline that decides what counts as a broken page, and fails a pull request over it.*

`core` · difficulty 2 · 4h

> Running automated checks on every documentation change before it merges.

**Prerequisites:** [Docs-as-code](docs-as-code.md), [Git authoring workflows for writers](git-authoring.md)

**Leads to:** [Accessibility checks](accessibility.md), [Documentation analytics](docs-analytics.md), [Freshness monitoring](freshness-monitoring.md), [GitHub Actions for docs](github-actions.md), [Lab publishing pipelines](lab-publishing.md), [Release readiness for documentation](release-readiness.md)

## What it is

The set of automated checks that run on every documentation pull request, and
the decision about which of them can block a merge. It is a thing you build
and operate, not a thing you configure once.

The useful framing is not "CI for docs" but **a list of ways this corpus can
start lying, each with a gate that catches it**. The pipeline is the artifact;
the list is the thinking.

## Overview

A documentation site fails in ways that nobody sees at the moment of failure. A
link breaks when a page is renamed in a different pull request. A sample stops
running when a library releases a new version. A setting described on one page
changes its default in the product. None of these produce an error in front of
the writer; they produce a confused reader weeks later. Documentation CI moves
the discovery to the pull request, where the person who caused the defect is
still looking at the change and fixing it costs minutes.

**The idea is borrowed from software, and so are its rules.** Continuous
integration grew out of extreme programming and was written up by Martin Fowler
in 2000: everyone merges often, every merge triggers an automated build, and a
broken build is fixed before anything else. [Docs-as-code](docs-as-code.md) made
the same discipline available to writers by putting pages in plain text, in Git,
reviewed through pull requests. Once the content lives in a repository, a
pipeline can read every page on every change, which no human reviewer can do.

**A pipeline is a set of gates, and each gate answers one question about the
corpus.** The common ones are a strict site build, [link
checking](link-checking.md), [prose linting](prose-linting.md), [code-sample
validation](code-sample-validation.md), [content model](content-model.md) checks
on front matter, and [terminology drift](terminology-drift.md) checks against a
glossary. Slower gates, such as [cold-start testing](coldstart-testing.md) and
the full [doc test harness](doc-test-harness.md), sit in their own jobs.
[Freshness monitoring](freshness-monitoring.md) and external link checks run on
a schedule instead, because what they detect is caused by time and third
parties, not by the diff. The runner itself is a detail; most teams use [GitHub
Actions](github-actions.md) or their platform's equivalent, and the gates move
between runners easily.

**The design work is deciding what blocks.** A gate that blocks a merge has to
be deterministic, about correctness, and fixable by the author of the change.
Style suggestions fail the second test and external URLs fail the first and
third, so both warn rather than block. Large documentation teams draw the same
line: GitLab, for example, fails merge requests on lint errors while publishing
a separate report of style findings that does not block. The cost of getting
this wrong is not a single bad merge. A gate that fails at random teaches
contributors to rerun the pipeline until it passes, and that habit then applies
to every gate.

**Speed is a feature of the pipeline, not an optimization.** Fowler's guidance
for code is a commit build of roughly ten minutes, with slower stages later in a
deployment pipeline. Documentation should be faster, because many contributors
are fixing a sentence. Splitting the work into a quick quality job and slower
sample and cold-start jobs keeps the common case fast without dropping the
expensive checks.

**Compared with the alternatives, CI is the only one that scales.** Human review
catches tone, accuracy against intent, and missing content, which no gate can
judge, so it stays. But a reviewer reading a diff cannot see that the diff broke
a link on another page. Periodic audits find real problems, but they find them
in bulk and long after the fact, when the person who made the change has moved
on. CI catches the mechanical defects at the cheapest moment and leaves
reviewers free for the judgment calls.

**Its limit is that it only catches what someone thought to check.** A green
pipeline means no known failure mode fired. It says nothing about the failure
modes nobody wrote a gate for, as the story further down this page shows. It
also cannot tell whether a page is true, only whether it is consistent with the
build, the samples and the glossary. For a documentation team, the value of CI
is that it turns lessons into permanent checks: each defect that reaches a
reader becomes a gate, and the same defect does not reach a reader twice.

## How this applies to your role

A documentation corpus does not decay because people write badly. It decays
because the world moves and nothing tells the page. A flag is renamed, a
default changes from 3 to 5, a heading is reworded, a sample stops running
against the current release. Each of those is a silent, specific defect, and
each needs a specific check.

The pipeline exists because it is the only mechanism that scales past the size
where a human can hold the corpus in their head. The philosophy fits in a
sentence: build systems where the right way is easier than the wrong way. A
gate is how you make the wrong way harder.

The hard part is **what you choose to block on**. Anyone can add checks.
Deciding that a dead link blocks a merge while a style suggestion does not, and
being able to defend the line to the people it blocks, is the judgment the
work actually turns on.

## The golden path

Build a two-gate pipeline, then discover why the gates must be separate steps.
About thirty minutes.

**Step 1: a corpus with two different defects**

````bash
mkdir -p ci-demo/docs && cd ci-demo
printf 'site_name: CI demo\n' > mkdocs.yml

cat > docs/index.md <<'EOF'
# Home

A [dead link](nope.md) and a style problem: we will probably maybe fix this.
EOF
````

One broken link and one hedging phrase. Two defect classes, two gates.

**Step 2: a style gate of your own**

```python
# gate_style.py
import re
import sys
from pathlib import Path

BAD = re.compile(r"\b(probably|maybe|should be able to)\b", re.I)

bad = []
for page in sorted(Path("docs").rglob("*.md")):
    for n, line in enumerate(page.read_text().splitlines(), 1):
        if m := BAD.search(line):
            bad.append(f"{page}:{n}: hedging: {m.group(0)!r}")

for b in bad:
    print(f"STYLE {b}")
print(f"{'FAIL' if bad else 'ok'}: {len(bad)} style problem(s)")
raise SystemExit(1 if bad else 0)
```

**Step 3: run them chained, the way people naturally write it first**

```bash
mkdocs build --strict >/dev/null 2>&1 && python3 gate_style.py
echo "chain exit=$?"
```

```
chain exit=1
```

That is the whole output. The build failed, `&&` short-circuited, and the style
gate never ran. You now know about one defect and have no idea the second
exists. Fix the link, push again, and learn about the hedging on the next
round trip.

**Step 4: run them as independent gates**

```bash
mkdocs build --strict >/dev/null 2>&1; BUILD=$?
python3 gate_style.py; STYLE=$?
echo "build gate exit=$BUILD   style gate exit=$STYLE"
```

```
STYLE docs/index.md:3: hedging: 'probably'
FAIL: 1 style problem(s)
build gate exit=1   style gate exit=1
```

Both defects, one run. In a [GitHub Actions](github-actions.md) workflow this is the difference between one `run:` with
`&&` in it and two `run:` steps, and it is worth more than it looks. A
contributor who gets every problem at once fixes them in one commit. A
contributor who gets them one at a time learns that the pipeline wastes their
afternoon.

**Step 5: name the gates after the lie they prevent**

```bash
mkdir -p .github/workflows
cat > .github/workflows/docs.yml <<'EOF'
name: docs
on: [push, pull_request]
jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
      - run: pip install mkdocs

      # A page links somewhere that does not exist.
      - name: Site builds with no warnings
        run: mkdocs build --strict

      # A page hedges where it should state a fact.
      - name: Prose is direct
        run: python3 gate_style.py
EOF
cat .github/workflows/docs.yml | head -5
```

Each step name describes the failure mode in the reader's terms, not the
tool's. "Site builds with no warnings" tells a contributor what broke. "Run
mkdocs" tells them nothing.

**What you built.** Two independent gates whose names describe defects. Adding
[link checking](link-checking.md),
[code-sample validation](code-sample-validation.md) and
[cold-start testing](coldstart-testing.md) is another step each.

## Reference

### A gate per failure mode

This is the real deliverable. The pipeline is downstream of this table.

| The lie | The gate | Blocking? |
|---|---|---|
| A link goes nowhere | [Link checking](link-checking.md) | Yes |
| A sample no longer runs | [Code-sample validation](code-sample-validation.md) | Yes |
| The quickstart fails from scratch | [Cold-start testing](coldstart-testing.md) | Yes, in its own job |
| A required metadata field is missing | [Content model](content-model.md) validation | Yes |
| A term drifted from the glossary | [Terminology drift](terminology-drift.md) | Yes |
| The prose hedges or is passive | [Prose linting](prose-linting.md) | Warn only |
| A page is older than its subject | [Freshness monitoring](freshness-monitoring.md) | Warn, or a scheduled report |
| An external URL died | Scheduled check, never a merge gate | No |

### What to block on

| Block the merge | Warn only |
|---|---|
| Deterministic | Depends on a third party or the clock |
| About correctness | About taste |
| Fixable by the author of this diff | Fixable only by someone else |
| Fails for one clear reason | Produces a list to triage |

A gate that is non-deterministic trains people to re-run CI until it passes,
and once that habit exists it applies to the trustworthy gates too. That is the
reason external link checking stays out of the merge path even though it finds
real problems.

### Where the fast feedback goes

| Job | Contents | Runs in |
|---|---|---|
| `quality` | Build, links, linters, unit tests, content model | Under two minutes |
| `samples` | Executing every code block | A few minutes |
| `coldstart` | Fresh environment, install, follow the quickstart | Ten minutes or more |

Keep them as separate jobs so the slow one does not gate the fast feedback.
A writer fixing a typo should not wait on a virtual environment build.

## Building it for real

The golden path runs two gates against one page on one branch, with nobody else
committing and nothing slow or flaky in the mix. A real pipeline serves many
contributors, a growing corpus and gates that take minutes, and it has to stay
trusted while it changes. These are the questions a team running documentation
CI has to answer, with the answer this guide would give.

**Adding a gate to an existing corpus: what about the hundreds of existing
failures?** Never turn on a new gate as blocking against a corpus that fails it.
Run it in warn mode first, fix the backlog in dedicated pull requests, then make
it blocking. If the backlog is too large, block only on files changed in the
pull request and track the rest as a burndown. A new gate that fails every pull
request on day one gets disabled by day three.

**Flaky gates: what do you do with a check that fails intermittently?** Take it
out of the merge path the same day, file the flakiness as a bug, and move the
check to a scheduled job until it is fixed. Do not add automatic retries to a
blocking gate; retries hide the flakiness and keep its cost. Google's continuous
integration practice reaches the same rule for code: only fast, reliable tests
belong before submit.

**Speed: how do you keep the pipeline fast as the corpus grows?** Keep the
quality job under about two minutes and treat a slower one as a defect. Use path
filters so a docs change does not run the product's test suite, cache
dependencies, and run expensive gates such as [code-sample
validation](code-sample-validation.md) only on the pages and samples the diff
touched, with a full run nightly. [Preview deployments](preview-deployments.md)
should start in parallel with the gates, not after them.

**Ownership: who fixes a gate that breaks, and who decides what blocks?** Name
one owner for the pipeline, usually a docs engineer, and record each gate's
owner next to it in the workflow file. Changing a gate from warn to block is a
reviewed change with a stated reason, like any other policy. A broken mainline
build is the pipeline owner's first job that day, and reverting the change that
broke it is an acceptable fix.

**Docs in the product repository: whose pipeline do the gates run in?** When
docs live beside code, run the docs gates as their own job, triggered by path
filters on the docs directory, and make it required for changes that touch docs.
Code changes that alter documented behavior should trigger the
generated-reference checks in [API reference
generation](api-reference-generation.md), because that is where code and docs
drift silently.

**Contributors outside the team: how do you keep the pipeline from scaring them
off?** Every failure message must say what is wrong, on which line, and how to
fix it, in the reader's terms. Post the results as a single pull request comment
or as inline annotations rather than leaving them in a log. A contributor who
has to read a runner log to find a dead link will not contribute again.

**Security: what can a pull request do to the pipeline?** Treat a pull request
from a fork as untrusted code, because sample validation and doc tests execute
what it contains. Run those jobs without secrets, with read-only tokens and no
network beyond what they need, and never run fork code with the privileges of a
trusted workflow. Deploy credentials belong only in jobs that run after merge.

**Measuring it: how do you know the pipeline is working?** Track three numbers:
time from push to result, the share of failures that were real defects rather
than flakes or tool errors, and the defects that reached readers with no gate
catching them. The third list is the backlog. Feed it from [developer feedback
loops](developer-feedback-loops.md) and support tickets, and add a gate for each
recurring failure mode.

## Explaining it to your team

**Lead with the list, not the pipeline.** "I start from the ways the corpus can
start lying, and then there is one gate per way. Dead link, sample that no
longer runs, quickstart that fails from an empty environment, term that drifted
from the glossary. The workflow file is just that list in YAML."

**The question you will be asked is what you block on**, and the answer has to
include something you deliberately chose *not* to block on, with a reason.
Prose style is the usual example: failing a build because a sentence is passive
teaches contributors that the pipeline is an obstacle rather than a safety net,
so style warns and correctness blocks.

**The tradeoff to name.** Every gate is a tax on contribution, paid by the
next person who wants to fix a typo. A pipeline with fifteen required checks on
a corpus nobody contributes to has optimized the wrong thing. The honest
version is that you add gates in response to defects that actually shipped, not
in anticipation of all possible defects.

**One sharper point.** A gate suite is
only as good as its coverage of failure *modes*, and the count tells you
nothing about that coverage. This guide had a fully green pipeline, a
hundred-odd tests and a passing strict build while seven of its pages were
silently rendering code samples as prose, because a heredoc inside a bash
sample contained a fence of its own and closed the outer block early. Nothing
in the suite was looking at whether a code block was still a code block on the
published page. The fix was one more gate, comparing fenced source against the
`<pre>` content of the built HTML, and it found 127 defects the day it was
written.

This paragraph gives no gate count on purpose. Gates keep being added, so any
number here would quietly go wrong; `.github/workflows/docs.yml` is the count,
and this is a story about a blind spot. The lesson is not
"add more gates". It is that every green pipeline has blind spots, and the
useful question in a review is which failure mode nothing here would catch.

## Putting it into practice

**The work product.** A workflow file with more than one independent check, step
names that describe failure modes, and a commit history that shows a gate
catching something real.

**Three things to do, in order:**

1. Run the golden path, including the `&&` step. Seeing the chain hide the
   second failure is the part that changes how you write workflows.
2. Write the failure-mode table for a corpus you already own. Three columns:
   the lie, the gate, whether it blocks. The gaps in that table are your
   backlog. Expect the blocking column to be mostly empty. This guide ran a
   fully green pipeline while seven of its pages were shipping code samples as
   prose.
3. Pick the one failure mode in your table with no gate and build it. That is
   the one worth talking about, because it came from your corpus rather than
   from a blog post.

**How to tell it is working.** A pipeline assembled from
a tutorial looks different from one grown in response to real breakage. The
tell is specificity: a gate that exists because a particular page misled a
particular reader, with the commit that records it. Keep the red build in the
history.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Continuous
  Integration](https://martinfowler.com/articles/continuousIntegration.html),
  Martin Fowler, revised January 2024 (first published 2000). The standard
  account of the practice: self-testing builds, fixing a broken mainline first,
  and keeping the commit build fast. Every rule applies to a docs pipeline.
- [Continuous Integration](https://abseil.io/resources/swe-book/html/ch23.html),
  Rachel Tannenbaum, chapter 23 of Software Engineering at Google, O'Reilly, 2020.
  The best discussion of what belongs before merge and what belongs after,
  and of how flaky tests destroy trust in a suite.
- [Documentation
  testing](https://docs.gitlab.com/development/documentation/testing/), GitLab,
  living documentation (undated). A large real docs pipeline in detail: which
  lint, link, redirect and build jobs run on a merge request, and which of them
  block.
- [Workflow syntax for GitHub
  Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax),
  GitHub, living documentation (undated). The reference for jobs, steps,
  dependencies between jobs and path filters, which are the pieces you need to
  separate fast gates from slow ones.

## Related

- [GitHub Actions for docs](github-actions.md), the implementation
- [Link checking](link-checking.md), the cheapest gate and the first to add
- [Writing custom linters](custom-linters.md), for the failure modes no tool covers
- [Release readiness](release-readiness.md), the human checklist this automates part of
