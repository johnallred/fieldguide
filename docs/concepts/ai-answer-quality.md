---
title: Measuring AI answer quality
summary: "Retrieval quality is a ceiling on answer quality, and when a wider context window stops helping, the failures left are vocabulary rather than ranking."
description: "Retrieval quality is a ceiling on answer quality, and when a wider context window stops helping, the failures left are vocabulary rather than ranking."
diataxis: explanation
audience: developer
concept: ai-answer-quality
tags: [meas, core]
---

# Measuring AI answer quality

*Retrieval quality is a ceiling on answer quality, and when a wider context window stops helping, the failures left are vocabulary rather than ranking.*

`core` · difficulty 3 · 5h

> Measuring how often an AI assistant answers correctly from your documentation.

**Prerequisites:** [Output evaluation](output-evaluation.md), [Documentation analytics](docs-analytics.md)

## What it is

Measuring whether an [assistant](ai-assistants.md) answering from your corpus answers correctly.
Documentation teams are increasingly asked to own it as a metric, which makes
documentation partly responsible for a system it does not control: the model is someone else's, the
prompt is often someone else's, and the only input the documentation team owns
is the corpus.
Two of its most common failures have their own pages: [hallucination](hallucination-guardrails.md), and the [repeat questions](repeat-questions.md) an assistant keeps getting wrong.

That constraint is clarifying rather than limiting, because the corpus sets a
ceiling. If the retrieved context does not contain the fact, a correct answer
requires the model to supply it from elsewhere, which is the behavior you are
trying to prevent. **Retrieval quality is an upper bound on grounded answer
quality**, and the bound is measurable without a model in the loop at all.

## Overview

When an assistant answers from your documentation, the reader judges the
documentation by the answer. A wrong answer does not show the page that would
have corrected it, and a right answer does not show which page earned the
credit. Measuring answer quality is how a documentation team finds out what
readers are actually being told, and how much of that is the corpus's doing.

**The difficulty is that three systems produce one answer.** Retrieval chooses
the passages, a prompt frames them, and a model writes the reply. A
documentation team usually owns only the corpus that retrieval searches. This
page's answer is to measure in layers: whether the retrieved context could
support a correct answer, whether the answer was built correctly from it, and
whether it helped the reader. The first layer costs almost nothing and needs no
model; the second needs a model and a grader; the third needs people.

**Retrieval sets the ceiling, and the ceiling is the documentation team's
number.** If the facts an answer needs are not in the retrieved chunks, a
correct answer can only come from the model's own training, which is the
behavior a grounded assistant is built to avoid. So grounded@k, the share of
questions whose top k chunks contain the required facts, bounds grounded answer
quality. Its curve across k separates ranking problems from content problems,
which decides whether to spend on a reranker or on writing.

**Model-graded evaluation came next, and it brought its own measurement
problems.** Frameworks such as Ragas score the context, the answer's
faithfulness to it, and the answer itself, without hand-written reference
answers. The research on model judges is encouraging and cautionary at once: the
MT-Bench study found strong judges agreeing with human preferences about as
often as humans agree with each other, and also named position, verbosity and
self-enhancement biases. A grader is an instrument that needs
[calibrating](output-evaluation.md) against human labels before its numbers mean
anything.

**Each layer is compared with cheaper and dearer alternatives.** Feedback
buttons are cheap and nearly useless on their own, because most readers who get
a bad answer leave without clicking. Support tickets are a strong signal but
arrive late and mixed with everything else. Human review of sampled answers is
the most trustworthy measure and does not scale. A practical program uses all of
them, with the free deterministic metrics running on every change and the
expensive ones on a schedule.

**The limits are about what a number can hide.** A golden set written by the
corpus's author is easier than real questions, and a page that quotes a golden
question wins its own test. A model that already knows the subject can answer
well with irrelevant context, which scores as success on every retrieval metric.
And no metric on this page says whether the assistant beats the search box; that
needs both measured side by side on the same questions.

