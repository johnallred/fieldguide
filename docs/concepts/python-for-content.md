---
title: Python for content automation
summary: "Counting the prose in a corpus five ways: the naive answer is a sixth high, and the last correction is worth 0.1 percent in aggregate and up to two percent on one page in five."
description: "Counting the prose in a corpus five ways: the naive answer is a sixth high, and the last correction is worth 0.1 percent in aggregate and up to two percent on one page in five."
diataxis: explanation
audience: developer
concept: python-for-content
tags: [auto, core]
---

# Python for content automation

*Counting the prose in a corpus five ways: the naive answer is a sixth high, and the last correction is worth 0.1 percent in aggregate and up to two percent on one page in five.*

`core` · difficulty 2 · 5h

> Using Python to automate content tasks, transform data and call APIs.

**Leads to:** [Integrating with APIs](api-integration.md), [Transforming content as data](content-data-transformation.md)

## What it is

Writing programs whose input is documentation. Not a specialism in the
language, which is the ordinary standard library and nothing exotic, but a
specialism in the data: **documentation is text that carries structure, and
structure is invisible to the tools text invites you to reach for.**

Every interesting bug in this area comes from that sentence. A [Markdown](markdown.md) file
looks like lines, so you process lines; the meaning lives in nesting, fences
and front matter, which lines cannot see.

## Overview

Documentation teams spend a surprising amount of time on work a short program
could do: checking that every page has a summary, finding links to a renamed
page, counting what changed between releases, converting a batch of files,
pulling content out of one system and pushing it into another. Python for
content is the skill of writing those programs well. The language part is
ordinary; the standard library covers almost all of it. The specialist part is
the data, because documentation is text that carries structure, and the tools
text invites you to use cannot see that structure.

**The problem it solves is scale with judgment.** A writer can check ten pages
by hand and cannot check a thousand. A script can check a thousand in a second,
and it will also produce a confident wrong number if it misreads the content.
Most of the craft on this page is about the second half: making sure the number
a script prints is the number you meant to measure.

**The work comes in three jobs.** The first is automating tasks over the corpus:
audits, bulk edits, reports, checks that become [custom
linters](custom-linters.md) and run in [documentation CI](documentation-ci.md).
The second is [transforming content into data](content-data-transformation.md):
chunk records, search indexes, flat files for a model's context window. The
third is [API integration](api-integration.md): talking to the CMS, tracker,
vendor or service that holds the rest of the content. All three rest on the same
foundation, which is reading documentation correctly.

**Reading documentation correctly is the hard part.** A [Markdown](markdown.md)
file looks like a list of lines, so the natural first program processes lines
and uses regular expressions. That works until it meets the structure that lines
cannot see. Front matter is YAML, not prose. A `#` inside a code block is a
shell comment, not a heading. Fences nest, and a fence can contain fence
markers. Links can contain parentheses. Each of these defeats a regular
expression quietly, and the result is not an exception but a plausible number.
The answer is to parse structure with a parser (a YAML library for front matter,
a tested fence parser or a CommonMark library for the body) and to keep regular
expressions for flat patterns within text you have already isolated.

**The standard toolkit is small.** `pathlib` walks a tree of files. A YAML
library's safe loader reads front matter, and its dumper writes it; building
front matter with string formatting breaks on the first colon in a value.
`collections.Counter` handles counting and grouping, `hashlib` gives stable
identifiers, `json` writes one record per line, and `subprocess` runs a code
sample and captures what it printed. Third-party Markdown parsers are worth
adding when you need a full syntax tree; for many checks, a small parser you own
and test is enough.

**Correctness is a habit more than a technique.** Give every measurement a
fixture with a hand-counted answer. Print the worst item, not only the total,
because a sum hides sparse errors and parsing bugs are sparse. Measure the size
of each correction before optimizing it, and measure again on the sample you
will actually run against, since the dominant error can change completely
between samples. Distinguish present, absent and out of scope instead of
collapsing them into true and false.

**Compared with the alternatives, a script is the most inspectable option.**
Editor find-and-replace is fine for one change and leaves no record. Spreadsheet
exports lose structure. Off-the-shelf tools such as [prose
linters](prose-linting.md) and link checkers should be used where they fit, and
a script fills the gap where no tool knows your corpus's rules. Shell pipelines
are quick for a one-off and become unreadable as soon as they need state.

**For documentation work, this is what turns opinions into checks.** Every claim
a team makes about its corpus, from "every page has a summary" to "no sample is
broken", can become a short program that runs on every change. That is the
foundation for [code-sample validation](code-sample-validation.md), analytics
and most of the AI-ready work elsewhere in this guide, and it is why scripting
is a core skill rather than a nice extra.

## How this applies to your role

