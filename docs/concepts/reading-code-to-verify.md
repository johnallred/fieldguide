---
title: Reading code to verify accuracy
summary: Checking a documented claim against the implementation instead of against the person who told you.
description: Checking a documented claim against the implementation instead of against the person who told you.
diataxis: explanation
audience: developer
concept: reading-code-to-verify
tags: [craft, core]
---

# Reading code to verify accuracy

*Checking a documented claim against the implementation instead of against the person who told you.*

`core` · difficulty 2 · 5h

> Reading code and APIs to verify a page is accurate, and writing examples that work.


## What it is

Opening the implementation to check whether a documented claim is true, rather
than asking the person who wrote it. Specifically: finding the default value,
the validation rule, the error path, and the thing the docstring forgot.

It is not software engineering. The skill is narrow and reading-only: navigate
an unfamiliar codebase well enough to answer one factual question, then get out.

## Overview

Documentation makes factual claims about software: a default value, a required
argument, an error raised on bad input, a minimum version. The code makes the
same claims, and when the two disagree the code wins, because it is what the
reader actually runs. Reading code to verify is the habit of settling those
disagreements at the source rather than by asking someone to remember.

**The problem it solves is drift that nobody announces.** Defaults change in
pull requests that nobody thought of as documentation changes. A wrapper starts
overriding a library value. A version floor is raised to fix an unrelated bug.
None of these touch the docs, so the page stays confident and becomes wrong. The
traditional remedy, asking the engineer who wrote it, has a built-in flaw: their
memory is of the code as it was when they wrote it, which is exactly the version
that has drifted.

**It grew up alongside docs as code.** Once documentation lived in the same
repository as the implementation, with the same review and history, it became
practical for a writer to open the file next to the page. The tooling was
already there: language introspection such as Python's `inspect` module, text
search, and version control history. `git log -S`, which Git's documentation
calls one of its pickaxe options, finds the commits where a given string was
added or removed, which is usually enough to tell whether the docs or the code
moved.

**The approach is an escalation from cheap to authoritative.** Read the
signature for defaults and types. Distrust the docstring, which records intent
rather than behavior. Follow the value to where it is defined, which is often a
constant or a layer above. Read the tests, which encode the edge cases the
author cared about and are maintained because they fail otherwise. When reading
is not enough, run the code and observe. Each step costs more and settles more,
and most questions end in the first two.

**It sits between two alternatives.** Asking a subject-matter expert, covered
under [SME interviews](sme-interviews.md), is still the right way to learn *why*
something works the way it does; reading code is the right way to learn *what*
it does now. Automation is the other alternative: [doctests](doctests.md),
[code-sample validation](code-sample-validation.md) and [generated API
reference](api-reference-generation.md) take whole classes of claims out of
human hands. Reading code covers what neither reaches, and it is usually how a
writer discovers which checks are worth automating.

**Its limits are access, layers and time.** Some components are compiled,
vendored or behind a service boundary, where the readable surface is the public
API and its tests. Configuration layers mean the value in a constructor may not
be the value a user sees, so reading has to be backed by running in a realistic
environment. And verification is slow when you are new to a codebase. Felienne
Hermans's book on how programmers read code is useful here: much of the
difficulty is working-memory load, which practice and techniques such as
dependency graphs reduce.

**For documentation work, it changes both the pages and the relationships.** A
verified claim can carry its provenance, a file and a commit, so the next writer
knows how far to trust it. A writer who arrives at a review with "the page says
30, the constructor says None" is reviewing the code, not taking dictation,
which is the footing that [implementation feedback](implementation-feedback.md)
and [working with engineers](working-with-engineers.md) both need. The habit
matters more as machine-generated drafts arrive, because a fluent draft is no
evidence of a true one; [AI trust judgment](ai-trust-judgment.md) depends on
someone being able to check.

## How this applies to your role

The bar is worth stating precisely: enough technical depth to read code and
APIs, verify accuracy, and write working examples. The word doing the work is **enough**.
You do not need to contribute to the product's core code. You need to stop being
dependent on an engineer's memory.

