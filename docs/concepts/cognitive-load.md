---
title: Cognitive load in technical content
summary: "The mean sentence length is fine on almost every corpus; the per-page maximum and the unprepared cross-reference are what actually cost the reader."
description: "The mean sentence length is fine on almost every corpus; the per-page maximum and the unprepared cross-reference are what actually cost the reader."
diataxis: explanation
audience: developer
concept: cognitive-load
tags: [edu, core]
---

# Cognitive load in technical content

*The mean sentence length is fine on almost every corpus; the per-page maximum and the unprepared cross-reference are what actually cost the reader.*

`core` · difficulty 2 · 3h

> Cutting what a reader has to hold in their head, so they reach first success sooner.

**Prerequisites:** [Instructional design for developers](instructional-design.md)

## What it is

The working-memory cost of following a page. The useful split is into three parts. The **intrinsic** difficulty of the
subject, which you cannot reduce without teaching something easier. The
**extraneous** cost added by the presentation, which is the only part a writer
controls. And the **germane** effort the reader spends actually building a
model, which is the part you want them to have capacity left for.
It is one of the results [learning science](learning-science.md) reduces to practice.

Nearly every documentation complaint that gets reported as "too complicated"
is extraneous load, and nearly every attempt to fix it by adding explanation
makes it worse.

## Overview

A reader following technical content is doing two jobs at once. One is learning
the subject: what a webhook is, why a token expires, how a build is configured.
The other is processing the page: finding the next step, matching a name in the
prose to a name in the code, deciding whether a link matters. Both jobs draw on
the same small working memory. Cognitive load is the name for that shared
budget, and the practical point is that every unit the page spends is a unit the
subject cannot use.

**The idea comes from educational psychology, not from writing advice.** John
Sweller introduced cognitive load theory in the 1980s, and the 1998 paper he
wrote with Jeroen van Merriënboer and Fred Paas set out the version most people
cite. Its premise is an architecture: new information passes through a working
memory that holds only a few elements for a short time, while long-term memory
is effectively unlimited and stores knowledge as schemas. An expert reads a page
easily because schemas let them treat a whole pattern as one element. A novice
has to hold each piece separately, which is why the same page can be trivial for
its author and overwhelming for its reader.

**The theory is best known for its effects, which are design rules with
experiments behind them.** The *worked example* effect says novices learn more
from studying solved problems than from solving them unaided. The
*split-attention* effect says a reader forced to integrate two separate sources,
such as a diagram and a distant legend, pays for the integration. The
*redundancy* effect says that repeating the same information in a second form
can hurt rather than help. Each maps onto a documentation habit: complete code
samples, explanation placed next to the code it explains, and the restraint not
to say everything twice.

**The three-way split on this page is useful vocabulary, and the theory itself
has revised it.** In the 2019 review of twenty years of the theory, Sweller and
his coauthors stopped treating germane load as a separate quantity. They
describe it instead as working memory directed at the intrinsic material rather
than at extraneous processing. That revision supports the practical rule here:
you cannot add germane load by adding material, only free capacity for it by
removing extraneous cost.

**The most important finding for documentation is the expertise reversal
effect.** Guidance that helps a novice, such as worked examples and step-by-step
explanation, can slow down an experienced reader, who has to process material
they no longer need. No single page is low-load for every audience. That is why
this guide separates [tutorials](tutorial-design.md) from reference, sequences
material in [learning paths](learning-paths.md), and treats [learner task
analysis](learner-task-analysis.md) as the step that decides who the page is
for.

**Cognitive load overlaps with several neighbors and differs from each.**
Readability formulas measure word and sentence length across a text and say
nothing about cross-references, split attention or unstated prerequisites.
Usability practice reaches similar conclusions from observing interfaces:
Nielsen Norman Group advises cutting clutter, reusing familiar patterns and
offloading work from the user. Cognitive load theory explains why those rules
work, which makes it easier to apply them to new formats such as interactive
labs or [guided workflows](guided-workflows.md).

**Its limits are real, and they shape how the measurements on this page should
be used.** Load cannot be observed directly. Research instruments are mostly
self-report ratings, secondary tasks or performance differences, and the counts
used here are proxies one step further removed. Most of the experiments used
students in well-structured domains, which resemble a quickstart more than a
design discussion. The theory says which presentation should cost less; only
[assessment](assessment.md) or behavior such as [time to first
success](time-to-first-success.md) shows that it did.

