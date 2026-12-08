---
title: Taxonomy and controlled vocabularies
summary: "Closing a vocabulary so values can be relied on, and checking that something actually reads it."
description: "Closing a vocabulary so values can be relied on, and checking that something actually reads it."
diataxis: explanation
audience: developer
concept: taxonomy
tags: [ia, core]
---

# Taxonomy and controlled vocabularies

*Closing a vocabulary so values can be relied on, and checking that something actually reads it.*

`core` · difficulty 2 · 3h

> Agreeing the terms content is classified by, and keeping that vocabulary closed and consistent.

**Prerequisites:** [Content models](content-model.md)

**Leads to:** [Detecting terminology drift](terminology-drift.md), [Style guides and terminology management](style-guide.md)

## What it is

The set of agreed terms your content is classified by, and the decision about
which of those sets are **closed**. A closed vocabulary has a fixed list of
permitted values and a check that rejects anything else. An open one is a text
field people type into.

That distinction is the whole concept. An open vocabulary is a suggestion. A
closed one is a guarantee, and a guarantee is the only thing a pipeline can be
built on.

## Overview

Any collection of content that more than one person writes will soon describe
the same thing in several ways. One writer tags a page "developer", another
"devs", a third "Developers", and a filter for developer pages quietly misses
two-thirds of them. A taxonomy fixes this by agreeing in advance which terms
content may be classified with, and a controlled vocabulary is the list that
makes the agreement enforceable.

**The field is much older than the web.** Librarians and indexers built
controlled vocabularies, subject headings and thesauri so that a search for one
term found everything filed under it. The American standard for the practice,
ANSI/NISO Z39.19, covers how to construct, format and maintain single-language
vocabularies. It treats lists, synonym rings, taxonomies and thesauri as points
on one range, from a simple list of allowed values to a full set of
relationships between terms. The W3C later published SKOS, a data model for
sharing such vocabularies on the web, built around concepts with one preferred
label, any number of alternative labels, and broader and narrower links.

**Documentation teams rarely need the whole apparatus.** Most of the value comes
from the simplest form: a short, closed list of permitted values for a field,
and a check that rejects anything else. That is why this page treats the
closed/open distinction as the whole concept. A thesaurus with synonym mappings
is useful for search; a closed list of four page types is what makes a pipeline
possible. Heather Hedden's practical guide covers designing taxonomies
differently for tagging by hand and for automated tagging, a reminder that
structure should follow use.

**Closing a vocabulary forces a decision, and that is part of the value.** If
page type must be one of a fixed set, someone has to decide whether a page is a
tutorial or a how-to, and that argument usually reveals a page trying to be
both. Open fields let the argument be skipped, and the corpus inherits the
confusion. Frameworks such as [Diátaxis](diataxis.md) are effectively a
ready-made closed vocabulary for page type.

**The neighbors are easy to confuse.** A [content model](content-model.md) says
which fields exist. A taxonomy says what values those fields may hold.
[Metadata](metadata.md) is the values actually attached to pages. A [style
guide](style-guide.md) governs which words appear in prose, and [terminology
drift](terminology-drift.md) checks whether the corpus still obeys both. Keeping
these separate stops a style guide filling up with classification rules nobody
can enforce.

**Compared with the alternatives, a small closed vocabulary is the cheap,
reliable option.** Free tags cost nothing to introduce and decay in a
predictable way: optional, so half the pages lack them; open, so synonyms
accumulate; unreliable, so nothing depends on them. Automatic classification by
a model avoids author effort and gives values no one has agreed to, which makes
them hard to audit. Search alone, with no classification, works for finding a
page by its words and fails for filtering by audience or version.

**The limits are real.** A vocabulary that is too small forces pages into the
wrong bucket, and authors will choose the least wrong value rather than raise
the problem. Every closed list needs an owner and a way to add values. And a
vocabulary can be closed, required and fully populated while still being wrong,
if nothing reads it. That is why the Reference section lists being consumed as
the third property a vocabulary needs.

**For documentation work, taxonomy is what retrieval stands on.** Every filtered
search, every audience-specific view and every
[agent-ready](agent-ready-content.md) retrieval feature is a query over a
vocabulary. Open vocabularies cap how well those features can work, regardless
of the model behind them. A few closed, required, consumed fields are worth more
than an elaborate scheme nobody maintains.

