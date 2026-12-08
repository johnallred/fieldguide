---
title: GitHub Actions for docs
summary: Implementing the gates so CI and a contributor's laptop run the same checks.
description: Implementing the gates so CI and a contributor's laptop run the same checks.
diataxis: how-to
audience: developer
concept: github-actions
tags: [qa, core]
---

# GitHub Actions for docs

*Implementing the gates so CI and a contributor's laptop run the same checks.*

`core` · difficulty 2 · 4h

> Writing and maintaining the CI workflows that build, check and publish your documentation.

**Prerequisites:** [Documentation CI](documentation-ci.md)

**Leads to:** [Preview deployments and publishing](preview-deployments.md)

## What it is

The YAML that runs your documentation gates on every pull request, publishes
the site on merge, and caches enough of the environment that the whole thing
finishes before the author has switched tasks.
[Link checking](link-checking.md) is one of the jobs it usually runs.

The interesting problem is not the syntax. It is that the workflow file is a
*second* definition of what the checks are, and a second definition drifts from
the first.

## Overview

GitHub Actions solves the "and then automatically" part of
[docs-as-code](docs-as-code.md). Putting documentation in a repository gives you
history and review; it does not, by itself, build the site, run the checks or
publish anything. Actions is GitHub's built-in automation service: a YAML file
in `.github/workflows` says which events should start work, and GitHub runs that
work on a fresh machine. For a documentation team, that is where the gates that
fail a pull request and the job that publishes the site usually live.

**The model has five parts, and they map cleanly onto a docs pipeline.**
GitHub's own introduction names them. A *workflow* is the YAML file. An *event*,
such as a push, a pull request, a schedule or a manual trigger, starts it.
*Jobs* are groups of steps that run on one machine, in parallel unless one is
told to wait for another. *Actions* are reusable packaged steps, such as
checking out the code or deploying to GitHub Pages. *Runners* are the machines,
either hosted by GitHub or your own. A typical docs repository has one workflow
with a fast quality job on every pull request, a slower [sample](code-sample-validation.md) or
[cold-start](coldstart-testing.md) job, a publish job on merge, and a scheduled
[external link check](link-checking.md).

**Its advantage is proximity, not capability.** Other CI systems, such as GitLab
CI, CircleCI, Jenkins or a docs host's own build, run the same commands just as
well. What Actions adds is that it sits where the pull request already is: check
results appear on the pull request, required checks block the merge button
through branch protection, and [preview deployments](preview-deployments.md) and
GitHub Pages publishing are a few lines away. For a repository already on
GitHub, that removes an integration to maintain. On GitLab, GitLab CI fills the
same role, and the lessons on this page transfer almost unchanged.

**The workflow file is a second definition of your checks.** That is the problem
the golden path below is built around. Every gate written directly into YAML is
a gate a contributor cannot run before pushing, and a list of commands that will
drift from whatever the contributor does run. The fix is structural: one local
entry point, such as a Makefile target per gate, that both people and CI call,
with the workflow reduced to setting up the environment and invoking it.
[Documentation CI](documentation-ci.md) covers which gates belong in that entry
point.

**Security is the part docs teams most often get wrong.** A workflow runs code
with a token that can act on the repository, and many docs workflows run
third-party actions. GitHub's secure use guidance recommends a read-only default
for the workflow token, raised only for the job that needs it, and warns against
the `pull_request_target` trigger unless it is necessary, because it runs with
secrets and write access. Third-party actions are a supply chain: in 2025 the
`tj-actions/changed-files` action was compromised in a way that could expose
secrets, and CISA added it to its known exploited vulnerabilities catalog.
GitHub now offers workflow dependency lockfiles, generally available since
October 2026, which record the exact commit of every action a workflow uses,
including transitive ones.

**Its limits are speed, cost and opacity.** Each run starts on a fresh machine,
so without caching every job reinstalls its dependencies. Minutes are billed
beyond the free allowance on private repositories. A workflow cannot be run
locally in full fidelity, which is the one gap the golden path names honestly.
And logs are long enough that a contributor who sees a red build often cannot
find the reason without help, which is why each gate should be its own clearly
named step.

**For documentation work, Actions is where policy becomes enforcement.** A style
guide, a link policy or a rule that every code sample runs is a request until a
workflow fails a pull request that breaks it. The craft is making those failures
fast, legible and runnable locally, so the pipeline teaches contributors instead
of punishing them.

## How this applies to your role

