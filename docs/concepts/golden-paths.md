---
title: Golden paths
summary: "One route from a clean environment to a working result, and the cost of every alternative you offer alongside it."
description: "One route from a clean environment to a working result, and the cost of every alternative you offer alongside it."
diataxis: explanation
audience: developer
concept: golden-paths
tags: [gp, core]
---

# Golden paths

*One route from a clean environment to a working result, and the cost of every alternative you offer alongside it.*

`core` · difficulty 3 · 5h

> Designing and maintaining the routes that take a developer from a clean environment to a working result.

**Prerequisites:** [Diátaxis](diataxis.md)

**Leads to:** [Quickstarts that survive contact](quickstarts.md), [Reproducible environments](reproducible-environments.md), [Time to first success](time-to-first-success.md)

## What it is

**One** documented route from nothing to a working result. Not the best route
for every reader, not every supported configuration: one route, chosen,
written down, and tested end to end.

The word that does the work in "a golden path" is *a*. A golden path is
singular. The moment there are two, neither is golden, because you can no
longer say "this is the route we test and support".

## Overview

Every product that can be installed, configured and run in more than one way
creates the same problem for its documentation: a new developer has to choose
before they know enough to choose well. Each choice is a place to get stuck, and
each combination of choices is a route the documentation team has probably never
walked. A golden path removes the choices from the first experience. It picks
one route, writes it down in full, tests it, and sends everyone who needs
something else to another page.

**The term comes from platform engineering, not technical writing.** Spotify
described its golden paths in 2020 as the opinionated, supported way to build
something such as a backend service or a data pipeline, with a step-by-step
tutorial for each. The problem they were solving was fragmentation: autonomous
teams had built many tools, and engineers learned which to use by asking
colleagues. The CNCF's platforms white paper later treated a golden path as a
bundle of a reusable workflow, a starter project template and documentation.
Both definitions put the documentation inside the path rather than beside it.

**For a documentation team, a golden path is a decision before it is a page.**
Somebody has to say which package manager, which operating system, which
deployment model and which credentials the default route uses, and has to accept
that some readers will not be in that default. The [quickstart](quickstarts.md)
is the page that implements the decision, [templates and
scaffolding](templates-scaffolding.md) can make the first steps a single
command, and [reproducible environments](reproducible-environments.md) define
the clean starting state the path assumes. Without the decision, all three drift
toward covering every case.

**The case for one route is testability.** A [cold-start
test](coldstart-testing.md) runs the documented commands in order on a fresh
machine, so it exercises exactly one route through the page. A page with
branches multiplies its routes, and every route beyond the first is published
but unverified. That is the argument the golden path section below turns into a
number. It also explains why Spotify's rule for a tutorial that felt too long
was to simplify the underlying path, not to cut steps from the tutorial: the
page and the route have to stay identical.

**A golden path is not a tutorial, though they are easily confused.** Diátaxis
asks tutorials to leave out alternatives and to work for every reader every
time, which sounds like the same discipline. The difference is the goal. A
[tutorial](tutorial-design.md) may take a longer road because the detour teaches
something; a golden path takes the shortest road to a working result and teaches
only what the reader needs to get there. A [sample
walkthrough](sample-walkthroughs.md) is different again, because it explains
code that already exists instead of building toward it.

**The alternatives to a golden path are the matrix and the choose-your-own
page.** A matrix documents every supported combination in parallel, which is
honest about what is supported and exhausting to read and to test. A
choose-your-own page asks the reader to pick at each step, which feels inclusive
and produces the multiplied routes described above. Both are right for reference
material, where readers arrive knowing their configuration. Neither works for a
first experience, where the reader does not yet know which answer applies to
them.

**The limits are real and worth naming.** The default route serves the largest
group, so a minority always starts one click away from their case. The route
ages as the product changes, and an unmaintained golden path is worse than none
because it carries the authority of being the recommended way. Spotify's own
account notes that ownership spread across many teams created coordination gaps.
The [time to first success](time-to-first-success.md) measure only tells you
whether the path is working if someone is watching it.

The reason the idea matters to documentation work is that it moves a common
argument out of taste. "This page is too accommodating" becomes a count of
routes and a count of tested routes, and the team can decide what to do about
the difference.

## How this applies to your role

A golden path takes a developer from a clean environment to a working result,
and it comes with an acceptance criterion: first success in minutes, with zero
help. That is a measurable claim about a
specific artifact, which is unusual and worth taking seriously.

