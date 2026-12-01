---
title: Freshness monitoring
summary: Measuring staleness against the thing a page documents rather than against the calendar.
description: Measuring staleness against the thing a page documents rather than against the calendar.
diataxis: how-to
audience: developer
concept: freshness-monitoring
tags: [qa, core]
---

# Freshness monitoring

*Measuring staleness against the thing a page documents rather than against the calendar.*

`core` · difficulty 2 · 4h

> Checking automatically that content is still current, and routing what is not to a human.

**Prerequisites:** [Content lifecycle and governance](content-lifecycle.md), [Documentation CI](documentation-ci.md)

## What it is

A recurring check that identifies pages likely to have stopped being true. The
naive implementation flags pages older than some number of days. The useful one
compares a page against **the thing it documents**, because age is not
staleness and the two are only loosely correlated.
For pages with code in them, the strongest freshness check is [running the samples](code-sample-validation.md).

## Overview

Documentation goes out of date without anyone deciding it should. A default
changes in the code, an endpoint gains a required field, a dependency drops
support for an old version, and the page that describes it stays exactly as it
was. No error appears anywhere. Freshness monitoring is the practice of finding
those pages on a schedule, before readers find them, and routing each one to a
person who can say whether it is still true.

**The problem is that the obvious signal is the wrong one.** The easy measure of
freshness is the date of the last edit, and most documentation platforms show it
to readers. But edits and truth are only loosely related: a typo fix resets the
date without checking anything, and a bulk formatting change resets every date
in the corpus at once. A page that has not changed in years can be correct
because its subject has not changed either. The useful question, as this page
argues throughout, is whether the page has been verified since its subject last
moved.

**The practice comes from treating docs like code.** Google's account of its
documentation practice, in *Software Engineering at Google*, describes attaching
an owner and a last-reviewed date to each document and sending reminders when a
document has not been reviewed for a set period. Microsoft Learn's metadata
takes a similar position: its displayed date is meant to show when an article
was substantially edited or confirmed fresh, not when a file last changed. Both
put a human review, not an edit, at the center, and both depend on an owner who
will do it.

**A freshness monitor has three parts.** The first is a definition of the
subject: the source file, symbol, dependency version, release tag or
[OpenAPI](openapi.md) path that a page describes, recorded in the page's
[metadata](metadata.md). The second is a comparison: has the subject changed
since the page was last reviewed? Version control answers that cheaply, since
`git log` can report changes to a path, or even to one function, since a date.
The third is a queue: findings go to owners as review tasks, because a finding
means "this may be wrong", not "this is wrong".

**There are alternatives, and they work best together.** [Code-sample
validation](code-sample-validation.md) is the strongest freshness check for any
page with runnable code, because it does not estimate drift; it detects it.
Generated reference, through [API reference
generation](api-reference-generation.md), removes the problem for the parts of
the docs that can be derived from code. Reader signals such as feedback widgets,
[docs analytics](docs-analytics.md) and [repeat questions](repeat-questions.md)
find stale pages that nobody thought to track. Freshness monitoring covers what
is left: prose that describes behavior, which neither tests nor generators can
check.

**Its limits are structural.** Subject tracking is coarse, so a page is flagged
when an unrelated part of its source file changes, and a page whose real subject
is not tracked is never flagged at all. Conceptual pages often have no
mechanical subject, and for them the honest fallback is a review cadence
weighted by traffic. The review date depends on a human habit, and a habit
nobody keeps decays quietly into the weaker edit-date check. That is why the
findings belong in a queue whose length is measured, not in a merge gate.

**For a documentation team, freshness is the maintenance half of the [content
lifecycle](content-lifecycle.md).** Writing a page is a project; keeping it true
is a cost that runs for as long as the page exists. A working freshness monitor
makes that cost visible, which supports decisions about what to
[retire](content-retirement.md), what to [prioritize](docs-prioritization.md),
and how much maintenance a corpus of a given size really needs.

## How this applies to your role

Freshness belongs with [code accuracy](reading-code-to-verify.md) and [terminology drift](terminology-drift.md) as the three things
content auditing should cover. They share a shape: correct when written,
falsified by something that happened elsewhere.

