---
title: Choosing a static site generator
summary: The decision is about how much correctness the build checks, not about which syntax you prefer.
description: The decision is about how much correctness the build checks, not about which syntax you prefer.
diataxis: explanation
audience: developer
concept: static-site-generators
tags: [dac, core]
---

# Choosing a static site generator

*The decision is about how much correctness the build checks, not about which syntax you prefer.*

`core` · difficulty 2 · 3h

> Choosing, configuring and living with the generator that turns your source into a site.

**Prerequisites:** [Markdown and its dialects](markdown.md)

**Leads to:** [Antora and AsciiDoc](antora.md), [Docusaurus](docusaurus.md), [MkDocs and Material](mkdocs.md), [Sphinx](sphinx.md), [Versioned documentation](versioning.md)

## What it is

The tool that turns a tree of source files into a website. It decides your
[Markdown dialect](markdown.md), your [navigation model](information-architecture.md), your theming, your
extension mechanism, and, least discussed and most important, **how much of
your corpus's correctness the build is willing to check**.

Sphinx, MkDocs and Docusaurus are the three you will meet most. The useful skill is not having a favorite, it is
being able to say what each one's build does and does not verify.

## Overview

A static site generator solves the publishing half of
[docs-as-code](docs-as-code.md). Writers keep source files in a repository;
readers need a website with navigation, search and consistent styling. The
generator sits between them: it reads the source, applies templates, and writes
plain HTML, CSS and JavaScript files that any web server or CDN can host. There
is no database and no application server at read time, which is why these sites
are cheap to host, fast to load and hard to break.

**The idea is older than the documentation use of it.** Generating HTML ahead of
time from text files is an old technique; Jekyll is the generator many
developers met first, and GitHub's documentation still describes Jekyll as a
static site generator with built-in support for GitHub Pages. The category has
since grown enormously: the community-maintained Jamstack directory lists
hundreds of open source generators across many languages. Most of them are built
for blogs and marketing sites. Only a handful are designed around documentation,
with navigation trees, versioning, search and cross-references as first-class
features.

**Every generator makes the same handful of decisions, and they matter more than
its name.** It chooses a source format, which fixes your [Markdown
dialect](markdown.md) or moves you to [reStructuredText](restructuredtext.md) or
[AsciiDoc](antora.md). It chooses a navigation model: a config file, the directory tree, or a
document tree. It chooses an extension mechanism, such as Python plugins, React
components or Go templates. And it chooses how much it verifies, from nothing
beyond "the files exist" up to typed references against a symbol table. That
last decision is the one this page measures, because it decides how many [CI
gates](documentation-ci.md) you write yourself.

**The documentation generators fall into recognizable families.**
[Sphinx](sphinx.md) builds a structured document tree and checks references
against it, which suits API reference. [MkDocs](mkdocs.md), usually with the
Material theme, renders a set of Markdown pages quickly and checks less.
[Docusaurus](docusaurus.md), from Meta's open source team, builds a React
single-page application and supports [MDX](mdx.md), [versioning](versioning.md)
and [translation](localization.md) out of the box, which suits product sites with interactive
examples. [Antora](antora.md) assembles one site from AsciiDoc in many Git
repositories, which suits large organizations whose docs live next to many
codebases. General-purpose generators such as Hugo, written in Go and built for
speed, can serve documentation well with a docs theme, and leave more of the
structure to you.

**The alternatives to a generator are hosted platforms and content management
systems.** A hosted docs platform gives you editing, search, analytics and often
AI features with no build to maintain, in exchange for a subscription and a
proprietary content format. A CMS gives non-technical authors a form and a
workflow. Both reduce engineering work and weaken the link between the docs and
the code. A generator is the choice when the content lives in the repository and
the build should be a gate.

**The limits are lock-in and what the build does not see.** Each generator's
extensions, shortcodes and components tie content to that tool, so moving
between generators means rewriting those constructs and remapping URLs, which is
why the choice is close to permanent in practice. And no generator checks
whether a page is correct, current or useful: it checks structure at best.
Correctness still needs [code-sample validation](code-sample-validation.md),
[link checking](link-checking.md) and [review](docs-review.md).