That dependency is the thing to understand. Here is the default workflow in a
documentation team that cannot read code: you notice a page might be wrong, you
ask in Slack, an engineer answers from memory, you write down what they said.
Every step of that is slow, and the last one is unreliable in a specific way.
An engineer's memory of a default value is a memory of what it was when they
wrote it. Defaults change in pull requests that nobody thought were
documentation changes.

On a Tuesday it looks like this. The page says the visibility timeout defaults
to 30 seconds. You open the client, find the constructor, and the default is
`None`, which falls through to a server-side value that is 60 seconds in one
region. Nobody lied; the page was right two years ago. **You could only find
that by looking.**

The second reason, and the one that changes your working relationships: it
changes what you are in a room with engineers. A writer who arrives with "the page says 30, the
constructor says None, which is right?" gets a different conversation than one
who arrives with "can you explain timeouts to me." It is the difference between
being a channel and being a reviewer, and it is most of what
[implementation feedback](implementation-feedback.md) rests on.

## The golden path

Verify three documented claims against a real codebase you have never read.
About forty minutes.

**Step 1: get a codebase and its docs**

```bash
mkdir -p verify-drill && cd verify-drill
python3 -m venv .venv && source .venv/bin/activate
pip install --quiet requests
python -c "import requests, pathlib; print(pathlib.Path(requests.__file__).parent)"
```

`requests` is a good target: widely documented, widely misdocumented in blog
posts, and small enough to navigate.

**Step 2: pick claims that are checkable**

A claim is checkable when it names a value, a type, or a behavior on a
specific input. "Requests is user-friendly" is not checkable.

```bash
cat > claims.md <<'EOF'
1. `requests.get()` follows redirects by default.
2. `requests.get()` has no timeout by default.
3. `raise_for_status()` raises on a 4xx or 5xx response.
EOF
cat claims.md
```

**Step 3: find the answer in the source, not in the docs**

The technique is three tools in a fixed order: find the entry point, read the
signature, follow one level down.

```bash
python3 - <<'PY'
import inspect, requests

# Claim 1 and 2: the signature carries the defaults.
print("--- requests.get signature ---")
print(inspect.signature(requests.get))
print()
print("--- requests.request signature (one level down) ---")
print(inspect.signature(requests.Session.request))
PY
```

Read the output before continuing, because it teaches the lesson better than
this page can.

`requests.get` does **not** show you the defaults. Its signature is
`(url, params=None, **kwargs: Unpack[GetKwargs])`. The convenience wrapper
forwards everything through typed keyword arguments, so the defaults are not
visible at the level a reader naturally looks.

One level down, `Session.request` shows them plainly: `timeout=None` and
`allow_redirects=True`. Claims 1 and 2 are confirmed, but only from the second
signature.

That is the whole technique in one observation. **The signature of the function
you call is often not the signature that holds the defaults**, and a writer who
stops at the first one documents a default of "whatever the wrapper does". When
you see `**kwargs`, you are not finished.

An earlier draft of this page asserted that `requests.get` shows
`allow_redirects=True`. Running the step is what proved otherwise.

**Step 4: when the signature is not enough, read the body**

Claim 3 is about behavior, so the signature cannot answer it.

```bash
python3 - <<'PY'
import inspect, requests
source = inspect.getsource(requests.Response.raise_for_status)
# Print only the lines that decide something: the conditions and the raises.
for line in source.splitlines():
    stripped = line.strip()
    if stripped.startswith(("if ", "elif ", "raise ")):
        print(stripped)
PY
```

That shows the actual boundaries: which status ranges produce which error class.
Note what you have now that the documentation did not give you, which is the
exact condition rather than a summary of it.

**Step 5: verify by running it, which is the only check that cannot be wrong**

```bash
python3 - <<'PY'
import requests

# Claim 3, tested rather than read.
r = requests.Response()
r.status_code = 404
try:
    r.raise_for_status()
    print("404: did NOT raise  <- claim is false")
except Exception as exc:
    print(f"404: raised {type(exc).__name__}  <- claim holds")

r.status_code = 204
try:
    r.raise_for_status()
    print("204: did not raise  <- claim holds")
except Exception as exc:
    print(f"204: raised {type(exc).__name__}  <- unexpected")
PY
```

