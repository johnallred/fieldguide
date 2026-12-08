---
title: User stories as a documentation standard
summary: Using the story format as a validator on documentation scope rather than as a planning ritual.
description: Using the story format as a validator on documentation scope rather than as a planning ritual.
diataxis: explanation
audience: contributor
concept: user-stories
tags: [craft, supporting]
---

# User stories as a documentation standard

*Using the story format as a validator on documentation scope rather than as a planning ritual.*

`supporting` · difficulty 1 · 2h

> Turning user stories into a documentation standard that templates can enforce.


## What it is

The format "as a *role*, I want to *do something*, so that *outcome*", used here
as a constraint on documentation scope rather than as a planning artifact. A
page that cannot be stated as one story is usually more than one page.

## Overview

The most common defect in documentation is not a wrong fact. It is a page with
no single reader in mind: a page that tries to serve the operator sizing a
deployment and the developer sending a first request, and serves neither. The
user story format, "as a role, I want to do something, so that outcome", is a
cheap test for that defect. This page treats the story as a documentation
standard: a field a [template](templates-scaffolding.md) asks for and a check
verifies, used to decide what a page is for before anyone writes it.

**User stories come from agile software planning.** Extreme Programming used
short stories on cards as placeholders for requirements, and Ron Jeffries
described them in 2001 as three parts: the card, the conversation that fills in
the detail, and the confirmation that shows the story is done. The familiar
three-clause template came later and became the default way product teams write
backlog items. In planning, a story is a promise to have a conversation. In
documentation, it is closer to a scope statement.

**Each clause checks a different thing.** The *role* names who the page is for,
which is the same question as the audience field in a [content
model](content-model.md). The *want* names one goal, which limits scope. The *so
that* names the outcome, which tests whether the goal is worth documenting at
all. Authors skip the third clause most often, and it catches the worst waste:
pages that describe a capability because it exists, not because anyone needs it.

**The story is a friendly front end to [Diátaxis](diataxis.md).** Diátaxis asks
what kind of page this is; the story asks who wants what. A [how-to guide](how-to-guides.md) in
Diátaxis is goal oriented and written from the reader's perspective, which is
exactly what a story states. That is why the format fits how-to guides and
tutorials and does not fit reference, explanation or troubleshooting pages,
which are organized by subject or symptom rather than by one reader's goal.
Demanding a story on those pages produces fake stories and teaches authors to
fill fields instead of thinking.

**There are alternatives with different emphasis.** *Job stories* replace the
role with a situation: "when something happens, I want to do something, so I can
achieve an outcome". They suit products whose users share needs and differ
mainly by circumstance, which describes much developer documentation. *Personas*
give richer reader models but are expensive to keep current. [Learner task
analysis](learner-task-analysis.md) breaks a goal into the steps and knowledge
it needs, which goes deeper than a story and suits training content. A story is
the lightest of these and the easiest to explain to an engineer.

**The limits are real.** A check can verify that a story exists, not that it is
honest, so a vague story passes. Some pages legitimately serve two roles with
one task, such as reading logs, and a strict one-role rule would split them for
no gain. A required field is friction on every contributor forever, which is
only worth paying on a corpus with many authors. These limits are why this guide
tags the concept as supporting and scopes the check to two page types.

**For documentation work, the value is the minute of thought at the start.**
Asking who wants what turns a vague request, "a page about the inference
server", into one or more specific pages, each with a reader and a goal. Stories
also connect documentation to the product backlog, since a feature's stories
often name the documentation it needs. [Working with
engineers](working-with-engineers.md) is easier when the scope conversation uses
a format they already know.

## How this applies to your role

User stories come first among the standards worth encoding "into [templates](templates-scaffolding.md),
validators, and [guided workflows](guided-workflows.md) rather than static documents". That placement
is the interesting part. User stories are normally a product-planning
artifact, and here they are something a *template* enforces.

Read that way, the standard makes sense. The story format is a cheap test for
the most common documentation defect, which is a page with no single reader in
mind. "As a developer, I want to configure retry behavior, so that transient
upstream failures do not surface to my callers" is a page. "Retry and timeout
configuration and the connection pool" is three.

