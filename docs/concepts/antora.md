---
title: Antora and AsciiDoc
summary: The generator built for documentation spread across many repositories, and the markup that has includes in the base language.
description: The generator built for documentation spread across many repositories, and the markup that has includes in the base language.
diataxis: explanation
audience: developer
concept: antora
tags: [dac, context]
---

# Antora and AsciiDoc

*The generator built for documentation spread across many repositories, and the markup that has includes in the base language.*

`context` · difficulty 2 · 3h

> Recognizing and maintaining Antora and AsciiDoc sites you inherit; rarely the choice for a new one.

**Prerequisites:** [Choosing a static site generator](static-site-generators.md)

## What it is

Two things usually named together. **AsciiDoc** is a markup language with one
reference implementation and a specification in progress, more capable than
Markdown and considerably more verbose.
**Antora** is a generator that assembles one documentation site from AsciiDoc
content living in *several Git repositories*, each at a chosen branch or tag.

That second part is its reason to exist, and it is the thing none of the other
three generators do.

## Overview

Large products rarely keep their documentation in one place. The core service
has a docs folder, the CLI has another, each SDK has its own, and each ships on
its own schedule. Readers still expect one site, one navigation, one search box
and links that work between all of it. Antora exists to solve that problem, and
AsciiDoc is the language it chose to solve it in.

**AsciiDoc is the older half of the pair.** It is a plain-text markup language
designed for technical documentation, converted by a processor into HTML, PDF,
EPUB, man pages or DocBook. Today that processor is almost always Asciidoctor,
and the language documentation says that until a specification is ratified, the
Asciidoctor implementation is what defines AsciiDoc. A working group at the
Eclipse Foundation is formalizing the language and building a compatibility kit,
so other implementations can be tested against the same rules.

**Antora is the newer half, built for AsciiDoc.** It comes from OpenDevise and
describes itself as a static site generator for technical writers. Its design is
docs as code taken literally: content stays in the repositories it describes,
and a separate playbook repository holds only configuration. Writers organize
content into a standard folder structure with a small descriptor file, and
Antora assembles the site.

**The unit is the component version.** A component is one body of documentation,
such as the CLI docs, and each Git branch or tag of it is a version. The
playbook lists the repositories and branches to pull, the UI bundle to apply and
where to publish. Navigation is assembled from each component's own nav files,
and cross-references name the component and version they point at, so a link
from one repository to another is checked at build time.

**This model makes [versioning](versioning.md) a consequence rather than a
feature.** Because a version is a branch, a fix to the 2.x docs is a commit to
the 2.x branch, made by the team that owns it, reviewed with the code.
Docusaurus copies a frozen folder per version; MkDocs with `mike` builds and
stores each version separately. Antora rebuilds every version from source on
every run, which keeps old versions correct when shared UI or links change.

**AsciiDoc gives Antora the reuse it needs.** Includes, attributes and
conditional content are in the base language, as the golden path measures, so
[single-sourcing](single-sourcing.md) does not depend on a plugin. Antora
extends includes across components, so a shared prerequisites page or a code
sample from the source tree can appear in several places.

**The costs are people and ecosystem, not capability.** AsciiDoc is more verbose
than [Markdown](markdown.md), fewer contributors know it, and editors, linters
and AI tools support it less well. Antora's UI is a separate bundle built with
its own toolchain, so changing the look of the site is front-end work. Pulling
many repositories makes builds slower and adds Git credentials to CI. For one
repository and one product, all of that buys little.

**Against the alternatives, it owns one niche.** [Docusaurus](docusaurus.md),
[MkDocs](mkdocs.md) and [Sphinx](sphinx.md) assume the docs live in one
repository, and multi-repository setups on them rely on submodules or sync
scripts. Commercial documentation platforms solve aggregation with a hosted
editor, at the price of moving content away from the code. Antora keeps the
content next to the code and the aggregation in configuration.

