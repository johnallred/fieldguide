---
title: Building a doc test harness
summary: "The infrastructure around sample execution: shell state, failure attribution, and a check that cannot be fooled."
description: "The infrastructure around sample execution: shell state, failure attribution, and a check that cannot be fooled."
diataxis: how-to
audience: developer
concept: doc-test-harness
tags: [qa, core]
---

# Building a doc test harness

*The infrastructure around sample execution: shell state, failure attribution, and a check that cannot be fooled.*

`core` · difficulty 3 · 6h

> Building a harness that runs documentation as tests, so broken pages fail the build.

**Prerequisites:** [Code-sample validation](code-sample-validation.md)

## What it is

The infrastructure that turns sample execution from a script into something a
team can rely on. [Code-sample validation](code-sample-validation.md) is the
idea: run the examples. A harness is what you need once the corpus has more
than one language in it, samples that depend on each other, and contributors
who will be reading its failure output at 5pm on a Friday.
It runs as a job in [documentation CI](documentation-ci.md), and because it executes samples with real credentials, how it isolates them is a [security](security-documentation.md) question as well as a reliability one.

Three problems make it real work: shell samples carry state a subprocess does
not inherit, concatenating them destroys failure attribution, and any harness
built on parsing source can be fooled by the source.

## Overview

Running one code sample is easy. Running every sample in a corpus, in the right
order, in the right language, with state carried between the steps a reader
would carry it, and then telling a contributor exactly which line on which page
failed, is an engineering problem. A doc test harness is the answer to that
problem: the infrastructure around [code-sample
validation](code-sample-validation.md) that makes its results trustworthy enough
to block a merge.

**It grows out of a script, usually after the script lies once.** Most teams
start with a loop that extracts fenced blocks and runs them. That works for
self-contained Python snippets and breaks as soon as a page is a sequence: a
quickstart that creates a directory in one block and changes into it in the
next, or sets a variable that a later block uses. The obvious fixes each
introduce a new failure, as the golden path shows. Running one shell per page
restores the state a reader has, and in exchange it loses the ability to say
which block failed until sentinels put it back.

**A harness has a fixed set of responsibilities, whatever language it is written
in.** It decides the unit of state, which is the page, because pages are
sequences and the corpus is not. It dispatches each block to a runner for its
language, and the runner must fail loudly on errors; a bash runner without `set
-e` carries on after a failed command, and even with it, the shell ignores
failures inside conditions and in all but the last command of a pipeline unless
`pipefail` is set. It attributes each failure to a source file and line. It
gives each page a scratch directory so samples cannot touch the repository. And
it owns the skip convention and its budget, because exemptions are how a harness
gets defeated.

**The second half checks what the reader receives.** A harness that parses
Markdown trusts its own model of how Markdown parses, and that model can be
wrong. Under the CommonMark specification, a fence closes on any later fence
line of the same character that is at least as long as the opener, so a backtick
fence inside a sample written with a three-backtick fence ends the block early.
Everything after it renders as prose, and a harness reading source never
notices. Comparing fenced source against the built HTML closes that gap, which
is why the reference section insists on two halves.

**There are alternatives, and each covers part of the job.** Language-native
tools such as Python's [doctests](doctests.md) and Rust's documentation tests
handle samples inside source code very well, and do nothing for a Markdown
quickstart in bash. Libraries such as Sybil parse examples out of Markdown and
reStructuredText, keep state across a document, and run under pytest, which
covers Python pages with little code. [Cold-start testing](coldstart-testing.md)
runs the whole quickstart in a fresh environment, which is the strongest check
and the slowest. A custom harness is worth building when the corpus mixes
languages and shell, and when failure messages have to be good enough for
contributors who did not write the harness.

**Its limits come from running real commands.** A harness executes code from
pull requests, so isolation is a [security](security-documentation.md) problem
as well as a reliability one: no credentials in the environment, a scratch
directory, and preferably a container. That sandbox is hard to reproduce on a
laptop unless it is a script. A harness also only proves the samples work in its
environment, which is not the reader's, and it cannot tell whether a sample
teaches the right thing.

**For a documentation team, the harness is what makes "the docs are tested" a
true sentence.** It turns every procedure in the corpus into a regression test
of the product, and it is the piece of documentation engineering that most
clearly needs engineering skills: process state, parsing, sandboxing and failure
reporting. It runs as a job in [documentation CI](documentation-ci.md) and is
the natural home for [reproducible environments](reproducible-environments.md).