**For documentation work the value is a way to diagnose complaints.** "Too
complicated" can mean the subject is hard, the presentation is costly, or the
reader lacks a prerequisite. Each has a different fix: a smaller first subject,
an edit, or a prerequisite line. A team that can name which one it is dealing
with stops answering every complaint by adding explanation, which is the
response that most reliably makes the load worse.

## How this applies to your role

This matters because "a developer reaches a working result in fifteen minutes" is a claim
about working memory, not about word count.

A reader following a [quickstart](quickstarts.md) is holding several things at once: what they
are trying to achieve, where they are in the sequence, what the last command
printed, which of three similar-looking names they are supposed to use, and
whether the thing that just appeared on screen is a problem. Every item the
page adds to that stack is taken from the capacity they need for the actual
subject. Exceed it and they do not report confusion, they close the tab, which
is why this shows up in [time to first success](time-to-first-success.md) as a
drop-off rather than as feedback.

## The golden path

Measure load on a real corpus, discover that the summary statistic is useless,
and find a worse problem the summary statistic hides. About thirty minutes.

**Step 1: the obvious measurement**

```python
sents = []
for c in complete:
    prose = prose_of((docs / c.page).read_text())
    sents += [len(s.split()) for s in SENT.split(prose) if len(s.split()) >= 3]
```

```
sentences: 4847   mean 19.6 words
longest sentence per page: mean 50   max 103 (tutorial-design)
```

(Steps 1 to 3b record runs over 82 and then 106 pages, kept because each one
exposed a defect. Step 4 onward is the corpus as it stands, at 120 pages.)

A 103-word sentence would be remarkable. Look at it:

```
103 | The architectural ordering, eight steps, output only at the end:
      mkdir sync && cd sync python3 -m venv .venv && source .venv/bin/activate
      pip install widget click mkdir src tests cat > src/config.py <<'EOF' ...
```

That is a shell session. The prose extractor had re-implemented fence
detection as a toggle, and the page opens a four-backtick fence containing
heredocs, so the toggle closed early and treated the commands as a sentence.

The repository already contained a correct fence parser, written precisely
because this problem is harder than it looks. The audit did not use it.

**Step 2: the same measurement, using the parser that already existed**

```python
from fieldguide.fences import fence_spans, heredoc_body_lines
lines = text.splitlines()
skip  = heredoc_body_lines(lines)
incode = {n for sp in fence_spans(lines, skip=skip)
            for n in range(sp.open_line, sp.close_line + 1)}
```

```
sentences: 5341   mean 16.7 words   median 15
longest sentence per page: mean 46   max 66 (reading-code-to-verify)
```

Every figure moved, and the sentence count went **up** by 494, because the
broken version had been swallowing real prose into pseudo-sentences as well as
inventing them. An audit that re-implements a solved problem inherits exactly
the bug the solution exists for.

**Step 3: the summary statistic is fine and it is useless**

The original run, when the corpus held 7,178 sentences rather than today's
19,393:

```
mean 17.1 words, median 15
sentences over 45 words: 95 of 7178 (1.3%)
```

By any style guide that is a healthy corpus. Now count pages rather than
sentences:

```
pages whose longest sentence exceeds 35 words: 100/106
pages whose longest sentence exceeds 45 words:  59/106
pages whose longest sentence exceeds 60 words:   6/106
```

**One and a third percent of the sentences, and more than half the pages.**
Those two rows describe the same data, and only the second one describes the
reader's experience, because a reader does not meet a corpus average. They meet
one page, and on 59 of 106 pages they meet a sentence they have to read twice.

The actionable metric is the per-page maximum. A mean is a measurement of the
corpus; a maximum is a measurement of the worst moment a reader has, and load
failures are worst-moment failures.

**Step 3a: part of that number was the splitter**

Acting on the figures above turned up a defect in the thing that produced them,
which by now is the expected order of events in this corpus.

The sentence boundary was a terminator followed by an optional closing quote or
bracket, then whitespace. This corpus ends dozens of sentences in **bold**, so
`.**` was not a boundary and every bolded sentence was silently joined to the
one after it. Three of the six "sentences over 60 words" were two sentences
with a `.**` between them, and the over-45 sentence count fell from 111 to 56
the moment the class was widened to include markup.

```
                                  before   after the fix   after editing
sentences over 45 words              111             56              33
pages whose longest exceeds 45        59             43              27
pages whose longest exceeds 60         6              5               0
longest sentence in the corpus        71             71              50
```

The 111 in that first column and the 95 above it are the same measurement at
two different times: the corpus kept growing between them. The page counts are
the stable comparison, which is the argument for the per-page maximum made
twice over.