Freshness is the hardest of the three to measure honestly, which is why most
implementations are theater. A "last updated" date in a footer tells a reader
almost nothing: a page edited yesterday to fix a typo is no more accurate than
it was the day before, and a page untouched for three years documenting
something that has not changed in three years is perfectly correct.

What a reader actually needs to know is whether the page has been *verified
against its subject* since the subject last moved. That is a different
question, it needs different data, and the golden path below shows the two
answers diverging completely.

## The golden path

Build three definitions of staleness, run all three over the same repository,
and watch them disagree. About thirty-five minutes.

**Step 1: a repository where the code moved ahead of the docs**

Three pages: two document a client whose default changes, one documents a
constant that never does. Then the code moves, and then a bulk commit adds a
metadata field to the two client pages, which is what happens when a team
adopts a new front-matter field.

````bash
mkdir -p fresh-demo/docs fresh-demo/src && cd fresh-demo
git init -q && git config user.email d@e.f && git config user.name dev

cat > src/client.py <<'EOF'
def retry(times=3):
    return times
EOF
cat > src/units.py <<'EOF'
SECONDS_PER_MINUTE = 60
EOF
cat > docs/retries.md <<'EOF'
---
documents: src/client.py
reviewed: 2026-01-10
---
# Retries

The default is 3.
EOF
cat > docs/overview.md <<'EOF'
---
documents: src/client.py
reviewed: 2026-01-10
---
# Overview

The client retries failed calls three times before giving up.
EOF
cat > docs/stable.md <<'EOF'
---
documents: src/units.py
reviewed: 2026-01-10
---
# Units

A minute is 60 seconds.
EOF

git add -A
GIT_AUTHOR_DATE="2026-01-10T10:00:00" GIT_COMMITTER_DATE="2026-01-10T10:00:00" \
  git commit -q -m "initial"

# The code changes. The documentation does not.
cat > src/client.py <<'EOF'
def retry(times=5):
    return times
EOF
git add -A
GIT_AUTHOR_DATE="2026-09-01T10:00:00" GIT_COMMITTER_DATE="2026-09-01T10:00:00" \
  git commit -q -m "default retries 3 -> 5"

# A team adds a metadata field to two pages. Nobody rereads them.
for f in docs/retries.md docs/overview.md; do
  perl -pi -e 's/^reviewed:/owner: platform-docs\nreviewed:/' "$f"
done
git add -A
GIT_AUTHOR_DATE="2026-10-20T10:00:00" GIT_COMMITTER_DATE="2026-10-20T10:00:00" \
  git commit -q -m "add owner field"
````

`docs/retries.md` now says the default is 3 and the software says 5, and its
newest commit is the October one that nobody reread it for.

**Step 2: three ways to ask the question**

```python
TODAY = date(2026, 10, 27)
AGE_LIMIT_DAYS = 180

by_clock  = (TODAY - edited).days > AGE_LIMIT_DAYS   # how old is the page?
by_edit   = subject > edited                         # did the subject move since the last edit?
by_review = subject > reviewed                       # ... since the last actual review?
```

`edited` comes from `git log -1 --format=%ad --date=short`, `subject` from the same query
against the file named in `documents:`, and `reviewed` from a front-matter
field that a human sets only when they have actually checked the content.

**Step 3: run all three**

The whole script, with the three lines from step 2 in its loop:

````bash
cat > freshness.py <<'EOF'
import subprocess
from datetime import date
from pathlib import Path

TODAY = date(2026, 10, 27)
AGE_LIMIT_DAYS = 180

def last_commit(path):
    out = subprocess.run(["git", "log", "-1", "--format=%ad", "--date=short", "--", path],
                         capture_output=True, text=True, check=True).stdout.strip()
    return date.fromisoformat(out)

def front_matter(path):
    lines = Path(path).read_text().split("\n")
    end = lines.index("---", 1)
    return dict(line.split(": ", 1) for line in lines[1:end] if ": " in line)

