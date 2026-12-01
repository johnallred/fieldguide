---
title: Working with engineers as sources
summary: Getting accurate information from people whose job is not documentation, repeatedly, without becoming a burden.
description: Getting accurate information from people whose job is not documentation, repeatedly, without becoming a burden.
diataxis: explanation
audience: developer
concept: working-with-engineers
tags: [craft, supporting]
---

# Working with engineers as sources

*Getting accurate information from people whose job is not documentation, repeatedly, without becoming a burden.*

`supporting` · difficulty 2 · 3h

> Working with engineering, product, security and partner teams so every release ships documented.


**Prerequisites:** [Extracting tribal knowledge](sme-interviews.md), [Reviewing documentation](docs-review.md)

## What it is

Getting accurate information from people whose job is not documentation,
repeatedly, over years, without becoming the person they avoid. It is the
ongoing relationship rather than the one-off conversation.
Part of the relationship runs the other way: [implementation feedback](implementation-feedback.md) to the people who own the standards.

The mechanics matter more than the rapport. A process that asks engineers for
the cheapest thing they can give is worth more than being well liked.

## Overview

Most of what a documentation writer needs to know lives in other people's heads
and other people's code. Engineers know the defaults, the error paths and the
exception nobody wrote down; product managers know which capability matters at
launch; security reviewers know which pattern must never appear in a sample.
Working with engineers is the practice of getting that knowledge accurately and
repeatedly, over years, from people whose job is not documentation, without
becoming the request they postpone.

**The underlying problem is an asymmetry of priorities.** For the writer, an
accurate page is the work. For the engineer, it is one item below incidents,
migrations and code reviews, and reasonably so. Any process that depends on the
engineer ranking documentation above their own work will fail on the first busy
week. The design constraint this page takes from that is simple: need less from
them, rather than persuading them to care more.

**The industry has tried two broad models.** In one, engineers write most
documentation themselves, with tooling and incentives to make that easier;
Google's published account of its documentation practice describes this model
and the limited, high-leverage role it leaves for technical writers. In the
other, writers own the content and engineers review it. Most organizations run a
mix, often written down explicitly: developers draft feature documentation in
the same merge request as the code, and technical writers review and own the
structure. Either way, the writer's relationship with engineers decides whether
the content is right.

**The mechanics matter more than the rapport.** The cheapest asks come first: a
check in [documentation CI](documentation-ci.md) that compares a documented
claim with the code costs an engineer nothing; a documentation field in the pull
request template costs seconds; a specific yes or no question costs a couple of
minutes. The expensive asks, a [tribal knowledge](sme-interviews.md) interview
or an open-ended explanation, are kept for what only a person can supply.
[Reading the code](reading-code-to-verify.md) before asking is what moves most
questions from the expensive end to the cheap one.

**Review is where the relationship is won or lost.** Engineers review accuracy
well and wording badly, so a good review request asks only about accuracy, marks
the specific claims the writer is unsure of, and accepts "all good" as a
complete answer. A draft is easier to correct than a request for information is
to answer. [Docs review](docs-review.md) covers the wider review process this
sits inside.

**The relationship runs in both directions.** Documentation is often the first
place a confusing design becomes visible: a feature that takes four paragraphs
to explain may be the wrong feature. Bringing that back to the engineers, as an
observation with evidence, is [implementation
feedback](implementation-feedback.md), and it is one of the most valuable things
a writer contributes. A writer who sends a pull request fixing a misleading
docstring earns more trust than any number of requests.

**The limits are about standing and scale.** A new writer has not yet earned the
cheap ask, and will spend the first months paying for open-ended explanations. A
writer supporting many teams cannot hold a close relationship with each, which
is why the mechanisms in this page are structural: templates, checks and
[release readiness](release-readiness.md) gates that work when nobody is paying
attention.

