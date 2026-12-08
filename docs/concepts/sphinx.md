---
title: Sphinx
summary: The generator whose build fails when a symbol moves, and what that costs.
description: The generator whose build fails when a symbol moves, and what that costs.
diataxis: how-to
audience: developer
concept: sphinx
tags: [dac, core]
---

# Sphinx

*The generator whose build fails when a symbol moves, and what that costs.*

`core` · difficulty 3 · 6h

> Building and maintaining documentation with Sphinx, especially for Python projects.

**Prerequisites:** [Choosing a static site generator](static-site-generators.md), [reStructuredText](restructuredtext.md)

## What it is

A documentation generator built around an intermediate representation called
the **doctree**, which is what makes its distinguishing feature possible:
typed cross-references that resolve against a symbol table. A reference to
`pkg.widget.retry` is not a link to a URL you hoped would exist. It is a
reference to a function, and if that function is renamed, **the documentation
build fails**.

It is the strictest of the generators and the hardest to adopt, and those are
the same fact.

## Overview

Sphinx solves the problem of documentation that has to stay true to a codebase.
Most generators treat a page as text with links in it, and a link is just a URL
that may or may not still exist. Sphinx treats a page as a structured document
whose references point at named objects: a function, a class, a configuration
option, a label. When the object disappears or changes name, the reference
cannot resolve, and a strict build fails. That turns a whole class of drift from
a reader's problem into a build error.

**It came out of the Python project.** The Python documentation's own "About"
page describes Sphinx as a generator originally created for Python and now
maintained as an independent project, and Python's docs are still built with it.
It builds on Docutils, the Python library that defines
[reStructuredText](restructuredtext.md), and adds what a multi-page technical
manual needs: a table-of-contents tree across files, cross-references between
them, indexes, and output to HTML, LaTeX for PDF, ePub and other formats from
the same source. Its users now include the Linux kernel and Project Jupyter as
well as most of the Python ecosystem.

**The architecture explains both its strength and its learning curve.** Sphinx
reads every source file into a doctree, collects every label and documented
object into an environment, then resolves references and writes output. Domains
give each language its own namespace of object types, so a Python function and a
C++ class are checked against different symbol tables. Directives and roles are
the extension points: `autodoc` pulls signatures and docstrings from code,
[doctests](doctests.md) run examples, and `intersphinx` resolves references to
other projects through the inventory file each Sphinx build publishes. All of
this is configured in `conf.py`, which is a Python program rather than a data
file.

**Authors no longer have to write reStructuredText.** The MyST parser lets pages
be written in a [Markdown](markdown.md) dialect that keeps Sphinx's roles and
directives, so a team can get typed cross-references without asking every
contributor to learn a second markup language. The golden path below uses it.
reStructuredText remains the native format and the one most existing Sphinx
projects, and most of its documentation, assume.

**Compared with the alternatives, Sphinx trades ease for guarantees.**
[MkDocs](mkdocs.md) with Material produces an attractive site faster, and
`mkdocstrings` gives it checked Python API references, but its build verifies
much less by default. [Docusaurus](docusaurus.md) and other JavaScript [static
site generators](static-site-generators.md) suit interactive, component-heavy
sites and have no notion of a symbol. Doxygen covers C and C++ reference well
and narrative documentation poorly, which is why many C++ projects pair it with
Sphinx through a bridge extension. Where the deliverable is reference
documentation for a library, especially across languages or projects, Sphinx's
checks are hard to match.

**Its limits are cost and polish.** The first page takes longer to produce than
in any other common generator. Error messages use Docutils vocabulary. Theme
choice is narrower and customization is more involved. Strictness has a price
too: `nitpicky` mode warns about every reference it cannot resolve, including
third-party types, and an existing project needs a session of `nitpick_ignore`
entries before the build is clean.

