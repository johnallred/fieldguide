---
title: Writing how-to guides
summary: A how-to guide is a contract with a starting state, and running its steps from that state is how you find out whether it holds.
description: A how-to guide is a contract with a starting state, and running its steps from that state is how you find out whether it holds.
diataxis: explanation
audience: developer
concept: how-to-guides
tags: [ia, supporting]
---

# Writing how-to guides

*A how-to guide is a contract with a starting state, and running its steps from that state is how you find out whether it holds.*

`supporting` · difficulty 2 · 3h

> Writing task pages that take a competent reader from a goal to done without stopping to teach.

**Prerequisites:** [Diátaxis](diataxis.md)

## What it is

A page that gets a reader who already knows what they want from that goal to
done: a title naming the goal, a statement of where the reader must start, and
the steps, with nothing on the page that is not needed to finish. It is one of
the four kinds of documentation in [Diátaxis](diataxis.md), the one for someone
who is working rather than studying.

The test of a how-to guide is whether it works for a reader who arrives in the
starting state it describes, and that test can be run.

## Overview

Most documentation that teams actually write is how-to guides, whether they call
them that or not: install the agent, rotate a key, add a page, drain a queue
before a deploy. They are the pages a working reader lands on from search, reads
in a minute and leaves. Because they are so common, they are also where a
corpus's habits show most clearly, and the common habit is to make a how-to
guide do several jobs at once.

**The defining difference is who owns the goal.** A
[tutorial](tutorial-design.md) is a lesson whose goal belongs to the author,
written for someone who does not yet know enough to have one. A how-to guide
serves a goal the reader brought with them. Daniele Procida's Diátaxis pages put it as serving a reader who already has
basic competence and a specific aim. They draw the consequence: a how-to includes the actions and the judgment needed
to apply them, and leaves out teaching, digression and the completeness of
reference. Everything else follows from that.

**The starting state is the half of the contract writers forget.** Every step
assumes something: a directory exists, a variable is set, a service is running,
the reader has permission. A guide that does not state those assumptions only
works for readers who happen to share them, which usually means the author. The
Good Docs Project's how-to template puts the prerequisites in a "Before you
begin" section for exactly this reason, so that a reader finds a missing
requirement before step one rather than halfway through. Written as checks the
reader can run, the prerequisites also become something a test can set up, which
is what the golden path on this page does.

**The craft at the level of a step is well documented.** Google's developer documentation style guide and the Microsoft Writing Style
Guide agree on most of it. Introduce the procedure with a sentence, give each step one action, start
it with an imperative verb, say where the action happens before saying what it
is, and state the result after the action. Both also say to document one way of
doing a task, the best or most accessible one, rather than every way. These
rules make a guide fast to follow; they do not make it correct.

**Correctness is where how-to guides differ from the other three kinds.** A
reference page can be wrong in a single row, and an explanation can be wrong in
an argument, but a how-to guide is wrong in a way that executes: step three
fails, or worse, succeeds and does damage because step two quietly did nothing.
That makes it the one kind whose quality can be checked mechanically, by running
the steps from the stated starting state in a clean environment. The same idea
appears across this guide as [code sample validation](code-sample-validation.md),
[cold-start testing](coldstart-testing.md) and the [doc test
harness](doc-test-harness.md); applied to a how-to guide, it tests the contract.

**Its limits are the limits of the starting state.** Real readers start from
variations the author did not anticipate: another operating system, an older
version, a half-finished earlier attempt. A guide cannot cover every variation
without becoming a decision tree, and Diátaxis asks that guides be adaptable to
real-world cases while staying usable. The practical answer is to state one
starting state precisely, test against it, and treat the variations readers
actually hit, which [search logs](search-log-analysis.md) and [repeat
questions](repeat-questions.md) reveal, as either new prerequisites or new
guides.

## How this applies to your role

Most of the pages a documentation team maintains are how-to guides. Most of
the tickets about documentation are about them too: a step that no longer works, a
guide that assumes something it never said, a page that answers the question
three screens down after the history of the feature. On a Tuesday, the work this
concept names looks like three recurring jobs.

