---
title: Assessment and checks for understanding
summary: "A task without a success criterion is practice, not assessment, and a corpus can be excellent at the first while doing almost none of the second."
description: "A task without a success criterion is practice, not assessment, and a corpus can be excellent at the first while doing almost none of the second."
diataxis: explanation
audience: developer
concept: assessment
tags: [edu, supporting]
---

# Assessment and checks for understanding

*A task without a success criterion is practice, not assessment, and a corpus can be excellent at the first while doing almost none of the second.*

`supporting` · difficulty 2 · 3h

> Checking that a learner actually learned: how you know the curriculum worked.

**Prerequisites:** [Instructional design for developers](instructional-design.md)

## What it is

Any mechanism that tells you whether a reader can now do the thing. The useful
distinction is between a **practice task**, which gives the reader something to
do, and an **assessment**, which also states what counts as having done it.
Almost everything published as assessment in developer documentation is
practice with a quiz attached.
A check should cost the reader effort on the skill itself, not on decoding the question, which is [cognitive load](cognitive-load.md) applied to the check.

[Cold-start testing](coldstart-testing.md) is the mirror image. It runs the
documentation in a clean environment and tells you whether the *content* works.
Assessment tells you whether the *reader* does. A corpus can pass the first
perfectly and hold no evidence at all about the second, which is the normal
state and worth saying out loud rather than disguising.

## Overview

Documentation teams make outcome claims all the time: readers onboard faster,
the tutorial teaches the API, the course prepares people for the certification.
Each of those is a claim about what readers can do afterward, and each needs
evidence gathered from readers. Assessment is the discipline of collecting that
evidence on purpose, by deciding in advance what success looks like and then
observing whether it happened.

**The ideas come from education research, not from documentation.** Two strands
matter. The first is *backward design*, popularized by Wiggins and McTighe as
Understanding by Design: decide the desired result, then decide what evidence
would show it, and only then plan the teaching. Writers usually work in the
other order, drafting content and attaching a quiz at the end, which is how
practice gets mistaken for assessment. The second strand is *formative
assessment*, which Black and Wiliam argued in 1998 was one of the best-evidenced
ways to raise achievement: checks used during learning to change what happens
next, rather than grades handed out at the end.

**A third finding changes what a check is for.** Roediger and Karpicke showed
that taking a recall test produced better long-term retention than studying the
same material again, even though restudying made students feel more confident. A
good check is therefore not only a measurement. It is also one of the most
effective learning activities a page can contain, which is why the
predict-then-check pattern in the reference tables earns its place inside a
tutorial rather than in a separate exam.

**The working parts are a task, a criterion and a judge.** The task says what to
do. The criterion says what counts as done, ideally something the reader can
check without help: an output to match, a value to predict, a test that passes.
The judge is whoever or whatever applies the criterion, which may be the reader,
an automated harness, or an instructor in a [workshop](workshops.md). Remove the
criterion and the judge has nothing to apply, so the task becomes practice.
Practice is still useful; it simply cannot support an outcome claim.

**The common alternatives measure something else.** Satisfaction widgets measure
how agreeable a page felt. Page views and completion rates measure attention.
[Cold-start testing](coldstart-testing.md) measures whether the instructions
work on a clean machine, which is about the content rather than the person.
[Time to first success](time-to-first-success.md) is the closest behavioral
proxy, because it observes a reader reaching a result, but it says little about
whether they could do it again or explain why it worked. Multiple-choice quizzes
are cheap and measure recall of wording, which is why certification programs
pair them with performance tasks.

**Validity is the limit that most claims ignore.** An instrument can be well
formed, with clear tasks and crisp criteria, and still not predict whether a
reader can do the job. Showing that it does needs a comparison with later
real-world performance, which documentation teams rarely have. The honest
position is to report what the instrument measures and stop there, rather than
letting a pass rate stand in for competence.

**For documentation work, assessment is the feedback loop for the writer.** A
check that some readers fail tells you which step, explanation or assumption
broke, at a resolution no analytics dashboard reaches. It also forces the writer
to know the answer, which removes tasks that sound instructive but have no
determinate result. Pair it with [instructional design](instructional-design.md)
when planning a [learning path](learning-paths.md), and with [learning
science](learning-science.md) when deciding where in a page a check belongs.

