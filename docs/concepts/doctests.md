---
title: Doctests and executable docstrings
summary: Making the example in a docstring run, and measuring the examples that are not there.
description: Making the example in a docstring run, and measuring the examples that are not there.
diataxis: how-to
audience: developer
concept: doctests
tags: [qa, supporting]
---

# Doctests and executable docstrings

*Making the example in a docstring run, and measuring the examples that are not there.*

`supporting` · difficulty 2 · 2h

> Keeping examples in docstrings executable, so they fail when the code changes.

**Prerequisites:** [Code-sample validation](code-sample-validation.md)

## What it is

An example written inside a docstring, in the form of an interactive session,
that a test runner executes and checks. The example that appears in your
[generated API reference](api-reference-generation.md) is the same text that
has to pass CI, so the reference cannot drift from the code it documents.

It is the cheapest form of [code-sample validation](code-sample-validation.md),
because the sample and the implementation are in the same file and cannot be
edited separately.

## Overview

[Reference documentation](reference-docs.md) earns trust by showing a function in use: call it with
these arguments and you get this back. That example is the part of a docstring a
reader is most likely to copy, and it is the part least likely to be checked
when the function changes. A doctest closes that gap by making the example
itself the test. The runner executes the example as written and compares what it
prints with what the docstring says it prints.

**The idea started in Python and spread to most languages with a documentation
culture.** Python's standard library `doctest` module scans docstrings for text
that looks like an interactive session, runs it, and reports any mismatch. Its
documentation names three uses: keeping docstrings current, regression testing,
and tutorial-style "executable documentation." Rust builds the same thing into
its toolchain, so code blocks in doc comments compile and run under `cargo
test`. Go takes a different route with example functions in test files, whose
expected output is written in a comment and whose code appears in the generated
docs.

**The mechanism has three parts.** There is a source of examples, usually
docstrings or code blocks in doc comments. There is a runner that finds them,
executes them in an isolated namespace and captures output. And there is a
comparison step that decides whether the actual output matches the documented
one, with directives that relax the comparison for whitespace, ellipses or
exception detail. In Python projects, pytest's `--doctest-modules` flag is the
usual runner, and it adds conveniences such as a fixture for injecting shared
names and a flag for comparing floating-point output to the precision written.

**Doctests are a narrow tool, and that is a strength.** They sit at the
reference layer of [code-sample validation](code-sample-validation.md): one
function, one call, one result. They are a poor fit for anything that needs
setup, network access, ordering of dictionary or set output, or several steps.
Those belong in unit tests, in a [doc test harness](doc-test-harness.md) that
runs Markdown samples, or in a [tutorial](tutorial-design.md) checked by
[cold-start testing](coldstart-testing.md). The Reference section below maps
each approach to the drift it catches.

**The alternatives trade closeness for power.** A unit test can use fixtures,
mocks and parameterization, but the reader never sees it. A sample in a Markdown
page can show a whole workflow, but it lives in a separate file and needs extra
tooling to execute. A doctest is weaker than both, and it is the only one where
the example a reader sees and the assertion CI runs are literally the same text,
so they cannot drift apart.

**Its limits are about what it measures.** A passing doctest suite proves that
the examples somebody wrote still work; it says nothing about functions that
have no example. It can also degrade readability, because an exact-output
session for a complex object is long and brittle. Teams that adopt doctests well
keep them short, round or normalize unstable output, and measure how much of the
public API carries a runnable example, as the golden path does.

**For documentation work, doctests protect the page readers trust most.**
[Generated API reference](api-reference-generation.md) carries the authority of
the code, so a wrong example there misleads more than a wrong sentence in a
guide. Executable examples are also useful to machines: a retrieval system or
coding assistant that quotes an example from your reference is quoting something
that ran on the last build. That makes doctests one of the cheapest ways to make
reference content dependable for both human readers and the tools built on top
of it.

## How this applies to your role

Doctests are the version of a doc test harness that costs nothing to adopt: one flag in `pyproject.toml` and every docstring
example is executed on every run.

