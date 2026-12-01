---
title: MDX
summary: Markdown that compiles to JavaScript, which moves some failures from build time to render time.
description: Markdown that compiles to JavaScript, which moves some failures from build time to render time.
diataxis: explanation
audience: developer
concept: mdx
tags: [dac, supporting]
---

# MDX

*Markdown that compiles to JavaScript, which moves some failures from build time to render time.*

`supporting` · difficulty 2 · 3h

> Authoring pages that mix Markdown with components, inside a docs-as-code workflow with CI.

**Prerequisites:** [Markdown and its dialects](markdown.md)

**Leads to:** [Docusaurus](docusaurus.md)

## What it is

Markdown with JSX in it. You can import a component and use it as a tag inside
prose, which makes interactive examples, tabbed code blocks and live API
playgrounds possible in a documentation page.
Which [static site generator](static-site-generators.md) you use decides whether it is available at all.

The fact that matters more than the syntax: **MDX does not compile to HTML. It
compiles to a JavaScript module.** Everything else on this page follows from
that, including the one genuinely dangerous property.

## Overview

Markdown is good at prose and bad at anything that needs to behave. A tabbed set
of code samples, a live request builder or a chart that reads from data cannot
be written in Markdown, so teams used to paste HTML into pages or build those
parts outside the docs. MDX solves that by letting a page import a component and
use it as a tag inside ordinary prose, with the full power of a JavaScript
framework behind it.

**It started as a way to put JSX into Markdown and grew into a compiler.** The
project's own documentation dates the format to 2018 and credits John Otander
and Titus Wormer. MDX 2, in early 2022, was a rewrite: it made the parser follow
CommonMark, started evaluating braces as JavaScript expressions, and dropped
indented code blocks so that components could be nested by indentation. MDX 3,
in late 2023, was a smaller step that raised the Node.js minimum and modernized
the output.

**The format has four parts layered on Markdown.** CommonMark covers the prose.
JSX covers components and HTML-like tags. Expressions in braces put JavaScript
values into the text, such as a version number. Import and export statements
bring components and data into the page. Anything beyond CommonMark, such as
tables, front matter or math, comes from plugins, so two MDX sites can accept
different syntax.

**Everything follows from the compilation target.** An MDX file becomes a
JavaScript module that exports a component, and the page is whatever that
component renders. That is why the golden path finds the compiler accepting an
undefined component and emitting a runtime guard. It is also why some ordinary
Markdown fails: JSX replaces HTML, so an HTML comment is a syntax error, and an
angle-bracket autolink looks like a malformed tag. Bare `{` and `<` characters
in prose have to be escaped for the same reason.

**The alternatives each give up something different.** Plain
[Markdown](markdown.md) with fenced directives or shortcodes, as in
[MkDocs](mkdocs.md) extensions, gives a fixed set of rich blocks without a
JavaScript toolchain. [reStructuredText](restructuredtext.md) and AsciiDoc have
directives and macros that extend the format inside the generator, with stronger
semantics and weaker interactivity. Markdoc, from Stripe, keeps tags declarative
rather than executable, which trades power for safety and portability. MDX is
the most flexible of these, and the only one where a page is a program.

**Its limits are the costs of that flexibility.** The corpus becomes code:
reviewers read JSX, components need owners, and upgrades of the compiler or the
component library touch content. Pages tied to a component library cannot move
to another [static site generator](static-site-generators.md) without a rewrite.
Machine readers, whether a search indexer or a [chunking](chunking.md) pipeline,
see either component source or whatever the component rendered, and neither is
as clean as prose.

**MDX is usually met through a generator.** [Docusaurus](docusaurus.md) treats
it as the native page format, and other React and Vue site builders support it.
The generator decides much of the behavior that matters: which plugins are on,
which components are provided to every page without an import, and whether the
build renders pages or only compiles them.

**For documentation work, the question is what share of the corpus needs to
behave.** A developer portal with interactive examples on a few dozen pages gets
real value from MDX, and the rest of its pages can stay plain Markdown under the
same generator. A corpus where every page is a component tree has traded
portability and machine readability for a look. The useful policy is that facts
live in prose, and components add interaction around them.

## How this applies to your role

You meet it as an alternative to Markdown. In practice that means the
documentation estate includes a React-based generator, almost certainly
[Docusaurus](docusaurus.md), and you are maintaining pages that are partly
code.