## How this applies to your role

This matters because every claim a documentation team makes about outcomes is an assessment
claim wearing other clothes.

"A developer reaches a working result in [fifteen minutes](time-to-first-success.md)" is a measurement of
readers. So is "our quickstart reduced [support tickets](support-deflection.md)". So is every sentence
in a performance review about improving onboarding. If nothing in the system
observes a reader succeeding or failing, those claims rest on page views and on
the absence of complaints, which is the weakest evidence available and the most
commonly cited.

The practical reason is sharper. Without assessment you cannot distinguish
content that is clear from content that is merely agreeable to read, and those
two fail in opposite directions: the agreeable page collects good feedback and
produces nobody who can do the task.

## The golden path

Assess a corpus's own assessment. This guide ends every page with three things
to do, so there are 360 of them to examine. About thirty minutes, and the
measurement is wrong twice before it is right.

**Step 1: find the instrument**

```python
proof = text.partition("## Putting it into practice")[2].partition("## Related")[0]
tail  = proof[LABEL.search(proof).end():].partition("**What makes it")[0]
items = [" ".join(m.group(1).split()) for m in ITEM.finditer(tail)]
```

```
pages with a proof section:   47/82
```

Forty-seven, when the page contract makes that section mandatory and a separate
check had already reported 82 of 82. One of the two is wrong.

(Steps 1 to 3 were run when the corpus was 82 pages, and are kept because they
are what exposed the defect. Step 4 records the 106-page corpus where the
classifier was corrected, then the corpus as it stood at 120 pages.)

**Step 2: it is two labels again**

```
**Three things to do today:**            46
**Three things to do, in order:**        35
**Three things to do today, in order:**   1
```

On the finished corpus the split was 70, 35 and 1. The inconsistency outlived
the discovery by some months, because standardizing the label meant touching
every page and the defect was recorded rather than fixed.

**It is fixed now, and fixing it found three more.** The lesson below says to
sweep every structural element at once, and acting on that rather than on the
one label that surfaced turned up:

| Element | Wordings in use |
|---|---|
| Proof-task label | "today:" on 70, ", in order:" on 35, a splice of the two on 1 |
| Sharper point | "One sharper point." on 47, "A sharper point." on 35 |
| Credibility | "...rather than decorative." on 72, "What makes it credible." on 34 |

Two of the three were decided on accuracy rather than on majority, which is
worth saying because the majority was the easier answer both times. The tasks
genuinely are ordered, with the first always being to run the golden path,
while "today" promises a scope that "compute grounded@k on a corpus you own"
does not have, so the minority wording won. And "rather than decorative" is
the section's whole argument, so the longer form won.

Then a **fourth** variant appeared, which is the part worth remembering: after
the sweep above pronounced the corpus clean, the label
"One sharper point, and the best thing to say here." turned out to be on five
more pages. The hand sweep had filtered to labels used ten or more times, so a
five-page variant was below the threshold that was supposed to find variants.
**A frequency floor is a filter on what you are willing to find.**

So the fix was not the standardization. It is `STRUCTURAL_LABELS` in
`registry.py`, which declares the wording of every labeled element, and the
part of `fieldguide audit` that reports every repeated bolded opener *not* in
that list. Counting declared labels confirms what you already know; counting
the undeclared ones is what finds the next one.

The section was present on all 82 pages. The parser was looking for one of
three labels, and the corpus had split 47 to 35 on wording, almost exactly
along the line between two sittings of writing.

This is the second independent discovery of the same defect in this corpus.
The [prerequisite label](instructional-design.md) audit found "Prerequisites"
against "Read first" and fixed it; this one was sitting underneath, in a
different section, undetected, because the fix had been applied to the label
that surfaced rather than to the class of defect. **A corpus written by one
author across several sittings contains several of these**, and the lesson is
to sweep every structural element for variants at once.

**Step 3: classify the 246 tasks, and get it wrong**

```
tasks: 246 across 82 pages, exactly 3 each
begin with an imperative action: 133/246 (54%)
```

Fifty-four percent would be a real finding, if true. The unmatched items:

