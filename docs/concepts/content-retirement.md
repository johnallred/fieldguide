---
title: Retiring content
summary: "Deleting a page without breaking the links to it, and why corpora only ever grow."
description: "Deleting a page without breaking the links to it, and why corpora only ever grow."
diataxis: how-to
audience: developer
concept: content-retirement
tags: [ia, supporting]
---

# Retiring content

*Deleting a page without breaking the links to it, and why corpora only ever grow.*

`supporting` · difficulty 2 · 3h

> Deciding what to retire, and removing it without breaking what links to it.

**Prerequisites:** [Content lifecycle and governance](content-lifecycle.md)

**Leads to:** [Content migration](content-migration.md)

## What it is

Removing a page from the corpus on purpose: deciding it should go, redirecting
its URL, and dealing with everything that pointed at it. Retire belongs
alongside build and fix as one of three outcomes of measurement, which is more
than most teams manage, because most teams have no third option.
The decision to retire comes from [prioritization](docs-prioritization.md); this page is about carrying it out.

The mechanics are easy. The reason corpora only ever grow is not technical.

## Overview

Most documentation work adds pages. Retirement is the work that removes them,
and it exists because a corpus that only grows gets worse with age even when
every new page is good. Stale pages compete with current ones in search, give
confident wrong answers through [retrieval](rag.md), and take reviewer time away
from the pages readers use. Retiring a page means deciding it should go, sending
its readers somewhere useful, and cleaning up everything that pointed at it.

**The mechanics are old and well understood.** The web has had a vocabulary for
removed pages since its early standards: a permanent redirect when a successor
exists, a not-found or gone response when none does, and a link update so that
nothing internal bounces through the redirect. HTTP's 410 status exists for
exactly this, a resource removed on purpose with no forwarding address. Large
public publishers such as GOV.UK go further and distinguish withdrawing a page
(it stays, with a banner saying it is no longer current) from unpublishing it
(it goes, usually with a redirect). That distinction maps well onto
documentation, where a deprecated page for an old version is often more honest
than a deleted one.

**Retirement has three parts, and only one of them is technical.** The
*decision* says this page costs more than it is worth, and it needs evidence:
traffic, [search log analysis](search-log-analysis.md), support tickets and the
age of the page in the [freshness](freshness-monitoring.md) queue. The
*execution* is the redirect or tombstone, the internal link rewrite, removal
from navigation, and removal from every index that might still serve it. The
*record* says why, so the decision is not argued again next year. Teams usually
manage the second part and skip the first and third.

**The hard part is permission, not tooling.** Authoring has owners and deletion
rarely does. Removing a page feels like destroying someone's work, and "someone
might need it" is unanswerable without data. The answer this page gives is a
written policy that makes retirement the default for pages that meet stated
criteria, owned by the [content lifecycle](content-lifecycle.md) rather than
negotiated page by page. [Docs prioritization](docs-prioritization.md) is where
the decision is made; this page carries it out.

**There are alternatives to deleting, each with a cost.** *Deprecating* keeps
the page with a banner, which is right for features that still exist in
supported versions and wrong as a permanent compromise, because a deprecated
page still needs maintenance. *Archiving* moves pages to a separate, unindexed
section, which keeps history available but still leaves the pages reachable.
*Merging* folds a page into a better one and redirects to the right anchor.
Deletion with a redirect is the cleanest result and the least common.

**AI changed what retirement has to reach.** A page removed from the site can
live on in a [vector store](vector-stores.md), an [llms.txt](llms-txt.md) file,
a search engine's cache or a support bot's prompt, and from there it answers
questions with a citation to a page that no longer exists. Retirement checklists
written before retrieval systems became common rarely include those artifacts,
which makes them the step most teams miss today.

**For documentation work, retirement is the third outcome of measurement.**
Build what is missing, fix what is wrong, and retire what is no longer worth
keeping. Without the third option, measurement produces only more work, and the
corpus grows until nobody can maintain it. [Content
migration](content-migration.md) is the cheapest moment to retire in bulk,
because every page needs a decision anyway.

## How this applies to your role

This matters because an unretired corpus degrades in a way that no amount of writing fixes.
Every stale page competes with a current one in search, dilutes
[retrieval](rag.md), and costs a reviewer attention. Past a certain size the
most valuable documentation work available is deletion, and nobody is
authorized to do it.