The specific decay they prevent is the worst kind, because it is invisible. A
function's behavior changes, the docstring example still *looks* plausible,
and the generated reference publishes a wrong answer with the authority of
auto-generated documentation. Readers trust generated reference material more
than hand-written prose, which makes a stale example in it more damaging.

They also change how people write docstrings. An example that must execute
cannot be hand-waved, which tends to produce more concrete, more useful
documentation than one that only has to look reasonable.

## The golden path

Adopt doctests, hit the trap everyone hits, then measure the examples you do
not have. About twenty-five minutes.

**Step 1: a module with examples**

````bash
mkdir -p doctest-demo && cd doctest-demo
cat > money.py <<'EOF'
"""Money helpers."""


def split(total, ways):
    """Split a total into equal shares.

    >>> split(10, 4)
    [2.5, 2.5, 2.5, 2.5]
    >>> split(10, 3)
    [3.33, 3.33, 3.34]
    """
    base = round(total / ways, 2)
    shares = [base] * ways
    shares[-1] = round(total - base * (ways - 1), 2)
    return shares


def fees(amount):
    """Return the fee.

    >>> fees(100)
    2.9
    """
    return amount * 0.029
EOF
````

Both examples look correct. One of them is not.

**Step 2: run them**

```bash
python3 -m pytest --doctest-modules money.py -q
```

```
_____________________________ [doctest] money.fees _____________________________
021 >>> fees(100)
Expected:
    2.9
Got:
    2.9000000000000004

1 failed, 1 passed
```

`100 * 0.029` is not 2.9 in binary floating point. Nobody writing that
docstring by hand would have written `2.9000000000000004`, and nobody reviewing
it would have queried `2.9`. This is the entire argument for doctests in four
lines: the example was wrong, in a way review does not catch, and execution
found it immediately.

Note the `split(10, 3)` example passed. The uneven split genuinely returns
`[3.33, 3.33, 3.34]`, which is worth knowing and is exactly the kind of
behavior a reader wants documented.

**Step 3: fix it the right way**

```bash
python3 - <<'PY'
from pathlib import Path
t = Path("money.py").read_text()
Path("money.py").write_text(t.replace(
    "    >>> fees(100)\n    2.9\n",
    "    >>> round(fees(100), 2)\n    2.9\n"))
PY
python3 -m pytest --doctest-modules money.py -q
```

```
2 passed in 0.02s
```

Rounding in the example is better than pasting the full float. The reader
learns the rounded figure they care about, and the assertion stops being
hostage to the last bit of a float.

**Step 4: the exit codes, which are not what you expect**

```bash
printf 'def f(x):\n    """No example here."""\n    return x\n' > empty.py

python3 -m doctest empty.py >/dev/null 2>&1
echo "python -m doctest, module with no doctests: exit=$?"

python3 -m pytest --doctest-modules empty.py -q >/dev/null 2>&1
echo "pytest --doctest-modules, same module:     exit=$?"
```

```
python -m doctest, module with no doctests: exit=0
pytest --doctest-modules, same module:     exit=5
```

`python -m doctest` is silent and successful on a module with no examples,
which is correct behavior and a trap: if a docstring is reformatted and the
`>>>` lines are lost, nothing fails. Pytest's exit 5 means "no tests were
collected", which CI reads as a failure and which you will hit the first time
you point `--doctest-modules` at a single file.

**Step 5: measure the examples that do not exist**

A doctest that was never written cannot fail, so coverage is the missing
number:

```python
import ast
import pathlib

for path in [pathlib.Path("money.py"), pathlib.Path("empty.py")]:
    tree = ast.parse(path.read_text())
    rows = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if node.name.startswith("_"):
                continue
            rows.append((node.name, ">>>" in (ast.get_docstring(node) or "")))
    covered = sum(1 for _n, ok in rows if ok)
    print(f"{path}: {covered}/{len(rows)} public callables carry a runnable example")
    for name, ok in rows:
        print(f"    {'yes' if ok else 'NO '}  {name}")
```

