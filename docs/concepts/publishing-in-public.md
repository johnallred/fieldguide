---
title: Publishing in public
summary: "Publishing documentation tooling openly means a stranger can run it and check it, and the most trustworthy page in a repository is the one listing what it does not demonstrate."
description: "Publishing documentation tooling openly means a stranger can run it and check it, and the most trustworthy page in a repository is the one listing what it does not demonstrate."
diataxis: how-to
audience: developer
concept: publishing-in-public
tags: [edu, supporting]
---

# Publishing in public

*Publishing documentation tooling openly means a stranger can run it and check it, and the most trustworthy page in a repository is the one listing what it does not demonstrate.*

`supporting` · difficulty 1 · 4h

> Publishing your documentation tooling and work openly, and doing it safely.

## What it is

Putting your team's documentation tooling, samples and writing where a
stranger can run it: open-source contributions, public repositories, published
write-ups on [docs-as-code](docs-as-code.md), [AI-assisted documentation](llm-content-lifecycle.md) or [knowledge engineering](knowledge-architecture.md).
Its defining property is that it is verifiable: a reader can clone the thing
and find out.

That property is the entire point, and it sets a bar that most published
repositories do not clear. A repository that cannot be run is a claim. A
repository a stranger clones, installs and tests in five minutes is evidence.

## Overview

Work shown inside a team is explained by its author. Work published in public is
checked by its reader, who has never met the author and has only what is in the
repository. That shift, from explanation to verification, is what makes
publishing in public both valuable and demanding, and it is why this page treats
it as an engineering discipline rather than self-promotion.

**The conventions come from open source.** GitHub's Open Source Guides name four
documents every project should include: a license, a README, contribution
guidelines and a code of conduct, placed at the root under standard names so the
platform can find and display them. The README contract in the reference is a
sharper version of the second item, written for a stranger who will give the
repository ninety seconds.

**A license is not optional.** Without one, a published repository is under
exclusive copyright by default, and a reader has no permission to copy, modify
or reuse it, whatever the hosting platform lets them click. Choose a License,
GitHub's guide to the question, says plainly that viewing or forking a public
repository does not grant the right to use it. A repository without a license
can be read and admired but not adopted, which defeats most of the reasons to
publish.

**Public means the whole history.** Every commit, branch and tag is published
along with the current files. GitHub's guidance on removing sensitive data
starts with the step people skip: revoke or rotate the exposed secret, because a
rewritten history does not reach old clones and forks. Rewriting also changes
commit hashes and can disrupt open pull requests. Prevention is far cheaper, and
GitHub runs secret scanning on public repositories at no cost.

**Published work takes several forms.** A runnable repository, an upstream
contribution, a written account of a real problem, a published site and a talk
each reach different readers at different cost, as the reference table shows.
They reinforce each other. A write-up is more credible when it links to code a
reader can run, and code travels further with an account of why it exists.

**Honest limits do more than any feature.** A repository that names what it does
not demonstrate gives the reader a way to calibrate every other claim. That is
the counterintuitive center of this page, and it connects to [cold-start
testing](coldstart-testing.md) and [reproducible
environments](reproducible-environments.md): the claims a stranger can test most
easily are the ones that must be true.

**There are real limits and costs.** A public repository invites issues, pull
requests and questions that someone has to answer or explicitly decline. Work
done for an employer may not be yours to publish, and internal names, hosts and
customers leak easily into examples. And publishing proves that the work runs,
not that anyone found it useful; reactions from strangers are a separate thing
to observe.

For documentation work, publishing in public is the rare case where the work
itself is the visible object. A [doc test harness](doc-test-harness.md), a
linter or a [sample gallery](sample-apps.md) that another team can clone and run
spreads without meetings. It also holds the author to the standard this field
asks of everyone else's docs: that a reader can follow them and get the promised
result.

## How this applies to your role

This matters because developer-facing teams increasingly publish their tooling, samples and
pipelines, and published work has a reader you cannot brief. Internal work can
lean on context: the reader knows the team, the history and whom to ask.
Published work is judged by a stranger who has only what is in the repository,
and that is the most demanding review your work will get.