**What you built.** Three claims verified against an implementation you had
never opened, using four techniques in increasing cost order: signature, then
body, then the conditions only, then execution. That escalation *is* the skill.
Most questions stop at step 3, and a writer who knows to look at the signature
first answers in thirty seconds what otherwise becomes a Slack thread.

## Reference

### The escalation, cheapest first

| Technique | Answers | Cost |
|---|---|---|
| Read the signature | Defaults, types, required arguments | Seconds |
| Follow `**kwargs` one level down | The defaults the wrapper hid | Seconds |
| Read the docstring, then distrust it | What the author intended | Seconds |
| Grep for the constant | Where a magic number really comes from | A minute |
| Read the function body's conditionals | Boundaries, error paths | Minutes |
| Read the tests | Intended behavior, including edge cases | Minutes |
| Run it | The truth | Minutes |

**The tests are the most underrated row.** A test suite is executable
documentation of intent, it is maintained because it fails otherwise, and it
usually contains exactly the edge cases your page is missing.

### Python tools worth knowing by heart

| Tool | Use |
|---|---|
| `inspect.signature(f)` | Defaults and parameter names without reading source |
| `inspect.getsource(f)` | The actual body |
| `inspect.getfile(m)` | Where a module lives on disk |
| `help(f)` | Docstring plus signature |
| `python -m pdb` | Step through to see which branch is taken |
| `git log -S"30"` / `git blame` | When and why a value changed |
| `rg "DEFAULT_"` | Constants, which is where defaults usually hide |

`git log -S` is the one that wins arguments. It finds the commit that introduced
a value, which tells you whether the documentation or the code is the thing that
drifted.

### What makes a claim checkable

| Checkable | Not checkable |
|---|---|
| "The default is 30 seconds" | "Performance is good" |
| "Raises `ValueError` on an empty list" | "Handles errors gracefully" |
| "Retries 3 times" | "Is resilient to failure" |
| "Requires Python 3.10 or newer" | "Works with modern Python" |

The right-hand column is not just vague writing. It is **unverifiable**, which
means it can never be found wrong, which means it will rot without any signal.
Rewriting an unverifiable claim into a checkable one is a documentation
improvement before anyone checks it.

### Where documented claims go wrong, in order of frequency

1. **A default changed** and the pull request did not touch the docs.
2. **The documented default is the library's, and a layer above overrides it.**
3. **The error class is wrong**, usually a parent class named instead of the
   specific one.
4. **A version requirement is stale**, having been raised without a docs change.
5. **The example works only in the author's environment**, which is what
   [cold-start testing](coldstart-testing.md) exists for.

## Building it for real

The golden path checks one claim in one small library you can install and
inspect. Real verification happens in large repositories you did not write,
across languages you may not know, against services you cannot read, under a
deadline, and it has to stay verified after the next release. These are the
questions that come up, with the answer this guide would give.

**Scope: which claims do you verify?** Everything a reader will paste or type,
and every number: defaults, limits, versions, flags, error names and the
commands in examples. Leave conceptual sentences to review. On a new page,
verify all of those; on an existing page, verify them when you touch the page
and when [freshness monitoring](freshness-monitoring.md) flags it. Trying to
verify everything everywhere at once means verifying nothing well.

**Access: what if you cannot read the repository?** Ask for read access as a
condition of documenting the product, and treat its absence as a risk to name,
not a personal inconvenience. Read access to source and tests is cheap to grant
and expensive to work without. Until you have it, verify by running the public
surface and record that the claim was observed rather than read.

**Navigation: how do you find the right file in a large codebase?** Start from
the public entry point the page documents, such as the CLI command, the endpoint
or the exported function, and follow calls inward. Search for the constant or
the error message text rather than the concept name. Use the repository's
ownership file to find who to ask when the trail goes cold. A [coding
agent](coding-agents.md) can locate candidates quickly; accept its answer only
after reading the lines it cites yourself.

