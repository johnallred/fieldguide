---
title: Prose linting with Vale
summary: Enforcing the parts of a style guide a machine can check, and leaving the rest alone.
description: Enforcing the parts of a style guide a machine can check, and leaving the rest alone.
diataxis: how-to
audience: developer
concept: prose-linting
tags: [qa, core]
---

# Prose linting with Vale

*Enforcing the parts of a style guide a machine can check, and leaving the rest alone.*

`core` · difficulty 2 · 3h

> Enforcing your style guide automatically with Vale, so reviews argue with a rule rather than a person.

**Prerequisites:** [Style guides and terminology management](style-guide.md)

**Leads to:** [Detecting terminology drift](terminology-drift.md), [Writing custom linters](custom-linters.md)

## What it is

A linter for prose. Vale reads Markdown, [reStructuredText](restructuredtext.md) and a dozen other
formats, applies rules you write in YAML, and reports violations with a file,
line, column and severity, the same shape a compiler uses.

What it is really for is converting the mechanical half of a
[style guide](style-guide.md) from a document people are supposed to have read
into a check that runs. "Use *widget* rather than *Widget CLI*" stops being a
sentence in a wiki and becomes a failing build.

## Overview

Every documentation team has a style guide, and almost every team has the same
problem with it: contributors do not read it, reviewers enforce it unevenly, and
the same comments about product names and banned phrases get typed into review
after review. Prose linting moves the checkable part of the guide out of
reviewers' heads and into a tool that reads every changed line the same way
every time. The reviewer is then free to argue about whether the page is right,
which is the part no tool can judge.

**The idea comes from code linting, applied to sentences.** Code linters flag
patterns that compile but cause trouble; prose linters flag text that reads fine
but breaks a rule the team agreed on. Some prose linters, such as proselint,
ship a fixed set of checks drawn from usage authorities and writing guides,
which you can switch on or off. Vale, the tool this page uses, takes a different
approach: it ships almost no opinions of its own and lets each team write its
rules in YAML. That makes it a framework for encoding a [style
guide](style-guide.md), not a style guide itself, and it is why it is common in
large engineering documentation teams.

**A prose linter has three parts that matter.** The first is markup awareness. A
linter that does not understand Markdown or
[reStructuredText](restructuredtext.md) flags code samples, URLs and front
matter as prose, and false positives kill adoption faster than anything else.
The second is the rule set, which is where the team's judgment lives: banned
terms, required substitutions, consistency rules and the rest of the reference
table below. The third is severity, which decides what a rule does in
[documentation CI](documentation-ci.md). Only error-level rules fail the build,
so the choice of level for each rule is a policy decision, made once and kept in
version control.

**It sits between two alternatives, and is better than both for mechanical
rules.** Human review catches everything but inconsistently, and it spends
senior attention on capitalization. General grammar checkers and AI writing
assistants catch more kinds of problem, but they apply someone else's taste,
change their suggestions between versions, and cannot be told that your product
name is lowercase. A prose linter is narrower and dumber than either, and that
is its strength: it is deterministic, it runs offline, and it can be made to
agree exactly with your guide. Many teams now use an AI reviewer for tone and
clarity as well, and keep the linter for the rules that must not vary.

**Its limits are the limits of pattern matching.** A rule sees words and their
positions, not meaning. It cannot tell whether a procedure works, whether a page
is aimed at the right reader, or whether a sentence is true. Rules about style
rather than correctness, such as passive voice and sentence length, fire on
prose that is fine, which is why the reference table below makes them warnings.
Every rule also needs an escape hatch for quotations and third-party names, and
the escape hatch needs watching.

**For a documentation team, the main value is terminology.** A large corpus
written by many contributors drifts toward several names for the same thing, and
readers take inconsistent names as different things. A substitution rule for
each product and feature name stops that drift at the pull request, and it is
the bridge to [terminology drift](terminology-drift.md) detection across the
whole corpus. The second value is social: a rule turns a reviewer's opinion into
a team decision with a commit behind it. When a rule cannot be expressed in
Vale's rule types, the next step is [writing a custom
linter](custom-linters.md).