The first is writing a new guide from an engineer's notes or a
[support thread](support-deflection.md), which means finding the goal the reader
had, the state they were in, and the one route worth documenting, and cutting
everything else to a link. The second is reviewing a guide someone else wrote,
where the fastest useful comment is usually "what does the reader need to have
before step one?" The third is keeping guides working as the product changes,
which is the job that decides whether readers trust the corpus at all.

The third job is the one that rewards treating a how-to guide as testable. A
guide whose starting state is written as checks, and whose steps run in CI from
that state, tells you it broke on the day the product changed it. One that is
only prose tells you through a support ticket weeks later.

## The golden path

Take a how-to guide as most teams write it, check its shape, then run it from
the starting state it should have stated, and fix what breaks. Thirty minutes,
Python 3 and a shell, nothing to install.

**Step 1: write the guide everybody writes**

````bash
mkdir -p howto-demo && cd howto-demo
cat > before.md <<'MDEOF'
# Archiving old logs

The service writes a new log file every day, and because the disk on the build
host is small, old logs eventually fill it. Logs older than a week are rarely
read, so compressing them trades a little convenience for a lot of space.

Alternatively, you could delete old logs outright, or ship them to object
storage, but compressing them locally is the simplest option.

1. Create the archive.

   ```bash
   tar -czf "$ARCHIVE_DIR/logs.tar.gz" $(find logs -name '*.log' -mtime +7)
   ```

2. Remove the originals.

   ```bash
   find logs -name '*.log' -mtime +7 -delete
   ```
MDEOF
````

Read it as its author would and it looks finished. Every sentence is true.

**Step 2: write down the reader's starting state**

The guide never says where the reader starts. Here is what it assumes, written
as a script that creates it: a `logs/` directory with some files from this week
and some older ones.

```bash
cat > fixture.sh <<'EOF'
# The starting state the guide promises: a logs/ directory holding a mix of
# recent files and files more than a week old.
python3 - <<'PY'
import os, pathlib, time
logs = pathlib.Path("logs")
logs.mkdir()
for days in (1, 3, 9, 12, 20):
    path = logs / f"app-{days:02d}d.log"
    path.write_text(f"written {days} days ago\n")
    stamp = time.time() - days * 86400
    os.utime(path, (stamp, stamp))
PY
EOF
```

The file ages are set in Python because `touch` takes dates differently on
Linux and macOS.

**Step 3: write a checker that reads the guide and runs it**

The checker does two things. It looks for the cheap signals that a how-to guide
is doing another page's job, and then it runs every `bash` block in order, in an
empty directory, after the fixture and nothing else, with a minimal `PATH` and
no inherited environment.

```bash
cat > howto_check.py <<'EOF'
"""Check a how-to guide's shape, then run its steps from a known starting state.

Usage: python3 howto_check.py GUIDE.md FIXTURE.sh
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

guide = Path(sys.argv[1]).resolve()
fixture = Path(sys.argv[2]).resolve()
text = guide.read_text()
problems = []

# Shape: the cheap signals that a how-to is doing some other page's job.
title = re.search(r"^# (.+)$", text, re.M).group(1)
if title.split()[0].endswith("ing"):
    problems.append(f"title starts with '{title.split()[0]}': name the goal with a verb")
before_steps = re.split(r"^(?:## |1\. )", text.split("\n", 1)[1], maxsplit=1, flags=re.M)[0]
paragraphs = [p for p in before_steps.split("\n\n") if p.strip()]
if len(paragraphs) > 1:
    problems.append(f"{len(paragraphs)} paragraphs before the first step: move the background out")
if re.search(r"\balternatively\b|\bor you can\b", text, re.I):
    problems.append("offers alternatives: pick one route and link the others")
if "## Before you begin" not in text:
    problems.append("no 'Before you begin': the reader's starting state is unstated")

# Behavior: run every bash block in order, from the starting state, in a fresh directory.
blocks = re.findall(r"```bash\n(.*?)```", text, re.S)
with tempfile.TemporaryDirectory() as work:
    subprocess.run(["bash", str(fixture)], cwd=work, check=True)
    for number, block in enumerate(blocks, 1):
        script = "\n".join(line.strip() for line in block.splitlines())
        run = subprocess.run(["bash", "-euo", "pipefail", "-c", script], cwd=work,
                             capture_output=True, text=True, env={"PATH": "/usr/bin:/bin"})
        for line in run.stdout.splitlines():
            print(f"block {number} | {line}")
        if run.returncode != 0:
            problems.append(f"block {number} failed: {(run.stderr.strip().splitlines() or ['no message'])[-1]}")
            break

for problem in problems:
    print(f"FAIL  {problem}")
print("ok: the guide ran from its starting state" if not problems else f"{len(problems)} problem(s)")
sys.exit(1 if problems else 0)
EOF
```

