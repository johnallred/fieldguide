---
title: Docs-as-code
summary: "Treating documentation as source: same repository, same review, same CI, same release."
description: "Treating documentation as source: same repository, same review, same CI, same release."
diataxis: explanation
audience: developer
concept: docs-as-code
tags: [dac, core]
---

# Docs-as-code

*Treating documentation as source: same repository, same review, same CI, same release.*

`core` · difficulty 1 · 2h

> Running documentation through Git, CI builds, linting, link and sample checks, and automated publishing.

**Leads to:** [Code-sample validation](code-sample-validation.md), [Content migration](content-migration.md), [Diagrams as code](diagrams-as-code.md), [Documentation CI](documentation-ci.md), [Generated API reference](api-reference-generation.md), [Git authoring workflows for writers](git-authoring.md), [Link checking](link-checking.md), [Markdown and its dialects](markdown.md), [Onboarding contributors](contributor-onboarding.md)

## What it is

Documentation kept in the same [version control](git-authoring.md) as the code, written in plain
text, [reviewed through pull requests](docs-review.md), and built and published by [CI](documentation-ci.md). The
opposite is documentation kept in a CMS, a wiki, or a shared drive, edited
through a web form, and published by someone clicking a button.

It is a workflow decision rather than a tooling decision, though it forces a
long chain of tooling decisions afterward.

## Overview

The problem docs-as-code solves is not a writing problem. It is a coordination
problem: documentation and the software it describes change at different times,
through different tools, owned by different people, and nothing forces them to
agree. A wiki or a CMS gives every page an edit button and no gate. Docs-as-code
gives documentation the same gates that code already has, so the two can be
changed, reviewed and shipped together.

**The idea grew out of engineering teams, not documentation tools.** The Write
the Docs community became its main meeting place, and its guide describes it as
writers using the same tools as developers: issue trackers, Git, plain-text
markup, code review and automated tests. The best-known early case is Google.
Riona MacNamara's 2015 Write the Docs talk described two technical writers
building a documentation platform that became part of the standard engineering
workflow, and the later book *Software Engineering at Google* argues that
documentation works best when it is treated like code, with owners, source
control and review.

**It has four working parts, and each depends on the one before.** Plain-text
source, usually [Markdown](markdown.md) or
[reStructuredText](restructuredtext.md), makes a page diffable. Version control,
through [Git authoring](git-authoring.md) workflows, gives every change an
author, a history and a place to discuss it. Review through pull requests puts a
second reader in front of every change, ideally the same reviewer who approves
the code. And a build in [CI](documentation-ci.md), usually a [static site
generator](static-site-generators.md) such as [MkDocs](mkdocs.md) or
[Sphinx](sphinx.md), turns the source into a site and fails when something is
wrong. Remove the build and you have files in a repository. Remove review and
you have a wiki with extra steps.

**The real payoff is automation, not convenience.** Once a page is a file in a
pipeline, any rule that a script can check becomes a gate: [link
checking](link-checking.md), [prose linting](prose-linting.md), [code-sample
validation](code-sample-validation.md), [metadata schemas](content-model.md), [freshness dates](freshness-monitoring.md). None
of that is possible when content lives behind a web form. This is why the
approach is the foundation for most of the quality work in this guide rather
than one technique among many.

**The alternatives are still right for some teams.** A component content
management system offers structured reuse, translation workflows and approval
chains that a Git repository has to build for itself. A wiki is faster for
informal internal notes that nobody will gate. A headless CMS with a Git backend
sits between the two, giving non-technical authors a form while committing to a
repository underneath. The deciding question is who writes the content.
Developer documentation, written and read by people who already live in
repositories, fits docs-as-code well; a large help center written by support
staff may not.

**Its limits are mostly human.** Tom Johnson's 2016 review of the trend pointed
out that wikis also promised open collaboration and mostly did not deliver it,
and that tools do not write content. Both points hold. Engineers rarely start
contributing just because the docs moved into their repository. The toolchain is
a real cost for writers who are new to Git, and a strict build that fails on
every warning can feel punitive until the team trusts it. Docs-as-code also does
nothing about content quality on its own: a well-gated repository can still hold
pages that are wrong, as long as they are wrong with valid links.

