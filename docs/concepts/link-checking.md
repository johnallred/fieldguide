---
title: Link checking
summary: Failing the build on a dead cross-reference, including the anchors a strict build ignores.
description: Failing the build on a dead cross-reference, including the anchors a strict build ignores.
diataxis: how-to
audience: developer
concept: link-checking
tags: [qa, core]
---

# Link checking

*Failing the build on a dead cross-reference, including the anchors a strict build ignores.*

`core` · difficulty 1 · 2h

> Catching broken links before readers do, in CI and on the published site.

**Prerequisites:** [Docs-as-code](docs-as-code.md)

## What it is

A build-time check that every cross-reference in the corpus resolves: internal
page links, heading anchors, and, separately and more awkwardly, external URLs.
A dead link becomes a failed pull request rather than a reader's dead end.
Most dead internal links come from moved or [retired](content-retirement.md) pages, so the check belongs next to the redirects.

The reason it gets its own page rather than one line in
[documentation CI](documentation-ci.md) is that almost everyone implements the
easy half, ships it, and believes the problem is solved. The easy half is
missing files. The half that rots a corpus is missing anchors.

## Overview

A link is a promise that the thing it points at still exists. Documentation
makes more of those promises than almost any other kind of writing: every page
links to its prerequisites, its reference, its related tasks and the outside
tools it depends on. Each promise can be broken by a change made somewhere else,
by someone who never saw the page that made it. Link checking is the mechanical
way to keep those promises without a human rereading the whole site after every
change.

**The problem is old and well measured.** Pew Research Center's 2024 study of
link rot found that 38 percent of webpages that existed in 2013 were no longer
accessible a decade later, and that more than half of the Wikipedia pages it
sampled had at least one broken reference link. A documentation site has the
same exposure to the outside web, plus a failure mode of its own: it breaks its
own links every time a page is moved, split, renamed or
[retired](content-retirement.md).

**There are three kinds of target, and they need different treatment.** Internal
page links are the easy kind: the file exists in the repository or it does not,
and a strict build in most [static site generators](static-site-generators.md)
already checks it. Heading anchors are the kind that rots a corpus, because a
reworded heading changes its slug and every deep link to it lands at the top of
the page instead. External URLs are a different problem entirely, because their
state depends on someone else's server and changes with no commit in your
repository.

**Tools take one of two approaches.** Source checkers read Markdown or another
markup and resolve links the way the site generator will, which lets them report
the exact source line but forces them to reimplement the generator's slug rules.
Rendered checkers such as HTMLProofer read the built HTML, where every `id`
already exists, so anchors are checked against the truth at the cost of
reporting built paths. General-purpose tools such as lychee read both and also
handle external URLs, with options for retries, rate limits and exclusions. Site
generators are slowly closing the gap themselves: MkDocs 1.6 added anchor
validation, though it reports at `info` level unless you raise it.

**Internal and external checks belong in different places.** Internal checks are
deterministic, need no network, and fail only because of the change under
review, so they make a good blocking gate in [documentation
CI](documentation-ci.md). External checks fail on outages, rate limits and bot
blockers, so they run on a schedule and open issues rather than blocking
anyone's pull request. Mixing the two in one required step is the most common
way a team ends up disabling link checking altogether.

**Its limit is that a working link can still be a wrong one.** A checker
confirms that the target exists, not that it still says what the link text
promises. A link to a page that was rewritten, a redirect to a generic landing
page, or a vendor URL that now returns a polite "page moved" message with a 200
status all pass. Checking whether the destination is still the right one is a
job for [freshness monitoring](freshness-monitoring.md) and review, not for the
link checker.

**For a documentation team, link checking matters more than its difficulty
suggests** because links are where readers' trust is spent. A reader who follows
a dead link learns that the site is not maintained, and starts discounting the
pages that are correct. It is also the gate that makes restructuring safe: with
a reliable checker in place, a team can reorganize its [information
architecture](information-architecture.md) or run a [content
migration](content-migration.md) knowing that anything it breaks will be listed
before it ships.

## How this applies to your role

It is the cheapest gate in this entire category,
which is why it is difficulty 1 and why it is usually the first thing added
after a strict build.

The reason it matters more than its difficulty suggests is that deep links are
the links people actually use. An engineer sends a colleague
`configure.md#retry-behaviour`, not `configure.md`. Then someone rewords that
heading from "Retry behaviour" to "Retries and backoff" in an unrelated pull
request, and every deep link to it dies silently. The page is still there. The
build is still green. The link lands at the top of the page, and the reader has
to guess which of forty sections was meant.

