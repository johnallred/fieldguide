---
title: Generated API reference
summary: Pulling signatures from source so they cannot drift, and which half of the drift that actually fixes.
description: Pulling signatures from source so they cannot drift, and which half of the drift that actually fixes.
diataxis: how-to
audience: developer
concept: api-reference-generation
tags: [dac, core]
---

# Generated API reference

*Pulling signatures from source so they cannot drift, and which half of the drift that actually fixes.*

`core` · difficulty 2 · 4h

> Producing reference documentation from the code itself, so it assumes no prior context and stays current.

**Prerequisites:** [Docs-as-code](docs-as-code.md)

**Leads to:** [OpenAPI and REST reference](openapi.md)

## What it is

Building the reference layer of your documentation from the source code rather
than writing it by hand. A tool reads signatures, type annotations and
docstrings and emits pages, so the published signature is the real one by
construction.

The part worth understanding precisely is which drift this removes and which it
does not. Generation makes signatures correct automatically. It does nothing
for prose that describes behavior, and it does nothing for the links *into*
the reference unless you use the right reference syntax.

## Overview

An API has two sources of truth about its surface: the code, and the reference
that describes it. When the reference is written by hand, the two start drifting
on the first refactor, and the drift is invisible until a reader calls a
function with a parameter that no longer exists. API reference generation
removes one of the two sources. The reference is produced from the code, its
signatures, type annotations and doc comments, so the published signature cannot
disagree with the real one.

**The approach long predates docs-as-code.** Doc comments that a tool turns into
pages, such as Javadoc for Java, Doxygen for C and C++, and docstrings for
Python, made reference generation the normal way to document a library long
before docs-as-code had a name. Python's documentation tooling shows the two
main implementations side by side. Sphinx's `autodoc` imports the modules it
documents and reads their docstrings at build time, which is accurate but
executes any side effects of importing them. [MkDocs](mkdocs.md) with
`mkdocstrings` does the same job inside a Markdown site, with handlers for
several languages. For HTTP APIs the source of truth is usually an
[OpenAPI](openapi.md) description rather than code, and the same idea applies to
the spec.

**A generation pipeline has three parts, and the third is the one teams skip.**
The first collects symbols: modules, classes, functions and their signatures,
either by importing the code or by analyzing it statically. The second renders
them into pages, parsing a chosen docstring style into parameter tables. The
third resolves references, so that a link written in prose to a symbol is
checked against the collected symbols at build time. Without that third part,
the reference is correct but the links into it rot exactly as hand-written
anchors do, which is the gap the golden path demonstrates.

**Generated reference is one layer of a documentation set, not the whole of
it.** In [Diátaxis](diataxis.md) terms, it is reference: austere, structured
like the product, consulted rather than read. Daniele Procida's description of
the reference quadrant warns specifically against the belief that generated
reference is all the documentation a project needs. A reader who does not
already know which function to call gets nothing from a complete list of
functions. That knowledge comes from [tutorials](tutorial-design.md), [golden
paths](golden-paths.md) and [sample walkthroughs](sample-walkthroughs.md), which
no generator can write.

**The main alternative is hand-written reference, and it has one real
advantage.** A writer can order, group and explain a reference for readers,
where a generator mirrors the code's structure, which may reflect how the code
was built rather than how it is used. Many teams combine the two: generated
pages for completeness and accuracy, with hand-written overview pages that group
the important symbols and link into the generated detail. The combination works
only when the links are checked symbol references.

**Its limits are the limits of the source.** Generation is only as good as the
doc comments, and it fixes signatures, not behavior. A docstring that describes
old behavior is published faithfully. Generation also puts pressure on engineers
to write doc comments that satisfy the tool, a line per parameter restating its
name, rather than ones that help a reader. And building the reference requires
building, or at least loading, the code, which makes the docs build depend on
the product's dependencies.

**For a documentation team, generation changes where the work is.** Writers stop
transcribing signatures and start owning the docstring style, the review of doc
comments in code pull requests, the reference syntax that keeps links honest,
and the hand-written layer that makes the reference usable. It also moves part
of documentation quality into the engineering workflow, where [documentation
CI](documentation-ci.md) can enforce it on every change.

## How this applies to your role