**For documentation work, it changes what a writer can promise.** Without it, a
writer can promise effort. With it, a writer can promise that no page ships with
a dead link, that every example runs, and that a code change and its
documentation land in the same commit. Those promises are what make
documentation something engineering leadership can rely on, and they are only
possible once the content is in the pipeline.

## How this applies to your role

Most of the daily work in this field assumes it, even where nobody uses the
phrase: [Git authoring](git-authoring.md), [CI/CD builds](documentation-ci.md), [linting](prose-linting.md), [link validation](link-checking.md), [publishing](preview-deployments.md), and
[standards encoded into validators](custom-linters.md). Those are all things you can only do to
documentation that lives in a repository.

The practical reason this matters on a Tuesday is **drift**. Documentation
stored away from the code it describes has no mechanism connecting the two. An
engineer changes a function signature and the page describing it stays unchanged
in the CMS forever, because nothing in the engineer's workflow ever touched it.

Docs-as-code does not solve drift. It creates the *opportunity* to solve drift,
by putting the page in the same diff as the change, in front of the same
reviewer, gated by the same pipeline. Everything else in this guide's
[quality automation](../coverage.md) category is built on that opportunity, and
none of it is possible without this step first.

The second reason is contribution. An engineer who will never log into a
documentation portal will fix a typo in a Markdown file if the fix is a
three-line pull request in a repository they already have cloned.

## The golden path

Build a documentation site from nothing, publish it, and see the publish
happen automatically. About twenty minutes.

**Step 1: a repository with documentation in it**

```bash
mkdir docs-as-code-demo && cd docs-as-code-demo
git init -q
python3 -m venv .venv && source .venv/bin/activate
pip install --quiet mkdocs
mkdocs new .
```

You now have `mkdocs.yml` and `docs/index.md`. That is the whole structure.

```bash
ls -R
```

**Step 2: see it build**

```bash
mkdocs build --strict
ls site/
```

`--strict` turns warnings into errors. Use it from the first build, not later:
a project that accumulated five hundred warnings before anyone turned it on
never turns it on.

**Step 3: break it on purpose, and watch the build catch it**

```bash
cat >> docs/index.md <<'EOF'

See the [installation guide](install.md) for details.
EOF

mkdocs build --strict
```

It fails, naming the missing target. That failure is the entire argument for
docs-as-code in one line: a dead link is now a build error rather than a
reader's problem. Fix it by creating the page:

```bash
printf '# Installation\n\nRun the installer.\n' > docs/install.md
mkdocs build --strict
```

**Step 4: put it under review and under CI**

```bash
mkdir -p .github/workflows
cat > .github/workflows/docs.yml <<'EOF'
name: docs
on: [push, pull_request]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
      - run: pip install mkdocs
      - run: mkdocs build --strict
EOF

printf 'site/\n.venv/\n' > .gitignore
git add -A && git commit -qm "Documentation site with a strict build in CI"
git log --oneline
```

**What you built.** Documentation in version control, with a build that fails
on a broken link, running on every push. Every other automated gate in this
guide, from [prose linting](prose-linting.md) to
[cold-start testing](coldstart-testing.md), is another step in that workflow
file.

## Reference

### What moves into the repository

| Artifact | Where it lives | Reviewed by |
|---|---|---|
| Page source | `docs/*.md` | Pull request |
| Navigation and site config | `mkdocs.yml`, `docusaurus.config.js` | Pull request |
| Style rules | `.vale.ini`, `styles/` | Pull request |
| The build and publish pipeline | `.github/workflows/` | Pull request |
| [Content model](content-model.md) and templates | Front-matter schema, [scaffolding](templates-scaffolding.md) | Pull request |

### The vocabulary

