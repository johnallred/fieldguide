---
title: Git authoring workflows for writers
summary: How prose is wrapped decides whether diffs are readable and whether two writers conflict.
description: How prose is wrapped decides whether diffs are readable and whether two writers conflict.
diataxis: how-to
audience: developer
concept: git-authoring
tags: [dac, core]
---

# Git authoring workflows for writers

*How prose is wrapped decides whether diffs are readable and whether two writers conflict.*

`core` · difficulty 2 · 4h

> Writing in Git: branches, pull requests and review, in Markdown or RST, built by a static site generator.

**Prerequisites:** [Docs-as-code](docs-as-code.md)

**Leads to:** [Documentation CI](documentation-ci.md), [Onboarding contributors](contributor-onboarding.md), [Reviewing documentation](docs-review.md)

## What it is

The practices that make Git work for prose rather than merely tolerate it.
Branch and review conventions, commit granularity, and, most consequentially,
**how you wrap lines**, because Git's unit is the line and a paragraph is not
one.
The source is usually Markdown or [reStructuredText](restructuredtext.md), built by a [static site generator](static-site-generators.md), and the conventions that matter most end up enforced by [custom linters](custom-linters.md).

Everyone in this work uses Git. The thing worth knowing is not `git rebase`. It is that
a formatting decision almost nobody makes deliberately determines whether your
diffs are reviewable and whether two writers editing one page collide.

## Overview

Git was built to manage source code, and its core assumptions fit code well:
files are short lines, a change touches a few of them, and two people rarely
edit the same line at once. Prose breaks all three. A paragraph is one logical
unit spread over several physical lines, a small edit can reflow all of them,
and two writers improving the same page often touch the same paragraph. Git
authoring for writers is the set of conventions that close that gap, so that the
version control at the heart of [docs-as-code](docs-as-code.md) helps writers
rather than fighting them.

**The most important convention is older than Git.** Brandon Rhodes, in a 2012
post on what he called semantic linefeeds, traced the practice of starting each
sentence on a new line to a 1974 Bell Labs memo by Brian Kernighan. The
reasoning then was about editing in a line editor; the reasoning now is about
diffs and merges. The Semantic Line Breaks specification later wrote the idea
down as rules: break after every sentence, optionally after clauses, and never
in a way that changes the rendered output. [Markdown](markdown.md) and
[reStructuredText](restructuredtext.md) both join adjacent lines into one
paragraph, so the reader never sees the breaks.

**The rest of the workflow is borrowed from engineering, adjusted for how prose
is reviewed.** Short-lived branches, one change per pull request, review before
merge and a readable history all carry over directly. What changes is the size
and shape of a good change. A reviewer reads prose serially and judges it as a
whole, so a pull request that touches twenty pages gets skimmed. Commit messages
matter more, not less, because a documentation history is often the only record
of why a page says what it says. And the most valuable pull request is the one
that changes code and its page together, because that is where drift is
prevented.

**Git also has tools that were built for text and are rarely switched on.**
Word-level diffs show the changed words inside a reflowed paragraph. The
built-in Markdown diff driver in `.gitattributes` labels each hunk with the
nearest heading, which makes a long diff navigable. A CODEOWNERS file routes
documentation changes to the right reviewers automatically. None of these need a
new tool; they need someone to write them into the repository.

**The alternatives each give something up.** A wiki or CMS avoids merges
entirely by locking a page or keeping the last save, which is simpler and loses
the review step. Collaborative editors such as Google Docs resolve concurrent
edits character by character in real time, which is excellent for drafting and
has no build, no gate and no link to the code. Many teams draft in a shared
document and move the result into the repository for review, and that is a
reasonable split as long as the repository remains the source of truth.

**What limits it is mostly habit.** Semantic line breaks look odd for the first
day, and an editor's reflow command can quietly undo them. An inherited corpus
that is hard-wrapped cannot be reflowed all at once without wrecking `git
blame`. Git's vocabulary is still a barrier for occasional contributors, though
a smaller one than its reputation suggests once diffs are legible and reviewers
read [preview deployments](preview-deployments.md) instead of raw files.
Conventions that matter have to be enforced by [custom
linters](custom-linters.md) or [prose linting](prose-linting.md), because
written guidance decays one well-meaning edit at a time.