The reason golden paths are hard is that they require **saying no** in a
document whose author wants to be helpful. Every reader on a different
platform, package manager or deployment model is a temptation to add a branch,
and each branch feels like inclusion. The golden path discipline says those
belong on a different page, because a path that accommodates everyone is tested
for nobody.

That is a judgment call you have to be able to defend, which is why this is
difficulty 3 while [quickstarts](quickstarts.md) is 2.

## The golden path

Count the routes through a page, which turns a style argument into a number.
About thirty-five minutes.

**Step 1: two versions of the same quickstart**

The accommodating one, written by somebody being helpful:

````bash
mkdir -p paths-demo && cd paths-demo
cat > quickstart-bad.md <<'MDEOF'
# Get started

## Install

If you use pip, run `pip install widget`. Alternatively, with conda,
run `conda install -c widget widget`. On macOS you can also use Homebrew.

## Configure

Either set `WIDGET_TOKEN` in your environment, or create `~/.widgetrc`.
Optionally you can pass `--token` on every command instead.

## Choose a backend

Depending on your deployment, use the local backend or the hosted one.
If you are behind a proxy, also set `HTTPS_PROXY`.

## Run

Run `widget sync`. If you chose the hosted backend, add `--remote`.
MDEOF
````

And the golden one:

````bash
cat > quickstart-good.md <<'MDEOF'
# Get started

## Install

```bash
pip install widget
```

## Configure

```bash
export WIDGET_TOKEN="$(cat ~/.config/widget/token)"
```

## Run

```bash
widget sync
```

You should see `synced 0 records`.

Using conda, a hosted backend or a proxy? See [Installation options](install.md).
MDEOF
````

The second one is not less helpful. It moved the alternatives one click away
and kept a single tested route on the page.

**Step 2: count the routes**

A branch marker only counts if the same sentence also tells the reader to *do*
something, because English reuses those words rhetorically:

```python
MARKER = re.compile(
    r"(?i)\b(if you use|if your|either|alternatively|optionally"
    r"|depending on|or you can|you can also)\b")
ACTION = re.compile(r"(?i)(`[^`]+`|\b(run|use|set|install|create|pass|add)\b)")

for section in re.split(r"^##\s+", text, flags=re.M)[1:]:
    n = sum(1 for s in sentences(section)
            if MARKER.search(s) and ACTION.search(s))
    per.append(n)
routes = math.prod(n + 1 for n in per)
```

```
quickstart-bad.md    sections=4 branches=[3, 2, 1, 0] routes=24
quickstart-good.md   sections=3 branches=[0, 0, 0]    routes=1
```

**Twenty-four against one**, for pages of roughly the same length. The first
page offers twenty-four distinct journeys and the reader has to choose at every
section without knowing which combinations anybody has tried.

**Step 3: connect the number to testing**

This is the argument that settles it. A [cold-start test](coldstart-testing.md)
follows the document's commands in order, so it can test exactly **one** route.

| Page | Routes | Tested | Untested |
|---|---|---|---|
| `quickstart-bad.md` | 24 | 1 | 23 |
| `quickstart-good.md` | 1 | 1 | 0 |

Twenty-three untested routes, each of which a reader will take, and each of
which can break without anybody noticing. The branches did not add support;
they added unverified surface that looks supported.

**Step 4: get a real baseline**

```
docpack getting-started.md     sections=9 branches=[0 x 9]  routes=1
```

A real, shipped tutorial: nine sections, zero branches, one route. 566 words,
five steps, nine code blocks. That is what the discipline looks like in
practice, and it is achievable.

**Step 5: be honest about the metric**

Run it over this guide's own pages and one comes back with 2:

```
link-checking.md     branches=[0, 0, 0, 1, 0, 0, 0, 0]  routes=2
```

The sentence is: "`install.md#tuning` does not exist either, because
`install.md` has no Tuning heading." That is "either" as a negative
conjunction, not a branch. The narrowed rule removed two of three such false
positives from my own corpus and could not remove this one, because English
reuses branch words conjunctively.

So the metric is a **screening signal, not a precise count**. A page at 24 or
72 is unmistakably branchy; the difference between 1 and 2 is noise. Use it to
find the pages that need attention, not to certify the ones that do not.