**For documentation work, this is what makes every release ship documented.**
The aim is that documentation becomes something a release cannot ship without,
not something that happens after it. That is a relationship problem before it is
a process problem, and the process that solves it is the one that makes the
correct action cost an engineer almost nothing.

## How this applies to your role

You work with five partner functions, Engineering, Product, [Security](security-documentation.md),
[Developer Relations](developer-advocacy.md) and [Partner Programs](partner-documentation.md), and the partnership has an outcome:
every release ships documented, discoverable and supportable. The
developer-relations version is that each new capability ships with tested
documentation.

Both mean the same thing, which is that documentation stops being a
thing that happens after a release and becomes a thing the release cannot ship
without. That is a relationship problem before it is a process problem.

On a Tuesday it is an asymmetry you have to design around. You need forty
minutes of a staff engineer's attention; she is on call, mid-migration, and has
three reviews waiting. Documentation is somewhere below all of it on her list,
and reasonably so. **Any process that depends on her prioritizing your work
above hers will fail**, so the design constraint is to need less from her, not
to persuade her to care more.

The thing that changes this permanently is being useful to them first, and the
most reliable way is [reading the code yourself](reading-code-to-verify.md). A
writer who arrives with "the page says 30, the constructor says None, which is
right?" is asking for ten seconds. A writer who arrives with "can you explain
timeouts to me" is asking for forty minutes. Same page, same outcome, two
hundred and forty times the cost.

## The golden path

Build the three mechanisms that make engineer time cheap, and measure the ask.
Thirty minutes.

**Step 1: price every way of asking**

```bash
mkdir -p source-drill && cd source-drill
cat > asks.md <<'EOF'
| How you ask                                  | Their cost | Reliability |
|-----------------------------------------------|------------|-------------|
| "Can you explain X to me?"                    | 40 min     | medium      |
| "Can you review this page?"                   | 15 min     | medium      |
| "Is this specific sentence right?"            | 2 min      | high        |
| "The docs say 30, the code says None. Which?" | 10 sec     | high        |
| A PR they only have to approve                | 30 sec     | high        |
| A CI failure naming the file and the line     | 0 min      | high        |

The last row is the goal. Every mechanism below moves an ask one row down.
EOF
cat asks.md
```

Note that the cheap asks are also the *more reliable* ones. An engineer
confirming a specific number is operating on knowledge they can check. An
engineer explaining a subsystem from memory is reconstructing.

**Step 2: a review request they can answer in two minutes**

The trick is to ask for accuracy only, and to mark exactly where you are
unsure.

```bash
cat > review-request.md <<'EOF'
# Review request: "Configure retry behaviour"

I am not asking about wording. Three claims to confirm or correct:

1. `retries=3` makes 4 total requests (retries exclude the initial attempt).
   -> correct / wrong: ___

2. The maximum is 10, enforced client-side.
   -> correct / wrong: ___

3. Backoff is exponential with no jitter.
   -> correct / wrong: ___

One thing I could not determine from the code:
   Does the retry budget reset per call or per session?  ___

Everything else is my problem. If all three are right, reply "all good".
EOF
cat review-request.md
```

**Step 3: a template that collects what you need at the moment they know it**

The cheapest information is captured when the engineer is already thinking about
the change, in a field they are already filling in.

```bash
cat > pr-template.md <<'EOF'
<!-- .github/pull_request_template.md, docs section -->

## Documentation

- [ ] No user-visible change
- [ ] Docs updated in this PR
- [ ] Docs issue filed: #____

If a default, limit, or error type changed, say so here. One line is enough;
we will write the page.

Changed defaults or limits:
EOF
cat pr-template.md
```

That last prompt is the whole mechanism. **One line at the moment of the change
is worth an hour of archaeology later**, and it is a smaller ask than a review.

**Step 4: the gate that removes the ask entirely**