**Effective values: what about config layers and services?** Treat the code
default as one candidate and the running system as the answer. Check the layers
in order: library default, framework or wrapper override, deployment
configuration, environment variables, server-side defaults. Confirm the result
in an [ephemeral environment](ephemeral-environments.md) that matches what
readers run, and document which layer the reader can change.

**Provenance: how do you record what you checked?** Put the source file and
commit, or "observed in version X", next to the claim in a review comment or a
front matter field, not in reader-facing prose. A claim with no provenance is
one a future writer will have to verify again from scratch. When a claim came
from a person rather than the code, say so with a date; the existing Explaining
section on this page makes the same point.

**Keeping it verified: how do you stop the drift recurring?** Turn every
repeated manual check into a test: compare documented defaults against
signatures in [documentation CI](documentation-ci.md), run examples as
[doctests](doctests.md), and generate reference where the source already holds
the truth. Manual verification finds the class of problem; automation keeps it
fixed. A check you did by hand twice is a [custom linter](custom-linters.md)
waiting to be written.

**Disagreement: when code and docs differ, which is wrong?** Find the commit
with `git log -S` and read its message and linked issue. If the change was
deliberate, fix the docs. If the docs describe the intended behavior and the
code changed by accident, file a bug with both lines and the commit, and do not
document the accident as if it were design. That report is [implementation
feedback](implementation-feedback.md) in its plainest form.

**Security: what can you take out of the repository?** Do not paste proprietary
source into external tools that are not approved for it, and never copy secrets,
internal hostnames or real tokens from tests into examples. Rewrite fixtures
with obviously fake values. [Security documentation](security-documentation.md)
covers the wider rules for what an example may expose.

## Explaining it to your team

**How to explain it.** Give a concrete catch. "The page said
the visibility timeout defaulted to 30 seconds. The constructor passes `None`,
which falls through to a server-side default that differs by region. The page
had been right two years earlier. I found it by reading the signature, and I
fixed the class of problem by adding a check that compares documented defaults
against the signatures."

That last clause is the one that gets remembered, because it is
[the systems mindset](systems-mindset.md) in the same breath.

**The follow-up is "what do you do when you cannot read the code",** meaning a
compiled component, a service you have no access to, a C++ simulation kernel.
This is a real situation at any company with a large native codebase. The honest answer has three
parts. Read the public API surface and the tests, which are usually available
even when the implementation is not. Verify behavior by running it and
observing, which is slower but authoritative. And when neither is possible,
**document the claim's provenance in the page**, so a future reader knows it
came from an engineer's statement in 2026 rather than from the code. The failure
mode to avoid is writing an unsourced claim with the same confidence as a
verified one.

**The tradeoff to name.** Verification is slow, and the slowness is not
distributed evenly: it is most expensive exactly when you are new, which is when
you have the most pages to write. A writer who verifies every claim on every
page ships very little. The judgment is about which claims are worth it, and
the useful heuristic is **verify anything a reader will paste, and anything
numeric.** A conceptual sentence being slightly imprecise costs a reader some
confusion. A wrong default costs them an afternoon.

**One sharper point.** The real value is not the errors you catch, it is that
**verifiability becomes a property you can design for.** Once you are the person
who checks, you start writing claims in forms that a script could check later,
which is how you get from manual verification to
[freshness monitoring](freshness-monitoring.md) and
[doc test harnesses](doc-test-harness.md). The reading skill is the thing that
teaches you what is automatable.

## Putting it into practice

**The work product.** A pull request fixing a documented claim, with the source
reference in the description. That is small and specific, and every corpus you
maintain is full of opportunities for it.

**Three things to do, in order:**

1. **Run the golden path, then do it for real.** Pick a library you use, choose
   five documented claims about defaults or error behavior, and check them. In
   a mature project you will find at least one wrong. File it.
2. **Write the check that would have caught it.** If the claim was a default
   value, write twenty lines that compare documented defaults against
   `inspect.signature` and fail if they disagree. This is the step that converts
   a catch into a system, and it is worth adding to CI.
