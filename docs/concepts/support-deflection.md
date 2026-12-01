---
title: Support deflection
summary: "The deflection a corpus is capable of is measurable without a single ticket; the deflection it achieved is not measurable without a controlled comparison nobody runs."
description: "The deflection a corpus is capable of is measurable without a single ticket; the deflection it achieved is not measurable without a controlled comparison nobody runs."
diataxis: explanation
audience: developer
concept: support-deflection
tags: [meas, core]
---

# Support deflection

*The deflection a corpus is capable of is measurable without a single ticket; the deflection it achieved is not measurable without a controlled comparison nobody runs.*

`core` · difficulty 2 · 3h

> Measuring how much support load and onboarding time self-service content removes.

**Prerequisites:** [Documentation analytics](docs-analytics.md)

**Leads to:** [Repeat-question analysis](repeat-questions.md)

## What it is

A question that documentation answered, so nobody had to answer it again. The
claim is a counterfactual: this ticket would have been filed and was not, which
is a statement about an event that did not happen, and that is why the metric is
so often reported badly.
It is one of the outputs of [turning developer feedback into changes](developer-feedback-loops.md).

The useful move is to split it in two. **Deflection capability** is whether the
corpus contains the answer and hands it over when asked, which is a property of
the documentation and measurable today with no audience. **Deflection achieved**
is whether support volume actually fell because of it, which is a property of
the world and needs a comparison almost nobody sets up.

## Overview

Support costs money per question, and documentation can answer a question
without costing anything per reader. Deflection is the name for that saving: a
question the documentation answered, so nobody had to answer it in a ticket, a
chat or a call. It is the outcome that ties documentation most directly to a
budget line, which is why teams are funded on it and why it is so often
overstated.

The idea comes from the support industry's move toward self-service. Support
organizations noticed that most customer demand never reaches an assisted
channel at all, and that the knowledge used to solve cases could be published
and reused. The Knowledge-Centered Service practices, maintained by the
Consortium for Service Innovation, built that into a method. The same body's
guidance on measuring self-service is candid that page views, searches and
sessions do not map neatly to issues resolved, and that not every successful
self-service visit is a ticket avoided.

**The core difficulty is that deflection is a counterfactual.** It claims a
ticket would have been filed and was not, which is a statement about an event
that did not happen. You cannot count it directly. You can only infer it from a
comparison, and the comparison is usually missing. That is why this page splits
the idea in two.

**Deflection capability is a property of the corpus.** Does the documentation
contain the answer, and does it hand that answer over when asked? Both halves
can be checked today with a [golden set](retrieval-evaluation.md) of questions
and no audience: *answerable* means the facts are somewhere in the corpus, and
*findable* means the right page comes back first. The gap between the two is the
most useful number on the page, because it identifies questions that more
writing will not fix. Those need better ranking, better structure, or the
reader's word on the page, which is the subject of [repeat-question
analysis](repeat-questions.md).

**Deflection achieved is a property of the world.** Did support volume actually
fall because of the documentation? Answering that needs a baseline and a
comparison that holds other causes still. Releases, traffic growth, triage
policy, product fixes and seasonality all move ticket volume, often further than
a documentation change does. The rigorous answer is a controlled experiment,
such as a staged rollout where some users see the new page and others do not
yet. Cheaper approaches, such as reporting a rate per active user or tagging
tickets with whether the asker saw the page, remove some confounds and should be
named as what they are.

**Proxies fill the space between the two.** Zero-result searches show content
gaps with high reliability. Search volume for a topic is directional.
Helpfulness widgets and page views say very little about resolution. The
practical skill is to report each figure under its real name: a capability
figure labeled as capability, a proxy labeled as a proxy, and an achieved figure
only when a comparison supports it. A before-and-after ticket chart with nothing
controlled is the most common artifact in this area and supports no causal
claim.

**Weighting is the other limit.** A golden set counts every question once, but
real demand is uneven: one question may be asked hundreds of times a month and
another twice. Frequency comes from [search logs](search-log-analysis.md) or a
ticket queue, and without it a capability figure is a ceiling on a sample, not a
forecast of savings.

**For documentation work, the value is in what the split lets you say.** It lets
a team report a real, reproducible number today without claiming more than it
knows, and it turns the request "prove docs reduce support" into a concrete plan
for the instrumentation that would. It also points the work in the right
direction, because a content gap needs a writer and a retrieval gap needs a
sentence, a heading or a ranking fix. [Documentation
analytics](docs-analytics.md) supplies the instruments, and the support team
supplies the queue that makes the achieved half measurable.

