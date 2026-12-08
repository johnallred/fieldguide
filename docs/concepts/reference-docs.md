---
title: Writing reference documentation
summary: Reference that mirrors the product, is scanned rather than read, and is checked against the source so it cannot quietly drift.
description: Reference that mirrors the product, is scanned rather than read, and is checked against the source so it cannot quietly drift.
diataxis: explanation
audience: developer
concept: reference-docs
tags: [ia, supporting]
---

# Writing reference documentation

*Reference that mirrors the product, is scanned rather than read, and is checked against the source so it cannot quietly drift.*

`supporting` · difficulty 2 · 3h

> Writing and maintaining reference a reader can scan for one fact and trust.

**Prerequisites:** [Diátaxis](diataxis.md)

## What it is

The pages a reader consults for one fact and then leaves: every option of a
command, every field of a configuration file, every error code, limit and
default. It describes the product and does nothing else, in a structure that
mirrors the product so the reader can find the entry without reading the page.

It is one of the four kinds in [Diátaxis](diataxis.md). Its one job is to be
correct, so the work is less in the writing than in keeping it matched to the
thing it describes.

## Overview

Reference is the kind of documentation readers use most and notice least. Nobody
reads a configuration reference from the top; they arrive from search or from a
link in a how-to guide, find the row they need, and go back to work. When it is
right, it is invisible. When it is wrong, the reader has no way to tell, because
the whole point of looking something up is that you did not already know it.

**Diátaxis gives reference four principles.** Daniele Procida's page on the type says reference should describe and only
describe, in a neutral and austere voice. It should also adopt standard patterns so material appears where readers expect it;
respect the structure of the machinery, so the documentation's shape follows the
product's; and give brief examples of usage without sliding into instruction.
Each principle is a constraint on the writer. Opinion, steps and argument all
belong on other pages, and the reference links to them.

**Mirroring the product is what makes reference scannable.** If the command has
four options, the page has four rows, in the order the command lists them. If
the configuration file has sections, the page has the same sections with the
same names. The reader then navigates the page with the knowledge they already
have of the product, and a missing row is visible as a gap. This is also why so
much reference can be [generated](api-reference-generation.md): when the
structure follows the code, the code can produce the structure.

**Consistency is the other half of scannability.** A reader who has used one
entry knows how to read the next only if every entry has the same parts in the
same order. Google's developer documentation style guide is specific about it
for API reference. Every class, method, parameter, return value and exception
gets a description. The first sentence says what the thing does because summary
views show only that sentence, Boolean parameters say what true and false do,
and deprecations name the replacement and the version where the deprecation
began. Rules like these
look fussy until a reader has to compare forty entries.

**The hard part is staying correct.** The product changes and the reference does
not hear about it. An engineer adds an option, changes a default or renames an
error code, and the page is now wrong in one row, which is the worst way to be
wrong because the rest of the page still looks authoritative. Generation solves
this for anything the source declares, such as signatures and types, and the
generated reference page on this site covers that half. Much reference has no
generator: command-line options described by hand, configuration files,
environment variables, limits and quotas, error catalogs, and the prose in every
entry. For those, the dependable approach is to keep the reference
hand-written and check it against the source, so the build fails when the two
disagree. The golden path builds exactly that check.

**Its limits are about meaning, not facts.** A check can confirm that an option
exists, that its default matches, and that its row has a description. It cannot
confirm that the description is true, that the example still demonstrates what
it claims, or that a limit documented as "per account" is not actually per
region. Those need a reviewer who [reads the code](reading-code-to-verify.md)
or asks an engineer. The mechanical check frees that reviewer from the rows a
computer can verify.

## How this applies to your role

Whoever owns a product's documentation owns its reference, and most of the work
is maintenance. On a Tuesday it looks like a pull request that adds a flag with no
documentation. Or it is a support ticket where a customer followed the documented
default and got a different one, or a request to document a configuration file
that has grown forty undocumented keys over two years.

The judgment the role needs is deciding, for each piece of reference, whether it
should be generated, written and checked, or written and reviewed. Signatures
from source should be generated. Options, fields and codes whose list is
declared in code but whose descriptions need a writer should be written and
checked. Behavior no code declares, such as rate limits enforced by another
service, should be written, owned and put on a review date. Getting that split
right is most of what makes a reference trustworthy, and it is a decision that
usually needs a conversation with the engineers who own the source, which
[working with engineers](working-with-engineers.md) covers.