A [docs-as-code](docs-as-code.md) pipeline is CI/CD builds, [linting](prose-linting.md), link and [code-sample](code-sample-validation.md)
validation, and publishing. In most repositories you will work in, those are
the steps in a GitHub Actions workflow file.

What makes this a real engineering concern rather than configuration is the
gap between CI and the contributor. If the gates live only in the workflow, a
writer cannot run them before pushing, so they push, wait four minutes, read a
log, fix one thing and push again. That loop is why people stop contributing to
documentation, and it is entirely self-inflicted.

## The golden path

Discover drift between CI and the local commands, then remove the possibility
of it. About thirty minutes. There is one thing you cannot do locally, named
honestly at the end.

**Step 1: the shape almost everyone writes first**

````bash
mkdir -p gha-demo/.github/workflows && cd gha-demo

cat > Makefile <<'EOF'
.PHONY: check
check:
	mkdocs build --strict
	python3 gate_style.py
EOF

cat > .github/workflows/docs.yml <<'EOF'
name: docs
on: [push, pull_request]
jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - run: mkdocs build --strict
      - run: python3 gate_style.py
      - run: python3 gate_links.py
EOF
````

Two definitions of "the checks": the Makefile and the workflow. Look closely
and they already disagree.

**Step 2: detect the drift**

```python
# drift.py
import re
from pathlib import Path

import yaml

workflow = yaml.safe_load(Path(".github/workflows/docs.yml").read_text())
ci = [s["run"].strip() for job in workflow["jobs"].values()
      for s in job["steps"] if "run" in s]

body = re.search(r"^check:\n((?:\t.*\n)+)", Path("Makefile").read_text(), re.M)
local = [line.strip() for line in body.group(1).splitlines() if line.strip()]

only_ci = [c for c in ci if c not in local]
only_local = [c for c in local if c not in ci]
for c in only_ci:
    print(f"DRIFT  CI runs but `make check` does not: {c}")
for c in only_local:
    print(f"DRIFT  `make check` runs but CI does not: {c}")
n = len(only_ci) + len(only_local)
print(f"{'FAIL' if n else 'ok'}: {len(ci)} CI command(s), {len(local)} local, {n} drifted")
raise SystemExit(1 if n else 0)
```

```bash
python3 drift.py
```

```
DRIFT  CI runs but `make check` does not: python3 gate_links.py
FAIL: 3 CI command(s), 2 local, 1 drifted
```

A contributor runs `make check`, gets a green light, pushes, and CI fails on a
gate they had no way to run. That is the drift, and it is the normal state of
most documentation repositories.

**Step 3: watch the detector get it wrong**

Add the realistic parts to CI, the ones a contributor does not need because
their environment already exists:

````bash
cat > .github/workflows/docs.yml <<'EOF'
name: docs
on: [push, pull_request]
jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
          cache: pip
      - run: pip install -e ".[dev,docs]"
      - run: mkdocs build --strict
      - run: python3 gate_style.py
      - run: python3 gate_links.py
EOF

python3 drift.py
````

```
DRIFT  CI runs but `make check` does not: pip install -e ".[dev,docs]"
DRIFT  CI runs but `make check` does not: python3 gate_links.py
FAIL: 4 CI command(s), 2 local, 2 drifted
```

One of those is a false positive. `pip install` belongs only in CI, and the detector has no way
to tell a setup step from a gate. You could teach it a list of exceptions, and
then the exception list becomes the third definition that drifts.

**Step 4: remove the class instead of detecting it**

```bash
cat > .github/workflows/docs.yml <<'EOF'
name: docs
on: [push, pull_request]
jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
          cache: pip
      - run: pip install -e ".[dev,docs]"

      # One definition of "the gates". A contributor runs exactly this.
      - name: Documentation gates
        run: make -k check
EOF
```

Now there is nothing to compare, because there is one definition. The workflow
does environment setup; the Makefile owns what a gate is.

**Step 5: the trap in step 4, which this guide walked into**

[Documentation CI](documentation-ci.md) argues that gates must be independent
so one failure does not hide another. A Makefile recipe with three command
lines short-circuits exactly like `&&`:

```bash
make check
```

```
Aborted with 1 warnings in strict mode!
make: *** [Makefile:3: check] Error 1
```

One failure reported, two gates never run. And `make -k` does **not** fix it,
because `-k` keeps going across *targets*, not across lines inside one recipe.
The fix is one target per gate:

