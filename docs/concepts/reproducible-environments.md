---
title: Reproducible environments
summary: "What a clean environment costs, which isolation level catches which defect, and the pinning decision nobody makes deliberately."
description: "What a clean environment costs, which isolation level catches which defect, and the pinning decision nobody makes deliberately."
diataxis: explanation
audience: developer
concept: reproducible-environments
tags: [gp, supporting]
---

# Reproducible environments

*What a clean environment costs, which isolation level catches which defect, and the pinning decision nobody makes deliberately.*

`supporting` · difficulty 3 · 4h

> Making sure every exercise starts from an environment a reader can recreate exactly.

**Prerequisites:** [Golden paths](golden-paths.md)

**Leads to:** [Cold-start testing](coldstart-testing.md), [Ephemeral lab environments](ephemeral-environments.md), [Workshops and hands-on labs](workshops.md)

## What it is

The "clean environment" half of taking a developer from a clean environment to a
working result. Making it true requires three
decisions: what level of isolation a reader is asked to create, whether
dependencies are pinned, and what your [CI](documentation-ci.md) reproduces.
[Ephemeral environments](ephemeral-environments.md) extend the idea to cloud labs, and [workshops](workshops.md) are where an unreproducible environment hurts most.

They look like infrastructure decisions and they are documentation decisions,
because each one changes what your [quickstart](quickstarts.md) can honestly promise.

## Overview

Every tutorial makes a promise about where it starts. "From a clean environment"
means the reader's machine, with whatever versions happen to be installed that
day, will reach the same result the author did. Reproducible environments are
the practice of making that promise true on purpose: choosing how isolated the
reader's starting point is, deciding whether dependencies are pinned, and making
CI reproduce the reader's setup rather than the author's. The decisions look
like infrastructure. They are documentation decisions, because each one changes
what a page can honestly claim.

**The idea comes from software builds.** The Reproducible Builds project defines
a build as reproducible when anyone can recreate bit-for-bit identical artifacts
from the same source, environment and instructions. Documentation rarely needs
bit-for-bit identity, but it needs the weaker property that matters to a reader:
the same steps produce the same behavior. The causes of failure are the same in
both worlds: something in the environment that nobody wrote down.

**There are two independent controls: isolation and pinning.** Isolation decides
what the reader's setup can see, from a virtual environment per project to a
container to a whole hosted workspace. Pinning decides which versions are
installed, from loose ranges that float with each release to lockfiles to image
digests. They are independent, and conflating them is a common mistake. A
container built from a floating tag is isolated and unpinned; Docker's own
guidance notes that tags are mutable and that only a digest guarantees the same
image.

**The mechanisms differ by ecosystem and converge in shape.** Python has virtual
environments and lockfiles from tools such as uv and Poetry; uv can refuse to
run when its lockfile is out of date. Node keeps a `node_modules` per project
and a lockfile. Nix and similar tools produce lockfiles as a consequence of how
they build. Dev containers describe the whole workspace in a
`devcontainer.json`, defined by an open specification so different tools can
create the same environment from it. Each is the same promise expressed in a
different ecosystem's terms.

**The tradeoffs run against speed and freshness.** Stronger isolation means more
for the reader to install before the first success, which [time to first
success](time-to-first-success.md) measures. Strict pinning means a tutorial
does not break when a dependency releases, and also does not pick up its fixes;
every pin is a decision to update later, which nobody does unless something
forces it. Loose pinning reverses both. The page's position is that whichever
you choose should be chosen deliberately and tested in the state you documented.

**The limits are what an environment cannot capture.** Operating system
differences, hardware, network access, accounts and credentials sit outside most
lockfiles. A dev container hides setup from the reader as much as it automates
it, which is why it supplements written steps rather than replacing them. And CI
that uses a warm cache tests the cache, so a periodic cold run is the only way
to see what a new reader sees.