You will maintain [reference documentation](reference-docs.md) that assumes no prior context,
alongside [tutorials](tutorial-design.md) and [sample walkthroughs](sample-walkthroughs.md). Reference is the layer where hand-authoring
fails first and worst: a corpus with two hundred functions cannot be
hand-maintained through a refactor, and the failure is silent.

It is also the layer readers trust most. A generated signature carries an
implicit promise of being authoritative, which means a stale one does more
damage than a stale paragraph of prose. Automating it is less about writer
effort than about where the corpus is allowed to lie.

## The golden path

Generate reference in two toolchains, then rename the function and find out
exactly what each one catches. About forty minutes.

**Step 1: a package worth documenting**

````bash
mkdir -p apiref/pkg apiref/docs && cd apiref
cat > pkg/widget.py <<'EOF'
"""Widget client."""


def retry(times: int = 5, backoff: float = 1.5) -> int:
    """Retry an operation.

    Args:
        times: How many attempts.
        backoff: Multiplier between attempts.

    Returns:
        The number of attempts made.
    """
    return times
EOF
touch pkg/__init__.py
````

Google-style docstring, type annotations, a default value. Everything a
generator needs.

**Step 2: generate it with mkdocstrings**

````bash
pip install --quiet mkdocs mkdocstrings mkdocstrings-python

cat > mkdocs.yml <<'EOF'
site_name: API
plugins:
  - mkdocstrings:
      handlers:
        python:
          paths: [.]
EOF

cat > docs/index.md <<'EOF'
# API

::: pkg.widget.retry
EOF

python3 -m mkdocs build --strict; echo "exit=$?"
````

The output contains the signature, pulled from the code:

```
retry(times: int = 5, backoff: float = 1.5) -> int:
```

plus the parameter descriptions and the return documentation, parsed out of the
docstring sections. The same package through
[Sphinx](sphinx.md) with `autodoc` and `napoleon` produces the equivalent:

```
retry(times: int = 5, backoff: float = 1.5) → int
```

Both read the real signature. Neither can publish a stale one.

**Step 3: rename the function and see what breaks**

```bash
sed -i 's/^def retry(/def attempt(/' pkg/widget.py
python3 -m mkdocs build --strict; echo "exit=$?"
```

```
ERROR - mkdocstrings: pkg.widget.retry could not be found
ERROR - Could not collect 'pkg.widget.retry'
exit=1
```

The directive fails hard. Sphinx behaves the same way. **The generation side is
safe in both:** point a generator at a symbol that no longer exists and the
build stops.

**Step 4: the half that is not safe**

Fix the directive to point at `attempt`, and leave behind an ordinary Markdown
link to the old anchor:

````bash
cat > docs/index.md <<'EOF'
# API

::: pkg.widget.attempt

