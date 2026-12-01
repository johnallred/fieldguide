---
title: Prioritizing documentation work
summary: Deciding what to build, fix and retire from evidence rather than from whoever asked most recently.
description: Deciding what to build, fix and retire from evidence rather than from whoever asked most recently.
diataxis: explanation
audience: operator
concept: docs-prioritization
tags: [craft, supporting]
---

# Prioritizing documentation work

*Deciding what to build, fix and retire from evidence rather than from whoever asked most recently.*

`supporting` · difficulty 2 · 3h

> Using data to decide what to build, fix or retire next.


**Prerequisites:** [Repeat-question analysis](repeat-questions.md), [A systems mindset](systems-mindset.md)

## What it is

Choosing which documentation work to do from evidence rather than from whoever
asked most recently. The output is a ranked list with a stated basis, and
crucially a **retire** column, which most documentation backlogs do not have.
Where an assistant answers from the corpus, [AI answer quality](ai-answer-quality.md) is one more input to the ranking.

## Overview

A documentation team always has more possible work than time. The product ships
continuously, every release opens gaps, support escalates confusing pages,
engineers ask for new guides, and the existing corpus ages whether anyone
touches it or not. Prioritization is the practice of choosing from that
unbounded queue on stated evidence, so that the few things done this week are
the ones that help the most readers, and so the choice can be explained to the
people whose requests waited.

**The default without a method is to serve the most recent or most senior
request.** That heuristic is not foolish: senior people often know things the
data does not. Its cost is that nobody can say why one item beat another, the
loudest channel shapes the corpus, and work that prevents future problems never
wins against a request with a name attached.

**The methods come from product management.** Scoring frameworks such as RICE
(reach, impact, confidence, effort) and weighted shortest job first, which
divides a cost of delay by the size of the job, all make the same move: estimate
value, estimate effort, rank by the ratio, and write down the basis.
Documentation teams have adapted these for years, sometimes by scoring each
backlog item on how important the reader's task is and how much the content
affects success at it. The specific formula matters less than having one that is
visible and argued with.

**Documentation adds one action that product backlogs rarely have: retire.** A
product team that stops investing in a feature still ships it; a documentation
team that stops maintaining a page leaves a liability in search results and in
[retrieval](rag.md) indexes. That is why this page treats the output as three
verbs, build, fix and retire, and why [retiring content](content-retirement.md)
is downstream of it. Without the third verb, every prioritization exercise only
adds work.

**The inputs are measurements, each biased in a known way.** Page views measure
demand and say nothing about satisfaction. [Support
deflection](support-deflection.md) and [repeat questions](repeat-questions.md)
show real failures, but only among people who asked. [Search log
analysis](search-log-analysis.md), especially searches that find nothing, shows
gaps in the reader's own words, at low volume.
[Freshness](freshness-monitoring.md) shows risk, not harm. Where an assistant
answers from the docs, [AI answer quality](ai-answer-quality.md) shows which
questions the corpus cannot support. Good prioritization combines several and
knows which way each one leans.

**The method has real limits.** Scores are precise arithmetic on imprecise
inputs, and they cannot see avoided future cost, so tooling and retirement
always score low. Evidence describes the readers and pages you already have, so
it underweights launches, which is why [release readiness](release-readiness.md)
work is better given its own reserved capacity than squeezed into the scored
list. A score treated as a verdict hides judgment; a score treated as a prompt
for disagreement exposes it, and the recorded overrides are the most useful part
of the artifact.

**The strongest prioritization move is often not choosing between items.** When
several backlog items share a cause, fixing the cause once beats triaging each
item. Four tickets about four stale pages are one [freshness
monitoring](freshness-monitoring.md) task; three questions about the same setup
step are one [quickstart](quickstarts.md) fix. That is [the systems
mindset](systems-mindset.md) applied to a backlog.