```bash
mkdir -p docs
cat > docs/retries.md <<'EOF'
---
title: Configure retry behaviour
verified_against: widget.client.WidgetClient
verified_on: 2026-10-26
claims:
  retries_default: 3
  retries_max: 10
---
# Configure retry behaviour

Set `retries` on the client. The default is 3; the maximum is 10.
EOF

cat > check_claims.py <<'PY'
"""Compare documented numeric claims against the implementation.

This is the mechanism that converts a recurring human ask into a build
failure. Nobody has to remember to tell the docs team that a default
changed, because the build says so.
"""
import sys
from pathlib import Path

import yaml

# Stands in for `inspect.signature` against the real client. In a real repo
# this imports the module and reads the defaults.
ACTUAL = {"retries_default": 5, "retries_max": 10}


def main(page: Path) -> int:
    front = yaml.safe_load(page.read_text(encoding="utf-8").split("---")[1])
    claims = front.get("claims", {})

    failures = []
    for name, documented in claims.items():
        actual = ACTUAL.get(name)
        if actual is None:
            failures.append(f"{name}: documented {documented}, not found in the code")
        elif actual != documented:
            failures.append(f"{name}: documented {documented}, code says {actual}")

    for failure in failures:
        print(f"CLAIM DRIFT  {page.name}: {failure}", file=sys.stderr)
    print(f"{'FAIL' if failures else 'ok'}: {len(claims)} claims checked, "
          f"{len(failures)} drifted")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(Path("docs/retries.md")))
PY
python3 check_claims.py
```

**What you built.** Three mechanisms at descending cost, and one gate that costs
nothing. The gate is the one that matters: the engineer who changed the default
from 3 to 5 did not have to remember you existed, and the build told you anyway.

That is the same move as [the systems mindset](systems-mindset.md), applied to a
social dependency rather than a technical one, and it is the thing that makes
this relationship sustainable over years.

## Reference

### The escalation, cheapest first

| Mechanism | Their cost | Use when |
|---|---|---|
| A CI check on a documented claim | zero | The claim is numeric or structural |
| A docs field in the PR template | 10 seconds | Any user-visible change |
| A specific yes/no question | 2 minutes | You read the code and one thing is ambiguous |
| A marked-up review request | 5 minutes | A page with several claims |
| A 30-minute extraction interview | 30 minutes | [Tribal knowledge](sme-interviews.md), once per topic |
| An open-ended explanation | 40 minutes | You are new, and sparingly |

### How to ask for a review

| Do | Why |
|---|---|
| Ask for accuracy, not wording | Style is your job; they will not do it and should not |
| Mark the claims you are unsure about | Scopes the review to minutes |
| Say what you could not determine | Invites the one answer only they have |
| Offer "all good" as a valid reply | Lowers the floor on responding |
| Send a draft, not a request for information | Experts correct well and compose badly |

### Things that destroy the relationship

| Mistake | Effect |
|---|---|
| Asking to be taught what the code would have told you | You become the expensive channel |
| Asking for wording feedback | They disengage from the parts that matter |
| Open-ended "any thoughts?" requests | Unbounded, so deferred forever |
| Publishing an unreviewed claim as verified | Breaks trust once, permanently |
| Reporting their mistake to their manager | Never recoverable |
| Asking the same thing twice because you did not write it down | Signals their time is cheap |

### The partner functions, and what each wants

| Function | What they need from docs | What they can give you |
|---|---|---|
| Engineering | Accuracy they did not have to write | Defaults, error paths, the exception |
| Product | A documented path at launch | Which capability matters, and when |
| Security | Guidance that does not teach a bad pattern | Review of anything about credentials or data |
| Developer Relations | Something to point at in a talk | Direct developer feedback |
| Partner Programs | Content partners can use externally | The partner-specific constraints |

Reading that table as five different asks rather than one is most of
[release readiness](release-readiness.md).

## Building it for real

The golden path shows one writer, one engineer and one page, with a claim check
and a pull request template. Real teams have dozens of engineers, several
products, on-call rotations, reorganizations and writers who are outnumbered
many times over. These are the questions that come up, with the answer this
guide would give.

