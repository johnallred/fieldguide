---
title: Onboarding contributors
summary: A contributing guide is a how-to guide whose starting state is a fresh clone, and it works when a newcomer who follows it passes CI on the first try.
description: A contributing guide is a how-to guide whose starting state is a fresh clone, and it works when a newcomer who follows it passes CI on the first try.
diataxis: explanation
audience: developer
concept: contributor-onboarding
tags: [gp, supporting]
---

# Onboarding contributors

*A contributing guide is a how-to guide whose starting state is a fresh clone, and it works when a newcomer who follows it passes CI on the first try.*

`supporting` · difficulty 2 · 3h

> Making a docs repository one a newcomer can contribute to on the first try, without asking a maintainer how.

**Prerequisites:** [Docs-as-code](docs-as-code.md), [Git authoring workflows for writers](git-authoring.md)

## What it is

Everything a person new to a documentation repository needs to make a first
accepted change without asking anyone how. That means a contributing guide,
setup that works from a fresh clone, the checks CI runs available locally,
tools that produce valid pages, a list of first tasks and a stated
expectation for review.

The audience is wider than open source volunteers. In a [docs-as-code](docs-as-code.md)
team, the most frequent contributors are often engineers and subject matter
experts in the same company, and they give up just as quickly.

## Overview

A documentation repository has rules: front matter fields, file locations,
naming, a style guide, link conventions and the checks CI enforces. The people
who maintain it know the rules so well they stop seeing them. A newcomer sees
only what is written down, and the usual result is a first pull request that
fails CI with a message they do not understand. Some fix it, many leave, and
the maintainers conclude that outside contributors are more trouble than they
are worth.

**The contributing guide is the center of it, and GitHub puts it in front of
people.** GitHub's documentation describes a `CONTRIBUTING` file kept in the
repository root, the `docs` folder or the `.github` folder. Contributors see a
link to it when they open an issue or a pull request. It also appears as a tab
beside the README and in the repository sidebar. That placement means the file
is read at the moment someone is about to contribute, which is the moment it
has to be right.

**What the guide should cover is well mapped.** The Good Docs Project's template
for a contributing guide runs from a welcome and the ways to contribute, through
ground rules, prerequisites and environment setup, to troubleshooting, the
style guide and the workflow for issues, branches and pull requests. The Open
Source Guides add the community side. Explain plainly how to get started, label
simple issues for newcomers, and acknowledge new issues and pull requests
quickly. They cite a Mozilla study in which contributors whose code was
reviewed within 48 hours were more likely to return.

**The most common failure is the hidden contract.** CI enforces rules the guide
never states. The scaffold that writes a valid page exists, but the guide does
not mention it. The command that runs the checks locally is in a Makefile
nobody points to. Each of these is invisible to maintainers and fatal to a
newcomer. The golden path on this page finds them the only reliable way: by
following the guide from a fresh clone and running what CI runs.

**A contributing guide is a how-to guide, and can be tested like one.** Its
starting state is a fresh clone with the stated prerequisites. Its goal is a
change that passes review. That makes the same approach as [testing how-to
guides](how-to-guides.md) apply, with one addition: the test must end by
running CI's own checks on the result, because passing CI is the outcome the
newcomer cares about.

**Its limits are human.** A guide that passes the test can still fail people:
review that takes three weeks, comments that read as rejection, or a first task
that turns out to need knowledge nobody wrote down. Those are fixed by
maintainers' habits, not by documents. The guide can state the habits, such as
a review time, and the project can measure whether it keeps them.

## How this applies to your role

Whoever maintains a documentation repository is running an onboarding program,
whether they planned one or not. On a Tuesday it looks like an engineer's first
pull request failing a front matter check with no idea why. It looks like a
subject matter expert who emails a Word document because the repository looked
too hard. Or it is a community contributor's pull request that has waited two
weeks for review.

