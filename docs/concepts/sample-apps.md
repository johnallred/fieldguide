---
title: Sample applications and galleries
summary: "A gallery is a list of promises, and the two ways it breaks are a sample that stopped working and a sample nobody needed."
description: "A gallery is a list of promises, and the two ways it breaks are a sample that stopped working and a sample nobody needed."
diataxis: how-to
audience: developer
concept: sample-apps
tags: [gp, supporting]
---

# Sample applications and galleries

*A gallery is a list of promises, and the two ways it breaks are a sample that stopped working and a sample nobody needed.*

`supporting` · difficulty 3 · 6h

> Building and maintaining the sample applications, and the gallery developers browse them from.

**Prerequisites:** [Sample walkthroughs](sample-walkthroughs.md), [Code-sample validation](code-sample-validation.md)

**Leads to:** [Demo design](demo-design.md)

## What it is

A set of complete, runnable applications, and an index that presents them.
Unlike a [code sample](code-sample-validation.md) in a page, a sample app is a
standalone project a reader can clone and run; unlike a
[walkthrough](sample-walkthroughs.md), it is not primarily there to be read.

The sample-app gallery is something you own, not just contribute to. The word that matters
is **gallery**, because it is the index that creates the obligations. A gallery
is a published list of promises: these things exist, they work, and they are
worth your time.

## Overview

Some things cannot be shown in a snippet. How configuration is layered, how
authentication threads through a request, how a project's files are organized:
these are shapes, and a reader learns a shape by running a whole project and
poking at it. Sample applications exist for that. A gallery collects them and
tells readers which ones exist, what each teaches and that they work, and those
three promises are what this page is about.

**Samples are documentation that executes, so they decay like software.**
Google's technical writing course puts it plainly: good sample code is often the
best documentation, so treat it like production code, keep it correct and retest
it as systems change. A prose page goes stale slowly and visibly. A sample app
goes stale silently, the day a dependency releases a breaking change or an API
retires a field, and the first person to find out is a reader who blames the
product. Every sample has its own dependency tree and its own decay clock, which
is why a gallery is a maintenance commitment rather than a collection.

**A gallery has three layers.** The *samples* are standalone repositories or
directories, each with an entry point and a declared environment. The *manifest*
is a machine-readable list of what exists, what each sample teaches, how to run
it and what it should print. The *index* is the page readers browse, generated
from the manifest so it cannot list something that is not there. The manifest is
the layer most teams skip, and without it neither verification nor coverage can
be measured, as the reference table shows.

**Sample apps sit beside two lighter alternatives.** An in-page [code
sample](code-sample-validation.md) shows one call and rides on the docs build. A
[walkthrough](sample-walkthroughs.md) explains one task end to end and is meant
to be read. A sample app is meant to be run first and read second, and it earns
its cost only when the subject is an architecture. Teams often over-build
samples for small features and under-build them for the integration patterns
readers actually struggle with. A [demo](demo-design.md) is different again: it
is performed, and its code is optimized for a slot, not for copying.

**The usual failures are drift, absence and irrelevance.** Drift is a sample
that runs and prints the wrong thing, which only an output assertion catches.
Absence is a gallery entry for a sample that was planned but never finished.
Irrelevance is the subtle one: every sample works and none of them covers what
readers ask about, because samples followed feature launches rather than demand.
The golden path measures that gap against support tickets, and [support
deflection](support-deflection.md) explains the signal.

**Ownership is the limit that decides whether a gallery survives.** Tom
Johnson's guide on sample apps warns that teams should settle who maintains a
sample before publishing, because an abandoned repository leaves the docs team
supporting code it does not control. Licensing and legal review add their own
friction. A gallery with a sample per owner, nightly verification and a
documented [retirement](content-retirement.md) path stays honest. One without
them grows until a reader finds the broken entries for you.

**For documentation teams, the gallery is where content quality becomes testable
at the project level.** It depends on [reproducible
environments](reproducible-environments.md) and CI, it feeds demos and
workshops, and it is often the most-copied code your organization publishes.
Getting it right means readers start from working, current code instead of the
version that worked when someone wrote it.

## How this applies to your role

This matters because a gallery is where a corpus's maintenance debt becomes visible to
readers.

A documentation page that goes stale misleads whoever reads it. A sample app
that goes stale wastes an hour of someone's afternoon before failing, and they
conclude the product is broken rather than the sample. Then the gallery entry
that promised it is still sitting there, with a title and a description, in a
list that implies curation.

