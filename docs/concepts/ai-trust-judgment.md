---
title: Judging where AI can be trusted
summary: Deciding which content tasks an LLM can own, which it can draft, and which it must never touch.
description: Deciding which content tasks an LLM can own, which it can draft, and which it must never touch.
diataxis: explanation
audience: developer
concept: ai-trust-judgment
tags: [craft, core]
---

# Judging where AI can be trusted

*Deciding which content tasks an LLM can own, which it can draft, and which it must never touch.*

`core` · difficulty 2 · 4h

> Deciding where AI output can be trusted and where a human must check it.


**Prerequisites:** [Prompting for content work](prompting.md)

## What it is

Deciding, per task, whether an LLM can own it, draft it for review, or must not
be used on it at all. The judgment rests on one question: **what does a wrong
output cost, and would anyone notice?**

It is a design skill rather than a prompting skill. The output is usually a
pipeline with a human in a specific place, not a better prompt.

## Overview

Language models made a new kind of content work cheap: drafting, rewriting,
classifying and summarizing at a volume no team could staff. They did not make
it reliable. A model produces fluent text whether or not it is right, and
fluency is exactly the signal a tired reviewer uses to decide that something is
fine. The problem this page addresses is deciding, task by task, how much of the
work a model should do and where a person has to stand.

**The idea is older than language models.** Human factors research on automation
in cockpits, control rooms and clinics spent decades on the same question: which
functions to hand to a machine, and what happens to the people who supervise it.
Two findings carry over directly. Automation changes the human's job from doing
the work to monitoring it, and people are poor monitors of a system that is
usually right. They come to rely on it and stop checking, which researchers call
automation bias or complacency. Recent AI guidance restates the lesson. The NIST
AI Risk Management Framework asks organizations to define and document human
oversight, and OWASP lists overreliance on model output as part of the
misinformation risk.

**The judgment on this page reduces that literature to two questions.** What
does a wrong output cost, and would anyone notice it? Those two axes give the
four cells in the golden path. Cost is about consequences for the reader, not
effort for the writer. Visibility is about whether anything in the system, a
test, a reader, a parser, would disagree with a wrong answer before it does
damage. The dangerous cell is high cost with invisible failure, because nothing
pushes back on a confident, wrong sentence.

**A third question comes before both: is a model the right mechanism at all?**
Much of documentation is generated or checked deterministically already.
[Generated API reference](api-reference-generation.md), [link
checking](link-checking.md) and [code-sample
validation](code-sample-validation.md) are right every time within their scope.
Replacing any of them with a model trades a guarantee for a probability. The
common mistake is not trusting a model too much on a hard task; it is using one
on a task that never needed judgment.

**Gates are what move a task between cells.** A runnable code sample drafted by
a model is risky on its own and much less risky behind a test that executes it
in CI. The gate does not make the model better. It makes the failure visible,
which changes the verdict. This is why trust here is a property of a pipeline
rather than of a model, and why [output evaluation](output-evaluation.md) and
[hallucination guardrails](hallucination-guardrails.md) belong in the same
design conversation.

**Compared with the alternatives, the approach is deliberately conservative.**
One alternative is a blanket policy, either "no AI in the docs" or "AI writes,
humans skim." Both are easy to state and both fail: the first gives up cheap
wins on proposals and triage, and the second puts unreviewed facts in front of
readers. Another alternative is to trust benchmark scores. Benchmarks measure a
model on someone else's tasks and tell you little about your corpus, your
defaults or your security pages.

**The limits are human ones.** A review step only works if reviewers have time,
context and a reason to reject. Review queues that are too long get
rubber-stamped, and a reviewer who has accepted forty correct proposals will
accept the forty-first wrong one. The design work is therefore in making review
small, specific and cheap, which is why the golden path prints a proposal with a
reject reason rather than applying an edit.

**For documentation teams, the payoff is credibility.** Readers cannot tell
which sentences a model wrote, and they should not have to. A team that can say
which tasks it automates, which it reviews and which it refuses, and why, can
use models heavily without spending the trust that makes documentation worth
reading.

## How this applies to your role

