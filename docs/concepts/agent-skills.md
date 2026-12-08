---
title: Agent skills and context kits
summary: Packaging the conventions an agent needs before it writes anything, so it does not have to infer them from the code.
description: Packaging the conventions an agent needs before it writes anything, so it does not have to infer them from the code.
diataxis: explanation
audience: developer
concept: agent-skills
tags: [ai, core]
---

# Agent skills and context kits

*Packaging the conventions an agent needs before it writes anything, so it does not have to infer them from the code.*

`core` · difficulty 2 · 4h

> Packaging instructions and context so agents can do a task the way your team does it.


**Prerequisites:** [Model Context Protocol](mcp.md), [Templates and scaffolding](templates-scaffolding.md)

**Leads to:** [Agentic workflows](agentic-workflows.md)

## What it is

Instructions written for an agent rather than for a person: the conventions,
the commands, the things it must not do, loaded before it starts work. A
**context kit** is the bundle of files an agent reads to orient itself in a
repository. An **agent skill** is a narrower thing: instructions for one kind of
task, loaded when that task comes up.
They are the main way to make a repository usable by [coding agents](coding-agents.md), and a rule that matters should live in a [prose linter](prose-linting.md) or a test as well, because an agent can skip an instruction it was given.

The distinction that matters is not the naming. It is that **this content is
read by something that will act on it immediately and cannot ask a follow-up
question.**

## Overview

Every repository carries rules that live in people's heads: where a file goes,
which words are banned, which command proves the work is done. A new teammate
learns them over weeks of review comments. A coding agent starts every session
with none of them and cannot ask, so it fills the gap with plausible guesses
drawn from the code around it. Context kits and agent skills are the written
answer to that gap: instructions placed where an agent will read them before it
acts.

**The idea is old; the consumer is new.** [Contributing guides](contributor-onboarding.md), style guides and
onboarding checklists already did this job for people. What changed is that the
reader now acts immediately, reads every word every time, and follows an
ambiguous rule in whichever direction is easiest. That shifts the writing toward
short, checkable rules and away from rationale and persuasion.

**There are two shapes, and the difference is when they load.** A context kit,
usually a file such as `AGENTS.md` or `CLAUDE.md` at the repository root, is
read at the start of every session. Tools differ in how they combine nested
files; the `AGENTS.md` convention says the file nearest to the code being edited
wins. An agent skill is a folder with a `SKILL.md` file whose name and
description are loaded up front, and whose body, scripts and reference files are
loaded only when a task matches. Anthropic introduced skills in October 2025 and
later published the format as an open specification, so the same folder can work
in more than one tool. The pattern behind skills is progressive disclosure: pay
a few words of context for every capability, and the full cost only for the one
in use.

**Both compete with the task for the same space.** Anthropic's guidance on
context engineering treats the context window as a budget that degrades as it
fills, and recommends the smallest set of high-signal instructions that gets the
result. That is the argument for a short always-on kit and for moving anything
long, occasional or procedural into a skill. It is also the argument for
pointing at the [MCP server](mcp.md) or the published docs rather than pasting
them in: content copied into a kit is a second copy that will drift.

**A kit is compared with three alternatives, and it beats none of them alone.**
A [prose linter](prose-linting.md) or a validator enforces a rule; a kit only
states it, and an agent can skip it. A [template or
scaffold](templates-scaffolding.md) makes the right structure the default, which
is stronger than describing it. A tool such as [MCP](mcp.md) answers questions
on demand instead of loading answers in advance. The kit's job is to connect
these: name the gates, name the commands that run them, name the template, and
forbid the shortcuts. That is why this page derives the kit from CI rather than
writing it from memory.

**The limits are real.** Instructions influence behavior without binding it, so
anything that must hold needs a check behind it. Formats and filenames still
differ between tools, and the practice of measuring a kit's effect is thin;
repeated review comments are the best signal most teams have. A skill is also
code that runs with the agent's permissions, so a third-party skill deserves the
same review as a third-party script.

**For documentation work this is home ground.** A kit is documentation for a
reader that cannot ask a follow-up question, which is the hardest audience
technical writers already know how to serve. The skills involved, extracting
[tribal knowledge](sme-interviews.md), writing [closed
vocabularies](taxonomy.md), stating procedures as steps with a checkable end,
are the craft, aimed at [coding agents](coding-agents.md) instead of new hires.
A team that owns its style guide and CI is the natural owner of the kit that
summarizes them.

## How this applies to your role

