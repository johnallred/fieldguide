---
title: Content migration
summary: Moving a corpus from a wiki or CMS into docs-as-code without losing the pages people read, the links that point at them, or the readers who find them through search.
description: Moving a corpus from a wiki or CMS into docs-as-code without losing the pages people read, the links that point at them, or the readers who find them through search.
diataxis: explanation
audience: developer
concept: content-migration
tags: [ia, supporting]
---

# Content migration

*Moving a corpus from a wiki or CMS into docs-as-code without losing the pages people read, the links that point at them, or the readers who find them through search.*

`supporting` · difficulty 3 · 6h

> Moving a documentation corpus from a wiki or CMS into docs-as-code, deciding page by page what moves, merges or goes, and keeping every old link working.

**Prerequisites:** [Docs-as-code](docs-as-code.md), [Retiring content](content-retirement.md)

## What it is

Moving an existing body of documentation from one system to another, most
often from a wiki or CMS into a [docs-as-code](docs-as-code.md) repository.
It has three parts: an inventory and audit that decide what happens to every
page, a conversion that turns the old format into [Markdown](markdown.md), and a redirect map
that keeps every old URL leading somewhere useful.

The conversion is the part people plan for and the easy part. A migration
usually fails on the other two: pages that should have been retired are
copied faithfully, and pages people still read disappear because nobody
mapped their URL.

## Overview

Documentation rarely starts in the system it ends up in. It starts in a wiki
because anyone can edit one, or in a CMS because marketing already had one, and
it moves when the team wants review, versioning and builds that a wiki cannot
give. Content migration is that move done deliberately: deciding what happens to
every page, converting the pages that survive, and keeping every old address
leading somewhere useful.

**The problem a migration solves is not the format.** Teams usually describe a
migration as "getting off Confluence" or "moving to Markdown", which makes the
converter sound like the project. The real problem is a corpus nobody has looked
at as a whole for years, carrying duplicates, abandoned drafts and pages that
were true three releases ago. A migration is the one time every page has to be
touched, which makes it the cheapest moment to decide which pages deserve to
exist.

**A migration has three parts, and they fail in different ways.** The *inventory
and audit* list every page with its traffic and give each one a decision:
migrate, merge or retire. The *conversion* turns the old format into
[Markdown](markdown.md) or another source format and cleans up what the
converter leaves behind. The *redirect map* sends each old URL to its final
destination. Conversion failures are visible on the new site and get fixed.
Audit failures are quieter: stale pages copied faithfully into a new home.
Redirect failures are invisible to the team and land on every reader who arrives
from a bookmark, a support ticket or a search result.

**The practice draws on two older disciplines.** Content strategy supplied the
inventory and audit, with the habit of judging each page against reader needs
and evidence of use. Web operations supplied the site move: permanent
server-side redirects, one hop to the final destination, and monitoring old URLs
after the switch. Search engines publish guidance for site moves because a
careless one costs a site its search traffic, and documentation readers depend
on search more than on navigation. [SEO for docs](seo-for-docs.md) and
[crawlability](crawlability.md) cover that side.

**Teams choose among a few approaches.** A *lift and shift* converts everything
and audits later, which is fast and usually means the audit never happens. An
*audit first* migration decides before converting, which is slower to show
progress and produces a smaller, cleaner corpus. A *rewrite* treats the old site
as source material only and authors the new corpus against a [content
model](content-model.md), which is right when the old structure is the problem.
Most real migrations mix them: audit first for the high-traffic core, rewrite
the sections whose structure is broken, and convert the long tail in bulk with a
residue check.

**The limits are mostly about time and evidence.** Traffic data tells you what
people read, not what they need, so a rarely visited page about a dangerous
operation may still deserve to move. Converters lose information when the source
format is richer than the target, so rich tables, macros and embedded content
need hand work. Fixed switch-off dates compress the audit, which is why the
order of work matters more than the tools.

**For a documentation team, a migration is a chance to start the [content
lifecycle](content-lifecycle.md) cleanly.** Every page that arrives in the new
[docs as code](docs-as-code.md) repository can arrive with an owner, a state and
a review date. Every page that does not arrive is one fewer to maintain.
[Retiring content](content-retirement.md) covers the third decision in depth,
and [link checking](link-checking.md) keeps the rewritten internal links honest
after the move.

## How this applies to your role

This matters because a move to docs-as-code is often the first large project in this kind
of work, and it is the one time every page in the corpus gets touched.

On a Tuesday it looks like this. The team has agreed to leave the wiki. Someone
runs a converter over the export on Friday, and on Monday the new site has
four hundred pages. Half are meeting notes, stale drafts and duplicates. The
others are full of leftover markup that renders as stray braces and tags. And
the old wiki is due to be switched off, which will break every bookmark, every
link in a support macro, and every search result readers use to find the docs.

