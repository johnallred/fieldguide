---
title: Treating docs, setup and samples as one product
summary: The unit a developer experiences is not the page; it is everything between arriving and first success.
description: The unit a developer experiences is not the page; it is everything between arriving and first success.
diataxis: explanation
audience: developer
concept: docs-as-product
tags: [craft, core]
---

# Treating docs, setup and samples as one product

*The unit a developer experiences is not the page; it is everything between arriving and first success.*

`core` · difficulty 2 · 3h

> Treating setup, runnable samples and documentation as one product the developer experiences.


## What it is

Owning the whole route from a developer arriving to a developer succeeding,
rather than owning the pages along it. Setup instructions, the install script,
the [sample repository](sample-apps.md) and the tutorial are one deliverable with one success
criterion, even when three different teams maintain them.

## Overview

A developer trying a platform for the first time does not experience pages. They
experience a route: a [landing page](landing-pages.md), an install command, a package, a runtime
prerequisite, a sample repository, a downloaded artifact and, if all of it lines
up, a result on screen. Each of those pieces usually has a different owner with
a different test suite. Treating docs as a product means taking responsibility
for the route as a whole, so that the thing the developer experiences has an
owner even when the pieces do not.

**The problem it solves is organizational, not editorial.** Most first-run
failures are not wrong sentences. They are seams: a sample that pinned a newer
runtime than the install page mentions, a download that started requiring a
sign-in, a quickstart written against last quarter's package. Every team passes
its own checks and the developer still fails. Page ownership has no place to
record that failure, because it belongs to no page.

**The idea borrows product management's habits and applies them to content.**
Cloudflare's documentation team described the shift in 2022 as moving from
finishing writing projects to running content as an ongoing offering, planned
with the same research, feedback and analytics as the product, and shipped with
its releases. PostHog's handbook states the same principle flatly and puts the
responsibility for documenting a feature on the team that builds it. The common
thread is that documentation has users, a roadmap, quality measures and a
release process, instead of a queue of requests.

**In practice it has three parts.** The first is the *route*: an explicit list
of every artifact between arriving and first success, with its owner. The second
is a set of *gates*, one per seam, that fail loudly when two artifacts disagree:
[cold-start tests](coldstart-testing.md), [code-sample
validation](code-sample-validation.md), [link checking](link-checking.md) and
prerequisite checks like the one in the golden path. The third is a *measure* of
the route rather than the pages, such as [time to first
success](time-to-first-success.md) or minutes spent off the documented path.

**It is easy to confuse with neighboring ideas.** [Docs as
code](docs-as-code.md) is a tooling practice: documentation in version control,
reviewed and built like software. It makes product ownership cheaper, because
the gates can run in the same CI as the code, but it does not supply the
ownership. [Golden paths](golden-paths.md) are the route designed on purpose;
this concept is the claim that someone has to own it once it exists. And the
research view of developer experience, such as the 2023 ACM Queue article by
Storey, Forsgren and Greiler, frames the same territory in terms of [feedback
loops](developer-feedback-loops.md), [cognitive load](cognitive-load.md) and
flow. A broken first run scores badly on all three.

**Its limit is authority.** A documentation team that claims the route does not
gain control over engineering's release schedule, the platform team's driver
versions or the infrastructure team's download service. What it can own is
detection, the gates that turn an invisible seam into a red build with a named
cause, and escalation, through [release readiness](release-readiness.md) and a
definition of done that names documentation. Where neither is accepted, product
ownership becomes a person reporting failures they cannot fix, which is a real
cost of the role and worth naming early.

**It matters for documentation work because it changes what counts as done.** A
page that is accurate on a route that fails is not a finished product, and a
team measured in pages shipped will keep producing accurate pages on broken
routes. Moving the measure to the developer's outcome is what makes the rest of
this guide's practices, from [sample apps](sample-apps.md) to [freshness
monitoring](freshness-monitoring.md), add up to one thing.

## How this applies to your role

The principle fits in one sentence, and most of developer-education work
follows from it: treat setup, runnable samples and docs as one product, so a
developer reaches first success in minutes with zero help.

