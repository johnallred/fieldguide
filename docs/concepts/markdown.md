---
title: Markdown and its dialects
summary: Markdown is a family, not a format, and unsupported syntax ships to the reader as literal text.
description: Markdown is a family, not a format, and unsupported syntax ships to the reader as literal text.
diataxis: explanation
audience: developer
concept: markdown
tags: [dac, core]
---

# Markdown and its dialects

*Markdown is a family, not a format, and unsupported syntax ships to the reader as literal text.*

`core` · difficulty 1 · 2h

> Writing in Markdown every day, and knowing which dialect your build pipeline actually speaks.

**Prerequisites:** [Docs-as-code](docs-as-code.md)

**Leads to:** [Choosing a static site generator](static-site-generators.md), [MDX](mdx.md), [reStructuredText](restructuredtext.md)

## What it is

A family of plain-text markup dialects that mostly agree about headings,
emphasis and lists, and disagree about almost everything else. "Markdown" names
the family. What your build actually accepts is decided by the specific parser
your [static site generator](static-site-generators.md) uses and the set of
extensions you enabled.
Which constructs your team uses, out of everything the parser allows, is a [style guide](style-guide.md) decision.

The practical consequence, and the reason this page exists at difficulty 1, is
the failure mode. A parser that does not understand a construct does not raise
an error. It passes the characters through, so the reader gets `~~struck~~`
with the tildes attached.

## Overview

Markdown solves a narrow problem very well: it lets a person write structured
text that reads naturally as plain text and still converts cleanly to HTML.
Before it, the choices for web writing were raw HTML, which buries the words in
tags, or a wiki syntax tied to one product. Markdown's conventions came from how
people already formatted email, with asterisks for emphasis and hyphens for
lists, so most writers can read a Markdown file the first time they see one.

**It began as one person's syntax, not a standard.** John Gruber released
Markdown 1.0.1 in December 2004, with a Perl script and a prose description of
the syntax, crediting Aaron Swartz for feedback on the design. His stated goal
was readability: a Markdown document should be publishable as it stands, without
looking marked up. That goal is why Markdown spread, and the prose description
is why it fragmented. The description left many cases open, the reference script
had bugs, and every new implementation filled the gaps its own way.

**CommonMark is the attempt to fix the base layer.** John MacFarlane's
CommonMark specification, now at version 0.31.2 from January 2024, opens by
listing the questions Gruber's description never answered, such as how far a
sublist must be indented and whether a heading needs a blank line before it. It
answers them precisely, with worked examples that double as a test suite. Many
parsers now aim to conform to it. What CommonMark deliberately leaves out is
everything beyond the core, such as tables, footnotes and admonitions, and that
is where the dialects live.

**The dialects are CommonMark plus a chosen set of extensions.** GitHub Flavored
Markdown is the most widely met: its specification calls it a strict superset of
CommonMark and adds tables, task lists, strikethrough, extended autolinks and a
filter on some raw HTML. Python-Markdown, used by [MkDocs](mkdocs.md), predates
CommonMark and has its own extension ecosystem. MyST, used with
[Sphinx](sphinx.md), builds on CommonMark and adds the roles and directives that
made [reStructuredText](restructuredtext.md) powerful. [MDX](mdx.md) mixes
Markdown with JSX components. Each is a reasonable choice, and content written
for one rarely renders correctly in another.

**The defining weakness is that Markdown has no errors.** A construct the parser
does not recognize is passed through as text, so a reader sees literal tildes,
brackets or colons and the build stays green. CommonMark's own introduction
makes the point that users often do not notice a rendering difference until
later. That is the failure this page is built around, and the reason the dialect
you use has to be a decision written into configuration and checked in CI, not
an assumption.

**Compared with the alternatives, Markdown trades power for reach.**
[reStructuredText](restructuredtext.md) and AsciiDoc have one specification
each, real directives, cross-references that are checked at build time and
include mechanisms, but fewer people can write them without looking things up.
DITA and other XML formats offer structured reuse and validation that Markdown
cannot match, at the cost of specialist tooling. Markdown wins wherever the
contributors are engineers and the content is mostly prose, code blocks and
links, which describes most developer documentation.

