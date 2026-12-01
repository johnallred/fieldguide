---
title: Code-sample validation
summary: Executing the examples in your documentation, and asserting their output rather than just their exit code.
description: Executing the examples in your documentation, and asserting their output rather than just their exit code.
diataxis: how-to
audience: developer
concept: code-sample-validation
tags: [qa, core]
---

# Code-sample validation

*Executing the examples in your documentation, and asserting their output rather than just their exit code.*

`core` · difficulty 3 · 5h

> Proving every code sample in the docs still runs and still produces what the page says.

**Prerequisites:** [Docs-as-code](docs-as-code.md)

**Leads to:** [Building a doc test harness](doc-test-harness.md), [Cold-start testing](coldstart-testing.md), [Doctests and executable docstrings](doctests.md), [Multi-platform parity](multi-platform-parity.md), [Sample applications and galleries](sample-apps.md)

## What it is

Extracting the code blocks out of your documentation and running them, so that
a sample which no longer works fails a build instead of failing a reader.

Every docs-as-code pipeline needs it. The distinction that separates a real implementation
from a checkbox is whether you assert the **output** or merely the exit code,
and the golden path below makes the difference measurable.

## Overview

Readers copy code samples more than they read prose around them. A sample is
where the documentation makes its most specific claim: type this, and this
happens. It is also the claim most likely to become false without anyone
touching the page, because the code it calls keeps changing underneath it.
Code-sample validation treats each sample as a test of the product, run on every
change, so that a sample which stops working fails a build instead of failing a
reader.

**The idea is older than docs-as-code.** Programming languages have long treated
examples in documentation as tests. Python's [doctests](doctests.md) run
examples written as interactive sessions. Rust's documentation tool compiles and
runs every code block in its docs as part of the test suite. Go's testable
examples, described on the Go blog in 2015, compare what an example prints with
an "Output:" comment and fail when they differ. Documentation teams borrowed the
same move for the samples in guides and tutorials, which live in Markdown rather
than in source code.

**Every implementation has the same three parts.** An extractor finds the code
blocks in the source pages and decides which ones are runnable, usually from the
fence's language tag and a marker for exceptions. A runner executes them in some
scope: each block alone, each page as a sequence, or the whole corpus. A checker
decides what counts as success. That third part is where implementations differ
most, and it is the subject of the reference table below: checking that a block
exits cleanly catches renamed functions, but only comparing output catches a
changed default or a changed count.

**There are several ways to build it, and the choice follows where the samples
live.** Samples in docstrings belong to the language's own tooling, such as
doctest, rustdoc or Go examples, which run with the project's unit tests.
Samples in Markdown pages need an extractor, either a library such as Sybil,
which parses examples out of reStructuredText and Markdown and runs them under
pytest, or a short script like the one in the golden path. A third approach
avoids extraction altogether: keep each sample as a real file in a tested
[sample app](sample-apps.md) and include it into the page at build time through
[single-sourcing](single-sourcing.md). The page can then never show code that
the tests did not run.

**Compared with review, it is the only defense against rot without a diff.** A
reviewer can catch a wrong sample when someone edits it. Nobody reviews the page
when a library releases a new version and the sample silently stops working.
Manual testing before a release catches some of that, but it is slow, it is
skipped under pressure, and it covers the pages someone remembered. A validation
job covers every sample on every change, and it turns "the docs are out of date"
from a support ticket into a failed build.

**Its limits are real.** Some samples cannot run in CI: they need credentials,
cost money, delete things or call services that the build cannot reach. Those
get a skip marker with a reason, and the skip marker is the weak point of the
whole system. Output comparison is brittle against legitimate change, so every
intentional behavior change now needs a docs update in the same pull request.
And a sample that runs correctly can still be the wrong sample for the reader,
which is a question for [sample walkthroughs](sample-walkthroughs.md) and
review.

**For a documentation team, this is where docs and engineering share a test
suite.** A failing sample is often the first signal that a change broke a public
behavior, and engineers learn to read the docs job as a compatibility check. It
is a core gate in [documentation CI](documentation-ci.md), the per-sample layer
under a full [doc test harness](doc-test-harness.md), and the cheaper cousin of
[cold-start testing](coldstart-testing.md), which runs the whole quickstart from
an empty environment.

## How this applies to your role

A code sample is the part of a page a reader trusts most and the part most
likely to be wrong. Prose ages gracefully; a sample either runs or it does not,
and when it does not the reader concludes that nothing on the page can be
relied on.