```
[('**Run', 30), ('**Write', 11), ('**Add', 8), ('**Find', 8), ('**Generate', 7), ...]
```

They begin with `**`. The same 35 pages bold the opening of each task, so the
classifier was measuring Markdown emphasis rather than verbs. Strip the markup
and the inline links:

```
begin with an imperative action: 232/246 (94%)
unmatched: If 3, On 2, For 1, When 1, Redo 1, Use 1, Publish 1, Track 1
```

Four of the fourteen remaining, `Redo`, `Use`, `Publish` and `Track`, are
imperatives the verb list omitted, which is the word-list bug from the [duration
audit](instructional-design.md) in miniature. The real figure is about 96 percent, and the honest
summary is that the corpus is good at telling a reader what to do.

**Step 4: the number that matters**

Two further properties, both about whether a task is assessable at all. The
measurement as it originally stood:

```
tasks: 318 across 106 pages, exactly 3 each
tasks beginning with an imperative:            303/318 (95%)
tasks naming an inspectable artifact:          203/318 (64%)
tasks stating how the learner knows it worked:  53/318 (17%)
```

**Seventeen percent**, and that number was wrong. It stood on this page for
months as the guide's weakest figure, and it was the classifier that was weak.

The keyword list behind it included `against`. Sixteen of its 53 matches were
the preposition in "run it against a corpus you own", which states no criterion
at all. Meanwhile it recognized none of the forms the corpus actually uses. Not the
conditionals, "if the answer is two, you have the drift". Not the predicted
values, "on a client-rendered site the number is near zero". Not the
comparisons to the author's own result, "mine said 72 tests and there were
119". It was wrong in both directions at once, and the net error ran against
the guide rather than for it.

Sixty tasks hand-labeled against a written definition, in two samples with one
held out, put the real rate at **about forty percent** of a sample where the
old classifier saw seventeen. The rewritten classifier, scored against those
labels, reports a third of the corpus.

```
tasks: 318 across 106 pages, exactly 3 each
tasks beginning with an imperative:            303/318 (95%)
tasks naming an inspectable artifact:          204/318 (64%)
tasks stating how the learner knows it worked: 128/318 (40%)
```

That last figure is 40 percent after a pass that added one clause to the
best-suited task on every `core` page that had none, which was 22 of them. The
pass moved the measured rate from 33 to 40; the correction moved it from 17 to
33. **The instrument was worth more than the work**, which is not the lesson
anybody sets out to demonstrate on a page about assessment.

On the corpus as it stands, the same classifier reports:

```
tasks: 360 across 120 pages, exactly 3 each
tasks beginning with an imperative:            340/360 (94%)
tasks naming an inspectable artifact:          228/360 (63%)
tasks stating how the learner knows it worked: 141/360 (39%)
```

The rate held as fourteen pages were added, which is the evidence that the
clause became a habit rather than a one-off pass.

Two of the clauses written during that pass were invisible to the classifier
the moment they were written: "you will know the gate is wired when..." and
"more than roughly one suppression per ten pages means...". Both are criteria,
both are now patterns, and both arrived as misses. A classifier for a quantity
this open-ended is permanently incomplete, which is the argument for scoring it
against labels rather than trusting it.

The labeled set is frozen at `tests/fixtures/criterion_labels.json` with its
definition and method beside it, and `tests/test_criterion.py` scores the
classifier against it on every run. Recall against the labels must be perfect
and precision is allowed to be imperfect, because a missed criterion
understates the corpus and hides work already done, which is exactly how the
seventeen happened.

Take a real one:

> Measure the per-page maximum sentence length on your docs, then read the
> three worst sentences out loud.

A good practice task, and not an assessment, because nothing in it
distinguishes a reader who understood from one who ran a script. Compare one
that does:

> Run the golden path and count the runs in step 3 before reading step 4.

Here there is a number, the reader produces it before being told it, and a
wrong answer is visible to the reader themselves. That is the entire
difference, and it costs one clause.

**Step 5: what a thirty-nine percent calls for**

Not quizzes. A quiz over this corpus would test recall of its wording, which is
the thing nobody needs.