It is also how other teams adopt what you built. A linter, a [doc test harness](doc-test-harness.md)
or a [sample gallery](sample-apps.md) that another team can clone and run spreads without a
meeting. One that only works on your machine does not spread at all.

There is a third reason, specific to this field. Documentation work is mostly
invisible in its outcomes: when it succeeds, nothing happens, support volume
quietly fails to rise, and the credit accrues to the product. A public
repository is the one place the work itself is the object, rather than its
absent consequences.

## The golden path

Audit a repository for publication, discover the audit is mostly noise, and
fix the audit rather than the repository. About twenty-five minutes. This runs
against the two repositories behind this guide, as they stood before they were
published, so every finding was real.

**Step 1: the obvious checks**

```python
PLACEHOLDERS = {
    "example-org URL":   re.compile(r"github\.com/example/"),
    "example.com":       re.compile(r"\bexample\.com\b"),
    "TODO or FIXME":     re.compile(r"\b(TODO|FIXME|XXX)\b"),
    "angle placeholder": re.compile(r"<your[- ]"),
    "unfilled year":     re.compile(r"Copyright \[|\[year\]|\[fullname\]"),
    "container path":    re.compile(r"/mnt/user-data|/home/claude|/tmp/claude"),
}
```

```
=== fieldguide            (142 files)
  example-org URL      9 hits in 4 files
  example.com          6 hits in 3 files
  TODO or FIXME        7 hits in 4 files
  angle placeholder  clean
  unfilled year      clean
  container path     clean

=== docpack               (42 files)
  example-org URL      1 hit
  example.com          2 hits
  TODO or FIXME        7 hits in 5 files
```

Thirty-two hits, twenty-two of them in `fieldguide`. The two useful results are
the clean rows: no unfilled license
fields, and no container paths, the second being the one that would have been
genuinely embarrassing.

**Step 2: read `fieldguide`'s twenty-two hits, and find that four are real**

```
src/fieldguide/scaffold.py:101   summary: 'TODO: one sentence on ...'
docs/explanation/why-a-registry.md:23   "three paragraphs of `TODO`"
tests/test_scaffold.py:101       assert "TODO" in meta.summary
docs/concepts/crawlability.md    curl -s https://example.com/docs/page/
```

The TODO hits are a scaffold that deliberately *writes* TODO placeholders,
prose *about* TODO markers, and tests asserting the placeholder exists. The
`example.com` hits are a domain reserved by RFC 2606 for exactly this purpose,
so a sample command using it is correct and one using a real domain would not
be.

```
22 hits, 4 real: 82% noise
```

An audit whose output is 82 percent noise is an audit nobody runs twice,
which is the same failure as a badly aimed [documentation
gate](developer-advocacy.md) and for the same reason.

**Step 3: the obvious fix makes it worse**

Add an allowlist of the files where a hit is legitimate:

```
not ready to publish, 9 finding(s):
  docs/concepts/mkdocs.md:63             site_url: https://example.github.io/widget/
  docs/concepts/preview-deployments.md:55   site_url: https://example.github.io/widget/
  docs/concepts/preview-deployments.md:91   sed -i 's|site_url:.*|...pr-123/|'
  ... four more in the same page ...
  mkdocs.yml:6                           site_url: https://example.github.io/fieldguide/
  mkdocs.yml:7                           repo_url: https://github.com/example/fieldguide
```

Seven new false hits. The golden paths on those pages legitimately show
`site_url:` lines for a fictional `widget` project, and an allowlist cannot
anticipate that, because the next page to do the same thing is not in the list
yet.

**Step 4: scope by file role instead**

A placeholder URL is a defect when it is **this repository's own published
identity**, and illustration everywhere else. So read only the files that carry
that identity:

```python
OWN_CONFIG = ("mkdocs.yml", "pyproject.toml", "setup.cfg", "README.md", "LICENSE")
```