**For documentation work, Markdown is also a data format now.** The same files
feed the site, the [search index](findability.md), [AI retrieval pipelines](rag.md) and
[llms.txt](llms-txt.md) exports. Plain, standard constructs survive all of those
consumers. Tool-specific extensions and raw HTML often survive only the one
renderer they were written for. Choosing a small, deliberate extension set is
therefore a decision about portability, [single-sourcing](single-sourcing.md)
and machine readability, not just about what renders on the site.

## How this applies to your role

You will meet it alongside MDX in one repository and alongside RST in the next,
which tells you the useful skill is not "can you write Markdown" but "do you
understand that these are different dialects with different capabilities."

Nobody needs help writing a heading. What matters on a real
corpus is knowing which constructs are safe to use, where the extension
configuration lives, and that a dialect mismatch is silent. On a corpus with
multiple contributors, somebody will write GitHub-flavored syntax because
GitHub rendered it in the pull request description, and your site will publish
the raw characters.

## The golden path

Run one source file through five implementations and watch them disagree. About
twenty minutes.

**Step 1: a file using five commonly assumed features**

````bash
mkdir -p md-demo && cd md-demo
cat > sample.md <<'EOF'
# Title

A table:

| a | b |
|---|---|
| 1 | 2 |

Term
: A definition.

~~struck~~ and a footnote[^1].

[^1]: The note.

- [ ] a task
EOF
````

Tables, definition lists, strikethrough, footnotes, task lists. All five feel
like "Markdown".

**Step 2: ask five parsers**

```python
import markdown
import mistune
from markdown_it import MarkdownIt

src = open("sample.md").read()

feats = {
    "table":    lambda h: "<table" in h,
    "deflist":  lambda h: "<dl" in h,
    "strike":   lambda h: "<del" in h or "<s>" in h,
    "footnote": lambda h: "[^1]" not in h and ('href="#fn' in h or "<sup" in h),
    "taskbox":  lambda h: 'type="checkbox"' in h,
}
impls = {
    "python-markdown core":   markdown.markdown(src),
    "python-markdown +ext":   markdown.markdown(
        src, extensions=["tables", "def_list", "footnotes"]),
    "mistune":                mistune.html(src),
    "markdown-it commonmark": MarkdownIt("commonmark").render(src),
    "markdown-it gfm-like":   MarkdownIt("gfm-like", {"linkify": False}).render(src),
}
print(f"{'implementation':26}" + "".join(f"{n:10}" for n in feats))
for label, html in impls.items():
    print(f"{label:26}" + "".join(
        f"{('yes' if fn(html) else '-'):10}" for fn in feats.values()))
```

```
implementation            table     deflist   strike    footnote  taskbox
python-markdown core      -         -         -         -         -
python-markdown +ext      yes       yes       -         yes       -
mistune                   yes       -         yes       yes       -
markdown-it commonmark    -         -         -         -         -
markdown-it gfm-like      yes       -         yes       -         -
```

**Four different answers from five implementations of one source file.** The
two that agree, python-markdown core and markdown-it in CommonMark mode, agree
by supporting nothing. CommonMark, the actual standard, supports none of the five features,
because every one of them is an extension. And task lists render nowhere by
default, including in the GitHub-flavored configuration.

**Step 3: see what the failure looks like**

```python
for label, html in impls.items():
    print(f"{label:26} literal '[^1]' in output: {'[^1]' in html}")
```

```
python-markdown core       True
python-markdown +ext       False
mistune                    False
markdown-it commonmark     True
markdown-it gfm-like       True
```

Three of the five publish `[^1]` to the reader. Not an error, not a warning.
The characters are simply passed through, because to a parser without the
extension they are just text.

This is the whole argument for treating dialect as a configuration you know
rather than a detail you inherit.

**Step 4: ask what your own site accepts**

Run the same source through the exact extension list in your `mkdocs.yml`. For
this guide, the answer is:

```
table                yes
deflist              yes
footnote converted   yes
strike               -
taskbox              -
```

Then look at what the unsupported half becomes:

```html
<p>~~struck~~ and a footnote<sup id="fnref:1">...</sup>.</p>
<li>[ ] a task</li>
```

Two constructs that any contributor might reasonably type, shipping as
literal characters.

**Step 5: make it a gate**

The source alone cannot tell you this, so compare source against built HTML,
exactly as [the fence gate](doc-test-harness.md) does. A construct used in
prose whose markers survive into the output did not render:

```python
CONSTRUCTS = {
    "strikethrough": (re.compile(r"~~[^~\n]+~~"), re.compile(r"~~[^~\n]+~~")),
    "task list": (re.compile(r"^\s*[-*]\s+\[[ xX]\]\s"),
                  re.compile(r"<li[^>]*>\s*\[[ xX]\]\s")),
}
```