The judgment that matters is understanding the costs. MDX is
genuinely better for a developer-facing site that needs interactive examples,
and with a compiler alone it can move a class of error from your build into
your reader's browser; whether it does depends on the generator, as step 4
shows. An
engineer who has only read about it tends to describe the first half.

## The golden path

Compile six inputs and find out which ones MDX accepts. About twenty-five
minutes. Two of the failures are ordinary Markdown.

**Step 1: a compiler, and nothing else**

```bash
mkdir -p mdx-demo && cd mdx-demo
npm init -y >/dev/null
npm install @mdx-js/mdx@3.1.0
```

Note that `require('@mdx-js/mdx')` fails: the package is ESM-only, so the
examples below use `.mjs` and top-level `await`.

**Step 2: ask it about six inputs**

```javascript
// t.mjs
import { compile } from '@mdx-js/mdx'

const cases = {
  "undefined component": '# Hi\n\n<Note>body</Note>\n',
  "literal brace":       'Set it to {retry} in the config.\n',
  "less-than in prose":  'Use a value < 5 for safety.\n',
  "html comment":        '<!-- a note -->\n\nText.\n',
  "autolink-ish":        'Mail <a@b.com> for help.\n',
  "plain markdown":      '# Title\n\n| a | b |\n|---|---|\n| 1 | 2 |\n',
}
for (const [name, src] of Object.entries(cases)) {
  try {
    const out = String(await compile(src))
    console.log(`  OK    ${name.padEnd(22)} -> ${out.length} bytes of JS`)
  } catch (e) {
    console.log(`  FAIL  ${name.padEnd(22)} -> ${e.message.split('\n')[0].slice(0, 70)}`)
  }
}
```

```bash
node t.mjs
```

```
  OK    undefined component    -> 871 bytes of JS
  OK    literal brace          -> 514 bytes of JS
  OK    less-than in prose     -> 487 bytes of JS
  FAIL  html comment           -> Unexpected character `!` (U+0021) before name
  FAIL  autolink-ish           -> Unexpected character `@` (U+0040) in name
  OK    plain markdown         -> 648 bytes of JS
```

Read the two failures first. **An HTML comment is not valid MDX**, and neither
is an angle-bracket autolink. Both are ordinary, legal Markdown. If you migrate
a Markdown corpus to MDX, every `<!-- -->` in it breaks the build, and comments
are exactly the thing writers leave behind in draft pages.

Note also that "bytes of JS" is not a figure of speech. The output is a
JavaScript module, which is the point of step 3.

**Step 3: the dangerous one**

`<Note>body</Note>` compiled successfully, and `Note` was never defined or
imported. Look at what the compiler emitted:

```javascript
// t3.mjs
import { compile } from '@mdx-js/mdx'
const out = String(await compile('# Hi\n\n<Note>body</Note>\n'))
for (const line of out.split('\n')) {
  if (/Note|_missingMdxReference|components/.test(line)) {
    console.log('  ', line.trim().slice(0, 96))
  }
}
```

```
   const _components = {
   ...props.components
   }, {Note} = _components;
   if (!Note) _missingMdxReference("Note", true);
   children: [_jsx(_components.h1, {
   }), "\n", _jsx(Note, {
   function _missingMdxReference(id, component) {
```

The compiler succeeded and emitted a **runtime** guard. `_missingMdxReference`
throws when the page renders, not when it compiles. So compiling MDX is not
sufficient to know a page works.

**Step 4: find out whether that actually reaches readers**

The obvious conclusion is that a typo'd component produces a green build and a
page that crashes in the reader's browser. Test it rather than asserting it,
because it depends entirely on what your generator does after compiling.

Put the same undefined component into a [Docusaurus](docusaurus.md) site and
build:

````bash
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

Caught, with the component named. Docusaurus does static site generation, which
means it **renders every page during the build**, so the runtime guard fires at
build time after all.

So the honest statement is narrower than the obvious one. The compiler defers
the error; a generator that pre-renders converts it back into a build failure.
The risk is real for any pipeline that compiles MDX without rendering it, or
that renders only in the browser, and it is not a problem on a conventional
Docusaurus build.

**What you built.** A compiler run over six inputs and a render check. MDX
rejects two common Markdown constructs outright, and
whether an undefined component is a build error or a reader-facing crash
depends on your generator rather than on MDX. Check which yours does rather
than assuming.

**Step 5: so what is the gate**

