---
title: Versioned documentation
summary: Publishing a site per release, and the duplication that nobody measures until it is large.
description: Publishing a site per release, and the duplication that nobody measures until it is large.
diataxis: how-to
audience: developer
concept: versioning
tags: [dac, supporting]
---

# Versioned documentation

*Publishing a site per release, and the duplication that nobody measures until it is large.*

`supporting` · difficulty 2 · 3h

> Publishing documentation for more than one release at once, and keeping readers on the right version.

**Prerequisites:** [Choosing a static site generator](static-site-generators.md)

## What it is

Publishing more than one copy of the documentation, one per release, so a
reader on version 2.3 is not told how 2.4 behaves. In practice: a URL per
version, a switcher in the page, an alias such as `latest` or `stable`, and a
default that the bare domain redirects to.
It also creates near-duplicate pages, which is an [SEO](seo-for-docs.md) problem that canonical URLs exist to solve.

The mechanism is simple. The consequences, which are what this page is about,
are a per-version duplication cost that is almost always larger than people
expect and a content problem that no tool solves.

## Overview

Software ships in releases, and readers do not all upgrade at once. A team
running last year's release needs instructions that match it, and a page that
silently describes newer behavior is worse than no page, because it is
confidently wrong. Versioned documentation solves that by publishing a copy of
the docs per release and helping each reader land on the copy that matches what
they run.

**Version numbers give the practice its rules.** Semantic Versioning, written by
Tom Preston-Werner, gave the version numbers a meaning: the major number changes
when compatibility breaks, the minor number when features are added, and the
patch number for fixes. That meaning is useful to documentation, because it says
which releases can share a page. Patch releases rarely need their own docs;
major releases almost always do.

**A versioned site has a few standard parts.** Each version is published at its
own URL prefix. A switcher in the page lets the reader move between versions,
usually fed by a small manifest such as the `versions.json` that `mike` writes.
Aliases such as `latest` and `stable` give readers and links a URL that does not
change between releases. The bare domain redirects to a default version. Read
the Docs builds this from Git directly, with `latest` following the default
branch and `stable` following the highest release tag.

**Generators take one of three approaches.** Some build each version from a Git
branch or tag at publish time, as [Antora](antora.md) and Read the Docs do, so a
fix to an old version is a commit to its branch. Some snapshot the docs into a
folder per version in the source tree, as [Docusaurus](docusaurus.md) does, so
every version sits side by side and can be edited in place. Some deploy each
build into its own directory on a publishing branch, as `mike` does for
[MkDocs](mkdocs.md). The choice decides where a correction to an old version is
made and who can make it.

**The cost is maintenance, not storage.** The golden path shows that the bytes
are mostly a duplicated theme. The real cost is that every published version is
a page set that someone should keep true. Docusaurus's own documentation advises
keeping fewer than ten versions and versioning only when the docs meaningfully
change. Corrections that apply to several versions are where most teams fall
behind.

**The alternatives keep one copy.** A single site with inline annotations, such
as "added in 2.4" or "changed in 3.0", works well when changes are small and
additive; [Sphinx](sphinx.md) has directives for exactly this.
[Single-sourcing](single-sourcing.md) with conditional content can produce
versioned output from one source. Many software-as-a-service products need no
versions at all, because every customer runs the current release. Versioning is
the right answer when readers genuinely run different releases and the
differences are large.

**Search is where versioning goes wrong in public.** Near-identical pages across
versions compete with each other, and an old version that has collected links
can outrank the current one. Google treats a canonical link as a strong signal,
not a command, so canonical tags reduce the problem without guaranteeing a
result. A banner on old versions pointing to the current one is the reader-side
fix, and Read the Docs shows one by default when a stable version exists.

**For documentation work, the decision is what to version.** Reference,
defaults, install steps and tutorials that run real commands change with
releases. Concepts, architecture and contribution guides usually do not. The
judgment table in the reference section is the most important artifact on this
page, and agreeing it with engineering before the first version is cut prevents
years of duplicated, drifting pages.