**For documentation work, the reason to know it is the shape of the problem.**
When docs are scattered across repositories and teams, there are three options.
Consolidate into one repository, aggregate with a tool like Antora, or federate
separate sites under a shared [information
architecture](information-architecture.md). Antora is the strongest answer to
the second, and knowing its model helps you judge the other two.

## How this applies to your role

Rarely directly, and the line at the top of this page says so. This page is
`context` tier for two reasons.

The first is recognition. AsciiDoc shows up in enterprise and Java-adjacent
documentation estates, and in the Red Hat ecosystem in particular, so you will
meet it if you work across a large organization's content.

The second is more useful. Antora solves the one problem that genuinely has no
good answer in [MkDocs](mkdocs.md), [Sphinx](sphinx.md) or [Docusaurus](docusaurus.md): documentation that lives next to
the code in a dozen repositories and has to publish as one coherent site with
one navigation and one search index. If you are ever asked how you would do
that, Antora is the usual answer, and knowing it exists is worth more than fluency in
its configuration.

## The golden path

Convert a page that uses the features Markdown needs extensions for, and see
which ones AsciiDoc has in the base language. About twenty minutes. The honest
limits of what was executed here are stated at the end.

**Step 1: a page using six constructs**

````bash
mkdir -p adoc-demo/shared && cd adoc-demo
npm init -y >/dev/null && npm install @asciidoctor/core@3.0.4

cat > sample.adoc <<'EOF'
= Widget Guide
:toc:
:widget-version: 2.4

== Install

Requires version {widget-version} or later.

[NOTE]
====
An admonition with a block body.
====

include::shared/prereqs.adoc[]

[source,python]
----
client = Client()
client.retry(times=5)
----

See <<configure>> and the xref:other.adoc#section[other page].