It shows up in two places. One is the practical skill of applying [LLMs](llm-content-lifecycle.md) to
content workflows: [prompting](prompting.md), retrieval and [grounding](grounding.md), [output evaluation](output-evaluation.md). The
other is the responsibility of automating the content lifecycle, from drafting
and updating to auditing, with checks for [freshness](freshness-monitoring.md), code accuracy and
[terminology drift](terminology-drift.md), **and human review where judgment matters**.

That last clause is the job. The hard question is not whether you can get an
LLM to write a page. It is where you put the human, and that is a question
about failure cost, not about model capability.

On a Tuesday it is a sequence of small decisions that compound. You are
auditing 400 pages for stale version references. An LLM can find candidates
reliably and cannot decide which are actually wrong, so it proposes and you
dispose. Then someone suggests using it to generate the reference tables from the
source, and the right answer there is no. A reference table should be
*generated from the code*, deterministically. An LLM that is right 97 percent
of the time on parameter defaults is a worse tool than mkdocstrings being
right every time.

That second decision is the one that distinguishes judgment from enthusiasm.
**The question is not "can the model do this", it is "is a model the right
mechanism".** A deterministic generator beats a reliable LLM wherever one is
available, and a great deal of documentation work has one available.

## The golden path

Classify a real set of content tasks by failure cost, then build the one that
sits in the interesting middle. Forty minutes.

**Step 1: the two axes that decide everything**

```bash
mkdir -p trust-drill && cd trust-drill
cat > axes.md <<'EOF'
                    WOULD ANYONE NOTICE A WRONG OUTPUT?

                        Yes, quickly        No, or not for months
                    +-------------------+-------------------------+
  COST   Low        |  LLM OWNS IT      |  LLM DRAFTS, YOU REVIEW |
  OF A              |                   |                         |
  WRONG  High       |  LLM DRAFTS,      |  DO NOT USE AN LLM      |
  OUTPUT            |  YOU REVIEW       |  (generate it instead)  |
                    +-------------------+-------------------------+
EOF
cat axes.md
```

The bottom-right cell is the one people get wrong. High cost plus invisible
failure is where an LLM is most dangerous and most tempting, because the output
looks right and nothing contradicts it.

**Step 2: classify real tasks**

```bash
cat > tasks.md <<'EOF'
| Task                                        | Cost | Noticed?   | Verdict |
|---------------------------------------------|------|------------|---------|
| Suggest a page title                        | low  | yes        | owns    |
| Draft a summary for front matter            | low  | yes        | owns    |
| Find pages mentioning a deprecated flag     | low  | yes        | owns    |
| Rewrite a paragraph for clarity             | low  | yes        | owns    |
| Propose which stale pages need review       | low  | yes        | owns    |
| Draft release notes from a changelog        | med  | yes        | drafts  |
| Write a how-to for a feature you know       | med  | yes        | drafts  |
| Audit 400 pages for terminology drift       | low  | no         | drafts  |
| Write a parameter reference table           | high | no         | NEVER   |
| State a default value                       | high | no         | NEVER   |
| Write a security instruction                | high | no         | NEVER   |
| Generate a runnable code sample             | high | yes (CI)   | drafts* |
| Decide what content to retire               | high | no         | NEVER   |
EOF
cat tasks.md
echo
echo "* drafts only because code-sample validation makes the failure visible."
echo "  Without that gate it belongs in the NEVER row."
```

That footnote is the whole idea: **a gate can move a task between cells.** Trust
is not a property of the task, it is a property of the task plus the checks
around it.

**Step 3: build the interesting one**

Terminology drift is low cost, invisible, high volume. That is the cell where an
LLM proposes and a human disposes, and where the design work is in making review
cheap.