On a Tuesday it is a scoping conversation that takes ninety seconds instead of
twenty minutes. An engineer asks for a page about the inference server. You ask
who wants what, and it turns out there are two readers: an operator who wants to
size a deployment, and a developer who wants to send a request. Those are two
pages and neither was going to be well served by one.

This is tagged `supporting` rather than `core` because the underlying skill is
[Diátaxis](diataxis.md) and [content modeling](content-model.md); the story
format is a convenient front end to both. Worth two hours, not more.

## The golden path

Use the format as a validator on a real page set. Twenty minutes.

**Step 1: write the stories for pages that already exist**

```bash
mkdir -p story-drill && cd story-drill
cat > stories.md <<'EOF'
Try to state each existing page as exactly one story.

PAGE: "Inference server configuration"
  As an operator, I want to size a deployment, so that it handles peak load.
  As a developer, I want to send my first request, so that I know it works.
  As an operator, I want to tune batching, so that throughput improves.
  -> THREE stories. Three pages, or one page with three sections and a
     reader who has to filter.

PAGE: "Configure retry behaviour"
  As a developer, I want to configure retries, so that transient upstream
  failures do not reach my callers.
  -> ONE story. The page is correctly scoped.

PAGE: "Troubleshooting"
  As ... anyone, I want ... to fix whatever is broken, so that ... it works.
  -> NO story. The format fails here, and that is a real limit rather than
     a defect in the page. Troubleshooting is indexed by symptom, not by goal.
EOF
cat stories.md
```

**Step 2: make the test mechanical**

```bash
mkdir -p docs
cat > docs/retries.md <<'EOF'
---
title: Configure retry behaviour
diataxis: how-to
audience: developer
story:
  role: developer
  wants: configure retry behaviour
  so_that: transient upstream failures do not reach my callers
---
# Configure retry behaviour
EOF

cat > docs/inference-server.md <<'EOF'
---
title: Inference server configuration
diataxis: how-to
audience: operator
---
# Inference server configuration
EOF

cat > check_stories.py <<'PY'
"""Require a single, well-formed story on every how-to and tutorial page.

Reference and explanation pages are exempt: a reference page serves every
reader with a question, and demanding one role for it would be false.

The check is deliberately shallow. It cannot tell whether the story is
honest, only whether somebody was made to write one, which is most of the
value: the format's benefit is the ninety seconds of thought at authoring
time, not the stored text.
"""
import sys
from pathlib import Path

import yaml

NEEDS_STORY = {"how-to", "tutorial"}
AUDIENCES = {"new-user", "developer", "operator", "contributor"}


def main(docs: Path) -> int:
    failures = []
    for page in sorted(docs.glob("*.md")):
        front = yaml.safe_load(page.read_text(encoding="utf-8").split("---")[1]) or {}
        if front.get("diataxis") not in NEEDS_STORY:
            continue

        story = front.get("story")
        if not story:
            failures.append(f"{page.name}: a {front['diataxis']} page needs a story")
            continue
        for field in ("role", "wants", "so_that"):
            if not story.get(field):
                failures.append(f"{page.name}: story is missing {field!r}")
        if story.get("role") not in AUDIENCES:
            failures.append(
                f"{page.name}: story role {story.get('role')!r} is not a declared audience"
            )
        if story.get("role") != front.get("audience"):
            failures.append(
                f"{page.name}: story role {story.get('role')!r} disagrees with "
                f"audience {front.get('audience')!r}"
            )

    for failure in failures:
        print(f"STORY  {failure}", file=sys.stderr)
    print(f"{'FAIL' if failures else 'ok'}: {len(failures)} story problem(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(Path("docs")))
PY
python3 check_stories.py
```

**Step 3: split the page the check found**

```bash
cat > docs/size-a-deployment.md <<'EOF'
---
title: Size an inference deployment
diataxis: how-to
audience: operator
story:
  role: operator
  wants: size a deployment
  so_that: it handles peak load without over-provisioning
---
# Size an inference deployment
EOF
cat > docs/send-first-request.md <<'EOF'
---
title: Send your first inference request
diataxis: tutorial
audience: developer
story:
  role: developer
  wants: send a first request
  so_that: I know the server is working
---
# Send your first inference request
EOF
rm docs/inference-server.md
python3 check_stories.py
```