```
examined 143 files under fieldguide

not ready to publish, 2 finding(s):
  mkdocs.yml:6  placeholder URL in this repository's own identity
      site_url: https://example.github.io/fieldguide/
  mkdocs.yml:7  placeholder URL in this repository's own identity
      repo_url: https://github.com/example/fieldguide
exit=1
```

Two findings, both real: a published site whose canonical URL and whose "edit
this page" links point at an organization that does not exist.

**Step 5: the transfer test, which settles the argument**

Run the same script, unchanged, against the other repository:

```
examined 42 files under docpack

not ready to publish, 9 finding(s):
  src/docpack/scaffold.py:255   summary = summary or f"TODO: one sentence ..."
  tests/test_scaffold.py:94     assert "TODO" not in text
  ... five more TODO hits ...
  mkdocs.yml:3                  placeholder URL in this repository's own identity
  mkdocs.yml:4                  placeholder URL in this repository's own identity
```

That output is both checks together. The role-scoped check traveled perfectly:
its two findings, the placeholder URLs in `mkdocs.yml`, are both real, on a
repository it had never seen. The allowlist-scoped check did not travel at all:
the seven TODO hits are its false positives, because the allowlist named
`fieldguide`'s paths.

That is the general lesson and it is not about publishing. **A check scoped by
what a file is for transfers; a check scoped by a list of exceptions is a
record of one repository's history.** The same distinction decided the
documentation gate on the [developer advocacy](developer-advocacy.md) page,
found independently, from the other direction.

**Step 6: the gate flags the page describing the gate**

Writing this page and re-running the script produced twelve findings, eleven of
them in this file: it quotes TODO markers while explaining them, and it quotes
the container-path pattern itself.

The pattern-definition case has a role-based answer, since a line that defines
a pattern is not a line leaking what the pattern matches, and one condition
fixes it everywhere. The TODO case does not. **TODO is simultaneously a marker
and a word**, so no property of a file distinguishes the scaffold that writes
placeholders, the tests asserting on them, and the four pages discussing them
from genuine unfinished work. The allowlist had reached four files and acquired
eleven new false hits the moment another page mentioned the subject.

So the check was deleted, with the reasoning left in the source:

```python
# A TODO check used to live here and has been removed, which is the most
# useful thing this script has to say.
#
# It cannot be scoped by role, because TODO is simultaneously a marker and
# a word. ... A TODO marker is better caught on the diff, by review, where
# the question "is this line new unfinished work" is answerable.
```

Deleting a check is an unpopular outcome and it was the right one. The three
that remain ask about a file's role rather than its vocabulary, and the proof
is the same script run on both repositories with nothing changed between them:

```
examined 143 files under fieldguide        examined 42 files under docpack
not ready to publish, 2 finding(s):        not ready to publish, 2 finding(s):
  mkdocs.yml:6  placeholder URL ...          mkdocs.yml:3  placeholder URL ...
  mkdocs.yml:7  placeholder URL ...          mkdocs.yml:4  placeholder URL ...
exit=1                                     exit=1
```

Two findings each, both real, zero noise, across a 143-file repository and a
42-file one. Those are the figures from the run that settled the argument, when
the URLs were still placeholders and both repositories were smaller; step 8 has
the current state.

**Step 7: what is left, and why it stays**

The two findings cannot be fixed here, because nobody knows the real URL until
the repository has a home. That is the correct outcome for a pre-publication
gate: it converts "remember to change the URL" into a command that exits 1, and
it is deliberately **not** in CI, because a check that fails every build until
publication day is a check people learn to ignore.

**Step 8: the findings close, and the roster was incomplete**

The repositories have a home, so the four placeholders are real URLs now and
both checks pass:

```
examined 173 files under fieldguide        examined 60 files under docpack
ready to publish                           ready to publish
exit=0                                     exit=0
```

Closing them found something, and it is the more interesting half of this
page's argument rather than a footnote to it.

**The script said "ready to publish" while two placeholder repository links sat
on a published page.** `demonstrations.yaml` carries each repository's own URL
in its `projects` block, the generated [demonstrated](../demonstrated.md) page
prints both as links, and that file was not in `OWN_CONFIG`. So the gate cleared
a repository whose own index pointed twice at an organization that does not
exist.

