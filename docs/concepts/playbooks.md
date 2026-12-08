---
title: Playbooks and decision guides
summary: "Turning what one person knows into a branching path other people can follow, and validating that every branch ends."
description: "Turning what one person knows into a branching path other people can follow, and validating that every branch ends."
diataxis: how-to
audience: developer
concept: playbooks
tags: [ia, core]
---

# Playbooks and decision guides

*Turning what one person knows into a branching path other people can follow, and validating that every branch ends.*

`core` · difficulty 2 · 4h

> Turning tribal knowledge from engineering, product and operations into playbooks and decision guides.

**Prerequisites:** [Extracting tribal knowledge](sme-interviews.md)

## What it is

A page that branches. A [tutorial](tutorial-design.md) takes one reader down one path; a playbook
asks what situation you are in and routes you accordingly. It is the right
shape for troubleshooting, for incident response, and for any question whose
honest answer is "it depends", because it makes the *depends* explicit.
In [Diátaxis](diataxis.md) terms it is a [how-to guide](how-to-guides.md) with branches.

The move that turns it from a document into infrastructure is writing the
branches as **data** rather than as prose. Then you can render the page and
validate the structure, which is the difference between a playbook and a wiki
page with a lot of nested bullets.

## Overview

Some of the most valuable knowledge in an engineering organization is not a
procedure. It is the ability to look at a failing system and tell which of
several situations it is in. That routing lives in the heads of a few
experienced people, who get interrupted with "how do I...?" questions as a
result. A playbook captures the routing: it asks observable questions, branches
on the answers, and ends each branch in an action or an escalation.

**Playbooks come from operations, where routing under pressure is the whole
job.** Google's site reliability engineering book argues that recording best
practices ahead of time in a playbook gives roughly a threefold improvement in
mean time to repair over improvising. The same book describes training on-call
engineers with playbooks and role-play exercises. The lesson carries beyond
incidents. Anywhere the honest answer is "it depends", writing down what it
depends on turns one person's judgment into something a team can use.

**Terminology varies, and the distinction underneath it matters more than the
words.** AWS's Well-Architected guidance uses "playbook" for the investigation
that finds a root cause and "runbook" for the procedure that fixes a known one,
with the playbook pointing at the runbook. That split matches this page's
structure. The nodes are the investigation, and each outcome is a short action
or a link to a fuller procedure. Many teams use the words the other way round;
what matters is that routing and resolution are written as separate parts.

**There are three common ways to write a playbook, and they differ in what can
be checked.** Prose with nested bullets is quickest to write and cannot be
validated at all. A flowchart drawn as text, for example a Mermaid diagram with
decision nodes, makes the branches visible and reviewable in a pull request, but
its tooling checks syntax, not structure. A playbook held as data, as in the
golden path, can be rendered as a page and checked for dangling targets, dead
ends, unreachable nodes, orphaned outcomes and cycles.

**Data also makes the playbook usable by software.** The Reference table lists
the payoffs: [generated pages](single-sourcing.md), an [interactive widget](guided-workflows.md) and an [agent
skill](agent-skills.md). An assistant given a well-formed decision graph can ask
the same discriminating questions a human expert would. Without one, it tends to
guess a diagnosis from a symptom, which is the step it is least reliable at.
That makes playbooks a direct contribution to [agent-ready
content](agent-ready-content.md).

**Playbooks are one shape among several, and the wrong shape is a common
defect.** A linear task belongs in a how-to guide. A single recommended route is
a [golden path](golden-paths.md). An explanation of why a system behaves as it
does belongs in an [explanation page](explanation-docs.md). A playbook earns its place only when an
expert routes before acting, and its branches are the knowledge.

**The limits are in the content, not the structure.** A validator can show that
every path ends; it cannot show that the questions are answerable by someone who
does not already know the diagnosis. The Reference section calls this the most
common defect in hand-written troubleshooting guides, and only a reader can
catch it. Playbooks also decay as systems change, and an outdated branch is
worse than none, because it sends a responder confidently in the wrong
direction. Expert bias is the third limit: people narrate the path that usually
works and leave out the branches they have learned to skip.