**For documentation work, the value is that it turns arguments into numbers.**
When an assistant gives a wrong answer, someone will ask whether the docs or the
model were at fault. A grounded@k curve, a [retrieval
evaluation](retrieval-evaluation.md) harness and a sample of graded answers
settle it. More often than teams expect, the remaining failures are vocabulary:
the reader's word is missing from the page that answers the question, a fix that
belongs to [style guides](style-guide.md) and [search log
analysis](search-log-analysis.md) rather than to infrastructure.

## How this applies to your role

This matters because readers have stopped arriving at documentation and started arriving at
answers about it.

A corpus is now consumed by assistants more often than many teams realize, and
the failure mode is new: a confident, fluent, wrong answer, delivered without
the reader ever seeing the page that would have corrected it. [Link checking](link-checking.md),
[sample execution](code-sample-validation.md) and [prose linting](prose-linting.md) say nothing about this. The page can be
perfect and unretrieved, and the answer is still wrong.

The second reason is defensive. When an assistant answers wrongly from your
documentation, the question in the room is whether the docs were wrong or the
model was. Without a measurement, that argument is settled by whoever is more
senior. With one, it is settled by the number.

## The golden path

Measure the ceiling, find the point at which more context stops helping, and
fix what is left. About forty minutes, on the companion repository's twenty-case
[golden set](retrieval-evaluation.md).

**Step 1: the ceiling, at one chunk**

Each golden case declares the terms a grounded answer must cite. Check whether
the top retrieved chunk contains them:

```python
hay = f"{top.breadcrumb}\n{top.text}".lower()
missing = tuple(t for t in case.must_contain if t.lower() not in hay)
```

```
grounded@1   16/20  (80%)
```

That is not an answer-quality score. It is a statement that for four of twenty
questions, a model answering from the single best chunk would have to invent
the key fact or decline.

**Step 2: the ceiling across the window a model actually sees**

No real system passes one chunk. Measure the same property across the top *k*:

```
  grounded@1    16/20  (80%)
  grounded@3    18/20  (90%)
  grounded@5    18/20  (90%)
  grounded@10   18/20  (90%)
```

Ten points between one chunk and three, then **nothing at all out to ten**.

That plateau is the most useful shape in this measurement. While widening the
window still helps, the failures are ranking failures, and a [reranker](vector-stores.md) or a
better [embedding](embeddings.md) model would address them. Once it stops helping, the remaining
failures are not retrieval failures at all, and no amount of model or
infrastructure will touch them.

**Step 3: look at what survived**

```
ungrounded at k=10: 2
   chunk-size      missing ['size']   'how do I make the chunks smaller'
   prose-linting   missing ['vale']   'how do I stop people writing hedge words'
```

Both are vocabulary gaps. In each, the reader's everyday word was absent from
the page that documents the thing, while the page used a precise term the reader
had no reason to know. The golden set had even said so in its own `why` field
for one of them: "the reader knows the symptom and not the tool name".

Neither is a ranking problem, which is why k=10 could not help.

**Step 4: fix the corpus, not the retriever**

One sentence per page, each putting the reader's word beside the corpus's word.
Two sentences in total, no code, no model, no reranker:

```
             before   after
hit@1          60%     65%
hit@3          95%     95%
MRR          0.742   0.775
routing        70%     75%
grounded@1     80%     90%
grounded@3     90%    100%
headroom      +15%    +10%
```

**Five of six scores moved, and the ceiling reached 100 percent at three
chunks.** The narrowing headroom is the subtle part: routing headroom measures
accuracy sitting unclaimed behind a query router, and some of that gap turned
out never to have been a routing problem. It was a word the corpus did not use.

A ten-point `hit@1` gap looks like a business case for a reranker. Five points
of it were a synonym.

**Step 5: the limit, stated plainly**

Everything above measures retrieval. **No model answered a single question.**