The failure this prevents is organizational rather than editorial. The page is
correct. The sample repository is correct. The install script is correct. The
developer still fails, because the sample assumes a driver version the install
page does not mention, and no single owner is responsible for the seam. Each
team passes its own tests.

On a Tuesday this is mostly about **who owns the seams**. A developer reports
that the [quickstart](quickstarts.md) does not work. Investigating, the cause is that the sample
repo pinned a dependency three weeks ago and the docs page predates the pin. In
a page-ownership model, that is nobody's defect, and the conversation is about
whose ticket it is. In a product-ownership model it is yours, and the fix is
[a cold-start test](coldstart-testing.md) that would have caught it, which you
also own.

The second reason this is `core`: it is what makes
[time to first success](time-to-first-success.md) a meaningful metric. If you
only own pages, the number you can move is small and the number the developer
experiences is somebody else's.

## The golden path

Measure one real route end to end, find the seam, and write the thing that
watches it. About forty minutes.

**Step 1: write the route down as a sequence of artifacts**

Not as a page outline. As the things a developer actually touches.

```bash
mkdir -p product-drill && cd product-drill
cat > route.md <<'EOF'
# Route: zero to first inference result

| # | Artifact                      | Owner        | Can it fail alone? |
|---|-------------------------------|--------------|--------------------|
| 1 | Landing page                  | docs         | no                 |
| 2 | Install page                  | docs         | no                 |
| 3 | pip package                   | release eng  | yes                |
| 4 | Driver / runtime prerequisite | platform     | yes                |
| 5 | Quickstart page               | docs         | no                 |
| 6 | Sample repository             | engineering  | yes                |
| 7 | Model artifact download       | ml infra     | yes                |
| 8 | First result on screen        | nobody       | --                 |
EOF
cat route.md
```

The last two columns are the point. **Four of eight artifacts are owned by
people whose tests do not include this route**, and the final row, which is the
only one the developer cares about, is owned by nobody.

**Step 2: walk it and record where time goes**

```bash
cat > walk.md <<'EOF'
Walk the route on a clean machine. Record elapsed time per step and every
moment you had to leave the documented path.

| # | Step                  | Minutes | Left the path? |
|---|-----------------------|---------|----------------|
| 1 | Found the quickstart  |     2   | no             |
| 2 | Installed the package |     3   | no             |
| 3 | Ran the sample        |     -   | FAILED         |
| 4 | Searched the error    |    14   | yes: GitHub issue |
| 5 | Installed the runtime |     6   | yes: undocumented |
| 6 | Reran the sample      |     1   | no             |

Total: 26 minutes, of which 20 were off-path.
EOF
cat walk.md
```

Two numbers matter and neither is the total. **Minutes off-path** is the real
measure of the product, because off-path time is where developers abandon. And
**which seam produced it**: step 4 was caused by step 5's prerequisite being
owned by a team that does not read the quickstart.

**Step 3: build the thing that watches the seam**

The seam is between the install page's claimed prerequisites and the sample's
actual ones. That is checkable.

```bash
mkdir -p docs sample
cat > docs/install.md <<'EOF'
---
title: Install
requires:
  - python>=3.10
  - widget-runtime>=2.0
---
# Install

    pip install widget
EOF

cat > sample/requirements.txt <<'EOF'
widget>=1.4
widget-runtime>=2.4
numpy>=1.26
EOF

cat > check_prereqs.py <<'PY'
"""Fail when the sample needs something the install page does not promise.

The seam this watches is organisational: the sample's requirements file is
owned by engineering and the install page is owned by docs, and nothing
otherwise connects them. A developer finds the gap by failing.
"""
import re
import sys
from pathlib import Path

import yaml

NAME = re.compile(r"^([A-Za-z0-9_.-]+)")


def declared(page: Path) -> dict[str, str]:
    front = page.read_text(encoding="utf-8").split("---")[1]
    out = {}
    for item in yaml.safe_load(front).get("requires", []) or []:
        match = NAME.match(item)
        if match:
            out[match.group(1).lower()] = item
    return out


def required(reqs: Path) -> dict[str, str]:
    out = {}
    for line in reqs.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        match = NAME.match(line)
        if match:
            out[match.group(1).lower()] = line
    return out


def main() -> int:
    promised = declared(Path("docs/install.md"))
    needed = required(Path("sample/requirements.txt"))

    missing = sorted(set(needed) - set(promised))
    mismatched = [
        (name, promised[name], needed[name])
        for name in sorted(set(needed) & set(promised))
        if promised[name] != needed[name]
    ]

    for name in missing:
        print(f"UNDOCUMENTED  the sample needs {needed[name]!r}, "
              f"the install page never mentions it", file=sys.stderr)
    for name, page, sample in mismatched:
        print(f"VERSION SKEW  install page promises {page!r}, "
              f"the sample needs {sample!r}", file=sys.stderr)

    failures = len(missing) + len(mismatched)
    print(f"{'FAIL' if failures else 'ok'}: {failures} seam problem(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
PY
python3 check_prereqs.py
```

