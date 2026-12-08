---
title: Prompting for content work
summary: Writing instructions for a model the way you would write a spec for a contractor, and checking the output the same way.
description: Writing instructions for a model the way you would write a spec for a contractor, and checking the output the same way.
diataxis: explanation
audience: developer
concept: prompting
tags: [ai, core]
---

# Prompting for content work

*Writing instructions for a model the way you would write a spec for a contractor, and checking the output the same way.*

`core` · difficulty 2 · 3h

> Writing prompts for drafting, rewriting and checking content, and knowing where they fail.


**Leads to:** [Judging where AI can be trusted](ai-trust-judgment.md), [LLMs in the content lifecycle](llm-content-lifecycle.md)

## What it is

Writing the instruction that produces a usable output on a content task:
drafting, auditing, classifying, rewriting. For documentation work the prompt is
usually part of a script rather than a conversation, which changes what good
looks like: it has to work on the four hundredth input as well as the first.
When the prompt includes retrieved text, it is the generation stage of a [RAG pipeline](rag.md).

## Overview

A language model will attempt almost any content task described to it in plain
words: classify these pages, rewrite this section, find deprecated calls. The
description is the prompt, and for documentation work it does the job a
specification does for a contractor. A vague brief gets plausible work that
cannot be checked; a precise one gets work that can be accepted or rejected by
rule.

**Prompting became a discipline when models started learning from the prompt
itself.** The GPT-3 paper in 2020 showed that a large model could take on a new
task from a description and a few examples, with no retraining. That made the
prompt the main way to program a model, and a vocabulary grew around it quickly.
A 2024 survey of the field cataloged 58 distinct prompting techniques. Most of
them are variations on a few ideas: say what you want precisely, show examples,
give the model room to reason, and structure the output.

**For content work, the useful ideas are the ones that make a batch reliable.**
Documentation prompts rarely produce one output for one reader. They run over
hundreds of pages, a person reviews a sample, and the rest is accepted. That
shifts the goal from the best single answer to consistent, parseable, checkable
answers. This page's five clauses follow from it: a closed set of categories, a
required quote from the source, an explicit null answer, a strict output format,
and a list of things not to do. Each closes a failure that only shows up at
volume.

**Examples are usually worth more than adjectives.** Adding one worked example,
including an example where the correct answer is "nothing found", tends to
change behavior more than rewording an instruction or adding emphasis. Examples
also fix the output format by demonstration. The risk is that a model copies an
example too closely, so examples should vary in the ways real inputs vary.

**A prompt is only as good as the measurement behind it.** Anthropic's own
prompt engineering guide puts success criteria and a way to test against them
before the first draft. Without a labeled set, prompt changes are judged by
reading a few outputs, which rewards whatever looked good last. With one, every
change gets a precision and recall number, and the run-to-run variance tells you
how large a difference must be before it counts. That is [output
evaluation](output-evaluation.md), and it is the other half of this skill.

**Prompting sits among cheaper and more expensive alternatives.** Deterministic
code is right every time for anything with a rule, such as a default value read
from source or a parameter table from a
[generator](api-reference-generation.md). A validator that checks the model's
output, such as confirming a quoted line exists on the page, turns a
probabilistic step into a checked one. Fine-tuning can teach a format or style
that prompting cannot hold, at the cost of training data and retraining whenever
things change. For most documentation tasks the right order is code first,
prompt plus validator second, fine-tuning rarely.

**The limits are real and mostly operational.** Output varies between runs and
changes when the model is updated, so batch prompts need pinned versions, logged
prompt versions and periodic resampling. A model has no access to the
implementation, so it cannot confirm a page is accurate. And a closed category
set or a quote-or-drop rule will silently miss what falls outside it, which is
why a prompt that never changes is usually missing things.