**For documentation work, the generator defines the edges of your quality
system.** Whatever the build checks, you get for free on every pull request.
Whatever it does not check, you have to add, or accept that readers will find it
first. Knowing that boundary for the generator you have, rather than holding a
preference among generators, is the practical skill.

## How this applies to your role

This matters because the choice is close to irreversible and it is usually made by whoever
set up the repository in week one.

Migrating a mature corpus between generators means rewriting every
tool-specific construct, remapping every URL, rebuilding the navigation model
and retraining contributors. People do not do it. So the generator you inherit
is the generator you have, and the valuable thing is to know its blind spots
well enough to close them with [CI gates](documentation-ci.md).

That framing is also the honest answer to "which would you choose". The
differences in syntax and theming are small and mostly taste. The differences
in what the build catches are large and measurable.

## The golden path

Build identical content in two generators and compare what each one is willing
to fail on. About thirty-five minutes.

**Step 1: the same two defects in both**

````bash
mkdir -p ssg/mk/docs ssg/sx/src && cd ssg

# MkDocs
printf 'site_name: W\nnav:\n  - index.md\n  - guide.md\n' > mk/mkdocs.yml
cat > mk/docs/index.md <<'EOF'
# Widget

See [the tuning bit](guide.md#tuning).
EOF
printf '# Guide\n\n## Setup\n\nContent.\n' > mk/docs/guide.md
printf '# Orphan\n\nNobody links here.\n' > mk/docs/orphan.md

# Sphinx, with MyST so the source is also Markdown
cat > sx/src/conf.py <<'EOF'
project = "W"
extensions = ["myst_parser"]
EOF
cat > sx/src/index.md <<'EOF'
# Widget

See [the tuning bit](guide.md#tuning).

```{toctree}
guide
```
EOF
printf '# Guide\n\n## Setup\n\nContent.\n' > sx/src/guide.md
printf '# Orphan\n\nNobody links here.\n' > sx/src/orphan.md
````

Two defects: a link to `guide.md#tuning` where `guide.md` has no Tuning
heading, and a page in no navigation at all.

**Step 2: ask both builds, in their strictest mode**

```bash
( cd mk && python3 -m mkdocs build --strict >/dev/null 2>&1; echo "mkdocs --strict exit=$?" )
sphinx-build -q -W -b html sx/src sx/out >/dev/null 2>&1; echo "sphinx -W  exit=$?"
```

```
mkdocs --strict exit=0
sphinx -W  exit=1
```

```
WARNING: local id not found in doc 'guide': 'tuning' [myst.xref_missing]
WARNING: document isn't included in any toctree [toc.not_included]
```

MkDocs's strict mode, as configured by default, passes a corpus with a dead
heading anchor and an unreachable page. Sphinx fails on both, and names them.
Since MkDocs 1.6 you can close both gaps in configuration:

```yaml
validation:
  anchors: warn
  nav:
    omitted_files: warn
```

With those lines `--strict` fails on both defects, which is worth knowing before
you write a checker for them.

This is the measured version of the gap that
[link checking](link-checking.md) exists to close: the custom anchor checker on
that page is necessary on MkDocs's defaults and redundant on Sphinx.

**Step 3: measure what the stricter build costs**

121 generated pages, same content in both:

```
mkdocs,  cold build          0.58 s
sphinx,  cold build          3.52 s
sphinx,  incremental rebuild 0.75 s
```

Sphinx is roughly six times slower cold, because it builds an intermediate
doctree that makes cross-reference resolution possible. That doctree is also
what gives it incremental rebuilds, which MkDocs does not have.

**Step 4: find out what actually dominates build time**

Same generator, same 121 pages, two configurations:

```
mkdocs, default theme, no extensions    0.6 s
mkdocs, Material theme, 12 extensions  16.0 s
```

Twenty-seven times slower, with the generator held constant. **Your theme and
extension set matter far more to build time than your choice of generator.**
Anyone comparing generators on speed without holding the theme constant is
measuring the wrong thing.

**What you built.** The same defects built under two generators, then timed.
The real axis is how much the build verifies, the real
cost of verification is a doctree and some seconds, and the headline speed
numbers people quote are mostly about themes.

## Reference

### What each build checks, measured

| Defect | MkDocs `--strict` | Sphinx `-W` |
|---|---|---|
| Link to a missing page | Fails | Fails |
| Link to a missing heading anchor | **Passes** | Fails |
| Page in no navigation | **Passes** | Fails |
| Reference to a missing symbol | Fails, with `mkdocstrings` autorefs | Fails, with domains |
| Duplicate label | No such concept | Fails |

The second and third rows are what you have to replace with your own gates on
MkDocs. The fourth row needs a tool that collects symbols: Sphinx natively,
or MkDocs with [`mkdocstrings`](api-reference-generation.md) and its `[text][symbol]` references, which are
checked. Plain Markdown links to generated anchors are not.

### The four, in one table

| | MkDocs | Sphinx | Docusaurus | Antora |
|---|---|---|---|---|
| Source | Markdown | [RST](restructuredtext.md), or Markdown via MyST | [MDX](mdx.md) | AsciiDoc |
| Runtime | Python | Python | Node | Node |
| Cross-reference checking | Pages only | Pages, anchors, symbols | Pages | Pages, across repos |
| Versioning | A plugin | A convention plus builds | Built in | Built in, first-class |
| Multi-repository | No | No | No | Yes, its reason to exist |
| Interactive components | No | No | Yes | No |
| Setup cost | Lowest | Medium | Medium | Highest |
| Best at | Getting good fast | API correctness | Product sites | Many repos, one site |

### Choosing, honestly

| Situation | Choice |
|---|---|
| A library's API docs, Python or C++ | [Sphinx](sphinx.md) |
| A product site with interactive examples | [Docusaurus](docusaurus.md) |
| Documentation spread over many repositories | [Antora](antora.md) |
| Anything else, and you want to be productive today | [MkDocs](mkdocs.md) |
| You inherited one | Keep it, and close its gaps with gates |

The last row is the most common real situation, and the best answer when
someone asks which to use.

### What you will have to build yourself, by choice

| On MkDocs | On Sphinx |
|---|---|
| Anchor checking | Little; the build covers it |
| Orphan page detection | Little |
| Versioned docs, via a plugin | A build-per-version convention |
| A [content model](content-model.md) validator | A content model validator |
| Sample execution | Sample execution |

Both still need [sample validation](code-sample-validation.md) and
[cold-start testing](coldstart-testing.md). No generator checks whether your
quickstart works.

## Building it for real

The golden path builds the same small corpus in two generators and compares what
each build catches. A real documentation site lives with one generator for
years, through upgrades, growth, URL changes, several audiences and eventually,
perhaps, a migration. These are the questions a team running a generator in
production has to answer, with the answer this guide would give.

**Choosing: how do you decide for a new project?** Write down the content you
have and will have: API reference, narrative guides, interactive examples,
number of repositories, number of versions, languages. Then pick the generator
whose native strengths cover the most of that list, using the choosing table
above, and prototype ten real pages in it before committing. Do not choose on
theme screenshots; themes are the easiest part to change.

**Inheriting: what do you do with the generator you were given?** Keep it, and
audit it. Break a link, an anchor, a nav entry and a code sample on purpose,
record which ones the build catches, and add a [CI](documentation-ci.md) gate
for each one it misses. That audit is a day of work and closes most of the gap
between generators.

**Upgrades: how do you keep the toolchain current without breaking the site?**
Pin every generator, theme and plugin version in a lock file, and upgrade in a
dedicated pull request with a full build and a visual check of a sample of page
types. Watch the upstream project's maintenance status as well as its releases;
a generator or theme that stops being maintained is a migration you should plan
before you are forced into it.

**URLs: how do you keep links stable as the site grows?** Decide the URL scheme
once, including trailing slashes and file extensions, and treat any change to it
as a breaking change. Every moved or deleted page gets a redirect in the same
pull request, and CI compares the list of published URLs against the previous
build. Inbound links from search engines, support answers and AI tools are worth
more than a tidier path.

**Scale: what breaks first as the corpus grows?** Build time, then search.
Measure build time on every CI run and set a budget; past it, cut plugins,
enable incremental or parallel builds where the generator has them, or split the
site. Client-side search indexes grow with the corpus and eventually slow page
loads, so move to a hosted or server-side search before readers notice.

**Hosting: where does the output go?** Anywhere that serves static files with
HTTPS, redirects and custom headers. Use a host that supports [preview
deployments](preview-deployments.md) per pull request, because reviewers judging
rendered pages catch problems that diffs hide. Keep the deploy step in the same
pipeline as the build, so what was checked is what ships.

**Security: what can go wrong with a static site?** Less than with a CMS, and
not nothing. Pin and audit the plugins and themes, because they run arbitrary
code at build time. Keep build secrets out of pull request builds from forks,
and set a content security policy if pages include third-party scripts such as
analytics or chat widgets.

**Migration: when is moving generators worth it?** When the current one is
unmaintained, cannot meet a hard requirement such as multi-repository assembly
or versioning, or costs more in custom gates than a rewrite would. Then convert
by script, freeze the URL map before you start, and run both builds in parallel
until the new one passes every gate the old one did. [Content
migration](content-migration.md) covers the project.

## Explaining it to your team

**Lead with correctness, not syntax.** "The difference that matters is how much
the build verifies. MkDocs in strict mode ships a dead heading anchor and an
unreachable page; Sphinx with `-W` fails on both and also fails on a reference
to a symbol that moved. So the choice is really about how much of the gate
suite you are going to write yourself."

**The follow-up is usually about speed**, and the honest answer corrects the
premise. Sphinx is slower cold and has incremental rebuilds, but holding the
generator constant and swapping a bare theme for Material and a dozen
extensions slowed the build twenty-seven times, far more than the generator
choice did. Theme weight dominates.

**The tradeoff to name.** Sphinx's correctness comes from a doctree, and
the doctree is also its difficulty: `conf.py` is a Python program, errors are
reported in its own vocabulary, and contributors meet directives before they
meet their first page. MkDocs is dramatically easier to adopt, and you pay for
that later in gates you write yourself. Both are defensible; pretending one is
simply better is the tell.

**One sharper point.** Migration between generators effectively does not
happen, so this reads like a high-stakes decision and mostly is not one: you
will inherit a choice. The valuable skill is auditing what your generator's
build does *not* check and closing those specific gaps, which is a concrete
thing to have done and a much better answer than a preference.

## Putting it into practice

**The work product.** A table like step 2's for the generator you actually use,
with the gaps you closed and how.

**Three things to do, in order:**

1. Run the golden path. Step 2 takes ten minutes and the result surprises most
   people who use MkDocs daily.
2. Put a dead heading anchor into your own corpus and confirm whether your
   build catches it. If not, you have just identified your first gate.
3. Time your build with your theme and again with the default theme. The ratio
   tells you where your build minutes actually go.

**How to tell it is working.** This guide runs on MkDocs
with Material, and it has a hand-written anchor checker, a fence gate and a
render gate precisely because the build does not cover them. Being able to say
"we chose this generator and here are the three checks we added to compensate"
is judgment rather than preference.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Static Site Generators](https://jamstack.org/generators/), Jamstack.org,
  community-maintained directory. A filterable list of open source generators by
  language, template engine and license. Useful for seeing how crowded the field
  is and how few entries are documentation-specific.
- [Docusaurus documentation](https://docusaurus.io/docs), Meta Open Source. The
  introduction and guides for the React-based generator, including versioning,
  internationalization and MDX.
- [Antora Documentation](https://docs.antora.org/antora/latest/), OpenDevise and
  Antora contributors. How a site is assembled from AsciiDoc in many Git
  repositories, which is the problem no other common generator takes on.
- [Hugo: Introduction](https://gohugo.io/about/introduction/), Hugo project. The
  general-purpose generator written in Go and built for speed, as a reference
  point for what a documentation-specific tool adds or leaves out.
- [About GitHub Pages and
  Jekyll](https://docs.github.com/en/pages/setting-up-a-github-pages-site-with-jekyll/about-github-pages-and-jekyll),
  GitHub Docs. How the most familiar free host builds sites, and its note that
  GitHub Actions is now the recommended way to deploy to it.

## Related

- [MkDocs and Material](mkdocs.md), the fastest path to a good site
- [Sphinx](sphinx.md), the strictest build and the API reference story
- [Docusaurus](docusaurus.md), when the site needs components
- [Documentation CI](documentation-ci.md), where you close your generator's gaps
