---
title: reStructuredText
summary: The markup with directives and cross-references, and the line between docutils and Sphinx.
description: The markup with directives and cross-references, and the line between docutils and Sphinx.
diataxis: explanation
audience: developer
concept: restructuredtext
tags: [dac, supporting]
---

# reStructuredText

*The markup with directives and cross-references, and the line between docutils and Sphinx.*

`supporting` · difficulty 2 · 3h

> Maintaining docs written in reStructuredText, usually alongside a Sphinx build.

**Prerequisites:** [Markdown and its dialects](markdown.md)

**Leads to:** [Sphinx](sphinx.md)

## What it is

A plain-text markup language from the Python documentation world, older than
Markdown and considerably more capable. Its distinguishing features are
**directives**, which are block-level extensions, and **roles**, which are
inline ones, both of which take arguments and options. That extensibility is
what lets reStructuredText express a cross-reference to a Python function,
rather than a link to a URL you had to know.

The thing most people get wrong, including experienced writers, is where
reStructuredText ends and [Sphinx](sphinx.md) begins. The golden path draws the
line precisely.

## Overview

In the early 2000s, Python had no agreed way to mark up a docstring, so every
tool that tried to turn docstrings into documentation invented its own.
reStructuredText was the answer: a plain-text format that reads naturally in
source, parses without ambiguity and can be extended. It is the format Python's
own documentation grew up on, and it remains the default markup of
[Sphinx](sphinx.md).

**It is a deliberate revision of earlier formats.** The Docutils project
describes it as a reworking of StructuredText and Setext, two lightweight
markups that came before it. PEP 287, written by David Goodger in 2002, proposed
it as a standard for docstrings and PEPs. Its rationale named the failings of
the earlier formats: incomplete syntax, surprising results, buggy parsers and no
way to escape markup. reStructuredText fixed those and added an extension
mechanism.

**That extension mechanism is the heart of the language.** A directive is an
explicit block, written with two dots and a name, that takes arguments, options
and a body. A role is the inline equivalent, written as a name in colons before
backquoted text. Docutils ships a modest set of both, including admonitions,
images, includes and tables of contents. Any tool built on Docutils can register
more, and that is exactly what Sphinx does.

**The language and the tool are different things, and the golden path measures
the line.** Docutils is the reference implementation and turns a single file
into HTML, LaTeX or other formats. Sphinx builds a whole project on top of it
and adds the parts people think of as RST: cross-references between documents,
the `toctree` that defines the page tree, code highlighting options, version
annotations and domains that give Python, C++ and JavaScript symbols their own
namespaces. A file that uses those parts is a Sphinx file written in
reStructuredText.

**The payoff is checked structure.** A typed cross-reference names a symbol
rather than a URL, so the build knows when its target disappears. Substitutions
and includes give [single-sourcing](single-sourcing.md) without a plugin. Field
lists and directives carry metadata that tools can read. For [generated API
reference](api-reference-generation.md) in Python, this is why Sphinx and
reStructuredText have stayed the default for two decades.

**Against the alternatives, it is the capable, unfamiliar choice.**
[Markdown](markdown.md) is what contributors already know, but its extensions
differ per tool and it has no native directive model. AsciiDoc, covered on the
[Antora](antora.md) page, has similar power with a different syntax and a
smaller Python presence. MyST, a Markdown flavor from the Executable Book
Project, keeps Sphinx's roles and directives in Markdown syntax, which takes
away most of the reason to choose reStructuredText for new pages.

**Its limits are about people more than capability.** Inline markup has rules
about spacing and punctuation that surprise writers, indentation is significant,
and errors can be rendered into the page without failing the build, as step 3
shows. Editors, linters and AI tools handle it less well than Markdown. A new
contributor usually needs a primer before a first edit.

**For documentation work, the important skill is reading an existing corpus.**
You will rarely start a reStructuredText project, but Python, scientific and
infrastructure projects are full of them. Knowing which constructs are the
language and which are Sphinx tells you how hard a migration would be, what
would be lost, and whether adding MyST alongside the existing files is the
cheaper path. That judgment is worth more than fluency in the syntax.