## How this applies to your role

A doc test harness is something you build, not something you configure. The
word is doing work: a harness, not a test. The difference is everything in this page.

A script that executes Python blocks is a weekend. A real harness is not: it
handles bash and Python, keeps per-page state, attributes failures to a source
line, carries a reviewable skip convention with a budget, and verifies its
conclusions against what the reader actually receives. That is a piece of
engineering, and it is what turns documentation correctness into something
your team enforces rather than hopes for.

## The golden path

Build up the shell half, discovering the two traps that make it harder than
Python. About fifty minutes.

**Step 1: a quickstart whose steps depend on each other**

````bash
mkdir -p harness-demo/docs && cd harness-demo
cat > docs/quickstart.md <<'MDEOF'
# Quickstart

```bash
mkdir -p project && cd project
printf 'name = "demo"\n' > config.toml
```

```bash
cat config.toml
```

```
name = "demo"
```
MDEOF
````

**Step 2: isolate each block, the safe-sounding choice**

```python
import subprocess
import tempfile

for start, code in blocks(page, "bash"):
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run(["bash", "-e", "-c", code], cwd=d,
                           capture_output=True, text=True)
        print(f"  block@{start}: exit={r.returncode} err={r.stderr.strip()!r}")
```

```
  block@3: exit=0 err=''
  block@8: exit=1 err='cat: config.toml: No such file or directory'
```

Same failure as the Python case in
[code-sample validation](code-sample-validation.md): a quickstart is a
sequence. Isolation tests a
document nobody wrote.

**Step 3: share the directory, and watch it still fail**

```python
with tempfile.TemporaryDirectory() as d:
    for start, code in blocks(page, "bash"):
        r = subprocess.run(["bash", "-e", "-c", code], cwd=d, ...)
```

```
  block@3: exit=0 err=''
  block@8: exit=1 err='cat: config.toml: No such file or directory'
```

Identical. This is the trap that makes shell harder than Python: block one ran
`cd project`, and `cd` changes the working directory of *that subprocess*.
Block two gets a new subprocess, starting in the shared directory's root, and
the file it wants is one level down.

Sharing a directory is not sharing a shell. Environment variables set by a
block are lost the same way.

**Step 4: one shell per page**

```python
with tempfile.TemporaryDirectory() as d:
    script = "\n".join(code for _start, code in blocks(page, "bash"))
    r = subprocess.run(["bash", "-e", "-c", script], cwd=d,
                       capture_output=True, text=True)
    print(f"  exit={r.returncode} out={r.stdout.strip()!r}")
```

```
  exit=0 out='name = "demo"'
```

Correct. `cd` persists, the file is found, and the output matches what the page
promises.

**Step 5: discover what concatenation cost you**

Add a block that fails:

````bash
cat >> docs/quickstart.md <<'MDEOF'

```bash
cat missing-file.toml
```
MDEOF
````

```
  exit=1  stderr='cat: missing-file.toml: No such file or directory'
  -> no line number, no block identity
```

The harness knows the page is broken and cannot say where. On a 200-line
quickstart with nine shell blocks, that report sends the reader to read the
whole page. Concatenation bought shared state and sold failure attribution.

**Step 6: buy it back with sentinels**

```python
parts = []
for start, code in blocks(page, "bash"):
    parts.append(f'echo "__BLOCK__ {page}:{start}" >&2')
    parts.append(code)

r = subprocess.run(["bash", "-e", "-c", "\n".join(parts)], cwd=d,
                   capture_output=True, text=True)

last = None
for line in r.stderr.splitlines():
    if line.startswith("__BLOCK__"):
        last = line.split(None, 1)[1]
real = [l for l in r.stderr.splitlines() if not l.startswith("__BLOCK__")]
print(f"  exit={r.returncode}  failing block={last}")
print(f"  error={real[-1] if real else ''}")
```

```
  exit=1  failing block=docs/quickstart.md:16
  error=cat: missing-file.toml: No such file or directory
```

A source line and the real error. Because `bash -e` stops at the first failure,
the last sentinel seen is the block that broke, which is all the bookkeeping
this needs.

**What you built.** Shared shell state and per-block attribution at the same
time, which were in tension and did not have to be.

## Reference

### The decisions a harness has to make, per language