Treating retirement as a measurement outcome is the important part. The
decision to retire needs evidence, which means it needs the
[measurement](docs-analytics.md) category to exist first, and it means the answer to
"can we delete this" stops being a matter of opinion.

## The golden path

Retire a page properly, then find the configuration that decides whether a
mistake is loud or silent. About twenty-five minutes.

**Step 1: a redirect**

````bash
mkdir -p retire-demo/docs && cd retire-demo
pip install --quiet mkdocs mkdocs-redirects

cat > mkdocs.yml <<'EOF'
site_name: R
plugins:
  - redirects:
      redirect_maps:
        old-guide.md: new-guide.md
EOF
printf '# New guide\n\nThe current content.\n' > docs/new-guide.md
printf '# Home\n\nSee the [new guide](new-guide.md).\n' > docs/index.md

python3 -m mkdocs build -q
````

**Step 2: see what the retired URL now serves**

```bash
python3 -c "
import re
from pathlib import Path
h = Path('site/old-guide/index.html').read_text()
print(re.search(r'<meta[^>]*refresh[^>]*>', h).group(0))
"
```

```
<meta http-equiv="refresh" content="0; url=../new-guide/">
```

A generated page containing a **client-side** meta refresh. Note what that is
not: it is not an HTTP 301. The distinction matters, because a 301 transfers
accumulated ranking signals to the new URL and a meta refresh is a weaker,
slower signal that [search engines](seo-for-docs.md) treat with more suspicion. On static hosting
this is often all you can do; if you control the server or the CDN, prefer a
real 301 and keep the meta refresh as the fallback.

**Step 3: point the redirect at nothing**

```bash
sed -i 's/new-guide.md$/gone.md/' mkdocs.yml
python3 -m mkdocs build 2>&1 | grep -i redirect
echo "exit=${PIPESTATUS[0]}"   # the build's status, not grep's
```

```
WARNING - Redirect target 'gone.md' does not exist!
exit=0
```

The plugin notices, declines to generate the redirect page, and the build
succeeds. So the retired URL becomes a hard 404 rather than a redirect to a
404, which is better than it could have been, and the build still exits zero.

**Step 4: make it loud**

```bash
python3 -m mkdocs build --strict >/dev/null 2>&1; echo "exit=$?"
```

```
exit=1
```

With `--strict`, a dangling redirect target fails the build. Measured
behavior, all three cases:

| Case | Build | Result |
|---|---|---|
| Valid redirect | exit 0 | Meta refresh page generated |
| Dangling target | exit 0, with a warning | No page; retired URL 404s |
| Dangling target, `--strict` | exit 1 | Nothing ships |

**Step 5: deal with what pointed at the page**

The redirect handles external links. Internal references are a separate problem
and the one that is usually forgotten:

```bash
grep -rn "old-guide" docs/ | grep -v "^docs/old-guide"
```

Internal links should be **rewritten to the new target**, not left to bounce
through the redirect. A corpus whose internal links all pass through redirects
accumulates chains, and a chain eventually contains a broken hop that
[link checking](link-checking.md) cannot see, because each individual hop
resolves.

**What you built.** A retirement that redirects, a check that makes a mistaken
target fail, and a rule about internal links that keeps chains from forming.

## Reference

### The retirement checklist

| Step | Why |
|---|---|
| Decide, with evidence | Traffic, [support deflection](support-deflection.md), [repeat questions](repeat-questions.md) |
| Pick the successor, or accept there is none | A redirect needs a target |
| Rewrite internal links to the successor | Prevents redirect chains |
| Add the redirect | External links and bookmarks |
| Remove it from navigation and any index | Otherwise it is reachable and gone |
| Remove it from retrieval artifacts | A deleted page still in a [vector store](vector-stores.md) still answers |
| Note the retirement somewhere | So the decision is not relitigated annually |

The retrieval row is new and easy to miss. A page removed from the site but
still present in an index or an [`llms.txt`](llms-txt.md) keeps answering questions from
beyond the grave, and the answer looks authoritative.

### When not to redirect

| Situation | Do this instead |
|---|---|
| No successor exists | A 410 Gone, or a tombstone page explaining the removal |
| The content was wrong, not outdated | Say so on the tombstone; a silent redirect looks evasive |
| The page documented a removed feature | Point at the migration path, not the nearest page |
| It is one of many pages merged into one | Redirect to the anchor, not just the page |