## How this applies to your role

Documentation estates are often "Markdown/RST", and the reason is almost
always Sphinx projects. Simulation, robotics and
graphics tooling is largely Python and C++, and Python API documentation has
been Sphinx territory for twenty years.

You are unlikely to be asked to start a new reStructuredText project. You are
quite likely to inherit one, be asked whether to migrate it, and be asked what
would be lost. Answering that well requires knowing which of the features are
the language and which are the tool, because the migration cost is entirely in
the second category.

## The golden path

Run one file through docutils, then through Sphinx, and find out which half of
"RST" is actually reStructuredText. About twenty-five minutes.

**Step 1: a file using the vocabulary people associate with RST**

````bash
mkdir -p rst-demo && cd rst-demo
cat > sample.rst <<'EOF'
Title
=====

.. note::
   A directive with a body.

.. versionadded:: 2.4
   The ``retry`` parameter.

See :ref:`configuring` and :py:func:`widget.retry`.

.. _configuring:

Configuring
-----------

.. code-block:: python
   :emphasize-lines: 2

   client = Client()
   client.retry(times=5)
EOF
````

A note admonition, a version annotation, two cross-reference roles, an internal
label, and a highlighted code block. This is what people mean when they say a
page is written in RST.

**Step 2: ask docutils, which is the reStructuredText implementation**

```bash
python3 -m docutils --report=2 sample.rst > out.html 2> err.txt
echo "exit=$?"
grep -cE "ERROR|WARNING" err.txt
head -8 err.txt
```

```
exit=0
4
sample.rst:7: (ERROR/3) Unknown directive type "versionadded".
sample.rst:10: (ERROR/3) Unknown interpreted text role "ref".
sample.rst:10: (ERROR/3) Unknown interpreted text role "py:func".
sample.rst:17: (ERROR/3) Error in "code-block" directive:
```

Four of the six constructs fail. `.. note::` and the internal label are part
of the language. `versionadded`, `ref` and `py:func` are **Sphinx**, not RST,
and so is `code-block`'s `:emphasize-lines:` option: docutils has a
`code-block` directive, as an alias of `code`, and rejects the option rather
than the directive.

**Step 3: notice how docutils failed**

```bash
grep -o 'class="system-message[^"]*"' out.html | sort | uniq -c
grep -o 'Unknown directive type[^<]*' out.html | head -1
```

```
      4 class="system-message"
      4 class="system-message-title"
Unknown directive type &quot;versionadded&quot;.
```

Exit code 0, and the four errors are **rendered into the page** as
`system-message` blocks the reader can see. This is the same shape as the
[Markdown dialect](markdown.md) failure, with the volume turned up: instead of
quietly passing characters through, docutils publishes a visible error box. It
still does not fail the build.

**Step 4: ask Sphinx, with no extensions at all**

```bash
mkdir -p sx/src && cp sample.rst sx/src/index.rst
printf 'project = "demo"\nextensions = []\n' > sx/src/conf.py
sphinx-build -q -b html sx/src sx/out
echo "exit=$?"
grep -c "Unknown directive" sx/out/index.html
grep -c "versionadded" sx/out/index.html
```

```
exit=0
0
1
```

Everything resolves, with an empty `extensions` list. So all four constructs
come from Sphinx *core*, not from third-party extensions, which is the detail
that makes the boundary confusing: you do not opt into them, you get them by
using Sphinx at all.

**What you built.** The same file run through docutils and then Sphinx. "RST"
in common usage means reStructuredText plus
Sphinx's directive and role vocabulary. The language on its own is a structured
text format with admonitions and tables. Everything that makes it attractive
for API documentation is the tool.

## Reference

### Which half is which

| Construct | reStructuredText | Sphinx |
|---|---|---|
| Section headers, lists, tables | Yes | |
| `.. note::`, `.. warning::` | Yes | |
| `.. image::`, `.. include::` | Yes | |
| Substitutions, `|name|` | Yes | |
| `.. code-block::` with options | | Yes |
| `:ref:`, `:doc:` | | Yes |
| `:py:func:`, `:py:class:` and the domains | | Yes |
| `.. versionadded::`, `.. deprecated::` | | Yes |
| `.. toctree::` | | Yes |
| `.. automodule::`, `.. autofunction::` (autodoc) | | Yes, an extension |