## How this applies to your role

Taxonomy sits between content modeling and metadata, which is where it
belongs: the model says a field exists, the taxonomy says what may go in it,
and metadata is the result.

The practical stake is filtering. "Show me the how-to pages for operators" is
answerable only if `diataxis` and `audience` are closed, because a query
against an open field has to guess at spellings, synonyms and capitalization.
Every retrieval feature in the [AI-ready](agent-ready-content.md) category is
a filter over a vocabulary, so a corpus with open vocabularies caps how good
retrieval can get no matter which model is behind it.

The second stake is that closing a vocabulary forces a decision. Arguing about
whether a page is a tutorial or a how-to is a useful argument, and an open
field lets everybody avoid having it.

## The golden path

Close a vocabulary, then discover the failure a closed vocabulary does not
protect against. About twenty-five minutes.

**Step 1: see what a real corpus's vocabularies look like**

```python
import collections
import re
from pathlib import Path

import yaml

fields = collections.Counter()
values = collections.defaultdict(collections.Counter)
pages = 0
for p in sorted(Path("docs").rglob("*.md")):
    m = re.match(r"^---\n(.*?)\n---\n", p.read_text(), re.S)
    if not m:
        continue
    pages += 1
    for k, v in (yaml.safe_load(m.group(1)) or {}).items():
        fields[k] += 1
        if isinstance(v, list):
            for item in v:
                values[k][str(item)] += 1
        elif isinstance(v, (str, bool)) and len(str(v)) < 30:
            values[k][str(v)] += 1
```

When this ran, the tree held 121 pages, 53 of them generated placeholders for
concepts not yet written. The figures are that run's, kept because the defect
it found is the lesson; step 4 fixed it.

```
121 pages

field        pages  coverage  values
title          121      100%  free text
summary        121      100%  free text
diataxis       121      100%  reference(53), explanation(46), how-to(22)
audience       121      100%  developer(100), new-user(13), operator(5), contributor(3)
concept         64       52%  64 distinct
tags            64       52%  core(43), ai(21), supporting(19), qa(14), dac(14) +3 more
generated       53       43%  True(53)
```

Two vocabularies look healthy: `diataxis` with three values and `audience`
with four, both at full coverage. `tags` sits at 52 percent, which means it
cannot be depended on for anything, exactly as the
[content model](content-model.md) page argues about optional fields.

**Step 2: look harder at the healthy-looking one**

`diataxis: reference` on 53 pages. Split that by whether the page was
generated:

```python
(gen_types if fm.get("generated") else hand_types)[fm.get("diataxis")] += 1
```

```
generated pages by diataxis: {'reference': 53}
hand-written by diataxis:    {'how-to': 22, 'explanation': 46}
```

Every generated page is `reference`. **No hand-written page is.**

So in this corpus `diataxis: reference` did not mean [reference documentation](reference-docs.md).
It meant "generated stub", because the placeholder generator hardcoded the
value. The vocabulary was closed, every value was legal, and the field was
lying on 44 percent of the pages.

A closed vocabulary guarantees values come from the list. It guarantees nothing
about whether they are *true*.

**Step 3: find out why nobody noticed**

```bash
grep -rn "diataxis" src/fieldguide/*.py hooks/*.py mkdocs.yml
```

```
src/fieldguide/generate.py:144:        "diataxis": "reference",
src/fieldguide/scaffold.py:102:        "diataxis: explanation",
```

Two writers, **zero readers**. Nothing consumed the field: not navigation, not
search, not a hook, not a validator. A vocabulary nobody reads is a vocabulary
that is already wrong, and nothing exists that would tell you.

That is the general rule worth taking away. What keeps a vocabulary honest is
not the list of permitted values. It is a consumer that breaks when the values
are wrong.

**Step 4: make the value honest**

A generated stub has no Diátaxis type, because it has no content. Claiming one
is the lie, so add the value that is true:

```python
DIATAXIS = ("tutorial", "how-to", "reference", "explanation", "placeholder")
```

```python
# in the placeholder generator
"diataxis": "placeholder",
```

```
all pages by diataxis:  {'how-to': 22, 'explanation': 46, 'placeholder': 53}
generated pages:        {'placeholder': 53}
```

`placeholder` is not part of Diátaxis. Adding a value the framework lacks is
the right call when the alternative is a value that is wrong: the vocabulary
describes your corpus, not a book.