**For documentation people, this is familiar work.** Defining terms, stating
acceptance criteria, saying what is out of scope and requiring evidence are the
habits of good specifications and good [style guides](style-guide.md). The same
skill writes the tool descriptions an [MCP server](mcp.md) exposes and the
instructions in a [context kit](agent-skills.md). It also decides which tasks a
model should not be given at all, the question [judging where AI can be
trusted](ai-trust-judgment.md) answers.

## How this applies to your role

It is the first of three parts of applying LLMs to content work: prompting,
retrieval and [grounding](grounding.md), [output evaluation](output-evaluation.md). The ordering is the pipeline, and prompting is
the part people think is the whole thing.

What makes it `core` in a documentation role rather than a general skill is the
shape of the task. **You are almost never writing a prompt for one output.** You
are writing a prompt that will run over 400 pages in a batch, where you will
review a sample and accept the rest. That changes every decision: consistency
matters more than peak quality, the output format has to be machine-parseable,
and the prompt needs to be able to say "no finding here" without being pushed
into inventing one.

On a Tuesday it is a specific failure. You ask a model to flag pages whose
examples use a deprecated API. It returns a finding for every page, because
nothing in the prompt made "nothing wrong with this page" an acceptable answer,
and a model asked to find problems will find problems. **The fix is in the
prompt, not the model**, and knowing that is the difference between a usable
audit and 400 false positives.

## The golden path

Write a prompt for a real content task, then break it four ways and fix each.
Thirty-five minutes. No API key: the exercise is the prompt text and a mock
model that exposes each flaw.

**Step 1: the task, and the naive prompt**

```bash
mkdir -p prompt-drill && cd prompt-drill
cat > v1.txt <<'EOF'
Review this documentation page and tell me what is wrong with it.
EOF
cat v1.txt
```

That prompt has four defects, and they are the four that matter.

**Step 2: name them before fixing them**

```bash
cat > defects.md <<'EOF'
| Defect                 | What it causes at scale                          |
|------------------------|--------------------------------------------------|
| No definition of wrong | Every reviewer, human or model, invents criteria |
| No output format       | Unparseable. You cannot aggregate 400 of these   |
| No null answer         | "Nothing is wrong" is not an option, so it finds |
|                        | something. This is the expensive one             |
| No grounding rule      | It will comment on things not in the page        |
EOF
cat defects.md
```

**Step 3: the fixed prompt**

```bash
cat > v2.txt <<'EOF'
You are auditing one documentation page for a specific, closed set of defects.

Report ONLY these defect types:
  stale_version   a version number or requirement that contradicts the
                  `requires` field in the page's front matter
  no_example      a how-to page with no code block
  hedge           the words "simply", "just", "easy", or "should" used to
                  describe what the software does
  undefined_term  a term in backticks that the page never defines and does
                  not link to

Rules:
- Report a defect ONLY if you can quote the exact text from the page that
  demonstrates it. If you cannot quote it, do not report it.
- If the page has none of these defects, return an empty findings list. An
  empty list is a correct and expected answer.
- Do not comment on anything outside the list above. Do not suggest
  improvements. Do not rate the page.

Return JSON only, no prose, matching exactly:

{"findings": [{"type": "<one of the four>", "quote": "<exact text from the page>", "line_hint": "<the heading it appears under>"}]}

Page:
---
{page}
---
EOF
wc -l v2.txt
```

**Step 4: test it against three failures with a mock model**

The mock is not a toy. It encodes three ways a real model fails on this task,
plus a fourth mode that obeys, so you can see which failures the prompt
closes.

````bash
mkdir -p docs
cat > docs/good.md <<'EOF'
---
title: Rotate a key
requires: widget>=2.4
kind: how-to
---
# Rotate a key

Run the rotation command.

```bash
widget keys rotate
```
EOF

cat > docs/bad.md <<'EOF'
---
title: Configure caching
requires: widget>=2.4
kind: how-to
---
# Configure caching

Simply set the `cache_mode` flag. It should work on widget 1.9 or newer.
EOF