```bash
cat > Makefile <<'EOF'
.PHONY: check gate-build gate-style gate-links

check: gate-build gate-style gate-links

gate-build:
	mkdocs build --strict

gate-style:
	python3 gate_style.py

gate-links:
	python3 gate_links.py
EOF

make -k check
```

```
Aborted with 1 warnings in strict mode!
make: *** [Makefile:6: gate-build] Error 1
STYLE: 1 hedge(s) ['docs/index.md:3']
make: *** [Makefile:9: gate-style] Error 1
LINKS: pretend one is dead
make: *** [Makefile:12: gate-links] Error 1
```

All three gates reported, overall exit non-zero. One entry point *and*
independent failures, which is what both pages were actually asking for.

**What you cannot do locally, stated plainly.** You cannot execute a GitHub
Actions workflow on your laptop. `act` runs an approximation in Docker and is
useful, but it is not the same runner, the same cache, or the same permissions.
What the structure above buys you is that the *gates* are fully runnable
locally and the workflow is thin enough to review by reading. That is the
achievable goal, not local Actions fidelity.

**What you built.** A workflow whose gates cannot disagree with the command a
contributor runs, and which reports every independent failure in one pass
rather than one per round trip.

## Reference

### The jobs a docs repository usually wants

| Job | Triggers on | Why separate |
|---|---|---|
| `quality` | Every push and pull request | Fast, under two minutes, blocks merge |
| `samples` | Every pull request | Executes code, minutes not seconds |
| `coldstart` | Pull request, or nightly | Builds a fresh environment; too slow to gate typos |
| `publish` | Push to the default branch only | Needs write permissions the others must not have |
| `external-links` | Schedule | Non-deterministic, opens an issue instead of failing |

### Things that bite

| Symptom | Cause | Fix |
|---|---|---|
| Gate passes locally, fails in CI | Drift between two definitions | One entry point, as above |
| Only the first failure is reported | `&&` or a multi-line recipe | One target per gate, `make -k` |
| Builds take minutes on a typo fix | No dependency caching | `cache: pip` on `setup-python` |
| Publish job can write to the repo on a fork PR | `pull_request_target`, or broad permissions | Least-privilege `permissions:`, publish only on the default branch |
| Generated pages committed stale | Generation not checked in CI | A `--check` mode that fails instead of rewriting |

### Permissions worth setting explicitly

```yaml
permissions:
  contents: read

jobs:
  publish:
    permissions:
      contents: read
      pages: write
      id-token: write
```

Read-only at the top, elevated only in the job that publishes. A workflow with
no `permissions:` block inherits whatever the repository default is, which on
older repositories is write access for every job.

## Building it for real

The golden path removes drift between the workflow and the local commands in one
small repository with one job. A real documentation pipeline has several jobs,
contributors from forks, secrets for publishing, third-party actions, a bill,
and a team that has to keep it working. These are the questions a team running
docs CI on GitHub Actions has to answer, with the answer this guide would give.

**Third-party actions: how do you trust what you run?** Use as few as possible,
prefer actions published by GitHub or by the tool's own maintainers, and lock
the rest. On a plan where workflow dependency lockfiles are available, onboard
the workflows with `gh actions-lock` and turn on the staleness check; otherwise
pin every third-party action to a full commit SHA. Let Dependabot propose
updates, and read the diff of an action before merging its update.

**Permissions: what can each job do?** Set `permissions: contents: read` at the
top of every workflow and elevate only in the publish job, exactly as the
reference above shows. Never check out and build pull request code under
`pull_request_target`. If a fork pull request needs a privileged step, such as
posting a preview link, split it into a separate `workflow_run` workflow that
never executes the contributor's code.

**Forks and secrets: how do outside contributors get previews?** Build their
pull requests without secrets, upload the built site as an artifact, and let a
privileged follow-up workflow deploy that artifact to the preview host. The
privileged workflow treats the artifact as untrusted data. This keeps [preview
deployments](preview-deployments.md) for everyone without giving fork code your
deploy token.

**Required checks: which jobs block a merge?** The fast quality job and the
sample job, set as required status checks in branch protection or a ruleset. Not
the scheduled external link check, which is non-deterministic and should open an
issue instead. Give required jobs stable names; renaming a job silently drops it
from the required list until someone notices.

**Speed: how fast should the pull request feedback be?** Under five minutes for
the required jobs, and under two for the quality gates. Cache dependencies
through `setup-python` or `setup-node`, use path filters so a docs-only change
skips code jobs, and use `concurrency` with `cancel-in-progress` so a new push
cancels the stale run. Move anything slower to a nightly schedule.