**What you built.** A check that fails when a task page has no single reader,
and a page set where the split was forced by the format rather than argued
about. The cross-check between `story.role` and `audience` is the part worth
keeping: it catches a page that declares one audience and tells a story about
another, which is a reliable sign the page is serving two.

## Reference

### The format, and what each part constrains

| Part | Constrains | Failure if vague |
|---|---|---|
| As a *role* | Who the page is for | A page written for everyone, filtered by nobody |
| I want to *do something* | The page's scope, one goal | Scope creep into adjacent tasks |
| So that *outcome* | Whether the goal is worth documenting | A page about a capability nobody needs |

The third part is the one people skip and the one that catches the worst waste.
If you cannot finish "so that", the page may be documenting something because it
exists rather than because anyone needs it.

### Where the format applies and where it does not

| Page type | Story? | Why |
|---|---|---|
| How-to guide | Yes, exactly one | The reader arrived with a goal |
| Tutorial | Yes, one, and the author owns it | The reader has no goal yet |
| Reference | No | Serves every reader with a question |
| Explanation | No | The reader wants understanding, not a task |
| Troubleshooting | No | Indexed by symptom rather than by goal |

Demanding a story on a reference page produces a fake one, which is worse than
none: it trains authors to satisfy the field rather than to think.

### Honest limits

| Limit | Consequence |
|---|---|
| The check verifies presence, not honesty | An author can write a vague story to pass |
| The format is weak for troubleshooting | Two whole page types are exempt |
| It is a planning artifact borrowed into docs | Teams that dislike agile ritual will resist the name |
| One story per page is sometimes wrong | A genuinely shared task across two roles |

The last row is real. "As a developer or an operator, I want to read the logs"
is a legitimate single page, and the strict one-role rule would split it
pointlessly. A good check warns rather than blocks on that case.

## Building it for real

The golden path adds a story field to a small page set and checks it. A real
corpus has hundreds of pages written before the field existed, many
contributors, page types the format does not fit, and product teams with their
own story backlogs. These are the questions that come up, with the answer this
guide would give.

**Existing corpus: do you backfill stories for every page?** No. Require the
field on new and substantially rewritten how-to and tutorial pages, and backfill
only when a page comes up for review in the [content
lifecycle](content-lifecycle.md). A bulk backfill produces hundreds of stories
written in a hurry, which is the gaming problem at scale.

**Enforcement: should a missing or weak story block a merge?** Block on a
missing story for the page types that require one; warn on everything else. A
check can confirm all three clauses are present and that the role matches the
page's declared audience. Whether the story is honest is a reviewer's call in
[docs review](docs-review.md), and the review template should ask it.

**Roles: where does the list of valid roles come from?** From the same closed
audience vocabulary the [taxonomy](taxonomy.md) uses, kept as data in the
repository. Free-text roles drift into dozens of near-synonyms within a year. If
a new reader type appears, add it to the vocabulary deliberately and review
which pages it affects.

**Product backlogs: should documentation stories be the same as feature
stories?** Link them, do not copy them. A feature story says what the product
will do; a documentation story says what a reader needs to do with it. Add a
documentation field or checklist item to the feature story template, so that the
documentation need is recorded when the feature is planned rather than
discovered at release.

**Story or job story: which format should a team use?** Use the role form where
audiences genuinely differ, such as operators and developers, and the job form
where readers share a role and differ by situation, such as a first install
versus an upgrade. Pick one per corpus and put it in the template. Mixing
formats across pages makes the field harder to check and harder to search.

**Measurement: how do you know a page meets its story?** Treat the "so that"
clause as the success criterion and test it. For a how-to guide, that is a task
a [cold-start test](coldstart-testing.md) or a [time to first
success](time-to-first-success.md) run can attempt. A story whose outcome cannot
be tested is usually too vague, and rewriting it is cheaper than defending it.

**AI and retrieval: is the story useful beyond authoring?** Yes, as
[metadata](metadata.md). The role and goal are exactly what a reader's question
contains, so storing them in front matter gives search and retrieval a clean
signal for matching a question to the page that answers it. Keep the story short
and plain enough to work that way.

## Explaining it to your team