Samples rot for reasons that have nothing to do with the writer. A parameter is
renamed, a default changes, a method moves, a dependency releases a major
version. Nobody edited the page, and the page became false. This is the
canonical case for automation, because no review process catches it: there is
no diff to review.

The reason it is difficulty 3 rather than 1 is that the obvious implementation
has a hole in it big enough to drive the entire problem through, which is the
subject of step 5.

## The golden path

Build an extractor, discover the state problem, add a skip convention, then
find out that your passing harness is lying to you. About forty-five minutes.

**Step 1: a [tutorial](tutorial-design.md) and the library it documents**

````bash
mkdir -p samples-demo/docs && cd samples-demo

cat > docs/tutorial.md <<'MDEOF'
# Tutorial

First create a client:

```python
from widget import Client
client = Client(token="test")
```

Then list the data sets:

```python
sets = client.list_data_sets()
print(len(sets))
```

A snippet that cannot run here:

```python
client.delete_everything()
```
MDEOF

cat > widget.py <<'EOF'
class Client:
    def __init__(self, token): self.token = token
    def list_data_sets(self): return ["a", "b", "c"]
EOF
````

**Step 2: extract the blocks**

```python
# extract.py
import re
from pathlib import Path

FENCE = re.compile(r"^```(\w+)?\s*$")


def blocks(path, lang="python"):
    out, cur, cur_lang, start = [], None, None, 0
    for n, line in enumerate(path.read_text().splitlines(), 1):
        m = FENCE.match(line)
        if m and cur is None:
            cur, cur_lang, start = [], m.group(1), n
        elif m and cur is not None:
            if cur_lang == lang:
                out.append((start, "\n".join(cur)))
            cur = None
        elif cur is not None:
            cur.append(line)
    return out
```

**Step 3: run each block, and watch the obvious approach fail**

```python
from pathlib import Path
from extract import blocks

for p in sorted(Path("docs").rglob("*.md")):
    for start, code in blocks(p):
        try:
            exec(compile(code, f"{p}:{start}", "exec"), {})
            print(f"  PASS {p}:{start}")
        except Exception as e:
            print(f"  FAIL {p}:{start}  {type(e).__name__}: {e}")
```

```
  PASS docs/tutorial.md:5
  FAIL docs/tutorial.md:12  NameError: name 'client' is not defined
  FAIL docs/tutorial.md:19  NameError: name 'client' is not defined
```

Two failures, neither of them a real defect. A tutorial is a sequence: block
two uses the `client` that block one created. Executing blocks in isolation
tests a document nobody wrote.

**Step 4: one namespace per page**

```python
for p in sorted(Path("docs").rglob("*.md")):
    ns = {}   # shared across this page's blocks, fresh for the next page
    for start, code in blocks(p):
        exec(compile(code, f"{p}:{start}", "exec"), ns)
```

```
  PASS docs/tutorial.md:5
3
  PASS docs/tutorial.md:12
  FAIL docs/tutorial.md:19  AttributeError: 'Client' object has no attribute 'delete_everything'
```

Now the two tutorial steps pass and the remaining failure is honest: that
method does not exist. Per-page rather than per-corpus, because page order is
not a contract and a global namespace makes every page depend on every other.

**Step 5: the step that matters**

Add a skip convention for the destructive block, declare the expected output of
block two, and check it:

````bash
# declare block two's output in an untagged fence after it, and give the
# destructive block a skip marker with a reason
python3 - <<'PY'
from pathlib import Path
p = Path("docs/tutorial.md")
t = p.read_text()
t = t.replace("print(len(sets))\n```\n", "print(len(sets))\n```\n\n```\n3\n```\n", 1)
t = t.replace("client.delete_everything()",
              "# docs: skip (destructive)\nclient.delete_everything()")
p.write_text(t)
PY
````

The harness now captures stdout and compares it against an untagged fence
following the block:

```python
import io
import re
from contextlib import redirect_stdout

SKIP = re.compile(r"^#\s*docs:\s*skip(?:\s*\((?P<why>[^)]*)\))?\s*$", re.M)
BUDGET = 0.25

# ... for each block:
if m := SKIP.search(code):
    skipped += 1
    print(f"  SKIP {p}:{start}  ({m.group('why') or 'no reason given'})")
    continue
buf = io.StringIO()
with redirect_stdout(buf):
    exec(compile(code, f"{p}:{start}", "exec"), ns)