Note the shape of that failure against the shape of the allowlist's. The
allowlist was wrong in principle: it scoped by a list of exceptions, so it could
not travel and could not anticipate the next page. Role-scoping is right in
principle and was wrong in fact, because **the roster of files that carry the
role was incomplete**, and nothing in the idea of role-scoping tells you when
you have finished enumerating the role. That is a quieter failure and an easier
one to make twice: the check looked principled, transferred perfectly to another
repository, and still missed two live defects.

So the sharpened lesson is narrower than step 5's. A check scoped by what a file
is for transfers, and it is only as complete as your list of what carries that
purpose, which is a judgment the scoping cannot make for you. The roster is
now six files, and the reason `demonstrations.yaml` is on it is written beside
it, because the next person to add a file that publishes an identity will not
think to look here.

**What you built.** A pre-publication gate at full precision on two
repositories, six revisions of it, one check deleted for being unscopeable, a
demonstrated transfer test, four findings held open until they could honestly be
closed, and then a seventh revision because closing them showed the gate had
been passing a repository it should have failed.

## Reference

### What a stranger checks in ninety seconds

| They look at | They conclude |
|---|---|
| Does the README say what this is, in one line | Whether to continue |
| Can I install and run it from the README alone | Whether it is real |
| Is there a test suite, and does it pass | Whether it is maintained |
| Is the CI badge green, or absent | Same, faster |
| Does the commit history look like work or like a dump | Whether it was built or assembled |
| Does it say what it does not do | Whether to trust the rest |

The last row is the one people leave out and the one that does the most work,
which is the subject of the next table.

### Honest limits as a feature

This guide publishes a [demonstrated](../demonstrated.md) page listing every
concept for which neither repository contains a working example. It is, on the
face of it, a page about what is missing.

| Without it | With it |
|---|---|
| Every claim is equally weighted | The reader knows which claims are evidenced |
| A reader who finds a gap finds a lie | A reader who finds a gap finds it already named |
| Trust collapses at the first gap | Trust survives, because the gaps are the author's own list |

A repository that states its limits is making a verifiable claim about its
authors' judgment, and readers trust that more than any of the work itself.
It is also the cheapest page to write and the hardest to write honestly.

### What counts as published work

| Form | What it gives a reader | Effort |
|---|---|---|
| A runnable repository | Something to run, adopt and maintain | High |
| An upstream contribution that was merged | A fix in the tool they already use | Medium, and gated by review |
| A written account of a real problem | The reasoning, which travels further than the code | Low to medium |
| A published site built by the thing | Proof that the thing works | Low, once the repo exists |
| A talk recording | The overview, for people who will not read | Medium |
| A list of technologies | Nothing | Low |

An upstream merge is the most useful contribution per unit of effort, because
it lands where readers already are and somebody else's maintainer agreed. A
repository of your own is the most complete, because it shows the parts review
never sees: what you chose to check,
what you chose to leave out, and whether you wrote down the limits.

### The README contract

| Section | Answers |
|---|---|
| One line at the top | What is this |
| [Quick start](quickstarts.md), copy-pasteable | Can I run it |
| What it is for, honestly scoped | Should I |
| How it is organized | Where do I look |
| What it does not do | Can I trust the rest |
| License | May I |

Every claim in the quick start is a claim a stranger will test within two
minutes, which makes it the highest-risk prose in the repository. This guide's
README asserted 72 tests when there were 119, uncaught for the project's whole
life, until the [capability gate](developer-advocacy.md) read it.

### Before publishing anything

| Check | Why it bites |
|---|---|
| No container or local paths | Reveals the machine, breaks every copy-paste |
| License has a real name and year | A repository without one is unusable, politely |
| Own `repo_url` and `site_url` are real | Edit links and canonical URLs point at nothing |
| The README's commands exist | The first thing anyone runs |
| The README's numbers are current | They go stale silently |
| No credentials, in any file or any commit | History is public too |
| A clean clone passes its own tests | [Cold-start testing](coldstart-testing.md), applied to yourself |