**How to explain it.** Frame it as a scope test, not as a
planning practice, because that is what distinguishes the documentation use from
the product-management use. "I require a story on how-to and tutorial pages, and
I cross-check the role against the declared audience. It is a cheap test for the
commonest defect, which is a page with two readers. The inference server page
turned out to be three stories, so it became two pages and a reference."

**The follow-up is likely to be skeptical**, some version of "is this not
bureaucracy?" Agree partly. The honest position: the value is in the ninety
seconds of thought at authoring time, and the stored field is mostly a way to
make that thinking non-optional. If a team already scopes pages well, the field
is overhead. It earns its place on a corpus with many authors of varying
experience, which is the situation at most large companies.

**The tradeoff to name.** This is a required field, and every required
field is friction on every contributor forever. On a corpus of twenty pages with
one author it is pure cost. It also invites gaming: an author who wants to ship
writes a vague story, the check passes, and now there is a field full of noise
that a later reader might trust. That failure is worse than not having the
field, which is why this is `supporting` and why the check should be scoped to
the two page types where the format actually fits.

**One sharper point.** The useful insight is that **the story format and
[Diátaxis](diataxis.md) are checking the same thing from different directions.**
Diátaxis asks what kind of page this is; the story asks who wants what. A page
that fails one usually fails the other, and the story version is easier to
explain to an engineer who has never heard of Diátaxis and is not going to read
a framework. Using it as the friendly front end to a stricter model underneath
is a genuinely practical move.

## Putting it into practice

**The work product.** The check, scoped to the right page types, plus one page you
split because the format forced it.

**Three things to do, in order:**

1. **Write stories for ten existing pages.** Twenty minutes. Count how many
   need more than one; in most corpora it is a third or more, and that number is
   the finding.
2. **Add the field and the check** to a real repository, exempting reference and
   explanation. The exemptions are what make it survive.
3. **Split one page** because the stories forced it, and link the before and
   after. The split is the result; the field is just the prompt.

**How to tell it is working.** User stories as a validator on documentation scope,
with the two page types where they do not apply explicitly exempted, and pages
being split because a story forced it. That is using the format's limits rather
than just adopting it.

### How this would be demonstrated elsewhere

The format is trivial to show and the discipline is not. Writing user stories
proves nothing; using them to refuse scope is the skill, and refusal needs
someone to refuse.

**What you need.** A documentation request from someone who wants more than the
reader needs.

**What a learner would do.** Take a documentation task as it arrived, write the
reader's story for it, and then list what the task asked for that the story
does not justify. Take that list to whoever asked.

**What you would see.**

| Outcome | What it means |
|---|---|
| Scope agreed down | The story did its work |
| Scope defended with a different reader | Good: now you have two stories, both written |
| Scope defended with "it should be complete" | The format has found an unstated goal |
| A page type the story cannot describe | The format's limit, and worth writing down |

The last row matters most and is where most advocacy for this format stops. A
reference page has no user story worth writing: nobody reads a parameter table
as a journey. Knowing which page types the format does not fit is the evidence
that you use it rather than recite it.

**Why it does not commit.** The story commits; the conversation where it
changed somebody's mind does not. The nearest available artifact is a scope
decision recorded with its story beside it, in a tracker rather than a
repository.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Essential XP: Card, Conversation,
  Confirmation](https://ronjeffries.com/xprog/articles/expcardconversationconfirmation),
  Ron Jeffries, 2001. The original short statement of what a story is in Extreme
  Programming: a token, a conversation and an acceptance test, which is a useful
  corrective to treating the template as the whole idea.
- [Job Stories Offer a Viable Alternative to User
  Stories](https://www.mountaingoatsoftware.com/blog/job-stories-offer-a-viable-alternative-to-user-stories),
  Mountain Goat Software, last updated 2024. A balanced comparison of the
  role-first and situation-first formats, with guidance on when each fits.
- [How-to guides](https://diataxis.fr/how-to-guides/), Daniele Procida,
  Diátaxis, undated. The definition of the goal-oriented page type that stories
  fit best, and why such a page is written from the reader's perspective rather
  than the tool's.

## Related

- [Diátaxis](diataxis.md), the stricter model underneath
- [Content models](content-model.md), where the field lives
- [Templates and scaffolding](templates-scaffolding.md), how the prompt reaches an author
- [Designing tutorials](tutorial-design.md), where the author owns the goal instead