**For documentation work, playbooks are where [SME
interviews](sme-interviews.md) pay off most.** The interview finds the
discriminating questions; the playbook keeps them after the expert moves on.
Each one moves a class of question from someone's inbox to self-service, and
incident records then show which outcomes fire. That evidence lets a team decide
where to fix the product instead of documenting around it, the same move
[learner task analysis](learner-task-analysis.md) makes for tutorials.

## How this applies to your role

This is the clearest form of leverage in the work: capture what individuals
know and turn it into self-service paths, so fewer people have to ask "how do
I…?".

The reason this needs a page of its own rather than being a kind of how-to is
that tribal knowledge is *conditional*. The expert does not know one procedure;
they know how to tell which of six situations they are in, and the
discriminating questions are the knowledge. Writing a linear how-to for each
branch loses the part that made the expert valuable, which is the routing.

It is also the output of [SME interviews](sme-interviews.md), which is why that
is the prerequisite rather than [information architecture](information-architecture.md). You cannot write the
branches without having asked somebody "how do you know which one it is?"

## The golden path

Write a decision guide as data, then validate its structure. About thirty-five
minutes.

Committed as `drills/playbook.py`, which is the complete version of what
follows: this page prints the playbook in full and the validator in fragments,
so the output below used to come from a `check_playbook.py` that appears
nowhere. A test asserts the drill still prints what this page quotes, and that
the playbook it validates is the one below.

**Step 1: the branches, as data**

The subject is a real one: an integration has failed and you have to work out
why. This is the shape of knowledge a Boomi or ETL engineer carries around in
their head.

````bash
mkdir -p playbook-demo && cd playbook-demo
cat > playbook.yaml <<'EOF'
name: Integration is failing
entry: symptom
nodes:
  symptom:
    ask: What does the failure look like?
    options:
      - {answer: No data arrived at all, go: check-trigger}
      - {answer: Some records missing, go: check-filter}
      - {answer: Wrong values in the data, go: check-mapping}
  check-trigger:
    ask: Did the schedule fire?
    options:
      - {answer: "No", do: fix-schedule}
      - {answer: "Yes", go: check-auth}
  check-auth:
    ask: Are the credentials current?
    options:
      - {answer: "No", do: rotate-credentials}
      - {answer: "Yes", do: escalate-platform}
  check-filter:
    ask: Does the filter reference a field that was renamed?
    options:
      - {answer: "Yes", do: fix-filter}
      - {answer: "No", do: escalate-platform}
  check-mapping:
    ask: Is a dynamic process property set where you expect?
    options:
      - {answer: "No", do: trace-dpp}
      - {answer: "Yes", do: escalate-platform}
outcomes:
  fix-schedule: Re-enable the schedule and note why it was off.
  rotate-credentials: Rotate the token, then re-run the failed window.
  fix-filter: Update the filter to the current field name.
  trace-dpp: Find every get and set of the property, then correct the source.
  escalate-platform: Hand to the platform team with the trace attached.
  orphaned-outcome: Nothing routes here.
EOF
````

Note the shape. Every node is a **question with discriminating answers**, and
every path terminates in an outcome that says what to do. `escalate-platform`
appears three times, which is correct: "I have ruled out what I can" is a
legitimate destination and a playbook that pretends otherwise sends people in
circles.

**Step 2: the five things that can be wrong with it**