Agent skills and context kits sit alongside `llms.txt` and MCP in the set of
AI-ready outputs, and the most useful of them are libraries backed by your
documentation rather than written from memory.

This is one of the newest ideas in the guide and the one with the least
settled practice, which is exactly why it is worth having an opinion about. The
underlying need is old and the tooling is three years old at most.

What makes it `core`: it is the only AI-ready artifact aimed at an agent that
**writes** rather than one that answers. An assistant that gets something wrong
produces a bad answer. An agent that gets your conventions wrong produces a
pull request that looks plausible and violates six rules nobody wrote down,
and a reviewer spends longer fixing it than writing it would have taken.

On a Tuesday it is a recurring cost you can see in review comments. Every agent
pull request against the docs repo gets the same four notes: the page is missing
front matter, it uses "repo" instead of "repository", it was put in `guides/`
instead of by [Diátaxis](diataxis.md) type, and the code sample is not runnable so CI fails.
Those four notes are **tribal knowledge about a repository**, they are the same
four every time, and they are a context kit that nobody has written.

## The golden path

Write a context kit for a real repository, then test it the only way that
works: by checking whether the conventions in it are the ones CI enforces.
Thirty-five minutes.

**Step 1: find the conventions by looking at what CI rejects**

Do not write the kit from memory. Derive it from the gates, because a
convention that is not enforced is a preference and a gate that is not
documented is a trap.

```bash
mkdir -p skills-drill && cd skills-drill
mkdir -p docs/how-to .github/workflows styles

cat > .github/workflows/docs.yml <<'EOF'
name: docs
on: [pull_request]
jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - run: python validate_frontmatter.py docs/
      - run: vale docs/
      - run: python -m pytest tests/test_doc_samples.py
EOF

cat > validate_frontmatter.py <<'PY'
"""The real content model. Five required fields, two closed vocabularies."""
import sys
from pathlib import Path

import yaml

REQUIRED = ("title", "summary", "diataxis", "audience", "updated")
DIATAXIS = ("tutorial", "how-to", "reference", "explanation")
AUDIENCES = ("new-user", "developer", "operator", "contributor")
DIRECTORIES = {"tutorial": "tutorials", "how-to": "how-to",
               "reference": "reference", "explanation": "explanation"}


def main(root: Path) -> int:
    failures = []
    for page in sorted(root.rglob("*.md")):
        text = page.read_text(encoding="utf-8")
        if not text.startswith("---"):
            failures.append(f"{page}: no front matter")
            continue
        meta = yaml.safe_load(text.split("---")[1]) or {}
        for field in REQUIRED:
            if field not in meta:
                failures.append(f"{page}: missing {field!r}")
        if meta.get("diataxis") not in DIATAXIS:
            failures.append(f"{page}: diataxis must be one of {list(DIATAXIS)}")
        elif page.parent.name != DIRECTORIES[meta["diataxis"]]:
            failures.append(
                f"{page}: a {meta['diataxis']} page belongs in "
                f"{DIRECTORIES[meta['diataxis']]}/"
            )
        if meta.get("audience") not in AUDIENCES:
            failures.append(f"{page}: audience must be one of {list(AUDIENCES)}")
    for failure in failures:
        print(f"CONTENT MODEL  {failure}", file=sys.stderr)
    print(f"{'FAIL' if failures else 'ok'}: {len(failures)} violation(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
PY

cat > styles/Terms.yml <<'EOF'
extends: substitution
level: error
message: "Use '%s' instead of '%s'."
swap:
  repo: repository
  PR: pull request
  docs site: documentation site
EOF
ls -R | head -20
```

**Step 2: write the kit, derived from those gates**

````bash
cat > AGENTS.md <<'EOF'
# Working in this repository

You are editing a documentation corpus with a validated content model. The
checks below run on every pull request and will reject work that ignores
them. Read this before creating or editing any page.

## Before you write a page

Run `python validate_frontmatter.py docs/` to see the current state. It must
pass before and after your change.

## Required front matter

Every page needs exactly these five fields:

```yaml
---
title: Rotate an API key
summary: Replace a key without downtime.
diataxis: how-to
audience: operator
updated: 2026-10-26
---
```

- `diataxis` must be one of: `tutorial`, `how-to`, `reference`, `explanation`.
- `audience` must be one of: `new-user`, `developer`, `operator`, `contributor`.
- Do not invent values for either. Adding one is a change to
  `validate_frontmatter.py` and needs a human.