The second column is the migration cost. A corpus using only the first column
converts to Markdown almost mechanically. A corpus using domains and `toctree`
does not convert at all without choosing replacements.

### What it has that Markdown does not

| Feature | Why it matters |
|---|---|
| Typed cross-references | `:py:func:\`widget.retry\`` resolves to the right symbol, and with `nitpicky` and `-W` fails the build if it moves |
| A directive model | Extensions are first-class, not per-tool syntax hacks |
| Domains | Separate namespaces for Python, C++, JavaScript symbols |
| A real specification | docutils is the reference implementation, not one dialect of many |
| Substitutions and includes | [Single-sourcing](single-sourcing.md) without a plugin |

The first row is the strongest argument for it and the one to cite. A
cross-reference to a symbol is checkable in a way that a Markdown link to a
generated anchor is not, which makes a large API corpus genuinely more
maintainable.

### What it costs

| Cost | Detail |
|---|---|
| Contributor friction | Directive syntax, indentation sensitivity, and inline markup rules that surprise people |
| Inline markup is fussy | Nested emphasis and adjacent punctuation need escapes |
| Smaller tooling ecosystem | Fewer editors, linters and preview tools than Markdown |
| Errors can be invisible to the build | As step 3 shows, docutils exits 0 and renders errors into the page |
| Onboarding | Most new contributors arrive knowing Markdown |

### If you have an RST corpus and want Markdown

| Option | Keeps | Loses |
|---|---|---|
| MyST in Sphinx | All directives, roles, domains, `toctree` | Nothing structural; contributors write Markdown |
| Convert with `pandoc` | Prose | Every Sphinx construct in the right column above |
| Rewrite into another generator | Nothing automatic | Cross-reference checking, domains |

MyST is almost always the right answer, and knowing that is worth more in a
migration discussion than an opinion about which syntax is nicer. It lets a Sphinx project
accept Markdown without giving up the capability that made Sphinx worth using,
so the migration question stops being all-or-nothing.

## Building it for real

The golden path runs one file through two tools. A real reStructuredText corpus
has hundreds of files, contributors who learned Markdown first, a build that
must not publish errors and, usually, a debate about migrating. These are the
questions a team has to answer, with the answer this guide would give.

**Build strictness: what should fail CI?** Every warning. Build with Sphinx's
warnings-as-errors flag and nitpicky mode, and fix the backlog once rather than
allowing a baseline. Add a check that the built HTML contains no
`system-message` blocks, because that is the failure the golden path shows
docutils publishing silently. Put both in [documentation
CI](documentation-ci.md).

**New content: Markdown or reStructuredText?** For a Sphinx project, let
contributors write new pages in MyST Markdown and keep existing reStructuredText
as it is. Both feed the same build, cross-references and domains. Do not mix
formats within one page, and say in the [style guide](style-guide.md) which
format a new page uses.

**Migration: when should you convert the corpus?** Rarely, and never wholesale
through a generic converter. If the motivation is contributor friction, MyST
answers it without conversion. If the motivation is leaving Sphinx, classify
every directive and role first, as the reference table does, and plan a
replacement for each before converting anything; treat it as a [content
migration](content-migration.md).

**Contributors: how do you lower the friction?** Give them a short page of the
constructs your project uses, with copyable examples, and editor support for
live preview. Lint in CI so mistakes surface as a line number rather than a
broken page. Most friction comes from a few rules, such as inline markup needing
surrounding whitespace, so name them.

**Cross-references: how do you keep them healthy?** Use labels and typed roles
for every internal reference, never hand-written URLs to your own pages. With
nitpicky mode on, a moved symbol fails the build. For external links, run a
scheduled [link check](link-checking.md), because Sphinx's own link checker is
slow enough that it rarely belongs on every pull request.

**Docstrings: who owns the API reference?** The engineers who write the code,
with a docs reviewer on changes to public APIs. Agree on one docstring style,
document it, and lint it. Treat the generated pages as the product of code
review, not as something writers polish after the fact; see [generated API
reference](api-reference-generation.md).

