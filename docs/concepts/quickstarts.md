---
title: Quickstarts that survive contact
summary: "The page with the shortest half-life in your corpus, and the three claims it makes that can each be checked."
description: "The page with the shortest half-life in your corpus, and the three claims it makes that can each be checked."
diataxis: how-to
audience: new-user
concept: quickstarts
tags: [gp, core]
---

# Quickstarts that survive contact

*The page with the shortest half-life in your corpus, and the three claims it makes that can each be checked.*

`core` · difficulty 2 · 3h

> Writing quickstarts that still work when a new developer follows them cold.

**Prerequisites:** [Golden paths](golden-paths.md)

## What it is

The page that takes a reader from nothing to one working thing as fast as
possible. It implements the [golden path](golden-paths.md) and it is the single
most consequential page in a developer documentation set, because it is where
people decide whether to continue.
That is why it is the first page to put under [code-sample validation](code-sample-validation.md), run by a [doc test harness](doc-test-harness.md) on every change.

It is also the page with the shortest half-life, for a reason worth stating
plainly: it is the only page whose author cannot test it, because their
machine already has everything.

## Overview

A developer evaluating a product gives it a short window. If the first page they
follow does not produce something working, most of them do not file a bug; they
leave. The quickstart exists to win that window. It takes one reader from an
empty environment to one visible, useful result by the shortest route the
product allows, and then points them at the next page.

**The quickstart is the page that implements a [golden path](golden-paths.md).**
The golden path is the decision about which route is supported; the quickstart
is the text a reader actually follows. That is why the two share a discipline:
one route, exact commands, no choices, a stated result. The Good Docs Project's
quickstart template frames the same job as a simple end-to-end "hello world"
that doubles as a sanity check, followed by links to what to explore next.

**The quickstart sits between two other page types and is often confused with
both.** Diátaxis separates the [tutorial](tutorial-design.md), which serves a
learner at study, from the [how-to guide](how-to-guides.md), which serves a competent user at work
and may offer alternatives. A quickstart borrows the tutorial's managed,
single-route shape and the how-to guide's indifference to teaching. It is not
trying to build understanding, only to prove the product works and that the
reader can make it work. Pages that try to do both end up too long to be quick
and too thin to teach, as the reference table below says.

**The useful way to think about a quickstart is as three claims.** It claims the
commands work from an empty environment, that the output the reader sees is the
output the page shows, and that the result is worth having. Each claim fails for
different reasons and is caught by a different check. Missing dependencies and
missing steps break the first, and a [cold-start test](coldstart-testing.md)
finds them. Self-contradiction and product drift break the second, and only an
output assertion finds those. A result that is technically a success but shows
nothing, such as an empty sync, breaks the third, and almost nobody checks it.

**The page's main enemy is its own author.** Everyone who writes a quickstart
already has the product installed, the credentials exported and the cache warm.
Review by a careful colleague does not help much, because the colleague's
machine is in the same state. The only reliable reviewer is a clean environment
that follows the page literally, which is why quickstarts are the first pages a
team puts under [code-sample validation](code-sample-validation.md) and a [doc
test harness](doc-test-harness.md). Tools such as Doc Detective exist to run a
document's steps the way a reader would and report which ones fail.

**Quickstarts also decay faster than other pages.** They touch the install step,
the authentication step and the default configuration, which are exactly the
parts of a product that change between releases. An unpinned install makes a
quiet promise about future versions that the page cannot keep, and whether to
pin is decided in [reproducible environments](reproducible-environments.md), not
on the page itself.

**Templates and guides disagree about scope, and the disagreement is worth
knowing.** The Good Docs Project template allows a use case that takes an hour
or two and assumes a reader with domain experience. This guide aims at a result
in minutes, with the number measured rather than asserted, because the
quickstart is a product's first impression. A longer, teaching-oriented first
experience is a tutorial, and it should be called one.

**Why it matters to documentation work:** the quickstart is the page with the
most readers at the most decisive moment, and it is the easiest page to make
measurable. [Time to first success](time-to-first-success.md) turns "the
quickstart is good" into a number, and the three claims turn "the quickstart is
broken" into a specific, fixable failure.