So the honest claim is a bound: at three chunks of context, every question in
this set can be answered from material that contains the required facts. Which
is not the same as saying the answers would be right. A model can misread a
correct chunk, blend two chunks into a claim neither makes, or answer correctly
from its own pre-training while the retrieved context is irrelevant, and that
last case scores as success on every metric here.

Measuring the rest needs a model in the loop and a grader, which is
[output evaluation](output-evaluation.md), and it costs per run in a way this
does not. The division worth keeping is that retrieval grounding is cheap,
deterministic and a hard ceiling, so it is where to start and where most of the
early wins are.

**What you built.** A grounding ceiling measured across the context window, a
plateau that distinguishes ranking failures from vocabulary failures, a
two-sentence corpus fix that moved five metrics, and an explicit statement of
what the measurement does not cover.

## Reference

### The three layers, and who owns each

| Layer | Measures | Owned by | Cost per run |
|---|---|---|---|
| Retrieval grounding | Could a correct answer be built | Documentation | Near zero |
| Answer correctness | Was it built correctly | The system | A model call per case |
| Answer usefulness | Did it help the reader | The product | A human per case |

Your stakeholders will ask about the second, and documentation work can only
move the first, which is a reasonable division: the first is a ceiling on the
second.

### Metrics worth running, in order of cost

| Metric | Needs a model | Catches |
|---|---|---|
| `grounded@1` | No | The best chunk lacks the fact |
| `grounded@k` | No | Whether more context would help |
| `hit@k`, MRR | No | Ranking quality |
| Routing accuracy | No | The right page of the wrong kind |
| Citation validity | No | A cited chunk that does not support the claim |
| Faithfulness grading | Yes | Fluent answers the context does not support |
| Refusal rate on absent content | Yes | Inventing what the corpus lacks |
| Human preference | A person | Everything, slowly |

The first four are free and deterministic. Teams routinely start at the bottom
of this table because that is what the tooling advertises, and leave the free
ceiling unmeasured.

### Why grounding and ranking have to be read together

Neither metric contains the other. Cross them over the twenty cases:

```
                 grounded   ungrounded
  hit@1             13          0
  miss               5          2

  the two metrics agree on 15 of 20 cases (75%)
```

`grounded@1` is 90 percent and `hit@1` is 65, so grounding looks like the
healthier number, and the top-right cell explains why that is misleading.
**Five cases are grounded while retrieving the wrong page**: a chunk from a
page the question was not about still happened to contain every term the answer
must cite. An answer built on it could be correct and cite the wrong source.

The empty cell is the one to watch over time. "Right page, wrong section" was
occupied before the vocabulary fix in step 4, by the case whose top chunk came
from the correct page's filtering section rather than its sizing section. A
reader of `hit@1` alone would have scored that case a success.

| Cell | Means | Visible to |
|---|---|---|
| hit, grounded | Working | Either metric |
| hit, ungrounded | Right page, wrong section | `grounded@1` only |
| miss, grounded | Right terms, wrong source | `hit@1` only |
| miss, ungrounded | Nothing useful retrieved | Either metric |

Two of those four failures are invisible to one of the two metrics, which is
the argument for reporting both and the reason a single headline retrieval
number is not worth having.

### Reading the grounded@k curve

| Shape | Means | Do |
|---|---|---|
| Rises steadily with k | Ranking is the bottleneck | Rerank, or improve the index |
| Jumps then plateaus | A few ranking wins, then content gaps | Fix the content |
| Flat and low from k=1 | The corpus lacks the material | Write it |
| 100% at k=1 | The set is too easy | Write harder cases |

The second row is the common case and the one people misdiagnose, because the
early jump suggests retrieval work is paying off right up to the point where it
stops.

### What inflates these numbers

| Hazard | Effect |
|---|---|
| A golden question quoted in the corpus | That page wins its own test case |
| Terms chosen after seeing the retrieval | Grounding checks for what you know is there |
| `must_contain` terms that are too generic | Any chunk satisfies them |
| A set tuned until it goes green | Measures nothing |
| A model's own knowledge of the subject | Scores as retrieval success |