**For a documentation team, prioritization is also how the team is seen.** A
ranked list with a basis column turns requests into a shared decision, makes
saying no a matter of showing tradeoffs, and gives managers a reason to fund
work whose value is hard to see. [Docs as product](docs-as-product.md) describes
the wider stance this belongs to.

## How this applies to your role

Measurement exists to feed one decision. You measure outcomes such as
[time-to-first-success](time-to-first-success.md), [support deflection](support-deflection.md), repeat questions and AI answer
quality, and you use the data to decide what to build, fix or retire.

The three verbs are the content. Most documentation prioritization has two
options, build and fix, and a backlog that therefore only grows. **Retire is the
one that makes the other two sustainable**, and it belongs on the list
explicitly.

On a Tuesday this is the thing that decides whether you are useful. A
documentation backlog at a large company has a few hundred items: requests
from engineers, gaps you found, support escalations, a migration somebody
promised, and forty pages marked for review. You can do maybe three things this
week. Without a basis, the three you do are whichever came with the most senior
request attached, which is a reasonable heuristic and an expensive one.

The reason it matters every week: the backlog in this field is unbounded. The product
ships continuously, every release creates potential gaps, and the corpus ages
whether you touch it or not. Prioritization is not an occasional planning
activity, it is the mechanism that converts an infinite queue into a finite week.

## The golden path

Build a ranking from evidence you can actually get, and see it disagree with
your instinct. Thirty minutes.

**Step 1: get the inputs that are cheap and the ones that are not**

```bash
mkdir -p prio-drill && cd prio-drill
cat > inputs.md <<'EOF'
| Input                        | Cost to get        | What it tells you |
|------------------------------|--------------------|-------------------|
| Support ticket topics        | cheap (export)     | what fails in the field |
| Repeat questions in channels | cheap (search)     | what docs failed to answer |
| Page views                   | cheap (analytics)  | demand, not satisfaction |
| Search queries with no click | cheap, underused   | a gap, stated in the reader's words |
| Time to first success        | expensive (study)  | whether the golden path works |
| Staleness by review date     | free (front matter)| risk, not impact |
| Requests from engineers      | free (they arrive) | what a colleague noticed |

The fourth row is the best value in the list and almost nobody uses it.
A query with no click is a reader telling you, in their own words, that
the answer is not there.
EOF
cat inputs.md
```

**Step 2: score on impact and cost, and write down the basis**

```bash
cat > backlog.csv <<'EOF'
item,action,evidence,affected_per_month,effort_hours,basis
Batch size guidance,build,"12 support tickets, 3 repeat asks",40,4,tickets
Rewrite install page,fix,"search: 'install fails' 60/mo no click",300,6,search
Migrate 40 pages to new model,fix,"migration commitment",0,30,commitment
USD schema reference,build,"2 engineer requests",8,20,request
Retire 2.x upgrade guides,retire,"0 views in 6 months, 11 pages",0,2,analytics
Fix 7 stale pages flagged by CI,fix,"review date >365d",25,5,staleness
Tutorial for the agentic toolkit,build,"product launch in 3 weeks",200,16,launch
EOF
column -s, -t backlog.csv
```

**Step 3: rank it mechanically, then look at what moved**

```bash
python3 - <<'PY'
import csv

rows = list(csv.DictReader(open("backlog.csv")))
for row in rows:
    affected = float(row["affected_per_month"])
    effort = float(row["effort_hours"])
    # Deliberately crude: people helped per hour of work. The number is not
    # the decision, it is a way to notice when your instinct disagrees with
    # the evidence and to make yourself say why.
    row["score"] = affected / effort if effort else 0.0

rows.sort(key=lambda r: -r["score"])
print(f"{'item':<34} {'action':<8} {'per mo':>7} {'hrs':>5} {'score':>7}  basis")
print("-" * 86)
for row in rows:
    print(f"{row['item']:<34} {row['action']:<8} "
          f"{row['affected_per_month']:>7} {row['effort_hours']:>5} "
          f"{row['score']:>7.1f}  {row['basis']}")
PY
```