**For documentation work, Sphinx is the clearest example of a build as a
correctness gate.** Its value is not the HTML it produces. It is that renaming a
function, deleting a section or moving a page breaks the build at the moment of
the change, in the pull request that made it, which is the promise of
[docs-as-code](docs-as-code.md) made concrete. Even teams that choose another
generator benefit from knowing what Sphinx checks, because those are the gates
they will have to build themselves.

## How this applies to your role

Documentation for Python and C++ tooling, such as simulation and graphics
platforms, is Sphinx territory and has been for twenty years, because
Sphinx is the only common generator that treats API symbols as first-class
objects with their own namespaces.

The thing worth knowing is what it buys. Anyone can describe
Sphinx as "the Python one with RST". The useful answer is that its build is a
correctness gate on the relationship between documentation and code. The honest
version adds that `mkdocstrings` achieves the same gate for Python on [MkDocs](mkdocs.md),
and that what stays distinctively Sphinx is multi-language domains and
cross-project checking through `intersphinx`.

## The golden path

Generate [reference documentation](reference-docs.md) from real source, then rename the function and
watch the build fail. About forty minutes.

Committed as `drills/sphinx_autodoc.py`, which runs both states in one go. It
needs `sphinx` and `myst-parser`, neither of which this guide depends on, so it
is not in the test suite's default run; the page states what it prints and the
drill is how you check that.

One thing changed when it was committed. The signature line below arrives as
`&#x2192;` rather than as a real arrow, because the extraction script strips
tags and leaves entities alone. This page used to show the arrow. That is a
trivial defect with a non-trivial consequence: a reader who follows the steps
sees output that does not match what they were promised, and has no way to tell
whether the difference matters.

**Step 1: a package and a Sphinx project**

````bash
mkdir -p sx-demo/src sx-demo/pkg && cd sx-demo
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


class Client:
    """A client."""

    def connect(self, url: str) -> bool:
        """Open a connection."""
        return True
EOF

cat > src/conf.py <<'EOF'
import os
import sys

sys.path.insert(0, os.path.abspath(".."))
project = "W"
extensions = ["sphinx.ext.autodoc", "sphinx.ext.napoleon", "myst_parser"]
nitpicky = True
EOF
````

Three extensions and `nitpicky = True`. `autodoc` reads the source,
`napoleon` understands Google-style docstrings, `myst_parser` lets the pages be
Markdown, and `nitpicky` turns every unresolved reference into a warning.

**Step 2: a page that pulls the reference out of the code**

````bash
cat > src/index.md <<'EOF'
# API

```{eval-rst}
.. automodule:: pkg.widget
   :members:
```

See {py:func}`pkg.widget.retry` and {py:class}`pkg.widget.Client`.
EOF

sphinx-build -q -W -b html src out
echo "exit=$?"
````

```
exit=0
```

Check what it produced:

```bash
python3 - <<'PY'
import re
from pathlib import Path
html = Path("out/index.html").read_text()
plain = re.sub("<[^>]+>", "", html)
print(re.search(r"retry.{0,70}", plain).group(0))
for s in ("backoff", "Multiplier", "connect", "Parameters", "Returns"):
    print(f"  {s:12} {s in html}")
PY
```

```
retry(times: int = 5, backoff: float = 1.5) &#x2192; int¶
  backoff      True
  Multiplier   True
  connect      True
  Parameters   True
  Returns      True
```

The full typed signature, the parameter descriptions, and the return
documentation, all pulled from the source. Nothing about the signature was
written by hand, so nothing about it can be out of date.

**Step 3: the demonstration**

Rename the function in the code and leave the documentation untouched, which is
precisely what happens in a real refactor:

```bash
sed -i 's/^def retry(/def attempt(/' pkg/widget.py
sphinx-build -q -W -b html src out2
echo "exit=$?"
```

```
WARNING: py:func reference target not found: pkg.widget.retry [ref.func]
exit=1
```

**The documentation build failed because a function was renamed in the code.**
An ordinary Markdown link cannot do this. `[retry](api.md#retry)` resolves
against a heading slug, so after the rename the heading is `attempt`, the
anchor dies, and [MkDocs ships it](link-checking.md) even in strict mode.