## How this applies to your role

Nobody may ask for it by name. But most platforms you will
document ship releases, and documentation for a platform that ships releases needs
versioning the moment a reader can be on an older one.

The judgment that matters, when it comes up, is when *not* to version. Versioning
multiplies the corpus you maintain, and a team that versions everything from
day one ends up with five copies of a conceptual explanation that was never
version-specific, four of which are now wrong and none of which anybody is
updating.

## The golden path

Deploy two versions, then measure what you just published. About thirty
minutes, and the measurement is the interesting part.

**Step 1: a site and two releases**

````bash
mkdir -p ver-demo/docs && cd ver-demo
pip install --quiet mkdocs mike
git init -q && git config user.email d@e.f && git config user.name dev
printf 'site_name: W\n' > mkdocs.yml
printf '# Widget 2.3\n\nThe retry default is 3.\n' > docs/index.md
git add -A && git commit -qm init

mike deploy 2.3
printf '# Widget 2.4\n\nThe retry default is 5 (changed from 3).\n' > docs/index.md
mike deploy --update-aliases 2.4 latest
mike set-default latest
mike list
````

```
2.4 [latest]
2.3
```

Two versions, with `latest` pointing at 2.4.

**Step 2: look at what was published**

```bash
git ls-tree -r --name-only gh-pages | grep -E "index.html|versions.json|^latest"
```

```
2.3/index.html
2.4/index.html
index.html
latest
versions.json
```

A directory per version, a `versions.json` that feeds the switcher, a root
`index.html` that redirects, and `latest`. Check what `latest` actually is:

```bash
git ls-tree gh-pages latest
```

```
120000 blob 7208c218...	latest
```

Mode `120000` is a **symlink**. Aliases cost nothing, which is worth knowing
before someone proposes avoiding them to save space.

**Step 3: measure the duplication**

```bash
git ls-tree -r -l gh-pages | python3 -c "
import sys, collections
tot = collections.Counter(); files = collections.Counter()
for line in sys.stdin:
    p = line.split(maxsplit=4)
    if len(p) < 5 or not p[3].isdigit(): continue
    top = p[4].strip().split('/')[0] if '/' in p[4] else '(root)'
    tot[top] += int(p[3]); files[top] += 1
for k in sorted(tot):
    print(f'  {k:10} {files[k]:4} files  {tot[k]:>9} bytes')
"
```

```
  (root)        4 files       538 bytes
  2.3          31 files   1993207 bytes
  2.4          31 files   1993258 bytes
```

Two megabytes per version for a **one-page site**. Split it by kind:

```
  HTML content:       11591 bytes (1%)
  theme assets:     1981667 bytes (99%)
```

Ninety-nine percent of each version is the theme: webfonts, CSS, JavaScript,
the search index runtime. The content is eleven kilobytes.

So versioning does not duplicate your documentation. **It duplicates your
theme.** Ten versions is twenty megabytes, of which nineteen point eight is the
same webfonts ten times over.

**Step 4: decide what that means**

For most projects: nothing. Twenty megabytes of static files is free, and the
sentence above is not an argument against versioning.

It matters in three places. Clone times for the publishing branch grow
linearly, and `gh-pages` with fifty versions becomes genuinely slow to fetch.
Deployment time grows with it. And a CDN caching per version sees no reuse
across versions, because the asset URLs differ by directory.

The mitigation, if you need one, is to prune old versions on a published policy
rather than to avoid aliases or to hand-manage assets:

```bash
mike delete 2.1 2.2
```

**What you built.** Two versions, a switcher, and the knowledge that the
per-version cost is your theme rather than your prose.

## Reference

### Tooling by generator

| Generator | Mechanism |
|---|---|
| [MkDocs](mkdocs.md) | `mike`, deploys a directory per version to `gh-pages` |
| [Sphinx](sphinx.md) | Build per tag or branch, assembled by convention or `sphinx-multiversion` |
| [Docusaurus](docusaurus.md) | Built in: `npm run docusaurus docs:version 2.4` snapshots into the repository |
| [Antora](antora.md) | Versions *are* branches; its model is version-first |