The work is to make the repository explain itself. That means writing down
the rules CI enforces, giving contributors the tools maintainers use, and
keeping a list of tasks someone new can finish in an afternoon. It also means
deciding who answers new contributors and how quickly. The return is that
documentation stops depending on the people who can already contribute, which
is the point of [docs-as-code](docs-as-code.md) in the first place.

## The golden path

Build a small documentation repository, follow its contributing guide the way
a newcomer would, from a fresh clone, and run what CI runs on the result. Then
rewrite the guide until the newcomer passes. Thirty minutes, Git and Python 3,
nothing to install.

**Step 1: the project**

A repository with a few pages, the check CI runs on every pull request, and a
scaffold that writes a valid page. The scaffold already exists; whether anyone
can find it is the question.

````bash
mkdir -p contrib-demo && cd contrib-demo
cat > make_repo.sh <<'EOF'
# The project a newcomer will contribute to: pages, the check CI runs, and a
# scaffold that writes a valid page. Nothing outside the standard library.
mkdir -p upstream/docs && cd upstream
cat > check.py <<'PY'
"""What CI runs on every pull request: each page needs a title and a summary."""
import re, sys
from pathlib import Path
failures = []
for page in sorted(Path("docs").glob("*.md")):
    head = re.match(r"---\n(.*?)\n---\n", page.read_text(), re.S)
    fields = dict(line.split(": ", 1) for line in head.group(1).splitlines()) if head else {}
    for field in ("title", "summary"):
        if not fields.get(field):
            failures.append(f"{page}: missing {field} in front matter")