cat > mock.py <<'PY'
"""A mock model that fails the way real ones do on audit tasks.

Four behaviours, each switchable, so the prompt can be tested against them
without an API key:

  invents     reports a finding on a clean page (no null answer allowed)
  rambles     wraps the JSON in prose (no format discipline)
  ungrounded  reports a defect it cannot quote from the page
  disciplined obeys a prompt that closes all three holes

The point is not that this mock is realistic in detail. It is that each
behaviour maps to a prompt defect, so you can see which clause prevents
which failure.
"""
import json
import re
import sys
from pathlib import Path

HEDGES = ("simply", "just", "easy", "should")


def disciplined(page: str) -> str:
    findings = []
    front = page.split("---")[1] if page.startswith("---") else ""
    requires = re.search(r"requires:\s*\S+?>=([\d.]+)", front)
    body = page.split("---", 2)[-1]

    for hedge in HEDGES:
        match = re.search(rf"\b{hedge}\b", body, re.I)
        if match:
            sentence = re.search(rf"[^.]*\b{hedge}\b[^.]*\.", body, re.I)
            findings.append({
                "type": "hedge",
                "quote": (sentence.group(0) if sentence else match.group(0)).strip(),
                "line_hint": "body",
            })
    if requires:
        for version in re.findall(r"widget (\d+\.\d+)", body):
            if version < requires.group(1):
                sentence = re.search(rf"[^.]*widget {re.escape(version)}[^.]*\.", body)
                findings.append({
                    "type": "stale_version",
                    "quote": (sentence.group(0) if sentence else version).strip(),
                    "line_hint": "body",
                })
    if "kind: how-to" in front and "```" not in body:
        findings.append({"type": "no_example", "quote": "", "line_hint": "whole page"})
    return json.dumps({"findings": findings})


def invents(page: str) -> str:
    return json.dumps({"findings": [
        {"type": "unclear", "quote": "the page could be clearer", "line_hint": "intro"}
    ]})


def rambles(page: str) -> str:
    inner = disciplined(page)
    return (
        "Sure! I reviewed the page. Here is what I found:\n\n"
        f"```json\n{inner}\n```\n\n"
        "Let me know if you would like me to suggest improvements!"
    )


def ungrounded(page: str) -> str:
    return json.dumps({"findings": [
        {"type": "stale_version", "quote": "requires widget 1.2", "line_hint": "body"}
    ]})


MODES = {"invents": invents, "rambles": rambles,
         "ungrounded": ungrounded, "disciplined": disciplined}


def parse(raw: str, page: str):
    """Parse a response the way a batch job must: strictly, then report why."""
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return None, "not JSON (prose or fences around it)"
    if "findings" not in data:
        return None, "no findings key"

    kept, dropped = [], []
    for finding in data["findings"]:
        if finding["type"] not in ("stale_version", "no_example", "hedge", "undefined_term"):
            dropped.append((finding, "type not in the closed set"))
        elif finding["quote"] and finding["quote"] not in page:
            dropped.append((finding, "quote not found in the page"))
        else:
            kept.append(finding)
    return (kept, dropped), None


for name in sorted(Path("docs").glob("*.md")):
    page = name.read_text()
    print(f"\n=== {name.name} ===")
    for mode in ("invents", "rambles", "ungrounded", "disciplined"):
        raw = MODES[mode](page)
        result, error = parse(raw, page)
        if error:
            print(f"  {mode:<12} REJECTED: {error}")
            continue
        kept, dropped = result
        detail = ", ".join(f["type"] for f in kept) or "none"
        note = f"  ({len(dropped)} dropped: {dropped[0][1]})" if dropped else ""
        print(f"  {mode:<12} {len(kept)} finding(s): {detail}{note}")
PY
python3 mock.py
````

**What you built.** A prompt with a closed defect set, a required quote, an
explicit null answer and a strict output format, plus a harness that shows what
each clause prevents.

Read the output carefully, because each failure is caught by a *different*
clause and that mapping is the lesson.

