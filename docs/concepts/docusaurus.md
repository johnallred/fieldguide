---
title: Docusaurus
summary: A React documentation site with versioning and i18n built in, and 771 packages behind it.
description: A React documentation site with versioning and i18n built in, and 771 packages behind it.
diataxis: how-to
audience: developer
concept: docusaurus
tags: [dac, supporting]
---

# Docusaurus

*A React documentation site with versioning and i18n built in, and 771 packages behind it.*

`supporting` · difficulty 2 · 5h

> Building and maintaining a documentation site on Docusaurus.

**Prerequisites:** [Choosing a static site generator](static-site-generators.md), [MDX](mdx.md)

## What it is

A React-based static site generator aimed specifically at documentation,
originally from Meta. Pages are [MDX](mdx.md), so prose can contain components,
and the things that are plugins or conventions elsewhere are first-class here:
[versioned docs](versioning.md), [internationalization](localization.md), a blog, [search
integration](findability.md) and a sidebar model.
It checks internal links at build time, which covers part of what [link checking](link-checking.md) means; external URLs still need a separate check.

It produces a React application that is pre-rendered to static HTML, and that
pre-rendering turns out to matter more than it sounds.

## Overview

A documentation site has needs that a general web framework does not meet out of
the box: a sidebar that mirrors the content, a page per release, a copy per
language, search, and a build that refuses to publish a broken link. Most teams
meet those needs by assembling plugins around a generator. Docusaurus starts
from the other end. It is a static site generator whose defaults are already a
documentation site, and whose escape hatch, when the defaults run out, is
ordinary React.

**It comes from Meta's open source team, and the current product is the second
design.** Version 1 was a simpler tool that the project now calls deprecated.
Version 2 was a full rewrite on a modern toolchain, and version 3, released in
October 2023, moved to React 18 and to [MDX](mdx.md) 3. The project's own stated
principles are a small amount to learn, an obvious project layout, sensible
defaults that can be overridden, and no lock-in to a vendor.

**Its output is a React application that is also a set of static pages.** Each
route is pre-rendered to HTML at build time, so readers and crawlers get real
pages, and the browser then takes over with client-side navigation. That dual
nature explains most of its strengths and costs. Pre-rendering is why a missing
component fails the build, as the golden path shows. The application is why the
toolchain is heavy and the cold build has a fixed cost that a templating
generator does not pay.

**The parts that matter to a docs team are four plugins and a theme.** The docs
plugin turns a folder of Markdown and MDX into sidebars, routes and, if you ask,
[versions](versioning.md). The i18n system builds one site per locale from
translated copies of the same files, which is the model
[localization](localization.md) describes. The blog and pages plugins cover
release announcements and [landing pages](landing-pages.md). The classic theme supplies the navbar,
footer, dark mode and search slot, and any of its components can be replaced, or
"swizzled", when the defaults are not enough.

**Versioning and translation are where it earns its weight.** Cutting a version
is one command that freezes the current docs into a folder and a sidebar file.
The project's own guidance is to keep the number of versions small and to
version only when the docs meaningfully change, because every version is another
full copy to build and maintain. Translation follows the same pattern: whole
documents are translated as units, so the translator keeps the context, and each
locale can be built and deployed on its own.

**Against the alternatives, it is the one built for product sites.**
[MkDocs](mkdocs.md) is lighter, faster for small sites and easier for a team
with no JavaScript, but versioning and translation are plugins.
[Sphinx](sphinx.md) is the better tool for a Python API reference, with
cross-references and autodoc that Docusaurus does not have. [Antora](antora.md)
handles many repositories and many versions as a first principle, in AsciiDoc.
The wider comparison lives on the [static site
generators](static-site-generators.md) page.

**Its limits are the limits of being an application.** Upgrades between major
versions are real migrations; the move to MDX 3 alone broke pages that used bare
braces or angle brackets. Pages that lean on custom components become hard to
move to any other generator, and harder for a [chunking](chunking.md) pipeline
to read as plain text. A reviewer needs some comfort with JSX to review a diff.

**For documentation work, the decision is about what the site must do in two
years.** If versioned docs, several languages or interactive examples are on
that horizon, Docusaurus makes them ordinary, and retrofitting them onto a
lighter generator later is a project. If none of them is, the weight buys
nothing, and the honest recommendation is something smaller. Either way, the
reason should be written down, because the next person to question the choice
will ask.

## How this applies to your role

It is one of the three generators you are most likely to meet. In practice
Docusaurus is what you find on product-facing
developer sites, especially where the documentation needs interactive pieces or
where the front-end team already lives in React.

The judgment that matters is weighing it honestly. It is the
strongest of the four on versioning and translation, which are the two features
teams most often discover they need after choosing a generator that makes them
hard. It is also the heaviest, and its content is the least portable.