## How this applies to your role

Of everything that gets cold-start tested, quickstarts come first, and teams
that insist on it have usually been burned by a quickstart that worked for its
author.

The deeper reason is that a quickstart makes several claims at once, and they
fail independently. It claims the commands work from an empty environment, that
the output you will see is what it shows, and that you will reach a useful
result. Most quickstart maintenance treats these as one thing ("is the
quickstart working?") when in fact the first can pass while the second quietly
fails, and the second failing is the one that destroys trust.

## The golden path

Write the three claims as separate checks, then watch each one fail for a
different reason. About thirty minutes.

**Step 1: a quickstart**

````bash
mkdir -p qs-demo && cd qs-demo
cat > qs.md <<'MDEOF'
# Quickstart

```bash
pip install cowsay
python3 -c "import cowsay; cowsay.cow('hi')" | head -1
```

```
  __
| hi |
```
MDEOF
````

**Step 2: the claims, checked separately**

```python
claims = {}
with tempfile.TemporaryDirectory() as d:
    subprocess.run([sys.executable, "-m", "venv", f"{d}/.v"], capture_output=True)
    script = "\n".join(cmds)  # rewritten to use the venv's pip and python
    r = subprocess.run(["bash", "-e", "-c", script], capture_output=True,
                       text=True, cwd=d)
    claims["commands succeed from empty"] = r.returncode == 0
    claims["output matches the page"] = expected[0].strip() in r.stdout.strip()
    claims["result is non-trivial"] = len(r.stdout.strip().splitlines()) >= 1
```

```bash
python3 check_qs.py
```

```
  PASS  commands succeed from empty
  FAIL  output matches the page
  PASS  result is non-trivial
```

The commands ran. The output did not match. A quickstart harness that only
checked exit codes would have reported this page healthy.

**Step 3: find out why, because it is not what you expect**

The real output of that command begins:

```
  __
| hi |
```

Which is exactly what the page shows. So why the mismatch?

The command ends in `| head -1`, so stdout is one line, while the expected
block shows two. **The page is internally inconsistent**: its command
contradicts its own output example.

That is not a drift defect. It is an authoring defect that existed from the
first commit, and no amount of reading would catch it, because a reader
checking the page against itself would have to mentally execute `head`.

```bash
sed -i 's/| head -1/| head -2/' qs.md
python3 check_qs.py
```

```
  PASS  commands succeed from empty
  PASS  output matches the page
  PASS  result is non-trivial
```

**Step 4: now the drift case**

Change the page the way a real product change would, so the command produces
something else:

```
  PASS  commands succeed from empty
  FAIL  output matches the page
  PASS  result is non-trivial
```

Same failing claim, entirely different cause: the first was the page
disagreeing with itself, the second is the page disagreeing with the software.
Both are caught by asserting output and invisible to a harness that checks
exit codes, which is the argument for separating the claims.

**Step 5: check what you are actually installing**

```bash
for i in 1 2; do
  python3 -m venv ".v$i" && ".v$i/bin/pip" install -q cowsay
  echo "run $i: $(".v$i/bin/pip" freeze | tr '\n' ' ')"
done
```

```
run 1: cowsay==6.1
run 2: cowsay==6.1
```

Identical today, and nothing in the quickstart guarantees that. An unpinned
install is a claim about the future that the page cannot keep. Whether to pin
is a real decision, and [reproducible environments](reproducible-environments.md)
is where it gets made; the thing to know here is that the quickstart's
reproducibility is inherited from that choice rather than from anything on the
page.

**What you built.** Three independently failing claims, and a demonstration
that the same failure has two completely different causes.

## Reference

### The three claims, and how each fails

| Claim | Fails when | Caught by |
|---|---|---|
| The commands work from empty | A dependency is undeclared, a step is missing | [Cold-start testing](coldstart-testing.md) |
| The output is what the page shows | The page contradicts itself, or the software changed | Output assertion |
| The result is useful | The quickstart "succeeds" into an empty state | A substantive assertion |

The third is the one nobody checks. A quickstart that ends with `synced 0
records` has technically worked and taught the reader nothing about whether
the product does anything. Asserting something non-trivial about the result is
what distinguishes first success from first exit code.

### What belongs in a quickstart

| In | Out |
|---|---|
| One route; see [golden paths](golden-paths.md) | Alternatives and platform variants |
| The shortest path to a visible result | Explanation of why it works |
| Exact commands, copy-pasteable | Placeholders the reader must resolve |
| The output to expect | Screenshots that go stale |
| One link to the next thing | A list of twelve next things |
| A stated time | Vague reassurance |

### The author's blind spots

| Assumption | How it shows up for a reader |
|---|---|
| A dependency installed years ago | `ModuleNotFoundError` on step two |
| A credential already exported | An auth error with no explanation |
| A repository already cloned | `cd myproject` with no `git clone` |
| A warm cache | A timeout, or an unexpected first-run message |
| Knowing which of two outputs is correct | Paralysis |

Every row is invisible from the author's chair, which is the whole case for
automating this page's verification rather than reviewing it.

### Time to first success

The usual criterion is minutes. To claim it you have to measure it, which means
timing the cold-start run and publishing the number:

| What to time | Why |
|---|---|
| Install step | Usually dominates, and is the easiest to improve |
| Total to stated result | The number you publish |
| Each step separately | So you know which one to attack |

A quickstart with an unmeasured "it only takes a few minutes" is making a claim
nobody has checked. See [time to first success](time-to-first-success.md).

### Quickstart against tutorial

| | Quickstart | [Tutorial](tutorial-design.md) |
|---|---|---|
| Goal | Working, fast | Understanding |
| Length | Shortest possible | As long as the lesson needs |
| Explanation | Almost none | Essential |
| Detours | Never | Sometimes, if they teach |
| Success | Something works | The reader can now do it themselves |

Merging them produces a page that is too long to be a quickstart and too thin
to teach, which is the most common failure in this category.

## Building it for real

The golden path checks one small page with one package, in one environment,
once. A real quickstart belongs to a product that ships often, runs on several
platforms, needs an account and is read by people who copy only half of the
commands. These are the questions a team maintaining one has to answer, with the
answer this guide would give.

**Testing cadence: when do the three checks run?** On every change to the page,
nightly against the latest release, and on every product release candidate. The
page changes rarely and the product changes constantly, so the nightly and
release runs catch most failures. Wire them into [documentation
CI](documentation-ci.md) and treat a failure as a release blocker, not a docs
ticket.

**Expected output: how strict should the assertion be?** Assert the line the
reader is told to look for, exactly, and ignore the rest. Version strings,
timestamps and progress bars change on every run; asserting them makes the test
flaky and teaches the team to ignore it. If the output the reader should check
is buried in noise, change the page so it names one line, which helps the reader
as much as the test.

**Accounts and credentials: what if the quickstart needs a sign-up?** Provide a
sandbox or test-mode key that the page can read from the reader's environment,
and run the test with a dedicated least-privilege CI account. If the product
cannot be tried without a sales conversation or a production key, the quickstart
cannot be fixed by writing; raise it with the product team as the largest [time
to first success](time-to-first-success.md) cost there is.

**Platforms: one quickstart or one per platform?** One per genuinely different
starting state, each with its own cold-start test, and never tabs that switch
commands inside one page. Shells, package managers and operating systems that
differ only in one command belong in an installation options page, linked once
from the bottom. [Multi-platform parity](multi-platform-parity.md) covers
keeping those pages in step.

**Dependencies: pin or float?** Decide on the page, and test exactly what the
page says. Pin on the page when readers are better served by a known good
version than the newest one, which is the usual case for SDK quickstarts;
[reproducible environments](reproducible-environments.md) makes the call. If the
page stays unpinned, the test stays unpinned too, and a failure after an
upstream release is information about what readers see that day, as [cold-start
testing](coldstart-testing.md) argues.

**Partial readers: what about people who skip steps?** Assume they will, and
make each step's success visible so a reader who skipped one finds out at the
next. Show the expected output after every command that can fail, not only at
the end. Put the most common error and its fix right after the step that causes
it, and keep the full list on a troubleshooting page.

**Ownership: who fixes a failing quickstart?** The team that owns the product
surface the quickstart exercises, with the documentation team owning the page.
When a release changes behavior on purpose, the expected output changes in the
same pull request as the code. A quickstart with no named engineering owner will
be fixed by whoever notices, which in practice means a reader.

**Monitoring: how do you know readers succeed, not just the test?** Measure
[time to first success](time-to-first-success.md) and step drop-off from real
usage, and read [developer feedback](developer-feedback-loops.md) on the page.
When the test passes and readers still fail, the gap is an environment the test
does not model, and that environment usually deserves its own tested page.

**Localization: does every language get its own test?** Yes, if the commands or
output differ by locale; otherwise test once and check that translated pages
kept the code blocks byte for byte. [Localization](localization.md) pipelines
should treat code blocks as untranslatable, because a translated flag name is a
broken command.

## Explaining it to your team

**Lead with the claims, not the page.** "A quickstart makes three separable
claims: the commands work from empty, the output is what the page shows, and
the result is useful. They fail independently, and most quickstart maintenance
treats them as one thing. Checking exit codes passes a page that is lying about
its own output."

**The follow-up is why its author cannot test it**, and the answer is that
their machine already has everything, so the verification has to come from a
clean environment in CI rather than from a careful reviewer.

**The tradeoff to name.** Asserting output makes the quickstart brittle
against intentional change: every deliberate behavior change now requires a
documentation update in the same pull request. That is the point and it is real
friction, and on a fast-moving product you will spend time updating expected
output for changes you meant to make.

**One sharper point.** The same failing check has two causes worth
distinguishing. My own test page failed its output assertion not because the
software had drifted but because the page contradicted itself: the command
piped through `head -1` while the expected block showed two lines. That defect
was there from the first commit and no reader would catch it, because catching
it requires mentally executing `head`. Drift gets all the attention; pages that
were never self-consistent are at least as common.

## Putting it into practice

**The work product.** A quickstart with a stated expected output, a cold-start test
that asserts it, and a published time to first success.

**Three things to do, in order:**

1. Run the golden path. Step 3 is the interesting one, because the failure is
   not drift.
2. Add an expected-output block to a quickstart you own, then check it. Pages
   frequently disagree with themselves.
3. Time your own quickstart from a clean environment and put the number on the
   page. If you cannot state it, you cannot claim minutes.

**How to tell it is working.** `docpack`'s
`scripts/coldstart.sh` builds a fresh virtual environment, installs the way a
reader would, follows the tutorial literally, and asserts the exact output
string the tutorial promises. The exact-output assertion is the part to point
at: without it the script proves the commands exit zero, which is the weakest
of the three claims.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Quickstart Guide](https://www.thegooddocsproject.dev/template/quickstart),
  The Good Docs Project (no date on the page). A free template with a section
  guide for overview, prerequisites, steps and next steps; useful as a
  checklist, with a more generous scope than this page recommends.

- [The difference between a tutorial and how-to
  guide](https://diataxis.fr/tutorials-how-to/), Daniele Procida, Diátaxis (no
  date on the page). Explains the two page types a quickstart borrows from and
  why mixing their purposes frustrates newcomers.

- [Tutorials](https://diataxis.fr/tutorials/), Daniele Procida, Diátaxis (no
  date on the page). The principles of a lesson that works for every reader
  every time: concrete steps, visible results, no alternatives.

- [Doc Detective documentation](https://docs.doc-detective.com/), Doc Detective
  (no date on the page). An open source framework that runs a document's steps
  as a reader would, including commands and API calls, and reports which ones
  fail.

- [Overview of testing your
  docs](https://idratherbewriting.com/learnapidoc/testingdocs_overview.html),
  Tom Johnson, I'd Rather Be Writing, 2018. A short argument for walking through
  your own steps in an environment that mirrors the user's, from a widely read
  API documentation course.

## Related

- [Golden paths](golden-paths.md), the single route this implements
- [Cold-start testing](coldstart-testing.md), how the first claim is checked
- [Reproducible environments](reproducible-environments.md), where pinning is decided
- [Time to first success](time-to-first-success.md), the number that says whether it worked