Docusaurus and Antora make this ordinary. The other two bolt it on, and the
difference shows up in whether a version is a directory in your source tree or
a build artifact.

### What to version and what not to

| Version it | Keep one copy |
|---|---|
| API reference | Conceptual explanation |
| Configuration options and defaults | Architectural overviews |
| Install and upgrade instructions | Contribution guides |
| Anything stating a default or a signature | Glossary and style guide |
| Tutorials that run real commands | Marketing and landing pages |

This table is the whole judgment. Versioning a page that was never
version-specific creates N copies that drift, and the drifted copies are worse
than no versioning at all because they carry a version number that implies
someone checked.

### Decisions to make once, and write down

| Decision | Common answer |
|---|---|
| What the bare domain shows | The latest stable release |
| Alias names | `latest` for newest, `stable` if they differ |
| Whether to publish pre-release docs | Yes, unlisted, behind an explicit URL |
| How long old versions live | Supported releases plus one |
| Whether old versions get fixes | Security and factual corrections only |
| Whether old versions are indexed | No; canonical to `latest` (a signal Google weighs, not a guarantee) |

That last row is the one that gets missed and the one with the most visible
consequence. Without canonical tags pointing at the current version, search
engines index all of them and readers arrive on 2.1 through a search result. It
is the same mechanism as the [preview indexing](preview-deployments.md) problem
and the same two-line fix.

### The banner too few add

A reader who lands on an old version from a search result has no idea they have
done so. Some hosts now do this for you: Read the Docs shows a notice on
non-stable versions when a stable version exists, configurable by project
admins. On a self-built site, nobody adds it unless someone decides to. A version banner on every non-latest page, saying which version this
is and linking to the current one, costs a template change and prevents the
single most common versioned-docs support ticket.

## Building it for real

The golden path deploys two versions of a one-page site. A real versioned site
carries several supported releases, takes corrections to all of them, retires
old ones and has to keep readers, search engines and AI tools on the right copy.
These are the questions a team has to answer, with the answer this guide would
give.

**Policy: which releases get their own docs?** Major and minor releases that
change documented behavior; never patch releases. Write the rule down with
engineering and link it from the version switcher. Version only the page types
in the reference table, and keep conceptual pages as a single unversioned copy
linked from every version.

**Corrections: how does a fix reach every affected version?** Fix the newest
version first, then backport in the same pull request or a linked one, the way
code fixes are backported. Use a label for "needs backport" and review it
weekly. If backports are routinely skipped, you have more live versions than you
can maintain, and the answer is fewer versions, not more discipline.

**Retirement: when does a version stop being published?** When the release
leaves support, plus one release, as the reference table suggests. Replace the
retired version with a static archive marked as unmaintained, or redirect it to
the oldest supported version. Announce the date in [release
notes](release-notes.md); see [content retirement](content-retirement.md).

**Defaults: what does a reader see first?** The latest stable release, never
pre-release docs. Publish pre-release docs at an explicit, unlisted URL with
`noindex`, the same treatment as a [preview deployment](preview-deployments.md).
Keep `latest` and `stable` as aliases so external links survive releases.

**Search engines: how do you keep old versions from outranking new ones?** Put a
canonical link to the matching page in the current version on every old page
where one exists, add a visible banner, and exclude retired versions from the
sitemap. Accept that canonical tags are a signal rather than a guarantee, and
check search results for your top queries after each release.

**Site search and AI: which version answers a question?** Scope site search to
the version the reader is on, with a way to widen it. For [RAG](rag.md) and
[llms.txt](llms-txt.md), index the supported versions with the version as
[metadata](metadata.md) and default to latest, or index only latest if older
readers are rare. An assistant that mixes versions will give answers no single
release supports.

**Broken links: how do links behave across versions?** Make internal links
relative so they stay within a version. When a page is renamed in a new release,
add a redirect in that version and keep the old name in older ones. Run [link
checking](link-checking.md) against every published version, not just latest, at
least on a schedule.