**Step 4: run it against the guide**

```bash
python3 howto_check.py before.md fixture.sh
```

```text
FAIL  title starts with 'Archiving': name the goal with a verb
FAIL  2 paragraphs before the first step: move the background out
FAIL  offers alternatives: pick one route and link the others
FAIL  no 'Before you begin': the reader's starting state is unstated
FAIL  block 1 failed: bash: line 1: ARCHIVE_DIR: unbound variable
5 problem(s)
```

The first four are shape, and a reviewer would have caught most of them. The
fifth is the one that matters. `$ARCHIVE_DIR` was set in the author's shell
months ago and never written down, so the guide fails on its first command for
every reader who is not the author. Read the second step again with that in
mind: on a machine where `tar` fails for a different reason, a reader who
carries on deletes the logs that were never archived.

**Step 5: rewrite it as a contract**

A goal for a title, one sentence of purpose, a starting state the reader can
check, one route, and a check before the step that cannot be undone.

````bash
cat > after.md <<'MDEOF'
# Archive logs older than a week

Compress every log file more than seven days old into one dated archive, check
the archive, then remove the originals.

## Before you begin

You need a `logs/` directory of `*.log` files and write access to the directory
that holds it. List what will be archived:

```bash
find logs -name '*.log' -mtime +7 | sort > to-archive.txt
cat to-archive.txt
```

If the list is empty, there is nothing to archive and you are done.

## Archive the logs

1. Create the archive in `archive/`:

   ```bash
   mkdir -p archive
   tar -czf "archive/logs-$(date +%Y%m%d).tar.gz" -T to-archive.txt
   ```

2. Check that the archive holds every file on the list before deleting anything:

   ```bash
   held=$(tar -tzf "archive/logs-$(date +%Y%m%d).tar.gz" | wc -l)
   listed=$(wc -l < to-archive.txt)
   test $((held)) -eq $((listed)) && echo "archive holds all $((listed)) files"
   ```

   If the counts differ, stop: the originals are still in place.

3. Remove the originals and the list:

   ```bash
   while IFS= read -r file; do rm "$file"; done < to-archive.txt
   rm to-archive.txt
   ls logs
   ```

   The recent logs are all that remain in `logs/`.
MDEOF
````

**Step 6: run the check again**

```bash
python3 howto_check.py after.md fixture.sh
```

```text
block 1 | logs/app-09d.log
block 1 | logs/app-12d.log
block 1 | logs/app-20d.log
block 3 | archive holds all 3 files
block 4 | app-01d.log
block 4 | app-03d.log
ok: the guide ran from its starting state
```

The three old logs went into the archive, the check confirmed all three were
there before anything was deleted, and the two recent logs are untouched.
`$((held))` is there because `wc -l` pads its count with spaces on macOS.

**What you built.** A how-to guide whose starting state is written down twice,
once as prose the reader can check and once as a fixture a test can create, and
a checker that runs the guide from that state in a clean directory. The first
version failed for every reader but its author; the second has been run, and
will tell you when it stops working.

## Reference

### Anatomy of a how-to guide

| Part | What it holds | Common failure |
|---|---|---|
| Title | The goal, as a verb phrase: "Archive logs older than a week" | A gerund or a noun: "Archiving", "Log management" |
| Opening sentence | What the guide achieves, in one sentence | Two paragraphs of history and motivation |
| Before you begin | The starting state, as things the reader can check | Missing, or "basic familiarity with X" |
| Steps | Numbered, one action each, imperative verb first | Several actions per step; steps with no visible result |
| Results | What the reader sees after a step | Left out, so a silent failure looks like success |
| Next | Where to go once done, often a related guide | A list of every page on the subject |

### Step-level rules the major style guides share