Both halves have to agree: the construct in the source *and* its litter in the
HTML. Requiring both is what stops the check firing on a page that explains the
syntax inside a code sample.

```bash
fieldguide render
```

```
ok: 5147 fenced lines checked, every one renders as code; no unsupported
Markdown construct reaches the reader
```

**What you built.** Knowledge of which dialect your site actually speaks, and a
gate that fails when someone writes outside it.

## Reference

### What is in the base layer, and what is an extension

| Construct | CommonMark | Usually an extension |
|---|---|---|
| Headings, emphasis, lists, links, code | Yes | |
| Fenced code blocks | Yes | |
| Tables | No | Yes, everywhere |
| Footnotes | No | Yes |
| Definition lists | No | Yes |
| Strikethrough | No | GFM, and some others |
| Task lists | No | GFM, and a separate extension elsewhere |
| Admonitions and callouts | No | Highly tool-specific |
| Includes and transclusion | No | Tool-specific, often a plugin |
| Front matter | No | Convention, handled before parsing |

Front matter is worth singling out: it is not Markdown at all. It is a YAML
block that the generator strips before the parser sees the file, which is why
its rules differ from everything else on this page.

### The dialects you will meet

| Dialect | Where | Notable |
|---|---|---|
| CommonMark | The specification | Strict, small, unambiguous |
| GFM | GitHub, and much tooling | Tables, strikethrough, task lists, autolinks |
| Python-Markdown | [MkDocs](mkdocs.md), Material | Extension ecosystem, including PyMdown |
| MyST | [Sphinx](sphinx.md) with `myst-parser` | Markdown with reStructuredText's directive power |
| MDX | [Docusaurus](docusaurus.md) and friends | Markdown plus JSX; see [MDX](mdx.md) |
| AsciiDoc | [Antora](antora.md) | Not Markdown; a different language with a real spec |

### Choosing what to allow

| Decision | Recommendation |
|---|---|
| Which extensions | The fewest that cover your content, chosen deliberately |
| Where it is recorded | In the generator config, in version control, reviewed |
| How contributors learn it | A short authoring guide, plus a gate that catches mistakes |
| GFM compatibility | Worth it if contributors draft in GitHub comments |
| Raw HTML | Allow sparingly; it breaks other renderers and most AI pipelines |

The last row matters more than it used to. Raw HTML inside Markdown is opaque
to anything that consumes your source rather than your HTML, including
[chunking](chunking.md) and [llms.txt](llms-txt.md) generation. A corpus with
heavy inline HTML is markedly harder to make [agent-ready](agent-ready-content.md).

## Building it for real

The golden path tests one sample file against a handful of parsers. A real
corpus is thousands of files written by many people over years, rendered by more
than one tool, and read by both people and machines. These are the questions a
team authoring in Markdown has to answer, with the answer this guide would give.

**Dialect: which flavor should the team standardize on?** Whatever your [static
site generator](static-site-generators.md) parses, written down by name with its
exact extension list in the generator config. If contributors also draft in
GitHub, include the GFM constructs your parser can support, such as tables and
task lists, so what they preview in a pull request matches the site. Do not let
the extension list grow by accident; each addition is reviewed like a
dependency.

**Gating: how do you catch constructs that silently fail?** Run a check in
[CI](documentation-ci.md) that renders each page with your real parser and flags
syntax characters left in the output, such as `~~`, `[ ]` or `:::` outside code.
Pair it with a structural linter, such as markdownlint, configured to your
style, and fail the build on both. A Markdown error that only a reader can see
is the one to automate first.

**Multiple renderers: what happens when GitHub, the site and an IDE disagree?**
Treat the site's renderer as the source of truth and make the others close
enough. Keep a sample page that exercises every allowed construct and check it
in each renderer whenever you upgrade a parser or add an extension. Where they
cannot agree, avoid the construct rather than writing for one of them.

**Raw HTML: when is it allowed?** Rarely, and only for what Markdown cannot
express, such as a `<details>` block or an anchor with a specific ID. Raw HTML
bypasses your linters, can be stripped by GFM's filter or by a sanitizer, breaks
[accessibility](accessibility.md) checks that expect Markdown structure, and
turns into noise in AI pipelines. If a pattern needs HTML on many pages, make it
a shortcode or component instead.