Python in content work does three jobs: automate content tasks, transform
data, integrate with APIs. This concept is the first, and the other
two have pages of their own because they fail differently.

The reason it is a necessity rather than a nice-to-have is arithmetic. A
corpus of a hundred pages has a few hundred cross-references, a few hundred
code samples and a [metadata](metadata.md) field on every page, and every claim anybody makes
about it ("every page has a summary", "no sample is broken", "this concept is
unreachable") is a loop over files. Without that, the claims are assertions
somebody remembers checking once.

The reason it is harder than it looks is that the loop is easy and the parsing
is not, and a wrong parse produces a plausible number rather than an error.

## The golden path

One task, five implementations, each correcting the last. Count the words a
reader would actually read across every concept page (120 when this ran). About
twenty-five minutes,
and the interesting part is which corrections turn out to matter.

**Step 1: the obvious one**

```python
words = sum(len(p.read_text().split()) for p in pages)
```

```
corpus: 120 written pages

approach                        words      error
1  split() on the file         437124        15%
```

Fifteen percent high, and nothing about the program suggests so. It would
be reported, used to set a page-length policy, and never questioned.

**Step 2: front matter is not prose**

Every page opens with a YAML block carrying `title`, `summary`, `diataxis`,
`audience`, `concept` and `tags`. A reader sees none of it.

```python
FM = re.compile(r"^---\n.*?\n---\n", re.S)
```

```
2  minus front matter          430267        13%
```

Two points. Worth fixing and not the problem.

**Step 3: HTML comments are not prose either**

```python
COMMENT = re.compile(r"<!--.*?-->", re.S)
```

```
3  minus HTML comments         430068        13%
```

**199 words across the whole corpus.** Five hundredths of one percent,
which looks like a correction not worth writing.

Hold that thought until step 6, because it is the most misleading number on
this page.

**Step 4: code is not prose, and this is where the error lives**

```
4  minus fences, toggled       380212         0%
5  minus fences, parsed        379711    (truth)
```

Fifty thousand words, **twelve percent of everything outside the front
matter**, are inside code fences. That single distinction is worth more than six times the other corrections
combined, and it is the one a line-oriented program cannot make without
tracking state.

**Step 5: the two fence implementations, and why the aggregate lies**

Version 4 toggles a flag on any line that looks like a fence marker. Version 5
uses a parser that tracks marker length and skips heredoc bodies. The
difference across the corpus:

```
corpus-level error of the toggle:  +501 words  (0.1%)
```

One tenth of one percent. By that number the parser was a waste of an
afternoon. Now count pages instead of words:

```
pages where the two agree:      97/120
pages where they disagree:      23/120

page                           parsed    delta    error
coding-agents                    3537      +85       2%
security-documentation           2830      +61       2%
tutorial-design                  2928      +57       2%
diagrams-as-code                 2694      +52       2%
lab-publishing                   3160      +35       1%
```

**A fifth of the pages are wrong, the worst by over two percent, and the corpus
total is accurate to two decimal places.** The errors are small, one-directional
and sparse, so summing them produces a number close to the truth by cancellation
of significance rather than by correctness.

Which measurement you believe depends entirely on whether you aggregate, and
the aggregate is the one people report.

The pages that disagree have a common shape: a four-backtick fence containing
three-backtick fences, because they document Markdown or contain heredocs that
write Markdown. The toggle sees the inner marker and closes the outer block, so
shell commands become prose. Nothing about that is visible in a 0.1 percent
error.

**Step 6: the correction from step 3, measured on a different sample**

HTML comments were a couple of hundred words, five hundredths of one percent. At the
time the corpus still held nine pages the [scaffold](templates-scaffolding.md) had generated and nobody had
written, so the identical measurement had a second sample to run over:

```
written pages (120):
  words outside front matter: 430267
  of those, inside comments:      199   (0.05%)

freshly scaffolded pages (9):
  words outside front matter:   3160
  of those, inside comments:    2601   (82%)
```

The first block is the corpus at 120 pages and moves whenever a page is
edited. The second cannot be re-run: every page is written now, so that sample no longer
exists, and it is kept because it is the whole point of the step.

**The same term in the same measurement: 0.05 percent on one sample and 82 per
cent on another.** Scaffolded pages are mostly authoring prompts inside
comments, which is their job, and the prompts are deleted as pages get written.

So the correction I nearly dropped as negligible is the dominant term for any
measurement that includes unwritten pages, and a word-count gate that ignored
it was once 84 percent pre-satisfied by the template's own instructions. The
honest conclusion is not that comments matter; it is that **"this correction is
negligible" is a statement about a sample, not about a corpus**, and it has to
be re-checked whenever the sample changes.

**What you built.** One measurement in five versions, an error budget showing
where the naive sixth actually sits, a demonstration that a 0.1 percent
aggregate error can mean a fifth of pages are wrong, and a negligible
correction that becomes dominant on a different slice.

## Reference

### The standard library does almost all of it

| Need | Reach for | Not |
|---|---|---|
| Walking a tree | `pathlib.Path.rglob` | `os.walk` with string joins |
| Front matter | `yaml.safe_load` | A regex per field |
| Writing front matter | `yaml.safe_dump` | f-strings; they break on a colon |
| Counting and grouping | `collections.Counter` | Hand-rolled dicts |
| Stable identifiers | `hashlib` on normalized content | `hash()`, which is salted per process |
| Running a sample | `subprocess.run(capture_output=True)` | `os.system` |
| Structured records | `json`, one object per line | A CSV with embedded newlines |
| Fences, nesting, headings | A parser you own and test | A regex |

Only the last row needs writing, and only because no dependency does exactly
what a corpus-specific checker needs.

### What defeats a regex, specifically

| Construct | Why |
|---|---|
| Nested fences | Needs marker length, which is state |
| Heredocs inside fences | The body may contain fence markers |
| A `#` inside a code block | A shell comment, not a heading |
| Indented fences in list items | Up to three spaces, then content indentation |
| Inline code spans | `` `like this` `` can contain anything |
| Links with parentheses in the URL | Balanced delimiters are not regular |
| A YAML colon in a value | Breaks any hand-rolled serializer |

Each of those produced a real bug in this project, and none produced an
exception. They produced numbers.

### Error budgets beat precision

Before optimizing a measurement, find out which term dominates:

| Correction | Worth, on written pages |
|---|---|
| Excluding code fences | 13% |
| Excluding front matter | 2% |
| A correct fence parser over a toggle | 0.1% |
| Excluding HTML comments | 0.05% |

Then check the same table on the sample you will actually run against, because
two of those four rows change by more than an order of magnitude between
written and unwritten pages.

### Aggregate against per-item

| Reported as | Hides | Use for |
|---|---|---|
| A corpus total | Sparse, one-directional, small errors | Reporting |
| A per-page figure | Nothing; it is the reader's experience | Deciding what to fix |
| A count of pages over a threshold | The size of each failure | Planning |
| A maximum | How common the failure is | Finding the worst case |

A sum is the single worst way to look for a parsing bug, because parsing bugs
are sparse and sums are robust to sparse error. That is the opposite of what you
want from a check.

### Habits that prevent the plausible wrong number

| Habit | Prevents |
|---|---|
| A fixture with a hand-counted answer | Every bug on this page |
| Printing the worst item, not just the total | Aggregate blindness |
| Asserting the measurement on a known-bad input | Silent regression |
| Three states, never two: present, absent, out of scope | Conflating "no anchors" with "not in the tree" |
| Re-deriving every metric after adding a generator | A template satisfying its own gate |
| Normalizing whitespace before matching | Wrapped prose defeating a pattern |

## Building it for real

The golden path runs one measurement, five times, on one machine, written and
read by one person. Scripts that a team relies on run in CI, are edited by
people who did not write them, meet content nobody anticipated and outlive their
authors. These are the questions that come up, with the answer this guide would
give.

**Where scripts live: a folder of scripts or a package?** Start with a
`scripts/` or `tools/` folder in the docs repository, one script per job, each
with a docstring saying what it checks and how to run it. Once two scripts share
parsing code, move that code into a small importable module with tests, so a fix
to the fence parser fixes every consumer at once.

**Environments: how do you make a script run the same everywhere?** Pin the
Python version and dependencies in the repository, with a lock file, and run CI
with exactly those. Prefer the standard library where it does the job, because
every dependency is something that can change under you; see [reproducible
environments](reproducible-environments.md).

**Testing: what does a test for a content script look like?** A small fixture
directory of pages with known, hand-counted answers, including the awkward
cases: nested fences, a colon in a YAML value, a heading inside a code block, an
empty file. Assert the exact numbers. Add a fixture every time a real bug is
found, so it cannot come back.

**Bulk edits: how do you change a thousand files safely?** Never edit by regular
expression across raw files. Parse, change the structure, and write it back;
then review the diff, which should contain only the lines you meant to change.
Run the full check suite before and after, and land the change as its own commit
with no other edits so it can be reverted cleanly.

**Failure: what should a script do with content it cannot parse?** Report it,
with the file and line, and fail the run in CI. Never skip silently, and never
guess. A script that quietly ignores an unparseable page produces a correct
number about the wrong population, which is the hardest error to notice.

**Performance: when does speed matter?** Rarely, for documentation-sized
corpora. Parse each file once and pass the structure to every check, rather than
re-reading files per check. Reach for concurrency only when a run is slow enough
that people stop running it, and measure first.

**Ownership: who maintains scripts the team depends on?** Name an owner per
script in the repository, review script changes like code, and require a test
with any change to what a script measures. A check nobody owns gets disabled the
first time it fails at an inconvenient moment.

**Learning: how much Python does a writer need?** Enough to read and modify the
team's scripts, write a new check from a fixture, and run them locally: files
and paths, dictionaries and counting, functions, a YAML library, and writing a
test. That is weeks of practice, not a computer science degree, and the fixture
habit matters more than any language feature.

## Explaining it to your team

**Lead with the data, not the language.** "Python for content automation is not
a language specialism, it is knowing that documentation is text carrying
structure, and that structure is invisible to the line-oriented tools text
invites you to use. Every real bug I have had in this area came from that, and
none of them raised an exception. They returned numbers."

**The follow-up is a worked example, and this one is short.** Counting the prose
in this guide when it held 120 pages: the naive `split()` is 15 percent high. Front matter
accounts for two points, HTML comments for five hundredths of one, and code
fences for thirteen. So the single distinction worth making is that code is
not prose, and it is exactly the one a line-oriented program cannot make
without tracking state.

**Then the part that generalizes.** Replacing a naive fence toggle with a real
parser moved the corpus total by 0.1 percent, which says the parser was not
worth writing. Counting pages instead, a fifth of them were wrong and the worst
by over two percent. Parsing errors are sparse and one-directional, so a sum is
robust to exactly the defect you are looking for. A sum is the worst available
instrument for finding a parsing bug.

**The tradeoff to name.** Writing your own parser is a maintenance
liability and I would not recommend it as a default: use a real Markdown library
where you can. The case for owning the fence logic in a checker is that it has
to answer questions a renderer does not, such as whether a closing fence
carries an info string, and that it has to be fast enough to run on every
commit. That is a narrow justification and it does not extend to parsing links
or tables, which I would not hand-roll.

**One sharper point.** The correction I nearly discarded as negligible, 65 words
across the corpus, is 84 percent of the text in a freshly scaffolded page. The
same term, the same measurement, three orders of magnitude apart depending on
which pages are in the sample. "This correction is negligible" is a claim about
a sample and not about a corpus, and it needs re-checking whenever the sample
changes, which in a growing corpus is constantly.

## Putting it into practice

**The work product.** A measurement over a corpus you own, with its error budget
written down and a fixture that pins the answer.

**Three things to do, in order:**

1. Count something about your own corpus the naive way, then subtract front
   matter, comments and code in that order, and write down what each correction
   was worth. Predict the ranking first; most people put code third.
2. Take any corpus measurement you already trust and report its worst single
   item alongside the total. If they tell different stories, the total was
   hiding a bug.
3. Build a two-page fixture, one ordinary and one with a four-backtick fence
   containing three-backtick fences, and count both by hand. Every parsing bug
   in this project would have been caught by that one file.

**How to tell it is working.** `docpack` is seven modules
and 153 tests operating on a documentation tree as data, and this guide's own
`src/fieldguide/fences.py` exists because three successive naive versions
returned plausible wrong answers; every figure above is reproducible from the
two repositories. What is not demonstrated is scale: the largest corpus here is
125 pages, and nothing on this page has been tested against the tens of
thousands where streaming, incremental parsing and caching would start to
matter.

## Further reading

Each source was opened and checked on 30 November 2026.

- [pathlib: Object-oriented filesystem
  paths](https://docs.python.org/3/library/pathlib.html), Python Software
  Foundation, Python 3 documentation. The reference for walking a documentation
  tree, including `rglob` and its notes on result order and suppressed errors.
- [PyYAML Documentation](https://pyyaml.org/wiki/PyYAMLDocumentation), PyYAML
  project. The documentation for the usual front matter library; read the
  warning about `yaml.load` on untrusted input and why `safe_load` is the
  default to use.
- [markdown-it-py](https://markdown-it-py.readthedocs.io/en/latest/), Executable
  Books project. A CommonMark-based Markdown parser for Python with a token
  stream and plugins, for when a small hand-written parser is no longer enough.
- [Automate the Boring Stuff with Python](https://automatetheboringstuff.com/),
  Al Sweigart, third edition. A free, practical introduction aimed at people who
  are not programmers; the chapters on files, regular expressions and organizing
  files cover most of what content scripting needs.

## Related

- [Content and data transformation](content-data-transformation.md), the second of the three jobs
- [API integration](api-integration.md), the third one
- [Custom linters](custom-linters.md), where these habits get enforced
- [Code-sample validation](code-sample-validation.md), the fence parser's main consumer
- [Cognitive load in technical content](cognitive-load.md), where the aggregate-against-per-item lesson first appears