## How this applies to your role

This matters because deflection is the one documentation outcome that converts directly into money,
which makes it the number a documentation team is funded by and the number it is
most tempted to overstate.

State the goal carefully, as measurable reductions in support load. Not
"fewer tickets", which any release can produce by shipping fewer features, and
not "a self-service portal", which is an artifact rather than an outcome. The
word doing the work is *measurable*, and the honest answer in most organizations
is that nobody has the baseline to measure against.

So the professional skill here is less about raising the number than knowing
which half you are reporting, and saying so.

## The golden path

Measure the deflection a corpus is capable of, using no tickets, no analytics
and no audience. About twenty-five minutes. The method is the point: it turns a
counterfactual into two properties you can check.

**Step 1: separate answerable from findable**

A question becomes a support ticket for one of two quite different reasons. The
documentation does not contain the answer, which is a content gap. Or it
contains the answer and did not surface it, which is a retrieval gap. Those need
opposite responses, and the ticket looks identical either way.

Both are checkable against a [golden set](retrieval-evaluation.md):

```python
whole = "\n".join(p.read_text() for p in Path("docs").rglob("*.md")).lower()

for case in cases:
    answerable = all(t.lower() in whole for t in case.must_contain)
    hits = index.search(case.question, limit=1)
    findable = bool(hits) and hits[0].source == case.expect_source
```

**Step 2: run it**

```
  the answer exists somewhere in the corpus:   20/20
  the right page is returned first:            14/20
  answerable but not findable:                  6/20
```

```
  deflection ceiling      100%   every question is answered by the corpus
  findable first           70%   the reader is handed the right page
  avoidable support load   30%   of these questions
```

**Six of twenty questions have an answer in the documentation that the
documentation will not give you.** Those are the tickets worth caring about,
because each one is a reader who would have been deflected by better ranking or
better wording rather than by more writing.

The content gap is zero here, which is unusual and is an artifact of the golden
set having been written from the corpus. On a real corpus with real queries that
row is the interesting one, and it is the only row that calls for writing.

**Step 3: notice what the number is not**

Thirty-five percent avoidable load is a statement about twenty questions chosen
by the author of the corpus. It is not a prediction about ticket volume, for
three reasons worth saying out loud:

```
the sample is 20 cases, author-written          one case is five points
no case is weighted by how often it is asked    all twenty count equally
no ticket queue exists for this project         nothing to validate against
```

Real deflection weights each question by frequency, and frequency comes from
[search logs](search-log-analysis.md) or a ticket queue. An unweighted golden
set treats a question asked four hundred times a month and one asked twice as
equally important, which is exactly the error that makes documentation backlogs
look nothing like support backlogs.

**Step 4: the comparison that would measure the other half, and why it is rare**

To claim deflection achieved you need tickets on a topic before a page existed
and after, with everything else held still. In practice everything else moves:

```
release cadence     a quieter quarter lowers tickets with no docs change
traffic             more users raise tickets while deflection improves
support policy      a new triage rule reclassifies tickets out of the category
product changes     the feature that generated the tickets was fixed
seasonality         enterprise support volume is not flat across a year
```

Each of those moves ticket volume by more than a documentation page does. A
before-and-after chart with none of them controlled is the standard artifact in
this area, and it supports no causal claim at all.

What does work, in rough order of rigor:

- A staged rollout, where the page is reachable for some locales or plans
  before others. This is the only option that gives you a control group.
- Tagging tickets with whether the asker had seen the page.
- Reporting the *rate* per thousand active users rather than the count.
- Instrumenting documentation search for the question and reporting that query
  volume moved. Cheapest and most honest, as long as you call it what it is: a
  deflection *proxy*, not a deflection.

**What you built.** A deflection ceiling and a findable-first figure from a corpus
with no audience, a content gap separated from a retrieval gap, and an explicit
list of the confounds that make the other half unclaimable.

## Reference

### The two halves

| | Deflection capability | Deflection achieved |
|---|---|---|
| Property of | The corpus | The world |
| Needs | A golden set | A controlled comparison |
| Measurable today | Yes | Almost never |
| Moves when | You write or rank better | Anything at all happens |
| Honest claim | "30% of these questions are avoidable" | "We do not have the baseline" |