**For documentation work, this is where docs-as-code succeeds or fails day to
day.** Pipelines and gates get the attention, but a writer's experience of the
workflow is a diff they can read, a merge that does not conflict, and a review
that arrives without chasing. Getting those right is cheap, and it decides
whether writers stay in the repository or drift back to a wiki.

## How this applies to your role

This matters because the objection to [docs-as-code](docs-as-code.md) is always the same:
that it does not work for people whose job is writing. Most of the time the
complaint is correct, and the cause is not Git. It is that the repository was
set up by engineers who hard-wrapped the prose at 80 columns, so every edit
produces a diff that looks like a rewrite and every concurrent edit produces a
conflict.

Fix the wrapping and most of the objection dissolves. That is a cheap,
high-leverage thing to know, and it is invisible until someone measures it.

## The golden path

Measure what line wrapping does to a diff and to a merge. About thirty
minutes, and the second result is the one to remember.

**Step 1: the same paragraph, wrapped two ways**

````bash
mkdir -p git-prose && cd git-prose
git init -q

python3 - <<'PY'
import textwrap
from pathlib import Path

para = ("The retry setting controls how many times the client attempts an "
        "operation before giving up. The default is five attempts. Each "
        "attempt waits longer than the last, multiplied by the backoff "
        "factor. Set it to one to disable retries entirely.")

Path("wrapped.md").write_text("# Retries\n\n" + textwrap.fill(para, 80) + "\n")

sentences = [s.strip() for s in para.split(". ") if s.strip()]
Path("perline.md").write_text(
    "# Retries\n\n" + "\n".join(s.rstrip(".") + "." for s in sentences) + "\n")
PY

git add -A && git commit -qm base
````

Identical content. One file wrapped at 80 columns, one with a line per
sentence.

**Step 2: insert a clause, and re-wrap as an editor would**

```bash
# the edit: a qualifying clause early in the paragraph
# wrapped.md is re-flowed to 80 columns afterwards; perline.md is not
git diff --numstat
```

```
  wrapped.md   +5   -4   lines
  perline.md   +1   -1   lines
```

One inserted clause. Nine changed lines in the hard-wrapped file, two in the
other. The re-wrap cascaded through every line of the paragraph, so a reviewer
sees the whole paragraph rewritten and has to find the actual change by reading.

The sentence-per-line diff shows exactly the sentence that changed.

**Step 3: the result that settles it**

Two writers, two branches, editing **different sentences** of the same
paragraph. One changes "The default is five attempts." and the other changes
"Set it to one to disable retries entirely." Each writer works on a branch made
from the same commit, with `git switch -c a-wrapped` and `git switch -c
a-perline` for one side and the equivalent for the other, and commits one edit.

```bash
git merge a-wrapped
```

```
Auto-merging wrapped.md
CONFLICT (content): Merge conflict in wrapped.md
Automatic merge failed
```

```bash
git merge a-perline
```

```
Auto-merging perline.md
Merge made by the 'ort' strategy.
```

**Hard-wrapped prose made two writers conflict over edits that did not
overlap.** With one sentence per line, Git resolved it without a human.

That is not a small ergonomic preference. On a page several people maintain, it
is the difference between a workflow that works and one that produces a
conflict every week and teaches writers that Git is hostile.

**Step 4: write the convention down**

```bash
cat > .gitattributes <<'EOF'
# Prose diffs: word-level, so a reviewer sees the changed words.
*.md diff=markdown
EOF

git config diff.markdown.wordRegex '[^[:space:]]+'
git diff --word-diff=color -- perline.md | tail -3
```

`.gitattributes` is committed and applies to everyone; the `diff.markdown`
driver is local config, so document it in your [contributing guide](contributor-onboarding.md) or ship it in
a setup script. Word diffs make even a re-wrapped paragraph legible, which is
the mitigation when you inherit a hard-wrapped corpus and cannot reflow it
today.

**What you built.** A measured reason to adopt one sentence per line, and a
fallback for corpora you cannot change.

## Reference

### Wrapping styles

