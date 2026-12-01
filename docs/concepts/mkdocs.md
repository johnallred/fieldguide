---
title: MkDocs and Material
summary: The fastest route to a good documentation site, and the three checks you have to add yourself.
description: The fastest route to a good documentation site, and the three checks you have to add yourself.
diataxis: how-to
audience: developer
concept: mkdocs
tags: [dac, core]
---

# MkDocs and Material

*The fastest route to a good documentation site, and the three checks you have to add yourself.*

`core` · difficulty 2 · 4h

> Building and maintaining a documentation site on MkDocs with the Material theme.

**Prerequisites:** [Choosing a static site generator](static-site-generators.md)

## What it is

A Python static site generator that turns a directory of Markdown into a site,
plus **Material for MkDocs**, a theme so dominant that in practice "MkDocs"
usually means both. Material supplies navigation, search, admonitions, tabs,
code annotations and the visual design most people recognize as a modern docs
site.

It is the easiest of the generators to adopt and the one whose build checks the
least. Both halves of that sentence matter, and this page is mostly about the
second.

## Overview

MkDocs exists for teams that want a documentation website without learning a
documentation system. Its project page describes the whole contract in a
sentence: write pages in Markdown, configure the site in one YAML file, and pick
a theme. There is no markup language to learn beyond [Markdown](markdown.md), no
build configuration in code, and a development server that rebuilds as you type.
That simplicity is why it shows up on so many newer projects, and it is also the
source of every limit described on this page.

**The design is deliberately small.** MkDocs reads a `docs/` directory, parses
each page with Python-Markdown and its configured extensions, places the pages
in a navigation tree from `mkdocs.yml` or the directory layout, and renders them
through a Jinja theme. Everything else comes from outside the core: extensions
add syntax, plugins hook into the build to add search, redirects, API reference
or versioning, and hooks let a repository add a few lines of Python without
packaging a plugin. Compare [Sphinx](sphinx.md), which treats documentation as a
cross-referenced document tree and checks the references itself; MkDocs treats
it as a set of pages and leaves checking to you.

**Material for MkDocs is most of what people mean by MkDocs.** Martin Donath's
theme added the navigation, search, admonitions, content tabs, code annotations
and visual polish that made the combination competitive with commercial docs
platforms. It also added a large body of Material-specific syntax, which is
where the lock-in described in the tradeoff below comes from. For many teams,
choosing MkDocs has really meant choosing Material, and the core project's own
capabilities matter less than the theme's.

**The ecosystem is in transition, and anyone adopting it now should know.** In
November 2025 the Material team announced that the theme was entering
maintenance mode, with feature work ended, while they built Zensical, a new
generator meant to work with existing MkDocs projects. The Material site now
shows an end-of-life date of 5 May 2027. In a 2026 post the same team described
MkDocs 2.0 as a pre-release rewrite with no plugin system, TOML configuration
and no compatibility with Material, and said MkDocs 1.x had gone about 18 months
without a release. Those are one interested party's statements, and they should
be checked against the MkDocs project's own announcements, but the direction is
clear: an MkDocs 1.x site with Material keeps working while its maintenance
window lasts, and planning a move belongs on the roadmap.

**Against the alternatives, MkDocs wins on adoption speed and loses on rigor.**
[Sphinx](sphinx.md) has stronger build checks, real cross-references and mature
multi-format output, at the cost of [reStructuredText](restructuredtext.md) or
the MyST dialect. [Docusaurus](docusaurus.md) suits teams that want React
components and [MDX](mdx.md). [Antora](antora.md) handles multi-repository,
multi-version AsciiDoc sites. Hugo and other general [static site
generators](static-site-generators.md) are faster and more flexible, and less
documentation-shaped out of the box. For a single Python-adjacent product with
Markdown content and a small team, MkDocs with Material has been the quickest
route to a good site.

**Its limits are the ones this page measures.** Strict mode in its default
configuration still passes dead heading anchors and pages nobody can reach,
unsupported Markdown passes through as literal text, and there is no incremental
build, so build time grows with the corpus and the theme. None of these is
fatal; each needs a compensating gate in [CI](documentation-ci.md) that a Sphinx
project would partly get for free.