[#configure]
== Configure

.A table with a title
|===
| Option | Default

| retry
| 5
|===
EOF

printf 'You need Python 3.10 or later.\n' > shared/prereqs.adoc
````

An attribute used as a variable, an admonition with a block body, a file
include, a highlighted source block, an internal cross-reference, and a titled
table.

**Step 2: convert it with no extensions configured**

```javascript
// t.cjs
const asciidoctor = require('@asciidoctor/core')()
const html = asciidoctor.convertFile('sample.adoc',
  { to_file: false, safe: 'unsafe', standalone: false })

const checks = {
  'attribute substituted': html.includes('2.4'),
  'admonition block':      html.includes('admonitionblock'),
  'include resolved':      html.includes('Python 3.10'),
  'source block':          html.includes('language-python'),
  'internal xref':         html.includes('#configure'),
  'table with title':      html.includes('tableblock'),
}
for (const [k, v] of Object.entries(checks)) {
  console.log('  ' + k.padEnd(24) + (v ? 'yes' : 'NO'))
}
```

```
  attribute substituted   yes
  admonition block        yes
  include resolved        yes
  source block            yes
  internal xref           yes
  table with title        yes
```

All six, with no extensions enabled. Compare that with the
[Markdown](markdown.md) result, where five constructs produced five different
answers across five implementations and every one of them was an extension.

The two to notice are **includes** and **attributes**. Those are
[single-sourcing](single-sourcing.md) primitives in the base language: content
reuse and variable substitution without a plugin, a convention or a
preprocessor. In Markdown both require tooling, and the tooling differs per
generator.

**Step 3: understand the thing Antora adds**

Antora's unit is a **component version**: a named documentation component at a
specific version, sourced from a Git repository and branch. The playbook names
the sources:

```yaml
# antora-playbook.yml
content:
  sources:
    - url: https://github.com/example/widget-core
      branches: [main, v2.x]
      start_path: docs
    - url: https://github.com/example/widget-cli
      branches: [main]
      start_path: docs
output:
  dir: ./build/site
```

One site, two repositories, three branches, and cross-references that resolve
*across* them. `xref:widget-cli:install.adoc` from a page in `widget-core`
resolves to a page in a different repository, and Antora fails the build if it
cannot be found.

**What was and was not executed here.** Steps 1 and 2 ran, with
`@asciidoctor/core` 3.0.4, and the six results are measured. Step 3 was not
executed: a real multi-repository Antora build needs published Git sources
rather than local directories. The playbook above is the shape of the configuration, not a
verified run, and this page says so rather than implying otherwise.

**What you built.** One page converted with no extensions configured, which
shows which of AsciiDoc's advantages are in the base language, measured rather
than claimed, and where the honest limit of this exercise sits.

## Reference

### AsciiDoc against Markdown, on capability

| Construct | AsciiDoc | Markdown |
|---|---|---|
| Includes | Base language | Per-generator plugin |
| Attributes and substitution | Base language | Front matter plus templating |
| Admonitions with block bodies | Base language | Extension, per-tool syntax |
| Tables with titles, spans, formatting | Base language | Extension, limited |
| Cross-references by id | Base language | Link to a generated anchor |
| Conditional content | Base language, `ifdef` | Not available |
| A specification | In progress; until ratified, Asciidoctor defines the language | CommonMark, plus dialects |
| Contributor familiarity | Low | High |
| Tooling ecosystem | Small | Very large |

The capability column is one-sided, and it does not settle the question.
Familiarity and ecosystem decide most real projects, which is why AsciiDoc
remains a minority choice despite being the better language.

### What Antora is for

| Problem | Antora's answer |
|---|---|
| Docs in many repositories, one site | Component versions from multiple Git sources |
| Each repository ships on its own schedule | Per-branch, per-tag content |
| Cross-repository references | Typed xrefs, resolved and checked at build |
| One navigation across all of it | A per-component nav, assembled |
| Versioned docs | Versions are branches, not a plugin |

### When to choose it, and when not

| Choose Antora | Do not |
|---|---|
| Content lives in many repositories and must publish as one site | It is one repository |
| Versions map to branches or tags already | A new project with no AsciiDoc |
| The organization already writes AsciiDoc | Contributors need to start today |
| Java or Red Hat ecosystem conventions | You need interactive components |

### If you have one repository and want includes

You do not need Antora. You need
[single-sourcing](single-sourcing.md) in whatever generator you already have:
a snippet include plugin on MkDocs, `.. include::` on Sphinx, or [MDX](mdx.md) imports on
Docusaurus. Reaching for Antora to get includes is a large change for a small
feature.

## Building it for real

The golden path converts one AsciiDoc page and shows a playbook it did not run.
A real Antora site pulls from many repositories owned by different teams, builds
every version on every run and has to keep working when one of those
repositories breaks. These are the questions a team has to answer, with the
answer this guide would give.

**Ownership: who owns the playbook and the UI?** One docs platform team, in a
playbook repository that contains no content. Component teams own their content
and its `antora.yml`, and nothing else. Changes to the list of sources or to the
UI bundle go through the platform team, because they affect every component at
once.

**Private repositories: how does CI get access?** With a read-only token or
deploy key scoped to the content repositories, stored as a CI secret and passed
through Antora's Git credential settings. Never put credentials in the playbook.
Rotate the token on a schedule, and fail the build loudly when a source cannot
be fetched rather than publishing a site with a component missing.

**Triggers: when does the site rebuild?** On a merge to any branch that the
playbook lists, and on a schedule as a backstop. Use a webhook or a small CI job
in each content repository that triggers the playbook build. A docs fix should
not wait for an unrelated repository to change; see [documentation
CI](documentation-ci.md).

**Failure: what happens when one component breaks the build?** It should block
publishing, and the error should name the component and branch. Give each
content repository its own validation job that runs Asciidoctor and checks xrefs
against the published site, so most errors are caught in the owning team's pull
request. Keep the last good site live until a fixed build passes.

**Versions: which branches stay in the playbook?** Only supported versions. List
branches explicitly rather than with wide patterns, so a stray branch never
publishes. When a version reaches end of life, remove it from the playbook and
leave a static archive or a redirect; see [versioning](versioning.md) and
[content retirement](content-retirement.md).

**Build time: how do you keep a many-repository build fast?** Cache the fetched
repositories between runs, and fetch updates rather than cloning fresh. Use a
shallow fetch depth where history is not needed. For pull-request previews,
build only the component being changed against the published versions of the
others; see [preview deployments](preview-deployments.md).

**Contributors: how do engineers who know Markdown write AsciiDoc?** Give them a
one-page cheat sheet of the constructs your site uses, editor support for
preview, and a template for a new page. Lint the AsciiDoc in CI with the same
rules as the [style guide](style-guide.md). Do not allow a second markup
language into the components; mixed formats undo the point of the shared
toolchain.

**Machine readers: what do search and AI tools get?** Antora produces HTML, so
index the published site rather than the AsciiDoc source, which uses includes
and attributes that a naive reader will not resolve. If you need source-level
text for a [RAG](rag.md) pipeline, render each page with Asciidoctor first.
Check how your search tool handles versions, so readers are not shown an old
version's answer.

## Explaining it to your team

**Lead with the multi-repository problem, because that is the only reason to
choose it.** "Antora is the answer when documentation lives next to the code in
a dozen repositories and has to publish as one site with one navigation and
cross-references that resolve between them. None of the other generators do
that, and the common workarounds, submodules or a sync script, are worse."

**The follow-up is whether you would pick AsciiDoc for a new project**, and the
honest answer is usually no. It is the more capable language, and contributor
familiarity and tooling ecosystem decide most projects. Say both halves.

**The tradeoff to name.** Adopting AsciiDoc costs you the Markdown
ecosystem: fewer editors and preview tools, a smaller set of linters, and
contributors who need to learn a syntax they do not already know. On a project
where most content comes from engineers writing occasionally, that friction is
the dominant cost and it outweighs the capability gain.

**One sharper point.** Includes and attributes being in the base language is a
bigger deal than it sounds, because it means single-sourcing is portable. In
Markdown, content reuse is always a per-generator plugin, so a corpus that
relies on it is locked to that generator. In AsciiDoc the reuse mechanism
travels with the content.

## Putting it into practice

**The work product.** Realistically, none. This is a recognition-and-judgment
concept, and the deliverable is being able to answer the multi-repository
question without reaching for submodules.

**Three things to do, in order:**

1. Run steps 1 and 2. Twenty minutes, and the six-for-six result is the thing
   worth remembering about the language.
2. Write down how you *would* publish one site from five repositories using
   your current generator. The awkwardness of that answer is Antora's argument.
3. Find an AsciiDoc page in the wild, a Red Hat or Spring doc, and read its
   source. Recognition is most of what this concept is for.

**How to tell it is working.** Saying plainly which parts
you have run. Steps 1 and 2 are measured here with `@asciidoctor/core` 3.0.4;
the Antora playbook is not, because a real build needs remote Git sources. Someone who separates
those two things, in a design review or a recommendation, is more trustworthy
than one who presents a configuration file as experience.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Antora Documentation](https://docs.antora.org/antora/latest/), OpenDevise and
  contributors, version 3.2, undated. The official documentation, starting from
  the project's own summary of what it does and how content, playbook and UI fit
  together.
- [Antora Playbook
  Introduction](https://docs.antora.org/antora/latest/playbook/), OpenDevise and
  contributors, version 3.2, undated. What a playbook controls, why it lives in
  its own repository, and where the Git credential, cache and fetch settings are
  documented.
- [AsciiDoc Language
  Documentation](https://docs.asciidoctor.org/asciidoc/latest/), Asciidoctor
  project, undated. The reference for the language as Asciidoctor implements it,
  and the draft that the Eclipse standardization effort starts from.
- [AsciiDoc Working Group](https://asciidoc-wg.eclipse.org/), Eclipse
  Foundation, undated. The vendor-neutral group writing the AsciiDoc
  specification and its compatibility kit, with its current plan and status.

## Related

- [Choosing a static site generator](static-site-generators.md), where this sits among the four
- [Single-sourcing](single-sourcing.md), which AsciiDoc does natively
- [Versioned documentation](versioning.md), which Antora treats as branches
- [Markdown and its dialects](markdown.md), the comparison in step 2