## Building it for real

The golden path checks one repository before it is published. Publishing for
real involves an employer's rights, licenses, secrets already in history,
strangers who open issues, dependencies that age and a repository that has to
stay runnable after the attention fades. These are the questions to answer, with
the answer this guide would give.

**Rights: what are you allowed to publish?** Only what you own or have written
permission to release. For work done on the job, go through the employer's open
source process before the first public push, and get the approval in writing.
Strip internal product names, hosts, customers and screenshots, even from
material you are cleared to publish.

**Licensing: which license?** A permissive license such as MIT or Apache 2.0 for
code, a Creative Commons license for prose if the prose is meant to be reused,
and a statement in the README saying which applies to what. Pick the license
before publishing, not after the first adopter asks. See the No License page in
the further reading for what happens otherwise.

**Secrets: how do you keep them out, and what if one gets in?** Run a secret
scanner before commit and keep the platform's secret scanning and push
protection on. If a secret is ever pushed, treat it as compromised: revoke or
rotate it first, then decide whether to rewrite history. Rewriting without
rotating protects nothing, because copies already exist.

**History: publish the real history or a fresh one?** The real history, if a
scan of every commit is clean, because it shows how the work was built. If the
history contains anything you cannot publish, start a new repository from the
current tree and say so in the README, rather than rewriting the old one in
place.

**Placeholders: how do you write examples safely?** Use the names RFC 2606
reserves for examples and testing, such as `example.com` and the `.example` and
`.test` domains, never real-looking hosts or someone else's domain. Reserved names are
also easy for a pre-publication scanner to recognize, which keeps its findings
honest.

**Staying runnable: how do you keep it working months later?** Run the test
suite on a schedule, not only on change, from a clean clone in
[CI](documentation-ci.md), with dependencies pinned and updated deliberately. A
repository that passed on the day it was published and fails a stranger six
months later is worse than one never published.

**Strangers: what do you owe people who open issues?** A clear statement in the
README of the support level: maintained, best effort or provided as is. Then
keep to it. Turn off the features you will not monitor, such as discussions or a
wiki. Silence on open issues reads as abandonment, and abandonment reads back
onto every claim in the repository.

**Ownership: personal account or organization?** Team tooling belongs under the
team's or employer's organization, with at least two maintainers, so it survives
one person leaving. Personal work belongs under a personal account. A team tool
under one person's account becomes an orphan when that person moves on.

**Success: how do you know publishing worked?** Not by stars. By a stranger
running it from the README without help, another team adopting it, or an
upstream maintainer merging a contribution. Record those when they happen; they
are the evidence the effort was worth it, and the absence of them after a year
is evidence too.

## Explaining it to your team

**Lead with verifiability.** "Published work is checked by the reader instead
of explained to them. A repository that cannot be run is a claim; one a
stranger clones and tests in five minutes is evidence, and that is a much
higher bar than most published repositories clear."

**The follow-up is what you would check before publishing, and the useful
answer is about the checker.** My first pre-publication audit produced
thirty-two hits across two repositories, and of `fieldguide`'s twenty-two,
four were real: the rest were a
scaffold that deliberately writes TODO placeholders, prose about TODO markers,
and `example.com`, which RFC 2606 reserves for exactly that use. Eighty-two per
cent noise, and an audit that noisy is one nobody runs twice.

**The part worth telling in full.** The fix that looked obvious, an allowlist
of files where a hit is fine, made it worse: seven new false hits, because
golden paths legitimately show `site_url:` lines for a fictional project.
Scoping by file role instead, a placeholder URL is a defect only in the
repository's own identity files, took it to two findings, both real. Then I ran
it unchanged against the second repository: the role-scoped check transferred
perfectly, the allowlist-scoped one produced seven false hits on first contact.
A check scoped by what a file is for travels; a check scoped by exceptions is a
record of one repository's history.