## Where a page goes

The directory is determined by `diataxis`, not by topic:

| `diataxis` | directory |
|---|---|
| `tutorial` | `docs/tutorials/` |
| `how-to` | `docs/how-to/` |
| `reference` | `docs/reference/` |
| `explanation` | `docs/explanation/` |

There is no `guides/` directory. A page about a task is a `how-to`.

## Terminology

`vale docs/` fails the build on these. Use the right-hand column:

| Do not write | Write |
|---|---|
| repo | repository |
| PR | pull request |
| docs site | documentation site |

## Code samples

Every fenced `python` block in `docs/` is extracted and executed by
`tests/test_doc_samples.py`. A sample that cannot run standalone must be
marked:

```python
# docpack: skip
client.connect(SECRET_TOKEN)
```

Prefer making the sample runnable over skipping it.

## What to do when you are unsure

Stop and say so. Specifically:

- **Do not add a value** to `diataxis` or `audience`.
- **Do not create a new top-level directory.**
- **Do not edit `validate_frontmatter.py` or `styles/`** to make your page
  pass. If a rule is wrong, say which rule and why, and leave it alone.
- **Do not mark a sample `skip`** just because it fails. Find out why first.

The last one matters most: the escape hatches in this repository are load
bearing, and widening one to get a green build defeats the gate for everyone.
EOF
wc -l AGENTS.md
````

**Step 3: test the kit against the gates**

A context kit is documentation, so it rots like documentation. The test that
matters is whether it still describes what CI enforces.

```bash
cat > test_kit.py <<'PY'
"""Check the context kit against the checks it claims to describe.

This is the only test of a context kit that catches the failure that
matters. A kit is read by something that cannot ask a follow-up question, so
a stale instruction in it is not a confusing sentence, it is a wrong action
taken confidently.

Five checks:
  VOCABULARY  every value the kit lists must be in the validator
  COMPLETE    every value the validator accepts must be in the kit
  REQUIRED    the kit's required fields match the validator's
  MAPPING     the kit's directory mapping matches the validator's
  COMMANDS    every command the kit tells an agent to run must exist
"""
import re
import sys
from pathlib import Path

import validate_frontmatter as validator

kit = Path("AGENTS.md").read_text(encoding="utf-8")
failures = []

# 1. Values the kit lists are real.
for field, allowed in (("diataxis", validator.DIATAXIS),
                       ("audience", validator.AUDIENCES)):
    match = re.search(rf"`{field}` must be one of: (.+?)\.", kit)
    if not match:
        failures.append(f"the kit does not state the allowed values for {field!r}")
        continue
    listed = set(re.findall(r"`([a-z-]+)`", match.group(1)))
    unreal = listed - set(allowed)
    if unreal:
        failures.append(f"{field}: kit lists {sorted(unreal)}, validator rejects them")
    # 2. Values the validator accepts are all in the kit.
    undocumented = set(allowed) - listed
    if undocumented:
        failures.append(
            f"{field}: validator accepts {sorted(undocumented)}, kit omits them"
        )

# 3. Required fields match.
listed_fields = set(re.findall(r"^- `(\w+)`", kit, re.M)) | set(
    re.findall(r"^(\w+):", kit.split("```yaml")[1].split("```")[0], re.M)
)
missing = set(validator.REQUIRED) - listed_fields
if missing:
    failures.append(f"required fields {sorted(missing)} are not shown in the kit")

# 4. Directory mapping matches.
for kind, directory in validator.DIRECTORIES.items():
    if f"docs/{directory}/" not in kit:
        failures.append(f"the kit does not mention docs/{directory}/ for {kind}")

# 5. Every command the kit tells an agent to run exists.
for command in re.findall(r"`(python [\w./]+\.py[^`]*|vale [^`]+)`", kit):
    target = command.split()[1]
    if target.endswith(".py") and not Path(target).exists():
        failures.append(f"the kit says to run {command!r} but {target} does not exist")

for failure in failures:
    print(f"KIT DRIFT  {failure}", file=sys.stderr)
print(f"{'FAIL' if failures else 'ok'}: context kit matches the gates "
      f"({len(failures)} problem(s))")
sys.exit(1 if failures else 0)
PY
python3 test_kit.py; echo "exit=$?"
```

**Step 4: break the gate and watch the test catch the drift**