```
money.py: 2/2 public callables carry a runnable example
    yes  split
    yes  fees
empty.py: 0/1 public callables carry a runnable example
    NO   f
```

**What you built.** Executed examples, plus the number that tells you how much
of your public surface has one. The second is the part most projects never add,
and it is the difference between "our doctests pass" and "our public API is
documented with examples that pass."

## Reference

### Enabling them

```toml
# pyproject.toml
[tool.pytest.ini_options]
addopts = "--doctest-modules"
testpaths = ["tests", "src"]
```

`testpaths` must include the source tree, not just `tests`, or the docstrings
are never collected. This is the most common reason a project believes it runs
doctests and does not.

### Directives worth knowing

| Directive | Use for |
|---|---|
| `# doctest: +ELLIPSIS` | Output containing a path, address or timestamp; `...` matches anything |
| `# doctest: +SKIP` | An example that is illustrative and cannot run |
| `# doctest: +NORMALIZE_WHITESPACE` | Wrapped output you do not want to match exactly |
| `# doctest: +IGNORE_EXCEPTION_DETAIL` | An expected exception whose message may change |

Reach for `+ELLIPSIS` before `+SKIP`. A skipped doctest looks like coverage in
the file and provides none.

### What doctests are good and bad at

| Good | Bad |
|---|---|
| Small, pure functions with a clear return | Anything needing setup or fixtures |
| Showing a return value's exact shape | Floating point, unless you round |
| Documenting edge cases, as `split(10, 3)` does | Dict or set ordering |
| Keeping a generated reference honest | Multi-step workflows, which belong in a [tutorial](tutorial-design.md) |
| Error messages a user will see | Anything slow, networked or stateful |

When a doctest wants fixtures, it has stopped being documentation and become a
unit test written in an awkward syntax. Move it.

### Where this fits against the alternatives

| Approach | Sample lives | Catches drift when |
|---|---|---|
| Doctests | In the docstring | The function's behavior changes |
| [Sample validation](code-sample-validation.md) | In Markdown pages | A tutorial or how-to goes stale |
| [Doc test harness](doc-test-harness.md) | Either, with infrastructure | You need skip budgets, output fixtures, reporting |
| [Cold-start testing](coldstart-testing.md) | In the quickstart | The install path breaks |

They are complements. Doctests cover the reference layer, where functions are
small and examples are one-liners. They are a poor fit for tutorials, and
trying to force a tutorial into docstrings is how projects end up with
unreadable module headers.

## Building it for real

The golden path enables doctests on one small module, fixes one floating-point
example and measures coverage. A real package has hundreds of functions, several
Python versions, optional dependencies and contributors who have never written a
doctest.

**Collection: how do you make sure doctests actually run?** Put
`--doctest-modules` in the project's pytest configuration, include the source
tree in `testpaths`, and add a CI check that the collected doctest count is
above zero and does not drop sharply between runs. A configuration that silently
collects nothing is the most common failure, and it looks like success.

**Unstable output: how do you handle floats, paths and ordering?** Round floats
in the example, or use pytest's `NUMBER` flag on the specific examples that need
it rather than globally. Sort dictionary and set output in the example. Use
`+ELLIPSIS` for paths, addresses and timestamps. Treat `+SKIP` as a last resort
and count skips, since a skipped example is documentation with no test behind
it.

**Setup: what do you do when an example needs state?** Provide shared names
through a `doctest_namespace` fixture in `conftest.py`, so examples stay short.
If an example needs files, a database or a network, it is no longer a doctest;
turn it into a unit test, and keep a short, runnable illustration in the
docstring if one is possible.

**Coverage: which functions must have an example?** Require one on every public
function whose return value is not obvious from its signature, and measure the
share of public API with a runnable example in CI, as the golden path's script
does. Do not require examples on trivial accessors; that produces filler.

**Versions: what happens across Python or library versions?** Run doctests on
every supported version in the test matrix. Output that differs by version, such
as reprs or error messages, is a sign the example is showing implementation
detail; rewrite it to show the stable part, or use `+IGNORE_EXCEPTION_DETAIL`
for exceptions.