**For documentation work, MkDocs is a good default with known edges.** It gets
writers publishing quickly, keeps content in plain Markdown that other tools can
read, and fits a [docs-as-code](docs-as-code.md) workflow without friction. The
skill that matters is not installing it. It is knowing what the build does not
check, adding the gates that close those gaps, and keeping the content portable
enough to survive the next generator.

## How this applies to your role

It is one of the three generators you are most likely to meet, and the most
likely to appear
on a newer documentation project, because a usable site is about fifteen
minutes of work and the theme makes it look deliberate without a designer.

What distinguishes someone who has operated it from someone who has installed
it is knowing what its build does not verify. MkDocs will happily publish a
dead heading anchor and an unreachable page in its strictest mode, which is
measured below, so an MkDocs corpus of any size needs gates that an equivalent
[Sphinx](sphinx.md) project would get for free.

## The golden path

Build a site, turn on the useful configuration, then find out what the build
still misses and what the theme costs. About thirty minutes.

**Step 1: a site**

````bash
mkdir -p mk-demo && cd mk-demo
python3 -m venv .venv && source .venv/bin/activate
pip install --quiet mkdocs mkdocs-material
mkdocs new .
mkdocs build --strict && ls site/
````

**Step 2: the configuration worth having on day one**

```yaml
# mkdocs.yml
site_name: Widget
site_url: https://example.github.io/widget/
theme:
  name: material
  features:
    - navigation.instant
    - navigation.tracking
    - content.code.copy
    - search.suggest

markdown_extensions:
  - admonition
  - attr_list
  - def_list
  - footnotes
  - tables
  - toc: {permalink: true}
  - pymdownx.highlight
  - pymdownx.superfences
  - pymdownx.details
  - pymdownx.tabbed: {alternate_style: true}

# Pages not in the nav are deliberate, not forgotten.
not_in_nav: |
  concepts/*.md
```

Set `site_url` from the start. It is what produces the canonical tag and the
sitemap, and adding it later means a reshuffle of both.

**Step 3: find the three things the build will not tell you**

````bash
cat > docs/index.md <<'EOF'
# Widget