See [retry](#pkgwidgetretry).
EOF
python3 -m mkdocs build --strict; echo "exit=$?"
````

```
INFO - Doc file 'index.md' contains a link '#pkgwidgetretry', but there is no
       such anchor on this page.
exit=0
```

Exit 0. The link is dead twice over, because the real anchor mkdocstrings emits
is `pkg.widget.retry` with the dots, and that symbol no longer exists anyway.
[MkDocs](mkdocs.md) logs `INFO` and publishes it, exactly as on the
[link checking](link-checking.md) page.

So generating the reference did not protect the references *into* it.

**Step 5: use the reference syntax, which is checked**

mkdocstrings ships `autorefs`, where `[text][symbol]` resolves against the
collected objects rather than against a heading slug:

````bash
cat > docs/index.md <<'EOF'
# API

::: pkg.widget.attempt

Autorefs style: [attempt][pkg.widget.attempt] and a dead one [gone][pkg.widget.retry].
EOF
python3 -m mkdocs build --strict; echo "exit=$?"
````

```
WARNING - mkdocs_autorefs: index.md: Could not find cross-reference target
          'pkg.widget.retry'
Aborted with 1 warnings in strict mode!
exit=1
```

Caught, and the good one resolved to `href="#pkg.widget.attempt"`. The dead
one was left as literal `[gone][pkg.widget.retry]` in the output, which is the
usual Markdown failure mode and the reason the warning matters.

**What you built.** A generated reference and two renames run against it.
Generation fixes signatures. Cross-references into the
reference are a separate problem with a separate fix, and the fix is to use the
symbol-reference syntax instead of hand-written anchors. Two different gates,
and most teams have only the first.

## Reference

### What generation fixes, and what it does not

| Drift | Fixed by generation |
|---|---|
| A parameter renamed | Yes |
| A type annotation changed | Yes |
| A default value changed | Yes |
| A function removed | Yes, the build fails |
| A link to a removed symbol | **No**, unless you use symbol references |
| Prose describing behavior | No |
| An example that no longer runs | No; see [sample validation](code-sample-validation.md) |
| Which functions deserve a tutorial | No |

### Toolchains

| Tool | Reads | Checks symbol references |
|---|---|---|
| Sphinx `autodoc` plus `napoleon` | Python docstrings, annotations | Yes, `py:func` and the domains, with `nitpicky = True` |
| `mkdocstrings` plus `mkdocstrings-python` | The same | Yes, `[text][symbol]` autorefs |
| `sphinx.ext.intersphinx` | Other projects' inventories | Yes, across projects |
| `typedoc` | TypeScript | Yes, within the project |
| `javadoc`, `doxygen` | Java, C++ | Within the project |
| OpenAPI generators | A spec, not code | See [OpenAPI](openapi.md) |

The practical upshot: you do not need Sphinx to get checked symbol references
for Python. You need a tool that collects symbols, and either of the first two
qualifies. What stays distinctively Sphinx is several language domains in one
corpus plus `intersphinx`.

### Docstring styles

| Style | Looks like | Needs |
|---|---|---|
| Google | `Args:` and `Returns:` sections | `napoleon`, or mkdocstrings default |
| NumPy | Underlined sections | `napoleon` |
| [reStructuredText](restructuredtext.md) | `:param x:` | Nothing extra in Sphinx |
| Plain prose | No structure | Nothing, and you get no parameter table |

Pick one and enforce it with a [linter](custom-linters.md). A corpus with three
styles renders inconsistently and the parameter tables silently stop appearing
on the pages that drifted.

### Where generated reference stops being enough

Generated reference tells a reader what a function's signature is. It does not
tell them which function to call, in what order, or why. That is what
[golden paths](golden-paths.md) and [tutorial design](tutorial-design.md) are for, and a
corpus that is only generated reference is the most common failure mode in
developer documentation: complete, accurate, and unusable by a newcomer.

Reference is necessary and it is the easy half.

## Building it for real

The golden path generates reference for one small Python package from one
repository, built in the same environment as the docs. Real reference spans
packages and languages, has public and private surfaces, ships in versions, and
depends on docstrings written by engineers who are not on the docs team. These
are the questions to answer, with the answer this guide would give.

**Where the build happens: does the docs build import the product?** Prefer
static analysis where the tool supports it, because it does not execute the code
and does not need the product's runtime dependencies. If the tool imports
modules, as Sphinx autodoc does, build in an environment created from the
product's lockfile and mock heavy optional dependencies, which autodoc supports
for exactly this purpose. Never let a docs build run import-time side effects
against real services.

**Docs in a separate repository: how does the reference stay in step with the
code?** Generate the reference in the product's CI, from the release tag, and
publish it as a build artifact that the docs site pulls in. Do not vendor a copy
of the code into the docs repository. The reference should change when the
product releases, not when someone remembers to sync it.

**Public surface: what gets documented?** Only the public API, defined
explicitly, through `__all__`, an export list or the language's visibility
rules, not by naming convention alone. Undocumented public symbols should fail
CI, and private symbols should not appear at all, because anything in the
reference becomes something users depend on.

**Docstring quality: who reviews the source of the reference?** The docs team
reviews doc comments in product pull requests that change the public surface,
through a code owners rule on the files that define it. Enforce the docstring
style with a linter, as the reference section recommends, and add [prose
linting](prose-linting.md) on docstrings for terminology. Reviewing generated
pages after the fact is too late.

**Versioning: how many versions of the reference do you publish?** One per
supported release, built from that release's tag and frozen afterward, with a
version switcher and a default of the latest stable. Mark symbols with the
version they were added and deprecated in, in the docstring, so readers on older
versions can tell. See [versioning](versioning.md).

**Cross-project links: how do you link to another library's reference?** Through
that project's published inventory, with intersphinx or the mkdocstrings
equivalent, so the links are checked like internal ones. Pin the inventory URL
to the version you depend on, and run the external inventory fetch in the build
where a network failure is visible, not silently skipped.

**Multiple languages: one site or several?** One site with one navigation, using
a toolchain per language and a common page template. Readers should not need to
know which generator produced a page. Where SDKs in several languages wrap one
HTTP API, generate them from the shared [OpenAPI](openapi.md) description so
their reference pages agree.

**Migrating from hand-written reference: how do you switch without losing
content?** Generate the new reference alongside the old, compare the two symbol
lists, and move any explanation that exists only in the hand-written pages into
docstrings or overview pages before switching. Redirect every old reference URL
to its generated equivalent, and run [link checking](link-checking.md) on the
result; see [content migration](content-migration.md).

## Explaining it to your team

**Lead with the split.** "Generating reference from source means the published
signature is the real one by construction, so a rename fails the build instead
of shipping. What it does not fix is the links *into* the reference: a
hand-written anchor to a renamed symbol is a dead link that MkDocs publishes.
So I use the symbol-reference syntax, which is resolved against the collected
objects."

**The follow-up is often whether you need Sphinx for this**, and the answer is
no for a Python-only corpus. `mkdocstrings` gives you generation and checked
`[text][symbol]` references on MkDocs. Sphinx wins when you have several
language domains or want `intersphinx` checking across projects.

**The tradeoff to name.** Generated reference is only as good as the
docstrings, and generation creates pressure to write docstrings for the tool
rather than for the reader. You end up with two hundred pages that are
technically complete and tell nobody how to accomplish anything. The mitigation
is to treat reference as the floor and spend the real effort on golden paths,
which is a staffing argument as much as a tooling one.

**One sharper point.** The anchor format is not what you would guess.
mkdocstrings emits `id="pkg.widget.retry"`, dots included, so hand-written
links to generated pages are usually wrong on the first attempt and usually
ship anyway, because MkDocs treats a dead anchor as `INFO`. That is the
specific, checkable reason to use the reference syntax rather than a preference
for it.

## Putting it into practice

**The work product.** A repository where reference is generated and where a renamed
symbol fails the build, plus the use of symbol references rather than anchors.

**Three things to do, in order:**

1. Run the golden path. Steps 3 and 4 together are the lesson: the directive
   fails, the link does not.
2. Grep your own docs for hand-written links into generated reference pages.
   Each one is an unchecked reference. If you find none, check whether
   anything links into the reference at all: a generated section nobody links
   to is a different problem with the same symptom.
3. Convert the five most important of those to `[text][symbol]` form and turn
   on `--strict`. Whatever fails was already broken.

**How to tell it is working.** `docpack` generates its
reference with `mkdocstrings` and runs `--doctest-modules` across the package,
so the docstrings that feed the reference are themselves executed. The
combination is the thing to point at: generation keeps the signature honest,
and [doctests](doctests.md) keep the examples in it honest, which are two different kinds of
lie.

## Further reading

Each source was opened and checked on 30 November 2026.

- [sphinx.ext.autodoc: Include documentation from
  docstrings](https://www.sphinx-doc.org/en/master/usage/extensions/autodoc.html),
  the Sphinx developers (undated, current release). The reference for the most
  widely used Python generator, including its warning that it imports the
  modules it documents and the setting for mocking missing dependencies.
- [mkdocstrings](https://mkdocstrings.github.io/), Timothée Mazzucotelli
  (undated). The generator used in the golden path, with its cross-reference
  syntax and support for other projects' inventories. The overview notes that
  the project is in maintenance mode, which is worth weighing before adopting
  it.
- [Reference](https://diataxis.fr/reference/), Daniele Procida, Diátaxis
  (undated). What reference documentation is for, why its structure should
  mirror the product, and why generated reference alone is not enough
  documentation.

## Related

- [OpenAPI and REST reference](openapi.md), the same idea for an HTTP surface
- [Sphinx](sphinx.md), one of the two toolchains compared here
- [Doctests](doctests.md), which verify the examples inside the docstrings
- [Golden paths](golden-paths.md), the half generated reference cannot provide