The cheap fix is to give the highest-value tasks a **predict-then-check** shape,
which is what the good example does. The reader commits to an expected answer
before running the thing, so feedback is immediate, self-administered and
honest; and the writer has to know the right answer, which is its own quality
check on the task.

The expensive fix is real learners, for which no amount of corpus analysis
substitutes. That limit belongs in the claim: this guide can say its tasks are
well formed and cannot say they teach, and the distance between those two
sentences is the distance between construct and criterion validity.

**What you built.** An assessment of 360 practice tasks, a second instance of
the two-label defect, a classifier corrected twice, and one number worth acting
on.

## Reference

### Practice against assessment

| | Practice task | Assessment |
|---|---|---|
| Says what to do | Yes | Yes |
| Says what counts as done | No | Yes |
| Who judges | Nobody | The criterion, or a reader |
| Tells the writer anything | No | Yes |
| In this corpus | 219 | 141 |

The bottom row is this page in one line. The gap is cheap to close on the tasks
that matter and not worth closing on all of them.

### Forms, ranked by what they actually measure

| Form | Measures | Costs | Fails by |
|---|---|---|---|
| Predict, then check | Understanding of mechanism | One clause | Needs a crisp expected answer |
| Produce an artifact | Ability | A task design | Nobody inspects it |
| A task with an automated check | Ability, at scale | A test harness | Teaching to the harness |
| Cold-start run | The content, not the reader | A clean machine | Says nothing about people |
| Watching one person | Everything, slowly | An hour | Does not scale, is still the best |
| Multiple choice | Recall of wording | Little | Passed without ability |
| "Was this page helpful?" | Mood | Nothing | Measures agreeableness |

The last row is the most-deployed instrument in documentation and the least
informative, which is not a coincidence: it is the only one that costs nothing
and never produces bad news.

### Predict-then-check, as a pattern

| Weak | With a criterion |
|---|---|
| "Run the link checker" | "Predict how many links break, then run it" |
| "Measure sentence length" | "Guess your longest sentence, then measure" |
| "Try the sample" | "Say what it will print, then run it" |
| "Audit your gallery" | "Name the sample you think is broken, then check" |

In every row the writer has to know the answer, which quietly removes tasks
that sound instructive and have no determinate result.

### Validity, in the two senses that matter

| Question | Name | This guide's evidence |
|---|---|---|
| Is the instrument well formed? | Construct | 360 tasks, 94% imperative, 63% producing an artifact |
| Does it predict real ability? | Criterion | None |

Reporting the first while implying the second is the usual overreach in
education claims, and stating both rows avoids it.

### The evidence ladder

For a lab or a tutorial, evidence that it teaches comes in five kinds, ordered
by how hard each is to fake. Read them together: a lab with high completion and
good ratings but weak transfer is teaching learners to follow, not to do.

| Rung | Evidence | Looks the same when the lab teaches nothing, if | Costs |
|---|---|---|---|
| Reaction | Ratings and comments | The lab is pleasant and easy | Nothing |
| Completion | The checker passes at the end | Learners copied and pasted their way through | A checker |
| Performance | The learner produced the part each objective is about, with hints recorded | Hints gave the answer away | Step-level records |
| Transfer | A new task, solved with fewer hints | The new task is the old one with a different name | One more task per lab |
| Retention | The same skill, days or weeks later | Only the keenest learners answer | A way to reach learners again |