The editing pass is real work and it moved the middle column to the right one.
The splitter fix moved the left column to the middle without touching a word of
prose. Both are in the table because publishing only the second would make the
editing look twice as effective as it was.

**Step 3b: the metric has a hole, and measuring it closed it**

A list item is not a sentence, so the prose measurement excludes list items.
That exclusion is also a loophole: a 70-word sentence becomes compliant the
moment somebody puts a hyphen in front of it, and the reader is no better off
unless the content was genuinely a list.

Four of the five worst sentences here *were* genuinely lists, and converting
them to bullets is the right edit for a reader. It is also an edit that removes
them from the metric rather than improving them, and those two facts are
independent. So `fieldguide audit` now reports the longest sentence *inside*
list items alongside the prose figure:

```
    in list items: longest mean 21, max 35
                   45+ on   0/120 pages
```

No list item in this corpus hides a long sentence, which is worth knowing
rather than assuming. The first version of that measurement counted each
item's total words and reported an 81-word item, which was four short sentences
in a proof task and not a readability problem at all. Sentences inside items
are the comparable unit; item length is not.

**Step 4: the cost nobody measures**

Sentence length is the cheap half. Count what a page asks the reader to hold
by way of cross-references:

```
distinct concepts linked per page: mean 6.5   max 15 (systems-mindset)   min 4
```

Then ask whether those links point at anything the reader has been prepared
for. For each [learning path](learning-paths.md), classify every link on its
pages as backward (already read), forward (later in this path), or off-path:

```
  first-week              backward   9  forward  14  off-path  57
  prove-it                backward  22  forward  20  off-path  66
  content-architect       backward  21  forward  24  off-path  62
  docs-engineer           backward  37  forward  31  off-path  49
  reference-and-releases  backward   6  forward   7  off-path  32
  knowledgeops            backward  51  forward  38  off-path  57
  answer-engines          backward  13  forward  16  off-path  34
  developer-educator      backward  28  forward  35  off-path  52
  lab-engineer            backward  16  forward  13  off-path  32
  writer-who-builds       backward  16  forward  16  off-path  84
  prove-the-outcomes      backward  18  forward  15  off-path  37
  domain-context          backward   9  forward   7  off-path   8
```

```
backward 246   forward 236   off-path 570
links pointing at material the reader has not read: 77%
```

Twelve paths, where this measurement first ran over seven and then nine. The
per-path rows moved each time, because paths were added and pages gained
cross-references, and the ratio moved by one point, from 76 to 77 percent.
That is the useful thing about a ratio: it is the shape of the corpus rather
than its size, and it is why that figure is the one quoted elsewhere.

On `first-week`, a reader meets 80 concept links and **nine** of them point at
something they have already read. The other 71 are an invitation to leave, each
one carrying a small decision: is this a prerequisite I am missing, or an
aside?

That decision is pure extraneous load, and it is invisible to every readability
measure. The corpus reads well sentence by sentence and asks its readers to
make seventy-one unnecessary judgments on that one path.

**Step 5: what to do about each half**

The sentence half is a straightforward editing job against a per-page maximum.
The six pages over 60 words took an afternoon, and there are now none.

The link half is not fixed by linking less. A guide whose pages do not
cross-reference is a worse guide. It is fixed by making the *kind* of link visible, so the reader's decision is
made for them. A prerequisites line is a link you must follow. A "related"
list at the foot is a link you may ignore. An inline link is neither, which is
why the inline ones generate the load.
This corpus has the first two and uses inline links for both jobs as well,
which is the finding.

**What you built.** A load measurement that uses the corpus's own fence parser,
a per-page maximum that replaced a useless mean, and a cross-reference census
showing 77 percent of links point at unread material.

## Reference

### The three loads, and what moves each one

| Load | Source | Lever |
|---|---|---|
| Intrinsic | The subject's real difficulty | Teach a smaller subject first |
| Extraneous | Presentation | Everything on this page |
| Germane | Model-building | Protect capacity for it |

The common mistake is attacking intrinsic load by adding explanation, which
raises extraneous load and leaves less room for germane effort. The reader
reports the same confusion about a longer page.

### Extraneous load, by source

| Source | Shows up as | Measured by |
|---|---|---|
| Long sentences | Re-reading | Per-page maximum, not the mean |
| Unprepared cross-references | A decision per link | The backward/forward/off-path census |
| Split attention | Scrolling between code and its explanation | Code and prose adjacency |
| Near-identical names | Using the wrong one | A [terminology inventory](terminology-drift.md) |
| Unstated prerequisites | Failure three steps later | [Cold-start testing](coldstart-testing.md) |
| Options presented before a default | Paralysis at step 1 | Counting choices before first success |
| Output not shown | Uncertainty whether it worked | Expected output per command |