## How this applies to your role

Vale belongs in the same family as custom linters and [doc test harnesses](doc-test-harness.md). That
grouping tells you what the work is: not installing a linter, but *building*
content quality automation.

The reason it matters on a large corpus is consistency at scale. One writer
with good judgment produces consistent prose. Thirty contributors across
engineering, product and support produce thirty dialects, and the terminology
drift that follows is what makes a documentation set feel untrustworthy even
when every individual page is correct. A linter is the only mechanism that
applies the same standard to a pull request from someone who has never read
your style guide.

The second reason is [review](docs-review.md) bandwidth. A reviewer who spends their attention
on serial commas has none left for whether the procedure is correct. Automating
the mechanical layer is what makes human review about substance.

## The golden path

Build a two-rule house style, run it, and discover what actually controls
whether the build fails. About thirty minutes.

**Step 1: a config and two rules**

````bash
mkdir -p vale-demo/docs vale-demo/styles/House && cd vale-demo

cat > .vale.ini <<'EOF'
StylesPath = styles
MinAlertLevel = suggestion

[*.md]
BasedOnStyles = House
EOF

cat > styles/House/Hedging.yml <<'EOF'
extends: existence
message: "Avoid hedging: '%s'"
level: warning
ignorecase: true
tokens:
  - should be able to
  - probably
  - fairly simple
EOF

cat > styles/House/Terms.yml <<'EOF'
extends: substitution
message: "Use '%s' rather than '%s'"
level: error
ignorecase: false
swap:
  Widget CLI: widget
  dataset: data set
EOF
````

Note the direction of `swap`. The **key is the form you do not want** and the
value is the replacement. Getting this backwards is the most common Vale
mistake, and it fails silently: your rule simply never fires.

**Step 2: run it**

````bash
cat > docs/index.md <<'EOF'
# Getting started

You should be able to install the Widget CLI fairly easily.
Load the dataset, then run the command.
EOF

vale docs/
````

```
 3:5   warning  Avoid hedging: 'should be able to'   House.Hedging
 3:35  error    Use 'widget' rather than 'Widget CLI'  House.Terms
 4:10  error    Use 'data set' rather than 'dataset'    House.Terms
✖ 2 errors, 1 warning and 0 suggestions in 1 file.
```

Three findings, with severities you chose per rule.

**Step 3: check that it leaves code alone**

````bash
cat > docs/code.md <<'EOF'
# Example

```bash
# you should be able to run this
widget install --dataset foo
```
EOF

grep -c "should be able to" docs/code.md
vale docs/code.md
````

```
1
✔ 0 errors, 0 warnings and 0 suggestions in 1 file.
```

A `grep` finds the phrase in the code comment; Vale does not. Vale parses
Markdown rather than scanning lines, so fenced blocks, inline code and URLs are
excluded by default. This is the single biggest reason to use it instead of the
regex script you were about to write. A naive linter that fires inside code
samples gets switched off within a week.

**Step 4: find out what actually fails the build**

The intuitive assumption is that `--minAlertLevel` decides. Test it:

```bash
printf '# T\n\nThis is probably fine.\n' > docs/index.md
for lvl in suggestion warning error; do
  vale --minAlertLevel=$lvl docs/ >/dev/null 2>&1
  echo "warnings only, gate at $lvl -> exit=$?"
done

printf '# T\n\nInstall the Widget CLI.\n' > docs/index.md
vale --minAlertLevel=error docs/ >/dev/null 2>&1
echo "has an error, gate at error -> exit=$?"
```

```
warnings only, gate at suggestion -> exit=0
warnings only, gate at warning   -> exit=0
warnings only, gate at error     -> exit=0
has an error, gate at error      -> exit=1
```

**`minAlertLevel` controls what is displayed, not what fails.** Vale exits
non-zero if and only if at least one finding is at `error` level. So the
decision about what blocks a merge is made in each rule's `level:` field, in
the rule file, in version control, reviewable. Not in a CI flag.

That is better than it first sounds. It means "does this block the build" is a
property of the rule, decided once, visible to everyone, rather than an
argument someone passes in a workflow.