## The golden path

Write a reference page for a small command-line tool, check it against the
tool's own parser, then change the tool the way an engineer would and watch the
check catch the drift. Twenty minutes, Python 3, nothing to install.

**Step 1: the machinery**

A stand-in for a real tool: three options, declared with `argparse`. The
`build_parser` function is the source of truth the reference has to match.

```bash
mkdir -p ref-demo && cd ref-demo
cat > widgetq.py <<'EOF'
"""The widget queue's command line: the machinery the reference describes."""
import argparse


def build_parser():
    parser = argparse.ArgumentParser(prog="widgetq")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--batch-size", type=int, default=100)
    parser.add_argument("--visibility-timeout", default="30s")
    return parser


if __name__ == "__main__":
    print(build_parser().parse_args())
EOF
```

**Step 2: the reference page**

One row per option, in the order the parser declares them, each with its default
and a one-sentence description. The descriptions are the part no tool could
write.

```bash
mkdir -p reference
cat > reference/cli.md <<'EOF'
# widgetq command line

Options for `widgetq`. Every option is optional.

| Option | Default | Description |
|---|---|---|
| `--workers` | `4` | Number of worker processes. |
| `--batch-size` | `100` | Items pulled from the queue per poll. |
| `--visibility-timeout` | `30s` | How long a claimed item stays hidden from other workers. |
EOF
```

**Step 3: a check that compares the page with the parser**

The check reads the table, asks the parser for its options, and reports four
kinds of disagreement: an option missing from the page, an option on the page
that the parser does not have, a default that differs, and rows out of the
parser's order. It also requires every description to be a sentence, which
catches the empty cell an engineer leaves when adding a row in a hurry.

