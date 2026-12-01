---
title: Cold-start testing
summary: Following the quickstart literally, from an empty environment, so the reader is not the first to try it.
description: Following the quickstart literally, from an empty environment, so the reader is not the first to try it.
diataxis: how-to
audience: developer
concept: coldstart-testing
tags: [qa, core]
---

# Cold-start testing

*Following the quickstart literally, from an empty environment, so the reader is not the first to try it.*

`core` · difficulty 3 · 5h

> Testing quickstarts from a clean environment, the way a new developer meets them.

**Prerequisites:** [Code-sample validation](code-sample-validation.md), [Reproducible environments](reproducible-environments.md)

**Leads to:** [Ephemeral lab environments](ephemeral-environments.md)

## What it is

Running the [quickstart](quickstarts.md) from an environment that has nothing: a fresh virtual
environment, a clean container, no caches, no credentials the instructions did
not mention. The test is not whether the commands work. It is whether the
*document* is complete.

Teams that ask for it by name are usually teams that have been burned by its
absence.

## Overview

Every set of instructions is written by someone whose environment already
satisfies them. The author has the tools installed, the credentials loaded and
the repository cloned, so every step they forgot to write down is invisible to
them. A cold-start test removes that advantage. It builds an environment with
nothing in it, follows the document literally, and reports whether the document,
and not the author's machine, was enough to reach the promised result.

**The idea is borrowed from software builds.** Build engineering learned long
ago that a build which only works on one developer's machine is not a build, and
the fix was to build from a clean checkout on a fresh machine. Hosted CI made
that cheap: GitHub's documentation, for example, describes each hosted runner as
a new virtual machine. Cold-start testing applies the same rule to prose. The
thing under test is the [quickstart](quickstarts.md), and the question is
whether it is complete, not whether the commands happen to work somewhere.

**The design has three parts: a clean environment, the document's own commands,
and an assertion.** The environment can be a fresh virtual environment, a fresh
container or a fresh machine, and the reference table below matches each to the
defects it can see. The commands come from the page itself, extracted in order
and run as one shell, so the test cannot drift away from the text the way a
separately maintained script would. The assertion checks the output the reader
is told to expect, because a run that exits zero has only proved the weakest of
a quickstart's claims.

**Isolation is the whole point, which is why the rule is to fix the document,
never the environment.** Python's own documentation describes a virtual
environment as isolated from the base installation by default, with an option to
give it access to the system's packages. Turning that option on to make a
failing test pass converts the only check that can see a missing dependency into
one that cannot. The same is true of a warm container cache or a pre-loaded
credential. [Reproducible environments](reproducible-environments.md) covers how
to build the empty starting state deliberately.

**Cold-start testing sits beside the other documentation checks rather than
replacing them.** [Code-sample validation](code-sample-validation.md) asks
whether examples run and return the right thing, usually in a warm environment
where they run fast. A [doc test harness](doc-test-harness.md) organizes that
across languages. [Link checking](link-checking.md) asks whether references
resolve. Only the cold start asks about omissions, and omissions are what make a
quickstart fail for a stranger. Tools in the docs-as-tests family, such as Doc
Detective, extend the same idea to API calls and browser steps.

**The usual alternative is a person.** Asking a new hire or a colleague on
another team to follow the quickstart does find gaps, and it finds things a
script cannot, such as a step that is technically present but impossible to
understand. It does not repeat. The person's machine is clean once; after that
it is as contaminated as the author's. A cold-start test is the repeatable half
of that review, and [time to first success](time-to-first-success.md)
measurements are the half that watches real readers.

**The limits are cost and reach.** A fresh environment is slow, because every
run pays the install cost a reader pays, so the test lives in its own CI job
rather than among the fast gates. It can only follow steps a machine can follow:
a sign-up form, an email confirmation or a click in a vendor console needs
either a test account and automation or an honest gap in coverage. And it tests
the environment you built, which may not be the one your readers have.

For documentation work, the reason it matters is simple. The quickstart is the
page most likely to be wrong in a way its author cannot see, and the cold start
is the only check designed around that blind spot. When it fails, it almost
always points at a sentence to write, not a bug to file.

## How this applies to your role

This matters because a quickstart is the only page whose author is structurally incapable of
testing it. The author has the SDK installed, the token exported, the
repository cloned, a Python with the right version, and three dependencies they
installed last March for something else. They run their own quickstart, it
works, and they ship it.