**Step 5: set the levels deliberately**

```bash
sed -i 's/^level: warning/level: warning   # advisory: hedging is a judgment call/' styles/House/Hedging.yml
sed -i 's/^level: error/level: error     # blocking: terminology is not negotiable/' styles/House/Terms.yml
echo "terminology blocks, hedging advises"
```

**What you built.** A house style that is executable, where terminology errors
stop a merge and stylistic suggestions do not, and where the line between the
two is a reviewable field in a rule file.

## Reference

### The rule types worth knowing

| `extends` | Use it for | Example |
|---|---|---|
| `existence` | Banned words or phrases | Hedging, "simply", "just" |
| `substitution` | One term replaced by another | Product name casing, "data set" |
| `occurrence` | Too many or too few per scope | At most one exclamation mark per file |
| `repetition` | The same word twice in a row | "the the" |
| `consistency` | Either spelling, but not both | "acknowledgement" vs "acknowledgment" |
| `conditional` | B must appear if A does | An acronym must be expanded once |
| `capitalization` | Heading case | Sentence case in `##` headings |
| `readability` | Grade-level scores | Flesch-Kincaid thresholds |
| `spelling` | Dictionary plus your own vocabulary | Product vocabulary |

`consistency` and `conditional` are the two that are hard to replicate with a
regex script, and they are the ones worth reaching for when someone asks what
Vale gives you that `grep` does not.

### What to make an error and what to leave as a warning

| Error, blocks the merge | Warning, advisory only |
|---|---|
| Product and feature names | Hedging and filler |
| Expanding an acronym on first use | Sentence length |
| Banned legal or security phrasing | Passive voice |
| Deprecated terminology | Readability scores |
| Spelling of API identifiers | Heading capitalization, early on |

The test is whether a reasonable contributor could disagree. If they could,
it is a warning, because a build that fails on a defensible stylistic choice
teaches people that the pipeline is an obstacle. Terminology is not a matter
of taste, so it blocks.

### Severity semantics, exactly

| Level | Displayed by default | Fails the build |
|---|---|---|
| `suggestion` | With `MinAlertLevel = suggestion` | No |
| `warning` | With `warning` or lower | No |
| `error` | Always | Yes |

### Where the rules live

```
.vale.ini             # config: StylesPath, which styles apply to which files
styles/
  House/              # your rules, in version control, reviewed
    Hedging.yml
    Terms.yml
  write-good/         # third-party packages, installed by `vale sync`
```

Keep your own rules in a directory named after your organization rather than
scattering them into a vendored style, so `vale sync` cannot overwrite them.

## Building it for real

The golden path lints a handful of pages with a few rules and one writer. A real
deployment meets an existing corpus with thousands of violations, contributors
who never asked for a linter, and rules that need to change as the product does.
These are the questions to answer, with the answer this guide would give.

**Rolling it out on an existing corpus: what about the backlog?** Start with
every rule at warning, run it over the whole corpus, and look at the counts
before deciding anything. Promote a rule to error only after its existing
violations are fixed or deliberately suppressed. Until then, lint only the lines
changed in a pull request, so a contributor fixing a typo is not handed a page
of old problems.

**Choosing rules: write your own or install a package?** Write your own for
terminology, which no package can know. Borrow selectively from packages for
general style, copying the few rules you agree with into your own style
directory rather than enabling a whole vendor style. An entire third-party style
turned on at once produces hundreds of warnings nobody asked for, and the linter
is muted within a week.

**Rule ownership: who can add or change a rule?** The style guide owner, through
a reviewed pull request that changes the rule and the style guide page together.
Each rule file carries a message that tells the contributor what to do and a
link to the guide entry that justifies it. A rule nobody can explain gets
deleted.

**Suppressions: how do you keep the escape hatch honest?** Allow inline
suppressions, require a comment saying why, and count them in CI. Report the
count per rule on a schedule. When one rule accounts for most suppressions, the
rule is wrong; fix the rule, and remove the suppressions in the same change.