```python
# every `go` and `do` target resolves, and no option goes nowhere
for nid, node in nodes.items():
    for opt in node["options"]:
        if "go" in opt and opt["go"] not in nodes:
            problems.append(f"{nid}: 'go: {opt['go']}' is not a node")
        if "do" in opt and opt["do"] not in outcomes:
            problems.append(f"{nid}: 'do: {opt['do']}' is not an outcome")
        if "go" not in opt and "do" not in opt:
            problems.append(f"{nid}: option {opt['answer']!r} goes nowhere")

# every outcome is reachable
reached = {o["do"] for n in nodes.values() for o in n["options"] if "do" in o}
for oid in outcomes:
    if oid not in reached:
        problems.append(f"outcome {oid!r}: nothing routes here")

# every node is reachable from the entry
reachable, frontier = {entry}, [entry]
while frontier:
    for opt in nodes[frontier.pop()]["options"]:
        if opt.get("go") in nodes and opt["go"] not in reachable:
            reachable.add(opt["go"])
            frontier.append(opt["go"])
for nid in nodes:
    if nid not in reachable:
        problems.append(f"node {nid!r}: unreachable from {entry!r}")

# no cycles, because a decision guide that loops never ends
```

The node-reachability check is the same defect as the outcome one, a level up,
and it is the likelier of the two in a guide that has been edited for a year. A
question nobody can reach is a branch of the expert's knowledge that has
quietly left the playbook, and it is harder to notice by reading than an
orphaned outcome, because an unreachable node is perfectly well-formed on its
own.

**Step 3: run it**

```bash
python3 drills/playbook.py   # the complete version, from a clone of this guide
```

```
PLAYBOOK  outcome 'orphaned-outcome': nothing routes here
FAIL: 5 nodes, 6 outcomes, 1 problem(s)
```

One finding, which is the deliberately planted orphan. Remove it:

```
ok: 5 nodes, 5 outcomes, 0 problem(s)
```

**Step 4: confirm each defect class is caught**

Inject the other four, one at a time, and print every finding each produces:

```
  dangling-go  a target that does not resolve
    check-trigger: 'go: check-athu' is not a node
    node 'check-auth': unreachable from 'symptom'
  cycle        a path that never ends
    cycle: symptom -> check-trigger -> check-auth -> symptom
  dead-end     an option with no next step
    check-trigger: option 'No' goes nowhere
    outcome 'fix-schedule': nothing routes here
  unreachable  a question nobody can get to
    node 'check-retry': unreachable from 'symptom'
```

Five classes, five catches. Each is a specific way a prose playbook fails
silently:

| Defect | What a reader experiences |
|---|---|
| Orphaned outcome | Advice nobody can reach; usually the most interesting advice |
| Unreachable node | A question that has silently left the guide, taking its branch with it |
| Dangling target | "See the authentication section", which does not exist |
| Cycle | Being sent back to a question already answered |
| Dead-end option | An answer with no next step, so the reader is stuck |

Every one of those exists in prose troubleshooting guides and none is
detectable by reading, because reading follows one path at a time and these are
properties of the whole graph.

### A findings count is not a defect count

Two of those four injections report two findings, and both second findings are
consequences of the first.

Removing the `do` from `check-trigger`'s first option leaves that option
dangling **and** orphans `fix-schedule`, because that option was the only route
to it. Mistyping the `go` target breaks that edge **and** strands `check-auth`,
which nothing else routes to.

So four injected defects produce six findings, and two of the six vanish when
the other four are fixed. That matters the moment anybody plans work from the
number: a graph validator reports symptoms, and in a graph one broken edge
produces as many symptoms as there are properties that depended on it. The
repair list is shorter than the findings list, always, and the only way to know
how much shorter is to fix one and re-run.

This page used to show a single line per class, which hid both cascades. The
block above is what the validator actually prints.

**What you built.** A decision guide whose structure is checkable, the knowledge
that the cycle in step 4 is the failure readers complain about without being
able to name, and a worked reason to distrust findings counts.

## Reference

### When a playbook is the right shape

| Use a playbook | Use something else |
|---|---|
| The answer depends on observable conditions | One procedure, one audience: a how-to |
| An expert routes before acting | The task is linear |
| Troubleshooting, triage, incident response | Explaining why something works: an explanation |
| "It depends" is the honest answer | There is a single best path: a [golden path](golden-paths.md) |
| Several paths converge on an escalation | Nobody ever needs to escalate |

### The questions that make it work

A playbook's quality is in its discriminating questions, and the test for each
one is whether a reader can answer it **without already knowing the diagnosis**.