**Machine readers: what do search and AI tools get?** The built HTML or a text
build, not the source. Raw reStructuredText contains directives, roles and
substitutions that a [chunking](chunking.md) pipeline will not resolve. Sphinx
can produce plain text output, which is a cleaner input for a [RAG](rag.md)
index than scraped HTML.

**Tooling versions: what changes break the build?** Docutils and Sphinx upgrades
both can, along with theme and extension updates. Pin all of them in a lock file
and upgrade on a branch with a [preview deployment](preview-deployments.md).
Read the Sphinx changelog for deprecations before a major upgrade, because
warnings-as-errors turns each one into a failure.

## Explaining it to your team

**Lead with the boundary.** "Most of what people call RST is Sphinx. The
language gives you admonitions, tables and substitutions; `ref`, the Python
domain, `toctree` and most `code-block` options all come from Sphinx core. That matters because
the migration cost of an RST corpus is entirely in the Sphinx half."

**The follow-up is whether you would migrate**, and the strong answer is MyST
rather than a conversion. It lets contributors write Markdown inside a Sphinx
project, keeping typed cross-references and domains, which is the capability
nobody wants to lose and most conversions throw away.

**The tradeoff to name.** Typed cross-references are the real feature, and
they are worth friction on an API corpus of any size, because a reference to a
symbol that moved becomes a build failure, with `nitpicky` and `-W`, instead of
a dead link. They are not
worth it for a dozen conceptual pages, where the directive syntax is pure cost
and Markdown is the right answer.

**One sharper point.** docutils exits zero and renders its errors into the
published page. So an RST project without `-W` or an equivalent has probably
shipped visible error boxes at some point, and checking for `system-message` in
built output is a two-minute audit that tends to find something.

## Putting it into practice

**The work product.** Less about a repository than about being able to answer the
migration question concretely, with the two-column table above.

**Three things to do, in order:**

1. Run the golden path. The docutils-versus-Sphinx comparison is the part
   nobody has actually executed.
2. Grep any built RST site you can reach for `system-message`. Published errors
   are more common than you would expect.
3. Take ten pages of an RST corpus and classify every directive and role into
   language or tool. That classification *is* the migration estimate.

**How to tell it is working.** Neither of this guide's
repositories uses reStructuredText, and the [demonstrated](../demonstrated.md)
page counts it among the concepts declined, because adopting it here would be
for show. What travels instead is the boundary
itself: knowing that `:ref:` and `versionadded` are Sphinx rather than
reStructuredText is a small thing that saves a migration from a wrong estimate.

## Further reading

Each source was opened and checked on 30 November 2026.

- [PEP 287: reStructuredText Docstring
  Format](https://peps.python.org/pep-0287/), David Goodger, Python Enhancement
  Proposals, 2002. The proposal that made reStructuredText a Python standard.
  Read the rationale for why earlier plain-text formats were not good enough.
- [Markup Syntax and Parser Component of
  Docutils](https://docutils.sourceforge.io/rst.html), Docutils project, 2025.
  The home page for reStructuredText within Docutils, the reference
  implementation, with links to the primer, quick reference and cheat sheet.
- [reStructuredText
  Primer](https://www.sphinx-doc.org/en/master/usage/restructuredtext/basics.html),
  Sphinx developers, Sphinx 9.3 documentation, undated. The language as Sphinx
  teaches it, with notes on where Sphinx changes or extends Docutils behavior.
- [Overview](https://myst-parser.readthedocs.io/en/latest/), MyST Parser
  documentation, Executable Book Project, version 5.2, 2026. The Markdown flavor
  that brings Sphinx roles and directives to Markdown, and the usual alternative
  to converting a corpus.

## Related

- [Sphinx](sphinx.md), the tool that supplies most of what people call RST
- [Markdown and its dialects](markdown.md), the comparison everyone wants
- [Generated API reference](api-reference-generation.md), what the Python domain is for
- [Single-sourcing](single-sourcing.md), which RST substitutions and includes do natively