| Rule | Example |
|---|---|
| One action per step | Split "Create the bucket and set its policy" into two steps |
| Imperative verb first | "Run the migration", not "The migration should be run" |
| Location before action | "In `settings.toml`, set `timeout` to `30`" |
| Result after action | "Run `make check`. The output ends with `0 failures`." |
| Mark optional steps | "Optional: Set a display name." |
| Document one route | Link the alternatives rather than presenting them as equals |

### How it differs from its neighbors

| Neighbor | Difference |
|---|---|
| [Tutorial](tutorial-design.md) | The author owns the goal and the reader is learning; a how-to's reader owns the goal and is working |
| [Quickstart](quickstarts.md) | A quickstart is the first how-to a newcomer meets, optimized for a working result, with more hand-holding than a how-to needs |
| [Reference](reference-docs.md) | Reference describes every option; a how-to uses the one the task needs and links the rest |
| [Playbook or runbook](playbooks.md) | A how-to indexed by symptom or incident rather than by goal, usually with decision points |
| [Explanation](explanation-docs.md) | Explanation says why; a how-to links to it instead of including it |

### Signals a guide is doing another page's job

| Signal | Usually means |
|---|---|
| "Alternatively" or "or you can" | Reference leaking in |
| More than one paragraph before the first step | Explanation leaking in |
| "You will learn" | It is a tutorial |
| A table of every flag | Reference leaking in |
| No result stated for a step that changes something | The author never watched it run |

## Building it for real

The golden path tests one guide against one fixture. A real corpus has hundreds
of guides, products that change under them, readers on several platforms and
steps that cannot run in CI. These are the questions a team has to answer.

**Starting state: how precise should "Before you begin" be?** Precise enough to
check. "Familiarity with Kubernetes" cannot be checked; "a cluster you can reach
with `kubectl get nodes`" can, and gives the reader a command that fails fast if
they are in the wrong place. Group the prerequisites by kind (access, software,
data) and, where possible, write each as a command whose output tells the reader
whether they are ready. The same commands become the fixture's assertions.

**Testing: which guides should run in CI?** Every guide whose steps can run in
an ephemeral environment, starting with the ones with the most traffic.
[Documentation CI](documentation-ci.md) runs them on each change, and a nightly
run catches the product changing underneath them. The [doc test
harness](doc-test-harness.md) and [code sample
validation](code-sample-validation.md) pages cover the machinery; for steps that
need cloud resources, [ephemeral environments](ephemeral-environments.md) give
each run a fresh account or namespace.

**Untestable steps: what about the ones that click through a console?** Test
what you can and record the rest. A step that happens in a web console can often
be paired with a CLI or API check of its result, which the test can run. Where
nothing can be checked, put the guide on a review schedule with an owner and a
date, and let [freshness monitoring](freshness-monitoring.md) flag it when the
date passes.

**Variations: what do you do when readers start from different places?** Do not
fork every guide on every variation. Write one guide per starting state that
matters, and choose which ones matter from data: [search
logs](search-log-analysis.md), [repeat questions](repeat-questions.md) and
support tickets show which platforms and versions readers actually hit. Where
only one or two steps differ, tabs or a short "On macOS" note inside the step
are cheaper than a second guide, as long as the test runs both.

**Dangerous steps: how should a guide handle what cannot be undone?** Put a
check immediately before it, as the archive count does in the golden path, and
say in the step what to do if the check fails. Destructive steps also need the
prerequisite of a backup or a dry run stated up front, and a [security
review](security-documentation.md) when they touch credentials or production
data.

**Reuse: what happens when ten guides share the same setup?** Single-source it.
A shared "Before you begin" block for "a configured CLI" kept as one snippet
means ten guides change when the setup changes, and one fixture tests all ten.
[Single-sourcing](single-sourcing.md) covers the mechanics and the cost, which
is that a reader of the source sees an include rather than the text.

**Troubleshooting: where do failures go?** A short "If it fails" section at the
end of the guide for the one or two failures readers actually report, each named
by the message the reader sees. Anything larger becomes its own guide, titled by
the symptom, which is how Diátaxis absorbs troubleshooting without a fifth type.