| Style | Diff on a small edit | Concurrent edits | Authoring feel |
|---|---|---|---|
| Hard wrap at 80 | Whole paragraph | Conflicts, measured above | Familiar to engineers |
| One sentence per line | One line | Merges cleanly | Odd for a day, then invisible |
| One clause per line | One line, more lines overall | Merges cleanly | Fussy |
| No wrapping, one long line | One line, unreadable in a terminal | Merges, but conflicts are total | Fine in a wrapping editor |

One sentence per line is the standard answer, sometimes called semantic line
breaks. The cost is that the raw file looks ragged; the benefit is measured in
steps 2 and 3.

### Commit and branch conventions that suit prose

| Practice | Why, for documentation |
|---|---|
| One page or one topic per pull request | Reviewers read prose serially, not in parallel |
| Commit message says what changed for the reader | "Clarify retry default" beats "update docs" |
| Branch per change, not per person | A long-lived personal branch guarantees conflicts |
| Squash on merge | The history that matters is the published change |
| Change code and its page in one pull request | The atomicity that makes docs-as-code worth it |

The last row is the one to defend. Splitting a behavior change and its
documentation into two pull requests reintroduces exactly the drift the
workflow exists to prevent.

### What actually stops non-engineers contributing

| Obstacle | Mitigation |
|---|---|
| Unreadable prose diffs | Semantic line breaks, word diffs |
| Conflicts on concurrent edits | Semantic line breaks |
| No local toolchain | Web editing in GitHub or GitLab for small fixes |
| Reviewing [Markdown](markdown.md) instead of pages | [Preview deployments](preview-deployments.md) |
| Git itself | Real, and smaller than people assume once the above are fixed |

Git is usually blamed and is usually the smallest of these. The first two are
formatting decisions and the next two are tooling; all four are fixable without
asking anybody to learn rebasing.

### Things to put in the repository

```
.gitattributes        # diff driver for prose, and binary markers
.github/
  PULL_REQUEST_TEMPLATE.md   # the judgment questions, per docs-review
CONTRIBUTING.md       # wrapping convention, how to run the gates locally
```

The wrapping convention belongs in writing. It is the one rule that is
invisible, consequential, and impossible to infer from the existing files once
somebody has broken it.

## Building it for real

The golden path measures one paragraph edited by two people in a fresh
repository. A real documentation repository has years of history, a mix of
wrapping styles, contributors with very different Git skills, long-running
feature work and pages that need reviewers from several teams. These are the
questions a team writing in Git has to answer, with the answer this guide would
give.

**Inherited corpus: should you reflow everything to one sentence per line?** No.
A bulk reflow touches every line, buries the real history behind one commit and
causes conflicts with every open branch. Adopt the convention for new pages and
for paragraphs you edit, and reflow a whole page only when you are rewriting it
anyway. If you must reflow in bulk, do it in one commit and list that commit in
a `.git-blame-ignore-revs` file so blame skips it.

**Enforcement: how do you keep the wrapping convention from decaying?** Add a
lint rule that flags a line containing two sentences, and run it in
[CI](documentation-ci.md) on changed files only. Configure the team's editor
settings in the repository where the editor supports it, so a reflow command
does not silently undo the convention. A written rule with no check lasts until
the first new contributor.

**Branching: how long should a documentation branch live?** Days, not weeks.
Docs for an unreleased feature should sit in the same branch or pull request as
the feature code, merged behind the same flag, rather than on a long-lived docs
branch that diverges from the main one. If the product ships versioned releases,
follow the code's release branches and backport fixes, as covered in
[versioning](versioning.md).

**Review routing: how do the right people see a docs change?** Use a CODEOWNERS
file that maps documentation paths to the docs team and reference paths to the
owning engineering team, and turn on required code owner review in branch
protection for the paths where accuracy matters. Use a pull request template
that asks the judgment questions from [reviewing documentation](docs-review.md),
not a checklist of things CI already checks.

**Merge strategy: squash, merge commits or rebase?** Squash on merge for
documentation pull requests. Readers of the history want one commit per
published change with a message that says what changed for the reader, not
twelve commits of "fix typo". Keep merge commits only where you need a record of
a branch, such as a release branch.