flags = {"clock": [], "vs-edit": [], "vs-review": []}
print(f"{'page':<18} {'edited':<11} {'reviewed':<11} {'subject':<12} {'clock':<6} {'vs-edit':<8} vs-review")
print("-" * 81)
for page in sorted(Path("docs").glob("*.md")):
    meta = front_matter(page)
    edited = last_commit(str(page))
    reviewed = date.fromisoformat(meta["reviewed"])
    subject = last_commit(meta["documents"])
    by_clock  = (TODAY - edited).days > AGE_LIMIT_DAYS   # how old is the page?
    by_edit   = subject > edited                         # did the subject move since the last edit?
    by_review = subject > reviewed                       # ... since the last actual review?
    cells = []
    for name, stale in (("clock", by_clock), ("vs-edit", by_edit), ("vs-review", by_review)):
        cells.append("STALE" if stale else "ok")
        if stale:
            flags[name].append(page.name)
    print(f"{page.name:<18} {edited}  {reviewed}  {subject}   {cells[0]:<6} {cells[1]:<8} {cells[2]}")
print()
for name, pages in flags.items():
    print(f"  {name:<10} flags: {pages if pages else '(none)'}")
EOF
python3 freshness.py
````

```
page               edited      reviewed    subject      clock  vs-edit  vs-review
---------------------------------------------------------------------------------
overview.md        2026-10-20  2026-01-10  2026-09-01   ok     ok       STALE
retries.md         2026-10-20  2026-01-10  2026-09-01   ok     ok       STALE
stable.md          2026-01-10  2026-01-10  2026-01-10   STALE  ok       ok

  clock      flags: ['stable.md']
  vs-edit    flags: (none)
  vs-review  flags: ['overview.md', 'retries.md']
```

Read that carefully, because all three columns are informative and two of them
are wrong.

**The clock flags exactly one page, and it is the only correct page in the
repository.** `stable.md` documents something that has not changed since
January. It is old and it is true. Meanwhile `retries.md` is actively lying to
readers and the clock says it is fine.

**Comparing against the last edit flags nothing at all.** The metadata commit
on 2026-10-20 touched both pages about the changed subject, so their edit dates
are now newer than the code change. One bulk commit defeated the entire check. This is not a
contrived scenario: adding a front-matter field, running a formatter, or fixing
a license header across a corpus all do exactly this.

**Only comparing against an explicit review date finds the real problem.**
`retries.md` was last verified in January, the code moved in September, so the
page needs a human.

**Step 4: be honest about the third method too**

`vs-review` also flags `overview.md`, which contains only general notes and
makes no claim about the retry default. That is a false positive, and it is
structural: the check knows the page's subject changed but not whether the page
says anything about the part that changed. File-level granularity over-reports.

The mitigations, in order of cost: name a narrower subject in `documents:`,
point at a symbol rather than a file, or accept the over-reporting because the
output is a review queue rather than a build failure.

**What you built.** A freshness signal that survives a bulk commit, plus a
clear-eyed view of its remaining error mode.

## Reference

### The three definitions, and what each is good for

| Definition | Finds | False positives | False negatives |
|---|---|---|---|
| Age since last edit | Nothing reliably | Stable, correct pages | Any page edited cosmetically |
| Subject moved since last edit | Real drift, until a bulk commit | Few | Every page after a formatting run |
| Subject moved since last review | Real drift | Pages that mention the subject without claiming anything about it | Pages whose subject is not tracked |

The third needs a `reviewed:` field that humans maintain, which is its real
cost. A field that nobody updates degrades into the second definition.

### Why "last updated" in a footer is worse than nothing

| What the reader infers | What it actually means |
|---|---|
| Someone checked this recently | A character changed in this file |
| The content is current | Nothing about the content |
| Old date means do not trust it | Possibly that nothing needed changing |

Publishing an edit date invites a conclusion the data does not support. If you
publish a date, publish the review date, and if you do not have one, consider
publishing nothing.

### What to track as the subject

