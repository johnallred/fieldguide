---
title: Localization and translation pipelines
summary: Segmenting Markdown for translators, protecting what must not be translated, and verifying it came back intact.
description: Segmenting Markdown for translators, protecting what must not be translated, and verifying it came back intact.
diataxis: how-to
audience: developer
concept: localization
tags: [dac, supporting]
---

# Localization and translation pipelines

*Segmenting Markdown for translators, protecting what must not be translated, and verifying it came back intact.*

`supporting` · difficulty 3 · 4h

> Getting content translated and keeping translations in step with the source as it changes.

**Prerequisites:** [Content models](content-model.md), [Single-sourcing and content reuse](single-sourcing.md)

## What it is

The pipeline that gets documentation translated and keeps the translations in
sync as the source changes. Mechanically: segment the source into translatable
units, protect the parts that must not be translated, send the units out, get
them back, verify them, and rebuild.
A [style guide](style-guide.md) with a controlled terminology list is what makes translation consistent, because translators work from it.

The reason it is difficulty 3 is that almost all of the difficulty is in
segmentation and protection, both of which are decisions about your content
model. Translation itself is somebody else's job.

## Overview

Documentation written in one language reaches only the readers of that language,
and for a product sold worldwide that is a hard limit on adoption and support.
Localization removes the limit by producing versions of the docs for other
languages and regions. The difficult part is not translating once; it is keeping
many languages correct while the source changes every week.

**Two terms carry the field, and they name different jobs.** The W3C defines
localization (l10n) as adapting content to a locale's language and conventions,
including dates, numbers, sorting and sometimes design. Internationalization
(i18n) is preparing content and software so that localization is easy, and it
involves no translation at all. Its own guidance is that building
internationalization in early is far cheaper than retrofitting it, which matches
this page's claim that the content model decides the cost.

**A translation pipeline has the same stages wherever it runs.** Extraction
turns source pages into segments, the units a translator works on. Protection
replaces code, links and markup with placeholders. Exchange sends segments to
translators or a translation management system and receives them back, usually
in a standard format such as gettext catalogs or XLIFF, an OASIS standard built
for lossless interchange between tools. Verification checks the returned
segments, and the build reassembles them into pages per language.

**Generators take different positions on where segments come from.**
[Sphinx](sphinx.md) has the most mature workflow: its gettext builder extracts
every paragraph as a message, translators work in `.po` catalogs, and Sphinx
warns when a translation's cross-references do not match the source.
[Docusaurus](docusaurus.md) translates whole documents rather than sentences, to
keep context, plus JSON files for interface labels. Each approach trades the
reuse of segment-level memory against the context of a full page.

**Translation memory and segment hashing make it sustainable.** A translation
memory stores previous translations and reuses them when a segment is unchanged,
so only new or edited text costs money. A hash per segment marks which
translations are stale after a source edit. Without those two mechanisms, every
change to a page reopens the whole page in every language.

**Machine translation changed the economics, not the pipeline.** Neural machine
translation and large language models now produce usable first drafts cheaply,
and many teams use them with human post-editing for important pages. The
segments, placeholders and checks stay the same, because a model drops or
mangles placeholders just as a person can. What changes is which pages justify a
human, and how fast a new language can launch.

**The alternatives are narrower scope.** Many teams translate only the
highest-traffic pages, such as [quickstarts](quickstarts.md) and installation,
and leave reference in English. Others rely on readers using browser
translation, which costs nothing and fails on code, terminology and layout.
Choosing which pages to localize is a [prioritization](docs-prioritization.md)
decision, and [docs analytics](docs-analytics.md) by country and language should
drive it.

**Its limits come from the source.** Text in screenshots, sentences built from
fragments, inconsistent terminology and inline HTML all multiply in cost per
language. Text expansion breaks fixed layouts; the W3C's material on text size
shows that short strings such as labels can more than double in length, far
beyond the average for full sentences. Right-to-left scripts need layout built
with logical properties from the start.

**For documentation work, localization is the clearest test of whether a corpus
is well built.** Controlled [terminology](terminology-drift.md), a [content
model](content-model.md) with whole sentences, and
[single-sourcing](single-sourcing.md) that reuses complete units all pay off in
every language. A team that plans for localization from the start writes better
English docs along the way.

## How this applies to your role

You may never run a localization pipeline yourself. The case for knowing it is
that localization is the most unforgiving test of a content model that exists.

A corpus with inconsistent structure, inline HTML, text baked into screenshots
and sentences that assemble themselves out of fragments can be published in
English indefinitely. Try to translate it and every one of those becomes a cost
multiplied by the number of languages. Teams routinely discover their content
model is broken only when the localization bill arrives.