The last two rows are the highest-yield fixes in most quickstarts and neither
is a writing problem.

### Why the mean misleads

| Statistic | Describes | Useful for |
|---|---|---|
| Mean sentence length | The corpus | Reporting |
| Median | The corpus | Reporting |
| Per-page maximum | The reader's worst moment | Editing |
| Count of pages over a threshold | The size of the job | Planning |
| Percentage of sentences over it | Nothing a reader experiences | Reassuring yourself |

Load failures are worst-moment failures, so every statistic worth acting on is
a maximum or a count of pages, never a central tendency.

### Chunking, and its limit

Breaking a long procedure into named steps genuinely reduces load, because the
reader can discard the contents of a completed step and keep only its name.
That is why [golden paths](golden-paths.md) in this guide are numbered and named.

The limit is that chunking only helps when the chunks are independent. Steps
that require holding state from three steps back are not chunked, they are
merely numbered, and the numbering disguises the problem by making the page
look organized.

### What load is not an argument for

| Not | Because |
|---|---|
| Shorter documentation | A page can be long and low-load |
| Removing detail | Detail the reader needs is intrinsic |
| Simplified vocabulary | The real terms are what they will search for |
| Fewer links | The fix is marking their kind, not deleting them |
| One page per idea | Fragmentation adds navigation load |

## Building it for real

The golden path measures one corpus once, with one audit script and one reader
in mind. A real documentation set has several audiences, changes every week, has
many authors, and is read by people who never report confusion. These are the
questions a team that wants to manage load has to answer, with the answer this
guide would give.

**Audiences: how do you serve novices and experts from the same docs?** Separate
the material by job, not by adding layers to one page. Give novices a path with
one default at each decision and expected output after every command, and give
experts reference pages they can scan. Expandable "more detail" sections on a
tutorial look like a compromise and usually bring the expert content back into
the novice's view. [Diataxis](diataxis.md) and [learning
paths](learning-paths.md) are the structures that make the split stick.

**Gates: should the per-page maximum fail a build?** Report it on every pull
request and fail only above a high ceiling, set where no sentence could be
justified. A tight gate produces short, choppy sentences that pass and still
read badly, as the explaining section warns. Put the threshold in [prose
linting](prose-linting.md) and leave the judgment to [docs
review](docs-review.md).

**Drift: how do you stop load creeping back as pages change?** Load grows by
accretion: a warning here, a second option there, an aside for one support
ticket. Track the per-page maximum, the choices before first success and the
cross-reference census over time, and review any quickstart change against them.
A rising trend on a page that has not changed its subject is the signal to edit.

**Cross-references: what link policy keeps the decision off the reader?** Use a
prerequisites line for links the reader must follow first and a related list for
links they may ignore. Keep inline links for terms a reader can safely skip, and
do not link the same page repeatedly within one section. Write the rule into the
[style guide](style-guide.md), so authors do not decide it page by page.

**Code and prose: how do you avoid split attention in samples?** Put the
explanation immediately before or after the code it explains, never in a
separate section. Show the expected output after each command, so the reader
does not hold uncertainty forward. Keep samples runnable and tested through
[code sample validation](code-sample-validation.md), because a sample that fails
adds the heaviest load there is.

**Names: how do you stop near-identical terms costing the reader?** Keep a
single term per concept and check for variants in CI. Two names for one thing,
or one name for two things, forces the reader to hold a mapping in working
memory on every page. [Terminology drift](terminology-drift.md) covers the
inventory and the check.

**Translation and accessibility: does lower load help other audiences?** Yes,
and it is a cheap way to make the case. Short sentences and consistent terms
make [localization](localization.md) cheaper and more accurate. Readers with
cognitive disabilities and readers in a second language benefit most from
removing extraneous load, which is why [accessibility](accessibility.md)
guidance and load guidance agree.

**Evidence: how do you know an edit reduced load for real readers?** Measure
behavior on the page you changed: completion, drop-off at each step and [time to
first success](time-to-first-success.md), before and after. Readability scores
and this page's counts find candidates; they do not prove an effect. Where the
stakes justify it, run a small usability session and watch where readers pause,
using [docs analytics](docs-analytics.md) to pick the page.

## Explaining it to your team

**Lead with the three-way split, briefly.** "Intrinsic load is the subject,
extraneous load is the presentation, germane load is the reader actually
building a model. Only the middle one is mine, and most attempts to reduce the
first by adding explanation increase the second. 'Fifteen minutes to a working
result' is a claim about working memory, not about word count."