```bash
echo "--- someone adds a new audience to the validator and forgets the kit ---"
python3 - <<'PY'
import pathlib
p = pathlib.Path("validate_frontmatter.py")
p.write_text(p.read_text().replace(
    'AUDIENCES = ("new-user", "developer", "operator", "contributor")',
    'AUDIENCES = ("new-user", "developer", "operator", "contributor", "partner")'))
PY
python3 test_kit.py; echo "exit=$?"

echo
echo "--- and the reverse: the kit promises a command that was deleted ---"
python3 - <<'PY'
import pathlib
p = pathlib.Path("validate_frontmatter.py")
p.write_text(p.read_text().replace(
    'AUDIENCES = ("new-user", "developer", "operator", "contributor", "partner")',
    'AUDIENCES = ("new-user", "developer", "operator", "contributor")'))
PY
mv validate_frontmatter.py check_model.py
python3 - <<'PY'
# The test imports the validator, so point it at the new name to isolate the
# one thing being tested: the kit's command reference is now wrong.
import pathlib
p = pathlib.Path("test_kit.py")
p.write_text(p.read_text().replace("import validate_frontmatter as validator",
                                   "import check_model as validator"))
PY
python3 test_kit.py; echo "exit=$?"
mv check_model.py validate_frontmatter.py
```

**What you built.** A context kit derived from the gates rather than from
memory, and a test that fails when the two disagree in either direction.

That test is the contribution. **A context kit is read by something that cannot
ask you a follow-up question**, so a stale instruction is not a confusing
sentence, it is a wrong action taken confidently and then reviewed by a human
who assumes the agent was told correctly.

## Reference

### Kits, skills, and what goes where

| Artifact | Loaded | Contains |
|---|---|---|
| **Context kit** (`AGENTS.md`, `CLAUDE.md`) | Always, at the start | Conventions, commands, directory rules, prohibitions |
| **Agent skill** | When a matching task comes up | How to do one kind of work well |
| [MCP server](mcp.md) | On demand, as tool calls | Content the agent queries |
| [llms.txt](llms-txt.md) | By a model that fetches URLs | A map of the published corpus |

The division is about **when it is read**. A kit is always-on and therefore has
to be short. A skill is loaded on demand and can be long. Putting a thousand
words about release notes into the always-on kit spends context on every task
that has nothing to do with release notes.

### What belongs in an always-on kit

| Include | Why |
|---|---|
| The [closed vocabularies](taxonomy.md), listed in full | Otherwise it invents a value |
| Where files go, as a rule not examples | A rule generalizes; examples get pattern-matched |
| The commands CI runs | So it can check its own work before opening a pull request |
| Terminology the linter enforces | Cheapest possible review-comment elimination |
| Explicit prohibitions | The highest-value section. See below |
| What to do when unsure | "Stop and say so" needs saying |

| Leave out | Why |
|---|---|
| Anything a tool can answer | Put it behind [MCP](mcp.md) instead |
| Long rationale | A kit is instructions; link the explanation |
| Content that duplicates the corpus | It will drift from the corpus |
| Style advice with no gate behind it | Unenforced advice is noise competing with rules |

### Prohibitions are the part people forget

A kit full of positive instructions tells an agent what good work looks like.
It does not stop the specific failures that cost the most, which are all of the
form *widening a constraint to make a failure go away*:

| Prohibition | What it prevents |
|---|---|
| Do not add a value to a closed vocabulary | Silent corruption of a facet everything filters on |
| Do not edit the validator or the lint rules | A green build that proves nothing |
| Do not mark a sample `skip` to pass CI | Defeating [sample validation](code-sample-validation.md) for everyone |
| Do not create a new top-level directory | Structure drift that is expensive to undo |
| Do not invent a flag or version | [Fabrication](hallucination-guardrails.md) in a committed file |

Every one of those is a *rational* move for something trying to get a green
build. They have to be named.

### Writing for an agent, against writing for a person

| | A person | An agent |
|---|---|---|
| Can ask a follow-up | yes | no |
| Infers from surrounding code | reliably | plausibly, which is worse |
| Reads the whole thing | rarely | yes, every time |
| Skips a rule they disagree with | sometimes | only if ambiguous |
| Cost of ambiguity | a question | a confident wrong action |

The third row is why brevity matters more here. Every word in an always-on kit
is read on every task, and a kit that grows past a page or two is paid for
continuously.

### The honest status of this area

| Claim | Reality |
|---|---|
| "`AGENTS.md` is a standard" | A convention, and a recent one. Filenames vary by tool |
| "Skills are portable between tools" | Partly. The formats differ |
| "A kit replaces a contributing guide" | No. A human guide explains why; a kit instructs |
| "More context is better" | No. Always-on context is a recurring cost |

