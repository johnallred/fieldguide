---
title: Preview deployments and publishing
summary: Shipping the site, and giving reviewers a rendered page instead of a diff.
description: Shipping the site, and giving reviewers a rendered page instead of a diff.
diataxis: how-to
audience: developer
concept: preview-deployments
tags: [qa, supporting]
---

# Preview deployments and publishing

*Shipping the site, and giving reviewers a rendered page instead of a diff.*

`supporting` · difficulty 2 · 3h

> Previewing every documentation change as a built site, and publishing it when it merges.

**Prerequisites:** [GitHub Actions for docs](github-actions.md)

## What it is

Two related things that are usually built at once. **Publishing** is the job
that puts the built site somewhere readers can reach it when a change lands on
the default branch. **Preview deployments** build the site for a pull request
and give reviewers a URL, so [review](docs-review.md) happens against a rendered page rather
than against Markdown in a diff.

Publishing is nearly free once a build exists. Previews are where the real
decisions are, and most of them are about permissions and [search engines](seo-for-docs.md)
rather than about building.

## Overview

Docs-as-code moved documentation into pull requests, and with it came an old
problem in a new place. A reviewer looking at a Markdown diff sees changed
lines, not a page. They cannot see a broken table, a misplaced image, a sidebar
that lost an entry or a sentence that reads badly in context. Preview
deployments fix that by building every pull request into a real site at its own
URL, so review happens on the thing readers will see.

**The pattern is standard on hosting built for front-end teams.** Documentation
teams use it widely because their sites are static and cheap to build. Netlify,
for example, builds a deploy preview whenever a pull request is opened against a
connected repository and gives it a URL named after the pull request number. The
same pattern now exists on most static hosts and can be built by hand in CI.

**A preview system has four parts.** A build that runs on every pull request,
the same build production uses. Somewhere to host the output at a predictable
URL. A way to tell reviewers the URL, usually a bot comment or a status check on
the pull request. And cleanup, so that previews of closed pull requests stop
being served. Publishing to production is the same pipeline run on the default
branch, with a different destination and stricter permissions.

**Most of the real decisions are about trust, not building.** A preview builds
code that a contributor wrote, and on a public repository that contributor may
be a stranger. CI systems withhold secrets from fork pull requests for that
reason. GitHub's security lab has described how the obvious workaround, a
privileged trigger that checks out the fork, hands an attacker the repository's
credentials. The safe design, covered in the reference table, separates an
unprivileged build from a privileged publish.

**The other decisions are about who can see a preview.** An unapproved draft on
a public URL can be indexed and quoted as if it were official. Google's guidance
is that a `noindex` rule, as a meta tag or response header, keeps a page out of
results only if crawlers are allowed to fetch it, which is why the golden path
uses a tag rather than `robots.txt`. Some hosts add a `noindex` header to
previews by default, and Netlify's documentation still recommends password
protection for anything sensitive.

**Previews are one option among several.** Building locally works for authors
but not for reviewers who do not run the toolchain. Uploading the built site as
a CI artifact needs no hosting but makes reviewers download a zip. A shared
staging site shows the combined state of many changes, which is useful before a
release and useless for reviewing one pull request. A per-pull-request preview
is the only option that gives each reviewer a link to exactly the change under
review.

**Its limits are cost and drift.** Each preview is a build and some storage, and
large sites with many open pull requests pay for both. A preview that is
configured differently from production, with another base URL, analytics or
search index, can hide problems that appear only after merge. And a preview
shows one change in isolation, so conflicts between two approved changes still
surface on the default branch.

**For documentation work, previews are a review tool first.** They are what make
review by product managers, support staff and subject-matter experts real, and
they are how a writer checks layout and navigation without a local build. They
also feed other checks: [link checking](link-checking.md), accessibility audits
and visual comparisons all work better against a deployed site than against
source. See [docs review](docs-review.md) and [documentation
CI](documentation-ci.md) for where they fit.

## How this applies to your role

Publishing is part of the pipeline. The reason it belongs in a
quality category rather than an infrastructure one is that previews are the
single most effective fix for the biggest objection to
[docs-as-code](docs-as-code.md): that non-engineer contributors and reviewers
cannot work in diffs.