The migration is also the cheapest moment to [retire
content](content-retirement.md). Every page needs a decision anyway, so
deciding "this one goes" costs nothing extra, and the corpus you start
maintaining is smaller than the one you left. A team that migrates
everything inherits every problem the old system had, now under version
control.

## The golden path

Audit a small migration's inventory and converted pages, find a retired page
people still read and the markup the converter left behind, fix both, and
produce the redirect map. About thirty-five minutes.

The audit is committed as `drills/migration_audit.py`, which holds every file
below and a test that keeps them identical to this page. The pages and [traffic](docs-analytics.md)
are invented. The converted files stand in for what a converter such as
pandoc produces from a wiki export.

**Step 1: the inventory, with a decision for every page**

```bash
mkdir -p migration-drill/docs && cd migration-drill
cat > inventory.csv <<'DATA'
old_url,views_90d,decision,new
/display/DOCS/Getting+Started,1840,migrate,getting-started.md
/display/DOCS/Install+on+Linux,920,merge,getting-started.md
/display/DOCS/Retry+Settings,610,migrate,configure-retries.md
/display/DOCS/Retry+Settings+(old),12,retire,
/display/DOCS/API+Keys,455,retire,
/display/DOCS/Troubleshooting,380,migrate,troubleshooting.md
/display/DOCS/FAQ,700,merge,troubleshooting.md
/display/DOCS/2019+Offsite+Notes,3,retire,
DATA
```

**Step 2: the converted pages**

```bash
cat > docs/getting-started.md <<'DATA'
# Getting started

Install the client with `pip install widget-client`, then run `widget sync`.
DATA
cat > docs/configure-retries.md <<'DATA'
# Configure retries

{info}Retries count retries, not attempts.{info}

Set <span style="color:red">retries</span> on the client.
DATA
cat > docs/troubleshooting.md <<'DATA'
# Troubleshooting

If a request fails with 401, see [[API Keys]] or
[the key page](https://wiki.example.com/display/DOCS/API+Keys).
DATA
curl -sO https://raw.githubusercontent.com/johnallred/fieldguide/main/drills/migration_audit.py
```

**Step 3: audit the migration**

```bash
python3 migration_audit.py inventory.csv docs/
```

```
RETIRED  /display/DOCS/API+Keys (455 views) has no redirect
RESIDUE  configure-retries.md: raw HTML <span style="color:red">
RESIDUE  configure-retries.md: raw HTML </span>
RESIDUE  configure-retries.md: wiki macro {info}
RESIDUE  configure-retries.md: wiki macro {info}
RESIDUE  troubleshooting.md: wiki link [[API Keys]]
RESIDUE  troubleshooting.md: old host link wiki.example.com
7 finding(s); 4450/4920 views (90.4%) land on a new page
```

The first finding is the costly one. The API keys page was marked for
retirement, but 455 people read it last quarter, and switching off the wiki
would leave every one of them at a dead link. The rest is residue: wiki markup
the converter could not translate, which would render on the new site as
literal braces and tags, and two links that still point at a page on a host
that is about to disappear.

**Step 4: fix the decision and the residue**

```bash
cat > inventory.csv <<'DATA'
old_url,views_90d,decision,new
/display/DOCS/Getting+Started,1840,migrate,getting-started.md
/display/DOCS/Install+on+Linux,920,merge,getting-started.md
/display/DOCS/Retry+Settings,610,migrate,configure-retries.md
/display/DOCS/Retry+Settings+(old),12,retire,
/display/DOCS/API+Keys,455,migrate,api-keys.md
/display/DOCS/Troubleshooting,380,migrate,troubleshooting.md
/display/DOCS/FAQ,700,merge,troubleshooting.md
/display/DOCS/2019+Offsite+Notes,3,retire,
DATA
cat > docs/api-keys.md <<'DATA'
# API keys

Create a key in the console, deploy it, then revoke the old one.
DATA
cat > docs/configure-retries.md <<'DATA'
# Configure retries

!!! note
    Retries count retries, not attempts.

Set `retries` on the client.
DATA
cat > docs/troubleshooting.md <<'DATA'
# Troubleshooting

If a request fails with 401, see [API keys](api-keys.md).
DATA
python3 migration_audit.py inventory.csv docs/
```

```
0 finding(s); 4905/4920 views (99.7%) land on a new page
```

The remaining 0.3 percent is two pages nobody reads: an old version of a page
and some meeting notes. They are retired without a redirect, which is the
right outcome for content with no readers.

**Step 5: the redirect map**