**What you built.** A number that converts "this page is too accommodating"
from an opinion into a finding, plus the testing argument that makes it matter.

## Reference

### What makes a path golden

| Property | Why |
|---|---|
| One route | So it can be tested; see step 3 |
| From a clean environment | The author's machine is not a starting state |
| To a stated, checkable result | "You should see `synced 0 records`" |
| Every command copy-pasteable | No placeholders the reader must resolve |
| No decisions | A decision is a branch, and a branch is untested surface |
| Tested in [CI](documentation-ci.md) | [Cold-start testing](coldstart-testing.md) |
| Minutes, and the number is known | The acceptance criterion above |

### Where the alternatives go

| Reader | Page |
|---|---|
| The default case | The golden path |
| A different package manager | Installation options |
| A different deployment | A how-to per deployment |
| Behind a proxy, air-gapped | A networking how-to |
| Wants to understand why | An explanation |

The link at the bottom of the golden path is what makes this humane rather than
exclusionary. One sentence, one link, and the reader who is not in the default
case is one click from their case instead of being asked to disambiguate four
sections of prose.

### Choosing the one route

| Criterion | Pick the option that |
|---|---|
| Population | The largest group of readers actually uses |
| Reliability | Fails least often, not the one that is newest |
| Speed to result | Reaches a working state soonest |
| Fewest prerequisites | Needs the least already installed |
| Testability | You can run in CI without credentials |

These conflict, and the last one wins more often than people expect. A route
you cannot test in CI is a route that will be broken and unnoticed, which
makes it a worse default than a slightly less popular route you can verify
every night.

### Golden path against its neighbors

| Concept | Is |
|---|---|
| Golden path | The one supported route, the organizing decision |
| [Quickstart](quickstarts.md) | The page that implements it, usually the shortest one |
| [Tutorial](tutorial-design.md) | Teaching; a golden path optimizes for working, not learning |
| [Sample walkthrough](sample-walkthroughs.md) | Explaining existing code, not building up to it |
| How-to | One task, assumes you are already set up |

Golden path and tutorial get conflated most. A tutorial may deliberately take a
longer route because the detour teaches something. A golden path takes the
shortest route to working and teaches nothing it does not have to.

## Building it for real

The golden path counts routes on two small pages and stops there. A real golden
path belongs to a product with releases, several supported platforms, more than
one team and readers who will not all be in the default case. These are the
questions a team owning one has to answer, with the answer this guide would
give.

**Choosing the default: who decides which route is golden?** The team that owns
the product's first experience decides, with the documentation lead holding the
pen, and writes the decision down with its reasons. Use the criteria in the
reference table, and when popularity and testability conflict, pick the route
you can test in [CI](documentation-ci.md). Revisit the choice when usage data
shows the default population has moved, not when one loud reader asks.

**Ownership: who keeps the path working?** Name one owning team for the whole
route, even when the steps cross several products. Spotify's account of its own
golden paths reports that spreading ownership across many teams left
coordination gaps. The owner gets the alert when the [cold-start
test](coldstart-testing.md) fails and is expected to fix the path, or the
product, before the next release.

**Product changes: how does the path stay in step with the product?** Run the
cold-start test on every product release candidate as well as nightly, so a
change that breaks the path blocks the release instead of reaching readers
first. When a tool in the path is replaced, change the path and its page in the
same change. If the page is getting long, simplify the route itself; cutting
steps from the page only hides them.

**Versions: does each release get its own golden path?** Yes for supported major
versions, no for every minor release. Keep one path per supported major version,
each with its own cold-start test, and let the [versioning](versioning.md)
scheme decide which one a reader lands on. Retire a path when its version leaves
support, using the [content retirement](content-retirement.md) process.

**Alternatives: how many secondary paths do you support?** Only as many as you
are willing to test. Each alternative that earns its own page also earns its own
cold-start test; an alternative you will not test belongs in a how-to with a
clear statement of what has and has not been verified. Use support tickets and
[search logs](search-log-analysis.md) to decide which alternatives deserve a
tested page.

**Audiences: what about partners, regulated customers and air-gapped sites?**
Treat each as a different starting state, not a branch inside the main path.
Give each audience with a genuinely different environment its own short path and
test, and link to it from the one sentence at the bottom of the default path.
[Partner documentation](partner-documentation.md) covers the case where those
paths must not be visible to everyone.