**Published docs: how do you keep the rendered example and the tested one the
same?** Generate the reference from the same docstrings the tests run, with [API
reference generation](api-reference-generation.md), and never paste examples
into separate pages. If a page needs a longer example, include it from a tested
file instead of copying it.

**Other languages: does this apply outside Python?** Yes, with each ecosystem's
native tool. Rust doc tests run under `cargo test` with attributes such as
`no_run` and `should_panic`; Go example functions with an output comment run
under `go test`. Use the native mechanism rather than a cross-language harness
wherever it exists, and use a [doc test harness](doc-test-harness.md) for
samples in prose pages.

**Ownership: who fixes a failing doctest?** The engineer whose change broke it,
in the same pull request, exactly as with any failing test. A docs team that
fixes doctests after the fact teaches engineers that examples are someone else's
problem.

## Explaining it to your team

**Lead with the generated reference.** "Doctests keep the examples in generated
API documentation honest, which matters because readers trust generated
reference material more than prose and therefore get hurt worse when it is
stale. The cost is one line in `pyproject.toml`."

**The follow-up is where they break down**, and the answer should be specific:
floating point, dict ordering, and anything needing fixtures. Say that you
round in the example rather than pasting a full float repr, and that a doctest
wanting a fixture should become a unit test.

**The tradeoff to name.** Doctests make docstrings longer and partly
mortgage readability to testability. A module whose header is forty lines of
session transcript is worse documentation than one with a clear paragraph, even
though the transcript is verified. The honest position is that doctests belong
on small functions with interesting return values, not on everything.

**One sharper point.** A doctest that does not exist cannot fail, so "our
doctests pass" is a claim about the examples somebody happened to write. The
useful metric is what fraction of the public surface carries a runnable
example, which is twenty lines of `ast` walking and is almost never measured.
Bring the number.

## Putting it into practice

**The work product.** A repository with `--doctest-modules` enabled against the
source tree, and ideally a coverage number for runnable examples.

**Three things to do, in order:**

1. Run the golden path. The `fees(100)` failure is the whole argument, and
   it takes two minutes to reproduce.
2. Add `--doctest-modules` to a project you own, with `testpaths` including the
   source. Whatever fails was already wrong in your published reference.
3. Run the step 5 coverage script over your package and write the number down.
   It is the number nobody else on the team will have.

**How to tell it is working.** `docpack` runs
`--doctest-modules` across its package, so every docstring example is executed,
and one of them broke a strict build and had to be fixed. The broken one is the
story: it proves the examples are load-bearing rather than decorative.

## Further reading

Each source was opened and checked on 30 November 2026.

- [doctest: Test interactive Python
  examples](https://docs.python.org/3/library/doctest.html), Python Software
  Foundation, updated 30 November 2026. The standard library module's full
  documentation, including option flags and a closing section on how doctests
  are best used. Read the directives section before writing your first `+SKIP`.

- [How to run doctests](https://docs.pytest.org/en/stable/how-to/doctest.html),
  pytest documentation (Holger Krekel and the pytest-dev team), undated. The
  runner most Python projects use, with configuration, the `NUMBER` flag for
  floats and the `doctest_namespace` fixture.

- [Documentation
  tests](https://doc.rust-lang.org/rustdoc/write-documentation/documentation-tests.html),
  The rustdoc Book, Rust project, undated. How Rust compiles and runs examples
  in doc comments, hides setup lines, and marks examples that should panic or
  not run. A good model of doctests designed into a toolchain.

- [Testable Examples in Go](https://go.dev/blog/examples), Andrew Gerrand, The
  Go Blog, 2015. Go's example functions, which check printed output and also
  appear in package documentation. A useful contrast: the example lives in a
  test file, not in the docstring.

## Related

- [Code-sample validation](code-sample-validation.md), the same idea for Markdown pages
- [Building a doc test harness](doc-test-harness.md), when one flag is no longer enough
- [Generated API reference](api-reference-generation.md), what doctests keep honest
- [Python for content automation](python-for-content.md), the tooling underneath