A product manager asked to review a Markdown diff will approve it without
reading it. The same person given a link to the rendered page will find the
sentence that is wrong. Previews are what make review by non-engineers real,
and that is a documentation-quality outcome, not a deployment convenience.

## The golden path

Build a preview, discover what the production configuration leaks into it, and
fix the part that actually matters. About twenty-five minutes.

**Step 1: a site with a production URL**

````bash
mkdir -p preview-demo/docs && cd preview-demo
cat > mkdocs.yml <<'EOF'
site_name: Preview demo
site_url: https://example.github.io/widget/
theme:
  name: mkdocs
EOF
printf '# Home\n\nSee the [guide](guide.md).\n' > docs/index.md
printf '# Guide\n\nBack [home](index.md).\n' > docs/guide.md
mkdocs build -q
````

**Step 2: check the assumption everyone repeats**

The usual warning is that a site built for one base URL breaks when served
from another prefix. Test it rather than believing it:

```bash
grep -o 'href="[^"]*css[^"]*"' site/index.html | head -3
grep -c 'href="/' site/index.html
```

```
href="css/bootstrap.min.css"
href="css/fontawesome.min.css"
href="css/brands.min.css"
0
```

Relative paths, and zero absolute-root hrefs. The build is portable across
prefixes: you can serve this same output at `/pr-123/` and the CSS resolves.
The warning does not apply to MkDocs output, so do not spend your preview
budget solving it.

**Step 3: find what `site_url` does leak**

Rebuild as a preview and compare what is URL-dependent:

```bash
sed -i 's|site_url:.*|site_url: https://example.github.io/widget/pr-123/|' mkdocs.yml
mkdocs build -q -d site-pr

for d in site site-pr; do
  printf "%-8s " "$d"
  grep -o '<link rel="canonical" href="[^"]*"' $d/index.html | head -1
done
```

```
site     <link rel="canonical" href="https://example.github.io/widget/"
site-pr  <link rel="canonical" href="https://example.github.io/widget/pr-123/"
```

And the sitemap:

```bash
for d in site site-pr; do
  printf "%-8s " "$d"
  (gzip -dc $d/sitemap.xml.gz 2>/dev/null || cat $d/sitemap.xml) \
    | grep -o '<loc>[^<]*</loc>' | head -2 | tr '\n' ' '
  echo
done
```

```
site     <loc>https://example.github.io/widget/</loc> <loc>.../guide/</loc>
site-pr  <loc>https://example.github.io/widget/pr-123/</loc> <loc>.../pr-123/guide/</loc>
```

The preview is advertising itself. It declares its own canonical URL and ships
a sitemap inviting crawlers to index every page of a draft.

**Step 4: confirm nothing stops that**

```bash
for d in site site-pr; do
  printf "%-8s noindex=%s robots.txt=%s\n" "$d" \
    "$(grep -c 'noindex' $d/index.html)" \
    "$([ -f $d/robots.txt ] && echo yes || echo no)"
done
```

```
site     noindex=0 robots.txt=no
site-pr  noindex=0 robots.txt=no
```

No `noindex`, no `robots.txt`. A publicly reachable preview of unmerged
documentation is fully indexable, and it is competing with production for the
same queries while containing text nobody has approved.

**Step 5: fix the real problem**

```bash
mkdir -p overrides
cat > overrides/main.html <<'EOF'
{% extends "base.html" %}
{% block extrahead %}
  {% if config.extra.preview %}
    <meta name="robots" content="noindex, nofollow">
  {% endif %}
{% endblock %}
EOF
cat > mkdocs.preview.yml <<'EOF'
INHERIT: mkdocs.yml
theme:
  custom_dir: overrides
extra:
  preview: true
EOF
mkdocs build -q -f mkdocs.preview.yml -d site-pr

for d in site site-pr; do
  printf "%-8s noindex=%s\n" "$d" "$(grep -c 'noindex' $d/index.html)"
done
```

```
site     noindex=0
site-pr  noindex=1
```

The preview build carries a `noindex` tag on every page and the production
build does not, because only the preview job uses `mkdocs.preview.yml`. A
`robots.txt` is the wrong tool here, for two reasons. Crawlers read it only at
the root of a host, so one under `/widget/pr-123/` is never consulted, and one
placed in `docs/` would ship with production and block the real site. And a
`Disallow` that did apply would stop crawlers fetching the page, so they would
never see the `noindex` and could still list the URL. If your host can set
response headers, an `X-Robots-Tag: noindex` header on the preview path is a
good second control.