```bash
python3 migration_audit.py --redirects inventory.csv
```

```
/display/DOCS/Getting+Started  ->  /getting-started/
/display/DOCS/Install+on+Linux  ->  /getting-started/
/display/DOCS/Retry+Settings  ->  /configure-retries/
/display/DOCS/API+Keys  ->  /api-keys/
/display/DOCS/Troubleshooting  ->  /troubleshooting/
/display/DOCS/FAQ  ->  /troubleshooting/
```

Every old URL that people use goes straight to its final page, including the
two merged pages, which point at the page that absorbed them rather than at a
home page. Load this into the old host's server-side rules, or into the new
site's redirect plugin, before the wiki is switched off.

**What you built.** An inventory with a decision for every page, a converted
corpus free of the old system's markup, a redirect map covering 99.7 percent
of last quarter's traffic, and a check that blocks the switch-off until all
three are true.

## Reference

### The three decisions

| Decision | When | What happens to the old URL |
|---|---|---|
| Migrate | The page is read and still true | Redirect to its new page |
| Merge | It overlaps a page that is being kept | Redirect to the page that absorbed it |
| Retire | Nobody reads it, or it is wrong and not worth fixing | Gone, or redirected if people still arrive at it |

The inventory is a list of every page you have; the audit decides what each one
is worth. Do both before converting anything.

### Conversion residue to look for

| Residue | Looks like on the new site | Usual fix |
|---|---|---|
| Raw HTML from styling | Tags, or styling the theme cannot honor | Replace with Markdown or an admonition |
| Wiki macros | Literal `{info}`, `{code}` and friends | Map each macro to the generator's equivalent |
| Wiki links | Literal `[[Page Name]]` | Rewrite to a relative Markdown link |
| Links to the old host | Working until the switch-off, then dead | Rewrite to the new page |
| Attachments and images | Broken images | Copy into the repository and relink |
| Tables from rich editors | Garbled or flattened | Rebuild by hand; converters handle these worst |

Pandoc reads HTML, MediaWiki and Jira or Confluence wiki markup and writes
Markdown, for example `pandoc -f html -t gfm page.html -o page.md`. Its manual
warns that converting from a format richer than its Markdown is expected to
lose something, which is why the residue check exists.

### Redirects

| Rule | Why |
|---|---|
| Map every old URL to its final destination | Chains slow readers down and lose [ranking signal](seo-for-docs.md) |
| Use server-side permanent redirects (301 or 308) where possible | Client-side redirects are the fallback, not the plan |
| Never send many old pages to one unrelated page | A home page is not an answer to "where did this go?" |
| Keep redirects for at least a year, ideally indefinitely | Old links live in bookmarks, tickets and other people's pages |
| Update internal links to the new URLs | Redirects are for outsiders, not for your own pages |

For [MkDocs](mkdocs.md) sites without control over the server, the `mkdocs-redirects`
plugin writes a static page at each old path that sends readers to the new
one. That is a client-side redirect, so treat it as the fallback the table
describes.

### Sources