**And the ending, which is the part worth telling.** Writing the page about
the script made the script fail on the page, eleven times, because the page
quotes the markers it explains. One of those had a role-based fix. The TODO
check did not, because TODO is simultaneously a marker and a word, so no
property of a file separates deliberate placeholders from unfinished work. I
deleted the check and left the reasoning in the source. Three checks remain and
they produce two findings on a 143-file repository and two on a 42-file one,
both real, with nothing changed between the runs.

**The counterintuitive point.** The most trustworthy page in a published repository is the one listing what it does not
demonstrate. Mine names every concept with no working example in either
codebase. Without that page a reader who finds a gap has found a lie and stops
trusting everything; with it, they find the gap already named by the author, and
the remaining claims get stronger rather than weaker. It is the cheapest page to
write and the hardest to write honestly.

**The tradeoff to name.** Published work is expensive and its payoff is
unpredictable: the repository took far longer than the writing it supports, and
most readers will look at it for ninety seconds. If the goal were only to have
something public, a smaller artifact with one genuinely working demonstration
would be the better investment. The reason to build the larger one is that the
act of making every claim checkable is what found the defects, and that part
was not optional.

## Putting it into practice

**The work product.** A pre-publication script in your own repository, run against
a second repository to see whether its checks are about file roles or about
your history.

**Three things to do, in order:**

1. Grep your repository for your own machine's paths before anything else.
   Predict whether you will find any; this guide found none and that was the
   only genuinely reassuring result in the first run.
2. Write the page that says what your work does not demonstrate. If it is
   difficult to write, that difficulty is the information, and the page is worth
   more than the next feature.
3. Check every number in your README against reality. Mine claimed 72 tests
   against an actual 119, stale for the project's entire life, and nothing had
   ever looked.

**How to tell it is working.** Both repositories are now public, at
[github.com/johnallred/fieldguide](https://github.com/johnallred/fieldguide)
and [github.com/johnallred/docpack](https://github.com/johnallred/docpack),
each with a published site. `scripts/prepublication.py` ran on both before
they were published and exits 0 on both; it spent most of its life exiting 1
on placeholder URLs, which is what it is for.

The defining property was then checked the way a stranger would meet it, on
2026-11-24: a clean clone from the public URL into an empty directory, a fresh
virtual environment, the documented install and the test suite. This guide
took 67 seconds from `git clone` to 244 passing tests (one skipped because it
reads a built site); `docpack` took 13 seconds to 142. That is the "clone,
install and test in five minutes" bar this page sets, met with room to spare.

What it still does not show is a stranger's reaction. The claims above about
what a reader concludes in ninety seconds are reasoning about readers, not
observation of them.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Starting an Open Source
  Project](https://opensource.guide/starting-a-project/), Open Source Guides,
  GitHub, undated. The baseline for what a public project needs, including the
  four documents every repository should carry.
- [No License](https://choosealicense.com/no-permission/), Choose a License,
  GitHub, undated. Why a public repository without a license cannot legally be
  reused, and what readers can do about it.
- [Removing sensitive data from a
  repository](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository),
  GitHub Docs, undated. The order of operations after a leak, starting with
  rotation, and the side effects of rewriting public history.
- [RFC 2606: Reserved Top Level DNS
  Names](https://www.rfc-editor.org/rfc/rfc2606), D. Eastlake 3rd and A. Panitz,
  IETF, June 1999. The short standard behind `example.com` and the `.test` and
  `.example` domains, and the reason they are safe in published examples.
- [Secret
  scanning](https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning),
  GitHub Docs, undated. What GitHub scans for in public repositories by default,
  and where to turn on stronger protections.

## Related

- [Developer advocacy](developer-advocacy.md), where the same scoping lesson appears from the other side
- [Cold-start testing](coldstart-testing.md), the check a stranger performs by accident
- [Documentation CI](documentation-ci.md), why this gate deliberately sits outside it
- [Reproducible environments](reproducible-environments.md), what makes a clone runnable
- [Screencasts and video](screencasts.md), the published form with the worst maintenance profile