**What you built.** A preview that reviewers can read and search engines will
not index. That is the whole job, and the hard part was never the base URL.

## Reference

### What a preview costs you, by hosting choice

| Approach | Fork pull requests | Cleanup | Notes |
|---|---|---|---|
| GitHub Pages, one site | Not supported | N/A | One site per repo; no per-PR previews |
| Netlify or Cloudflare Pages | Supported, sandboxed | Automatic on merge | Purpose-built for this |
| Upload the build as a CI artifact | Works everywhere | Automatic expiry | Reviewer downloads a zip; no URL to click |
| Self-hosted per-PR subpath | Needs secrets | You build it | Where the permissions trap lives |

### The permissions trap

This is the one worth knowing cold. A workflow triggered by `pull_request`
from a fork gets **no secrets**, by design, so a deploy step in it cannot
authenticate. The tempting fix is `pull_request_target`, which does have
secrets.

| Trigger | Has secrets | Runs code from | Safe to deploy from |
|---|---|---|---|
| `pull_request` | No | The fork | Nothing to deploy with |
| `pull_request_target` | Yes | The base branch | Only if it never checks out the fork |
| `workflow_run` | Yes | The base branch | Yes, consuming an artifact |

`pull_request_target` that checks out the pull request's head and then runs a
build is remote code execution with your deploy credentials. The safe pattern
is two workflows: an untrusted one that builds and uploads an artifact with no
secrets, and a trusted `workflow_run` that downloads the artifact and publishes
it without ever executing contributor code.

### Publishing, which is the easy half

```yaml
permissions:
  contents: read

jobs:
  publish:
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    permissions:
      contents: read
      pages: write
      id-token: write
    steps:
      - uses: actions/checkout@v7
      - run: pip install -e ".[docs]"
      - run: mkdocs build --strict
      - uses: actions/configure-pages@v6
      - uses: actions/upload-pages-artifact@v5
        with:
          path: site
      - id: deployment
        uses: actions/deploy-pages@v5
```

Read-only at the top, write only in this job, and gated on the default branch
so a pull request can never publish.

### What this guide actually does

`docpack` publishes to GitHub Pages on `main` and regenerates its retrieval
artifacts alongside the site. It has **no** per-pull-request preview, because
GitHub Pages hosts one site per repository and adding a real preview means
adding a second host. That is recorded as a partial demonstration rather than
written up as a complete one, which is the honest state.

## Building it for real

The golden path builds one preview of a two-page site and fixes its indexing. A
real preview system serves many contributors at once, some of them outside the
organization, on a host that costs money and a site that may be large. These are
the questions a team has to answer, with the answer this guide would give.

**Forks: how do you preview a contributor's pull request safely?** Build in an
unprivileged `pull_request` workflow with no secrets and upload the output as an
artifact. Publish it from a separate `workflow_run` workflow that never executes
contributor code and treats the artifact's contents as untrusted. If you cannot
build that, use a host that sandboxes fork previews itself, or fall back to
artifacts with no URL.

**Credentials: what can the deploy job touch?** Only the preview destination.
Use a separate token or role for previews that cannot write to production, set
the workflow's default permissions to read-only, and raise them per job. Pin
third-party actions to a commit SHA, as GitHub's own guidance recommends; see
[GitHub Actions](github-actions.md).

**Visibility: who may see a preview?** For a public product, anyone with the
link, with `noindex` on every page and a response header if the host supports
it. For anything unreleased or internal, put previews behind the host's password
protection or single sign-on. Never rely on an obscure URL to keep a draft
private.

**Lifecycle: when does a preview disappear?** When its pull request closes, by
an automated job, with a scheduled sweep as a backstop for missed events. Keep a
short retention period for artifacts too. A preview that outlives its pull
request is an unapproved page with no owner; see [content
retirement](content-retirement.md).

**Parity: how close to production is the preview?** As close as the build
allows: the same generator version, configuration and plugins, differing only in
base URL, `noindex` and analytics. Use a preview-only configuration file that
inherits from production, as the golden path does, so the differences are listed
in one place and reviewed.