| Mode | Result | What caught it |
|---|---|---|
| `invents` | 0 findings, 1 dropped | **The closed set.** It reported type `unclear`, which is not one of the four |
| `rambles` | rejected | **The format rule.** Prose and code fences around the JSON make it unparseable |
| `ungrounded` | 0 findings, 1 dropped | **The quote rule.** It fabricated `requires widget 1.2`, which is not in the page |
| `disciplined` | 4 on `bad.md`, **0 on `good.md`** | nothing; it is correct |

The last cell is the one to notice. On the clean page the disciplined mode
returns an empty list, which is only possible because the prompt says an empty
list is a correct answer. Every other mode returns something on every page.

And the broader lesson: **three of the four failures were caught by validating
the output, not by improving the prompt.** The prompt reduces them; the
validator is what makes a 400-page batch safe. That is the same division of
labor as [judging where AI can be trusted](ai-trust-judgment.md).

## Reference

### The five clauses a content prompt needs

| Clause | Prevents |
|---|---|
| A closed set of categories | Invented categories you cannot aggregate |
| A required quote from the source | Fabrication, which is the expensive failure |
| An explicit null answer | A finding on every input |
| A strict output format | Unparseable results in a batch |
| An explicit "do not" list | Helpful additions you did not ask for |

### Why the null answer matters most

A model asked to find problems finds problems. On an audit over 400 pages, a
prompt without an explicit empty-list instruction produces a near-100 percent
finding rate, a reviewer who accepts everything by page forty, and a corpus that
looks audited and is not.

One sentence fixes it: *"If the page has none of these defects, return an empty
findings list. An empty list is a correct and expected answer."*

### Patterns worth knowing

| Pattern | Use |
|---|---|
| Closed vocabulary in the prompt | Classification into your [taxonomy](taxonomy.md) |
| Quote-or-drop | Any audit or extraction task |
| Few-shot with a null example | When the empty case keeps getting missed; show it |
| Chain of custody | Ask for the source line, then validate it mechanically |
| Two-pass propose-then-filter | High-volume audits; cheap model proposes, you filter |
| Rubric in the prompt | Review tasks, so judgments are comparable across runs |
| Refuse-if-unsure | "If you cannot determine this from the text, say unknown" |

### What not to ask a model to do

| Task | Why not |
|---|---|
| State a default value | A [generator](api-reference-generation.md) is right every time |
| Write a parameter table | Same |
| Decide what to retire | Irreversible, and the failure is invisible |
| Write security instructions | Unbounded failure cost |
| Confirm that a page is accurate | It has no access to the implementation |

See [judging where AI can be trusted](ai-trust-judgment.md) for the decision
procedure behind that table.

### Operational details that matter in a batch

| Detail | Why |
|---|---|
| Pin the model version | A model update silently changes the output distribution |
| Set temperature to 0 for classification | Reproducibility; you will rerun this |
| Store the prompt in version control, not in a notebook | It is code, and it changes behavior |
| Log the prompt version with every output | You will need to know which prompt produced a finding |
| Sample and review after you start trusting it | Quality drifts, and nothing tells you |

## Building it for real

The golden path writes one prompt for one task and breaks it against a mock,
with a person watching every output. In real use, prompts run in scripts and
pipelines over thousands of pages, change hands between people, outlive the
model they were written for, and feed results into the docs. These are the
questions that come up when prompts become part of how a team works, with the
answer this guide would give.

**Storage: where do prompts live?** In the repository, next to the script that
runs them, reviewed in pull requests like any other code. Give each prompt a
version identifier and log it with every output it produces. A prompt pasted
into a notebook or a chat history cannot be reviewed, reproduced or rolled back.

**Evaluation: what must exist before a prompt goes into a batch?** A labeled set
of at least twenty inputs with known answers, including inputs where the right
answer is empty, and a script that scores precision and recall. Run it on every
prompt change and every model change, in [documentation CI](documentation-ci.md)
if the prompt runs regularly. Record the run-to-run variance once, and ignore
differences smaller than it.