## The golden path

Scaffold, build, and test what the build catches. About forty minutes, most of
it waiting for npm.

**Step 1: scaffold**

```bash
npx create-docusaurus@3.10.2 mysite classic --javascript --skip-install
cd mysite && npm install
```

Pass `--javascript` or the scaffolder prompts and hangs in CI. Then measure what
you just acquired:

```bash
du -sh node_modules && ls node_modules | wc -l
```

```
349M	node_modules
771
```

Seven hundred and seventy-one packages, 349 megabytes, for a documentation
site. That is not an argument against it, but it is a number worth saying out
loud when someone asks why the build is slower than [MkDocs](mkdocs.md).

**Step 2: build**

```bash
npm run build
find build -name "*.html" | wc -l
```

```
[SUCCESS] Generated static files in "build".
28
```

28 pages in about 10 seconds, on the machine this first ran on; the measured
table below is the figure to quote. Per page that is the slowest of the three by a
wide margin, because it is compiling and pre-rendering a React application
rather than templating HTML.

This page used to put a MkDocs and a [Sphinx](sphinx.md) figure beside that one, from a
measurement that ran once and was never committed.
`drills/generator_build.py` now builds an identical corpus under both, and the
comparison is more interesting than the numbers were:

```
  pages   mkdocs   sphinx cold   sphinx warm   warm vs mkdocs
    121     0.50          1.57          0.59   mkdocs 1.2x faster
    240     0.91          2.36          0.58   sphinx 1.6x faster
    480     1.94          4.10          0.65   sphinx 3.0x faster
```

One machine, one run, and the shape is the claim rather than the seconds. The
shape is that **MkDocs rebuilds everything every time and Sphinx rebuilds what
changed**, so MkDocs' time scales with the corpus and Sphinx's warm build is
almost flat. The two lines cross just above the corpus size the old figure
used, which is why that figure confirmed a conclusion the next data point
reverses.

The edit loop, which is what a writer experiences, says the same thing:

```
  one page edited in 121: mkdocs 0.53s, sphinx 0.59s  (mkdocs 1.1x faster)
  one page edited in 480: mkdocs 1.78s, sphinx 0.70s  (sphinx 2.5x faster)
```

Two things worth taking from this. **A build-time comparison has to say which
build**, because cold and warm are different questions: CI pays the cold number
on every run and an author pays the warm one forty times an afternoon. And a
ratio measured at one corpus size is not a property of the tools. The old
figure here was reproducible in direction, overstated in magnitude, and
describes a regime this guide's own corpus has nearly grown out of.

Docusaurus is now in a table of its own. `drills/docusaurus_build.py` builds
the *same* Markdown files under Docusaurus 3.10.2 and MkDocs 1.6.1, so the
toolchain is the only variable. Cold clears `build`, `.docusaurus` and the
webpack cache, as a fresh CI container would; warm is a second build with
those caches in place:

```
  pages   mkdocs   docusaurus cold   docusaurus warm   cold/mkdocs   warm/mkdocs
    121     0.48             46.15              7.35           96x         15.4x
    240     1.10             48.54              9.29           44x          8.4x
    480     2.81             57.80             14.52           21x          5.2x
    960     8.75             84.20             26.11           10x          3.0x
```

121 and 240 are the best of two builds; 480 and 960 are one build each,
because a 960-page run takes most of three minutes. Read the shape:

- **Docusaurus is mostly a fixed cost.** About 45 seconds of a cold build is
  starting webpack and bundling the application, whatever the page count, so
  the cold build barely moves between 121 and 240 pages. The webpack cache
  takes that to about 6 seconds warm, which is why the warm column is the one
  an author feels.
- **MkDocs is not linear.** It goes from 0.48 to 8.75 seconds for eight times
  the pages. The default theme writes the whole navigation into every page,
  so the work grows with pages times pages. With `nav:` cut to one entry the
  same 960 pages build in about 2 seconds. A large MkDocs site that feels slow
  is often paying for its nav, not its Markdown.
- **So the gap closes as the corpus grows**, from 15 times at 121 pages to 3
  times at 960, warm. It did not cross inside the range measured, and this
  drill does not extrapolate where it would.

The 28-page `npm run build` above, at about 10 seconds, was a first build on
a different machine and was never committed. It does not fit a 45-second cold
floor measured here, so it stays as that machine's one run and the table is
the figure to quote.

**Step 3: a broken link**

````bash
cat > docs/broken.md <<'EOF'
# Broken

See [the missing page](./nope.md).
EOF
npm run build; echo "exit=$?"
````