**Step 4: close it and confirm the gate turns green**

```bash
python3 - <<'PY'
import pathlib
p = pathlib.Path("docs/install.md")
p.write_text(p.read_text()
             .replace("widget-runtime>=2.0", "widget-runtime>=2.4")
             .replace("  - python>=3.10",
                      "  - python>=3.10\n  - widget>=1.4\n  - numpy>=1.26"))
PY
python3 check_prereqs.py
```

Three findings came out of one check, and the third is the one worth noticing.
`widget-runtime` was a version skew, `numpy` was undocumented, and **`widget`
itself was undeclared**: the install page said `pip install widget` without ever
stating which version the sample needs. That is invisible until something
compares the two files, and it is the most common form of this defect. A page
that tells you to install a thing is not the same as a page that tells you which
version of it works.

**What you built.** A check that fails when two teams' artifacts disagree, and
a written route that shows which of the eight steps nobody owns. The check is
small; the route document is the thing that changes conversations, because it
turns "whose bug is this" into "this seam has no owner and here is the gate I
put on it".

## Reference

### The shift in the unit of ownership

| Page ownership | Product ownership |
|---|---|
| Is the page accurate? | Does the developer succeed? |
| My tests pass | The route works on a clean machine |
| The sample repo is engineering's | The seam is mine |
| Measured in pages shipped | Measured in [time to first success](time-to-first-success.md) |
| A broken route is a routing problem | A broken route is a defect with my name on it |

### The seams, and what watches each

| Seam | Typical failure | Gate |
|---|---|---|
| Install page to package | Version drift | Prerequisite check, as above |
| Docs to sample repository | Sample moved or pinned | [Code-sample validation](code-sample-validation.md) |
| Docs to runtime prerequisite | Undocumented dependency | [Cold-start testing](coldstart-testing.md) |
| Sample to model or data artifact | Download moved, auth added | A smoke test that fetches it |
| Release to documentation | Capability ships undocumented | [Release readiness](release-readiness.md) |
| Page to page | Dead cross-reference | [Link checking](link-checking.md) |

### What to measure

| Metric | Why it is better than it looks |
|---|---|
| Minutes off-path | Where developers actually abandon. Total time hides this |
| Number of artifacts on the route | A proxy for how many ways it can break |
| Artifacts owned by teams whose CI excludes the route | The real risk register |
| First-attempt success rate on a clean machine | The only number that matches the promise of first success with zero help |

### The limits of this framing

| Claim | Honest version |
|---|---|
| "I own the route" | You own the gates. You do not own engineering's priorities |
| "One product, one owner" | Four teams still ship four artifacts on their own schedules |
| "Cold-start testing proves it works" | It proves it works on the CI runner's clean machine, not on the developer's |

## Building it for real

The golden path checks one seam on one route in a directory you control. A real
product has many routes, several platforms, artifacts that change on other
teams' schedules and no single person with authority over all of them. These are
the questions that come up when you run docs as a product for real, with the
answer this guide would give.

**Ownership: who is accountable for the route?** One named person per route,
usually in documentation or developer education, accountable for the route
working and for the gates that watch it. Each artifact keeps its own owner.
Write the route document with both columns and get each artifact owner to agree
that a red gate on their seam is their defect. Without that agreement the route
owner becomes a ticket router.