If your generator pre-renders, the build is your render check and you need
nothing extra. If it does not, you need one: a production build plus a crawl of
the output, or a check that every component referenced in the corpus exists in
your library. The question to answer for your own pipeline is simply whether
`build` renders pages or only compiles them.

## Reference

### What MDX buys

| Capability | Why you would want it |
|---|---|
| Components in prose | Tabs, interactive examples, API playgrounds |
| Imports | Share a snippet or a diagram across pages |
| Expressions and props | Inject version numbers or config at build time |
| Full React ecosystem | Charts, embeds, live editors |

### What it costs

| Cost | Detail |
|---|---|
| Component errors defer to render | The compiler passes them; only a pre-rendering generator catches them |
| Two Markdown constructs break | HTML comments and angle-bracket autolinks |
| The corpus is now code | Reviewers need to read JSX; linting is a JS concern |
| Toolchain weight | Node, a bundler, and a dependency tree to maintain |
| Machine readability drops | A page full of components is hard to [chunk](chunking.md) |
| Portability | Pages are tied to your component library, not just a generator |

The machine-readability cost deserves attention in an AI-ready corpus. A
retrieval pipeline that reads your source gets `<Tabs><TabItem ...>` rather
than prose, and one that reads your HTML gets whatever the component rendered.
Either way, content expressed as components is harder to
[make agent-ready](agent-ready-content.md) than content expressed as text.

### Migrating Markdown to MDX

| Construct | Fate |
|---|---|
| `<!-- comment -->` | Build error; convert to `{/* comment */}` |
| `<a@b.com>` autolink | Build error; write a normal link |
| Raw HTML with attributes | Often needs JSX attribute names, `className` not `class` |
| `{` in prose | Parsed as a JavaScript expression since MDX 2; escape it as `\{` |
| Unclosed HTML tags | Build error; JSX requires closure |

The first two are the ones that will actually bite you, and both are verified
above rather than inherited from a migration guide.

### When to choose it

| Choose MDX | Stay on Markdown |
|---|---|
| The site needs interactive examples | The content is prose and code samples |
| You already run a React site | You have no JavaScript toolchain |
| A component replaces copy-pasted boilerplate on many pages | Pages are mostly unique |
| Your audience is front-end developers | Your audience is anyone else |

## Building it for real

The golden path compiles six strings and builds one page. A real MDX corpus has
hundreds of pages, a component library that changes, writers who are not React
developers and machine readers that need text. These are the questions a team
has to answer, with the answer this guide would give.

**File extensions: should every page be MDX?** No. Keep pages as `.md` unless
they use a component, and make `.mdx` the exception that a reviewer notices.
Most integrations treat the two extensions differently, so plain pages stay
plain Markdown, escape no braces and remain portable. The share of `.mdx` files
is a direct measure of your lock-in.

**Components: what belongs in the shared library?** Only components that more
than a few pages need, each with an owner, a documented interface and an example
page. One-off components written inline in a page are a review risk and should
be rare. Provide common components to every page through the generator rather
than through imports, so a rename is one change rather than hundreds.

**Validation: how do you catch errors before readers do?** Make CI build and
render every page, not just compile it; see [documentation
CI](documentation-ci.md). If your generator does not pre-render, add a check
that every capitalized tag in the corpus exists in the component library. Run
[prose linting](prose-linting.md) with an MDX-aware parser, because a Markdown
linter misreads JSX.

**Migration: how do you move a Markdown corpus to MDX?** Do not convert files
that do not need components. For those that do, run a script that finds HTML
comments, autolinks, indented code blocks and bare braces and angle brackets,
fix them in one reviewed change, and build. Treat it as a [content
migration](content-migration.md), with a before and after comparison of rendered
pages.

**Upgrades: what happens when MDX or the component library changes?** Both are
content changes. Pin the MDX version through the generator and upgrade on a
branch with a [preview deployment](preview-deployments.md). When a component's
interface changes, keep the old props working for a release, find every use with
a search, and migrate them in one change.

**Writers: who can edit an MDX page?** Anyone, if the components are documented
and the build fails loudly. Give writers a short page of the available
components with copyable examples, and put that page in the [style
guide](style-guide.md). Do not expect writers to debug a JSX parse error; make
the CI message point at the line.

**Machine readers: what does an agent or a RAG pipeline see?** Decide it
deliberately. Either render pages and extract text from the HTML, or export a
plain Markdown version with components replaced by their text content. Keep
facts in prose, not in component props, so they survive extraction; see
[agent-ready content](agent-ready-content.md).

