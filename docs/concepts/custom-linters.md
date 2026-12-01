---
title: Writing custom linters
summary: Building the check no off-the-shelf tool can express, and learning what its first run tells you.
description: Building the check no off-the-shelf tool can express, and learning what its first run tells you.
diataxis: how-to
audience: developer
concept: custom-linters
tags: [qa, supporting]
---

# Writing custom linters

*Building the check no off-the-shelf tool can express, and learning what its first run tells you.*

`supporting` · difficulty 3 · 5h

> Writing your own content checks when an off-the-shelf linter cannot express the rule.

**Prerequisites:** [Prose linting with Vale](prose-linting.md)

## What it is

A check you write yourself because the rule you need is not a pattern. Vale and
its relatives match text. Some of the most valuable documentation rules require
*parsing*: knowing which lines are code, which are heredoc data, whether a
front-matter field is a member of a [closed vocabulary](taxonomy.md), whether the version
mentioned in a sentence is the one in the lockfile.

The useful phrase is "content quality automation you have built." Built, not
configured.

## Overview

Every documentation team accumulates rules that live in people's heads: every
page needs an owner, a code sample must not mix two versions of a tool, a
front-matter tag must come from the approved list. Reviewers enforce those rules
unevenly, and they get forgotten when the reviewer who cared moves on. A custom
linter turns one of those rules into a program that runs on every change,
reports exactly where the rule is broken, and fails the build until someone
fixes it.

**The idea is borrowed from software engineering.** The name goes back to an
early Unix checker for C programs, and modern code linters such as ESLint made
the pattern familiar: parse the file into a structure, walk the structure, and
report anything that breaks a rule. Documentation tooling followed the same
path. Prose linters like Vale apply style rules to text, markdownlint checks
Markdown structure, and both let you add rules of your own. A custom linter in
the sense of this page goes one step further and is a program you write and own.

**The line between configuring and writing is the line between a pattern and a
parse.** If a rule can be stated as "this word or phrase should not appear," a
[prose linter](prose-linting.md) expresses it in a few lines of configuration,
and you should not reimplement it. If the rule needs to know where code begins
and ends, compare front matter against a [taxonomy](taxonomy.md), or compare the
page with something outside it (a lockfile, an [OpenAPI](openapi.md) spec, the
built HTML), you need a parser and therefore a program. The Reference section
below lists the cases.

**A useful linter has four parts.** A parser builds the structure the rule
needs, such as a Markdown token stream, a YAML document or an HTML tree. The
rule walks that structure and decides. The reporter prints a finding as a file,
a line and a message that says how to fix it. A test suite holds fixtures that
must fail and fixtures that must pass, so a refactor cannot silently disable the
rule. ESLint ships a rule tester for exactly this reason, and markdownlint's
custom rule interface takes a line number and an optional fix with every error.

**False positives decide whether a linter survives.** Google's static analysis
team found that developers judge a tool by whether its findings lead them to
act, not by whether the findings are technically correct. A finding people
ignore is, in practice, a false positive. They held build-breaking checks to a
standard of no such false positives and disabled analyzers that too many
developers marked as not useful. The golden path below reaches the same
conclusion from a documentation corpus: a plausible rule that fires mostly on
legitimate cases is a rule to change or drop, not a list of pages to edit.

**The alternatives are review, templates and nothing.** Human
[review](docs-review.md) catches what no rule can express, but it is slow and
inconsistent for mechanical rules, and it spends reviewer attention on things a
machine could check. [Templates and scaffolding](templates-scaffolding.md)
prevent some defects at creation time but do nothing about drift afterward.
Doing nothing is a real choice for rules that rarely break. A custom linter is
worth its maintenance cost when a rule breaks often, breaks silently, or
protects something a reader or a machine depends on.

**The limits are cost and ownership.** Each linter is code your team maintains,
with its own bugs, its own false-positive rate and its own suppression mechanism
that people will reach for. A linter that checks the source can be fooled by
anything the build changes; one that checks the built output is more truthful
and slower. The most useful habit is to run a new rule against the whole corpus
before shipping it and read what it finds, because the first run measures your
convention as much as your content.

**For documentation work, this is where standards stop being advice.** A [style
guide](style-guide.md) says what the team prefers; a linter makes a subset of it
true on every page, every time, and makes the rule itself reviewable in a pull
request.

## How this applies to your role