**The follow-up is how you measure it, and this is where to bring the
numbers.** Mean sentence length on my corpus is 16.0 words, which is healthy
and useless. A reader never meets an average, so the metric I act on is the
per-page maximum: 59 of 106 pages once carried a sentence over 45 words and six
carried one over 60. After an editing pass, 27 pages and none, and today 43 of
120 with none over 55, after the overview and further-reading
sections roughly doubled the prose. The honest part
of that story is that fixing the sentence splitter accounted for as much of the
improvement as the editing did, because it had never treated a sentence ending
in bold as a sentence ending.

**The stronger half, if there is time for one more thing.** I classified every
cross-reference by whether the reader had reached it yet, and 77 percent of
links point at material they have not read. On the first-week path, nine links
of 80 point backwards. Each of the other 71 is a decision about whether
something is a missing prerequisite or an aside, which is invisible to every
readability score. The fix is not fewer links, it is making the kind of link
visible, because a prerequisites line and a "related" footer make the decision
for the reader and an inline link does not.

**The tradeoff to name.** Load is a model, not a measurement, and the
numbers above are proxies for something nobody can observe directly. A page
with a 60-word sentence may be perfectly clear and a page of short sentences
may be unreadable. The measurements earn their place by finding candidates
quickly, and the reading still has to happen; treating any of them as a gate
produces staccato prose that scores well.

**One sharper point.** My own load audit was wrong, and wrong in the way this
whole area is wrong: it re-implemented fence detection as a toggle, so a page
with four-backtick fences and heredocs leaked a shell session into the prose
and reported a 103-word sentence. The repository already contained a correct
fence parser. The corrected run moved every figure and found 494 *more*
sentences, because the broken version had been merging real prose too. An audit
that re-implements a solved problem inherits the exact bug the solution exists
for.

## Putting it into practice

**The work product.** A per-page maximum sentence length and a cross-reference
census over a corpus you own, both computed with that corpus's own parser.

**Three things to do, in order:**

1. Measure the per-page maximum sentence length on your docs, then read the
   three worst sentences out loud. The measurement takes five minutes and the
   reading is what convinces anybody.
2. Take your shortest learning path and classify every link on its pages as
   backward, forward or off-path. The ratio will be worse than you expect.
3. Open your quickstart and count the choices it presents before the reader's
   first success. Each one is extraneous load at the worst possible moment.

**How to tell it is working.** Every figure in steps 2
through 4 comes from `fieldguide audit`, a committed subcommand rather than a
script that was thrown away, so a reader can run it and get these numbers.
`fences.py` is the parser it uses, and it exists because the naive version was
wrong three times; `tests/test_audit.py` holds a fixture for each of those
three failures, including the nested fence that leaked a shell session into the
prose.

What the guide does *not* have is any evidence that lowering these numbers
improved comprehension for a real reader, which would need
[assessment](assessment.md) and a population. The
[demonstrated](../demonstrated.md) page records this as `partial` on exactly
that split: the instrument is demonstrated, the effect is not.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Cognitive Architecture and Instructional
  Design](https://link.springer.com/content/pdf/10.1023/A:1022193728205.pdf),
  John Sweller, Jeroen J. G. van Merriënboer and Fred G. W. C. Paas, Educational
  Psychology Review, 1998. The classic statement of the theory: the memory
  architecture and the instructional effects derived from it. Read it for the
  worked example, split-attention and redundancy effects.
- [Cognitive Architecture and Instructional Design: 20 Years
  Later](https://core.ac.uk/download/237588613.pdf), John Sweller, Jeroen J. G.
  van Merriënboer and Fred Paas, Educational Psychology Review, 2019. The
  authors' own review of two decades of development, including the expertise
  reversal effect and the revised view of germane load.
- [Minimize Cognitive Load to Maximize
  Usability](https://www.nngroup.com/articles/minimize-cognitive-load/), Kathryn
  Whitenton, Nielsen Norman Group, 2013. A short practitioner's version for
  interfaces: cut clutter, use familiar patterns and offload work from the user.
  Useful for explaining the idea to a product team.

## Related

- [Instructional design for developers](instructional-design.md), the commitments this serves
- [Learning paths and curriculum](learning-paths.md), where the cross-reference census comes from
- [Tutorial design](tutorial-design.md), chunking and sequencing at page level
- [Time to first success](time-to-first-success.md), where exceeded load shows up as a number
- [Cold-start testing](coldstart-testing.md), the unstated-prerequisite half