**Security: can a page run arbitrary code?** Yes, so MDX from untrusted authors
must never be compiled in a trusted build. Contributions from outside the team
go through review like code. If you need user-authored rich content, use a
declarative format whose tags cannot execute.

## Explaining it to your team

**Lead with the compilation target.** "MDX compiles to a JavaScript module
rather than to HTML, and that is the root of everything. It buys components in
prose, and it makes an undefined component a render-time error rather than a
compile-time one."

**The follow-up is how you would gate it**, and this is where the obvious
answer is wrong. The compiler emits a runtime guard, so compiling is not
enough; but Docusaurus does static site generation, so it renders every page
during the build and the error comes back as a build failure naming the
component. I verified both halves. The gate you need therefore depends on your
generator: if it pre-renders, the build *is* your render check, and if it does
not, you need a crawl of the output or a component-reference check against your
library.

**The tradeoff to name.** Components reduce duplication and increase
coupling. Every page using `<Tabs>` is now tied to your component library, so
a refactor of that component is a change to hundreds of pages, and the pages
cannot move to another generator without a rewrite. On a corpus you expect to
keep for a decade, that is a real bet.

**The correction worth volunteering.** The widely repeated claim is that MDX
turns component typos into reader-facing crashes. That is true of the compiler
and false of a normal Docusaurus build, which pre-renders and fails. Saying so
unprompted is a better signal than repeating the scare, because it shows you
tested the pipeline rather than the format.

**One sharper point.** An MDX corpus is harder to make machine-readable. Source
consumers see JSX instead of prose, HTML consumers see whatever rendered, and
both are worse inputs to [chunking](chunking.md) than plain Markdown. If the
same organization is asking for both MDX and agent-ready content, that tension
is worth naming out loud, because it is real and most people miss it.

## Putting it into practice

**The work product.** Less a repository than a written understanding of the failure distribution. If you do build something, the valuable piece is the
component-reference check.

**Three things to do, in order:**

1. Run the golden path. Steps 2 and 3 are both surprises, and step 3 is the
   one to remember.
2. Grep a Markdown corpus for `<!--`. That count is the size of your MDX
   migration's first obstacle.
3. On any MDX site you can reach, find out whether CI renders the pages or only
   compiles them. If it only compiles, undefined components reach readers.

**How to tell it is working.** Neither of this guide's
repositories uses MDX, and the [demonstrated](../demonstrated.md) page counts it
among the concepts declined, because adopting it here would be for show. What travels is the pair of measurements and the correction between them. The
compiler emits `if (!Note) _missingMdxReference("Note", true)`, a runtime
guard, so compiling proves nothing. A Docusaurus build of the same page exits
1 with `Expected component 'NoSuchComponent' to be defined`, because static
site generation renders every page. Both are checkable in minutes, and
the correction between them is the point: the first measurement supported the
claim that an undefined component reaches readers, and the second showed that
is false for any generator that pre-renders. The page says what the compiler
does and what a build does, separately, because conflating them is how the
wrong advice gets published.

## Further reading

Each source was opened and checked on 30 November 2026.

- [What is MDX?](https://mdxjs.com/docs/what-is-mdx/), John Otander and Titus
  Wormer, MDX documentation, 2018, modified 2025. The project's own description
  of the format, including the list of Markdown features MDX does not support.
  Read it before any migration.
- [Troubleshooting MDX](https://mdxjs.com/docs/troubleshooting-mdx/), Titus
  Wormer, MDX documentation, 2021, modified 2025. The common compile errors,
  grouped by cause, with the fix for each. Useful as the reference to link from
  a CI failure message.
- [MDX 2](https://mdxjs.com/blog/v2/), Titus Wormer, MDX blog, 2022. The
  announcement of the rewrite that defines the current syntax, including
  evaluated expressions and the end of indented code blocks.
- [MDX 3](https://mdxjs.com/blog/v3/), Titus Wormer, MDX blog, 2023. The smaller
  release that most current generators are built on, with its breaking changes
  listed.

## Related

- [Markdown and its dialects](markdown.md), what MDX extends and what it breaks
- [Docusaurus](docusaurus.md), the generator whose build catches the component error
- [Chunking strategies](chunking.md), why a corpus of components is harder to retrieve from
- [Agent-ready content](agent-ready-content.md), the cost MDX imposes on machine readers
- [Code-sample validation](code-sample-validation.md), the check that compiling alone does not give you 