The first is not hypothetical: adding a documentation example that quoted one
golden question verbatim cost five points of `hit@1`, and the note explaining
the mistake quoted it again and cost the same five points.

### What this cannot tell you

| Question | Needs |
|---|---|
| Was the answer correct | A model and a grader |
| Did it hedge when it should have refused | A model and absent-content cases |
| Did it cite the chunk it actually used | Instrumentation in the answering system |
| Would a reader have been satisfied | A reader |
| Is the assistant better than the search box | Both, measured side by side |

## Building it for real

The golden path measures one retriever against twenty questions its author
wrote, with no model in the loop and nothing changing. A production assistant
changes weekly in its corpus, its prompt and its model, and its readers ask
questions no author predicted. These are the questions a team faces when answer
quality becomes a metric it reports, with the answer this guide would give.

**The golden set: where do the questions come from?** From real logs, as soon as
there are any. Start with author-written questions to get the harness running,
then replace most of them with questions sampled from assistant logs, [search
logs](search-log-analysis.md) and support tickets, stratified by topic. Keep a
set of questions the corpus deliberately does not answer, so refusal is measured
too. Review the set every quarter and retire cases that every system passes.

**Ownership: who reports the number, and which number?** The documentation team
reports retrieval grounding, which it can move; the assistant's owners report
answer correctness and usefulness. Report all three side by side with the layer
named. A single blended score invites the argument this measurement exists to
prevent, about whose fault a drop is.

**Model judges: when can you trust an automated grader?** Only after it agrees
with human labels on your own cases. Label a hundred answers by hand as pass or
fail, run the grader on them, and report its precision and recall against the
human labels. Use a different model as the judge from the one answering,
randomize the order of anything it compares, and recheck agreement whenever you
change either model; see [output evaluation](output-evaluation.md).

**Change: when do you rerun the evaluation?** On every change to the corpus, the
[chunking](chunking.md), the [retriever](vector-stores.md), the [prompt](prompting.md) or the model, in [documentation
CI](documentation-ci.md). The deterministic retrieval metrics are cheap enough
to run on every pull request. Run the model-graded layer nightly or on release,
and run it on a schedule even with no changes, because hosted models change
underneath you.

**Regression: what fails the build?** A drop in grounded@k at your chosen k
beyond the noise you measured, or any previously passing case that now fails.
Set thresholds from a few repeated runs, not from a target someone picked. A
failing case should show the question, the expected source and the chunks
actually retrieved, so the person fixing it starts with a diagnosis.

**Contamination: how do you keep the set honest?** Store the golden questions
outside the indexed corpus, and check in CI that no indexed page quotes one.
Choose the required facts before looking at what the retriever returns. When a
fix is written to pass a specific case, add a fresh case for the same topic that
the fix did not see.

**Production monitoring: what do you watch between evaluations?** A weekly
random sample of real answers graded by a person, refusal rate, gap refusals and
the [repeat questions](repeat-questions.md) that keep coming back. Compare the
sample's pass rate with the offline score; a widening gap means the golden set
no longer represents real traffic. Feed every graded failure back into the set.

**Cost: how much evaluation is enough?** The retrieval layer is close to free,
so run all of it always. Spend model calls on a few hundred well-chosen cases
rather than thousands of easy ones, and spend human time on the cases the grader
and the humans disagree about. A small set that is read and acted on beats a
large one that only produces a dashboard.

## Explaining it to your team

**Lead with the ceiling, because it reframes the whole problem.** "The model and
the prompt usually are not mine, and the corpus is. If the retrieved context
does not contain the fact, a correct answer means the model supplied it from
somewhere else, which is the thing I am trying to prevent. So retrieval
grounding is an upper bound on grounded answer quality, and I can measure that
bound with no model in the loop and no cost per run."