```
[WARNING] Markdown link with URL `./nope.md` in source file "docs/broken.md"
          (7:5) couldn't be resolved.
[ERROR] Error: Docusaurus found broken links!
  Note: it's possible to ignore broken links with the 'onBrokenLinks'
  Docusaurus configuration, and let the build pass.
exit=1
```

Fails **by default**, with no strict flag. That is a better default than MkDocs,
where `--strict` is opt-in, and the error message helpfully tells you the escape
hatch exists.

**Step 4: an undefined component, which is the interesting one**

````bash
rm docs/broken.md
cat > docs/undef.mdx <<'EOF'
# Undefined

<NoSuchComponent>body</NoSuchComponent>
EOF
npm run build; echo "exit=$?"
````

```
[ERROR] Error: Docusaurus static site generation failed for 1 paths:
  [cause]: Error: Expected component `NoSuchComponent` to be defined: you
           likely forgot to import, pass, or provide it.
      at _missingMdxReference (...)
exit=1
```

Caught, with the component named.

This is worth dwelling on, because it corrects the usual warning about MDX. The
MDX compiler itself only emits a *runtime* guard, so compiling a page proves
nothing. Docusaurus catches it anyway, because static site generation renders
every page during the build, which executes that guard. The pre-rendering is
what converts a reader-facing crash back into a build failure.

**What you built.** A site whose build fails on a broken link and on a missing
component, at the cost of 771 packages and the slowest per-page build of the
four.

## Reference

### What the build checks, measured

| Defect | Docusaurus `build` |
|---|---|
| Link to a missing page | Fails, by default |
| Link to a missing anchor | Fails, with `onBrokenAnchors` |
| Undefined MDX component | Fails, via pre-rendering |
| Page in no sidebar | Passes, unless configured |
| Malformed front matter | Fails |

The first three are a stronger default posture than MkDocs. Set
`onBrokenLinks: 'throw'` and `onBrokenAnchors: 'throw'` explicitly anyway, so
the behavior is recorded rather than inherited.

### What is built in that is a project elsewhere

| Feature | Docusaurus | MkDocs | Sphinx |
|---|---|---|---|
| Versioned docs | Built in, a command | `mike` plugin | Build-per-version convention |
| Internationalization | Built in, per-locale builds | Plugin, limited | `gettext` workflow |
| Blog | Built in | Plugin | Extension |
| Client-side search | Plugin, or Algolia | Built in | Built in |
| Interactive components | Native, [MDX](mdx.md) | No | No |

Versioning and i18n are the real differentiators. If you know you need either,
this is the generator that makes them ordinary rather than a project.

### What it costs

| Cost | Detail |
|---|---|
| Dependency surface | 771 packages, 349 MB, measured above |
| Build speed per page | Slowest of the four |
| Portability | Pages depend on your component library, not just the generator |
| Reviewer skills | Diffs contain JSX |
| Machine readability | Components are worse input to [chunking](chunking.md) than prose |
| Upgrade work | Major versions have required real migration effort |

### Choosing it

| Choose Docusaurus | Choose something else |
|---|---|
| You need versioned docs and translations | Neither is on the roadmap |
| The site needs interactive examples | The content is prose and samples |
| A React team maintains the site | Nobody on the team writes JavaScript |
| It is a product site, not a library reference | It is a Python or C++ API reference |

## Building it for real

The golden path scaffolds one site, builds it once and breaks it on purpose. A
real Docusaurus site lives for years, is upgraded across major versions, is
built by CI on every pull request and is shared by writers who do not write
React. These are the questions a team has to answer, with the answer this guide
would give.

**Upgrades: how do you survive a major version?** Pin exact versions of every
`@docusaurus/*` package and upgrade them together, never one at a time. Before a
major upgrade, run the project's MDX checker against the content, fix what it
finds on the current version, then upgrade on a branch with a [preview
deployment](preview-deployments.md). Compare rendered pages before and after, at
least a sample, because some MDX changes render differently rather than failing.

**Customization: how much should you swizzle?** As little as possible, and only
components the project marks as safe to swizzle. Every ejected component is code
you now own and must reconcile with each upgrade. Prefer theme configuration and
CSS variables first, wrapping a component second, and ejecting it last. Keep a
list of swizzled components in the repository, with the reason for each.

**Components: who owns the component library?** A named engineer, not the
writers. Writers should use a small, documented set of components, each with an
example page, and the set should grow by request rather than by whoever needs
one this week. Every component in a page is a dependency that a future migration
must carry, so the [style guide](style-guide.md) should say when prose is
enough.

**Build time: how do you keep CI fast as the site grows?** Persist the build
caches between CI runs, because the measured gap between cold and warm builds is
most of the build. Build only the locales and versions a pull request touches in
previews, and the full matrix on merge. When the site is large, measure before
optimizing; the fixed startup cost often dominates, and no content change will
fix it.