**Product changes: what happens when a name changes?** Change the substitution
rule in the same pull request that announces the new name, and make the old name
an error with a message giving the new one. Keep the rule for at least a release
cycle after the corpus is clean, because contributors keep typing the old name.
Coordinate with [terminology drift](terminology-drift.md) checks so the glossary
and the linter agree.

**Generated and imported content: should the linter run on it?** No. Exclude
generated reference, changelogs written by tools, and vendored third-party text
through the configuration's file patterns, and lint the source those pages come
from instead. For [API reference generation](api-reference-generation.md), that
means linting docstrings or the spec descriptions where engineers write them.

**Localization: does one rule set work across languages?** No. Rules are
language-specific, so each translated corpus needs its own style or none. Lint
the source language strictly, because every problem there is multiplied by the
number of languages, and leave translation quality to the
[localization](localization.md) review.

**Speed and editor feedback: where should writers see the results?** In the
editor first, through an editor extension, and in CI second. A writer who sees a
terminology warning while typing fixes it for free. Linting only changed files
in CI keeps the job to seconds even on a large corpus.

## Explaining it to your team

**Lead with the division of labor.** "A prose linter handles the mechanical
half of the style guide so human review can be about whether the procedure is
correct. Terminology, acronym expansion and deprecated names block the build.
Passive voice and sentence length are warnings."

**The follow-up is usually a challenge about whether this annoys writers**, and
the answer is yes, if you set the levels wrong. Say that explicitly. A linter
that fails builds over defensible choices gets disabled, and the mitigation is
that only non-negotiable rules are errors.

**The tradeoff to name.** Every rule is a guess about intent, and some
fire on correct prose. A terminology rule banning "dataset" will flag a direct
quotation from a third-party API that is genuinely called `dataset`. You need
an escape hatch, Vale's `<!-- vale off -->` comments, and the moment you have
an escape hatch you need to watch how often it is used, because widespread
suppression means the rule is wrong rather than the prose.

**One sharper point.** `minAlertLevel` does not control whether Vale fails;
the exit code tracks errors only. That means the blocking decision lives in
each rule file under version control instead of in a CI flag, which is the
right place for it. Knowing that distinction is a reliable signal of having
operated Vale rather than installed it.

## Putting it into practice

**The work product.** A `styles/` directory of rules you wrote, with levels set
deliberately, and at least one rule that caught something real.

**Three things to do, in order:**

1. Run the golden path, especially step 4. The exit-code behavior is not what
   most people assume.
2. Write one `substitution` rule for a term your own project gets wrong, and
   run it over your existing docs. The first real finding is your evidence.
3. Count the suppression comments in any corpus you already lint. A high count
   is a finding about the rules, not about the writers. More than roughly one
   suppression per ten pages means the rule is wrong rather than the prose,
   and the fix belongs in the rule.

**How to tell it is working.** `docpack` runs Vale with
terminology errors blocking the build and style warnings advisory, and one of
its four hand-written rules caught the author's own prose. The rule that caught
you is the one to talk about: it proves the gate works on the person who wrote
it.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Vale documentation: Introduction](https://docs.vale.sh/), Joseph Kato and the
  Vale project, living documentation (undated). What Vale is and is not, how it
  understands markup, and pointers to custom rules, the GitHub Action and the
  package repository.
- [vale](https://github.com/vale-cli/vale), vale-cli on GitHub, open source
  (undated). The source and README, including installation and a list of teams
  that run it. Useful for judging the project's health before adopting it.
- [proselint](https://github.com/amperser/proselint), amperser on GitHub, open
  source (undated). A prose linter built on the opposite philosophy, a fixed set
  of checks drawn from usage experts. Reading its checks is a fast way to find
  rules worth porting into your own style.
- [Google developer documentation style
  guide](https://developers.google.com/style), Google for Developers, last
  updated October 2026. A widely used style guide for developer docs, and a good
  example of which guidance is mechanical enough to lint and which needs
  judgment.

## Related

- [Writing custom linters](custom-linters.md), for the rules Vale cannot express
- [Detecting terminology drift](terminology-drift.md), the corpus-wide version of the terminology rule
- [Style guides](style-guide.md), the document this automates part of
- [Documentation CI](documentation-ci.md), where the gate runs