want = expected_after(p, start + len(code.splitlines()) + 1)
got = buf.getvalue().strip()
if want is not None and want != got:
    print(f"  DIFF {p}:{start}  expected {want!r}, got {got!r}")
```

```
  PASS docs/tutorial.md:5  (no expected output declared)
  PASS docs/tutorial.md:12  output matches '3'
  SKIP docs/tutorial.md:23  (destructive)

ran=2 skipped=1 failed=0 mismatch=0
skip ratio 33% (budget 25%)
```

**Step 6: prove why the output assertion is the whole point**

Change the library the way a real release would, adding a fourth data set:

```bash
cat > widget.py <<'EOF'
class Client:
    def __init__(self, token): self.token = token
    def list_data_sets(self): return ["a", "b", "c", "d"]
EOF
python3 harness.py
```

```
  PASS docs/tutorial.md:5  (no expected output declared)
  DIFF docs/tutorial.md:12  expected '3', got '4'
FAIL
```

Caught. Now run a harness that only checks whether blocks execute:

```
  runs-only harness: 2 block(s) executed with no error -> would report GREEN
```

Green. Both blocks ran perfectly. The documentation says the answer is 3, the
software says 4, and a validation suite that only executes samples reports no
problem at all.

**What you built.** The distinction between a sample that runs and a sample
that is correct. Executing samples catches deletions and renames. Asserting
their output catches everything else, which is most of it.

## Reference

### What each level of rigor catches

| Level | Catches | Misses |
|---|---|---|
| Syntax check or lint | Typos, syntax errors | Anything about behavior |
| Execute, check exit code | Removed functions, renamed parameters, import errors | Every changed value, every changed shape |
| Execute, assert output | Changed defaults, counts, formats, error messages | Behavior you did not print |
| Execute in a fresh environment | Missing install steps, undeclared dependencies | Nothing much, and it is slow |

Most teams stop at level two and describe themselves as validating samples.
Level three is where the defects actually are.

### Decisions you have to make

| Decision | Options | What this page recommends |
|---|---|---|
| Namespace | Per block, per page, per corpus | Per page: a tutorial is a sequence, a corpus is not |
| Non-runnable samples | Skip marker, separate tag, exclude by path | A marker in the code, carrying a reason |
| Expected output | Comment, adjacent fence, separate fixture | Adjacent fence, so the reader sees it too |
| Non-determinism | Normalize, redact, or skip | Normalize timestamps and ids; skip only when you cannot |
| Where it runs | Unit test suite, separate CI job | Separate job: it is slower than unit tests |

Declaring expected output in a fence the reader can see is the choice worth
defending. The alternative, a hidden fixture file, means the assertion and the
documentation can disagree without anyone noticing.

### The skip convention, and its budget

A skip marker is necessary and it is also the hole in the system, because the
quickest way to make a failing harness green is to skip the failing block. Two
mitigations, both cheap:

| Mitigation | Effect |
|---|---|
| Require a reason in the marker | A reviewer can judge it; `skip (destructive)` is arguable, bare `skip` is not |
| Cap the skip ratio | The suite fails if too much of the corpus is exempt |

A budget has one honest limitation, visible in step 5: on three blocks, the
ratio can only be 0, 33, 67 or 100 percent, so a 25 percent cap trips on a
corpus with nothing wrong with it. Budgets mean something at a hundred blocks and nothing
at ten. Until then, require the reason and read it in review.

## Building it for real

The golden path runs a few Python blocks from one tutorial against a local
library, with no network, no secrets and no other languages. Real samples span
languages and versions, call services, need credentials and produce output that
changes between runs. These are the questions to answer when doing this for
real, with the answer this guide would give.

**Environment: what do samples run against?** Pin it. Run samples against the
version of the product the docs describe, installed from the same package a
reader would install, in a container or virtual environment built from a
lockfile. A sample that passes against the development branch and fails against
the release is the defect readers hit. Use [reproducible
environments](reproducible-environments.md) so a failure reproduces on a laptop.

**Network and paid services: what about samples that call real APIs?** Run them
against a sandbox account with test credentials, scoped to read-only or to a
disposable project, and stored as CI secrets that fork pull requests never
receive. Where no sandbox exists, record responses once and replay them, and run
the live version on a nightly schedule. Never make the merge gate depend on a
third-party service's uptime.

**Multiple languages: one harness or many?** One extractor and one report, with
a runner per language. The extractor reads every fence, routes it by language
tag, and fails on a tag it has no runner for unless the block is marked as
display-only. That rule stops a new language from slipping in untested because
nobody wrote its runner.

**Non-deterministic output: how do you assert output that changes every run?**
Normalize first: replace timestamps, ids, paths and durations with placeholders
in both the expected and actual output before comparing. Sort output whose order
is not part of the contract. Skip only when normalization cannot work, and say
why in the marker.

**Partial samples: what about snippets that are not complete programs?** Prefer
complete samples, and make the incomplete ones complete with hidden setup, the
way Rust hides lines starting with a hash. A page-level setup block that the
reader does not see is acceptable if it is short and in the same file. A snippet
that cannot be made runnable should be shown as a diff or labeled as an excerpt,
not presented as working code.

**Product versions: which samples run against which release?** Each docs version
runs its samples against its own product version, in a matrix job. When a
product release breaks a sample in the current docs, the failure blocks the docs
branch, not the product release, and the docs owner fixes it within the release
window. See [versioning](versioning.md).

**Speed: how do you keep the job from becoming the slowest in CI?** Run only the
samples on pages the pull request changed, plus all samples when the product
dependency changes, and run the full suite nightly. Give it its own job, as
[documentation CI](documentation-ci.md) recommends, so a typo fix does not wait
for it.

**Ownership: who fixes a sample that broke because the product changed?** The
engineer who changed the behavior, in the same pull request, when the docs live
in the product repository. When they live apart, the docs team owns the fix, and
the failing sample becomes a ticket against the product change that caused it.
Either way, a broken sample is fixed or removed within a release, never skipped
indefinitely.

## Explaining it to your team

**Lead with the difference between running and being correct.** "Extracting
and executing samples catches the obvious rot, renames and deletions. It does
not catch a changed default or a changed count, and those are the majority. So
the harness captures stdout and compares it against an expected-output block
that the reader can also see."

**The follow-up is about samples that cannot run**, and the answer is a skip
marker that carries a reason plus a cap on the skip ratio, with the honest
admission that the cap is meaningless on a small corpus.

**The tradeoff to name.** Output assertions make the harness brittle
against legitimate change. Every intentional behavior change now requires a
documentation update in the same pull request, which is the point and is also
real friction. On a fast-moving product you will spend time updating expected
output for changes you intended. That is the cost of a corpus that cannot
silently lie, and it is worth it, but claiming it is free is the tell of someone
who has not run it.

**One sharper point.** The expected-output fence is a documentation improvement
before it is a testing one. A sample with no output shown makes the reader run
it to find out what happens. Writing the output down helps every reader and
happens to give the harness something to assert, which is the best kind of
quality mechanism: one that makes the page better even when it never fires.

## Putting it into practice

**The work product.** A test that extracts samples from your own documentation,
executes them, and asserts at least some of their output, plus a commit where
it caught a real change.

**Three things to do, in order:**

1. Run the golden path through step 6. The side-by-side of DIFF and GREEN is
   the argument.
2. Point the extractor at a docs site you own and just execute the blocks.
   Whatever fails first is a page currently lying to readers.
3. Add an expected-output fence to the one sample readers ask about most. You
   have improved the page and created an assertion in the same edit.

**How to tell it is working.** `docpack` extracts every
Python block from its documentation and executes it, with `# docpack: skip`
making exceptions visible and a test asserting the skip ratio stays under 25
percent. The part worth explaining to your team is the skip ratio
assertion, because it treats the escape hatch as the threat.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Documentation
  tests](https://doc.rust-lang.org/rustdoc/write-documentation/documentation-tests.html),
  The rustdoc book, Rust project, living documentation (undated). The most
  complete design for runnable docs: hidden setup lines, and attributes for
  samples that should not run, should panic or should fail to compile.
- [Testable Examples in Go](https://go.dev/blog/examples), Andrew Gerrand, The
  Go Blog, 2015. A short explanation of examples that are both documentation and
  tests, with the output comment as the assertion.
- [Sybil documentation](https://sybil.readthedocs.io/en/latest/), Chris Withers,
  version 10.2. A Python library that extracts examples from reStructuredText,
  Markdown and MyST and runs them under pytest or unittest. The off-the-shelf
  version of the golden path's extractor.

## Related

- [Doctests and executable docstrings](doctests.md), the same idea inside the source
- [Building a doc test harness](doc-test-harness.md), this grown into infrastructure
- [Cold-start testing](coldstart-testing.md), running the samples in a fresh environment
- [Documentation CI](documentation-ci.md), the job this belongs in