```bash
cat > ref_check.py <<'EOF'
"""Compare a hand-written option table with the parser it describes.

Usage: python3 ref_check.py reference/cli.md
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, ".")
from widgetq import build_parser  # noqa: E402

page = Path(sys.argv[1]).read_text()
rows = re.findall(r"^\| `(--[\w-]+)` \| `([^`]*)` \| (.*) \|$", page, re.M)
documented = {option: default for option, default, _ in rows}
actual = {
    action.option_strings[0]: str(action.default)
    for action in build_parser()._actions
    if action.option_strings and action.option_strings[0] != "-h"
}

problems = []
for option in sorted(actual.keys() - documented.keys()):
    problems.append(f"{option} is in the parser but not on the page")
for option in sorted(documented.keys() - actual.keys()):
    problems.append(f"{option} is on the page but not in the parser")
for option in sorted(actual.keys() & documented.keys()):
    if actual[option] != documented[option]:
        problems.append(f"{option}: page says {documented[option]}, parser says {actual[option]}")

shared = [option for option in actual if option in documented]
if [option for option in documented if option in actual] != shared:
    problems.append("rows are not in the parser's order")

for option, _, description in rows:
    if not description.strip().endswith("."):
        problems.append(f"{option}: description is empty or not a sentence")

for problem in problems:
    print(f"FAIL  {problem}")
print(f"ok: {len(actual)} options, page matches parser" if not problems else f"{len(problems)} problem(s)")
sys.exit(1 if problems else 0)
EOF
python3 ref_check.py reference/cli.md
```

```text
ok: 3 options, page matches parser
```

`_actions` is a private attribute of `argparse`, which is acceptable in a check
you own and pin; it is the only place the parser exposes its full option list.

**Step 4: change the tool, not the page**

This is what happens in a real repository: an engineer lowers a default and adds
an option in the same pull request, and nobody opens the reference.

```bash
python3 - <<'PY'
from pathlib import Path
p = Path("widgetq.py")
source = p.read_text()
source = source.replace("default=100", "default=50")
source = source.replace('    return parser', '    parser.add_argument("--max-retries", type=int, default=5)\n    return parser')
p.write_text(source)
PY
python3 ref_check.py reference/cli.md
```

```text
FAIL  --max-retries is in the parser but not on the page
FAIL  --batch-size: page says 100, parser says 50
2 problem(s)
```

The page still reads as complete and authoritative. Without the check, the first
reader to learn about the new default would be one whose batches came out half
the size they expected.

**Step 5: fix the page**

```bash
python3 - <<'PY'
from pathlib import Path
p = Path("reference/cli.md")
page = p.read_text().replace("| `100` |", "| `50` |")
page += "| `--max-retries` | `5` | Attempts before an item moves to the dead-letter queue. |\n"
p.write_text(page)
PY
python3 ref_check.py reference/cli.md
cat reference/cli.md
```

```text
ok: 4 options, page matches parser
# widgetq command line

Options for `widgetq`. Every option is optional.

| Option | Default | Description |
|---|---|---|
| `--workers` | `4` | Number of worker processes. |
| `--batch-size` | `50` | Items pulled from the queue per poll. |
| `--visibility-timeout` | `30s` | How long a claimed item stays hidden from other workers. |
| `--max-retries` | `5` | Attempts before an item moves to the dead-letter queue. |
```

**What you built.** A hand-written reference page and a check that holds it to
the parser it describes: every option present, every default right, the rows in
the parser's order and every description a sentence. The check caught both
changes an engineer made without touching the page. What it cannot tell you is
whether "Attempts before an item moves to the dead-letter queue" is true; that
still takes someone who has read the code.

## Reference

### The four principles, applied

| Principle | In practice | Violation |
|---|---|---|
| Describe and only describe | Neutral, present tense, no advice | "We recommend setting this to 8" |
| Adopt standard patterns | Same parts in the same order in every entry | One entry has an example, the next has a warning, the third has neither |
| Mirror the machinery | Sections and order follow the product | Options sorted by how often the author uses them |
| Give brief examples | A line or two of usage per entry where it helps | A worked scenario with narration |

### What each entry needs

| Kind of entry | Parts |
|---|---|
| Command-line option | Name, value type, default, one-sentence description, allowed values |
| Configuration field | Key path, type, default, required or optional, description, since version |
| API method | What it does (first sentence), parameters, return value, errors, example |
| Error code | Code, message as the reader sees it, cause, link to the fix |
| Limit or quota | Value, scope (per account, per region, per request), whether it can be raised, how |
| Environment variable | Name, effect, default when unset, which component reads it |

### Generate, check, or review

| Source of truth | Approach | Example |
|---|---|---|
| Declared in code, with docstrings | Generate | Python API signatures through [Sphinx](sphinx.md) or mkdocstrings |
| Declared in a specification | Generate | HTTP API reference from [OpenAPI](openapi.md) |
| Declared in code, descriptions written by hand | Write and check | Command-line options, configuration keys, error enums |
| Not declared anywhere the docs can read | Write, own and review | Limits enforced by another service, behavior under load |

### Signals that reference is doing another page's job

| Signal | Usually means |
|---|---|
| Numbered steps inside an entry | A how-to guide leaking in |
| "Why" or "because" paragraphs | Explanation leaking in |
| "We recommend" | Advice that belongs in a how-to guide or an explanation |
| Entries in a different order from the product | Structure chosen by the writer, not the machinery |

## Building it for real

The golden path checks one table against one parser. A real product has several
sources of truth, versions in the field, reference in more than one format and
readers who arrive from search into the middle of a page. These are the
questions to answer.

**Scope: which reference should be generated rather than written?** Anything
whose structure and wording live in the source with a maintainer who will keep
them current. Generated reference is right by construction for what the source
declares, and the [generated API reference](api-reference-generation.md) page
covers the tooling. Write by hand only what the source cannot say, and keep the
hand-written part as small as the reader's needs allow.

**Checks: what should the build compare?** Every list the source declares:
option names, defaults, configuration keys, enum values, error codes. The
comparison belongs in [documentation CI](documentation-ci.md) in the product's
own repository, so the pull request that changes the code fails until the
reference changes too. Where the docs live in another repository, export the
declared lists as a build artifact, such as a JSON file of options, and check
against that rather than importing the product's code.

**Versions: what about readers on older releases?** Reference is the kind of
documentation most tied to a version, because every row is a fact about one
release. Publish it per version with [versioning](versioning.md), record "since"
and "deprecated in" for each entry, and keep [release notes](release-notes.md)
as the place that explains changes. A reader on an older release should land on
the reference for that release, with a banner pointing to the current one.

**Descriptions: who checks that they are true?** A reviewer who can read the
code, or the engineer who wrote it. Make the description part of the pull
request template for any change that adds or alters an entry, so the person who
knows the behavior writes the first draft, and have a writer edit it for the
house patterns. [Docs review](docs-review.md) and [working with
engineers](working-with-engineers.md) cover the process.

**Consistency: how do you keep forty entries the same shape?** Write the entry
pattern down in the [style guide](style-guide.md), give writers a
[template](templates-scaffolding.md) per kind of entry, and lint the cheap
parts: every row has every column, descriptions are sentences, Boolean
descriptions say what true and false do. A [custom linter](custom-linters.md)
is a small amount of code for a large reduction in review comments.

**Findability: how do readers reach the right entry?** Give every entry a
stable anchor, use the product's exact names as headings so search matches
them, and link to entries from how-to guides rather than repeating them. For AI
assistants, keep entries self-contained so a [retrieved chunk](chunking.md)
carries its own name, type and default, and mark the page type in
[metadata](metadata.md) so "what is the default" questions are routed to
reference first.

**Undeclared facts: what about behavior nothing in the source declares?** Give
each such entry an owner and a review date, and record where the fact came
from, such as a load test, a support case or a conversation with the service's
team. [Freshness monitoring](freshness-monitoring.md) flags the entries whose
review date has passed. These are the rows most likely to be wrong, so they are
the ones worth the process.

## Explaining it to your team

**How to explain it.** "Reference is the part of the docs people look things up
in. It lists everything the product has, in the same order the product has it,
and describes each item the same way. It does not advise and it does not
explain; it links to the pages that do."

**The follow-up you will get is "can't we just generate it?"** Some of it, and
you should. Signatures, types and anything declared with docstrings should be
generated. The rest, such as option descriptions, configuration files, limits
and error catalogs, has no generator, and for that the answer is to write it and
make the build check it against the source, so it cannot drift silently.

**The tradeoff to name.** Strict reference is unfriendly to newcomers. It assumes
the reader knows what they are looking for, and a page of forty options with no
advice leaves someone who does not know which one matters on their own. The
answer is a how-to guide or a tutorial that links into the reference, not advice
inside it, but that means writing and maintaining both. And checks against the
source tie the docs to the product's code, which costs coordination when the
docs live in a separate repository.

**One sharper point.** Reference is the only kind of documentation where a
single wrong row damages the rest of the page, because readers trust a reference
as a whole or not at all. A tutorial with a confusing step still teaches; a
reference with a wrong default teaches the reader to stop looking things up.
That is why the check matters more than the prose here.

## Putting it into practice

**The work product.** A reference section where every entry follows one
pattern, the declared parts are generated or checked against the source in CI,
and the undeclared parts each have an owner and a review date.

**Three things to do, in order:**

1. **Run the golden path.** The two failures in step 4 are the demonstration
   to show an engineering team, because they are the exact pull request every
   team has merged.
2. **Classify your reference by source of truth.** List every reference page and
   mark each as generated, declared but hand-written, or undeclared. The middle
   group is where drift lives, and the size of it is a useful number to report.
3. **Check one declared list.** Pick the most used command or configuration file
   in the middle group and add a check like the one above to the product's CI,
   so the next change that adds an option fails until the page changes too.

**How to tell it is working.** Pull requests that change options start touching
the reference in the same commit, because the build makes them. Support tickets
that quote a wrong default stop arriving for checked pages, and the ones that
still arrive point at the undeclared entries, which tells you where the next
review should go.

## Further reading

Each source was opened and checked on 7 December 2026.

- [Reference](https://diataxis.fr/reference/), Daniele Procida, Diátaxis. The
  four principles: describe and only describe, adopt standard patterns, respect
  the structure of the machinery, and provide examples.
- [API reference code
  comments](https://developers.google.com/style/api-reference-comments), Google
  developer documentation style guide. Entry-level patterns for classes,
  methods, parameters, return values, exceptions and deprecations, including the
  rule that the first sentence must stand alone.
- [Reference template](https://www.thegooddocsproject.dev/template/reference),
  The Good Docs Project. A template for reference articles that mirror an
  application's structure, with guidance on consistency and on what to leave
  out.

## Related

- [Diátaxis](diataxis.md), the framework that defines reference by what it leaves out
- [Generated API reference](api-reference-generation.md), the half of reference a tool can write
- [OpenAPI](openapi.md), reference generated from a specification rather than code
- [Writing how-to guides](how-to-guides.md), the pages that link into reference for the options they do not use
- [Versioning](versioning.md), because every reference row is a fact about one release