**The measurement worth describing is the curve, not the number.** Grounding at
one chunk was 80 percent, at three 90, and then flat all the way to ten. That
plateau is diagnostic: while widening the window still helps, the failures are
ranking failures and a reranker would address them; once it stops helping, the
failures are not retrieval failures and no model or infrastructure will touch
them.

**Then the finding, which is the part I would want to be asked about.** Both
surviving failures were vocabulary gaps: the reader's everyday word was missing
from the page that documents the thing, while the page used a precise term the
reader had no reason to know. The fix was one sentence per page. It moved
`hit@1` five points, MRR from 0.742 to 0.775, routing five points, grounding at
one chunk from 80 to 90 percent and at three chunks to 100, and it narrowed the
routing headroom, which means part of what looked like a routing opportunity was
never a routing problem. A ten-point gap looked like a case for a reranker and
five points of it was a synonym.

**Volunteer the limit before anyone has to ask for it.** No model answered a
single question in any of this. I can say that at three chunks every question
in the set can be answered from material containing the required facts. I
cannot say the answers would be right: a model can misread a correct chunk,
blend two into a claim neither makes, or answer correctly from pre-training
while the retrieved context is irrelevant, and that last case scores as success
on every metric I have. Closing that needs a model and a grader, which is
output evaluation and costs per run.

## Putting it into practice

**The work product.** A golden set with `must_contain` terms, a grounded@k curve
over your real retriever, and a commit where fixing the corpus moved the
numbers.

**Three things to do, in order:**

1. Compute grounded@k for k of 1, 3, 5 and 10 on a corpus you own. Predict
   where it plateaus. The plateau tells you whether to buy a reranker or write
   two sentences, and that is a budget decision.
2. Take the cases still failing at k=10 and look for the reader's word on the
   page. In mine, both were synonyms the corpus never used.
3. Check whether any documentation page quotes one of your evaluation
   questions. If it does, that page is winning its own test case.

**How to tell it is working.** The grounded@k curve, the
plateau, the two-sentence fix and the before-and-after table are all from
`docpack`'s twenty-case golden set and reproducible with
`docpack eval evals/golden.yaml`; the recorded scores on its
[evaluating retrieval](https://johnallred.github.io/docpack/explanation/evaluating-retrieval/)
page were updated in the same commit, which is how the change shows up in a
diff. What does not exist is any measurement with a model in the loop: nothing
here grades an answer, there is no faithfulness scoring and no refusal testing,
so the whole second layer of the table above is unmeasured and the
[demonstrated](../demonstrated.md) page records the concept as partial on that
basis.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Ragas: Automated Evaluation of Retrieval Augmented
  Generation](https://arxiv.org/abs/2309.15217), Es et al., 2023, revised 2025.
  A framework for scoring retrieval, faithfulness and generation quality without
  hand-written reference answers. Read it to see what reference-free metrics
  measure and what they assume.
- [Judging LLM-as-a-Judge with MT-Bench and Chatbot
  Arena](https://arxiv.org/abs/2306.05685), Zheng et al., NeurIPS 2023 Datasets
  and Benchmarks Track. The study behind most use of model graders, including
  the biases a judge brings. Read it before trusting any automated score.
- [Your AI Product Needs Evals](https://hamel.dev/blog/posts/evals/), Hamel
  Husain, March 2024. A practitioner's account of building evaluation in levels,
  from cheap assertions to human review, and of checking a model judge against
  human labels. The most practical of the three.

## Related

- [Output evaluation](output-evaluation.md), the layer that needs a model and a grader
- [Retrieval evaluation](retrieval-evaluation.md), the harness these metrics come from
- [Grounding and citation](grounding.md), what a grounded answer owes its source
- [Documentation analytics](docs-analytics.md), where this sits among the measurements
- [Search and query log analysis](search-log-analysis.md), what makes a golden set representative
- [Style guides and terminology management](style-guide.md), where a synonym gap gets fixed