Then a developer who has none of that follows it and hits `ModuleNotFoundError`
on step two. That developer is now evaluating your product on the basis of a
document that was never true for anyone but its author.

The goal is usually stated as "first success in minutes with zero help."
Cold-start testing is the only mechanism that measures whether that claim
holds, and it is why setup, samples and docs have to be treated as [one product](docs-as-product.md). A quickstart is not prose
with code in it. It is an executable artifact that happens to be readable.

## The golden path

Watch a quickstart that passes on your machine fail from a clean environment.
About thirty-five minutes.

**Step 1: a quickstart with a hidden assumption**

````bash
mkdir -p cold-demo/docs && cd cold-demo
cat > docs/quickstart.md <<'MDEOF'
# Quickstart

Install it:

```bash
pip install cowsay
```

Use it:

```bash
python3 -c "import cowsay, requests; print('ok')"
```
MDEOF
````

The install step mentions one package. The sample imports two.

**Step 2: confirm it passes on this machine**

```bash
python3 -c "import requests; print('system-wide:', requests.__version__)"
```

```
system-wide: 2.34.2
```

`requests` is already here, because something installed it once. An author
testing this quickstart in their normal shell sees it work, and the omission is
invisible to them. It is also invisible to
[sample validation](code-sample-validation.md), which runs in the same ambient
environment.

**Step 3: a harness that starts from nothing**

```bash
cat > coldstart.sh <<'EOF'
#!/usr/bin/env bash
# Follow the quickstart literally, from an empty virtual environment.
set -euo pipefail
export DOCS="$PWD/docs/quickstart.md"   # resolve before leaving the repository
WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT
cd "$WORK"

python3 -m venv .venv
source .venv/bin/activate

# Extract the bash blocks from the quickstart, in order, and run them as one
# shell so that cd and exported variables persist.
python3 - <<'PY' > script.sh
import os
import re
from pathlib import Path
FENCE = re.compile(r"^```(\w+)?\s*$")
out, cur, lang = [], None, None
for line in Path(os.environ["DOCS"]).read_text().splitlines():
    m = FENCE.match(line)
    if m and cur is None:
        cur, lang = [], m.group(1)
    elif m and cur is not None:
        if lang == "bash":
            out.append("\n".join(cur))
        cur = None
    elif cur is not None:
        cur.append(line)
print("\n".join(out))
PY