**Step 5: give it a reader, so it cannot drift again**

```python
if isinstance(data, dict) and "diataxis" in data:
    if data["diataxis"] not in DIATAXIS:
        out.append(f"{page}: diataxis is {data['diataxis']!r}, "
                   f"which is not one of {list(DIATAXIS)}")
```

```
  FIRES: diataxis is 'refrence', which is not one of ['tutorial', 'how-to', ...]
```

Plus a regression test asserting that no generated page claims a type it has
not earned. The field now has a consumer, so a typo or a hardcoded default
fails a build.

**What you built.** An honest value for one field and a reader that consumes
it. Closing a vocabulary stops illegal values. Only a
consumer stops untrue ones, and a field nothing reads drifts immediately and
silently.

## Reference

### What to close and what to leave open

| Field | Closed? | Why |
|---|---|---|
| Page type (`diataxis`) | Yes | Three or four values, and filters depend on it |
| Audience | Yes | Small set; open produces "devs", "developer", "Developers" |
| Status or [lifecycle stage](content-lifecycle.md) | Yes | A workflow with unlimited states is not a workflow |
| Product area or component | Yes, from the product's own list | It must match what engineering calls it |
| Tags or keywords | Usually open, and therefore mostly useless | See below |
| Title, summary | Open | They are prose |
| Author | Open, or a people directory | Not a classification |

### Why free tags disappoint

`tags` above sits at 52 percent coverage with eight distinct values. A tag
vocabulary fails in a predictable sequence: it is optional, so half the corpus
omits it; it is open, so synonyms accumulate; nothing depends on it, because it
is unreliable; and because nothing depends on it, nobody maintains it.

If you want tags to work, close the list and require them. If you are not
willing to do both, the honest move is to delete the field rather than keep a
half-populated one implying a classification nobody can trust.

### The three properties a vocabulary needs

| Property | Without it |
|---|---|
| Closed | Synonyms and spellings accumulate, so filters miss |
| Required | Absent half the time, so nothing can depend on it |
| Consumed | Nothing breaks when values are wrong, so they go wrong |

All three, or you do not have a vocabulary. The third is the one teams skip,
and the one this guide got wrong across 53 pages.

### Taxonomy against its neighbors

| Concept | Is about |
|---|---|
| Taxonomy | Which terms are permitted, as classification |
| [Style guide](style-guide.md) | Which terms to use in prose |
| [Terminology drift](terminology-drift.md) | Whether the corpus still obeys either |
| [Metadata](metadata.md) | The values actually attached to pages |
| [Content model](content-model.md) | Which fields exist at all |

Taxonomy and style guide overlap without being the same thing. `access token`
as the canonical term in prose is a style decision; `audience: operator` as a
permitted classification value is a taxonomy decision. Confusing them produces
a style guide full of metadata rules nobody can enforce.

### Who owns the vocabulary

The product's own terms are not yours to invent. If engineering calls a
component `ingest-gateway`, your `component` vocabulary uses that string even
if a nicer name exists, because a classification that disagrees with the
product is one readers cannot map onto anything.

Where there is no external source of truth, as with page type and audience,
you own it, and the right size is the smallest set that supports a filter
somebody actually wants.

## Building it for real

The golden path closes two vocabularies in one small corpus and fixes the pages
that break. Real taxonomies live longer than the people who designed them, span
products and teams, and have to change without breaking every filter built on
them. These are the questions that come up, with the answer this guide would
give.

**Storage: where does the vocabulary live?** In one data file in the repository,
with each value's label, a one-line definition and, where useful, alternative
labels that map to it. Every consumer, the build, the linter and the search
index, reads that file. A vocabulary copied into three places is three
vocabularies.

**Enforcement: what happens when a page uses a value not on the list?** The
build fails in [documentation CI](documentation-ci.md), with a message naming
the field, the bad value and the allowed values. Do not auto-correct to the
nearest value, because a silent correction hides the case where the list itself
is missing something.

**Change requests: how does someone add a value?** Through a pull request to the
vocabulary file, with an example page that needs it and a note on why no
existing value fits. The documentation lead approves. Most requests turn out to
be synonyms, which become alternative labels rather than new values.