| Good question | Bad question |
|---|---|
| "Did the schedule fire?" | "Is the trigger misconfigured?" |
| "Are the credentials current?" | "Is this an auth problem?" |
| "Is the property set where you expect?" | "Is the mapping wrong?" |

The bad column asks the reader to make the determination the playbook exists to
help them make. This is the single most common defect in hand-written
troubleshooting guides, and no validator catches it: it needs a reader who does
not already know the answer.

### Getting it out of somebody's head

| Technique | Produces |
|---|---|
| Watch them do it, and write down the questions they ask | The branch structure |
| Ask "how do you know it is that and not the other thing?" | The discriminating questions |
| Ask for the last five times they were wrong | The branches a confident expert omits |
| Ask what they check first and why | The entry node |
| Ask when they give up and escalate | The terminal outcomes |

The third row is the one that improves a playbook most. Experts narrate their
successful path and omit the branches they have learned to skip, and those
skipped branches are exactly where a newcomer gets lost.

### Playbook as data, and what it buys

| Output | From the same file |
|---|---|
| A rendered page | Generated, so prose and structure cannot disagree |
| Structural validation | The five checks above |
| An interactive widget | Optional; the data supports it |
| An [agent skill](agent-skills.md) | A model can walk the graph rather than guess |
| Coverage measurement | Which outcomes fire most, from incident records |

The last two are why this is worth the extra work. A playbook as prose is a
page; a playbook as data is something an assistant can traverse, and the
routing is the part an assistant is otherwise worst at.

### Keeping one honest

| Rule | Why |
|---|---|
| Every path terminates | Checked above |
| Escalation is a real outcome | Pretending otherwise sends people round again |
| Questions are observable, not diagnostic | See the table above |
| Review it after an incident it failed to cover | The missing branch is now known |
| Date the outcomes | "Rotate the token" changes when the auth system does |

## Building it for real

The golden path validates one small playbook, written by one person, that never
changes and is never used in anger. Real playbooks are written from several
experts, used under pressure, and go stale as systems change. These are the
questions a team has to answer, with the answer this guide would give.

**Format: data from the start, or prose first?** Start in data as soon as there
are more than three branches. Converting a long prose guide later means
rediscovering its structure, and the conversion is where its hidden dead ends
appear. Keep the data in the same repository as the docs, render the page from
it, and run the structural checks in [documentation CI](documentation-ci.md).

**Questions: how do you make sure each question is answerable?** Have someone
who does not know the system walk every branch against a real or recorded
failure, and rewrite any question they cannot answer from what they can observe.
Prefer questions with a command or a console location attached, so the reader
knows how to check. This is a review step, not a lint rule; put it on the [docs
review](docs-review.md) checklist.

**Freshness: how do you keep a playbook true as systems change?** Give each
playbook a named owner on the team that runs the system, date every outcome, and
review after any incident it failed to cover. Link playbooks from the alerts
that should trigger them, so a stale one is found by the next responder instead
of by a reader months later. [Freshness monitoring](freshness-monitoring.md) can
flag playbooks whose dates pass a threshold.

**Escalation: when should a playbook stop and hand off?** As soon as the reader
has ruled out what they can check safely, and always before any irreversible
action. Make escalation a real outcome with a named team, the channel to use and
the evidence to attach. A playbook that never escalates sends people back around
the loop, which wastes the time it was meant to save.

**Permissions: what if a branch needs access the reader lacks?** State the
access a branch needs at the node where it is needed, and route readers without
it to escalation rather than to a step they cannot perform. Never put
credentials, internal hostnames that should not be public, or bypass procedures
in a playbook published outside the team. [Security
documentation](security-documentation.md) covers what to keep internal.

**Automation: should the steps become scripts?** Automate the diagnostic checks
first, where a script can answer a question faster and more reliably than a
person. Automate fixes only once an outcome has fired often and its fix has
proved safe. Keep the playbook as the map either way, so humans and the
automation share one model of the routing.