| Subject | Good for | Cost |
|---|---|---|
| A source file | API reference, configuration pages | Coarse; any change in the file flags the page |
| A symbol or function | Reference pages for one function | Needs parsing, or a convention |
| A dependency version | Install and compatibility pages | Easy, from the lockfile |
| A release tag | [Release notes](release-notes.md), upgrade guides | Easy |
| An [OpenAPI](openapi.md) path | Endpoint documentation | Easy if the spec is in the repo |
| Nothing trackable | Conceptual explanation | Fall back to review cadence by importance |

Conceptual pages have no mechanical subject, and pretending otherwise produces
noise. For those, a review cadence weighted by traffic is the honest answer.

### Make it a queue, not a gate

| Property | Freshness | A gate like [link checking](link-checking.md) |
|---|---|---|
| Deterministic | Yes, but about likelihood | Yes, about correctness |
| False positives | Common and structural | Rare |
| Right response | A human reviews it | Fix it now |
| Belongs in the merge path | No | Yes |

Freshness findings are probabilistic. Blocking a merge on "this page may have
stopped being true" fails builds for authors who cannot act on them, and the
check gets switched off. Run it on a schedule, open issues, and track how long
the queue is.

## Building it for real

The golden path compares a handful of pages against one repository's history
with a single reviewer. A real corpus spans repositories, products and owners,
and most of its pages describe things that are not in the docs repository at
all. These are the questions to answer, with the answer this guide would give.

**Mapping pages to subjects: who records what each page documents, and where?**
The page author, in front matter, when the page is created, as a required field
that CI checks for presence. Use the narrowest subject that is cheap to track: a
file path or OpenAPI path for reference, a release tag for upgrade guides, and
an explicit "none" for conceptual pages. A page with no declared subject goes on
a review cadence instead, and the cadence is recorded too.

**Cross-repository subjects: how do you track code that lives elsewhere?**
Record the subject as a repository plus path, and let the scheduled job fetch
that repository's history. Do not copy code into the docs repository to make
tracking easy. When the product team publishes releases, subscribe to release
events and flag pages tied to changed areas on each release, which is when drift
actually happens.

**Bulk changes: how do you stop a formatting run from resetting everything?**
Never use the edit date. Use the `reviewed:` field, which only a human sets, and
teach CI to reject changes that alter it without a reviewer's approval.
Mechanical sweeps across the corpus leave review dates alone by design.

**Ownership: who reviews a flagged page?** The page's named owner, recorded in
metadata or a code owners file, with a team rather than a person as the fallback
so ownership survives reorganizations. Google's experience, as reported in its
engineering book, is that documents without owners go stale. A page that cannot
be given an owner is a candidate for [retirement](content-retirement.md).

**Volume: what do you do when the queue has five hundred items?** Rank it by
reader impact, using traffic from [docs analytics](docs-analytics.md) and the
severity of the subject's change, and work the top of the list. Set a service
level for high-traffic pages only. A queue that grows every week is a staffing
finding to take to management, not a reason to switch the monitor off.

**Signal quality: how do you reduce false positives?** Narrow subjects over
time, starting with the pages that are flagged most often without needing
changes. Record the outcome of each review, changed or confirmed, and use the
confirmation rate per subject to find subjects that are too coarse. A reviewer
who confirms the same page every week should narrow its subject, not ignore the
alert.

**What readers see: should freshness be shown on the page?** Show the review
date when you have one that means what readers think it means, and show nothing
otherwise, as the reference section argues. For pages that are known to be stale
and not yet fixed, a visible notice that the page is under review is more honest
than silence.

**AI-generated answers: does freshness matter beyond the site?** Yes, more.
Assistants and [RAG](rag.md) systems retrieve old pages with the same confidence
as new ones, so stale content reaches readers through answers they cannot date.
Feed review dates into the retrieval index as metadata and exclude pages known
to be stale; see [LLM content lifecycle](llm-content-lifecycle.md).

## Explaining it to your team

**Lead with the divergence.** "Age is not staleness. A page edited yesterday
for a typo is no more accurate, and a three-year-old page about something that
has not changed is correct. So I compare against the thing the page documents,
using a review date rather than an edit date, because one bulk commit across
the corpus resets every edit date and silently defeats the check."