Redirecting to a vaguely related page is worse than a 404. A reader who lands
somewhere that does not answer their question and shows no sign of knowing
what they asked has had their time wasted twice.

### Why corpora only grow

| Obstacle | Reality |
|---|---|
| Nobody owns deletion | Authoring has owners; removal usually does not |
| It feels like destroying work | Git has it forever; this fear is unfounded and real |
| Someone might need it | Possibly, and the measurement tells you |
| It might break a link | Solved, and it is the stated reason more often than the real one |
| No policy exists | So every deletion is a negotiation |

The fix is a written policy that makes deletion the default outcome for pages
meeting stated criteria, so that removal needs no new argument each time. That
is governance, not tooling, which is why this page sits downstream of
[content lifecycle](content-lifecycle.md).

### Evidence that justifies retirement

| Signal | Threshold worth discussing |
|---|---|
| Page views | Near zero over a full release cycle |
| [Search exits](search-log-analysis.md) | People find it and immediately leave |
| Support tickets citing it | Readers are being misled by it |
| Its subject no longer exists | Automatic candidate |
| Its [freshness](freshness-monitoring.md) queue age | Perpetually overdue and never claimed |

The last row is the useful one in practice. A page that has been in the review
queue for four quarters without an owner claiming it is a page nobody is
willing to maintain, and that is the evidence.

## Building it for real

The golden path retires one page in a small site where the author owns
everything, the successor is obvious and nothing else holds a copy. Real
retirements involve pages other teams link to, versions still in support, search
engines, retrieval indexes and people who object. These are the questions that
come up, with the answer this guide would give.

**Policy: what criteria make a page a retirement candidate by default?** Write
three and publish them. The subject no longer exists in any supported version.
The page has had near-zero views across a full release cycle and no inbound
links from the product or support macros. Or the page has sat unclaimed in the
review queue for four quarters. A page meeting one criterion is retired unless
its owner objects within a fixed window, such as two weeks.

**Redirect or gone: which response should a retired URL return?** Redirect when
a successor answers the same question, to the right anchor, in one hop. Return
410 Gone, or a tombstone page with a 404 or 410 status, when nothing does.
Google treats 404 and 410 alike for indexing, so choose 410 for the honesty it
gives other clients, not for ranking. Never redirect to the home page or a
loosely related page.

**Versioned docs: how do you retire a page that is still true for an old
release?** Do not delete it; deprecate it inside that version's docs, with a
banner pointing to the current version, and remove it from the current version's
navigation and search. Retire the whole version on the product's end of life
date, with a redirect from each old path to its current counterpart where one
exists. [Versioning](versioning.md) covers the mechanics.

**Retrieval indexes: how do you make sure a retired page stops answering?**
Drive index updates from the same publish that removes the page, and delete by
source path, not by guessing which chunks came from it. In [documentation
CI](documentation-ci.md), compare the list of sources in the [vector
store](vector-stores.md) and in llms.txt with the list of live pages, and fail
the build on any source that no longer exists.

**Bulk retirement: how do you remove hundreds of pages safely?** In batches by
area, each a single reviewed change containing the deletions, the redirects and
the internal link rewrites. Run [link checking](link-checking.md) in strict mode
on the result, and replay a sample of old URLs from server logs after release.
Watch not-found errors for a month; a spike on one path means a redirect is
missing.

**Redirect map: how do you stop it becoming its own maintenance problem?** Keep
it as data in the repository and check it in CI for chains and loops, collapsing
each chain to a single hop to the final destination. Review it yearly and drop
entries for old URLs that have had no traffic for several years. Each entry
should carry the retirement date and a short reason.

**Objections: what do you do when a team says a page must stay?** Ask who reads
it and how they get there, then check the data. If the page is needed, it needs
an owner, and the objecting team becomes that owner with a review date. A page
that someone wants kept but nobody will maintain is the strongest case for
retirement there is.

**Records: where should the decision be recorded?** In the commit or pull
request that removes the page and beside its redirect entry, not in a separate
spreadsheet. Git keeps the deleted content, so restoring a page is a revert.
Recording the reason next to the change is what stops the same page being argued
over every year.

## Explaining it to your team

**Lead with why it does not happen.** "The mechanics of retirement are a
redirect and a link rewrite. The reason corpora only grow is that authoring has
owners and deletion does not, so every removal is a fresh negotiation. The fix
is a written policy that makes deletion the default for pages meeting stated
criteria."