| Term | Meaning |
|---|---|
| [Single source](single-sourcing.md) of truth | One canonical location per fact, with everything else referencing it |
| Drift | Documentation and implementation disagreeing, silently |
| Gate | A check that can fail a pull request |
| Strict build | Warnings treated as errors |
| [Preview deployment](preview-deployments.md) | A built copy of the site for one pull request, so reviewers read rendered pages |
| Docs-adjacent code | Scripts in the docs repo that validate, generate or package content |

### What it is commonly confused with

| Not the same as | Difference |
|---|---|
| Markdown | An authoring format. You can keep Markdown in a wiki and get none of this |
| [Static site generators](static-site-generators.md) | A build tool. Necessary, not sufficient |
| Having docs on GitHub | Storage is not review, and review is not CI |
| Writing docs in the code | That is docstrings and [generated reference](api-reference-generation.md), one part of a larger corpus |

## Building it for real

The golden path builds one site, for one author, in a fresh repository with a
single check. A real docs-as-code setup has many contributors, an existing
corpus, several kinds of checks, people who do not know Git, and a site that
real readers depend on. These are the questions a team adopting it has to
answer, with the answer this guide would give.

**Repository layout: should the docs live in the code repository or their own?**
Put reference and task docs for one product in that product's repository, so a
change and its documentation can share a pull request. Use a separate docs
repository only for cross-product content such as [tutorials](tutorial-design.md), [landing pages](landing-pages.md) and
the site shell, and pull per-product content into it at build time. Keeping
everything in one separate repository loses the atomic change, which is most of
the point.

**Review: who approves a documentation change?** Use a CODEOWNERS file so a
writer is a required reviewer for documentation paths and an engineer is a
required reviewer for technical accuracy on reference pages. Do not require both
on every typo fix; a review policy that blocks trivial changes teaches people to
stop proposing them. See [docs review](docs-review.md) for what each reviewer
should check.

**Non-Git contributors: how do product managers and support staff contribute?**
Give them the web editor in GitHub or GitLab for small fixes, and [preview
deployments](preview-deployments.md) so they review rendered pages instead of
diffs. If most authors are not engineers, put a Git-backed CMS in front of the
repository rather than training everyone in branching. Do not make Git fluency a
condition of fixing a sentence.

**Gates: which checks block a merge and which only warn?** Block on things that
are objectively broken: a failed build, a dead internal link, an example that
does not run, missing required metadata. Warn on matters of judgment, such as
prose style and external link timeouts, until the false positive rate is near
zero. A gate that fails on noise gets bypassed, and a bypassed gate is worse
than none. [Documentation CI](documentation-ci.md) covers how to split them into
jobs.

**Migration: how do you move an existing corpus out of a CMS or wiki?** Convert
with a script, not by hand, and expect the conversion to be the easy part. Plan
redirects from every old URL before cutover, freeze edits in the old system for
a short, announced window, and run the strict build on the converted content
before anyone writes a new page. [Content migration](content-migration.md)
covers the details.

**Ownership: who owns the pipeline itself?** Name one person or team as owner of
the build, the workflow files and the tool versions, the same way a service has
an owner. Without one, the build breaks during a dependency upgrade, nobody
fixes it, and people learn to merge on red. Pin tool versions and upgrade them
on purpose.

**Publishing: when does a merged change go live?** Publish on merge to the main
branch for docs that describe the current product, and tie publishing to the
release process for docs that describe unreleased features. If those two needs
collide, use [versioning](versioning.md) or a release branch for docs, not a
manual publish button.

**Measuring it: how do you know the approach is working?** Track how many
documentation changes ship in the same pull request as the code they describe,
how many build failures the gates catch, and how long a docs pull request waits
for review. The first number is the one that shows drift being prevented; [docs
analytics](docs-analytics.md) covers what readers do once it is published.

## Explaining it to your team

**How to explain it.** Lead with drift and with gates, not
with Git. "Documentation in the repository means a page can be in the same pull
request as the change it describes, and it means I can fail a build on a dead
link or an example that no longer runs. Those two things are most of what keeps
a corpus from rotting."