print("\n".join(failures) or "check passed")
sys.exit(1 if failures else 0)
PY
cat > new_page.py <<'PY'
"""Write a page with valid front matter: python3 new_page.py TITLE SUMMARY"""
import re, sys
from pathlib import Path
title, summary = sys.argv[1], sys.argv[2]
path = Path("docs") / (re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-") + ".md")
path.write_text(f"---\ntitle: {title}\nsummary: {summary}\n---\n\n# {title}\n")
print(f"wrote {path}")
PY
printf -- '---\ntitle: Home\nsummary: Where to start.\n---\n\n# Home\n' > docs/index.md
git init -q && git add . && git -c user.name=demo -c user.email=demo@example.com commit -qm "Start"
EOF
bash make_repo.sh
git -C upstream log --oneline | wc -l
````

The last command prints `1`: one commit in the project's history.

**Step 2: the contributing guide most repositories have**

````bash
cat > CONTRIBUTING-before.md <<'MDEOF'
# Contributing

Thanks for helping! Fork the repository, make your change and open a pull
request. Please follow our conventions and make sure CI passes.

To add a page, create a Markdown file in `docs/`:

```bash
printf '# Rotate an API key\n\nSteps go here.\n' > docs/rotate-an-api-key.md
```
MDEOF
````

"Follow our conventions" and "make sure CI passes" are both instructions a
newcomer cannot carry out, because the guide says neither what the conventions
are nor how to run CI.

**Step 3: a check that follows the guide as a newcomer would**

It clones the project into an empty directory, runs the guide's `bash` blocks
in order, and then runs the check CI runs on whatever the guide produced. It
also looks for three things a newcomer needs to be told: how to run the
checks, when to expect review and where to find a first task.

```bash
cat > contrib_check.py <<'EOF'
"""Follow a contributing guide from a fresh clone, then run what CI runs.

Usage: python3 contrib_check.py CONTRIBUTING.md path/to/upstream
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

guide = Path(sys.argv[1]).read_text()
upstream = Path(sys.argv[2]).resolve()
problems = []

for topic, pattern in [
    ("how to run the checks CI runs", r"check\.py"),
    ("when to expect a review", r"review"),
    ("where to find a first task", r"good first issue"),
]:
    if not re.search(pattern, guide, re.I):
        problems.append(f"does not say {topic}")

with tempfile.TemporaryDirectory() as work:
    clone = Path(work) / "clone"
    subprocess.run(["git", "clone", "-q", str(upstream), str(clone)], check=True)
    for number, block in enumerate(re.findall(r"```bash\n(.*?)```", guide, re.S), 1):
        run = subprocess.run(["bash", "-eu", "-c", block], cwd=clone, capture_output=True, text=True)
        for line in run.stdout.splitlines():
            print(f"block {number} | {line}")
        if run.returncode:
            problems.append(f"block {number} failed: {run.stderr.strip()}")
            break
    ci = subprocess.run([sys.executable, "check.py"], cwd=clone, capture_output=True, text=True)
    changed = subprocess.run(["git", "status", "--porcelain"], cwd=clone, capture_output=True, text=True)
    for line in changed.stdout.splitlines() or ["nothing"]:
        print(f"changed  | {line}")
    for line in ci.stdout.splitlines():
        print(f"CI       | {line}")
    if ci.returncode:
        problems.append("the contribution the guide produces fails CI")

for problem in problems:
    print(f"FAIL  {problem}")
print("ok: a newcomer following the guide passes CI" if not problems else f"{len(problems)} problem(s)")
sys.exit(1 if problems else 0)
EOF
python3 contrib_check.py CONTRIBUTING-before.md upstream
```

```text
changed  | ?? docs/rotate-an-api-key.md
CI       | docs/rotate-an-api-key.md: missing title in front matter
CI       | docs/rotate-an-api-key.md: missing summary in front matter
FAIL  does not say how to run the checks CI runs
FAIL  does not say when to expect a review
FAIL  does not say where to find a first task
FAIL  the contribution the guide produces fails CI
4 problem(s)
```

The newcomer did exactly what the guide said, and CI rejected it for a rule
the guide never mentions. Meanwhile `new_page.py`, which writes the front
matter CI wants, has been in the repository the whole time.

**Step 4: rewrite the guide around the first contribution**

State the prerequisites, point at the scaffold, give the exact command CI runs
and what success looks like, and say what happens after the pull request.

````bash
cat > CONTRIBUTING.md <<'MDEOF'
# Contributing

Thank you for helping. The most useful first contribution is a page that
answers a question someone has asked; issues labeled `good first issue` are a
list of those.

## Before you begin

You need Git and Python 3.8 or newer. Nothing else is installed. Check:

```bash
python3 --version
```

## Add a page

1. Write the page with the scaffold, which fills in the front matter CI
   requires (a `title` and a one-sentence `summary`):

   ```bash
   python3 new_page.py "Rotate an API key" "Replace a key without downtime."
   ```

2. Run the same check CI runs on your pull request:

   ```bash
   python3 check.py
   ```

   It prints `check passed`. If it names a page and a field, add that field.

3. Commit, push to your fork and open a pull request.

## What happens next

A maintainer replies within two working days. Review is about accuracy first
and style second; a reviewer will suggest wording rather than ask you to guess.
MDEOF
python3 contrib_check.py CONTRIBUTING.md upstream
````

```text
block 1 | Python 3.10.12
block 2 | wrote docs/rotate-an-api-key.md
block 3 | check passed
changed  | ?? docs/rotate-an-api-key.md
CI       | check passed
ok: a newcomer following the guide passes CI
```

The first line shows whichever Python 3 your machine has. The contribution is
the same one-page change as before. This time it passes the check that CI will
run, before the newcomer has pushed anything.

**What you built.** A contributing guide tested the way a newcomer uses it:
from a fresh clone, with only the commands it gives, ending in the check CI
runs. The first guide failed on a rule it never stated, while the tool that
would have satisfied the rule sat unmentioned in the repository. Run the check
in CI whenever `CONTRIBUTING.md`, the scaffold or the checks change, and the
guide cannot drift from the rules it describes.

## Reference

### What contributor onboarding includes

| Part | Holds | Common failure |
|---|---|---|
| Contributing guide | Ways to contribute, setup, the first-change workflow, review expectations | "Follow our conventions" with no conventions |
| Setup | Prerequisites as checkable commands, from a fresh clone | Assumes tools the maintainers installed years ago |
| Local checks | One command that runs what CI runs | CI checks nobody can run locally |
| Scaffolds | A command that writes a valid page | Exists but is not mentioned |
| First tasks | Issues labeled `good first issue`, each finishable in an afternoon | The label on issues that need deep knowledge |
| Review | A stated response time and who reviews | Silence for weeks |
| Code of conduct | Expected behavior and how to report problems | Missing, or present and never enforced |

### Kinds of contributor

| Contributor | Needs most | Least tolerant of |
|---|---|---|
| Passer-by fixing a typo | An edit link and a web editor | Any local setup |
| Engineer documenting their feature | The scaffold, the checks, a fast review | Style debates |
| Subject matter expert | A template and a writer to pair with | Git |
| Regular community contributor | Clear standards and a path to reviewing | Inconsistent rules |
| New maintainer | The unwritten decisions, written down | Discovering them by breaking them |

### Signals onboarding needs work

| Signal | Usually means |
|---|---|
| First pull requests fail CI on front matter or file placement | The hidden contract: rules in CI, not in the guide |
| Questions in chat about how to build the site | Setup is not documented, or does not work |
| Pull requests abandoned after review comments | Review is slow or reads as rejection |
| Contributions arrive as attachments or messages | The repository looks too hard for that audience |
| `good first issue` labels on old issues nobody takes | The issues are not actually small |

## Building it for real

The golden path tests one guide against one check. A real repository has
several kinds of contributor, CI checks that need tools, preview builds, legal
requirements and maintainers with limited time. These are the questions to
answer.

**Parity: how do you keep local checks and CI the same?** Make CI call the same
command the guide tells contributors to run, such as `make check` or a script,
so there is one definition. [Documentation CI](documentation-ci.md) covers the
pipeline; the rule here is that no check may exist only in CI. Where a check
needs a tool, pin it and install it in the same command, or provide a
[reproducible environment](reproducible-environments.md) such as a container or
a development environment definition.

**Testing: should the contributing guide run in CI?** Yes, on any change to the
guide, the scaffold, the checks or the dependencies. A check like the one in
the golden path runs in a minute and catches the hidden contract the day it
appears. It is the same idea as [cold-start testing](coldstart-testing.md),
pointed at contributors instead of users.

**Contributors who will not use Git: what do they get?** An "edit this page"
link to the hosting platform's web editor for small fixes, and a template plus
a named writer for anything larger. [Preview
deployments](preview-deployments.md) let them see the rendered page without
building it. [Guided workflows](guided-workflows.md) cover longer routes, such
as adding an integration, step by step.

**First tasks: how do you keep a useful list?** Label issues `good first issue`
only when they can be finished without knowledge the repository does not
contain, and write the issue as a small how-to: what to change, where, and how
to check it. GitHub surfaces issues with that label to people looking for a
place to start, so a stale label costs more than a missing one. Review the
labeled issues monthly.

**Review: who answers newcomers, and how fast?** Name a rotation, state the
response time in the guide, and keep it. A first reply that only acknowledges
the pull request still counts, and the Open Source Guides' point about
returning contributors is the reason. [Docs review](docs-review.md) covers the
review itself. For newcomers, suggest wording rather than describe problems,
and fix small style issues yourself rather than asking for another round.

**Legal: what about licenses and sign-offs?** Decide whether the project needs a
contributor license agreement or a sign-off line on each commit. If it does,
make the check automatic and the instructions part of the guide's first-change
workflow, because a newcomer meeting a legal gate at the end of a finished pull
request is the most expensive way to tell them.

**Internal contributors: what changes inside a company?** The audience shifts
to engineers and [subject matter experts](sme-interviews.md), and the barrier
is time rather than skill. Put the scaffold and the checks in the same commands
they use for code, link the guide from the engineering onboarding checklist,
and measure whether features ship with documentation. [Working with
engineers](working-with-engineers.md) covers the relationship side.

**Measurement: how do you know onboarding works?** Track the time from a
newcomer's first pull request to its merge, the share of first pull requests
that pass CI on the first push, the share abandoned, and how many first-time
contributors return within three months. All four can be computed from the
hosting platform's API, which [API integration](api-integration.md) covers.

## Explaining it to your team

**How to explain it.** "A newcomer only knows what the contributing guide says.
So we test the guide: clone the repository fresh, follow it exactly, and run
what CI runs. If that fails, the guide is wrong, not the contributor."

**The follow-up you will get is "we don't get many outside contributors."**
Then the contributors that matter are inside: engineers documenting features,
experts correcting details, new hires. They meet the same hidden contract, and
when it defeats them they stop contributing and start filing requests for the
docs team to do it instead. A repository that is easy to contribute to moves
work off the docs team.

**The tradeoff to name.** Onboarding costs maintainer time in two places:
keeping the guide, scaffolds and first tasks current, and reviewing newcomers'
work, which takes longer than doing the change yourself. For a small project
with one or two maintainers and no expected contributors, a short guide and a
working local check may be the right investment, and a contributor program
would not be.

**One sharper point.** The check CI runs is the real contributing guide. Every
rule in it is a rule contributors must follow, whether or not the written guide
mentions it. A team that tests the written guide against that check finds the
gap between them, and a team that does not leaves its newcomers to find it,
one failed pull request at a time.

## Putting it into practice

**The work product.** A contributing guide that a test follows from a fresh
clone through to a passing CI check, one local command that runs exactly what
CI runs, a short list of real first tasks, and a stated review time with
someone responsible for keeping it.

**Three things to do, in order:**

1. **Run the golden path.** Keep both guides and both outputs. The two CI
   failures in step 3 are what most first pull requests to a docs repository
   look like.
2. **Follow your own guide from a fresh clone.** Use a new container or a
   colleague's machine, follow your repository's contributing guide exactly,
   make a one-page change and push it to a branch. Write down every point
   where you needed knowledge the guide did not give.
3. **Close the gaps and test the guide.** Fix each gap in the guide or in the
   tooling, add a check like the one above to CI, and label three issues as
   good first issues that a newcomer could finish in an afternoon.

**How to tell it is working.** First pull requests pass CI on their first push
more often than not. Questions about setup stop appearing in chat, the labeled
first issues get taken, and some of the people who take them come back for a
second.

## Further reading

Each source was opened and checked on 7 December 2026.

- [Setting guidelines for repository
  contributors](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/setting-guidelines-for-repository-contributors),
  GitHub Docs. Where a `CONTRIBUTING` file can live, and where GitHub shows it
  to people opening issues and pull requests.
- [Encouraging helpful contributions to your project with
  labels](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/encouraging-helpful-contributions-to-your-project-with-labels),
  GitHub Docs. The `good first issue` label and how GitHub uses it to surface
  approachable issues.
- [Building welcoming
  communities](https://opensource.guide/building-community/), Open Source
  Guides. Explaining how to contribute, labeling issues for newcomers,
  responding quickly, and the Mozilla finding on review times and returning
  contributors.
- [Contributing guide
  template](https://www.thegooddocsproject.dev/template/contributing-guide), The
  Good Docs Project. Section-by-section guidance for a contributing guide, from
  the welcome to the pull request workflow.

## Related

- [Docs-as-code](docs-as-code.md), the workflow that makes contributors possible and onboarding necessary
- [Writing how-to guides](how-to-guides.md), since a contributing guide is one, with a fresh clone as its starting state
- [Cold-start testing](coldstart-testing.md), the same test pointed at users instead of contributors
- [Templates and scaffolding](templates-scaffolding.md), the tools that make a valid first page easy
- [Docs review](docs-review.md), the half of onboarding that happens after the pull request