**Renaming and merging: how do you change a value without breaking things?** Add
the new value, map the old one to it as a deprecated alias for one release,
migrate pages with a script, then remove the alias. Reindex affected pages so
filters in the [vector store](vector-stores.md) see the new value. Never rename
in place across the corpus in one unreviewed step.

**External terms: what if the product renames a component?** Follow the product,
and treat it as a rename with an alias period. The `component` vocabulary should
be generated from, or checked against, engineering's own list, so the two cannot
drift apart unnoticed.

**Hierarchy: when do you need broader and narrower terms?** Only when a filter
actually needs to roll up, such as "all storage components". Start flat. A
hierarchy adds a maintenance cost to every change, and most documentation
filters work on a single level.

**Search: how do synonyms help readers?** Feed the alternative labels into site
search and retrieval as synonyms, so a reader typing "devs" finds developer
pages. This is where the thesaurus side of the field pays off, and it is part of
[findability](findability.md), not a reason to open the classification field.

**Multiple languages: what changes for [localization](localization.md)?** Keep
stored values as language-neutral identifiers and translate only the displayed
labels. A vocabulary whose stored values are English words will be translated by
someone, and the filters will break in that language.

## Explaining it to your team

**Lead with filtering, not tidiness.** "Closing a vocabulary is what makes
filtering possible: 'how-to pages for operators' is answerable only if those
two fields have fixed value sets. Every retrieval feature is a filter over a
vocabulary, so open vocabularies cap how good retrieval can get regardless of
the model."

**The follow-up that separates experience from theory** is what keeps a
vocabulary honest, and the answer is a consumer. I had a closed, fully
populated `diataxis` field whose value was wrong on 44 percent of pages,
because a generator hardcoded one value and nothing read the field.

**The tradeoff to name.** Every closed vocabulary is an argument you have
to have, and then a constraint contributors live with. A vocabulary that is too
small forces pages into the wrong bucket, and the mitigation is to add the
value that is true rather than making authors lie. `placeholder` is not in
Diátaxis, and adding it beat having 53 pages claim to be reference
documentation.

**One sharper point.** Free-tag fields are where taxonomies go to die, and the
failure is mechanical rather than cultural: optional means half-populated,
half-populated means nothing can depend on it, and nothing depending on it
means nobody fixes it. Either close the list and require it, or delete the
field.

## Putting it into practice

**The work product.** A closed vocabulary, a check that rejects values outside it,
and something that consumes it.

**Three things to do, in order:**

1. Run step 1 against a corpus you own and print the value distribution for
   every field. Skew is the signal: one value dominating usually means a
   default somewhere.
2. Grep for readers of your most important metadata field. If writers
   outnumber readers, that field is already wrong.
3. Pick your least reliable vocabulary and either close and require it, or
   remove it. Both are improvements; leaving it half-populated is not.

**How to tell it is working.** `docpack` validates five
front-matter fields, two of them closed vocabularies, rejected in CI. The more
useful story is this one: a closed vocabulary that was fully populated,
entirely legal and wrong on 53 pages, found by comparing the value distribution
between generated and hand-written pages, and fixed by adding an honest value
plus a consumer that fails the build.

## Further reading

Each source was opened and checked on 30 November 2026.

- [ANSI/NISO Z39.19-2005 (R2010) Guidelines for the Construction, Format, and
  Management of Monolingual Controlled
  Vocabularies](https://www.niso.org/publications/ansiniso-z3919-2005-r2010),
  NISO, 2005, reaffirmed 2010. The standard on building, formatting, testing and
  maintaining controlled vocabularies, from simple lists to thesauri.
- [SKOS Simple Knowledge Organization System
  Reference](https://www.w3.org/TR/skos-reference/), W3C Recommendation, Miles
  and Bechhofer (editors), August 2009. The data model behind most shared
  vocabularies: concepts, preferred and alternative labels, and broader and
  narrower links.
- [The Accidental Taxonomist, third
  edition](https://www.hedden-information.com/accidental-taxonomist/), Heather
  Hedden, Information Today, 2022. The standard practical book on building and
  managing taxonomies, including tagging by people versus automated tagging.

## Related

- [Content models](content-model.md), which declares that the field exists
- [Metadata for navigation and retrieval](metadata.md), the values and who reads them
- [Style guides and terminology management](style-guide.md), the prose half
- [Detecting terminology drift](terminology-drift.md), measuring whether either is obeyed