**Coverage: how does one writer support many engineering teams?** By owning
structure, standards and review, and letting engineers draft. Give each team a
[template](templates-scaffolding.md), a documentation field in its pull request
template and a named writer for review. Spend direct writing time on content
that crosses team boundaries, such as quickstarts and concepts, where no single
team will write it well.

**Intake: how do documentation needs reach you before release?** Through the
tools engineers already use. Add a documentation checklist item to the feature
or story template, a label that routes pull requests touching user-visible
behavior to your queue, and a seat in release planning. A request arriving in
chat the day before launch is the failure this prevents, and [release
readiness](release-readiness.md) makes it a gate.

**Unresponsive reviewers: what do you do when an engineer never answers?**
Shrink the ask, move it to their pull request, and set a default. Say the page
will publish on a stated date with the unconfirmed claim marked as unconfirmed,
then do that. Escalating to a manager gets one answer and costs the
relationship; a marked gap often prompts the correction on its own.

**Ownership: who is accountable for technical accuracy?** The engineering team
that owns the code, recorded in CODEOWNERS or its equivalent so their review is
requested automatically. The writer is accountable for clarity, structure and
consistency. Making that split explicit removes the most common argument, which
is a writer being blamed for a default the engineers changed without telling
anyone.

**Continuity: how do you keep knowledge when engineers leave or teams
reorganize?** Write it down at the moment it is given. Every answer to a
question goes into the page, a code comment or a check, never only into a chat
thread. Encode numeric and structural claims as checks against the code, so that
the question an engineer answered once never needs to be asked again.

**Disagreement: what happens when engineering and product disagree about what to
document?** Document what the product does, and raise the gap. If product wants
a feature described as finished and engineering says it is not, the page
describes current behavior and the disagreement goes to whoever owns the release
decision. A page is not the place to settle it.

**AI assistance: does an LLM change the relationship?** It changes the cost of a
first draft, not the need for confirmation. A writer can now produce a plausible
draft from code and specs quickly, which makes the review request more specific
and cheaper for the engineer. It also makes confident errors easier, so every
generated claim needs the same verification as a guessed one. [LLMs in the
content lifecycle](llm-content-lifecycle.md) covers where human review stays.

**Measurement: how do you know the relationship is working?** Track review
turnaround time and the share of releases that ship with documentation merged.
Same-day answers to specific questions and documentation merged with the code
mean the mechanisms work. Rising turnaround on one team is an early signal worth
a conversation before it becomes a missed launch.

## Explaining it to your team

**How to explain it.** Lead with the cost reduction, not the
rapport. "I stopped asking engineers to explain things and started asking them
to confirm specific claims, after reading the code first. A review went from
forty minutes to two. Then I put the numeric claims in front matter and added a
check comparing them against the signatures, so for those the ask went to zero
and the build tells me when a default changes."

**The follow-up is about the engineer who will not respond,** and it is the real
question. The honest answer has layers. First, make the ask smaller: a two-minute
yes/no gets answered when a review request does not. Second, go where they
already are, which usually means a comment on their pull request rather than a
message in a channel. Third, publish with the gap marked: a page that says "the
retry budget's scope is unconfirmed" is better than a page that guesses, and it
is often what finally prompts a correction. What does not work is escalation,
which buys one response and costs the relationship.

**The tradeoff to name.** Every mechanism that reduces the ask shifts work
onto you. Reading the code before asking is slower for you and faster for them.
Writing the draft first means you write things that turn out to be wrong. That
trade is correct, because your time is the cheaper resource and because the
alternative is a documentation process that stalls whenever someone is on call,
but it does mean the honest version of this job involves doing more of the work
than the org chart suggests.