**Step 4: argue with the ranking, in writing**

The ranking is an input, not a decision. This step is the actual skill.

```bash
cat > decisions.md <<'EOF'
# This week

DO  Rewrite install page            (50.0)  highest score, and it is the
                                            first thing every developer touches
DO  Retire 2.x upgrade guides       ( 0.0)  scored zero and I am doing it anyway:
                                            2 hours, removes 11 pages from every
                                            future migration, audit and review
                                            cycle. The score cannot see avoided
                                            future cost.
DO  Batch size guidance             (10.0)  12 tickets is a real number and the
                                            fix is a decision guide, not a page

DEFER  Agentic toolkit tutorial     (12.5)  scored well, but the 200/month is a
                                            forecast rather than a measurement.
                                            Revisit when the launch date is firm.
DEFER  Migrate 40 pages             ( 0.0)  a commitment with no measured impact.
                                            Renegotiate the deadline rather than
                                            spending 30 hours on it this month.
DEFER  USD schema reference         ( 0.4)  20 hours for 8 people. Ask the two
                                            requesters whether a 2-hour decision
                                            guide would do instead.

NOTE  Staleness items scored 5.0 and are genuinely ambiguous: a stale page is
      a risk, not a measured harm. Doing them when they are cheap.
EOF
cat decisions.md
```

**What you built.** A ranking, and a written record of the three places you
overrode it. The overrides are the deliverable. A score nobody argues with is a
score nobody is using; **the point of making it explicit is to make the
disagreements explicit too**, so that next quarter you can tell whether your
instincts were better than the number.

Note the retire item: it scored zero and was done anyway, because the scoring
function cannot see avoided future cost. That is a known limitation written down
rather than a flaw in the method.

## Reference

### The three actions

| Action | When | Common mistake |
|---|---|---|
| **Build** | A gap with measured demand | Building for forecast demand |
| **Fix** | Existing content failing readers | Fixing by staleness date rather than by harm |
| **Retire** | Content with no readers, or superseded | Never doing it, so the corpus only grows |

### Why retire is load-bearing

Every page you keep costs something forever, and the costs are invisible
individually:

| Cost of a page nobody reads | Paid by |
|---|---|
| It appears in search results and in retrieval | Every reader who gets it instead of the right page |
| It is included in every audit and migration | You, repeatedly |
| It must be reviewed to stay in compliance with the model | The review cycle |
| It dilutes [llms.txt](llms-txt.md) and the [chunk](chunking.md) corpus | Every assistant answer |
| It can be found and followed, and be wrong | A reader, expensively |

The fourth row is new and is the one worth raising with your team. In a corpus
packaged for retrieval, **a stale page is not merely unread, it is competing**.
That is a materially stronger argument for retirement than it was five years
ago.

### What each input is good and bad for

| Input | Good for | Misleads about |
|---|---|---|
| Page views | Demand | Satisfaction. A heavily viewed page may be heavily re-read because it is bad |
| Support tickets | Real failures | Only covers people who asked. Most do not |
| Repeat questions | Documentation gaps | Biased toward whoever is loudest in a channel |
| [Zero-click](search-log-analysis.md) searches | Gaps in the reader's words | Volume is low, so weak on frequency |
| Staleness | Risk | Harm. An old page about something stable is fine |
| Engineer requests | What a colleague noticed | Impact. Usually reflects their week |

### Honest limits of scoring

| Limit | Consequence |
|---|---|
| Affected-per-month is usually a guess | The ranking is precise about imprecise inputs |
| It cannot see avoided future cost | Retirement and tooling always score badly |
| It cannot see strategic commitments | A launch has value a ticket count does not capture |
| It optimizes for the readers you have | Not the readers a new capability might attract |
| Effort estimates are wrong | And wrong in the optimistic direction |

A scoring function that is treated as a decision is worse than no scoring
function, because it launders judgment as arithmetic. Treated as a prompt for
disagreement, it is useful.

## Building it for real