**Machine consumers: should previews feed search and AI indexes?** No. Point
[site search](findability.md), [RAG](rag.md) ingestion and [llms.txt](llms-txt.md) generation at
production only, and exclude preview hosts explicitly. An index that ingests
drafts will answer from text nobody approved.

**Scale: what happens when the site gets large?** Build time and storage become
the cost. Cache dependencies and generator caches between runs, and for
versioned or translated sites build only the version or locale a pull request
touches. Make the full build a merge-time job; see [versioning](versioning.md)
and [localization](localization.md).

**Review: how do reviewers find what changed?** Put the preview link in a pull
request comment that lists the changed pages, each linked directly. A reviewer
given the site home page will not find the edited paragraph. Where you can, add
a visual diff of the changed pages; it catches layout changes that text review
misses.

**Failure: what if the preview does not build?** Then the pull request is not
reviewable, and the check should block merge. Make the failure message point at
the file and line, and keep the preview step after the fast checks in
[documentation CI](documentation-ci.md), so most errors surface before the slow
build.

## Explaining it to your team

**Lead with review, not deployment.** "Previews are how review by
non-engineers becomes real. A reviewer who is handed a Markdown diff approves
it; a reviewer handed a rendered page finds the wrong sentence. That is a
content-quality mechanism that happens to be implemented in CI."

**The follow-up you want is about forks**, because the answer separates people
who have shipped this from people who have read about it. Fork pull requests
get no secrets, `pull_request_target` has secrets but must never check out
contributor code, and the safe shape is build-without-secrets then publish from
a `workflow_run`.

**The tradeoff to name.** Previews cost a second hosting target, a cleanup
story, and a small ongoing bill, and they are worth it in direct proportion to
how many of your reviewers are not engineers. On a repository where every
reviewer reads diffs comfortably, the CI-artifact approach gets most of the
value for none of the infrastructure.

**One sharper point.** Almost nobody adds `noindex` to their previews. The
default MkDocs preview ships a canonical tag pointing at itself and a sitemap
listing every draft page, so unapproved documentation ends up in search results
competing with the real thing. It is two lines to prevent, and noticing it is
the kind of detail that reads as having operated a real site rather than
configured one.

## Putting it into practice

**The work product.** A repository that publishes on merge with least-privilege
permissions, plus either a working preview or an explicit written reason there
is none.

**Three things to do, in order:**

1. Run the golden path. Step 2 will save you time forever, because the base-URL
   worry is folklore for MkDocs output.
2. Check whether any preview you already run is indexable. Fetch a preview URL
   and grep for `noindex`. If it is missing, that is a real finding on a real
   site.
3. Write down, in your repository, why you do or do not have previews. The
   written reason is worth as much to the next maintainer as the feature,
   because it shows the decision was made rather than skipped.

**How to tell it is working.** A publish job that is gated
on the default branch and scoped with `permissions:`, and an answer to the fork
question that does not involve `pull_request_target` checking out the head.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Keeping your GitHub Actions and workflows secure Part 1: Preventing pwn
  requests](https://securitylab.github.com/resources/github-actions-preventing-pwn-requests/),
  Jaroslav Lobačevski, GitHub Security Lab, 2021. The original explanation of
  why a privileged trigger that checks out a fork is dangerous, and the
  two-workflow pattern that replaces it.
- [Secure use
  reference](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions),
  GitHub Docs, undated. GitHub's current guidance on token permissions, risky
  triggers, untrusted input and pinning actions. The checklist to review a
  preview workflow against.
- [Block Search indexing with
  noindex](https://developers.google.com/search/docs/crawling-indexing/block-indexing),
  Google Search Central, updated December 2025. How the meta tag and the
  response header work, and why blocking a page in `robots.txt` stops a crawler
  from seeing `noindex`.
- [Deploy Previews](https://docs.netlify.com/site-deploys/deploy-previews/),
  Netlify, updated November 2026. A purpose-built preview service described end
  to end, including its default `noindex` header and its advice to
  password-protect sensitive previews.

## Related

- [GitHub Actions for docs](github-actions.md), where these jobs live
- [Reviewing documentation](docs-review.md), the human process previews serve
- [Crawlability](crawlability.md), the same indexing concerns on the production site
- [Documentation CI](documentation-ci.md), the gates that run before any of this