| Decision | Python | Bash |
|---|---|---|
| State sharing | One `globals()` dict per page | One shell process per page |
| What `cd` does | Not applicable | Persists only inside one process |
| Isolation boundary | Per page | Per page, in a temp directory |
| Failure attribution | Free, via `compile(code, filename)` | Needs sentinels |
| Stopping on first error | Natural, exceptions propagate | Needs `-e` |
| Capturing output | `redirect_stdout` | `capture_output` |

### What belongs in a harness that does not belong in a script

| Feature | Why it earns its place |
|---|---|
| Per-page state, per-corpus isolation | Pages are sequences; the corpus is not |
| Source-line attribution | A failure you cannot locate is a chore, not a fix |
| A skip marker carrying a reason | Reviewable in a diff |
| A skip budget | The escape hatch is the threat; see below |
| Expected-output fences | Catches changed values, which is most rot |
| Language dispatch | A corpus is never one language |
| A scratch directory per page | Samples that write files must not touch the repo |
| A verification half (below) | Because the parsing half can be fooled |

### The escape hatches are the attack surface

Every harness needs a way to exempt a sample, and every exemption is a way to
make a red build green without fixing anything. In `docpack`, the convention is
`# docpack: skip`, the reason is required, and a test asserts the skip ratio
stays under 25 percent.

The honest limitation, measured in
[code-sample validation](code-sample-validation.md), is that a ratio budget is
meaningless on a small corpus: with three blocks the ratio can only be 0, 33,
67 or 100 percent, so one legitimate skip trips a 25 percent cap. Budgets start meaning
something in the low hundreds of blocks. Before that, require the reason and
read it in review.

**Do not widen a budget to get a green build.** The budget is load-bearing, and
relaxing it is the one change that converts the whole harness into decoration.

### Two halves, because the first half can be fooled

The most important structural idea in a harness is that a check which reasons
about *source* can be defeated by the source, so it needs a partner that
compares against what the reader receives.

This guide learned that the expensive way. Its static checks, a registry
validator, a hundred tests and a strict site build all passed while seven pages
rendered code samples as prose, because a heredoc inside a bash sample
contained a fence of its own and closed the outer block early. Every tool was
looking at the Markdown and reasoning about it correctly; none was looking at
the published HTML.

| Half | Reads | Can be fooled by | Speed |
|---|---|---|---|
| Static | Markdown source | Anything that makes the source parse differently than you modeled | Instant |
| Ground truth | Built HTML | Very little; it is what the reader gets | Needs a build |

`src/fieldguide/fences.py` implements both. The second half compares every
fenced source line against the `<pre>` content of the built page, and found 127
defects on the day it was written. Keep the fast half for feedback and the slow
half for truth.

## Building it for real

The golden path runs one quickstart, in one shell, on one machine, with nothing
secret and nothing slow. A harness in production runs hundreds of pages from
many contributors, some of whom are not trusted, against products that change
weekly. These are the questions it has to answer, with the answer this guide
would give.

**Isolation: where do samples run?** In a container built from a checked-in
definition, one container per CI job and one scratch directory per page inside
it. Never run samples on the CI host directly and never in the repository
checkout. Provide the same container definition as a local script, so a
contributor can reproduce a failure with one command; see [reproducible
environments](reproducible-environments.md).

**Untrusted pull requests: can a fork's sample run in your pipeline?** Yes, but
with no secrets, a read-only token and no network beyond package mirrors. Run
fork pull requests under the ordinary pull request trigger, never under a
privileged one that checks out their code, which GitHub's own security guidance
warns against. Samples that need credentials run only after a maintainer
approves or after merge.

**Credentials for samples that need them: how do you supply them safely?** Use
short-lived credentials for a dedicated sandbox account, scoped to the least
access the samples need and injected only into the job that needs them. Never
print them; mask them in logs and treat any sample that echoes environment
variables as a defect. Rotate on a schedule and whenever a log might have
exposed one.

**Long-running and stateful samples: what about samples that create cloud
resources?** Give every run a unique prefix, tag every resource it creates, and
run a cleanup step that deletes tagged resources even when the run fails. Run a
scheduled sweeper for anything older than a day. A harness that leaks resources
is switched off by whoever pays the bill.

**Flaky samples: what happens when a sample fails intermittently?** Quarantine
it: move it to a scheduled job, open an issue, and count quarantined samples
against the skip budget. Retrying inside the merge gate hides the problem and
teaches contributors that red means "run again". Investigate whether the
flakiness is in the harness or the product, because a flaky product sample is a
support ticket waiting to happen.