**The follow-up is usually about breaking links**, and it is worth naming as
the stated reason more often than the real one. Redirects solve the external
case; internal links get rewritten rather than bounced, because chains
accumulate a broken hop that link checking cannot see.

**The tradeoff to name.** Redirects are not free: each one is a permanent
entry in a map that grows forever, and after a few years the redirect map is
its own maintenance problem with chains and loops in it. Periodically
collapsing chains and dropping redirects for URLs that have had no traffic for
years is real work that nobody schedules.

**One sharper point.** A retired page still in a retrieval index keeps
answering questions. The site has deleted it, the vector store has not, and the
answer arrives with a citation to a URL that now 404s. Retirement has to reach
the retrieval artifacts, and that step is missing from essentially every
retirement checklist written before 2023.

## Putting it into practice

**The work product.** A retirement that happened: a redirect, the internal links
rewritten in the same commit, and a written policy that authorized it.

**Three things to do, in order:**

1. Run the golden path. Step 3 and step 4 together are the point: the mistake
   is silent unless you have `--strict`.
2. Find your lowest-traffic page and try to retire it. Whatever blocks you is
   the actual obstacle, and it is probably not technical.
3. Check whether anything in your retrieval pipeline would notice a deleted
   page. Usually nothing does.

**How to tell it is working.** Neither of this guide's
repositories has retired anything, which the [demonstrated](../demonstrated.md)
page records, and a project with no readers has no retirement evidence to act
on. What travels is the measured behavior of the mechanism and the
retrieval-index point, which is the part of the checklist most teams are
currently missing.

### How this would be demonstrated elsewhere

A project with no readers has nothing to retire, so the mechanism here is
measured and the decision is not. Retirement is mostly a political act and the
evidence is that somebody agreed to lose something.

**What you need.** A corpus old enough to contain pages nobody should read,
and the authority to remove them. The second is the scarce one.

**What a learner would do.** Find the five oldest pages in a corpus you own,
check whether each still describes a thing that exists, and then try to delete
one. Record what happened: who objected, on what grounds, and what the
compromise was.

**What you would see.**

| Outcome | What it means |
|---|---|
| Deleted with a redirect | The healthy case, and the rarest |
| Marked deprecated instead | The usual compromise; now you maintain it forever |
| Kept because someone links to it | The link is the argument; check whether anyone follows it |
| Kept because removing it feels risky | The real reason, and it is not a documentation reason |
| Nobody could say who owns it | The finding worth reporting |

The last row is what the exercise usually produces, and it is more useful than
the deletion: a page nobody owns is a page nobody will update either.

**Why it does not commit.** A deletion leaves no artifact except an absence and
a redirect. The judgment, that this page cost more than it was worth, is a
conversation, and the strongest available evidence is a redirect map with a
reason beside each entry.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Retire outdated
  content](https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/plan-manage-content/retire-content),
  Government Digital Service, undated. A large publisher's working policy for
  retirement, with the useful distinction between withdrawing a page under a
  banner and unpublishing it with a redirect, and when each is right.
- [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html), R.
  Fielding, M. Nottingham and J. Reschke (editors), IETF, 2022. Sections 15.4.2
  and 15.5.11 define 301 and 410; the 410 text describes intentional removal as
  a web maintenance signal, which is what retirement is.
- [How HTTP Status Codes Affect Google's
  Crawlers](https://developers.google.com/search/docs/crawling-indexing/http-network-errors),
  Google for Developers, last updated 2026. How a major search engine actually
  treats redirects, 404, 410 and soft 404 responses, which settles several
  arguments about what a retired URL should return.
- [Docs for Developers: An Engineer's Field Guide to Technical
  Writing](https://link.springer.com/book/10.1007/978-1-4842-7217-6), Jared
  Bhatti, Sarah Corleissen, Jen Lambourne, David Nunez and Heidi Waterhouse,
  Apress, 2021. Its final chapter, on maintaining and deprecating documentation,
  treats removal as normal maintenance rather than an exception.

## Related

- [Content lifecycle and governance](content-lifecycle.md), which authorizes this
- [Freshness monitoring](freshness-monitoring.md), the queue that identifies candidates
- [Link checking](link-checking.md), and why redirect chains defeat it
- [Crawlability](crawlability.md), the search-engine side of removing a URL