bash -e script.sh
EOF
chmod +x coldstart.sh
```

The important properties: a temp directory so nothing touches the repository, a
virtual environment with no system packages, and the blocks run in document
order as a single shell.

**Step 4: run it**

```bash
./coldstart.sh; echo "exit=$?"
```

```
Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import cowsay, requests; print('ok')
ModuleNotFoundError: No module named 'requests'
exit=1
```

The defect the author could not see. The page is incomplete, and only an
environment with nothing in it can say so.

**Step 5: fix the document, not the environment**

```bash
sed -i 's|pip install cowsay|pip install cowsay requests|' docs/quickstart.md
./coldstart.sh; echo "exit=$?"
```

```
Successfully installed certifi-2026.10.23 charset_normalizer-3.5.2 cowsay-6.1 idna-3.20 requests-2.34.2 urllib3-2.8.0
ok
exit=0
```

Note the direction of the fix. The temptation when a cold start fails is to
make the harness more permissive, by using `--system-site-packages` or
pre-installing the dependency. That converts the one check capable of finding
this class of defect into a check that cannot. **The environment is the
specification. If the test fails, the document is wrong.**

**Step 6: know what it costs**

```
cold start (venv + install + run):     ~3.9s
sample execution only (no fresh env):  ~0.04s
```

Two orders of magnitude on a toy. On a real project, where the install pulls a
compiled dependency or a container image, it is minutes against milliseconds.
That ratio is why this runs as its own [CI](documentation-ci.md) job rather than alongside the fast
gates.

**What you built.** A check that reads the quickstart as a reader would, with
none of the author's advantages.

## Reference

### What each environment can detect

| Environment | Catches an undeclared dependency | Catches a missing step | Catches a wrong version pin | Speed |
|---|---|---|---|---|
| The author's shell | No | No | No | Instant |
| Fresh virtual environment | Yes, for Python packages | Yes | Yes | Seconds |
| Fresh container | Also system packages, locales, system Python | Yes | Yes | Minutes |
| Fresh container, no network cache | Also a dead package index or yanked release | Yes | Yes | Minutes |

Pick the weakest environment that catches your actual failures. A virtual
environment covers most Python quickstarts; a container is required the moment
your instructions say `apt install`.

### The assumptions a cold start flushes out

| Assumption | How it shows up |
|---|---|
| An undeclared dependency | `ModuleNotFoundError`, as above |
| A pre-existing credential | An auth error on a step the author never authenticated for |
| A cloned repository | `cd myproject` with no preceding `git clone` |
| A specific interpreter version | A syntax error, or a dependency resolving differently |
| A warm cache | A timeout, or a surprising first-run message in the expected output |
| A tool installed years ago | `command not found` |
| An implied working directory | A path that resolves only from the author's home |

### Rules that keep it honest

| Rule | Reason |
|---|---|
| Never relax the environment to pass | The isolation *is* the test |
| Run the document, do not reimplement it | A separate script drifts from the page |
| Blocks run in document order, as one shell | A quickstart is a sequence; `cd` must persist |
| Assert the final output, not just exit codes | "First success" means the reader saw the right thing |
| Pin nothing the document does not pin | If the quickstart is unpinned, test it unpinned and accept the flakiness as information |
| Its own CI job | Minutes, not seconds; do not gate typo fixes on it |

That fifth rule is contentious and worth holding. An unpinned quickstart that
breaks because a dependency released a major version has told you something
true about what a reader will experience today. Pinning the test environment
hides that until a reader reports it.

### Where it sits among the other checks

| Check | Question |
|---|---|
| [Link checking](link-checking.md) | Do the cross-references resolve? |
| [Sample validation](code-sample-validation.md) | Do the examples still run and return the right thing? |
| [Doc test harness](doc-test-harness.md) | Can we run samples in several languages with attribution? |
| Cold-start testing | Is the document *complete*? |

Only the last one is about omissions, and omissions are what make a quickstart
fail for a stranger.

## Building it for real

The golden path tests one quickstart in one Python virtual environment, with no
credentials, no network trouble and nobody else's pipeline to share. A real
cold-start suite covers several pages, platforms and products, needs secrets,
and has to stay trusted when it fails. These are the questions a team running
one has to answer, with the answer this guide would give.

**Environment choice: virtual environment, container or full VM?** Use the
weakest environment that catches the failures you actually have, as the
reference table says, and step up the moment the page touches the system. A
quickstart that says `apt install`, `brew install` or anything about drivers
needs a container or a fresh VM, and a page aimed at Windows readers needs a
Windows runner. Record the image and version in the job so a failure can be
reproduced.

**Network and caches: should the test use a package mirror?** Use the public
indexes the reader uses, with no shared cache, in the nightly run. A mirror or
cache hides a yanked release or a dead index, which are real reader failures. If
the public network makes the job flaky, add a retry on the install step rather
than a cache, and track how often the retry fires.

**Secrets: how does a cold start authenticate?** Through a dedicated test
account with the least privilege the quickstart needs, injected as a CI secret
into the same environment variable the page tells the reader to set. If the page
tells the reader to create a token in a web console, the test cannot follow that
step; document the gap in the job and keep the remaining steps honest. Never
pre-load a credential the page does not mention.

**Steps a machine cannot follow: what about sign-ups and UI clicks?** Automate
what you can with browser automation or a tool such as Doc Detective, and mark
the rest as untested in the job's output. A suite that silently skips steps
reports a confidence it has not earned. Where the gap is large, a scheduled
manual run by someone with a clean machine is the fallback, and its date belongs
in the report.

**Flakiness: what do you do when it fails for no visible reason?** Rerun once
automatically, then treat a second failure as real. Keep the logs and the exact
package versions from every run, because the difference between yesterday's
green and today's red is usually a dependency release. Never mark the job as
allowed to fail; a cold-start test that nobody trusts is worse than none.

**Scale: how many pages get a cold-start test?** Every page that claims to start
from nothing: quickstarts, installation pages and the first page of each
[learning path](learning-paths.md). Pages that assume an existing setup are
covered by [code-sample validation](code-sample-validation.md) in a warm
environment instead. Run cold starts in parallel jobs, one per page and
platform, so one slow page does not hold up the others.

**Ownership and alerts: who gets paged?** The owner of the page under test, with
the product team copied when the failure is in the product rather than the text.
Post failures where the team already works, with the failing step and its output
in the message. A failure on a release candidate should block the release,
because the alternative is that the first reader finds it.

**Cost: how do you keep a slow job affordable?** Run it on changes to the pages
and their dependencies, nightly, and on release candidates, not on every commit
to the repository. Measure the run time per page and publish it, as the golden
path suggests, because the number is also the reader's [time to first
success](time-to-first-success.md) floor.

**Learner environments: does this apply to labs and workshops?** Yes, and the
stakes are higher, because a broken lab fails a whole room at once. Run the
lab's setup from its own clean image before every delivery, using the same
pattern; [ephemeral environments](ephemeral-environments.md) covers building
those images.

## Explaining it to your team

**Lead with the author's blind spot.** "A quickstart is the one page its author
cannot test, because their machine already has everything. So it runs from an
empty virtual environment in CI, following the document's own blocks in order.
The failures it finds are always omissions: an undeclared dependency, a missing
clone, a token nobody mentioned."

**The follow-up is about cost**, and the answer is that it runs as its own job
on a schedule or per pull request, never in the fast feedback path, because the
ratio is seconds against milliseconds and more like minutes in a container.

**The tradeoff to name.** Cold-start tests are the flakiest check you will
own, because they depend on package indexes and the network, and a flaky
required check trains people to re-run CI until green. The mitigations are a
separate job, a retry on genuine network failure only, and a clear rule about
who investigates a red cold start. Do not pretend it is as deterministic as a
unit test.

**One sharper point.** When a cold
start fails, the fix is in the document, not the harness. Every instinct pushes
the other way, because pre-installing the dependency makes the build green in
one line. That single decision is the difference between a cold-start test and
a cold-start-shaped piece of theater.

## Putting it into practice

**The work product.** A script that creates a clean environment, extracts the
quickstart's own commands, runs them in order, and asserts the final output.

**Three things to do, in order:**

1. Run the golden path. Step 2 and step 4 together are the demonstration: the
   same page, passing and failing, depending only on what the environment
   already had.
2. Write `coldstart.sh` for a project you own and run it once. Whatever it
   finds has been in your quickstart for months. If it passes on the first
   run, check that the environment really was empty: a cold-start script that
   goes green immediately is usually testing the machine it was written on.
3. Time it, and put the number in the README. The cost is the reason it lives
   in its own job, and knowing the number is how you defend that decision.

**How to tell it is working.** `docpack`'s
`scripts/coldstart.sh` builds a fresh virtual environment, installs the way a
reader would, follows the tutorial literally, and asserts the exact output
string the tutorial promises. The exact-output assertion is the part worth
pointing at: without it, the script proves the commands exit zero, not that the
reader reached first success.

## Further reading

Each source was opened and checked on 30 November 2026.

- [venv: Creation of virtual
  environments](https://docs.python.org/3/library/venv.html), Python Software
  Foundation, Python 3 documentation (current version). The isolation rules a
  virtual environment gives you by default, the option that breaks them, and why
  environments should be disposable and recreated.

- [GitHub-hosted
  runners](https://docs.github.com/en/actions/concepts/runners/github-hosted-runners),
  GitHub Docs (no date on the page). What a hosted CI machine starts with, and
  the fact that most hosted runners are new virtual machines, which is what
  makes a cheap cold start possible.

- [Docker build cache](https://docs.docker.com/build/cache/), Docker, 2024. How
  layer caching works and what invalidates it; read it to understand what a warm
  cache can hide from a container-based cold start.

- [Doc Detective documentation](https://docs.doc-detective.com/), Doc Detective
  (no date on the page). A documentation testing framework that follows a
  document's steps, including CLI commands, API calls and UI actions, and
  reports which fail.

- [Overview of testing your
  docs](https://idratherbewriting.com/learnapidoc/testingdocs_overview.html),
  Tom Johnson, I'd Rather Be Writing, 2018. The manual counterpart: why a writer
  should walk through every step in an environment that mirrors the user's.

## Related

- [Reproducible environments](reproducible-environments.md), what the harness has to build
- [Quickstarts](quickstarts.md), the page under test
- [Code-sample validation](code-sample-validation.md), the warm-environment version
- [Time to first success](time-to-first-success.md), the metric this protects