3. **Add provenance to one page.** Take a page with claims you cannot verify
   and mark which ones came from a conversation rather than from code. Then go
   verify the two that matter most. The marking is the discipline; the
   verification is the payoff.

**How to tell it is working.** Merged pull requests that say "the docs say 30, the
signature says None, here is the commit that changed it". When your corrections
carry a file and a line, and engineers stop needing to be asked, it is working.

### How this would be demonstrated elsewhere

This is the most nearly demonstrable of the craft concepts, and it still is
not, because the artifact is a correction and a correction looks identical
whether you found it by reading code or were told about it.

**What you need.** A codebase you did not write and its documentation. Nothing
else. The exercise works better the less you know about the language, which is
the counter-intuitive part: verifying a documented default does not require
fluency, it requires knowing where defaults live.

**What a learner would do.** Take ten specific, checkable claims from someone
else's documentation, the kind with a value in them, and verify each against
the source:

```
"defaults to 30 seconds"        -> find the constant
"retries three times"           -> find the loop bound
"is idempotent"                 -> find the write path
"returns 404 if absent"         -> find the error branch
"logs at warning level"         -> find the call
```

Record, for each, whether the claim held and how long it took to settle. The
second number is the one that matters: a claim you cannot verify in ten minutes
is a claim the documentation should not have made in that form.

**What you would find, in rough proportions.**

| Outcome | Rough share | What it means |
|---|---|---|
| Claim correct and easy to verify | about half | The healthy case |
| Claim correct, hard to verify | common | The value is now indirect; say where it comes from |
| Claim stale: true of an older version | a few | The commonest documentation defect of all |
| Claim true of one path, false of another | a few | The most dangerous kind |
| Claim unverifiable from source alone | some | Runtime or deployment behavior |

The fourth row is the one worth hunting. "Idempotent" is usually true of the
documented endpoint and false of a code path reached under retry, and that
distinction is invisible unless somebody reads both.

**What competence looks like.** A correction with a file and line in it. A
documented value that now matches a named constant. A claim rewritten from "is
idempotent" to "is idempotent for the documented endpoint; the bulk path is
not". And, most persuasive, a [generated reference](api-reference-generation.md) that removed the need for the
exercise entirely.

**Why it does not commit.** The correction commits; the reading does not. A
reviewer sees "fix timeout default: 60s not 30s" and cannot tell whether it came
from the source, a ticket or a guess that happened to be right. The strongest
available evidence is a habit of citing the file in the commit message, which is
cheap and still only evidence of a habit.

## Further reading

Each source was opened and checked on 30 November 2026.

- [inspect: Inspect live
  objects](https://docs.python.org/3/library/inspect.html), Python documentation
  (current release). The reference for `signature()`, `getsource()` and
  `getfile()`, the fastest route from a documented Python function to its real
  defaults and body.
- [git-log Documentation](https://git-scm.com/docs/git-log), Git project. Read
  the entries for the pickaxe options `-S` and `-G`, including the worked
  example of how they differ. These are the tools that tell you when, and in
  which commit, a documented value changed.
- [ripgrep User
  Guide](https://github.com/BurntSushi/ripgrep/blob/master/GUIDE.md), ripgrep
  project on GitHub. How to search a large codebase quickly, including the
  default filtering by `.gitignore` that keeps results to source you care about.
  The search half of finding where a default really lives.
- [The Programmer's Brain: What every programmer needs to know about
  cognition](https://www.manning.com/books/the-programmers-brain), Felienne
  Hermans, Manning, 2021. Why unfamiliar code is hard to read and practical
  techniques for reading it faster. Worth it for anyone who reads code
  occasionally and wants to stop feeling slow at it.

## Related

- [Technical writing as a craft](technical-writing.md), the other half of the job
- [Code-sample validation](code-sample-validation.md), this automated
- [Freshness monitoring](freshness-monitoring.md), where verification goes when it scales
- [Giving architecture owners implementation feedback](implementation-feedback.md), what this buys you socially