**The follow-up you will get is about non-engineer contributors**, and it is
the real objection. A technical writer without Git, a product manager who wants
to fix a sentence, a support engineer with a correction. If you answer that
everyone should learn Git, you have failed the question.

Better answer: name the actual mitigations and be honest that they are partial.
Web-based editing in GitHub or GitLab handles a typo without a local clone.
Preview deployments let a reviewer read the rendered page rather than a diff.
A CMS that commits to the repository behind the scenes is a real option for
large writing teams. And some organizations genuinely should not do this: if
most of your content is authored by people whose job is not software, the
workflow tax is real and a content management system may win.

**The tradeoff to name.** Docs-as-code moves the cost of documentation
from publishing time to authoring time. Publishing becomes free and automatic;
authoring now requires a toolchain, a review cycle, and a green build. That
trade is overwhelmingly worth it for developer documentation, where the
audience and the authors both live in repositories. It is much less obviously
right for marketing content or end-user help centers, and saying so to the
teams who own those builds trust.

**One sharper point.** Docs-as-code is often sold as
"engineers will contribute to the docs now". They mostly will not. What
actually changes is that *you* can automate quality, and that a change to the
code and a change to its documentation can be made atomic. Make the case on the
automation, not on the contributions, because the contribution promise is the
one that disappoints.

## Putting it into practice

**The work product.** A repository whose documentation build is a CI gate, not a convenience: a workflow file with `--strict` in it and more than one check in the job.

**Three things to do, in order:**

1. Run the golden path above and push it. Fifteen minutes, and you now have a
   repository where a dead link fails CI. That alone is further than most docs
   sites get. You will know the gate is wired when a deliberately broken link
   turns the build red and fixing it turns it green. A build that stays green
   either way is reading something other than the exit code.
2. Add [link checking](link-checking.md) and
   [prose linting](prose-linting.md) as separate jobs. Separate, so a broken
   link does not mask a style failure.
3. Open one pull request that changes a code file and its documentation page
   together, and link to it. That diff *is* the argument, and it is more
   convincing than any description of the workflow.

**How to tell it is working.** A repository where the docs
build is green and nothing would fail if the content were wrong has installed
[MkDocs](mkdocs.md) and nothing more. A repository with a check that has *caught* something,
visible in the history as a red build followed by a fix, has a gate that does
work. Keep that commit; it is the most useful thing in the project.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Docs as Code](https://www.writethedocs.org/guide/docs-as-code/), Write the
  Docs, undated community guide. The short community definition of the practice:
  which developer tools it borrows and what it does for writer and engineer
  collaboration, with pointers to books and an example toolchain.
- [Docs Like Code](https://www.docslikecode.com/), Anne Gentle, second edition.
  The book-length treatment for writers, covering Git, pull request review, CI
  publishing and scaling from one writer to a distributed team, with case
  studies.
- [Documentation](https://abseil.io/resources/swe-book/html/ch10.html), Tom
  Manshreck, chapter 10 of *Software Engineering at Google*, 2020. The case for
  treating documentation like code from inside a large engineering organization,
  including ownership, review, bug tracking and freshness dates.
- [Documentation, Disrupted: How Two Technical Writers Changed Google
  Engineering
  Culture](https://pyvideo.org/write-the-docs-2015/documentation-disrupted-how-two-technical-writers-changed-google-engineering-culture.html),
  Riona MacNamara, Write the Docs 2015. A firsthand account of building a docs
  platform into an engineering workflow, and of how it changed the writers'
  role.
- [Thoughts on Transforming Documentation Processes presentation at
  WTD](https://idratherbewriting.com/2016/07/15/transforming-documentation-processes-docs-as-code/),
  Tom Johnson, 2016. The skeptical view: why the wiki promise failed, why
  engineers still may not write, and why tools do not create content. Read it
  before you sell the approach.

## Related

- [Git authoring workflows for writers](git-authoring.md), the half of this that is about people rather than pipelines
- [Documentation CI](documentation-ci.md), what to put in the workflow file
- [Markdown and its dialects](markdown.md), what you will be authoring in