**But Sphinx is not alone in this, and it would be wrong to say so.** MkDocs
with `mkdocstrings` has its own cross-reference syntax, `[text][symbol]`, and
those *are* resolved against the collected objects: a reference to a renamed
symbol produces `Could not find cross-reference target`, which `--strict` turns
into a failed build. The comparison is drawn properly on
[generated API reference](api-reference-generation.md).

What remains genuinely Sphinx's is the breadth: multiple language domains in
one corpus, and `intersphinx` extending the same checking across project
boundaries. The rename demonstration is worth forty minutes either way, because
it is the mechanism both approaches depend on.

**Step 4: what the strictness costs, measured**

`drills/generator_build.py` builds an identical corpus under both generators,
bare, across three sizes:

```
  pages   mkdocs   sphinx cold   sphinx warm   warm vs mkdocs
    121     0.50          1.57          0.59   mkdocs 1.2x faster
    240     0.91          2.36          0.58   sphinx 1.6x faster
    480     1.94          4.10          0.65   sphinx 3.0x faster
```

One machine, one run; the shape is the claim and not the seconds.

The doctree that makes step 3 possible is also what makes incremental rebuilds
possible, so **MkDocs rebuilds everything every time and Sphinx rebuilds what
changed.** MkDocs' time therefore scales with the corpus and Sphinx's warm
build is nearly flat, and the two cross just above a hundred and twenty pages.

This page used to quote a single row of that table, 0.58 against 3.52 seconds,
and conclude "six times slower cold". The direction survives and the magnitude
does not: cold Sphinx measures two to three times MkDocs in steady state here,
and the 3.52 was most likely a first-ever build paying for imports that were
not yet in the filesystem cache. [CI](documentation-ci.md) pays that first number on every run and a
laptop pays it once, which is a distinction a single figure cannot carry.

The authoring loop, which is what the cost actually feels like:

```
  one page edited in 121: mkdocs 0.53s, sphinx 0.59s  (mkdocs 1.1x faster)
  one page edited in 480: mkdocs 1.78s, sphinx 0.70s  (sphinx 2.5x faster)
```

So "often the faster of the two in day-to-day authoring" was right, and only
past a certain size. Below it MkDocs still wins, because rebuilding a hundred
trivial pages costs less than Sphinx's fixed startup.

**What you built.** Reference documentation that cannot drift from its
signatures, and a build that fails when code and docs disagree.

## Reference

### What `-W` plus `nitpicky` catches

| Defect | Caught |
|---|---|
| Link to a missing page | Yes |
| Link to a missing heading anchor | Yes |
| Page in no `toctree` | Yes, `toc.not_included` |
| Reference to a renamed symbol | Yes, `ref.func` |
| Duplicate label | Yes |
| A type annotation that does not resolve | Yes, and this is the noisy one |

The last row is why `nitpicky` is divisive. It flags every unresolvable type,
including standard-library and third-party types Sphinx cannot find, so
adopting it on an existing project means a session with `nitpick_ignore`.
Worth it, but do not turn it on an hour before a release.

### The extensions that matter

| Extension | Does |
|---|---|
| `sphinx.ext.autodoc` | Pull docstrings and signatures from source |
| `sphinx.ext.napoleon` | Understand Google and NumPy docstring styles |
| `sphinx.ext.intersphinx` | Cross-reference *other* projects' symbols |
| `sphinx.ext.viewcode` | Link reference entries to highlighted source |
| `myst_parser` | Author pages in Markdown |
| `sphinx.ext.doctest` | Run the examples in your docs; see [doctests](doctests.md) |
| `sphinx-autobuild` | Live reload while authoring |

`intersphinx` deserves attention. It lets a reference to `str` or to another
library's class resolve to that project's documentation, which means
cross-project references are also checked. mkdocstrings can read the same
inventories, so the Markdown world has a partial equivalent; Sphinx does it for
every domain.

### Domains, which is the concept under the feature