Reporting the left column in the right column's language is the overstatement to
avoid, and it is close to universal.

### Why a ticket arrived, and what each cause needs

| Cause | Detected by | Fixed by |
|---|---|---|
| The corpus lacks the answer | The answerable check fails | Writing |
| The answer exists, ranked badly | The findable check fails | [Ranking or vocabulary](repeat-questions.md) |
| The answer exists, phrased in house terms | [Grounding](grounding.md) fails on the right page | One sentence, usually |
| The reader never searched | Nothing in the corpus | Support workflow, not docs |
| The reader did not trust it | Nothing in the corpus | [Freshness](freshness-monitoring.md) signals, examples |
| The answer is wrong | A reader complaining | [Code-sample validation](code-sample-validation.md) |

The first three are a documentation role's work and are separable by
measurement. The last three are the ones usually blamed and mostly are not
documentation problems, which is worth having evidence about before that
conversation rather than during it.

### Proxies, and how much to trust them

| Proxy | Trust | Why |
|---|---|---|
| Deflection ceiling from a golden set | High, for capability | Deterministic and reproducible |
| Zero-result searches | High, for gaps | A reader looking for something absent |
| Search query volume for a topic | Medium | Directional, confounded by traffic |
| Ticket rate per active user | Medium | Controls the biggest confound cheaply |
| Page views on the answer page | Low | A view is not a resolution |
| "Was this helpful?" | Very low | Measures mood |
| Ticket count, uncontrolled | None | Moves for a dozen unrelated reasons |

### What to say when asked for the number

| Asked | Answer |
|---|---|
| "How much did docs reduce support?" | The capability figure, and that achieved needs a baseline |
| "Can we get that baseline?" | Yes: tag tickets, or stage the rollout |
| "Just give me a percentage" | The capability figure, labeled as capability |
| "Our competitor claims 40%" | Ask what they controlled for |

## Building it for real

The golden path measures capability on twenty author-written questions with no
ticket queue, no audience and no money at stake. A real deflection program has a
support organization, a finance team asking for a number, real ticket data and
confounds everywhere. These are the questions it has to answer, with the answer
this guide would give.

**Baseline: what do you need before you can claim anything?** At least one full
quarter of ticket data with a consistent category or tag for the topic, and the
active-user count for the same period. Agree the category definitions with
support before the documentation change ships, because a taxonomy changed
afterward makes the comparison meaningless.

**Attribution: how do you connect a ticket to the documentation?** Ask in the
ticket form which pages the user read, or capture the documentation pages viewed
in the session that led to the ticket, if your privacy review allows it. Tag
each ticket as content gap, retrieval gap, or not a documentation problem during
triage. That three-way tag is the cheapest high-value instrumentation in this
area.

**Experiment design: how do you get a real comparison?** Stage the rollout.
Release the new or rewritten page to one locale, plan or product area first, and
compare ticket rates on that topic against the groups that have not received it
yet. If staging is impossible, compare against a similar topic that did not
change, and say that this is weaker evidence.

**Reporting: what number goes to leadership?** The capability figure, labeled as
capability, plus the trend of the ticket rate per thousand active users for the
topics you changed. Never convert either into dollars saved without the
controlled comparison. If asked for one percentage, give the capability figure
and the sentence explaining what it is not.

**Weighting: how do you rank which gaps to close first?** Weight each golden-set
question by how often it is actually asked, from support tags or [search
logs](search-log-analysis.md). Then close the highest-frequency
answerable-but-not-findable questions first, because they are the cheapest
deflection available. [Prioritizing documentation work](docs-prioritization.md)
covers the rest of the queue.

**Channels: what about deflection through an AI assistant?** Treat the
[assistant](ai-assistants.md) as a separate channel with its own capability
measure: grounded answers on the same golden set, measured as [AI answer
quality](ai-answer-quality.md). Log when a conversation ends in a ticket. A
confident wrong answer that prevents a ticket is not deflection; it is a
deferred and more expensive ticket.

**Ownership: who owns the deflection number?** Support owns ticket volume and
the tagging; documentation owns the capability figure and the fixes. Put both in
one shared report with each team's half labeled. A deflection metric owned by
one side alone tends to be either inflated or ignored.

**Durability: how do you keep capability from eroding?** Run the golden set in
CI on every documentation change and every search configuration change, and add
a case for each new repeat question support reports. Capability drops quietly
when pages are renamed or restructured, and the ticket queue notices weeks
later.