This is not a second version of the Kirkpatrick levels on the [learning
science](learning-science.md#evaluation-levels-and-the-documentation-version-of-each)
page. Those four levels run from the learner's reaction out to results for the
organization. The ladder looks only at evidence that learning happened, and
ranks it by how much a lab that taught nothing could produce the same signal.

### When not to assess

| Situation | Instead |
|---|---|
| Reference pages | Nobody "learns" a parameter table |
| One-off migration guides | Cold-start test the instructions |
| Content with four readers | Ask all four |
| A number is wanted for a slide | Say what you actually have |

## Building it for real

The golden path audits a corpus's own tasks with a script, on one author's
pages, with nobody's career depending on the result. Real assessment involves
learners, records, instructors and stakeholders who want a number. These are the
questions that come up, with the answer this guide would give.

**Choosing what to assess: which tasks deserve a criterion?** The ones that
support a claim somebody will make. If a quickstart, a certification or a
workshop is promised to produce an ability, its key tasks get criteria and a
judge. Reference pages and one-off migration guides do not; [cold-start
testing](coldstart-testing.md) covers them better.

**Automated checks: when should a harness judge the learner?** Whenever the
artifact can be checked by running it, such as a passing test, a deployed
endpoint or a matching output. Keep the check's expectations in version control
next to the content, and run them in [documentation CI](documentation-ci.md) so
a product change that breaks the check is caught before learners hit it.

**Teaching to the harness: how do you keep checks honest?** Check the outcome,
not the exact path. A grader that requires one file name or one variable name
rewards copying the sample and punishes a learner who understood it. Review a
sample of passing submissions by hand each term; if they all look identical, the
check is measuring compliance.

**Content changes: what happens to a check when the product changes?** Treat the
check as part of the page, owned by the same person and updated in the same pull
request. A check whose expected output no longer matches the product fails every
learner and teaches them to distrust the course. [Freshness
monitoring](freshness-monitoring.md) should cover expected outputs as well as
prose.

**Records and privacy: what do you store about learners?** Store the least that
answers your question. For improving content, aggregate pass and fail per task
with no identity is enough. For certification, you need identity and results,
which means a retention policy, an access list and a way for learners to see
their own record. Never publish individual results, and never use course data
for employment decisions it was not collected for.

**Reporting: what do you tell stakeholders who want one number?** Give the
number the instrument supports, with its definition beside it. "62 percent of
attendees deployed the sample in the session" is a claim you can defend. Do not
convert that into "attendees learned the platform." When asked for a figure you
do not have, say what you have instead, which the reference table on when not to
assess already recommends.

**Item quality: how do you find bad questions?** Look at each item's pass rate
and at who fails it. An item nearly everyone passes tells you little; an item
that strong learners fail more often than weak ones is usually ambiguous or
wrong. Rewrite or drop those before drawing conclusions from totals.

**Transfer: how do you show the skill carries beyond the lab?** Put a small task
near the end that uses the same skill on a different surface, such as another
table, key or permission, with fewer hints, so it cannot be solved by pasting an
earlier answer. Vary it between versions, because a single transfer task is a
thin sample, and expect less on it than on the lab's own tasks: [learning
science](learning-science.md) explains why near transfer holds up better than
far.

**Hints: what does a learner's hint use tell you?** How much of the objective was
theirs. Reveal hints in steps and record which step each learner needed. A
learner who needed the last hint showed less than one who needed none, and a lab
where everyone reaches the end through its hints but nobody can repeat the task
is over-hinted, however good its completion rate looks.

**Confidence: should you ask learners how sure they are?** Yes, before and after,
but read it beside performance, never instead of it. Bjork, Dunlosky and Kornell
review the evidence that people often hold a faulty model of how they learn, so
they misjudge their own learning, and that their sense of it follows how fluent
the material feels in the moment. The gap between confidence and performance is
the finding: a confident learner who failed the transfer task met a lab that
felt clear and taught little.

**Pilots: how do you find out before release whether a lab teaches?** In rounds.
An expert checks that every task serves an objective. A newcomer then works
through it alone, thinking aloud while you watch and say nothing, the
observation method [learner and task analysis](learner-task-analysis.md)
describes. Last, a small group takes it in a class setting with the same records
the released lab will keep. After each
round, fix the lab rather than adding explanation to cover a problem a better
task would remove, and retest with new learners.

**Scale: how do you assess a thousand readers without watching them?** Combine
an automated check on the artifact with a small, regular sample of watched
sessions. The harness gives coverage; the watched sessions show why people fail,
which a pass rate never does. Five watched readers a quarter is more useful than
a survey of thousands.

## Explaining it to your team

**Lead with the pairing.** "Cold-start testing tells me whether the content
works; assessment tells me whether the reader does. Most documentation has the
first and treats page views and the absence of complaints as the second, which
is the weakest evidence available and the most commonly cited."