**Which routes: do you own every path through the docs?** No. Own the few routes
that new users actually take, chosen from [docs analytics](docs-analytics.md)
and onboarding data: usually the main [quickstart](quickstarts.md), one per
major platform and the most common integration. Every other page gets ordinary
page-level checks. A route you cannot afford to test on every change is a route
you do not own.

**Release coupling: what happens when the package ships faster than the docs?**
Pin the route to versions, and test the route against the release candidate in
the release pipeline, not after it. A release that breaks the quickstart should
fail its own CI, which is the practical meaning of documentation in the
definition of done; [release readiness](release-readiness.md) covers the process
and [versioning](versioning.md) covers keeping older routes working.

**External dependencies: how do you watch artifacts you do not control?** With a
scheduled smoke test, not only a test on change. Model downloads, container
registries, package mirrors and sign-up flows change without a commit in your
repository, so run the route nightly from a [clean
environment](reproducible-environments.md) and alert on the first failure. A
route that is tested only when docs change is tested least when it breaks.

**Platforms: is a route on macOS the same product as the route on Linux?** No;
each platform is its own route with its own seams, and the commonest silent
failure is a route that works on the platform the author uses. Run the
cold-start test on every platform you claim to support, and remove claims you
cannot test. [Multi-platform parity](multi-platform-parity.md) goes deeper.

**Samples: who owns the sample repository?** The team that owns the feature owns
its sample's correctness, and the route owner owns the check that proves it
still runs against the documented steps. Archive samples that no route uses
rather than keeping them half-maintained, because a stale sample that search
engines still find is a route you did not design. [Sample apps](sample-apps.md)
covers the repository itself.

**Planning: where does documentation work live?** In the same backlog and
planning cycle as the feature, with documentation tasks sized and scheduled
before the feature is committed to a date. A separate documentation queue fed by
requests after launch is the page-ownership model with a new name. [Docs
prioritization](docs-prioritization.md) covers deciding what to do when the
backlog is larger than the team.

**Measurement: what number do you report?** First-attempt success on a clean
machine for each owned route, from the scheduled run, plus [time to first
success](time-to-first-success.md) from real users where you can instrument it.
Report pages shipped only as context. Pair the numbers with [implementation
feedback](implementation-feedback.md) from people who actually tried the route,
because a route can pass in CI and still lose people at a confusing step.

## Explaining it to your team

**How to explain it.** Lead with the seam, not the philosophy.
"The quickstart was accurate and the sample repository was accurate and the
route failed, because the sample had pinned a runtime version three weeks
earlier. I added a check that compares the sample's requirements against the
prerequisites the install page declares, and it fails the build when they
diverge. Before that, the gap was nobody's defect."

**The follow-up is about authority**, and it is the real question: how do you own
a product made of other teams' artifacts when you cannot direct those teams? The
answer is that you own the *detection*, not the artifacts. A gate that fails
loudly when engineering's pin drifts is available to you without anyone's
permission, and it converts an invisible seam into a red build with a named
cause. That is usually enough, because the argument changes from "please care
about documentation" to "this check is red and here is the commit".

Where it is not enough, the escalation is
[release readiness](release-readiness.md): getting documentation into the
[definition of done](developer-advocacy.md), which is a political project rather than a technical one.

**The tradeoff to name.** Claiming the whole route means owning failures
you cannot fix. You will be the person who reports that the model download
started requiring authentication, and you will not be the person who can change
it back. That is genuinely uncomfortable and it is the job: the alternative is a
documentation team that passes all its own tests while developers fail.

**One sharper point.** The strongest version of this is that **the route is the
product's actual API for new users**, and it is the only part of a platform that
every single user touches in the same order. Teams instrument their services
heavily and instrument that route not at all. Pointing out that the
highest-traffic, least-monitored path in the product is the first ten minutes is
a good way to get resources, and it is exactly the argument behind treating "setup, runnable samples, and
docs as one product".

## Putting it into practice

**The work product.** A route document and one gate on one seam. The route document is unusual, takes an hour, and gives every team on the route the same picture.

**Three things to do, in order:**