**Migration: how do you move content between dialects?** Convert with a parser,
not with regular expressions. Pandoc reads and writes most Markdown flavors,
reStructuredText and HTML, and it handles nesting that pattern replacements
break. After conversion, run the silent-failure check over the whole corpus and
read a sample of pages that used extensions, because extensions are where
conversions lose content. [Content migration](content-migration.md) covers the
project around it.

**Front matter: who validates it?** Not the Markdown parser, which never sees
it. Define the fields in a schema as part of your [content
model](content-model.md), validate every page in CI, and fail on unknown or
missing required keys. Malformed YAML can blank a whole page, so this gate is as
important as the Markdown one.

**Machine readers: what should the source look like for AI tools?** Plain
headings in order, fenced code with a language tag, real lists and tables rather
than HTML, and no meaning carried only by a visual extension. Those choices make
the same file work for [chunking](chunking.md) and for people. See [agent-ready
content](agent-ready-content.md) for the rest.

**Ownership: who decides when the dialect changes?** The person who owns the
site build, with a pull request that changes the config, the authoring guide and
the check together. A dialect change that updates one of those three without the
others is how a corpus ends up with constructs that render on some pages and not
others.

## Explaining it to your team

**Lead with the failure mode, not the feature list.** "Markdown is a family of
dialects, and the thing that bites is that an unsupported construct is not an
error. The parser passes the characters through, so `~~struck~~` reaches the
reader with the tildes on it. So I treat the extension list as a configuration
I know, and I gate on it."

**The follow-up is usually about contributor experience.** The honest answer is
that contributors will write GFM, because GitHub rendered it in the pull
request they just opened, and the mitigations are a short authoring guide, a
sensible extension set that includes the common GFM constructs, and a check
that catches the rest.

**The tradeoff to name.** Every extension you enable is a construct that
will not render elsewhere. Content written against Material's admonitions
cannot move to Docusaurus without a rewrite, and the more extensions you adopt
the more your corpus is locked to one generator. Portability and expressiveness
are genuinely opposed here, and the right answer depends on whether you expect
to migrate.

**One sharper point.** Front matter is not Markdown. It is stripped before
parsing, which is why its failures look different: a malformed YAML block can
take out the whole page rather than one construct, and it needs a
[content model](content-model.md) validator rather than a Markdown gate.

## Putting it into practice

**The work product.** A documented extension set plus a check that fails when
somebody writes outside it.

**Three things to do, in order:**

1. Run the golden path. The five-row table is the thing to internalize: the only
   implementations that agree are the two that support nothing.
2. Run your own site's extension list over the sample file and write down the
   answer. Most teams cannot tell you whether their site supports footnotes.
3. Grep your corpus for `~~` and `- [ ]` outside code fences. If you find any,
   they are shipping as literal characters right now.

**How to tell it is working.** `src/fieldguide/dialect.py`
is the gate from step 5, with seven tests covering both directions, including
the case that keeps it honest: a page discussing the syntax inside a fence must
not be flagged for using it. This guide's own corpus is clean, which the test
asserts rather than assumes.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Markdown](https://daringfireball.net/projects/markdown/), John Gruber, Daring
  Fireball, version 1.0.1, 2004. The original project page and the stated design
  goal of readability as plain text. Read it to understand what Markdown was
  for, then read CommonMark to see what it left unspecified.
- [CommonMark Spec](https://spec.commonmark.org/), John MacFarlane, version
  0.31.2, 2024. The precise definition of the base layer, with examples that
  double as tests. Section 1.2 explains why the original description was not
  enough.
- [GitHub Flavored Markdown Spec](https://github.github.com/gfm/), GitHub,
  version 0.29-gfm, 2019. The dialect most contributors already write, defined
  as CommonMark plus marked extensions, so you can see exactly what is and is
  not standard.
- [MyST Parser overview](https://myst-parser.readthedocs.io/en/latest/),
  Executable Book Project. How a CommonMark-based dialect adds roles and
  directives for Sphinx, and the right starting point if you want Markdown with
  reStructuredText's power.

## Related

- [MDX](mdx.md), Markdown plus components, and the costs that come with it
- [reStructuredText](restructuredtext.md), the alternative with directives and a real spec
- [Choosing a static site generator](static-site-generators.md), which decides your dialect
- [Content models](content-model.md), which validates the front matter Markdown never sees