See [the tuning bit](guide.md#tuning).
EOF
printf '# Guide\n\n## Setup\n\nContent.\n' > docs/guide.md
printf '# Orphan\n\nNobody links here.\n' > docs/orphan.md

mkdocs build --strict
echo "exit=$?"
````

```
exit=0
```

Two defects, strictest mode, exit 0. The anchor `#tuning` does not exist in
`guide.md`, and `orphan.md` is reachable from nowhere. The same content fails a
Sphinx build with `-W` on both counts.

The third gap is the one from [Markdown dialects](markdown.md): syntax outside
your extension list ships as literal characters.

So an MkDocs project needs three gates that are not optional:

| Gap | Gate |
|---|---|
| Dead heading anchors | [Link checking](link-checking.md) with anchor resolution |
| Unreachable pages | An orphan check against the nav plus `not_in_nav` |
| Unsupported syntax | A source-versus-HTML [dialect check](markdown.md) |

**Step 4: measure what the theme costs**

Same generator, same pages (121 when this ran), two configurations:

```
default theme, no extensions    0.6 s
Material theme, 12 extensions  16.0 s
```

Twenty-seven times slower. MkDocs has no incremental build, so every change
pays the full cost. At 121 pages that is sixteen seconds and tolerable; at a
thousand it is the reason your contributors stop running the build locally.

`mkdocs serve` mitigates it for authoring, because it rebuilds on change and
reloads, but [CI](documentation-ci.md) pays full price every time.

**Step 5: the extension point people miss**

MkDocs hooks are plain Python functions in your repository, with no plugin
packaging:

```python
# hooks/seo.py
def on_page_context(context, page, config, nav):
    summary = page.meta.get("summary")
    if summary and not page.meta.get("description"):
        page.meta["description"] = summary
    return context
```

```yaml
hooks:
  - hooks/seo.py
```

That six-line hook fixes a real defect: Material falls back to `site_description`
for the meta description unless a page sets `description` explicitly, so
per-page summaries in your front matter do nothing for
[search](seo-for-docs.md) until something maps them across. Hooks are the right
tool for anything site-specific; reach for a published plugin only when the
need is general.

**What you built.** A good-looking site in fifteen minutes, a list of exactly
three gates you now owe, and a measured reason to care about your theme.

## Reference

### What the build checks

| Defect | `mkdocs build --strict` |
|---|---|
| Link to a missing page | Fails |
| Link to a missing heading anchor | Logs `INFO`, publishes it |
| Page in no navigation | Passes |
| Unsupported Markdown construct | Passes, ships literal characters |
| Malformed YAML front matter | Fails |
| Missing nav target | Fails |

### Configuration that earns its place

| Setting | Why |
|---|---|
| `site_url` | Canonical tag and sitemap; painful to add later |
| `not_in_nav` | Makes deliberate omissions explicit instead of silent |
| `toc: {permalink: true}` | Gives readers linkable headings, which is what deep links need |
| `pymdownx.superfences` | Nested fences, which plain fences cannot express |
| `strict: true` in the config | So a local build matches CI without remembering the flag |
| `validation:` | Newer MkDocs can promote some `INFO` messages; check your version |

### Plugins worth knowing

| Plugin | Does |
|---|---|
| `mkdocstrings` | [API reference](api-reference-generation.md) from Python docstrings |
| `mike` | [Versioned](versioning.md) deployments |
| `mkdocs-redirects` | URL stability when [pages move](content-retirement.md) |
| `mkdocs-minify-plugin` | Smaller output |
| `mkdocs-git-revision-date-localized` | Page dates from Git, with the caveats on [freshness](freshness-monitoring.md) |

### Hooks versus plugins

| Use a hook | Use a plugin |
|---|---|
| The need is specific to this site | The need is general |
| It is under about a hundred lines | It has its own configuration surface |
| You want it reviewed with the docs | You want to publish it |

Hooks live in the repository and need no packaging, which makes them the right
default for one-off fixes. The whole mechanism is one `hooks:` key.

## Building it for real

The golden path builds one small site with one configuration, on the current
versions, in a fresh directory. A production MkDocs site has hundreds or
thousands of pages, several contributors, versions to publish, a theme whose
future is uncertain and readers who follow deep links. These are the questions a
team running MkDocs for real has to answer, with the answer this guide would
give.

**Platform risk: should you start a new site on MkDocs and Material today?**
Only with an exit plan. Pin `mkdocs` below 2 and pin Material to an exact
version, keep custom syntax to the extensions you could convert, and put the
generator decision on the roadmap before the Material maintenance window closes.
If you are starting fresh with no MkDocs history, evaluate Zensical and the
other [static site generators](static-site-generators.md) side by side rather
than defaulting.

**Validation: how strict should the build be?** As strict as the version allows.
On MkDocs 1.6 or later, set the `validation` options for nav and links,
including `anchors`, to `warn` and build with `strict: true`, so dead anchors
and absolute links fail the build. Keep a separate [link
checker](link-checking.md) for external links and an orphan check, because
validation does not cover either.

**Build time: what do you do when the site gets slow?** Measure first, then cut.
Turn off the plugins that do not earn their time in CI, such as minification and
per-page Git dates on pull request builds, and keep them for the publish build.
Cache the Python environment in CI. If a full build still takes minutes, split
the site or move generators; MkDocs has no incremental build to tune.

**Versioning: how do you publish docs for several releases?** Use `mike`, which
builds each version into its own directory on the publishing branch and
maintains a version selector. Publish from release branches, keep `latest` as an
alias rather than a copy, and decide up front how many versions you support.
[Versioning](versioning.md) covers the policy questions behind it.

**URLs: how do you keep links working when pages move?** Use `mkdocs-redirects`
for every rename, added in the same pull request that moves the page, and add a
CI check that fails when a published URL disappears without a redirect. Set
`site_url` and `use_directory_urls` once and never change them casually, because
both change every URL on the site.

**Customization: plugin, hook or theme override?** A hook for site-specific
behavior, a theme override in `overrides/` for template changes, and a plugin
only when the behavior is general enough to share. Every override of a Material
template is something that breaks on upgrade, so keep them few and list them in
the README.

**Ownership: who owns the build?** One named owner for `mkdocs.yml`, the pinned
requirements, hooks and overrides. Upgrades happen on purpose, in their own pull
request, with the full site built and a sample of pages read before merge. The
ecosystem change above makes this a real job, not a formality.

**Migration out: how do you keep the option open?** Write plain
[Markdown](markdown.md) wherever you can, wrap Material-only syntax in a small
number of patterns that a script can find, and keep front matter in a schema you
control. A corpus that uses admonitions and tabs in a consistent way can be
converted by script; one that uses every extension ad hoc needs a rewrite.
[Content migration](content-migration.md) covers the move itself.

## Explaining it to your team

**Lead with the trade, not the features.** "MkDocs with Material is the fastest
way to a site people want to read, and its build checks less than Sphinx's. In
strict mode it still publishes dead heading anchors and unreachable pages, so
I add an anchor-resolving link checker, an orphan check and a dialect check. Three
gates, and then the easy adoption is a free win."

**The follow-up is often about scale.** Be specific: there is no incremental
build, and the theme dominates build time. Twenty-seven times on the same 121
pages when I measured it, bare theme against Material plus a dozen
extensions. That is the number that decides whether contributors build locally.

**The tradeoff to name.** Material's extensions are excellent and they
lock your content to it. Admonitions, content tabs and code annotations are all
Material-specific syntax, so a corpus that uses them heavily cannot move to
another generator without a rewrite. That is usually an acceptable bet, and it
should be a conscious one.

**One sharper point.** The hooks mechanism is underused. Most teams reach for a
plugin or live with the gap, when a six-line function in the repository
solves it and gets reviewed alongside the content. The `description`
fallback above is a good example: a real SEO defect, fixed in six lines,
with no dependency added.

## Putting it into practice

**The work product.** An MkDocs site with the three compensating gates in CI, and
ideally one hook you wrote.

**Three things to do, in order:**

1. Run the golden path. Step 3 is the one that matters: exit 0 on two real
   defects.
2. Check whether your own site sets `site_url` and `not_in_nav`. Both are
   usually missing, and both are one line.
3. Time your build with and without your theme. Put the ratio in the README so
   the next person understands where the minutes go.

**How to tell it is working.** This guide and `docpack` both
run on MkDocs with Material, and between them they carry a hand-written
anchor-and-heading link checker, a fence gate, a render gate, a dialect gate
and a `hooks/seo.py` that exists because the README once claimed something the
theme did not actually do. The compensating gates are the evidence, not the
site.

## Further reading

Each source was opened and checked on 30 November 2026.

- [MkDocs](https://www.mkdocs.org/), MkDocs Team. The official project
  documentation: the user guide, the plugin and theme APIs, and the release
  notes. Start here for anything about the core rather than the theme.
- [Configuration](https://www.mkdocs.org/user-guide/configuration/), MkDocs
  Team. The reference for every setting, including `strict` and the `validation`
  options, added in 1.6, that turn missing anchors and omitted files into build
  warnings.
- [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/), Martin
  Donath. The theme's documentation and reference for its extensions, and the
  current statement of its end-of-life date.
- [Material for MkDocs Insiders: Now free for
  everyone](https://squidfunk.github.io/mkdocs-material/blog/2025/11/11/insiders-now-free-for-everyone/),
  Martin Donath and team, November 2025. The announcement of maintenance mode
  and Zensical, with the support window as later updated.
- [What MkDocs 2.0 means for your documentation
  projects](https://squidfunk.github.io/mkdocs-material/blog/2026/02/18/mkdocs-2.0),
  Martin Donath and team, 2026. The Material team's reading of the MkDocs 2.0
  rewrite and its compatibility breaks. Read it as one party's view and check it
  against the MkDocs project.

## Related

- [Choosing a static site generator](static-site-generators.md), the comparison this sits in
- [Link checking](link-checking.md), the first gate MkDocs makes you write
- [Markdown and its dialects](markdown.md), the third one
- [SEO for documentation](seo-for-docs.md), what the hook in step 5 fixes