```bash
mkdir -p docs
cat > docs/a.md <<'EOF'
# Getting started
Clone the repo and install the deps. The repo has a sample config.
EOF
cat > docs/b.md <<'EOF'
# Contributing
Fork the repository, then open a pull request against main.
EOF
cat > docs/c.md <<'EOF'
# Troubleshooting
If the PR build fails, check the repo settings and re-run the job.
EOF

cat > terms.yaml <<'EOF'
# The approved term, and the variants that should become it.
repository:
  - repo
  - repos
pull request:
  - PR
  - MR
  - merge request
EOF

cat > audit.py <<'PY'
"""Find terminology drift and emit a reviewable proposal, not an edit.

The LLM-shaped part of this task is judging whether a hit is really drift:
"PR" in prose is drift, "PR" inside a code block or a URL is not. This script
is the deterministic half, and it exists to make the human review cheap enough
to actually happen. That division is the point: automate the finding, keep the
deciding.
"""
import re
import sys
from pathlib import Path

import yaml


def main(docs: Path, terms_file: Path) -> int:
    terms = yaml.safe_load(terms_file.read_text(encoding="utf-8"))
    proposals = []

    for page in sorted(docs.glob("*.md")):
        lines = page.read_text(encoding="utf-8").splitlines()
        in_fence = False
        for number, line in enumerate(lines, 1):
            if line.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for approved, variants in terms.items():
                for variant in variants:
                    if re.search(rf"\b{re.escape(variant)}\b", line):
                        proposals.append(
                            (page.name, number, variant, approved, line.strip())
                        )

    for name, number, variant, approved, text in proposals:
        print(f"{name}:{number}")
        print(f"  {variant!r} -> {approved!r}")
        print(f"  {text}")
        print("  [ ] accept   [ ] reject (quoting a UI label, a URL, or a proper noun)")
        print()

    print(f"{len(proposals)} proposals for review. Nothing has been changed.")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path("docs"), Path("terms.yaml")))
PY
python3 audit.py
```

**Step 4: check that the design holds where it matters**

````bash
cat >> docs/c.md <<'EOF'

Run this:

```bash
# clone the repo first
gh repo clone example/widget
```
EOF
python3 audit.py | tail -3
echo
echo "The 'repo' inside the fenced block was not proposed. Fence awareness is"
echo "deterministic; asking a model to respect code blocks is not."
````

**What you built.** A pipeline that proposes and never edits, with a review line
per proposal and a reject reason prompted. The LLM's job in the full version is
pre-filtering the proposals it can tell are false positives, which reduces human
review without ever giving the model write access.

Note which half is deterministic. **Fence awareness is a parser's job**, and
handing it to a model would be choosing unreliability for no reason.

## Reference

### The decision, as four questions

| Question | If the answer is bad news |
|---|---|
| What does a wrong output cost? | Raise the review level |
| Would anyone notice, and how fast? | Invisible failure is the dangerous case |
| Is there a deterministic alternative? | Use it. This question outranks the others |
| Can a gate make the failure visible? | A gate can promote the task one cell |

The third question is the one that gets skipped. Before asking how to prompt
well, ask whether the task is a generation problem at all.

### Tasks by verdict

| Verdict | Tasks |
|---|---|
| **LLM owns it** | Title suggestions, summaries, clarity rewrites, finding candidates, classifying pages, proposing review queues |
| **LLM drafts, human disposes** | Release notes from a changelog, first drafts of how-tos, terminology audits, freshness triage, test-case generation |
| **Never an LLM** | Parameter references, default values, version requirements, [security](security-documentation.md) instructions, anything about data handling, [retirement](content-retirement.md) decisions, anything a generator can produce |

### Why "never" for the last group

Not squeamishness. Three specific reasons:

| Reason | Example |
|---|---|
| A deterministic generator exists and is exactly right | [Generated API reference](api-reference-generation.md) beats a 97-percent-accurate table |
| The failure is silent and expensive | A wrong default costs each reader an afternoon and nothing flags it |
| The failure is unbounded | A wrong security instruction is not a documentation defect |

### What makes a gate good enough to promote a task

| Gate | Promotes |
|---|---|
| [Code-sample validation](code-sample-validation.md) | Generated samples, from never to drafts |
| [Doc test harness](doc-test-harness.md) | Generated examples in prose |
| [Link checking](link-checking.md) | Generated cross-references |
| A human review queue with a reject reason | Any high-volume audit |
| [Output evaluation](output-evaluation.md) | Assistant answers, from unmeasured to measured |

A gate only counts if it **fails loudly and nobody can merge past it.** A gate
that produces a warning promotes nothing, because warnings are ignored.

### Where this judgment usually goes wrong