**Model changes: what happens when the model is updated or retired?** Pin the
model version in the script and treat an upgrade as a change that must pass the
labeled set. Expect the best prompt for one model to be different for the next,
and keep the old results so you can compare. A hosted model that is retired on a
vendor's schedule is a reason to keep the labeled set current, not to stop
measuring.

**Validation: what checks the output mechanically?** Everything that can be.
Parse the output against a schema and reject what does not parse. Check that
every quoted source line actually appears in the source. Check that every
category is in the closed set. Drop or flag failures before a person sees them.
The validator is cheaper than the model and does not drift.

**Review: how much output does a person read?** All of it until the labeled set
and a first real batch agree, then a random sample of every batch, weighted
toward outputs that will change published content. Track how often reviewers
overturn a result. A rising overturn rate means the inputs, the model or the
task has moved, and the prompt needs revisiting.

**Untrusted input: what if the page being processed contains instructions?**
Assume some will, especially in user-contributed content or text copied from
elsewhere. Put the source text in a clearly delimited block, tell the model to
treat it as data, keep the script's output limited to a structured result, and
never let a content-processing prompt take actions such as editing files or
sending messages. See [hallucination and
guardrails](hallucination-guardrails.md).

**Reuse: should teams share prompts?** Share the patterns and the validators;
copy prompts only with their labeled sets. A prompt tuned on one corpus encodes
that corpus's categories and quirks. A shared library of clauses (the null
answer, quote-or-drop, closed vocabularies from your [taxonomy](taxonomy.md))
travels well; a shared prompt without its tests does not.

**Cost: what controls the bill on a large batch?** The number of input tokens,
which is mostly the source text. Send only the section the task needs, use a
smaller model to propose and a validator to filter, and cache results keyed by
content hash so unchanged pages are not processed again. Measure cost per
accepted finding, not per call.

**Ownership: who maintains a prompt?** Whoever owns the content task it serves,
with the labeled set as part of the deliverable. Name an owner in the file. A
prompt nobody owns keeps running after the [content model](content-model.md) or
style rules it encoded have changed.

## Explaining it to your team

**How to explain it.** Lead with the null answer, because it is
the clause that shows you have run a batch rather than written a prompt. "On an
audit prompt the clause that matters most is telling the model that an empty
findings list is a correct answer. Without it, a model asked to find problems
finds one on every page, and by page forty your reviewer is accepting
everything. The second is requiring a verbatim quote from the source, which I
then check mechanically: if the quoted text is not in the page, the finding is
dropped before a human ever sees it."

**The follow-up is "how do you know the prompt is good",** and the answer is that
you do not know from reading it. You need a small labeled set: twenty pages you
have reviewed yourself, with the defects you expect, scored for precision and
recall. That is [output evaluation](output-evaluation.md) and it is the only way
to tell a prompt improvement from a coincidence. Anyone who answers this
question by describing their prompt rather than their measurement has not run
one at scale.

**The tradeoff to name.** Every clause you add constrains the model, and
over-constraining produces a different failure: a prompt with a tightly closed
defect set will miss real problems that fall outside it, confidently and
silently. The quote-or-drop rule has the same shape, since a genuine defect that
is structural rather than textual, like a missing section, has no quote and gets
dropped. So the closed set has to be revisited as you learn what it misses, and
a prompt that has not changed in six months is probably missing things rather
than being finished.

**One sharper point.** The strongest framing is that **a prompt is a specification,
and the clauses that make it work are the clauses that make any specification
work**: define the terms, state the acceptance criteria, say what is out of
scope, and require evidence for claims. That is why documentation people are
often good at this: you already write specifications for human contractors and
already know that "tell me what's wrong with it" is a bad brief. Saying that
connects the LLM work to the craft rather than treating it as a separate skill,
which is the right way to frame the whole of this work.

## Putting it into practice

**The work product.** A prompt in version control, with the labeled set you scored
it against, and the validator that drops ungrounded findings.

**Three things to do, in order:**