So it belongs in this category as the stress test. If your corpus localizes
cleanly, it is well modeled.

## The golden path

Extract translatable segments from a real Markdown page, break it the way
everybody breaks it first, and verify the round trip. About thirty-five
minutes.

**Step 1: a page with the usual hazards**

````bash
mkdir -p l10n-demo && cd l10n-demo
pip install --quiet polib

cat > page.md <<'EOF'
---
title: Rotate a key
summary: How to rotate an access token.
---

# Rotate a key

Run `widget keys rotate` to replace the current token.

The command prints the new token. See [the configuration guide](configure.md).

!!! warning
    The old token stops working immediately.
EOF
````

Four hazards in thirteen lines: front matter with translatable values, an inline
code span that must survive untouched, a link whose text is translatable and
whose target is not, and an admonition whose marker is syntax and whose body is
prose.

**Step 2: segment and protect**

```python
# extract.py, excerpt: the protection step. The segmenter that walks page.md
# and prints the segments below is not shown.
import itertools
import re

PROTECT = [
    (re.compile(r"`[^`\n]+`"), "CODE"),
    (re.compile(r"\]\(([^)\s]+)\)"), "LINK"),   # this one is wrong; see step 3
]


def protect(s):
    counter = itertools.count(1)
    kept = {}
    for pattern, label in PROTECT:
        def sub(m, label=label):
            key = f"{{{label}{next(counter)}}}"
            kept[key] = m.group(0)
            return key
        s = pattern.sub(sub, s)
    return s, kept