| Mistake | Consequence |
|---|---|
| Asking an LLM for facts a generator could produce | Confident, occasionally wrong reference |
| Trusting a task because the output reads well | Fluency is uncorrelated with accuracy |
| Review with no reject reason | Reviewers accept everything by the fortieth item |
| No sampling after the pipeline is trusted | Model or prompt changes silently degrade it |
| Treating "the model is better now" as a reason to remove the human | The failure cost did not change |

## Building it for real

The golden path classifies a dozen tasks once, by one person, on a small corpus
with a single term list. Real use means a team making these calls repeatedly,
under deadline pressure, with models and prompts that change underneath them.
These are the questions that come up, with the answer this guide would give.

**Ownership: who decides which cell a task sits in?** The documentation lead
owns the classification, and it lives in the repository as a short table next to
the pipeline code, reviewed like any other change. Individual writers should not
decide case by case, because that produces as many policies as writers and no
record of why.

**Review load: how do you keep human review from becoming a rubber stamp?** Cap
the queue so a reviewer can finish it in one sitting, and require a reject
reason from a short list. Track the acceptance rate per reviewer and per task.
If acceptance stays near 100 percent for weeks, either the filter is too loose
or nobody is reading; sample the accepted items to find out which.

**Model changes: what happens when the model or prompt is updated?** Treat it
like a dependency upgrade. Rerun the task's [evaluation
set](output-evaluation.md) before switching, and keep the old configuration
until the new one matches or beats it. A model that is better in general can be
worse on your task, and nothing in a vendor changelog will tell you.

**Drift after trust: how do you know a trusted pipeline is still good?** Sample
a fixed share of the outputs a model owns outright, every week, and have a
person check them. Owned tasks are the ones nobody looks at, so they are where
quiet degradation hides. Log the sample results so a trend is visible.

**Gates: what qualifies as a gate that can promote a task?** Only a check that
runs automatically, fails the build and cannot be bypassed without an explicit
override. A warning in a log promotes nothing. [Documentation
CI](documentation-ci.md) is where these gates belong, and a task promoted on the
strength of a gate drops back a cell the day the gate is disabled.

**Disclosure: should readers be told that a model was involved?** Record it
internally on every change, in the commit or the pull request, so an error can
be traced to the pipeline that produced it. Public disclosure is a policy
decision for the organization. This guide's position is that it matters less
than the review that happened, because readers judge content by whether it is
right.

**Sensitive content: what never goes to an external model?** Unreleased product
details, customer data and anything under embargo stay out of prompts to
third-party services unless the contract and the security team allow it. Write
the rule down next to the task table, and route [security
documentation](security-documentation.md) through people only.

**Audit trail: how do you reconstruct what happened when a wrong statement
ships?** Keep the prompt, model version, input and output for every
model-assisted change, linked to the commit. Without that record, a postmortem
can only guess whether the error came from the model, the reviewer or the source
material.

## Explaining it to your team

**How to explain it.** Lead with a refusal, because the
refusals are where the judgment is visible. "I use an LLM to find candidate pages
for a terminology audit and to pre-filter the false positives, with a human
accepting each change. I do not use one to write parameter tables, because
mkdocstrings generates them from the signatures and is right every time. A
model that is right 97 percent of the time on defaults is a worse tool than a
generator, even though it is more impressive."

**The follow-up is "what about now that models are better",** and it is a real
question rather than a trap. The answer is that model capability changes which
cell a task sits in on the *cost* axis, slowly, and changes nothing about the
visibility axis. The reason not to generate a default value is not that the
model cannot usually get it right. It is that when it is wrong, nothing in the
system disagrees with it. That property is about the pipeline, not the model, so
it does not improve with the model.

**The tradeoff to name.** Every human review step you add is a step that
will be skipped under deadline pressure, and a review queue nobody works is
worse than no automation, because the proposals accumulate and the corpus looks
audited. So the design constraint is not "where should a human review" but
"where can a human review *cheaply enough that they will*". That is why the
golden path's script prints a reject reason prompt: a reviewer who has to think
about why rejects less carelessly, and a reviewer facing 400 undifferentiated
proposals accepts all of them.

**One sharper point.** The strongest version of this judgment is that **an LLM is
the right tool for tasks where the output is a proposal and the wrong tool for
tasks where the output is a fact.** Proposals are cheap to reject; facts are
expensive to be wrong about and nothing rejects them. Almost every good
LLM-in-documentation design turns a fact-production task into a
proposal-production task, and almost every bad one does the reverse.