**Credentials and security: how do you test a path that needs an account?** Use
a dedicated test account with the least privilege the path needs, stored as a CI
secret and rotated on a schedule. Never put a real token in the page; show how
to read it from the reader's own configuration. If the path cannot run without
production credentials, that is a design problem to raise with the product team,
because every reader will hit the same friction.

**Monitoring: how do you know the path is still golden for readers?** A passing
test proves the route works on your machine image, not that readers succeed.
Track [time to first success](time-to-first-success.md) and drop-off between
steps, and review the [developer feedback](developer-feedback-loops.md) attached
to the page. A rising time with a passing test usually means an environment
difference you have not modeled.

**Platform teams: what if engineering already runs golden paths?** Join them
rather than writing a parallel one. In platform engineering a golden path
already bundles a workflow, a template and documentation, so the documentation
team's job is to make the documentation part tested, findable and honest about
its limits.

## Explaining it to your team

**Lead with the number.** "A golden path is one route from a clean environment
to a stated result. The reason it is one is testability: a cold-start test
follows the document's commands, so it tests exactly one route. I measured an
accommodating quickstart at 24 distinct routes, which means 23 of them were
untested and looked supported."

**The follow-up is about excluding readers**, and the answer is that the
alternatives get a page and a link rather than deletion. The reader who uses
conda is one click from their instructions instead of disambiguating four
sections, and that reader's page can now be tested too.

**The tradeoff to name.** Choosing one route means someone's case is not
the default, and the person whose case it is will tell you. The honest answer
is that this is the cost, it is paid by a minority of readers, and the
alternative is a page where every reader's route is untested. Also: testability
sometimes beats popularity when picking the default, and that is uncomfortable
to defend in a room that wants the most-used option.

**One sharper point.** My own route-count metric over-counts, because English
uses "either", "or" and "if you" conjunctively and rhetorically as well as to
branch. Narrowing it to sentences that also contain an action removed two of
three false positives in my corpus and not the third. So it is a screening
signal: good for finding the 24-route page, useless for distinguishing 1 from
2. Saying which half a metric is good for is worth more than the metric.

## Putting it into practice

**The work product.** A quickstart with one route, a stated expected output, a
cold-start test, and a separate options page carrying everything you removed.

**Three things to do, in order:**

1. Run the route count over your own quickstart. If it is above about 4, you
   have found your next piece of work.
2. Count how many of those routes your CI actually tests. The answer is one.
3. Move the alternatives to a second page and leave one link behind. The
   quickstart gets shorter and the alternatives get testable.

**How to tell it is working.** `docpack`'s
`docs/tutorials/getting-started.md` is a single route verified by
`scripts/coldstart.sh`, which builds a fresh virtual environment, follows the
tutorial literally and asserts the exact output string the tutorial promises.
Measured at one route across nine sections. The combination is the evidence:
not that the page is short, but that the one route it offers is the one the
nightly build walks.

## Further reading

Each source was opened and checked on 30 November 2026.

- [How We Use Golden Paths to Solve Fragmentation in Our Software
  Ecosystem](https://engineering.atspotify.com/2020/08/how-we-use-golden-paths-to-solve-fragmentation-in-our-software-ecosystem/),
  Gary Niemen, Spotify Engineering, 2020. The account that popularized the term,
  including why the tutorial must match the path and what went wrong with
  ownership.

- [CNCF Platforms White
  Paper](https://tag-app-delivery.cncf.io/whitepapers/platforms/), CNCF TAG App
  Delivery, version 1.0 (no publication date on the page). Places golden paths
  inside platform engineering as a workflow, a template and documentation
  delivered together.

- [Tutorials](https://diataxis.fr/tutorials/), Daniele Procida, Diátaxis (no
  date on the page). The case for omitting alternatives and for a lesson that
  works every time, which is the nearest documentation-theory relative of a
  golden path.

- [Backstage Software
  Templates](https://backstage.io/docs/features/software-templates/), Backstage
  Project Authors, current documentation (no date on the page). How a widely
  used developer portal turns a golden path's first steps into a template that
  creates a new project.

## Related

- [Quickstarts that survive contact](quickstarts.md), the page that implements this
- [Cold-start testing](coldstart-testing.md), what makes the single route verifiable
- [Reproducible environments](reproducible-environments.md), the "clean environment" half
- [Time to first success](time-to-first-success.md), the metric that tells you it worked