**One sharper point.** The strongest version is that **you are not trying to make
engineers care about documentation.** That is the trap, and it is where most
documentation advocacy goes. You are trying to make the correct thing cost them
nothing: a field in a template they already fill in, a check that fails without
anyone's attention, a question answerable in ten seconds. Caring is not a
mechanism. Saying that plainly is unusual, and it is exactly what "systems where the
right way is easier than the wrong way" means when applied to people.

## Putting it into practice

**The work product.** A pull request template with a docs field, or a claim-checking
gate, plus one marked-up review request. Small artifacts, specific, and they put the design instinct to work rather than the social skill.

**Three things to do, in order:**

1. **Rewrite a review request you have sent** into the three-claim form above.
   Ten minutes, and the difference is immediately visible.
2. **Add a docs section to a PR template** in any repository you can touch,
   with the "changed defaults or limits" prompt. That one line is the highest
   ratio of value to effort on this page.
3. **Build the claim gate.** Put one numeric claim in front matter and check it
   against the code. It is twenty lines and it moves the relationship from
   social to structural.

**How to tell it is working.** Everyone says they collaborate well with engineers.
A PR template diff, a two-minute review request, and a check that fails when a
default drifts are three things anyone can look at, and together they say more
than any description of a working style. The sign it is working is that
engineers answer your review requests the same day.

### How this would be demonstrated elsewhere

This is the concept most thoroughly removed by a single-author repository.
Everything about it is the behavior of two parties, and here there is one.

**What you need.** Engineers who own code you document, and enough standing
that a request of yours costs them something they will still pay.

**What a learner would do.** Make the smallest possible ask three times and
measure the response. A two-minute review request with the specific question
attached, not "please review". Then record whether it came back, how fast, and
whether the answer was usable.

**What you would see.**

| The ask | Typical response | Why |
|---|---|---|
| "Please review this page" | Slow, or never | It is an unbounded request |
| "Is this default still 30 seconds?" | Fast, and usable | Bounded, checkable, cheap to answer |
| "I documented this and it took four paragraphs; is the design right?" | Engaged | It arrives as an observation, not an opinion |
| A PR that fixes the code's docstring | Merged | You did the work |

The pattern is that an engineer's willingness tracks how specific the ask is,
not how important you say it is. The fourth row is the strongest move available
and the one documentation people use least.

**Why it does not commit.** The artifact is a merged pull request in a
repository you do not own and a response time in someone's review queue. What a
repository of your own can show is the habit's residue: checks that encode a
question an engineer answered once, so nobody has to ask again.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Documentation](https://abseil.io/resources/swe-book/html/ch10.html), Tom
  Manshreck, edited by Riona MacNamara, chapter 10 of Software Engineering at
  Google, online edition, undated. How a large engineering organization gets
  engineers to write documentation by treating it like code, and where it places
  its technical writers.
- [Workflows](https://docs.gitlab.com/development/documentation/workflow/),
  GitLab, undated. A written division of documentation responsibility among
  developers, product managers and technical writers, including non-blocking
  writer review and what happens when a change merges without it.
- [Creating a pull request template for your
  repository](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/creating-a-pull-request-template-for-your-repository),
  GitHub Docs, undated. The mechanics behind the cheapest ask on this page:
  where the template file lives and how it reaches every contributor.
- [Docs for Developers: An Engineer's Field Guide to Technical
  Writing](https://link.springer.com/book/10.1007/978-1-4842-7217-6), Jared
  Bhatti, Sarah Corleissen, Jen Lambourne, David Nunez and Heidi Waterhouse,
  Apress, 2021. Written for engineers rather than writers, which makes it a good
  book to hand to the people you work with.

## Related

- [Reading code to verify accuracy](reading-code-to-verify.md), what makes the ask cheap
- [Extracting tribal knowledge](sme-interviews.md), the one-off deep version
- [Release readiness](release-readiness.md), making documentation part of shipping
- [Freshness monitoring](freshness-monitoring.md), where claim checking scales to