The golden path ranks a handful of items with clean inputs, one decision maker
and no history. A real backlog has hundreds of items, inputs that disagree,
stakeholders who outrank you, and a product that changes before the ranking is
finished. These are the questions that come up, with the answer this guide would
give.

**Cadence: how often should the backlog be ranked?** Rank fully once a quarter
and adjust weekly. The quarterly pass sets the basis and the reserved capacity;
the weekly look only moves items whose evidence changed, such as a ticket spike
or a failing check. Reranking everything every week produces churn, and readers
gain nothing from a list that reorders itself.

**Capacity: how should time be split across kinds of work?** Reserve it in fixed
shares before scoring. A reasonable starting split is about half for the scored
backlog, a quarter for launch work tied to the release calendar, and the rest
for maintenance and retirement. Adjust the shares from what last quarter
actually consumed, not from what was planned.

**Inputs: what do you do when the evidence disagrees?** Prefer the input closest
to a reader failure. A support ticket, a failed [time to first
success](time-to-first-success.md) test or a wrong AI answer outranks a page
view count, which outranks a staleness date. When two strong inputs disagree,
the disagreement is itself the finding, and a short investigation belongs on the
backlog.

**Stakeholders: how do you handle a senior request that scores low?** Show the
comparison, not a refusal. Put the request next to the item it would displace,
each with its basis and effort, and ask the requester to choose. If they choose
theirs, do it and record the reason in the override column; that record is what
keeps the next conversation honest.

**Small requests: does every typo fix need scoring?** No. Set a threshold, such
as under an hour of work with no review risk, below which items are done as they
arrive or batched weekly. Scoring them costs more than doing them, and a fast
path for small fixes keeps engineers sending them.

**Ownership: who has the final say on the order?** The documentation lead owns
the ranking, and the product owner can override it with a recorded reason.
Shared ownership of the list means nobody owns it. Publishing the list where
requesters can see it does more for trust than any meeting.

**Retirement: how do you get retirement work done when it never scores well?**
Give it a standing share of capacity and a policy, not a score. [Content
lifecycle](content-lifecycle.md) criteria decide which pages are candidates; the
reserved time decides that some of them actually go each quarter. Report the
pages retired next to the pages written, so the work is visible.

**Measuring the method: how do you know prioritization is helping?** Compare the
top items you shipped last quarter against the signal that put them there. If
repeat questions on a topic fell after the fix, or zero-result searches stopped,
the ranking chose well. If nothing moved, either the input was wrong or the fix
was, and both are worth knowing before the next quarter's ranking. [Docs
analytics](docs-analytics.md) supplies the before and after.

## Explaining it to your team

**How to explain it.** Lead with an override and with retire.
"I score the backlog on people affected per hour of work, and then I write down
where I disagree with the score. Last quarter the highest-value thing I did
scored zero: retiring eleven pages about a version nobody runs. Two hours, and
it removed them from every future audit and from the retrieval corpus, where
they were competing with the current pages."

**The follow-up is "how do you say no to a senior person",** and it is the real
question. The answer that works is to make the comparison explicit rather than
the refusal. You do not say no; you show the two items and what each is based
on, and ask which they want. "This is 20 hours for 8 people, and this is 6 hours
for 300 based on search data. I can do the first if it matters more for a reason
the data cannot see." That reframes it from your judgment against theirs to a
choice they are making with information.

**The tradeoff to name.** Evidence-based prioritization systematically
underweights new things. Every input you can cheaply measure is about the
readers you already have and the content that already exists, so a strict
reading of the data never builds documentation for a capability that has not
shipped. That is exactly backwards for
[release readiness](release-readiness.md), where the whole point is being ready
before demand exists. The resolution is to carve out capacity for launch work
*outside* the scored backlog, rather than trying to score a forecast, because a
forecast dressed as a measurement corrupts the whole exercise.