**Templates and review: how do you keep new guides in shape?** Give writers a
how-to [template](templates-scaffolding.md) with the sections already in place
and the "Before you begin" heading required, and add the shape checks from the
golden path to [custom linters](custom-linters.md). In [review](docs-review.md),
ask the reviewer to follow the guide, not read it.

**Measurement: how do you know a guide works for readers?** Watch the signals
that move when it does not: searches that land on the guide and then search
again, short visits followed by a support ticket, and feedback that names a
step. [Docs analytics](docs-analytics.md) and [time to first
success](time-to-first-success.md) give the numbers; the test tells you it runs,
and only these tell you it helps.

## Explaining it to your team

**How to explain it.** "A how-to guide is for someone who already knows what
they want to do. It names the goal, says what they need before they start, and
gives one route to done. Anything that teaches, compares or explains goes on
another page and gets a link."

**The follow-up you will get is "but people need the context."** Some do, and
they can follow the link. The reader who lands on "Rotate an API key" in the
middle of an incident does not want the history of the key format, and putting
it first makes them scroll past it every time. The context page is still
written; it is just not in the way.

**The tradeoff to name.** Strict how-to guides push work onto the reader in
two places. A reader whose starting state differs from the one stated has to
find their own way to it, and a reader who wants to understand what the steps
did has to follow a link. For a small product with one platform and few readers,
a single page that mixes steps and explanation may serve better than three
well-typed pages, and testing every guide in CI costs real time and
infrastructure that a corpus of ten pages may not justify.

**One sharper point.** A how-to guide is the only kind of documentation that can
be wrong in a way a computer can catch, so it is the kind that should be caught
by a computer. Prose review finds the missing "Before you begin"; it does not
find the environment variable the author set months ago. Running the guide from
its stated starting state finds both, and it keeps finding them after every
release.

## Putting it into practice

**The work product.** A set of how-to guides whose titles name goals, whose
starting states are written as checks, and whose steps run in CI from those
states, with a report that says which guides passed and which have no test yet.

**Three things to do, in order:**

1. **Run the golden path.** Keep `before.md`, `after.md` and the checker output
   side by side. The unbound variable in step 4 is the quickest way to show a
   team why "it works on my machine" is a documentation problem.
2. **Audit your five most visited guides.** For each, write down the starting
   state it assumes but does not state, then follow it in a fresh container or
   virtual machine. Count the guides that fail on a missing prerequisite, and
   fix the guides before fixing anything else.
3. **Put one guide under test.** Write its fixture, run it with a checker like
   the one above in [documentation CI](documentation-ci.md), and schedule a
   nightly run. Then add guides to the run in order of traffic.

**How to tell it is working.** Broken-step reports start arriving from CI
instead of from readers. The guides that do reach support tickets are the ones
with no test, which tells you where to work next, and the "Before you begin"
sections get shorter and more specific as writers learn that every line in them
has to be checkable.

## Further reading

Each source was opened and checked on 7 December 2026.

- [How-to guides](https://diataxis.fr/how-to-guides/), Daniele Procida,
  Diátaxis. The framework's definition: goal-oriented guides for a competent
  reader, with actions and judgment but no teaching, and titles that say exactly
  what the guide shows.
- [How-to template](https://www.thegooddocsproject.dev/template/how-to), The
  Good Docs Project. A template with guidance for each section, including why
  prerequisites go up front, a suggested limit of about eight to ten steps, and
  a list of what to leave out.
- [Procedures](https://developers.google.com/style/procedures), Google
  developer documentation style guide. Step-level rules: an introductory
  sentence, one action per step, location before action, how to mark optional
  steps and sub-steps, and documenting only the best route.
- [Writing step-by-step
  instructions](https://learn.microsoft.com/en-us/style-guide/procedures-instructions/writing-step-by-step-instructions),
  Microsoft Writing Style Guide. The same craft from another large style guide,
  with an accessibility note on menu sequences written with angle brackets.

## Related

- [Diátaxis](diataxis.md), the framework that defines the how-to guide by what it leaves out
- [Designing tutorials](tutorial-design.md), the type a how-to guide is most often confused with
- [Writing reference documentation](reference-docs.md), where the options a guide leaves out belong
- [Doc test harness](doc-test-harness.md), the machinery for running guides in CI
- [Playbooks](playbooks.md), how-to guides organized around incidents rather than goals
