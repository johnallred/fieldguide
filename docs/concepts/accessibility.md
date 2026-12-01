---
title: Accessibility checks
summary: Automating the subset of accessibility a machine can judge, on the built HTML rather than the source.
description: Automating the subset of accessibility a machine can judge, on the built HTML rather than the source.
diataxis: how-to
audience: developer
concept: accessibility
tags: [qa, supporting]
---

# Accessibility checks

*Automating the subset of accessibility a machine can judge, on the built HTML rather than the source.*

`supporting` · difficulty 2 · 3h

> Making sure published content is usable by everyone, which applies to every page you ship.

**Prerequisites:** [Documentation CI](documentation-ci.md)

## What it is

A CI gate over the **built HTML** that catches the mechanically detectable
accessibility defects: images without alternative text, heading levels that
skip, link text that means nothing out of context, tables with no header cells,
a page with no declared language.
The checks that need judgment about content, such as whether alt text is meaningful, are written as [custom linters](custom-linters.md) or left to review.

The emphasis on built HTML matters. Accessibility is a property of what the
browser receives, and a Markdown source file cannot tell you whether your
theme emitted a `lang` attribute or what heading level a generated page landed
on.

## Overview

Documentation is read by people who cannot see the screen, cannot use a mouse,
magnify the page to several times its size, or read in a second language. For
those readers, an image with no text alternative is a hole in the page, and a
heading structure that skips a level is a broken table of contents.
Accessibility work makes sure the published page carries its meaning in a form
that assistive technology can reach, not only in how it looks.

**The standard everyone measures against is WCAG.** The Web Content
Accessibility Guidelines, published by the W3C, organize their requirements
under four principles: content must be perceivable, operable, understandable and
robust. Each principle breaks down into testable success criteria at levels A,
AA and AAA, and AA is the level most policies and contracts name. Version 2.2
became a W3C Recommendation in December 2024. You do not need to memorize the
criteria to do this work, but you should know that "accessible" means "meets
these criteria," not "looks fine to me."

**A docs site has three sources of defects, and each has a different owner.**
The theme controls contrast, focus states, landmarks and the page language.
Generators, such as the scripts that build index pages or learning paths,
control heading structure across many pages at once. Authors control alternative
text, link wording and table structure in what they write. A defect fixed in the
wrong place comes back: patching generated output instead of the generator, or
asking authors to work around a theme. That is why the golden path below fixes
the generator and then adds a test.

**Automation catches a floor, not a ceiling.** Tools can tell that an image has
no `alt` attribute; they cannot tell whether the alt text says anything useful.
Estimates of coverage vary with what is counted. The UK Government Digital
Service planted barriers in a test page and found that even the best tool caught
well under half, and that some barriers escaped every tool. Deque counts by
volume of issues found in real audits and reports a higher share for its engine.
Both readings support the same practice: run the automated gate on every build,
and treat it as a regression check rather than an assessment.

**Checking the built HTML is the choice that makes this work for docs.** A
Markdown linter sees what the author typed. The reader's browser sees what the
theme, the plugins and the generators produced, and that is where the `lang`
attribute, the heading levels of generated pages and the empty anchor links
live. The tradeoff is indirection: a failure points at a built file, and someone
has to map it back to the source or template that produced it.

**The alternatives each cover a different slice.** Prose linting with [custom
linters](custom-linters.md) catches vague link text and missing alt text before
a build, which gives authors faster feedback. Browser-based engines such as
axe-core and pa11y run many more checks, including contrast, against a rendered
page. Manual testing with a screen reader and keyboard, and testing with
disabled users, finds the problems no rule can express, such as a confusing
reading order or a [diagram](diagrams-as-code.md) whose meaning exists only in
the picture. A mature program uses all of these; a team starting out gets the
most from a built-HTML gate plus a short manual checklist in
[review](docs-review.md).

**For documentation teams, accessibility and machine readability are mostly the
same work.** The heading structure a screen reader user navigates by is the
structure [chunking](chunking.md) splits on and the structure a table of
contents is built from. Alternative text is the only text a retrieval system has
for an image. Descriptive link text helps a reader scanning a list of links and
helps any tool that summarizes a page. Fixing accessibility defects therefore
improves search, AI answers and navigation for everyone, which is usually the
argument that gets the work funded.

## How this applies to your role

Nobody will assign it to you as a task, and it applies to every page you ship
anyway. It is on the curriculum for two reasons.

The first is that documentation at a large company is published content subject
to the same obligations as the rest of the site, whether or not anyone on your
team mentions it. Nobody writes "must not ship inaccessible pages" in a project
plan, and everybody expects it.