Present this internally as a cheap, high-return convention rather than as
settled practice, because it is moving fast and a claim of standardization will
be challenged by someone who read a different blog post last week.

## Building it for real

The golden path writes one kit for one small repository and checks it against
one CI workflow, once. A real team has many repositories, several agent tools,
conventions that change, and skills written by people outside the team. These
are the questions that come up when kits and skills become part of how the team
works, with the answer this guide would give.

**Ownership: who maintains the kit?** The people who own the CI gates. A kit is
a summary of what the gates enforce, so it belongs in the same repository,
changes in the same pull request as the gate it describes, and is reviewed by
the same people. A kit owned by an AI working group, separate from the style
guide owners, drifts within a quarter.

**Drift: how do you keep the kit true when conventions change?** Run the
bidirectional test from the golden path in [documentation
CI](documentation-ci.md) on every pull request, not once. Any change to a
validator, a closed vocabulary or a workflow command should fail until the kit
agrees. Treat the kit like a page with a [lifecycle](content-lifecycle.md): an
owner, a review date and a test.

**Many repositories: one kit or many?** One short shared core and one kit per
repository. Put organization-wide rules, such as terminology and prohibitions,
in a shared file that each repository imports or copies through automation, and
keep each repository's kit to its own layout and commands. Use nested files for
subdirectories with genuinely different rules, such as an API reference
generated from source.

**Several tools: which filename do you write?** Write one source and point the
others at it. Pick `AGENTS.md` as the canonical file because many tools read
it, and make any tool-specific file a thin wrapper that imports or references
it. Two hand-maintained copies of the same rules will disagree, and the agent
will follow whichever one its tool happens to load.

**Kit or skill: where does a new instruction go?** If it applies to every task
in the repository and fits in a line, the kit. If it describes how to do one
kind of task, such as writing [release notes](release-notes.md) or migrating a
page, a skill. If it is a fact the agent can look up, neither: expose it through
[MCP](mcp.md) or link the published page. When the kit passes a page or two,
move procedures out into skills before adding anything else.

**Third-party skills: what is safe to install?** Treat a skill like a
dependency, because it is one: instructions plus scripts that run with the
agent's access. Install only from sources you trust, read the `SKILL.md` and
every script before first use, pin a version, and review changes to it as you
would review code. Reject any skill that fetches instructions from an outside
URL at run time.

**Measurement: how do you know a kit or skill helps?** Count the repeated review
comments on agent pull requests before and after, as the reference section says,
and add a small fixed set of tasks you run with and without the kit when you
change it. Track the pass rate against the validators, not how the output reads.
A kit change that moves nothing should be reverted, because it still costs
context on every task.

**Enforcement: what if the agent ignores a rule?** Then the rule needed a gate,
not stronger wording. Restating it in capitals helps briefly and teaches the
team the wrong lesson. Add the rule to a [prose linter](prose-linting.md), a
validator or a pre-commit hook, keep the kit line that names the gate, and let
CI reject the change. Reserve the kit for what cannot be checked, and say so in
it.

## Explaining it to your team

**How to explain it.** Lead with derivation and with
prohibitions, because those are what make a kit trustworthy. "I derive the kit from
what CI enforces rather than writing it from memory, so every rule in it has a
gate behind it and every gate is documented. Then I test the kit against the
validators in both directions: a value the kit lists that the validator rejects,
and a value the validator accepts that the kit omits. And the section that
earns the most is the prohibitions, because the costly failures are all an agent
widening a constraint to get a green build: adding an audience value, marking a
sample skip, editing the lint rules."

**The follow-up is "how do you know the kit is working",** and the honest answer
is review comments. Count the repeated notes on agent pull requests before and
after. If the same four comments keep appearing, those four things are either
missing from the kit or stated ambiguously in it, and that count is the only
real feedback signal available. There is no eval set for a context kit yet,
which is worth admitting.

**The tradeoff to name.** An always-on kit is a recurring cost paid on every
task, so it competes directly with the work. A thorough kit that covers every
convention crowds out the actual problem, and the failure mode is subtle: the
agent follows all your conventions and does the task badly. That tension is why
the split between always-on kits and on-demand skills exists, and why a kit
should be ruthlessly short. There is also a real risk of a kit becoming a
second source of truth that drifts from the validators, which is what step 3
exists to prevent and what nobody builds.