```

```bash
python3 extract.py
```

```
extracted 5 segment(s); 2 protected span(s)
  [heading   ] Rotate a key
  [sentence  ] Run {CODE1} to replace the current token.
  [sentence  ] The command prints the new token.
  [sentence  ] See [the configuration guide{LINK1}.
  [admonition] !!! warning
    The old token stops working immediately.
```

**Step 3: read the output properly, because two segments are broken**

Look at the fourth segment: `See [the configuration guide{LINK1}.` The opening
bracket has no closing bracket. The placeholder swallowed it, because
`\]\(([^)\s]+)\)` matches the `]` as well as the parenthesized URL.

A translator receiving that has been handed malformed Markdown and no way to
know where the link text ends. The fix is a lookbehind, so the `]` stays in the
segment:

```python
re.compile(r"(?<=\])\(([^)\s]+)\)")
```

```
naive:   See [the configuration guide{LINK1}.
better:  See [the configuration guide]{LINK1}.
```

The fifth segment has the same class of problem from the other direction. The
admonition is one unit containing both `!!! warning`, which is syntax and must
not be translated, and the body, which must be. Split them:

```python
m = re.match(r"^(!!!\s+\w+.*?)\n(\s+)(.*)$", block, re.S)
# m.group(1) = '!!! warning'                     -> do not translate
# m.group(3) = 'The old token stops working...'   -> translate
```

Neither bug is exotic. Both are what happens when you write segmentation rules
against a few example pages, and both produce segments a translator cannot do
anything sensible with. **Segmentation quality is the whole job**, and the way
to check it is to read your own output as if you were the translator.

**Step 4: verify the round trip**

The returned translation, and the check that matters:

```python
src  = "Run {CODE1} to replace the current token."
de   = "Führen Sie {CODE1} aus, um das aktuelle Token zu ersetzen."
kept = {"{CODE1}": "`widget keys rotate`"}

missing = [k for k in kept if k not in de]
print("placeholders dropped:", missing or "none")
```

```
placeholders dropped: none
reinserted: Führen Sie `widget keys rotate` aus, um das aktuelle Token zu ersetzen.
```

And the failure this check exists for, a translation that dropped the
placeholder because it read as noise:

```
a translation that dropped it: Führen Sie den Befehl aus, um das Token zu ersetzen.
placeholders dropped: ['{CODE1}']
```

Without that check, the German page tells the reader to run "the command" and
never says which. A placeholder-integrity check on every returned segment is
not optional.

**Step 5: measure expansion, on the right basis**

```
masked segment (what the translator sees):  en= 41 de= 58  +41%
full sentence (what the reader sees):       en= 54 de= 71  +31%
```

Use the second figure. The masked one is inflated, because `{CODE1}` is shorter
than the code it stands for and so understates the English. Measure expansion
on the reinserted string.

Thirty percent is a common working figure for long strings, and the W3C's
summary of IBM's guidance puts English text over 70 characters at about 130
percent of its length in European languages. Short strings grow far more: up to
10 characters, 200 to 300 percent. That is why buttons and navigation labels
break first, and why layouts with fixed-width elements break on translation
rather than merely looking different.

**What you built.** A segmentation pass, two corrected rules, a
placeholder-integrity check, and an honest expansion number.

## Reference

### What must not be translated

| Element | Why |
|---|---|
| Code spans and blocks | They are executed, not read |
| Command names, flags, API identifiers | Same |
| Link targets | A URL is not prose |
| File paths and environment variables | Same |
| Admonition markers and directive names | Syntax |
| Front-matter keys | Schema; the *values* often are translatable |
| Product names | Policy; decide once and record it |

Front matter is the one teams get wrong in both directions: translating the
keys breaks the build, and failing to translate `title` and `summary` leaves
the navigation in English.

### What breaks when you actually ship it

| Problem | What it does |
|---|---|
| Text expansion: about 30% for long strings, 200 to 300% for strings of 10 characters or fewer | Breaks fixed-width layouts, truncates nav labels |
| Right-to-left scripts | Needs logical CSS properties, not `left` and `right` |
| Double-byte scripts | Font, line-breaking and input-method issues |
| Screenshots with embedded text | Untranslatable without regenerating them |
| Sentences assembled from fragments | Word order differs; fragments cannot be reordered |
| Sorting and collation | Alphabetical order is language-specific |
| Dates, numbers, units | Formats differ; a hard-coded format is a bug |

The fragment row is a content-model failure rather than a presentation one. A
sentence built as `"Set " + field + " to enable " + feature` cannot be
translated correctly into a language with different word order, and the only
fix is to make the whole sentence one translatable unit with named
placeholders.

### Keeping translations in sync

| Mechanism | Does |
|---|---|
| Translation memory | Reuses previous translations for unchanged segments |
| Source hashing per segment | Marks a translation stale when its source changes |
| Fuzzy matching | Flags near-matches for review rather than silently reusing |
| Fallback to source | Shows English rather than nothing for untranslated segments |
| A per-language freshness report | The [freshness](freshness-monitoring.md) problem, times N |

Segment-level staleness is what makes this maintainable. Without it, any source
edit invalidates a whole page and you pay to retranslate work that did not
change.

### Where this sits in the generators

| Generator | Support |
|---|---|
| [Docusaurus](docusaurus.md) | Built in: per-locale builds and a translation directory |
| [Sphinx](sphinx.md) | `gettext` builder, a mature and conventional workflow |
| [MkDocs](mkdocs.md) | Plugin, less mature than Sphinx or Docusaurus |
| [Antora](antora.md) | Component-based; a locale is usually a separate component |

If localization is known to be coming, it belongs in the
[generator choice](static-site-generators.md), because retrofitting it is
substantially harder than starting with it.

## Building it for real

The golden path segments one page and checks one returned sentence. A real
localization program has many languages, a source that changes daily, vendors or
models doing the translation and readers who notice when their language falls
behind. These are the questions a team has to answer, with the answer this guide
would give.

**Scope: which languages and which pages?** Choose languages from product and
support data, not ambition, and start with one. Localize the pages that new
users in that market need first, such as quickstarts, installation and top
support topics, and leave deep reference in the source language until data says
otherwise. Publish the scope, so readers know what to expect.

**Source quality: what must change before the first translation?** Remove text
from screenshots, replace assembled sentences with whole sentences and named
placeholders, and fix terminology. Lint the source for these patterns in
[documentation CI](documentation-ci.md), with [prose linting](prose-linting.md)
rules, so new defects stop arriving. Every defect fixed in the source is fixed
once instead of once per language.

**Terminology: how do you keep terms consistent across languages?** Maintain a
termbase that lists each product term, whether it is translated, and its
approved translation per language. Give it to every translator and model, and
check returned segments against it. Product names and UI labels should match
what the localized product shows; see [terminology drift](terminology-drift.md).

**Machine or human translation?** Machine translation with human post-editing
for the pages in scope, and raw machine output only where it is labeled as such
and the risk is low. Never publish unreviewed machine translation of safety,
security or legal content. Measure quality on a sample per language per release,
not by trusting a vendor's score.

**Sync: what happens when the source changes?** Hash segments, send only changed
segments, and fall back to the source language for anything not yet translated.
Show readers a notice on pages whose translation is behind the source. Track lag
per language as a [freshness](freshness-monitoring.md) measure, and set a
target, such as a week for in-scope pages.

**Verification: what blocks a translated page from publishing?** Missing or
altered placeholders, broken Markdown, untranslated required front matter and
failed builds. Run the same [link checking](link-checking.md) and build checks
per locale as for the source. Visual checks on a sample of pages catch expansion
and right-to-left layout problems that text checks miss.

**Review: who checks that a translation is right?** An in-market reviewer who
knows the product, on a sample of pages and on every new page in scope. Give
reviewers a [preview deployment](preview-deployments.md) of the localized site,
not a spreadsheet of segments. Route their corrections back into translation
memory, or the same error returns next release.

**Machine readers: do AI tools see the localized docs?** They should, with the
language as [metadata](metadata.md) and a `hreflang` link between language
versions of each page. For [RAG](rag.md), index each language separately or tag
chunks by language, and answer in the reader's language from that language's
docs where they exist. An assistant that answers in German from stale German
pages is worse than one that answers from current English.

**Cost: where does the money go?** New words, multiplied by languages, plus
review. Translation memory makes unchanged text nearly free, so churn in the
source is the real cost driver. Report cost per language per release, and treat
a large bill as a signal about source churn or scope, not only about vendor
rates.

## Explaining it to your team

**Lead with it as a content-model test.** "Localization is the most
unforgiving test of a content model. A corpus with inline HTML, assembled
sentences and text baked into screenshots publishes fine in English and
multiplies every one of those defects by the number of languages. Most teams
find out their model is broken when the first translation bill arrives."

**The follow-up is about keeping translations current**, and the answer is
segment-level staleness: hash each source segment so a change invalidates only
the segments it touched. Without it, a typo fix invalidates a whole page.

**The tradeoff to name.** Segmentation is where the quality lives and it
is never finished. My own first pass produced two broken segments out of five:
a placeholder that ate a link's closing bracket, and an admonition whose syntax
marker was bundled with its prose. Both would have reached a translator. You
have to read your own extraction output as the translator will, and you need a
placeholder-integrity check on everything that comes back, because a dropped
placeholder produces fluent, confident, wrong instructions.

**One sharper point.** Assembled sentences are the defect that cannot be fixed
downstream. Concatenating fragments is fine in English and impossible to
translate correctly where word order differs, so the whole sentence has to be
one unit with named placeholders. That decision is made in the content model
long before anybody thinks about languages, which is why localization belongs
in this category rather than in a translation one.

## Putting it into practice

**The work product.** An extraction script whose output you have read as a
translator would, plus a placeholder-integrity check on returned segments.

**Three things to do, in order:**

1. Run the golden path, and read step 2's output before step 3 tells you what
   is wrong with it. Spotting the malformed segment yourself is the exercise.
2. Grep a corpus you own for assembled sentences: string concatenation in
   templates, or one sentence split across a list. Each is untranslatable.
3. Write the placeholder-integrity check. It is five lines, and it is the
   difference between a wrong page and a caught error.

**How to tell it is working.** Neither of this guide's
repositories is localized, which the [demonstrated](../demonstrated.md) page
records. What travels is the specific engineering: a segmentation pass, the two
bugs it had on first run, why each one matters to a translator, and an
expansion figure measured on the right basis rather than quoted from a blog
post.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Localization vs.
  Internationalization](https://www.w3.org/International/questions/qa-i18n), W3C
  Internationalization, undated. The standard definitions of the two terms and
  why internationalization has to come first. The page to share when a team uses
  them interchangeably.
- [Text size in
  translation](https://www.w3.org/International/articles/article-text-size), W3C
  Internationalization, undated. How much text grows in translation, by string
  length, with the point that short labels grow proportionally the most.
- [Internationalization](https://www.sphinx-doc.org/en/master/usage/advanced/intl.html),
  Sphinx developers, Sphinx 9.3 documentation, undated. A complete gettext
  workflow for a documentation generator, from extraction to catalogs to
  translation services and progress tracking.
- [i18n: Introduction](https://docusaurus.io/docs/i18n/introduction), Docusaurus
  documentation, Meta Open Source, last updated July 2026. The whole-document
  translation model, with its design goals and stated non-goals.
- [XLIFF Version
  2.1](https://docs.oasis-open.org/xliff/xliff-core/v2.1/xliff-core-v2.1.html),
  OASIS XLIFF Technical Committee, 2018. The interchange standard for segments,
  placeholders and translation state. Skim it to see what translation tools
  expect from a pipeline.

## Related

- [Content models](content-model.md), which localization stress-tests
- [Single-sourcing](single-sourcing.md), whose fragments are a localization hazard
- [Freshness monitoring](freshness-monitoring.md), the same problem per language
- [Choosing a static site generator](static-site-generators.md), where support differs most