The second is that the automatable subset overlaps almost exactly with things
that are *also* correctness problems for other readers. A heading structure
that skips levels breaks screen reader navigation, and it also breaks your
table of contents, your [chunking](chunking.md) for retrieval, and any tool
that infers document structure from headings. Alternative text is what a
retrieval system indexes for an image. The accessibility fix and the
machine-readability fix are frequently the same fix, which is the honest
argument for doing it even where it is not asked for.

## The golden path

Write five checks, run them over a real site, and fix what they find. About
thirty minutes. This one found a genuine defect in this guide.

**Step 1: the checks**

Operating on built HTML with BeautifulSoup, scoped to the content region so the
theme's own chrome is not under test:

```python
# a11y.py
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup

VAGUE = {"click here", "here", "read more", "this", "link", "more"}


def audit(site: Path) -> dict[str, list[str]]:
    issues: dict[str, list[str]] = {}
    for page in sorted(site.rglob("index.html")):
        soup = BeautifulSoup(page.read_text(encoding="utf-8"), "html.parser")
        main = soup.find("article") or soup

        for img in main.find_all("img"):
            if not img.get("alt"):
                issues.setdefault("img-no-alt", []).append(str(page))

        levels = [int(h.name[1]) for h in main.find_all(re.compile(r"^h[1-6]$"))]
        for first, second in zip(levels, levels[1:]):
            if second > first + 1:
                issues.setdefault("heading-skip", []).append(
                    f"{page} (h{first}->h{second})")
                break

        for link in main.find_all("a"):
            if link.get_text(strip=True).lower() in VAGUE:
                issues.setdefault("vague-link-text", []).append(
                    f"{page}: {link.get_text(strip=True)!r}")

        for table in main.find_all("table"):
            if not table.find("th"):
                issues.setdefault("table-no-header", []).append(str(page))

        if not soup.find("html", attrs={"lang": True}):
            issues.setdefault("no-lang", []).append(str(page))
    return issues


if __name__ == "__main__":
    found = audit(Path(sys.argv[1] if len(sys.argv) > 1 else "site"))
    for name, hits in sorted(found.items(), key=lambda kv: -len(kv[1])):
        print(f"  {name:18} {len(hits):4}   e.g. {hits[0][:78]}")
    print(f"{'FAIL' if found else 'ok'}: {sum(len(v) for v in found.values())} issue(s)")
    raise SystemExit(1 if found else 0)
```

**Step 2: run it over this guide's own site**

```bash
mkdocs build -q
python3 a11y.py site
```

One run, when the built site held 121 pages. The counts move as pages are
added; the ratio between theme defects and content defects is the finding and
does not.

```
pages scanned: 121
  heading-skip          7   e.g. site/paths/content-architect/index.html (h1->h3)
```

Seven pages. No missing alt text, no vague links, every table has headers,
every page declares a language, because the theme handles those. One real
defect, in content this guide generates itself.

**Step 3: look at what it found**

```
paths/content-architect   h1->h3
    h1: 'The content architect'
    h3: '1. Information architecture'
```

Every learning path page jumps straight from its title to an `h3`. The
generator emitted `### 1. Concept` for each step and never emitted an `h2` at
all, so there is no second level for the third to sit under.

A sighted reader does not notice: the steps look like a numbered list of
sections. A screen reader user navigating by heading hears a jump from level
one to level three, which conventionally means a section was skipped, and has
to work out whether they missed something.

**Step 4: fix the generator, not the pages**

```python
# in path_page(), one character
out.append(f"## {position}. {_link(concept, '../concepts/')}\n")
```

```bash
fieldguide build && mkdocs build -q && python3 a11y.py site
```

```
heading-skip pages after the fix: 0
```

Two unit tests failed on that change, because they asserted `### 1. `. They
were right to fail, and updating them is part of the fix. A third test now
asserts the property rather than the string:

```python
def test_path_steps_do_not_skip_a_heading_level(registry):
    for learning_path in registry.paths:
        levels = [...]
        assert levels[0] == 1
        for first, second in zip(levels, levels[1:]):
            assert second <= first + 1
```

Asserting the property means the next person who changes the heading level for
a good reason gets told about the consequence, rather than being blocked by a
test that hardcoded the old answer.

**What you built.** A gate over the built site, and a generated corpus with a
heading structure a screen reader can navigate.

## Reference

### What automation can and cannot judge