The quantity makes it worse. Forty samples, each with its own dependencies and
its own release cadence, is forty independent decay processes. Which is why
this is difficulty 3 and why it depends on
[code-sample validation](code-sample-validation.md): a gallery without
automated verification is a liability that grows.

## The golden path

Build a gallery with a manifest, verify every entry, then ask whether the
gallery covers anything readers need. About forty minutes. The second
measurement is the one that changes what you build.

Committed as `drills/gallery_audit.py`, which is the complete version. This
page shows the manifest in full and the checker in fragments; the drill also
writes the sample programs and runs the check whose output is quoted below, so
run it from a clone of this guide. A test holds the drill's manifest and this
page's together.

One row order changed when it was committed. The three zero-ticket topics used
to be listed in the order a Python set happened to iterate them, which is to
say in no order at all; they are now in the order the manifest introduces them.
A table that cannot be regenerated is a screenshot with extra steps.

**Step 1: the gallery as a manifest, not a page**

````bash
mkdir -p gallery/samples/{hello,batch,stale} && cd gallery
cat > gallery.yaml <<'EOF'
samples:
  - id: hello
    title: Hello widget
    teaches: [install, first-call]
    entrypoint: samples/hello/main.py
    expect: "widgets: 3"
  - id: batch
    title: Batch requests
    teaches: [batching]
    entrypoint: samples/batch/main.py
    expect: "sent 2 batches"
  - id: stale
    title: Streaming responses
    teaches: [streaming]
    entrypoint: samples/stale/main.py
    expect: "streamed 10 chunks"
  - id: missing
    title: Webhooks
    teaches: [webhooks]
    entrypoint: samples/missing/main.py
    expect: "received 1 webhook"
EOF
````

The manifest is the gallery. The page that readers see is generated from it,
which means the index cannot list something the manifest does not describe, and
every claim in it is checkable. `teaches` and `expect` are the two fields that
make the rest of this page possible.

**Step 2: verify every entry**

```python
for s in gallery["samples"]:
    entry = Path(s["entrypoint"])
    if not entry.exists():
        problems.append(f"{s['id']}: entrypoint {entry} does not exist")
        continue
    r = subprocess.run([sys.executable, str(entry)],
                       capture_output=True, text=True, timeout=30)
    if r.returncode != 0:
        problems.append(f"{s['id']}: exited {r.returncode}")
    elif s["expect"] not in r.stdout:
        problems.append(f"{s['id']}: expected {s['expect']!r}, got {r.stdout.strip()!r}")
```

```bash
python3 drills/gallery_audit.py   # from a clone of this guide
```

```
GALLERY  stale: expected 'streamed 10 chunks', got 'streamed 8 chunks'
GALLERY  missing: entrypoint samples/missing/main.py does not exist
FAIL: 2/4 samples verified
exit=1
```

Two defect classes, and they are different in kind.

`stale` is **drift**: the sample runs and its behavior changed, which only an
output assertion catches, exactly as on the
[code-sample validation](code-sample-validation.md) page. `missing` is worse:
a gallery entry with a title, a description and no code. Somebody listed a
sample they intended to write.

Half the gallery was a promise it could not keep, and the index gave no sign.

**Step 3: ask what the gallery covers**

A verified gallery can still be useless. Cross the `teaches` tags against what
readers ask about.

**The ticket counts below are invented**, because this project has no support
queue. They stand in for the one input this measurement cannot be run without,
and they are the shape such a distribution reliably has: a long head of
failure-mode questions and a tail of feature questions. Substitute your own
before drawing any conclusion from the arithmetic.

```python
covered = {t for s in gallery["samples"] for t in s["teaches"]}
#: Stand-in for a real support queue. Replace with yours.
asked_about = {"retries": 41, "auth": 33, "error-handling": 28,
               "pagination": 12, "batching": 6, "streaming": 3}
```

```
topic             in gallery  tickets
retries                    -       41
auth                       -       33
error-handling             -       28
pagination                 -       12
batching                 yes        6
streaming                yes        3
install                  yes        0
first-call               yes        0
webhooks                 yes        0

tickets about uncovered topics: 114 of 123
```

**On that stand-in distribution, 114 of 123 tickets concern topics with no
sample.** The gallery covers install, first call and webhooks, which generate
no tickets at all, and covers none of retries, auth, error handling or
pagination. The arithmetic is only as good as the input; what travels is the
shape, and the shape is not an accident.

That is the normal state of a gallery, and the reason is structural rather than
negligent. Samples get written when a feature ships, so the gallery documents
the **happy path of each feature** and nothing about the failure modes readers
hit in production. Retries and error handling are not features; they are what
happens when features meet reality, so nobody is assigned to demonstrate them.