This matters because the interesting defects in a documentation corpus are structural, and
structure is exactly what a text matcher cannot see.

Consider three rules. "Do not write *simply*" is a pattern, and Vale does it in
four lines. "Every page has a `kind` field whose value is one of four strings"
is a schema check against front matter. "No code fence contains a nested fence
that closes it early" requires modeling shell heredocs. The second and third
are not expressible as patterns at any length, and the third is the one that
silently broke seven pages of this guide.

The deeper reason is that a custom linter encodes a decision. Once a rule is
code, the convention it enforces becomes explicit, testable and arguable in a
pull request, which is what it means to encode standards into [templates](templates-scaffolding.md), validators and
[guided workflows](guided-workflows.md) rather than static documents.

## The golden path

Write a plausible rule, measure it against a real corpus, and let the
measurement change the rule. About forty minutes. The point of this path is
the measurement, not the code.

**Step 1: the rule that sounds obviously right**

Every code fence should declare its language, so syntax highlighting works.
A reasonable [house rule](style-guide.md), and not expressible in Vale, which excludes code
blocks from its analysis by design.

```python
# lint_fences.py
import re
import sys
from pathlib import Path

MARKER = re.compile(r"^(?P<indent> {0,3})(?P<ticks>`{3,})(?P<info>.*)$")


def spans(lines):
    """Closed fence blocks as (open, close), ignoring heredoc data."""
    out, open_at, open_ticks = [], None, ""
    for n, line in enumerate(lines, 1):
        m = MARKER.match(line)
        if not m:
            continue
        ticks, info = m.group("ticks"), m.group("info").strip()
        if open_at is None:
            open_at, open_ticks = n, ticks
        elif len(ticks) >= len(open_ticks) and not info:
            out.append((open_at, n))
            open_at, open_ticks = None, ""
    return out


def check(root):
    findings = []
    for page in sorted(root.rglob("*.md")):
        lines = page.read_text(encoding="utf-8").splitlines()
        for open_at, _close in spans(lines):
            if not MARKER.match(lines[open_at - 1]).group("info").strip():
                findings.append(f"{page}:{open_at}: fence has no language tag")
    return findings


if __name__ == "__main__":
    found = check(Path(sys.argv[1] if len(sys.argv) > 1 else "docs"))
    for f in found:
        print(f"LINT  {f}")
    print(f"{'FAIL' if found else 'ok'}: {len(found)} finding(s)")
    raise SystemExit(1 if found else 0)
```

**Step 2: run it against a corpus that is not a toy**

```bash
python3 lint_fences.py docs/ | tail -4
```

```
LINT  docs/concepts/github-actions.md:219: fence has no language tag
LINT  docs/concepts/prose-linting.md:231: fence has no language tag
FAIL: 21 finding(s)
```

Twenty-one findings out of 207 fences. At this point the instinct is to open
twenty-one pages and add language tags. Do not. Read the findings first.

**Step 3: read what the findings actually are**

```bash
sed -n '98,100p' docs/concepts/documentation-ci.md
sed -n '110,112p' docs/concepts/github-actions.md
```

````text
```
chain exit=1
```
````

````text
```
DRIFT  CI runs but `make check` does not: python3 gate_links.py
FAIL: 3 CI command(s), 2 local, 1 drifted
```
````

Those are not code. They are **program output**, and there is no language tag
that is correct for the stdout of a shell script. The rule is firing on exactly
the case where no tag is the right answer.

Sample the rest and the pattern holds. The rule has close to a 100 percent
false-positive rate on this corpus, and it would have cost an afternoon of
edits that made every page slightly worse.

**Step 4: try to fix it with a heuristic, and measure again**

An untagged block that directly follows a tagged block is probably that
command's output:

```python
# in check(), replace the inner loop
blocks = spans(lines)
for i, (open_at, close) in enumerate(blocks):
    if MARKER.match(lines[open_at - 1]).group("info").strip():
        continue
    prev = blocks[i - 1] if i else None
    if prev and MARKER.match(lines[prev[0] - 1]).group("info").strip() \
            and open_at - prev[1] <= 4:
        continue   # output of the command above
    findings.append(f"{page}:{open_at}: fence has no language tag")
```

```
untagged fences that directly follow a tagged block (output): 17
untagged fences that do not:                                  4
    docs/concepts/ai-assistants.md:420
    docs/concepts/geo.md:317
    docs/concepts/llm-content-lifecycle.md:370
    docs/concepts/prose-linting.md:231