Opened and checked on 2026-11-23:
[Google Search Central: site moves with URL changes](https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes),
[pandoc user's guide](https://pandoc.org/MANUAL.html),
[mkdocs-redirects](https://github.com/mkdocs/mkdocs-redirects),
[Nielsen Norman Group: content inventory and auditing](https://www.nngroup.com/articles/content-audits/).

## Building it for real

The golden path audits eight invented pages, with traffic already in a table and
a converter's output already on disk. A real migration involves thousands of
pages, an export that fights back, several teams with opinions, and a switch-off
date someone else chose. These are the questions that come up, with the answer
this guide would give.

**Scale: how do you audit a corpus too large to read?** Sort by traffic and
decide in tiers. Pages with no visits in the last year and no inbound links get
a bulk retire decision that owners can appeal within a fixed window. The top
fifth of pages by traffic gets a human decision each. The middle gets converted
in bulk and flagged for review in the new [content
lifecycle](content-lifecycle.md).

**Freeze: what happens to edits made in the old system during the migration?**
Declare a content freeze on the old system for the shortest window you can
manage, usually days, not weeks. Before it, run the export repeatedly so the
conversion is a rehearsed script. If a freeze is impossible, record each page's
last modified time at export, and rerun the conversion for pages edited after it
before switching off.

**Conversion quality: how do you know the converted pages are right?** Automate
the residue check and run it in [documentation CI](documentation-ci.md) on every
converted file, failing on leftover macros, raw HTML and links to the old host.
Then compare a sample by eye against the old pages, choosing the pages with
tables, code and images, because those are where converters lose the most.
Rebuild complex tables by hand rather than patching the output.

**Redirects: where does the redirect map live, and for how long?** In the
repository, as data, reviewed like code, and loaded into the web server or CDN
as permanent redirects. Keep it indefinitely; the cost is a few lines per page,
and the old links live in tickets and other people's sites for years. Test it
after switch-off by replaying old URLs from analytics and server logs.

**Old system: when do you switch it off?** After redirects are live and
verified, not before. Make the old system read-only first, with a banner
pointing to the new site, for a period long enough for teams to notice what they
missed. Then switch it off, and watch not-found errors on old paths for a month.

**Permissions: what happens to restricted pages?** Inventory permissions with
the content, because a wiki often holds internal and customer content side by
side. Anything restricted needs its access rule decided before conversion, and
most of it belongs in a separate internal site, not behind a flag in the public
one. [Security documentation](security-documentation.md) and [partner
documentation](partner-documentation.md) cover the boundaries.

**Ownership: who decides a page's fate when its author is gone?** The area
owner, with a default. Publish the audit spreadsheet, give each area owner a
deadline, and state that undecided pages with low traffic will be retired and
the rest migrated as is. Silence then has a known result, and the migration does
not wait on the slowest team.

**Machine readers: does a migration affect search and AI answers?** Yes, and it
is checked the same way. Search engines and [RAG](rag.md) indexes both hold the
old URLs, so submit the new sitemap, keep redirects permanent, and reindex any
retrieval system from the new source in the same release. Verify with
[findability](findability.md) checks on the queries that drove the most traffic
before the move.

## Explaining it to your team

**How to explain it.** Lead with traffic, not page counts. "We have eight
pages, but what matters is that 4,920 visits a quarter land on them. Every
decision is about where those readers end up. Retire what nobody reads, merge
what overlaps, and give every page people still use a redirect, so switching
off the wiki breaks nobody's bookmark."

**The follow-up is usually "can we just migrate everything and clean up
later".** You can, and later rarely comes. Every page that crosses the
migration unexamined is a page someone now maintains under version control,
with review and CI on every change. Deciding before converting costs one
column in a spreadsheet; deciding afterward costs a pull request per page.

**The tradeoff to name.** A thorough inventory and audit is slow, and the
pressure to show the new site working pushes against it. For a small corpus,
converting first and auditing in the new repository is fine. The order
matters most when the corpus is large, the old site has outside traffic, or
the switch-off date is fixed.

**One sharper point.** The redirect map is the part of a migration readers
experience, and the part least often reviewed. A converter's mistakes are
visible on the new site and get fixed; a missing redirect is invisible to the
team and fails silently for every reader who arrives from a search result, a
support ticket or someone else's page.

## Putting it into practice

**The work product.** An inventory of a real corpus with traffic and a decision
per page, a residue check run over the converted output, and a redirect map
loaded before the old system goes away.

**Three things to do, in order:**

1. Run the golden path, then export the page list and 90-day traffic for a
   real wiki space. Expect a large share of its pages to have almost no views.
2. Convert three pages with pandoc and run the residue check on them. Write
   down every residue type it finds before converting the rest.
3. Build the redirect map and confirm, after the switch-off, that a sample of
   old URLs from last quarter's analytics still land on the right page.

**How to tell it is working.** The drill above runs in this guide's test suite
and its output is the output quoted here. The corpus is invented and the drill
does not run a converter, so the [demonstrated](../demonstrated.md) page
records the concept as partial. In a real migration, the sign is that
not-found errors from old URLs stay flat after the switch-off.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Site Moves and
  Migrations](https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes),
  Google Search Central, last updated 2026. The search engine's own checklist
  for moving URLs: building the mapping from sitemaps, logs and analytics,
  permanent server-side redirects, and what to monitor afterward.
- [Pandoc User's Guide](https://pandoc.org/MANUAL.html), pandoc project,
  undated. The reference for the converter most migrations use, including its
  list of wiki input formats and its warning that converting from a richer
  format loses information.
- [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html), R.
  Fielding, M. Nottingham and J. Reschke (editors), IETF, 2022. The standard
  that defines the redirect status codes; section 15.4 explains why 307 and 308
  exist alongside 301 and 302.
- [Content Inventory and Auditing
  101](https://www.nngroup.com/articles/content-audits/), Anna Kaley, Nielsen
  Norman Group, 2020. How to build the inventory and run the audit that decide
  each page's fate before anything is converted.

## Related

- [Retiring content](content-retirement.md), the third decision, in more depth
- [Docs-as-code](docs-as-code.md), where the migrated corpus ends up
- [Link checking](link-checking.md), for the internal links the migration rewrites
- [Crawlability](crawlability.md), the search side of moving URLs
- [Content models](content-model.md), the structure to convert into rather than out of