**Step 4: what the two measurements tell you to do**

```
verified: 2/4
demand coverage: 9 of 123 tickets
```

Those numbers point in different directions, and both are actionable. The
verification failure says fix or delete two entries today. The coverage gap
says the next sample you write should be about retries, not about the feature
that shipped last week.

Deleting is the underrated half. A gallery of ten samples that all work and
cover the top three support topics beats forty where six are broken, and
`missing` should be removed from the manifest rather than left as an aspiration.

**What you built.** A manifest whose claims are checked, a verification run
that found half the gallery wanting, and a demand measurement that says what to
write next.

## Reference

### Sample app against the alternatives

| | In-page sample | Walkthrough | Sample app |
|---|---|---|---|
| Length | Lines | A page | A project |
| Read or run | Read | Read, then run | Run, then read |
| Dependencies | The docs build | The docs build | Its own |
| Decay rate | Slow | Slow | Fast, independently |
| Verified by | [Sample validation](code-sample-validation.md) | Same | Its own CI job |
| Right for | One API call | One task end to end | An architecture |

A sample app earns its cost when the thing being shown is a **shape**: how the
pieces fit, how configuration is layered, what a real project's structure looks
like. For anything smaller, an in-page sample is cheaper to maintain and
likelier to be read.

### The manifest fields that earn their place

| Field | Enables |
|---|---|
| `entrypoint` | Verification; without it the gallery cannot be checked |
| `expect` | Catching drift rather than only breakage |
| `teaches` | The coverage measurement in step 3 |
| `stack` or `requires` | Filtering, and a reproducibility check |
| `updated` or `verified` | [Freshness](freshness-monitoring.md), per sample |
| `status` | Permits a published "unmaintained" state |

`teaches` is the one most galleries omit and the one that makes the gallery
analyzable. Without it you cannot answer whether the gallery covers anything,
only whether it runs.

### How galleries actually fail

| Failure | Cause | Detected by |
|---|---|---|
| A sample no longer runs | Dependency or API change | Running it in CI |
| A sample runs and lies | Behavior drifted | An output assertion |
| A listed sample does not exist | Someone listed an intention | Entrypoint check |
| The gallery covers nothing readers need | Samples follow feature launches | The demand measurement |
| Forty samples, six broken | No per-sample ownership | All of the above, plus retirement |
| Each sample pins differently | No shared environment policy | [Reproducible environments](reproducible-environments.md) |

### Running them in CI without the bill

| Strategy | Cost |
|---|---|
| Every sample on every pull request | Prohibitive past a handful |
| Nightly, all samples | Good default; failures open issues |
| On pull request, only samples touching changed paths | Fast and partial |
| Weekly, with dependency updates | Catches upstream drift specifically |
| Smoke only: it starts and exits 0 | Cheap, and misses drift |

Nightly plus output assertions is the usual right answer. Smoke testing a
gallery is the common choice and it catches only the first failure row above.

### Retiring a sample

A gallery needs a documented way to remove an entry, or it only grows.
[Retirement](content-retirement.md) applies: remove it from the manifest, leave
a redirect if it had a URL, and say why. A sample marked unmaintained in a
gallery is more honest than one quietly broken, and far more honest than one
listed and absent.

## Building it for real

The golden path builds a four-entry gallery with toy programs that run in
milliseconds and need no credentials. A real gallery has dozens of samples in
several languages, cloud resources that cost money, secrets, external
contributors and a product that ships every few weeks. These are the questions
to answer, with the answer this guide would give.

**Ownership: who maintains each sample?** One named owner per sample, recorded
in the manifest, with the docs team owning the gallery and its checks. A sample
whose owner leaves gets a new owner within a release cycle or moves to
unmaintained status. Samples owned by "the team" are owned by nobody.

**Repository layout: one repository or many?** One repository for samples that
share a language and a release cadence, so a single CI configuration and a
single dependency policy cover them. Separate repositories only when readers
need to clone a sample on its own, such as a template. GitHub template
repositories suit starter projects, because readers get a clean copy without the
sample's history.

**Dependencies: how do you keep samples current without breaking them?** Pin
every dependency, then let an update bot such as Dependabot propose upgrades on
a schedule, and merge them only when the sample's output assertion passes.
Unpinned samples break on someone else's release day; pinned samples with no
updates quietly teach old versions.

**Cloud resources and cost: how do you test samples that need real services?**
Run them nightly against a dedicated test account with budget alerts and
automatic teardown, as the reference section's CI strategies suggest. Use the
provider's emulator or sandbox where one exists. A sample that cannot be tested
cheaply should say so in its manifest rather than claim verification it does not
have.