**Agents: should an assistant walk the playbook?** Yes, for diagnosis, from the
same data file the page is rendered from. Let the assistant ask the questions
and report the outcome, and keep humans on the actions that change production.
Evaluate it against recorded incidents with [output
evaluation](output-evaluation.md) before relying on it.

**Evidence: how do you know a playbook works?** Record which outcome each use
reached, from incident tickets or the widget, and compare with the actual
resolution. Branches that never fire are candidates for removal; outcomes that
are often wrong need a better question upstream. Repeat questions in support
channels, covered by [repeat questions](repeat-questions.md), show where a
playbook is missing entirely.

## Explaining it to your team

**Lead with the routing.** "Tribal knowledge is conditional. The expert does
not know one procedure, they know how to tell which of six situations they are
in, and the discriminating questions are the actual knowledge. A linear how-to
per branch loses exactly that, which is why these are decision guides and not
tutorials."

**The follow-up is how you keep one correct**, and the answer is to write the
branches as data and validate the graph: no dangling targets, no cycles, no
dead-end options, no orphaned outcomes, no unreachable nodes. Five checks that
catch failures no
amount of reading will, because reading follows one path and these are
properties of the whole structure.

**The tradeoff to name.** A playbook as data costs you a generator and a
validator, and it makes casual editing harder: a contributor who wants to add a
sentence now has to understand a schema. On a guide with four branches that is
not worth it, and prose with a diagram is the better answer. It starts paying
when the graph is big enough that nobody can hold it in their head, which is
roughly the point at which it also stops being maintainable as prose.

**One sharper point.** The quality of a playbook is entirely in whether its
questions can be answered by someone who does not already know the answer.
"Is the trigger misconfigured?" is useless and extremely common; "Did the
schedule fire?" is useful. No validator catches that, which is why these need
testing with a reader who is genuinely stuck rather than review by the expert
who wrote them.

## Putting it into practice

**The work product.** A playbook for something you actually know, as data, with the
five structural checks and a rendered page from the same source.

**Three things to do, in order:**

1. Run the golden path. Step 4 is worth doing in full, because the cycle
   finding is the reader complaint you have probably received without
   recognizing it.
2. Take the thing colleagues ask you most often and write its branches. Not the
   procedure, the questions.
3. Give it to someone who does not know the answer and watch where they stop.
   That is the diagnostic-question defect, and it is the only way to find it.

**How to tell it is working.** The validator above is
committed as `drills/playbook.py`, which the [demonstrated](../demonstrated.md)
page records as a full demonstration, and it runs, and the honest limit is that it checks structure only: it proves
every path ends somewhere, and it cannot tell you whether the questions are
answerable. Being clear about which half a tool covers is the point.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Introduction](https://sre.google/sre-book/introduction/), Benjamin Treynor
  Sloss, in *Site Reliability Engineering*, Google, 2017. The chapter that makes
  the case for recording responses ahead of time in playbooks, with the estimate
  of the improvement in repair time.
- [OPS07-BP04 Use playbooks to investigate
  issues](https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/ops_ready_to_support_use_playbooks.html),
  AWS Well-Architected Framework. A concise practice guide that separates
  investigation playbooks from resolution runbooks and includes a template. AWS
  now marks this page as historical reference, but the guidance is still a clear
  model.
- [Incident Response
  Guide](https://docs.pagerduty.com/ops-guides/incident-response-guide),
  PagerDuty. A public, condensed version of an operations team's own incident
  process, covering roles, severity levels and postmortems. Useful for seeing
  where playbooks sit within a whole response.
- [Flowcharts Syntax](https://mermaid.js.org/syntax/flowchart.html), Mermaid.
  The documentation for writing flowcharts, including decision nodes, as text.
  The quickest way to put a playbook's structure into a pull request before
  moving it to data.

## Related

- [Extracting tribal knowledge](sme-interviews.md), where the branches come from
- [Knowledge architecture](knowledge-architecture.md), the graph shapes compared
- [Agent skills and context kits](agent-skills.md), where a traversable playbook pays off
- [Golden paths](golden-paths.md), the opposite shape for a different problem