```

From 21 to 4. Better. Now check those four, and two of them are *also* output,
just separated from their command by a paragraph of explanation.

The heuristic improved the rule and did not fix it, and it cannot, because "is
this block program output" is a question about intent. No amount of proximity
logic answers it.

**Step 5: change the convention, not the heuristic**

```bash
echo 'Tag output blocks explicitly: ```text for stdout, ```console for a session.' \
  >> CONTRIBUTING.md
```

With that convention adopted, the original rule from step 1 becomes exact: an
untagged fence is now unambiguously a mistake, because output has a tag too.
The linter went from unusable to correct without the code getting smarter.

**What you built.** More usefully than a linter: the knowledge that this rule
requires a convention your corpus does not yet have. The first run of a custom
linter is a measurement of whether your standard is real.

## Reference

### When to write one instead of configuring a tool

| Write your own | Use Vale or similar |
|---|---|
| The rule needs a parse, not a pattern | The rule is a word or phrase |
| It validates front matter against a schema | It is about prose style |
| It compares the doc to something else: a lockfile, an API spec, the built HTML | It is self-contained in the text |
| It must model code structure, heredocs, fences | It must *ignore* code, which Vale already does |
| The finding needs a computed fix suggestion | A static message is enough |

### What the first run tells you

| First run finds | Means | Do this |
|---|---|---|
| Nothing | The rule is already satisfied, or it is broken | Break a page on purpose and confirm it fires |
| A handful of real defects | The rule is right and the corpus drifted | Fix the pages, add the gate |
| Hundreds of findings | The convention was never adopted | Decide the convention first, or do not ship the rule |
| Findings that are mostly false positives | The rule encodes a convention the corpus rightly does not follow | Change the convention or drop the rule |

The last row is the one this page's golden path lands in, and it is the most
common outcome for a rule invented in the abstract.

### Design rules that make a linter survive contact

| Rule | Why |
|---|---|
| Report `file:line: message` | A finding that cannot be jumped to is a chore |
| Exit non-zero on findings, zero otherwise | So CI can use it without parsing output |
| Blank fenced lines rather than deleting them | Line numbers stay true |
| Make the unknown case loud | A checker that silently passes on "I could not tell" is theater |
| Ship a test that proves it fires | Otherwise a refactor can neuter it and nothing fails |
| Say how to fix it, with the exact replacement | "Widen the opener to ````" beats "bad fence" |

### The one at scale, in this repository

`src/fieldguide/fences.py` is the real version of this page. It has two halves:
a static check that models heredoc bodies as data rather than markup, and a
dynamic check that compares fenced source lines against the `<pre>` content of
the built HTML.

The second one is the interesting design choice. The static check can be
fooled, because it reasons about the source; the dynamic one compares against
what the reader actually receives, so the only way to pass it is for the sample
to genuinely be code on the page. It found 127 defects across seven pages on
the day it was written, every one of which had passed a strict build, a hundred
tests and a registry validator.

## Building it for real

The golden path writes one rule, measures it on one corpus and learns to drop
it. A team that runs several custom linters in [documentation
CI](documentation-ci.md) has to decide how they are built, tested, rolled out
and retired.

**Platform: should you write standalone scripts or plug into an existing
linter?** Plug in when the host tool already parses what you need: a
markdownlint custom rule for Markdown structure, a Vale script rule for text, an
ESLint rule for JavaScript samples. You get its parser, its reporting format and
its editor integration for free. Write a standalone script only when the rule
compares the page with something outside it, such as a lockfile or built HTML.

**Parsing: regex or a real parser?** Use a real parser for anything structural.
Regular expressions over Markdown break on nested fences, indented code and
front matter, which are exactly the cases worth linting. If you must start with
a regex, write fixtures for those cases first and switch when one fails.

**Testing: how do you know the rule still fires?** Every rule ships with at
least one fixture that must fail and one that must pass, run in CI alongside the
rule. Write the failing fixture first. When someone reports a false positive,
add it as a passing fixture before changing the rule.

**Rollout: how do you introduce a rule to an existing corpus?** Run it in
report-only mode across the whole corpus and read every finding before it blocks
anything. If most findings are real, fix them in one pull request and turn the
rule on. If most are false positives, change the convention or drop the rule. If
the real findings are too many to fix at once, record a baseline and fail only
on new violations.

**Suppressions: what happens when people disable the rule inline?** Allow
suppressions, require a reason with each one, and count them. A rule with a
rising suppression count is wrong or badly explained, and that count is a signal
to the rule's owner, not a discipline problem for writers.

**Messages: what does a good finding look like?** File, line, what is wrong and
the exact fix, in one line. Where the fix is mechanical, offer it as an autofix,
as ESLint and markdownlint both allow. A finding that makes the author search
for the rule's meaning costs more time than the defect it caught.

**Performance: how fast must it be?** Fast enough to run on every pull request
without anyone noticing, which in practice means seconds for source checks.
Checks that need a full build run after the build step and only on changed
pages, with a nightly run over everything.

**Ownership: who owns each rule?** Record an owner and a reason next to every
rule, in the rule file itself. Review the list once a quarter, retire rules that
have not fired in a long time or whose convention has changed, and treat a rule
with no owner as a candidate for removal.

## Explaining it to your team

**Lead with the class of rule, not the tool.** "Vale covers anything that is a
pattern. I write my own when the rule needs a parse: validating front matter
against a closed vocabulary, or checking that a code fence is still a code
fence on the published page. That last one needed modeling shell heredocs,
which is not a regex."

**The follow-up is about maintenance**, and the answer is tests. A custom
linter without a test that proves it fires is a liability, because a future
refactor can silently neuter it and the build stays green. Say that you write
the failing fixture first.

**The tradeoff to name.** Every custom linter is code you now own, with a
false-positive rate you are responsible for, and a suppression mechanism people
will use. A rule with widespread suppressions is a rule that is wrong, so you
have to watch suppression counts as a signal about the rule rather than about
the writers.

**One sharper point.** The first run of a new
rule is a measurement of your convention, not of your corpus. A rule that
produces hundreds of legitimate findings has discovered that the standard it
encodes was never actually adopted, and shipping it anyway converts that into
an afternoon of edits plus a permanent tax on contributors. Measure, read the
findings, and be willing to conclude that the convention needs changing instead
of the pages.

## Putting it into practice

**The work product.** One linter you wrote, with a test that proves it fires, and
a number: how many real defects it found on first run.

**Three things to do, in order:**

1. Run the golden path against a corpus you already have. The twenty-one
   findings are the lesson, not the code.
2. Write the failing fixture before the rule. If you cannot construct a
   document that should fail, you do not yet know what the rule is.
3. Write down the false-positive rate of your rule on your own corpus. That
   number is the most useful thing you can know about a linter, and almost
   nobody has it.

**How to tell it is working.** A linter that has never
caught anything is a loop. A linter with a commit history showing a red build
followed by a real fix is a rule about something.
`docpack` has four hand-written Vale rules (future tense, heading case,
hedging and terms) that run on every pull request. They sit closer to
[prose linting](prose-linting.md) than to a custom linter, and this guide's own
checks in `src/fieldguide/` are the custom linters.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Lessons from Building Static Analysis Tools at
  Google](https://research.google/pubs/lessons-from-building-static-analysis-tools-at-google/),
  Caitlin Sadowski, Edward Aftandilian, Alex Eagle, Liam Miller-Cushon and Ciera
  Jaspan, Communications of the ACM, 2018. The source of the "effective false
  positive" idea and of the case for showing findings inside the normal
  workflow. Read it before you ship your first blocking rule.

- [Custom Rules](https://eslint.org/docs/latest/extend/custom-rules), OpenJS
  Foundation and ESLint contributors, undated. The clearest documentation of the
  parse, walk and report pattern, with fixers and a rule tester. Worth reading
  for the design even if you never lint JavaScript.

- [Custom
  Rules](https://github.com/DavidAnson/markdownlint/blob/main/doc/CustomRules.md),
  markdownlint repository by David Anson, undated. How to write a Markdown
  structure rule against a parsed token stream, report a line, and attach an
  automatic fix.

- [Styles](https://docs.vale.sh/topics/styles), Vale documentation, undated. The
  catalog of Vale's built-in check types, including the script check that runs a
  Tengo program. Read it to know where configuration ends and a custom linter
  should begin.

## Related

- [Prose linting with Vale](prose-linting.md), the half you should not reimplement
- [Documentation CI](documentation-ci.md), where the gate runs
- [Building a doc test harness](doc-test-harness.md), the same idea applied to executable samples
- [Content models](content-model.md), the schema a front-matter linter validates against