Renaming a heading is the most common way a documentation site breaks its own
internal links, and it is invisible to every check that only looks for missing
files.

## The golden path

Prove that a strict build is not a link checker, then build the checker that
closes the gap. About twenty-five minutes.

**Step 1: a site with two defects, one of each kind**

````bash
mkdir -p linkcheck-demo/docs && cd linkcheck-demo
printf 'site_name: Link demo\ndocs_dir: docs\n' > mkdocs.yml

cat > docs/index.md <<'EOF'
# Home

Read the [install guide](install.md) first.
Then see [configuration options](install.md#configuration-options).
Then see [the tuning section](install.md#tuning).
And the [old FAQ](faq.md).
EOF

cat > docs/install.md <<'EOF'
# Install

## Configuration options

Set the values you need.
EOF
````

There are two dead references. `faq.md` does not exist. `install.md#tuning`
does not exist either, because `install.md` has no Tuning heading.

**Step 2: watch a strict build catch one and ignore the other**

```bash
mkdocs build --strict
```

```
WARNING - Doc file 'index.md' contains a link 'faq.md', but the target is not
          found among documentation files.
INFO    - Doc file 'index.md' contains a link 'install.md#tuning', but the doc
          'install.md' does not contain an anchor '#tuning'.
Aborted with 1 warnings in strict mode!
```

Read those two lines carefully. The missing **file** is a `WARNING`, and
`--strict` turns warnings into errors, so the build fails. The missing
**anchor** is an `INFO`. It is not a warning, so `--strict` does nothing with
it.

Remove only the missing-file link and build again:

````bash
cat > docs/index.md <<'EOF'
# Home

Read the [install guide](install.md) first.
Then see [configuration options](install.md#configuration-options).
Then see [the tuning section](install.md#tuning).
EOF

mkdocs build --strict
echo "exit=$?"
````

```
INFO    - Doc file 'index.md' contains a link 'install.md#tuning', but the doc
          'install.md' does not contain an anchor '#tuning'.
INFO    - Documentation built in 0.05 seconds
exit=0
```

Exit 0. The build passed. Now look at what it published:

```bash
grep -o 'href="install/#tuning"' site/index.html
grep -c 'id="tuning"' site/install/index.html
```

The dead anchor is in the shipped HTML, and there is no `id="tuning"` anywhere
in the page it points at. A strict build will ship that every day of the week.
This is the gap the rest of the page closes.

**Step 3: write the checker**

The useful version is about sixty lines, because it has to do two things [MkDocs](mkdocs.md)
does not: resolve anchors against the heading slugs a page actually generates,
and ignore link-shaped text inside code samples.

```python
# check_links.py
import re
import sys
import unicodedata
from pathlib import Path

LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
FENCE = re.compile(r"^\s*(```|~~~)")


def strip_fences(text):
    """Blank out fenced code, preserving line numbers so reports stay honest."""
    out, in_fence = [], False
    for line in text.splitlines():
        if FENCE.match(line):
            in_fence = not in_fence
            out.append("")
        else:
            out.append("" if in_fence else line)
    return "\n".join(out)


def slugify(title):
    text = unicodedata.normalize("NFKD", title)
    text = re.sub(r"[`*_\[\]()]", "", text)
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    return re.sub(r"\s+", "-", text)


def anchors_of(path):
    body = strip_fences(path.read_text(encoding="utf-8"))
    return {slugify(m.group(2)) for line in body.splitlines()
            if (m := HEADING.match(line))}


def check(root):
    pages = sorted(root.rglob("*.md"))
    # Keyed by RESOLVED path, because link targets are resolved below.
    anchors = {p.resolve(): anchors_of(p) for p in pages}
    problems = []
    for page in pages:
        body = strip_fences(page.read_text(encoding="utf-8"))
        for n, line in enumerate(body.splitlines(), 1):
            for target in LINK.findall(line):
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                file_part, _, anchor = target.partition("#")
                dest = (page.parent / file_part).resolve()
                if dest.suffix != ".md":
                    continue
                if not dest.exists():
                    problems.append(f"{page}:{n}: missing file '{file_part}'")
                elif anchor:
                    # Three states, not two. See the note below.
                    if dest not in anchors:
                        anchors[dest] = anchors_of(dest)
                    if anchor not in anchors[dest]:
                        problems.append(
                            f"{page}:{n}: '{file_part}' has no anchor '#{anchor}'")
    return problems


if __name__ == "__main__":
    found = check(Path(sys.argv[1] if len(sys.argv) > 1 else "docs"))
    for p in found:
        print(f"LINK  {p}")
    print(f"{'FAIL' if found else 'ok'}: {len(found)} problem(s)")
    raise SystemExit(1 if found else 0)
```

```bash
python3 check_links.py docs/
```

```
LINK  docs/index.md:5: 'install.md' has no anchor '#tuning'
FAIL: 1 problem(s)
```

One finding, which is the real defect, on the corpus a strict build had just
declared clean.

**Step 4: fix it and confirm green**

```bash
printf '\n## Tuning\n\nAdjust as needed.\n' >> docs/install.md
python3 check_links.py docs/
echo "exit=$?"
```

```
ok: 0 problem(s)
exit=0
```

**What you built.** A gate that catches the failure mode a strict build is
structurally blind to. Add it as a separate CI step rather than folding it into
the build, so a dead anchor and a broken build are two different red lights.

## Reference

### What each tool actually covers

| Check | Missing page | Missing anchor | Fenced false positive | External URL |
|---|---|---|---|---|
| `mkdocs build --strict` | Fails | Logs `INFO`, ships it | Avoided | No |
| The script above | Fails | Fails | Avoided | No |
| `lychee`, `linkchecker` | Fails | Fails | Varies | Yes |
| `htmlproofer` (post-build) | Fails | Fails | Not applicable, reads HTML | Yes |

Checking rendered HTML instead of Markdown source is a legitimate alternative
and gets anchors right for free, because by then the `id` attributes exist. The
tradeoff is that failures report against built paths rather than source lines,
so the author has to translate back.

### The three states of a link target

This is the part that bites, and it bit the author of this page while writing
it. A target is not valid or invalid. It is valid, invalid, or **unknown**,
where unknown means the target exists but sits outside the tree you scanned.

| Collapse unknown into | You get | Consequence |
|---|---|---|
| Invalid | False positives | Noise, then someone turns the check off |
| Valid | False negatives | Silence, and the check is theater |

The first version of the script above keyed its anchor cache by relative path
and looked it up by resolved path, so every lookup missed. Because the default
was an empty set, *every anchor in the corpus* was reported dead. That was the
lucky failure, because it was loud. Had the default been "assume valid", the
same bug would have reported a clean corpus forever and nobody would have
looked.

A checker's unknown case must fail loudly or be handled explicitly. Never let
it default to passing.

### Why external links are a separate decision

| Property | Internal | External |
|---|---|---|
| Deterministic | Yes | No |
| Needs network | No | Yes |
| Can fail on someone else's outage | No | Yes |
| Belongs in a blocking gate | Yes | Usually not |

Blocking a pull request because a third-party site returned 503 teaches people
to re-run CI until it passes, which destroys the gate's credibility for the
internal checks too. Run external checks on a schedule, open an issue, and keep
them out of the merge path.

## Building it for real

The golden path checks a two-page site with relative links and nothing external.
A real corpus has thousands of links, links in generated pages, links to other
versions, and external URLs that fail for reasons unrelated to the docs. These
are the questions a team has to answer to run link checking for real, with the
answer this guide would give.

**External links: where do they get checked, and what happens when one fails?**
On a schedule, weekly for most sites, never in the merge path. The scheduled job
opens or updates one issue listing the failures, grouped by page, so someone
triages them in a batch. Treat a 404 as a defect to fix and a timeout or 429 as
noise to retry next run; only a failure that persists across runs is worth a
person's time.

**Rate limits and bot blocking: how do you check many URLs without being
blocked?** Use a tool with per-host throttling, retries with backoff and a cache
of recent results, which lychee and HTMLProofer both offer. Check each unique
URL once per run, not once per occurrence. Keep an explicit allow list for hosts
that block automated clients, and check those by hand on a slower cycle rather
than deleting the links.

**Renames and moves: how do you stop a restructure from breaking inbound
links?** Every moved or retired page gets a redirect in the same pull request,
and CI fails a pull request that deletes or renames a page without one. Internal
links should then be updated to the new path, not left to rely on the redirect.
Inbound links from outside the site, which no checker sees, depend entirely on
those redirects; see [content retirement](content-retirement.md).

**Generated and included content: which links does the checker see?** Check the
rendered site as well as the source if any pages are generated, such as an [API
reference](api-reference-generation.md), or assembled from includes through
[single-sourcing](single-sourcing.md). A source checker cannot see links that
only exist after the build. The simplest robust setup is a fast source check on
every pull request and a rendered-HTML check after the build in the same
pipeline.

**Versioned docs: should a link in version 2 that points at version 3 fail?**
Links within a version should resolve within that version, and the checker
should enforce it. Links across versions should be rare, deliberate, and written
as absolute paths that the checker can see are intentional. Frozen old versions
are checked on the schedule only, because nobody will fix them in a pull
request; see [versioning](versioning.md).

**False positives: what do you do when the checker is wrong?** Fix the checker,
and add a test for the case that fooled it, as the reference section recommends
for slugs. Exclusions are acceptable only for a named URL or pattern with a
comment saying why. A blanket exclusion added to make a red build green is how a
link checker turns into theater.

**Ownership: who fixes a dead external link?** The page owner, routed by the
scheduled job, not the docs engineer who runs the checker. When no owner exists,
the link goes to the team's maintenance backlog with a date. Replace dead vendor
links with the vendor's current page or an archived copy, and remove links whose
only purpose was decoration.

**Monitoring: how do you know the checker still works?** Keep a deliberately
broken fixture page in the test suite, with a missing file, a missing anchor and
a link inside a code fence, and assert that the checker reports exactly the
first two. Run that test in CI. A checker that silently stops finding anything
looks identical to a clean corpus.

## Explaining it to your team

**Lead with the anchor gap**, because it is the part that shows you have run
this rather than read about it. "A strict MkDocs build fails on a missing page
but only logs an `INFO` for a missing heading anchor, so it ships dead deep
links. Renaming a heading is the most common way a site breaks its own links,
and it is exactly the case the build cannot see."

**The follow-up is usually about external links.** The answer is that you deliberately do not gate merges on them, and why:
non-determinism in a required check trains people to retry until green.

**The tradeoff to name.** Slug generation is tool-specific. Your checker
reimplements the slug rules of your [static site generator](static-site-generators.md), and if those rules
drift your checker produces false reports. The honest mitigation is to
unit-test `slugify` against real headings from your own corpus. The better
long-term answer is to check rendered HTML, where the `id` attributes are
already decided.

**One sharper point.** The right failure granularity is the source line. A
report that says the site has a broken link is a chore; a report that says
`configure.md:84` points at an anchor that no longer exists is a fix. That is
why the script blanks fenced lines rather than deleting them: line numbers stay
true.

## Putting it into practice

**The work product.** A repository with link checking as its own CI step, plus a
commit where that step caught something.

**Three things to do, in order:**

1. Run the golden path. Twenty-five minutes, and you will have personally
   watched a strict build publish a dead anchor.
2. Point the script at a docs site you already have. On any corpus more than a
   few months old it will find something, and the first finding is the argument
   you will take to your team.
3. Write one unit test for `slugify` using the ugliest real heading in your
   corpus, something with backticks and punctuation. That test is what makes
   the checker trustworthy rather than approximately right.

**How to tell it is working.** Anchors. A link checker that
only resolves file paths reimplements something the build already does. Being
able to say "mine catches renamed headings, and here is the pull request where
it did" is the whole difference.

## Further reading

Each source was opened and checked on 30 November 2026.

- [lychee](https://github.com/lycheeverse/lychee), lycheeverse project, open
  source (undated). A fast link checker for Markdown, HTML and websites with
  anchor fragments, retries, per-host throttling and a GitHub Action. A good
  default for the scheduled external check.
- [HTMLProofer](https://github.com/gjtorikian/html-proofer), by gjtorikian on
  GitHub, open source (undated). Checks the rendered site rather than the
  source, including internal anchors, images and external links, with a cache
  for external results. Read it to understand the rendered-HTML approach.
- [Configuration: validation](https://www.mkdocs.org/user-guide/configuration/),
  MkDocs project, documentation for version 1.6. The settings that control which
  link problems a strict build treats as errors, including the anchor check that
  defaults to info level.
- [38% of webpages that existed in 2013 are no longer accessible a decade
  later](https://www.pewresearch.org/data-labs/2024/05/17/when-online-content-disappears/),
  Pew Research Center, 2024. The best recent measurement of link rot on the open
  web, useful when arguing for a scheduled external check.

## Related

- [Documentation CI](documentation-ci.md), where this becomes a gate
- [Code-sample validation](code-sample-validation.md), the same idea applied to examples instead of links
- [Writing custom linters](custom-linters.md), for when the rule you need does not exist yet