**Build cost: how do you keep CI time flat as versions accumulate?** Rebuild
only the versions a change touches, and leave the rest deployed. Pin each
version's toolchain to what it was built with, so a theme upgrade does not break
an old version you are not editing. Prune versions on the published policy
rather than when the build gets slow.

**Ownership: who decides when to cut a version?** The release process, not the
docs team alone. Make cutting the docs version a step in the release checklist,
run by whoever tags the release; see [release readiness](release-readiness.md).
A version cut late means the first readers of a new release see the old docs.

## Explaining it to your team

**Lead with what to version rather than how.** "The mechanism is a directory
per release and a switcher, and every generator has it. The decision that
matters is what gets versioned: reference, defaults and install instructions
yes; conceptual explanation no, because five copies of an architecture overview
means four stale ones carrying a version number that implies somebody checked."

**The follow-up is often about cost**, and the measured answer is more
interesting than the guess. The duplication is almost entirely the theme, not
the content: I measured 99 percent of each version as webfonts, CSS and
JavaScript, with eleven kilobytes of HTML. It matters for clone and deploy
times rather than for storage.

**The tradeoff to name.** Versioning multiplies the maintenance surface
and gives you no mechanism for keeping the copies consistent. A fix to a
tutorial that applies to three supported versions is three pull requests, and
in practice it is one, applied to `latest`, with the other two quietly left
wrong. Anyone who says versioning is cheap has not maintained a correction
across four branches.

**One sharper point.** Old versions are indexable by default and will outrank
your current page for some queries, because they have had longer to accumulate
links. Canonical tags to the current version plus a banner on non-latest pages
is the fix, and on self-built sites few teams do either until a support ticket
arrives. Canonical tags are a strong signal to Google, not a command, so expect
them to reduce the problem rather than end it.

## Putting it into practice

**The work product.** A versioned site with aliases, a documented retirement
policy, canonical tags on old versions and a version banner.

**Three things to do, in order:**

1. Run the golden path and the measurement in step 3. The 99 percent figure is
   the thing to quote.
2. On any versioned docs site you can reach, check whether old versions carry a
   canonical tag or a banner. Usually neither.
3. Write the two-column table above for a product you know. The disagreements
   about which column a page belongs in are the valuable part.

**How to tell it is working.** Neither of this guide's
repositories is versioned, which the [demonstrated](../demonstrated.md) page
records, and for a single-version project versioning would be theater. What
travels is the measurement and the judgment table: knowing that the cost is
theme duplication and that the hard part is deciding what not to version.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Semantic Versioning 2.0.0](https://semver.org/), Tom Preston-Werner, undated.
  The short specification behind most release numbers. Read it to agree with
  engineering on which releases can share documentation.
- [mike](https://github.com/jimporter/mike), jimporter, GitHub repository,
  undated. The README for the MkDocs versioning tool in the golden path,
  including alias types, `versions.json` and the default-version redirect.
- [Versions](https://docs.readthedocs.com/platform/stable/versions.html), Read
  the Docs, undated. How a hosted platform maps Git branches and tags to
  versions, what `latest` and `stable` mean there, and how hidden versions
  behave.
- [Versioning](https://docusaurus.io/docs/versioning), Docusaurus documentation,
  Meta Open Source, last updated July 2026. The snapshot-per-version model, with
  the project's advice to keep few versions and to skip versioning when docs
  rarely change.
- [How to specify a canonical URL with rel="canonical" and other
  methods](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls),
  Google Search Central, updated July 2026. How Google weighs canonical signals
  across near-duplicate pages, which is the situation every versioned site
  creates.

## Related

- [Choosing a static site generator](static-site-generators.md), which decides the mechanism
- [Retiring content](content-retirement.md), what to do with versions you stop supporting
- [Crawlability](crawlability.md), why old versions need canonical tags
- [Single-sourcing](single-sourcing.md), the alternative to copying a page per version