## Explaining it to your team

**Lead with the split, because it is the part most people have not separated.**
"Deflection capability is whether the corpus contains the answer and surfaces it
when asked. That is a property of the documentation and I can measure it today
with no audience. Deflection achieved is whether support volume fell, which is a
property of the world and needs a controlled comparison. I report the first and
say plainly that I do not have the second."

**The follow-up is how you measure the first.** Against a golden set, separate
answerable from findable. On mine every question is answered somewhere in the
corpus and the right page comes back first for fourteen of twenty, so six
questions have an answer the documentation will not hand over. Those six are
the deflectable load, and they need better ranking or better wording rather than
more writing, which is a different backlog from the one people expect.

**Volunteer the weakness of your own number.** Twenty author-written cases,
unweighted, so a question asked four hundred times a month counts the same as
one asked twice. Real deflection weights by frequency, and frequency needs
search logs or a ticket queue. Without them the figure is a ceiling rather than
a forecast, and I would rather say that than quote it as one.

**The point to make about the uncontrolled chart.** A before-and-after ticket
graph is the standard artifact here and it supports no causal claim, because
release cadence, traffic, triage policy and seasonality each move ticket volume
further than a documentation page does. The cheapest real improvement is
reporting the rate per thousand active users instead of the count, which
controls the largest confound for no extra instrumentation.

**One sharper point.** The difference between a content gap and a retrieval gap
is invisible in the ticket and decisive for what you do next, and almost no
support taxonomy records it. A corpus that answers everything and surfaces
nothing looks exactly like a corpus with holes in it, and the two call for
opposite work: one needs a writer, the other needs a synonym.

## Putting it into practice

**The work product.** A deflection ceiling computed from your own golden set, with
the answerable and findable columns kept separate.

**Three things to do, in order:**

1. Predict the ratio between answerable and findable for your corpus, write the
   two numbers down, then compute them. Mine were 20 of 20 against 14 of 20, and
   the second is the one that funds work.
2. Take your last ten support tickets and label each as content gap, retrieval
   gap, or not a documentation problem. Ten is enough to discover which of the
   three you have been assuming.
3. Convert any deflection figure you currently report into a rate per active
   user. If the trend reverses, the previous chart was measuring growth.

**How to tell it is working.** The measurement above runs
against `docpack`'s twenty-case golden set and its twelve pages and is
reproducible from the repository: a ceiling of 100 percent, a findable-first figure
of 70 percent, and a gap of six named cases. What does not exist is a ticket
queue, an audience, or any baseline, so nothing here is a claim about support
volume, and the [demonstrated](../demonstrated.md) page records the achieved
half as having no demonstration in either repository.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Self-Service
  Measures](https://library.serviceinnovation.org/KCS/Measuring_Self-Service_Success/30_Self-Service_Measures),
  Consortium for Service Innovation, 2020, revised 2026. The support industry's
  own guidance on measuring self-service, including why activity counts do not
  equal avoided cases and why trending against your own baseline beats an
  absolute figure.
- [KCS v6 Practices
  Guide](https://library.serviceinnovation.org/KCS/KCS_v6/KCS_v6_Practices_Guide),
  Consortium for Service Innovation, v6 released 2016, updated 2025. The method
  behind most support-side knowledge programs, useful for speaking the support
  team's language about capture, reuse and content health.
- [Trustworthy Online Controlled Experiments: A Practical Guide to A/B
  Testing](https://experimentguide.com/), Ron Kohavi, Diane Tang and Ya Xu,
  Cambridge University Press, 2020. The standard reference on running a
  controlled comparison properly, which is what any claim of deflection achieved
  ultimately needs.
- [Search-Log Analysis: The Most Overlooked Opportunity in Web UX
  Research](https://www.nngroup.com/articles/search-log-analysis/), Susan
  Farrell, Nielsen Norman Group, 2017. A practical method for the search-log
  proxies, especially zero-result queries, that supply the frequency weights a
  golden set lacks.

## Related

- [Documentation analytics](docs-analytics.md), the instrumentation this depends on
- [Repeat questions](repeat-questions.md), the step 2 gap examined question by question
- [Retrieval evaluation](retrieval-evaluation.md), where the golden set comes from
- [Search and query log analysis](search-log-analysis.md), what supplies the missing weights
- [AI answer quality](ai-answer-quality.md), the same corpus measured for a different consumer