**Versions: how many should you keep live?** Few, as the project's own guidance
says. Keep the current release, the next one and the releases you still support,
and archive older ones as static snapshots linked from a versions page. A
version that is no longer supported should stop being rebuilt; see
[versioning](versioning.md) and [content retirement](content-retirement.md).

**Links and validation: what should fail the build?** Set broken links, broken
anchors and broken Markdown links to throw explicitly, and run an external [link
check](link-checking.md) on a schedule, because the build checks only internal
links. Add [prose linting](prose-linting.md) and a front matter check in
[documentation CI](documentation-ci.md) before the Docusaurus build, so a writer
sees fast failures first.

**Search: hosted or local?** Use the hosted DocSearch service if the site is
public and qualifies, because it understands versions and locales without work.
For private or internal sites, a local search plugin is the safe default. Either
way, review the [search logs](search-log-analysis.md); search is where readers
say what the sidebar failed to show them.

**Machine readers: what do agents and RAG pipelines get?** The pre-rendered
HTML, which includes navigation and component markup. Publish a plain Markdown
or text export of each page, and an [llms.txt](llms-txt.md) index, rather than
asking a crawler to strip the application away. Keep facts in prose rather than
inside components, so they survive [chunking](chunking.md).

**Exit: what if you have to leave?** Keep most pages as plain `.md` with no
components, and keep components out of reference content. Then the content moves
to another generator with a script, and only the pages that really needed
interactivity need a rewrite. Review the proportion of `.mdx` pages once a year
as a measure of lock-in.

## Explaining it to your team

**Lead with what it makes ordinary.** "Docusaurus is the one where versioned
docs and internationalization are features rather than projects, and where
pages can contain components. The price is a React toolchain: 771 packages in a
default install, and the slowest per-page build of the common generators."

**The follow-up is often a challenge about weight**, and the honest answer
concedes it with numbers and then says what it buys. If the project does not
need versioning, i18n, or components, the weight buys nothing and MkDocs is the
better choice.

**The tradeoff to name.** Content portability. Pages written against your
component library cannot move to another generator without a rewrite, and that
coupling grows quietly as the component set grows. It is usually the right bet
for a product site with a long life and a front-end team, and it is a genuine
commitment rather than a default.

**One sharper point.** Docusaurus catches
undefined MDX components even though the MDX compiler does not, because static
site generation renders every page during the build. Most discussions of MDX
warn that component typos reach readers; that is true of the compiler and false
of this build. Knowing the difference shows you tested the pipeline rather than
read about the format.

## Putting it into practice

**The work product.** A Docusaurus site with `onBrokenLinks` and `onBrokenAnchors`
set to throw explicitly, and a versioned docs directory if versioning is the
reason you chose it.

**Three things to do, in order:**

1. Run the golden path. Step 4 is the one to remember, because it contradicts
   the common warning about MDX.
2. Measure `du -sh node_modules` on any Docusaurus site you have. Quote the
   number rather than an adjective when weight comes up.
3. Check whether `onBrokenAnchors` is set on a site you maintain. Links are
   usually handled; anchors usually are not.

**How to tell it is working.** Neither of this guide's
repositories uses Docusaurus, and the [demonstrated](../demonstrated.md) page
counts it among the concepts declined, because adopting it here would be for
show. What travels is the measured comparison: fails on a broken link by
default where MkDocs needs `--strict`, catches a missing component where the
compiler alone cannot, and costs 771 packages and a fixed build cost of about
45 seconds cold and 6 warm to do it.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Introduction](https://docusaurus.io/docs), Docusaurus documentation, Meta
  Open Source, last updated July 2026. The project's own account of what
  Docusaurus is, its design principles and how it compares with other
  generators. Read it to hear the claims in the maintainers' words.
- [Versioning](https://docusaurus.io/docs/versioning), Docusaurus documentation,
  Meta Open Source, last updated July 2026. The commands and folder layout
  behind versioned docs, with the project's advice to keep few versions and to
  version only on meaningful change.
- [i18n: Introduction](https://docusaurus.io/docs/i18n/introduction), Docusaurus
  documentation, Meta Open Source, last updated July 2026. The design goals and
  non-goals of the translation system, including why documents are translated
  whole and why slugs are not translated.
- [Announcing Docusaurus 3.0](https://docusaurus.io/blog/releases/3.0),
  Sébastien Lorber, Docusaurus blog, 2023. The release notes for the move to MDX
  3 and React 18, and a frank account of what a major upgrade costs a content
  team.

## Related

- [MDX](mdx.md), the authoring format, and the error distribution this page corrects
- [Choosing a static site generator](static-site-generators.md), the comparison
- [Versioned documentation](versioning.md), the feature that most often decides this
- [Localization and translation pipelines](localization.md), the other one