**For documentation work, this is where a golden path becomes verifiable.** A
[golden path](golden-paths.md) states what a reader can do; a reproducible
environment makes it possible to check that statement automatically through
[cold-start testing](coldstart-testing.md) in CI. The same habits carry into
cloud labs as [ephemeral environments](ephemeral-environments.md) and into
[workshops](workshops.md), where an environment that only works on the author's
machine fails in front of a room.

## How this applies to your role

Golden paths start "from a clean environment", and the word *clean* is doing a
lot of work. A clean environment is the only starting state a document can
assume, because it is the only one that is the same for everyone.

The difficulty is that reproducibility and speed trade off directly, and both
matter to [time to first success](time-to-first-success.md). A reader asked to
build a container before seeing anything work has a slower first success than
one who runs a single `pip install`, and the container reader has a more
reliable one. That trade has no universally right answer, which is why this is
difficulty 3.

## The golden path

Run the cheaper isolation levels, then compare all four on what each can and
cannot catch. About thirty-five minutes.

**Step 1: measure the cost of isolation**

The same trivial task, run four ways:

```bash
cat > task.py <<'EOF'
import sys
print("working result:", sys.version_info[:2])
EOF

# level 1: ambient interpreter
python3 task.py

# level 2: fresh virtual environment
python3 -m venv .v1 && .v1/bin/python task.py

# level 3: fresh environment plus one dependency
python3 -m venv .v2 && .v2/bin/pip install -q requests && .v2/bin/python task.py

# level 4: from a lockfile
.v2/bin/pip freeze > requirements.lock
python3 -m venv .v3 && .v3/bin/pip install -q -r requirements.lock
```

```
level 1: ambient interpreter        0.02s
level 2: fresh venv, no deps        3.40s
level 3: fresh venv + one dep       4.81s
level 4: pinned, from a lockfile    3.69s
```

Two things worth noticing. Creating a virtual environment costs about three and
a half seconds before any dependency is installed, which is the floor on any
cold-start check. And `requests` turned out to pin **five** packages, so one
documented dependency is five unversioned decisions unless you pin.

Level 4 came out faster than level 3 here, because of a warm wheel cache.
Pinning is not inherently slower; it is more *predictable*, which is the actual
property you want.

**Step 2: find out what each level can catch**

Isolation is not a quality ladder. Each level catches a different class of
defect, and choosing one is choosing which defects you are willing to miss:

| Level | Catches | Misses |
|---|---|---|
| Ambient | Nothing about setup | Every undeclared dependency |
| Virtual environment | Undeclared Python packages, missing steps | System packages, interpreter version, locale |
| Container | Also system packages, interpreter, locale, `apt` steps | A dead package index |
| Container, no network cache | Also a yanked release, a registry outage | Very little |

The second row is the common choice and its blind spot is specific: a
quickstart that says `pip install widget` while `widget` needs `libpq-dev` will
pass every virtual-environment check and fail for a reader on a clean machine.
If your instructions contain `apt install`, a virtual environment is not
sufficient isolation and you need a container.

**Step 3: the pinning decision, stated as a trade**

```bash
for i in 1 2; do
  python3 -m venv ".p$i" && ".p$i/bin/pip" install -q cowsay
  echo "run $i: $(".p$i/bin/pip" freeze | tr '\n' ' ')"
done
```

```
run 1: cowsay==6.1
run 2: cowsay==6.1
```

Identical today. Nothing on the page guarantees tomorrow, and that is the whole
decision:

| | Pinned | Unpinned |
|---|---|---|
| Reader gets | What you tested | Whatever is current |
| Breaks when | You update the pin | Upstream ships a change |
| Cold-start test tells you | That your pin still works | That reality still matches the page |
| Maintenance | Scheduled | Unscheduled, and surprising |
| Right for | Tutorials, reproducible research | Quickstarts, where current is the point |

The non-obvious half is in the third row. A pinned cold-start test verifies
your lockfile and stops telling you about the world. An unpinned one is flakier
and reports something you need to know, which is that a reader following your
page today would hit a problem.

The resolution most projects land on: pin the tutorial, leave the quickstart
unpinned, and run the unpinned check on a schedule rather than as a merge gate
so its flakiness does not block contributors.