**The follow-up is where the review date comes from**, and the honest answer is
that a human sets it when they verify the page, which means the mechanism
depends on a habit. Say that a `reviewed:` field nobody maintains decays into
the weaker check, and that you would rather measure the decay than assume it
away.

**The tradeoff to name.** Subject tracking is coarse. A page flagged
because its source file changed may say nothing about the part that changed,
which is the `overview.md` case above. Narrowing the subject to a symbol costs
parsing and a convention nobody will follow perfectly. Since the output is a
review queue rather than a build failure, over-reporting is the right error to
make, but it is still an error and it still costs someone an afternoon.

**One sharper point.** Publishing a "last updated" date is actively misleading,
because readers draw a conclusion about accuracy from a fact about file
modification. Either publish a review date that means what readers think it
means, or publish nothing and keep the signal internal.

## Putting it into practice

**The work product.** A scheduled job that produces a ranked review queue rather
than a pass or fail, with a tracked subject per page.

**Three things to do, in order:**

1. Run the golden path. The three-column table is the argument, and the
   `vs-edit` column flagging nothing is the part people have not considered.
2. Add a `documents:` field to twenty pages in a repository you own and run the
   comparison. Whatever it flags has been wrong for a while.
3. Measure your queue length twice, a month apart. One measurement is a
   complaint; two are a trend, and a trend is what gets staffing. Predict the
   direction before the second measurement. A queue you expected to grow and
   did not is as useful a finding as the trend you went looking for.

**How to tell it is working.** `docpack` implements the
weak version honestly and says so: `PageMeta.is_stale` fires at 365 days and is
surfaced as a warning and as a `## Not recently reviewed` section in
[`llms.txt`](llms-txt.md). That is
recorded as a **partial** demonstration rather than written up as a complete
one, because a clock-based check is exactly what this page argues against.
Naming the weakness of your own implementation is worth more to the people who
rely on it than a stronger claim nobody can verify.

This guide now runs the strong version on itself. `scripts/freshness.py`
compares every note in `demonstrations.yaml` with the file it describes: the
note's date comes from `git blame`, the file's from its own history, read
through the GitHub API for the two companion repositories. A file that changed
after its note is a candidate, and a weekly workflow keeps one issue listing
them. Its first run flagged 33 of 101 notes. Reading them took twenty minutes,
and seven were wrong: two still described a 106-concept registry that had
grown to 120, one counted seven learning paths when there were ten, two quoted
old audit figures, and two in `docpack` miscounted its gates and jobs. The
other 26 still held, and each got a `reviewed:` date rather than a reworded
note, so the next run measures from the review. A clock would have flagged all
101 or none.

It has a blind spot worth knowing. It compares a note with the one file the
note names, and some claims depend on more than that file. A note quoting how
many of twenty retrieval questions find the right page cites the question set,
but the answer also moves when the pages being searched change, and the monitor
did not flag it when a docs edit moved the score from 13 to 14. A reviewer found
it. Name every input a claim depends on, or expect to find some of these by
reading.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Documentation](https://abseil.io/resources/swe-book/html/ch10.html), Tom
  Manshreck, chapter 10 of Software Engineering at Google, O'Reilly, 2020. How
  Google treats docs like code, including owners, last-reviewed dates with
  reminders, and removing documents that have gone obsolete.
- [Metadata for Microsoft Learn
  documentation](https://learn.microsoft.com/en-us/contribute/content/metadata),
  Microsoft, last updated May 2025. A large publisher's metadata scheme,
  including a displayed date defined by substantial edits or a freshness
  guarantee rather than by any change to the file.
- [git-log Documentation](https://git-scm.com/docs/git-log), Git project
  (undated). The options a freshness job is built on: limiting history by path
  and date, following renames, and tracing a single function's history with
  `-L`.

## Related

- [Content lifecycle](content-lifecycle.md), the process this measures
- [Retiring content](content-retirement.md), what happens to pages that cannot be saved
- [Detecting terminology drift](terminology-drift.md), the same auditing shape for vocabulary
- [LLM content lifecycle](llm-content-lifecycle.md), automating the review the queue asks for