A domain is a namespace of object types and roles. `py:func`, `cpp:class`,
`js:method` are all domain-qualified, so Sphinx can tell a Python `Client` from
a C++ `Client` and check each against the right symbol table. On a codebase
with multiple languages, this is the feature that makes a single documentation
set coherent.

### What it costs

| Cost | Detail |
|---|---|
| `conf.py` is a Python program | Powerful, and a configuration file that can have bugs |
| Learning curve | Directives, roles and `toctree` before the first page |
| Error vocabulary | Messages are in docutils and Sphinx terms, not plain English |
| Theme work is harder | Fewer good themes, and customising them is more involved |
| Cold builds are slower | Measured above; mitigated by incremental rebuilds |
| `nitpicky` adoption | A real session of `nitpick_ignore` on any existing project |

### Should a new project use it

| Yes | No |
|---|---|
| The deliverable includes API reference for a library | The corpus is conceptual and narrative |
| The code is Python, C++ or multi-language | The site needs interactive components |
| Symbols are renamed often enough to hurt | The team has no Python experience |
| You need cross-project references | You need a site this afternoon |

## Building it for real

The golden path documents one small package, in one language, with a clean build
and no history. A real Sphinx project has a large API, warnings that accumulated
before anyone enforced them, several output formats, versions to publish and
contributors who have never seen reStructuredText. These are the questions a
team running Sphinx for real has to answer, with the answer this guide would
give.

**Strictness: how do you turn on `-W` and `nitpicky` for an existing project?**
In stages. Build once with `--keep-going` to see every warning, fix the real
ones, and put the rest in `nitpick_ignore` or `nitpick_ignore_regex` with a
comment saying why. Then turn on `-W` in [CI](documentation-ci.md) so the count
can only fall. Avoid broad `suppress_warnings` entries; they hide new problems
along with the old ones.

**Authoring format: MyST or reStructuredText?** MyST for new narrative pages
when contributors already write Markdown, and reStructuredText where the project
already uses it or where docstrings must render in `autodoc`. Do not convert a
working reStructuredText corpus just to switch; mixed projects build fine, and a
conversion risks breaking references for no reader benefit.

**Docstrings: who owns the reference content?** The engineers who own the code,
with a docstring style enforced by a linter in the code's own CI. Writers own
the narrative pages, the docstring style guide and the review of public API
docstrings. `autodoc` only publishes what is in the source, so a weak docstring
is a code review problem; see [generated API
reference](api-reference-generation.md).

**Imports: how does `autodoc` get at the code in CI?** Install the package into
the docs build environment instead of editing `sys.path`, and pin the
documentation dependencies separately from runtime ones. Use
`autodoc_mock_imports` for heavy optional dependencies, such as GPU libraries,
that the docs build cannot install, and check that mocked modules are not hiding
real import errors.

**Cross-project references: how many `intersphinx` mappings should you keep?**
Only the projects you actually reference, pinned to the version you document
against where the project publishes versioned inventories. Inventory fetches are
network calls that can fail or slow a build, so cache them in CI and decide
whether an unreachable inventory should fail the build or only warn.

**Build time: what do you do when builds get slow?** Use incremental builds
locally with `sphinx-autobuild`, and parallel reading with `-j auto` in CI where
your extensions declare themselves parallel safe. Cache the environment pickle
between CI runs for pull request builds, and keep a full clean build for
publishing so a stale cache never ships.

**Outputs and hosting: where does the PDF come from, and who publishes?** Build
HTML on every pull request and other formats only where readers need them,
because the LaTeX toolchain is large and fails in its own ways. Hosting on Read
the Docs gives versioned builds and pull request previews with little setup;
self-hosting needs [preview deployments](preview-deployments.md) and
[versioning](versioning.md) built by hand.

**Ownership: who owns `conf.py`?** One named maintainer, because `conf.py` is
code. Keep logic in it small, move anything complex into a local extension
module with tests, and upgrade Sphinx and its extensions in a dedicated pull
request that builds the full site with warnings as errors.