**The follow-up is what you measured.** My corpus ends every page with three
things to do, 360 tasks in all, and 94 percent begin with an imperative while
39 percent state how the reader would know it worked. More practice than
assessment, and that figure followed a deliberate pass. The honest part of that
story is that the first measurement said seventeen and was wrong: the
classifier matched the word "against" and missed every conditional, so the
instrument was worth more than the writing it prompted. The fix on the tasks
themselves is predict-then-check, because it costs one clause and forces the
writer to know the right answer, which removes the tasks that sound
instructive and have no determinate
result.

**Volunteer the limit before being asked.** Corpus analysis establishes that an
instrument is well formed. It says nothing about whether anybody learns, which
needs real readers. Those are construct and criterion validity, and reporting
the first while implying the second is the standard overreach in this area. I
would rather say I have one and not the other.

**One sharper point.** My own measurement was wrong twice inside ten minutes:
it found 47 of 82 proof sections because the corpus used three labels for one
element, and it put the imperative rate at 54 percent because it was matching
Markdown emphasis rather than verbs. Both produced numbers I would have
published. The label one matters more, because it was the second independent
discovery of that defect here: the earlier fix had been applied to the label
that surfaced instead of to the class, so the right move is to sweep every
structural element for variants in one pass.

## Putting it into practice

**The work product.** A classification of your own practice tasks by whether they
state a success criterion, and one task rewritten into predict-then-check.

**Three things to do, in order:**

1. Guess what fraction of your exercises say what the result should look like,
   write the number down, then measure it. The guess is the point, and the gap
   between the two is this page's whole subject.
2. Take your most important exercise and add a prediction step before the
   command. If you cannot state the expected answer, that exercise has no
   determinate result, which is more useful to learn than any percentage.
3. Sit with one person while they follow your quickstart and say nothing for
   ten minutes. It does not scale, it is still the best instrument available,
   and it will contradict at least one thing you believe.

**How to tell it is working.** The measurement above ran
against this guide's 120 pages and is reproducible from the repository;
what it establishes is that 360 tasks are well formed and that 141 of them are
assessable, against a classifier scored on sixty hand-labeled tasks rather
than trusted. What it cannot establish is that any of them teach
anybody anything, because no reader has been observed, and the
[demonstrated](../demonstrated.md) page records assessment as partial for that
reason: the corpus-side analysis is built, and the reader-side half needs
readers.

## Further reading

Each source was opened and checked on 30 November 2026, except the last,
checked on 9 December 2026.

- [Inside the Black Box: Raising Standards Through Classroom
  Assessment](https://www.michigan.gov/documents/mde/Inside_The_Black_Box_-_Black_and_William_601104_7.pdf),
  Paul Black and Dylan Wiliam, Phi Delta Kappan, 1998 (reprinted 2010). The
  short, readable case for formative assessment: checks used during learning to
  change the teaching, and the evidence that they raise achievement.
- [Test-Enhanced Learning: Taking Memory Tests Improves Long-Term
  Retention](https://pubmed.ncbi.nlm.nih.gov/16507066/), Henry L. Roediger III
  and Jeffrey D. Karpicke, Psychological Science, 2006. The experiment behind
  the testing effect, and a warning that the study method learners feel best
  about is not the one that works best.
- [Improve Curriculum, Assessment, and Instruction Using the Understanding by
  Design
  Framework](https://jaymctighe.com/wp-content/uploads/2024/10/UbD-White-Paper.pdf),
  Jay McTighe and Grant Wiggins, ASCD, 2014. A compact statement of backward
  design. Stage 2, deciding the evidence before planning the lessons, is the
  habit this page asks writers to adopt.
- [Self-regulated learning: beliefs, techniques, and
  illusions](https://pubmed.ncbi.nlm.nih.gov/23020639/), Robert A. Bjork, John
  Dunlosky and Nate Kornell, Annual Review of Psychology, 2013. Why learners
  misjudge their own learning, and why a confidence rating is evidence about the
  learner's impression rather than their skill.

## Related

- [Cold-start testing](coldstart-testing.md), the same question asked of the content
- [Instructional design for developers](instructional-design.md), where the structural commitments come from
- [Learning paths and curriculum](learning-paths.md), the unit an assessment usually spans
- [Time to first success](time-to-first-success.md), the behavioral proxy used instead
- [Workshops and hands-on labs](workshops.md), the one setting where watching a reader is free