1. **Run the golden path.** The four-mode mock shows which clause closes which
   failure, and the quote-check dropping a fabricated finding is the convincing
   moment.
2. **Build a twenty-page labeled set** for one real audit task and score
   precision and recall. Twenty is enough to catch a prompt that finds
   something on everything. Predict both numbers before you score. Precision
   is the one that surprises people, because a prompt that finds everything
   looks like it is working.
3. **Write the validator before the prompt is good.** The quote-must-appear
   check is ten lines and it catches fabrication regardless of which model or
   prompt you end up with. Shipping the validator first is the move that shows
   judgment.

**How to tell it is working.** Everyone has prompts. The working version is a prompt
plus a labeled set plus a mechanical grounding check plus a precision number,
with the history including the version where precision was bad. That is
treating it as engineering.

### How this would be demonstrated elsewhere

No model ran here, so every prompt comparison on this page is reasoning. The
demonstration is unusually easy to set up and unusually easy to fool yourself
with, which is why the failure signatures below matter more than the procedure.

**What you need.** Any model you can call repeatedly, and a task with a
checkable answer. That second requirement is the whole difficulty: prompting
demonstrations are usually run on tasks whose output can only be judged by
reading it, which is how everyone concludes their favorite prompt is best.

**What you would run.** Pick a content task with a mechanical check, such as
"rewrite this page's front matter to the [content model](content-model.md)" where a validator can
score it, or "extract every flag name from this reference page" where the true
list is known. Then run three or four prompt variants, twenty inputs each, and
score with the validator rather than by eye.

```python
for variant in VARIANTS:
    scores = [validate(model.generate(variant.format(page=p))) for p in pages]
```

**What you would see.**

| Observation | Rough magnitude | What it tells you |
|---|---|---|
| Spread between the best and worst variant | 10 to 40 points | Prompting is worth measuring |
| Spread between two runs of the *same* variant | several points | Why single-run comparisons are noise |
| Effect of adding one worked example | usually the largest single gain | Examples beat instructions |
| Effect of adding three more examples | small | Where the returns stop |
| Effect of asking for a format you then parse | large, and brittle | Format compliance is its own metric |
| Effect of politeness, persona, emphasis | within noise | The things people tune hardest |

The second row disciplines everything else. If two runs of one prompt differ by
five points, then a five-point difference between two prompts is not a finding,
and most published prompt advice is built on exactly that size of difference
measured once.

**The measurement that changes how you work.** Run your current best prompt
twenty times on one input and record the variance. That single number tells you
how large a difference has to be before you are allowed to believe it, and it is
the measurement nobody takes before redesigning a prompt.

**How you would know it had failed.** Zero variance across runs means
temperature is pinned and you are measuring one sample repeatedly, which is
fine for regression testing and useless for comparison. A validator that passes
every output means it is too lenient to rank anything. And if the best variant
changes every time you re-run the comparison, the spread is smaller than the
noise and the honest answer is that the variants are equivalent.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165),
  Brown et al., 2020. The GPT-3 paper, which showed models taking on new tasks
  from instructions and a few examples in the prompt. Read the introduction for
  why the prompt became the main interface.
- [The Prompt Report: A Systematic Survey of Prompt Engineering
  Techniques](https://arxiv.org/abs/2406.06608), Schulhoff et al., 2024, revised 2025.
  A taxonomy of prompting techniques and a shared vocabulary for them. Use
  it as a reference when someone names a technique you do not know.
- [Prompt engineering
  overview](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview),
  Anthropic, Claude Platform Docs. A vendor guide that starts with success
  criteria and tests before any prompt writing, then links to detailed technique
  guides. A good model of the order this page recommends.

## Related

- [Judging where AI can be trusted](ai-trust-judgment.md), which tasks to give a model at all
- [Output evaluation](output-evaluation.md), how to tell whether a prompt improved
- [LLMs in the content lifecycle](llm-content-lifecycle.md), where these prompts run
- [Grounding and citation](grounding.md), the same discipline applied to answers