**Failure output: what does a contributor see?** One message per failure with
the page, the source line, the block's language, the command that failed, and
the captured output, posted to the pull request. The harness's own stack trace
goes to the log, not the message. If a contributor has to read harness code to
understand a failure, the harness has a bug.

**Scale: how do you keep runtime flat as the corpus grows?** Run pages in
parallel, since pages are independent by design. On pull requests, run only
changed pages plus pages that include changed snippets, and run the whole corpus
nightly and before a release. Cache dependency installs per environment
definition, not per page.

**Trusting the harness: how do you know it still catches things?** Keep fixture
pages that must fail, one per failure mode the harness claims to catch,
including a fence that closes early and a skipped block without a reason. Test
that each one fails for the right reason. Change the harness only with those
tests green, because a harness that quietly passes everything looks exactly like
a healthy corpus.

## Explaining it to your team

**Lead with the shell state problem**, because it is concrete and most people
have not thought it through. "Sharing a temp directory between bash blocks is
not sharing a shell. `cd` and exported variables live in the process, so a
quickstart has to run as one shell per page. That buys shared state and costs
failure attribution, which you get back with a sentinel echo before each
block."

**The follow-up is about the skip mechanism**, and the strong answer names it
as the attack surface: a required reason, a ratio budget, an explicit rule that
you do not widen the budget to go green, and the honest caveat that the budget
does nothing on a small corpus.

**The tradeoff to name.** A harness that runs real shell commands is
running untrusted-ish code from pull requests. It needs a scratch directory, no
credentials in its environment, and ideally a [container](reproducible-environments.md), and that means
contributors cannot easily reproduce the sandbox locally. You are trading
reproducibility for safety, and the mitigation is to make the sandbox a script
rather than a CI-only incantation.

**One sharper point.** Any harness built on parsing source can be fooled by the
source, so it needs a half that checks the artifact the reader receives. This
guide had every static check green while seven pages shipped code as prose, and
the fix was a comparison against the built HTML, not a smarter parser. If you
can only say one thing about harness design, say that.

## Putting it into practice

**The work product.** A harness in a repository of yours that handles more than one
language, attributes failures to a source line, and has a skip convention with
a budget.

**Three things to do, in order:**

1. Run the golden path to step 6. Steps 3 and 5 are the two surprises.
2. Add sentinel attribution to any shell-sample runner you already have. It is
   four lines and it changes the failure report from useless to actionable.
3. Pick one static check you trust and ask what artifact it never looks at.
   That gap is your second half. If the answer is that it looks at everything,
   you have not found the artifact yet: every static check skips something,
   and what it skips is where the next defect lives.

**How to tell it is working.** `docpack`'s harness extracts
every Python block, executes it, requires a reason on every skip, and asserts
the skip ratio stays under 25 percent. The number is the part to watch: a
harness with no budget and a dozen silent skips is a harness that stopped
testing a while ago and did not mention it.

## Further reading

Each source was opened and checked on 30 November 2026.

- [CommonMark Spec, version 0.31.2](https://spec.commonmark.org/0.31.2/), John
  MacFarlane, 28 January 2024. Section 4.5 on fenced code blocks is the ground
  truth for when a fence opens and closes, which is what any source-parsing
  harness has to model correctly.
- [The Set
  Builtin](https://www.gnu.org/software/bash/manual/html_node/The-Set-Builtin.html),
  GNU Bash Reference Manual, GNU Project (undated). The exact behavior of `-e`,
  `-u` and `pipefail`, including the cases where a failing command does not stop
  the shell. Read it before trusting a bash runner.
- [Secure use
  reference](https://docs.github.com/en/actions/reference/security/secure-use),
  GitHub Docs (undated). Guidance on privileged triggers, fork pull requests,
  secrets and token permissions, which is the threat model for a harness that
  runs contributors' code.
- [Sybil documentation](https://sybil.readthedocs.io/en/latest/), Chris Withers,
  version 10.2. A mature library for running examples in documentation with
  state shared across a document. Worth reading before writing your own Python
  runner.

## Related

- [Code-sample validation](code-sample-validation.md), the idea this is the infrastructure for
- [Cold-start testing](coldstart-testing.md), the harness run against a fresh environment
- [Doctests](doctests.md), the version that needs no harness at all
- [Writing custom linters](custom-linters.md), the static checks this complements