**One sharper point.** The strongest observation is that **a context kit is the
tribal-knowledge extraction problem with a new consumer.** The four repeated
review comments are exactly what
[extracting tribal knowledge](sme-interviews.md) is about, and the output form
happens to be a file an agent reads rather than a decision guide a person reads.
The skill is the same: notice what recurs, find the decision behind it, and
write the thing that stops the question. Framing it that way makes it
continuous with the documentation craft rather than a new AI discipline, which
is both more accurate and more reassuring to a documentation lead.

## Putting it into practice

**The work product.** A kit with a prohibitions section, and the test that checks it
against the validators in both directions.

**Three things to do, in order:**

1. **Run the golden path, including step 4.** The bidirectional drift test is
   the part nobody builds: an undocumented validator value and a kit promising a
   deleted command both fail it.
2. **Write a kit for a repository you know, derived from its CI.** Read the
   workflow file first. Any rule you cannot point at a gate for either needs a
   gate or does not belong.
3. **Count the repeated review comments** on the last ten pull requests in any
   repository. The ones that recur are your kit's contents, and the count is
   your before number. If no comment recurs across ten pull requests, either
   the reviews are not about conventions or nobody is reviewing: both are
   findings, and neither produces a kit.

**How to tell it is working.** An `AGENTS.md` file on its own means someone read
about the convention. One derived from the CI gates, with explicit prohibitions
against widening constraints, and a test that fails when a validator and the
kit disagree, means it is being treated as documentation with a consumer that
cannot ask questions. The repeated review comments stop.

### How this would be demonstrated elsewhere

No agent ran here. This page describes packaging instructions so an agent
behaves consistently, and the demonstration needs an agent that loads such
packages, which this environment cannot provide.

**What you need.** An agent runtime that supports loading instruction bundles
from a directory, plus a repetitive task with a checkable result. The task
matters more than the runtime: the claim being tested is that a written-down
procedure makes an agent's behavior repeatable, so you need something whose
output you can compare run to run.

**What you would run.** Choose a task your team does by hand, such as adding a
conforming page or preparing a release note, and run it three ways: with no
instructions, with instructions written as prose, and with instructions written
as a skill package including the validator the task has to satisfy. Ten runs of
each.

**What you would see.**

| Observation | Rough magnitude | What it tells you |
|---|---|---|
| Runs passing the validator, no instructions | low and highly variable | The baseline |
| Same, with prose instructions | better, still variable | Instructions help and do not bind |
| Same, with the validator named in the package | high and stable | The gain is the *check*, not the prose |
| Variance across runs | falls sharply with the package | Repeatability is the actual product |
| Behavior on a case the package does not cover | reverts to baseline | The edges are where packages end |

The third row is the finding. Most of the improvement comes from telling the
agent what will be checked rather than from telling it what to do, which is the
same result the [templates and scaffolding](templates-scaffolding.md) page
reached for human authors and for the same reason.

**How you would know it had failed.** No variance at the baseline means the
task is too easy to discriminate between conditions. A package that improves
results on tasks it does not mention means something else changed, usually
context length. And if the package's own instructions are not reflected in the
output at all, check that the runtime loaded it, which is the commonest and
least interesting failure.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Equipping agents for the real world with Agent
  Skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills),
  Barry Zhang, Keith Lazuka and Mahesh Murag, Anthropic, October 2025. The
  announcement of skills, with the three levels of progressive disclosure and
  the security advice for skills from other people. Read it for the design
  reasoning.
- [Specification](https://agentskills.io/specification), Agent Skills, published
  as an open standard in December 2025. The format itself: required frontmatter
  fields, their limits, the optional folders, and recommended sizes for each
  level. Keep it open while writing a skill.
- [AGENTS.md](https://agents.md/), AGENTS.md project, now stewarded by the
  Agentic AI Foundation under the Linux Foundation. The short description of the
  convention, suggested sections, how nested files take precedence, and which
  tools read it.
- [Effective context engineering for AI
  agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents),
  Anthropic Applied AI team, September 2025. The case for treating context as a
  finite budget, and for loading detail just in time rather than up front. It
  explains why an always-on kit should stay short.

## Related

- [Model Context Protocol](mcp.md), the on-demand half
- [Agentic workflows](agentic-workflows.md), what agents do once oriented
- [Templates and scaffolding](templates-scaffolding.md), the same conventions as a generator
- [Extracting tribal knowledge](sme-interviews.md), where the kit's contents come from