**Failure: what happens when the publish job fails?** The previous site stays
up, which is the point of building before deploying. Alert the owner, not the
whole channel, and never fix a failed publish by deploying from a laptop. Make
the publish job re-runnable and idempotent, and keep the last good artifact so a
rollback is one re-run.

**Cost: who pays for the minutes?** Public repositories rarely need to worry.
For private repositories, watch the usage report monthly, cut matrix builds the
docs do not need, and move heavy jobs such as full cold-start tests to a
schedule. If the bill is still high, self-hosted runners are cheaper per minute
and more expensive in operations; most docs teams should not run their own.

**Ownership: who maintains the workflows?** One named owner, the same person or
team who owns the docs build, with CODEOWNERS on `.github/workflows/`. Workflow
changes get the same review as code, because a workflow edit can grant itself
permissions. Keep the workflow thin enough that a writer can read it and
understand what each job does.

## Explaining it to your team

**Lead with the contributor loop, not the YAML.** "The thing I care about in a
docs pipeline is that a writer can run every gate locally before pushing. If
the gates only exist in the workflow file, people learn the pipeline by failing
it, and that is why documentation contribution dies."

**The follow-up is about speed.** Separate jobs, dependency caching, and the
slow cold-start check out of the fast path. Be specific that you would not make
a writer fixing a typo wait on a fresh virtual environment.

**The tradeoff to name.** A single entry point makes the workflow thin and
reviewable, and it moves complexity into a Makefile or script that CI cannot
see into. If that script is badly structured, you lose per-gate reporting in
the Actions UI, where each step is normally its own green or red line. The
honest compromise is a target per gate called from a small number of steps, so
you keep both the single definition and legible output.

**One sharper point.** Most documentation workflows have a job that can write
to the repository and no `permissions:` block, so every step in it inherits
write access including the ones that run third-party actions against
contributor input. Read-only by default, elevated in the publish job only, is
free to implement and the kind of detail a security team will thank you for.

## Putting it into practice

**The work product.** A workflow where the gate step calls the same command a
contributor runs, with caching, least-privilege permissions, and the slow check
in its own job.

**Three things to do, in order:**

1. Run the golden path. The valuable part is step 5, where a reasonable
   structure turns out to hide failures.
2. Open your own docs workflow and count the definitions of "the checks". If
   the answer is two, you have the drift.
3. Add `permissions: contents: read` at the top of a workflow you own and see
   what breaks. Whatever breaks is a job that was quietly holding write access.

**How to tell it is working.** Anybody can paste a
workflow. What a reviewer notices is a repository where `make check` and CI
cannot disagree, because that is a structural decision rather than a copied
file.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Understanding GitHub
  Actions](https://docs.github.com/en/actions/get-started/understand-github-actions),
  GitHub Docs. The official introduction to workflows, events, jobs, actions and
  runners. Read it once so the vocabulary in every other page is familiar.
- [Secure use
  reference](https://docs.github.com/en/actions/reference/security/secure-use),
  GitHub Docs. GitHub's own guidance on token permissions,
  `pull_request_target`, script injection, pinning and Dependabot for actions.
  The most important page here for anyone who owns a publish job.
- [Workflow dependency
  lockfiles](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles),
  GitHub Docs. What the `actions.lock` file covers and what it does not, and how
  it relates to SHA pinning.
- [GitHub Actions workflow lockfiles are generally
  available](https://github.blog/changelog/2026-10-28-github-actions-workflow-lockfiles-are-generally-available),
  GitHub Changelog, October 2026. Which plans have lockfiles, how Dependabot
  keeps them current, and the reminder that locking a dependency does not make
  it safe.
- [Using custom workflows with GitHub
  Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages),
  GitHub Docs. The configure, upload and deploy actions for publishing a
  generated site, and the permissions the deploy job needs.
- [Supply Chain Compromise of Third-Party GitHub Action,
  CVE-2025-30066](https://cisa.gov/news-events/alerts/2025/03/18/supply-chain-compromise-third-party-github-action-cve-2025-30066),
  CISA, 2025. The official alert on the `tj-actions/changed-files` compromise, a
  concrete case for treating actions as dependencies.

## Related

- [Documentation CI](documentation-ci.md), which gates to run and what to block on
- [Preview deployments and publishing](preview-deployments.md), the job that ships the site
- [Cold-start testing](coldstart-testing.md), the slow job worth isolating
- [Reproducible environments](reproducible-environments.md), what the runner has to recreate