| Machine-checkable | Needs a human |
|---|---|
| Missing `alt` attribute | Whether the alt text is *useful* |
| Heading levels skipping | Whether the heading structure reflects meaning |
| Link text from a vague list | Whether link text makes sense in context |
| Color contrast ratios | Whether color is the only carrier of meaning |
| Missing form labels | Whether the reading order is sensible |
| No `lang` attribute | Whether a [diagram](diagrams-as-code.md)'s content is available another way |

No automated tool finds most accessibility barriers. When the UK Government
Digital Service planted 143 barriers on one page in 2017, the best tool found 41
percent of them and 29 percent were missed by all ten tools tested; axe-core
reports finding about 57 percent of WCAG issues on average, counting issues
rather than criteria. Treat the gate as a floor that stops regressions, never
as a claim of compliance, and say so in that order when asked.

### Where the defects come from in a docs site

| Source | Typical defect | Fix lives in |
|---|---|---|
| The theme | Contrast, focus states, landmarks, `lang` | Theme config or an override |
| Generated pages | Heading structure, as above | The generator |
| Authors | Missing alt text, vague link text | A [lint rule](prose-linting.md) and [review](docs-review.md) |
| Diagrams and screenshots | No text alternative | Authoring guidance, and a check that flags images with no alt |
| Code samples | Nothing much; `<pre>` is fine | Not a concern |

Scoping the audit to the content region rather than the whole page keeps theme
defects out of your authors' failure reports. Audit the theme once, separately,
and fix it upstream.

### The checks worth having, in order of value

| Check | Why first |
|---|---|
| Heading structure | Breaks navigation, chunking and the table of contents at once |
| Image alternative text | The only text a retriever has for an image |
| Link text | Screen reader users often navigate by a list of links alone |
| Table headers | Without `th`, a data table is an unlabeled grid |
| `lang` attribute | One line, changes pronunciation for every page |

The first two pay for themselves outside accessibility, which is what makes
them easy to get funded.

### Tools, when you can install them

`axe-core`, `pa11y` and `lighthouse` cover far more than the five checks above
and should be preferred where the environment allows. The hand-rolled version
earns its place in two situations: a build environment with no Node available,
and a defect class specific to your own generated output, which is exactly the
case here. A general tool would have found the heading skip too; writing it
yourself is how you learn which of its findings matter.

## Building it for real

The golden path runs five checks once over one site, fixes the one defect it
finds, and stops. A real program has to keep the gate useful as authors, themes
and generators change, and has to answer for what the gate does not cover.

**Scope: what should block a merge?** Block on the defects authors and
generators control: missing alt attributes, skipped heading levels, empty or
vague links, tables without header cells, and a missing page language. Report
contrast and other theme findings to whoever owns the theme, but keep them out
of the per-page gate. A gate that fails on things authors cannot fix gets
switched off.

**Tooling: hand-rolled checks or an engine like axe-core?** Use an engine as
soon as your CI can run a headless browser, because it covers far more criteria
and is maintained against WCAG. Keep a small hand-rolled script for defects
specific to your own generators, and for environments with no browser. Run both
on the built site, never on Markdown alone.

**Existing debt: what do you do when the first run reports thousands of
findings?** Group findings by rule and by template before anyone touches a page.
Large counts almost always come from one theme setting or one generator, as this
guide's own first full run showed. Fix those at the source, then record the
remaining findings as a baseline and fail only on new ones, so the backlog
shrinks without blocking every change.

**Mapping back: how does an author find the cause of a failure?** Report the
source file, not just the built path. Most generators can emit a source map or
an edit URL in the page metadata; read it in the checker and print it beside
each finding. Without that mapping, failures on generated pages land on authors
who cannot fix them.

**Images and diagrams: who writes the alternatives?** The author who adds an
image writes its alt text in the same change, and [review](docs-review.md)
judges whether it says what the image shows. For [diagrams as
code](diagrams-as-code.md), keep a prose summary next to the diagram source,
because a rendered SVG of boxes and arrows rarely carries its meaning in text.
Decorative images get an empty `alt=""` on purpose, not by omission.

**Manual testing: what happens beyond the gate?** Put a short checklist in the
review template: keyboard-only navigation of a new interactive element, a screen
reader pass over any new page type, and a reading-order check for complex
layouts. Once or twice a year, pay for an audit or a session with disabled
users, and turn their findings into checks where a rule can express them.

**Compliance claims: what can the team say publicly?** Say that pages are
checked automatically on every build and reviewed against a checklist, and name
the WCAG level you target. Do not claim conformance on the strength of an
automated gate. If your company publishes an accessibility statement, the docs
team should know who owns it and feed it findings.