**Secrets: how do samples handle credentials?** Read them from environment
variables, commit an example environment file with placeholder values and never
commit a real key, even a test one. Add secret scanning to the repository.
Readers copy sample code into production, so whatever pattern the sample uses
for credentials is the pattern they ship.

**Product releases: what happens to samples when the API changes?** The pull
request that changes the API runs the affected samples, using path-based
triggers from the CI table. Breaking changes ship with updated samples or with
those samples marked unmaintained in the same release.
[Versioning](versioning.md) decides whether old samples stay available for
readers on old versions.

**External contributions: should you accept community samples?** Yes, into a
clearly labeled community section with the same manifest requirements and
checks, and with the contributor named as owner. Promote a community sample to
the main gallery only when your team agrees to own it.

**Coverage: how do you decide what to build next?** From demand, not from
launches: count tickets, search queries and forum questions by topic and compare
them with the manifest's `teaches` field. Build the sample for the largest
uncovered topic first. Retire samples that teach topics nobody asks about.

## Explaining it to your team

**Lead with the gallery as a promise list.** "A sample app that goes stale
costs a reader an hour and they conclude the product is broken, not the sample.
So the gallery is a manifest rather than a page: each entry declares an
entrypoint, an expected output and what it teaches, the page is generated from
it, and CI runs every one."

**The follow-up is coverage, and this is the stronger half.** A verified gallery
can still be useless. Crossing the `teaches` tags against support volume on my
own worked example puts 114 of 123 tickets on topics with no sample. I should
be clear that those ticket counts are invented, since I have no support queue;
the reason to expect that shape is structural. Samples get written when
features ship, so a gallery documents each feature's happy path and nothing
about retries, auth or error handling. Those are not features,
so nobody is assigned to demonstrate them.

**The tradeoff to name.** Every sample is an independent maintenance
commitment with its own dependency tree, and the honest consequence is that the
right number of samples is much smaller than teams want. Ten that work and
cover the top support topics beat forty with six broken, and getting from forty
to ten means deleting, which needs a retirement policy nobody wants to write.

**One sharper point.** The entrypoint check is the cheapest finding in this
whole area. A gallery entry with a title, a description and no code is the
easiest thing in the world to create, because the index and the implementation
live in different places. One `Path.exists()` per entry catches it, and on an
old gallery it usually catches something.

## Putting it into practice

**The work product.** A gallery driven by a manifest, a CI job that runs every
entry and asserts its output, and a coverage measurement against support
volume.

**Three things to do, in order:**

1. Run the golden path. Step 2's entrypoint check takes a minute to write and
   finds real things.
2. Tag your existing samples with what they teach, then rank your support
   topics by volume. The gap is your [backlog](docs-prioritization.md), and it will not look like your
   roadmap.
3. Pick the oldest sample nobody has verified and run it. Whatever happens is
   information.

**How to tell it is working.** Neither of this guide's
repositories ships a real sample gallery. The four-entry gallery above is
committed as `drills/gallery_audit.py`, which the
[demonstrated](../demonstrated.md) page records as partial; `docpack` validates samples
embedded in its own documentation, which is the in-page case rather than this
one. What travels is one real measurement and one method: half the gallery was
unverifiable, which the entrypoint and output checks found, and the coverage
cross-tabulation is a method whose ticket counts here are invented and have to
come from your own queue.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Creating sample
  code](https://developers.google.com/tech-writing/two/sample-code), Google for
  Developers, Technical Writing Two, updated 2025. A short lesson on what makes
  sample code good: correct, concise, safe to reuse, commented where it is not
  obvious and retested as systems change.
- [Sample
  apps](https://idratherbewriting.com/learnapidoc/docapis_sample_apps.html), Tom
  Johnson, I'd Rather Be Writing, updated 2026. A technical writer's view of
  sample apps, including the ownership and licensing questions to settle before
  publishing one.
- [Dependabot version
  updates](https://docs.github.com/en/code-security/dependabot/dependabot-version-updates/about-dependabot-version-updates),
  GitHub Docs, undated. How scheduled dependency update pull requests work,
  which is the usual mechanism for keeping pinned samples current.
- [Creating a template
  repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-template-repository),
  GitHub Docs, undated. How to publish a starter sample that readers can copy
  into a new repository without its history.

## Related

- [Sample walkthroughs](sample-walkthroughs.md), the readable form of the same material
- [Code-sample validation](code-sample-validation.md), the verification this depends on
- [Reproducible environments](reproducible-environments.md), what each sample has to declare
- [Support deflection](support-deflection.md), the demand signal from step 3