**Conflicts: what should a writer do when one happens anyway?** Resolve it in
the web editor or a merge tool that shows both sides, never by accepting one
side wholesale. Do not set the `union` merge driver on prose to avoid conflicts;
Git's own documentation warns that it can leave added lines in random order,
which in a paragraph means silently garbled text.

**Large files: where do images and screenshots go?** Keep small diagrams as
text, using [diagrams as code](diagrams-as-code.md), so they diff like prose.
Commit raster images compressed and at the size they render, and move to Git LFS
only when the repository is actually slow to clone. Mark binary formats in
`.gitattributes` so Git never tries to diff or merge them as text.

**Onboarding: what is the least an occasional contributor must learn?** Editing
a file in the web interface, opening a pull request and reading the preview.
Write that path down in `CONTRIBUTING.md` with screenshots, keep the local
toolchain optional for them, and save branching and rebasing for people who
write every week.

## Explaining it to your team

**Lead with the measurement, not the practice.** "The thing that decides
whether Git works for writers is line wrapping. I measured it: one inserted
clause in a hard-wrapped paragraph changed nine lines against two, and two
writers editing different sentences of the same paragraph conflicted when it
was hard-wrapped and merged cleanly with one sentence per line."

**The follow-up is what to do about an existing hard-wrapped corpus**, and the
answer is not a mass reflow on day one, because that destroys `git blame` for
every page. Set the convention for new and edited content, use word diffs
meanwhile, and reflow a page when you are substantially rewriting it anyway.

**The tradeoff to name.** Semantic line breaks make the source look
ragged and make some editors' formatting commands actively harmful, since a
"reflow paragraph" keystroke undoes it silently. You need the convention
documented and ideally a [lint rule](prose-linting.md), or it decays one well-meaning editor at a
time.

**One sharper point.** Git is the usual scapegoat for documentation
contribution problems and is rarely the cause. Diff legibility and merge
conflicts are formatting decisions; reviewing rendered pages is a preview
deployment. Fix those three and the residual difficulty of Git for an
occasional contributor is a web editor and one page of instructions.

## Putting it into practice

**The work product.** A repository with a documented wrapping convention, a
`.gitattributes` prose diff driver, and a pull request template that asks the
judgment questions rather than the mechanical ones.

**Three things to do, in order:**

1. Run the golden path, especially step 3. A conflict over non-overlapping
   edits is the most persuasive thing in this category.
2. Check how an existing docs repository you have is wrapped, and write the
   convention into `CONTRIBUTING.md` either way.
3. Set up the word-diff driver and read one recent prose diff with it. If your
   corpus is hard-wrapped, the difference is immediate.

**How to tell it is working.** Numbers. "Semantic line
breaks produce better diffs" is a preference; "one inserted clause changed nine
lines against two, and the hard-wrapped version conflicted where the other
merged cleanly" is a measurement, and it takes half an hour to reproduce on any
corpus.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Semantic
  Linefeeds](https://rhodesmill.org/brandon/2012/one-sentence-per-line/),
  Brandon Rhodes, 2012. The argument for one sentence per line, and the history
  that traces it to a 1974 Kernighan memo. Short, and the best thing to send a
  skeptical colleague.
- [Semantic Line Breaks](https://sembr.org/), Mattt, undated specification. The
  convention written as a short set of must, should and may rules, useful as the
  text to link from a contributing guide.
- [gitattributes Documentation](https://git-scm.com/docs/gitattributes), Git
  project. The reference for diff drivers, the built-in Markdown pattern,
  word-diff regexes and merge drivers, including the warning about `union`.
- [About code
  owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners),
  GitHub Docs. Where the CODEOWNERS file goes, how review requests work, and how
  to make code owner approval required.
- [Pro Git](https://git-scm.com/book/en/v2), Scott Chacon and Ben Straub, second
  edition, 2014. The free, maintained book on Git itself; the branching and
  distributed workflow chapters are the ones a writer needs.

## Related

- [Docs-as-code](docs-as-code.md), the workflow this makes liveable
- [Reviewing documentation](docs-review.md), what reviewers do with these diffs
- [Preview deployments and publishing](preview-deployments.md), reviewing pages instead of diffs
- [Documentation CI](documentation-ci.md), the gates a contributor runs before pushing