## Explaining it to your team

**Lead with the rename.** "Sphinx's build fails when a function referenced in
the docs is renamed in the code, because references are typed and resolve
against a symbol table rather than a URL. MkDocs with mkdocstrings can do the
same for Python; Sphinx does it across several languages in one build. On an API
corpus it is the difference between documentation that drifts and documentation
that cannot."

**The follow-up is whether that means RST**, and the answer is no: `myst_parser`
lets contributors write Markdown while keeping domains, `toctree` and typed
references. Knowing that is what separates a current answer from a 2015 one.

**The tradeoff to name.** The doctree buys correctness and costs
approachability. `conf.py` is a Python program that can have bugs, errors are
reported in docutils vocabulary, and `nitpicky` on an existing project produces
a wall of unresolvable standard-library types before it produces value. Sphinx
is the right answer for a library and the wrong answer for a dozen conceptual
pages.

**One sharper point.** `intersphinx` is the underrated piece. It extends
reference checking across project boundaries, so a link to another library's
class is verified rather than hoped for. In an ecosystem of related packages,
that turns a set of separate documentation sites into something closer to one
correct corpus, and almost nobody mentions it.

## Putting it into practice

**The work product.** A Sphinx project with `-W` in CI, `autodoc` generating
reference from source, and ideally `nitpicky` on.

**Three things to do, in order:**

1. Run the golden path. Step 3 is the whole point, and seeing your own build
   fail on a rename is more persuasive than any description of it.
2. Turn on `nitpicky` in a project you have and count the warnings. That count
   is the honest size of its reference debt.
3. Add `intersphinx` pointing at the Python standard library and see how many
   previously unresolved types start resolving.

**How to tell it is working.** Neither of this guide's
repositories is *built* with Sphinx, which the
[demonstrated](../demonstrated.md) page records, and that is a real gap for anyone
working on a Sphinx-shaped documentation estate. Running it in a drill
is not the same as owning a Sphinx corpus: nothing here involves a large
`conf.py`, a custom extension, a theme fork, or `intersphinx` across teams,
which is where the actual work is.

What is committed is the mechanism. `drills/sphinx_autodoc.py` renames a
function and the build fails with `py:func reference target not found` and exit
1, against the same defect MkDocs publishes, and
`drills/generator_build.py` measures what the doctree behind that costs and
what it buys back incrementally. Both corrected this page: one fixed a quoted
output line, the other replaced a six-times claim with a comparison that
inverts.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Sphinx documentation](https://www.sphinx-doc.org/en/master/), the Sphinx
  developers. The official site: tutorial, usage guide, extension reference and
  changelog. The tutorial is the right first hour; the usage guide is where you
  live afterward.
- [Configuration](https://www.sphinx-doc.org/en/master/usage/configuration.html),
  the Sphinx developers. Every `conf.py` setting, including `nitpicky`,
  `nitpick_ignore` and `suppress_warnings`, with the warning codes you need to
  adopt strict mode gradually.
- [sphinx.ext.intersphinx: Link to other projects'
  documentation](https://www.sphinx-doc.org/en/master/usage/extensions/intersphinx.html),
  the Sphinx developers. How inventories map object names to URLs, and how to
  configure the mappings that make cross-project references checkable.
- [MyST Parser overview](https://myst-parser.readthedocs.io/en/latest/),
  Executable Book Project. The Markdown route into Sphinx, with roles and
  directives intact.
- [Read the Docs documentation](https://docs.readthedocs.com/platform/stable/),
  Read the Docs, Inc. A widely used hosting platform for Sphinx projects,
  covering builds on push, multiple versions and pull request previews.

## Related

- [reStructuredText](restructuredtext.md), and which half of it is really Sphinx
- [Generated API reference](api-reference-generation.md), what autodoc is an instance of
- [Choosing a static site generator](static-site-generators.md), the comparison
- [Doctests](doctests.md), which `sphinx.ext.doctest` runs for you