## Putting it into practice

**The work product.** A pipeline with the human in a documented place, and a written
list of tasks you decided not to automate, with reasons. The second half is rarer and more useful.

**Three things to do, in order:**

1. **Classify twenty real content tasks** on the two axes. An hour. The output
   is a table your team can use, and the "never" rows are the interesting part.
2. **Build the proposal pipeline from the golden path** against a real corpus,
   with a real term list. Measure how many proposals a reviewer accepts; if it
   is above 95 percent your filter is too loose and the review is theater.
3. **Write down one thing you refused to automate and why.** One paragraph. This
   is the most direct record of the judgment this page is about, and almost
   nobody writes one down.

**How to tell it is working.** Enthusiasm about LLMs is universal and tells you
nothing. The sign that the judgment is working is a team that says "we would
not use a model for that, here is the generator we use instead", and a review
queue where reviewers still reject a meaningful share of proposals.

### How this would be demonstrated elsewhere

This is the only concept on the curriculum whose demonstration is a record of
being wrong, which is why it has none here: the project has no accumulated
history of predictions against outcomes.

**What you need.** No special tooling. A model, a log, and several months. The
instrument is a written prediction made *before* each delegated task, which is
the part that cannot be reconstructed afterward and the reason this cannot be
demonstrated retrospectively.

**What you would run.** Before handing any task to a model, write down one line:
what you expect it to get right, what you expect to have to fix, and how you
will check. Afterward, record what actually happened. Thirty entries is enough
to be interesting.

```
task                       predicted            actual               checked by
draft the API reference     structure ok,       structure ok,        validator
                            names wrong          two names invented
```

**What you would see.**

| Pattern | What it tells you |
|---|---|
| Tasks you predicted well | Where your model of the tool is calibrated |
| Tasks it did better than predicted | Where you are over-reviewing, and paying for it |
| Tasks it did worse | The real boundary, which is narrower than the discourse suggests |
| Tasks you could not check | The actual danger: not inaccuracy, unverifiability |
| Drift over months | Whether your judgment is updating or hardening |

The fourth row is the one worth the exercise. The decisive question is almost
never "can the model do this" but "if it does it wrong, will I notice", and a
prediction log makes that visible in a way no benchmark does. Tasks whose output
you cannot verify are the ones to refuse regardless of how capable the tool
looks.

**How you would know it had failed.** A log where you were right every time is
a log written afterward; genuine prediction produces surprises at a decent
rate. A log with no refusals means the judgment is not being exercised, only
the tool. And if every entry's check is "I read it and it looked fine", the
exercise has recorded confidence rather than accuracy, which is the thing it
exists to distinguish.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Artificial Intelligence Risk Management Framework (AI RMF
  1.0)](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf), National
  Institute of Standards and Technology (NIST AI 100-1), January 2023. The
  standard vocabulary for trustworthy AI and for documenting human oversight.
  Read the trustworthiness characteristics and the MAP and GOVERN functions.
- [Guidelines for Human-AI
  Interaction](https://www.microsoft.com/en-us/research/publication/guidelines-for-human-ai-interaction/),
  Amershi et al., Microsoft Research, CHI 2019. Eighteen design guidelines
  tested against real products, several of them about when a system is wrong and
  how people correct it.
- [LLM09:2025
  Misinformation](https://genai.owasp.org/llmrisk/llm092025-misinformation/),
  OWASP Gen AI Security Project, 2025. A short entry on overreliance on model
  output, with mitigations that map onto human review and automatic validation.
- [Explainability +
  Trust](https://pair.withgoogle.com/chapter/explainability-trust/), Google
  People + AI Research, People + AI Guidebook (undated). A practical chapter on
  calibrating how much people rely on a system, including raising scrutiny when
  stakes are high.

## Related

- [Prompting for content work](prompting.md), the mechanics
- [Output evaluation](output-evaluation.md), how you know it is working
- [LLMs in the content lifecycle](llm-content-lifecycle.md), where this gets applied
- [Hallucination and guardrails](hallucination-guardrails.md), the failure mode
- [Generated API reference](api-reference-generation.md), the deterministic alternative