**One sharper point.** The most valuable prioritization move in this field is
usually not choosing between backlog items at all, it is noticing that several
items share a cause and that the cause is fixable once. Four tickets about four
pages being out of date is not four fix items; it is one
[freshness monitoring](freshness-monitoring.md) item. That is
[the systems mindset](systems-mindset.md) as a prioritization technique, and it
is how a backlog starts shrinking instead of being triaged forever.

## Putting it into practice

**The work product.** A ranked backlog with a basis column and a written record of
the overrides. One page, and it ends most priority arguments before they start.

**Three things to do, in order:**

1. **Export your zero-click search queries** for any documentation site you can
   access. It takes ten minutes, almost nobody does it, and the list is readers
   telling you the gaps in their own words.
2. **Find something to retire.** Pages with no views in six months, or
   documentation for a version out of support. Propose it with the costs from
   the table above, including the retrieval-competition argument.
3. **Score a real backlog and write down your three overrides.** The overrides
   are the artifact. A ranking is arithmetic; knowing when to ignore it is the
   job.

**How to tell it is working.** Anyone can say they are data-driven. A backlog with
a basis column, and a documented case where the team did the thing that scored
zero and said why, means evidence is being used without being hidden behind.

### How this would be demonstrated elsewhere

Prioritization needs a backlog with competing claims on it and someone who can
be overruled. A repository with one author has neither, so what is here is the
reasoning and not the decisions.

**What you need.** A real backlog, a source of demand data, and at least one
stakeholder who wants something different from what the data says.

**What a learner would do.** Take your next ten documentation tasks and give
each a basis column: the ticket count, the search volume, the failing check, or
"someone asked". Then rank by basis and compare with the order you would have
chosen anyway.

**What you would see.**

| Observation | Typical | What it tells you |
|---|---|---|
| Tasks with a measurable basis | Fewer than half | The honest starting point |
| Tasks whose basis is "someone asked" | The largest group | Not illegitimate, but it should be labeled |
| Agreement between the data order and your instinct | Partial | Where it disagrees is the interesting part |
| Tasks you did anyway, against the data | Some, and that is fine | Say why, in the column |

The fourth row is the one that matters. Anyone can say they are data-driven;
the specific record is a backlog where one item scored zero, was done anyway,
and carries the reason.

**Why it does not commit.** A ranked backlog is a snapshot of an argument. The
value is in having held the argument and recorded the exception,
and that is a document in someone else's planning tool.

## Further reading

Each source was opened and checked on 30 November 2026.

- [RICE: Simple prioritization for product
  managers](https://www.intercom.com/blog/rice-simple-prioritization-for-product-managers/),
  Sean McBride, Intercom, 2018. The origin of the reach, impact, confidence and
  effort score, with a clear warning that the score informs the decision rather
  than making it.
- [WSJF](https://framework.scaledagile.com/wsjf), Scaled Agile, last updated 2026.
  The weighted shortest job first method, which divides cost of delay by
  job size; useful for thinking about launch work, where waiting has a cost a
  ticket count cannot show.
- [How do You Prioritize Content Work? Here's What We Did for Team Foundation
  Content](https://devblogs.microsoft.com/devops/how-do-you-prioritize-content-work-heres-what-we-did-for-team-foundation-content/),
  Allen Clark, Microsoft, 2011. A documentation team's worked example of scoring
  a large content backlog by task importance and content impact, then reviewing
  the ranking by hand.
- [Managing large documentation
  projects](https://idratherbewriting.com/learnapidoc/docapis_managing_doc_projects.html),
  Tom Johnson, I'd Rather Be Writing, 2026. Practical advice from an API
  documentation writer on ranking projects against strategy, breaking them into
  small tickets and fitting them to sprint capacity.

## Related

- [Repeat-question analysis](repeat-questions.md), the highest-signal input
- [Retiring content](content-retirement.md), the mechanics of the third verb
- [Documentation analytics](docs-analytics.md), where most inputs come from
- [A systems mindset](systems-mindset.md), finding the shared cause behind several items