1. **Walk a route on a clean machine and record minutes off-path.** Any
   product, including one you do not work on. The off-path number is the
   finding, and almost nobody has it. Predict the off-path minutes first. On a
   route you own the guess is usually low by a factor, and that factor is the
   number worth reporting.
2. **Build one seam check.** The golden path above is a working one. Point it at
   two real files in a project you know.
3. **Name the artifacts on the route whose owners' CI excludes the route.** That
   list is a risk register nobody has written, and presenting it is a stronger
   demonstration of product ownership than any page.

**How to tell it is working.** "I think of docs as a product" is a slogan. A table
of eight artifacts, five owners, and a measured twenty minutes off-path is not.

### How this would be demonstrated elsewhere

A repository can show that setup, samples and documentation are built and
tested together, and this one does. What it cannot show is the organizational
half: that they are *owned* together, planned together and released together,
which is what the concept actually asserts.

**Where the skill is exercised.** In a release meeting, when someone asks
whether the docs are ready and the honest answer is a gate rather than an
opinion. In the decision to hold a launch for a broken quickstart. In whose
backlog a sample lives.

**What a learner would do.** Take the last three features your team shipped and
reconstruct, from records rather than memory, when the documentation work
started relative to the code. Then ask who decided it was done. Those two facts
describe whether docs are a product or a deliverable, and neither is a matter of
opinion once you look.

Then run the cheaper experiment: pick one feature and treat its quickstart as a
release blocker for a single release. The interesting output is not the
quickstart, it is the conversation that happens when it blocks something.

**What competence looks like.**

| Evidence | Why it carries weight |
|---|---|
| A release that waited for documentation | Someone had the authority and used it |
| A sample owned by the team that owns the feature | The authorship question, answered |
| A definition of done naming documentation | It survives a deadline |
| A quickstart in the same CI run as the code | The mechanizable half |
| A feature shipped without docs, and the record of why | Honest exceptions beat a perfect claim |

**What this guide and its companion can point at.** `docpack` builds its
samples, its site, its [`llms.txt`](llms-txt.md) and its chunk artifacts from one command and
gates all of them on one CI run, and its tutorial is executed from an empty
virtual environment on every change. That is the product half made real.

**Why it is not the demonstration the page needs.** One person wrote all of it,
so nothing was negotiated, nobody had to be persuaded, and no release was ever
held. The hard part of this concept is entirely social and a single-author
repository removes it by construction. That is why the entry here is not
upgraded past the mechanical half.

## Further reading

Each source was opened and checked on 30 November 2026.

- [How we treat content as a
  product](https://blog.cloudflare.com/content-as-a-product), Kim Jeske,
  Cloudflare, May 2022. A documentation team's account of adopting product and
  agile practices for content, including what it kept and what it dropped. The
  most concrete public description of the shift this page describes.
- [How we write docs](https://posthog.com/handbook/content/docs), PostHog
  handbook. A company handbook that treats docs as a product and assigns
  documentation of new features to the teams that build them. Useful as a
  working policy you can compare with your own.
- [DevEx: What Actually Drives
  Productivity](https://queue.acm.org/detail.cfm?id=3595878), Margaret-Anne
  Storey, Nicole Forsgren and Michaela Greiler, ACM Queue vol. 21 no. 2, 2023.
  The feedback loops, cognitive load and flow framework for developer
  experience. Gives you research vocabulary for why a broken first run costs
  more than its minutes.
- [Docs for Developers: An Engineer's Field Guide to Technical
  Writing](https://link.springer.com/book/10.1007/978-1-4842-7217-6), Jared
  Bhatti, Sarah Corleissen, Jen Lambourne, David Nunez and Heidi Waterhouse,
  Apress, 2021. Follows a development team launching a new product, from
  understanding users' needs through publishing, measuring and maintaining the
  docs. The best single book on running documentation as an ongoing practice
  rather than a deliverable.

## Related

- [Golden paths](golden-paths.md), the route done deliberately
- [Cold-start testing](coldstart-testing.md), the gate on the biggest seam
- [Time to first success](time-to-first-success.md), the number this makes measurable
- [Release readiness](release-readiness.md), the political escalation