**Ownership: who keeps the gate healthy?** The team that owns [documentation
CI](documentation-ci.md) owns the checker, its baseline and its upgrades. Theme
defects go to the theme owner with a deadline, and generator defects go to
whoever maintains the generator, with a test that asserts the property, as the
golden path does.

## Explaining it to your team

**Lead with the overlap, not the obligation.** "The automatable subset of
accessibility overlaps almost exactly with machine readability. Heading
structure that skips levels breaks screen reader navigation and also breaks
chunking for retrieval; alt text is the only thing a retriever can index for an
image. So I run it as a CI gate on the built HTML, and the same fixes improve
both."

**The follow-up is whether this means the site is accessible**, and the only
honest answer is no. In the UK government's test the best tool found 41
percent of planted barriers. Say that number, say the gate is a regression floor, and say that a real
assessment involves assistive technology and users.

**The tradeoff to name.** The checks run on built HTML, which means they
need a build before they can run, and they report against built paths rather
than source lines. An author gets a failure pointing at
`site/paths/content-architect/index.html` and has to work out that the cause is
a generator template. That indirection is the cost of auditing the artifact
that actually reaches the reader, and it is worth paying, but it needs a
mapping back to source to be usable at scale.

**One sharper point.** Scope the audit to the content region. A gate that
reports theme defects on every page in the corpus tells your authors that
accessibility is
a wall of noise they cannot fix, and it will be switched off. Audit the theme
once, fix it upstream, and let the recurring gate cover only what authors and
generators control.

## Putting it into practice

**The work product.** A CI step that audits built HTML, plus a commit where it
caught something and the fix went into a generator or template rather than into
individual pages.

**Three things to do, in order:**

1. Run the golden path over a docs site you own. Heading skips are extremely
   common in generated content and nobody is looking.
2. When it finds something, fix it where it is generated. A fix applied to
   output is a fix that regresses.
3. Convert the finding into a property test rather than a string assertion, so
   the next change is informed rather than blocked.

**How to tell it is working.** Neither of this guide's
repositories demonstrated accessibility checking before this page was written,
which is recorded on the [demonstrated](../demonstrated.md) page. What exists
now is better evidence than a tool in a workflow file: a check that found seven
real defects in generated output, a one-character fix in the generator, two
unit tests that correctly failed, and a property test so it cannot come back.

The gate this page describes now runs on the whole site. `scripts/a11y_check.py`
reads every built page, theme included, for a declared language, a title, one
h1, no skipped heading levels, alt attributes, links with a meaningful name,
table headers and labeled form controls. Its first run found 11,102 problems
and they were one problem: a syntax-highlighting setting, `anchor_linenums`,
wrapped every line of every code sample in an empty link. Each was a tab stop
with nothing to announce, so a keyboard user crossing a forty-line sample
pressed Tab forty times. Nothing linked to the anchors, and turning the setting
off cleared every finding. A source-level check could not have seen it,
because the links exist only in the built HTML.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Web Content Accessibility Guidelines (WCAG)
  2.2](https://www.w3.org/TR/WCAG22/), W3C, Recommendation of 12 December 2024.
  The standard itself: the four principles and every success criterion. Read
  1.3.1 (Info and Relationships) and 2.4.6 (Headings and Labels) first, since
  heading structure falls under them.

- [Selecting Web Accessibility Evaluation
  Tools](https://www.w3.org/WAI/test-evaluate/tools/selecting/), W3C Web
  Accessibility Initiative, updated 13 May 2024. A short guide to what
  evaluation tools can and cannot judge, and how to choose one. Useful when
  someone asks whether the gate proves the site is accessible.

- [What we found when we tested tools on the world's least-accessible
  webpage](https://accessibility.blog.gov.uk/2017/02/24/what-we-found-when-we-tested-tools-on-the-worlds-least-accessible-webpage/),
  Mehmet Duran, Government Digital Service, 2017. An experiment that planted
  known barriers in a page and ran ten tools against it. The clearest evidence
  for treating automation as a floor.

- [axe-core](https://github.com/dequelabs/axe-core), Deque Systems, undated
  repository page. The open-source engine behind many browser and CI
  accessibility tools, with its rule list and integration options. Read it
  before deciding how much to hand-roll.

## Related

- [Documentation CI](documentation-ci.md), where this gate runs
- [Chunking](chunking.md), which depends on the same heading structure
- [Markdown and its dialects](markdown.md), where heading levels are authored
- [Preview deployments and publishing](preview-deployments.md), the built artifact under audit