**Step 4: what to actually write on the page**

The reader needs the isolation step to be one command, whatever you chose:

````bash
cat > docs/quickstart.md <<'MDEOF'
# Quickstart

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install widget
widget sync
```

You should see `synced 0 records`.
MDEOF
````

Three lines, and the first one is what makes the other two honest. Omitting it
is the most common reason a quickstart works for its author: they are in an
environment they created months ago and no longer think about.

**What you built.** A measured cost for each isolation level, a defect class
mapped to each, and a pinning decision made on purpose instead of inherited.

## Reference

### Mechanisms, by ecosystem

| Ecosystem | Isolation | Pinning |
|---|---|---|
| Python | `venv`, `virtualenv` | `requirements.lock`, `uv.lock`, `poetry.lock` |
| Node | `node_modules` per project | `package-lock.json`, `pnpm-lock.yaml` |
| Any | Container image | A digest, not a tag |
| Any | Nix, devbox | Lockfile by construction |
| Hosted | Dev containers, Codespaces | The image digest |

The container row is the one that is usually got wrong. `FROM python:3.12` is
not pinned; `FROM python:3.12@sha256:...` is. A tag is a moving reference, so a
"reproducible" container built from a tag reproduces whatever the tag means
today.

### Dev containers as documentation

A `devcontainer.json` is a documentation artifact: it is the setup instructions
in a form a machine can execute, which makes it the one setup document that
cannot drift from what it describes.

| Pays off when | Does not |
|---|---|
| Setup is genuinely complex | `pip install` is the whole story |
| Contributors are on mixed platforms | Everyone is on the same one |
| Onboarding time is a measured problem | Onboarding is already minutes |
| You already maintain an image | You would be adopting containers for this |

It is not a substitute for written instructions. A reader who cannot use your
container still needs the steps, and a repository with only a dev container has
hidden its setup rather than documented it.

### What CI should reproduce

| Reproduce | So that |
|---|---|
| The reader's environment, not yours | The check means something |
| The isolation level you documented | You test what you promised |
| The pinning state you documented | See step 3 |
| A cold cache, periodically | Index and release problems surface |

The first row is the discipline. A CI job that installs from a cached
pre-built environment is testing your cache, and when the cold-start check
fails the temptation is always to make the environment more permissive, which
converts the one check that finds this class of defect into one that cannot.

## Building it for real

The golden path compares isolation levels and pinning states for one small
example on one machine. Real documentation has many samples in several
ecosystems, readers on every platform, dependencies that release weekly and CI
that is under pressure to be fast. These are the questions to answer, with the
answer this guide would give.

**Pinning: should samples pin their dependencies?** Yes, with a lockfile or
exact versions, and with a scheduled job that updates the pins and runs every
sample against the new set. Pinning without the update job lets samples rot
quietly; floating without tests lets them break loudly. The job is what makes
pinning a decision rather than a freeze.

**Containers: tag or digest?** Digest for anything CI or a lab depends on, with
a bot such as Dependabot opening pull requests that update the digest. Show the
tag in prose so readers can follow along, and keep the digest in the file the
tooling reads. A tag alone reproduces whatever it means today.

**Isolation level: what should the reader be asked to create?** The lightest
level that makes the sample work everywhere you support: a virtual environment
for most language samples, a container when the setup involves system packages
or services. Document that level in the [quickstart](quickstarts.md), and test
at exactly that level.

**Platforms: how do you cover readers on other operating systems?** Run the
cold-start job on each platform you claim to support, at least weekly. When a
step differs by platform, show both versions rather than a note. [Multi-platform
parity](multi-platform-parity.md) covers how to decide which platforms to claim.

**CI cost: how do you keep the checks fast?** Cache on pull requests and run a
cold, cache-free job on a schedule and before releases. Fail the cold job loudly
and treat it as the authoritative result. Never make the cold environment more
permissive to get it passing; fix the instructions or the pins instead.

**Dev containers: when should a repository ship one?** When setup is genuinely
complex or contributors are on mixed platforms, and only alongside written
steps. Pin its base image by digest, build it in CI, and run the same samples
inside it that you run outside. A dev container nobody tests is one more
environment that can drift.

**Offline and restricted networks: what if the reader cannot reach public
package indexes?** Provide a bundle or an image with dependencies included,
pinned by hash, and test the sample with network access blocked. The same
requirement appears for [isolated-region labs](isolated-region-labs.md), and
solving it once serves both.

**Ownership: who updates the environment?** The owner of each sample owns its
pins; a platform owner owns shared base images and the update bot. Review update
pull requests within a week, because a queue of unmerged pin updates is the same
rot with extra steps.

## Explaining it to your team

**Lead with the trade rather than the tooling.** "Reproducibility and time to
first success pull against each other, and we are accountable for both. A
reader who has to build a container before seeing anything work has a slower
first success and a more reliable one. I pick the weakest isolation that
catches my actual failures, and I can say what each level misses."

**The follow-up is pinning**, and the good answer is that it depends on what
the check is for. A pinned cold-start test verifies your lockfile; an unpinned
one verifies that a reader following the page today succeeds. Those are
different questions, so pin the tutorial, leave the quickstart unpinned, and
schedule the unpinned run rather than gating merges on it.

**The tradeoff to name.** Unpinned cold-start checks are the flakiest
thing you will own, and a flaky required check trains people to re-run CI until
green, which damages the credibility of every other gate. That is a real cost
and the mitigation is scheduling rather than pretending the flakiness is not
there.

**One sharper point.** A virtual environment is not enough isolation if your
instructions contain `apt install`. Python-level isolation will pass a
quickstart that depends on an undeclared system library, and the reader on a
clean machine fails on step two. Matching the isolation level to the kinds of
dependency your instructions actually have is the decision, and almost nobody
makes it explicitly.

## Putting it into practice

**The work product.** A cold-start script that creates the isolation level your
docs describe, plus a written reason for your pinning choice.

**Three things to do, in order:**

1. Run the step 1 measurements. Knowing that a bare virtual environment costs
   about three and a half seconds sets your expectations for CI.
2. Grep your setup instructions for `apt`, `brew` or `yum`. Any hit means a
   virtual environment is insufficient isolation for your checks.
3. Write down why your quickstart is or is not pinned. The written reason is
   the deliverable; most projects have the state without the decision.

**How to tell it is working.** `docpack`'s
`scripts/coldstart.sh` creates a fresh virtual environment and installs the way
a reader would, which is level 2 in the table above and the right level for a
pure-Python project. The honest limit, recorded rather than glossed: it would
not catch a system-package dependency, and nothing in that repository needs
one. Naming your isolation level and its blind spot is the habit to keep.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Definitions](https://reproducible-builds.org/docs/definition/), Reproducible
  Builds, undated. The project's definition of a reproducible build and what it
  requires of source, environment and instructions. The standard the
  documentation version of this idea borrows from.
- [Building best
  practices](https://docs.docker.com/build/building/best-practices/), Docker
  Docs, Docker Inc., September 2026. Why image tags are mutable, what pinning to
  a digest buys and costs, and how to keep pins updated automatically. The
  clearest explanation of the container row in the reference table.
- [Development Container
  Specification](https://containers.dev/implementors/spec/), containers.dev
  (devcontainers project), undated. What a dev container definition contains and
  how tools create an environment from it. Read it before treating a
  `devcontainer.json` as setup documentation.
- [Locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/), uv
  documentation, Astral, October 2026. How a lockfile is created, when it is
  considered out of date and how `--locked` turns a stale lockfile into an
  error. A concrete model for pinning that CI can enforce.

## Related

- [Cold-start testing](coldstart-testing.md), what runs in the environment
- [Golden paths](golden-paths.md), which this makes verifiable
- [Quickstarts that survive contact](quickstarts.md), where the venv line belongs
- [Time to first success](time-to-first-success.md), the metric this trades against
