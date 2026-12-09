---
title: Ephemeral lab environments
summary: Provisioning a real environment for each lab run, asserting on what happened, and proving the teardown left nothing behind.
description: Provisioning a real environment for each lab run, asserting on what happened, and proving the teardown left nothing behind.
diataxis: explanation
audience: developer
concept: ephemeral-environments
tags: [gp, supporting]
---

# Ephemeral lab environments

*Provisioning a real environment for each lab run, asserting on what happened, and proving the teardown left nothing behind.*

`supporting` · difficulty 3 · 6h

> Standing up a real cloud environment for every lab run, checking the lab against it, and proving the teardown left nothing running.

!!! warning "One lab, one account, a young record"
    The lifecycle on this page was demonstrated by [coldlab](https://github.com/johnallred/coldlab), which runs one lab against one personal AWS account. Its record is `health/health.jsonl`, which grows with every run, and its summary is generated into `health/HEALTH.md`; every figure below names the run it was read at. Cost per run was measured once, on 2026-11-23, from usage times published prices rather than from a bill, and carries the caveats given with it. Account vending, a catalog of labs, multiple regions and the rest of what coldlab's README lists under "What it deliberately does not prove" are described here and were not built. The drill runs offline on a dated copy of the record; it does not touch AWS.

**Prerequisites:** [Reproducible environments](reproducible-environments.md), [Cold-start testing](coldstart-testing.md)

**Leads to:** [Lab publishing pipelines](lab-publishing.md), [Learner sandbox guardrails](learner-sandbox-guardrails.md)

## What it is

A lab that runs against real infrastructure, tested the way a learner meets it:
provision a fresh environment, run the lab's own steps, assert on what the
cloud actually did, tear the environment down, and then prove the teardown
worked. Every run starts from nothing and ends with nothing.

Two things make it more than a container test. The environment is real, so it
costs money while it exists and behaves with the eventual consistency real
services have. And teardown is not a cleanup step, it is an assertion: a run
that passed every lab check and left a resource behind has failed.

## Overview

A hands-on lab that touches a cloud service makes a promise the documentation
cannot keep by itself: that the steps, typed today, in an account like the
learner's, still work. Services change defaults, quotas tighten and
organizations add policies, and none of that shows up as an edit to the lab. An
ephemeral lab environment is the test that keeps the promise honest. It creates
a real environment for one run, runs the lab in it, checks what the cloud
actually did, removes everything and proves the removal worked.

**The idea comes from software delivery, not from training.** Engineering teams
have long built short-lived environments for each pull request or test run,
because a shared staging environment collects drift and state from everyone who
uses it. [Preview deployments](preview-deployments.md) apply the same habit to
documentation sites. Labs inherit it with one difference that changes the
design: the thing under test is a set of instructions for a person, so the
harness has to run those instructions rather than its own idea of what the lab
does.

**The lifecycle has six parts, and the last two carry the weight.**
Provisioning, running and asserting look like any integration test. Teardown and
verification are where lab environments differ, because a resource left behind
keeps costing money after the run reports success. That is why this page treats
teardown as an assertion that can fail a run, and why verification checks each
candidate resource with the service that owns it rather than trusting a tag
index. The Resource Groups Tagging API, for example, documents that it returns
resources that are tagged or were previously tagged, and it never sees untagged
ones. A record of every run, appended and never rewritten, turns single results
into a pass rate, a duration and a list of unreliable checks.

**The isolation boundary is the main design choice.** The lightest option, the
one this page demonstrates, isolates runs inside one account by stack name and
tags. The heavier option gives each run or each learner its own account,
provisioned through the organization and closed or reused afterward; AWS Control
Tower's Account Factory is one documented way to do that. Account-per-run gives
stronger isolation and simpler cleanup, since closing an account removes
everything in it, at the cost of organization-level access and slower
provisioning. A warm, long-lived environment reset between runs is the third
option, and it is cheaper in time while giving up the teardown check, as the
tradeoff below explains.

**Compared with the alternatives, the cost is real and usually small.** A
container or an emulator can test a lab's logic without an account, which is
what [cold-start testing](coldstart-testing.md) does well. It cannot tell you
that a managed service changed its behavior, that a policy now refuses a deploy,
or that a resource outlives its stack. Running a lab by hand before each
workshop catches the same things once, and leaves no record of how often they
happen.

**The limits are coverage, access and time.** A harness only verifies resources
it knows how to ask about, so each new resource kind needs a resolver, and an
unresolved one has to be reported as unknown. Billing attribution often needs
the management account, which the team running labs rarely owns. And because
cost follows how long a stack exists, a large catalog turns into a scheduling
problem before it turns into a budget one.

**For documentation work, this is how a lab earns a claim of "tested".** The
record says when the lab last worked and how often, in terms a reviewer can
check, and the lab document stays the source of the steps. It feeds [lab
publishing](lab-publishing.md), which decides what ships, and it depends on
[learner sandbox guardrails](learner-sandbox-guardrails.md) once learners rather
than a harness are the ones provisioning environments.

## How this applies to your role

This matters because hands-on labs are only as good as the account they run in, and labs
against cloud services rot without anyone editing them. A service changes a
default, a quota tightens, an organization adds a policy, and the lab that
worked at launch fails on step four for every learner who tries it.

On a Tuesday it looks like this. A workshop is on Thursday. The lab passed
when it was written, and nobody has run it since. You run it by hand, it
works, and you call it ready. On Thursday forty people provision forty
environments, two of the steps behave differently from your run because a
queue answered a short poll with nothing, and one environment never tears down
because a resource outside the stack kept it alive. The first you hear of the
leak is the bill.

The answer is to run the lab on a schedule, record every run, and read the
record. A lab that passes once tells you it can work. A lab with a record
tells you how often it works, how long it takes, and which check is unreliable.

## The golden path

Read a lab's health record, size what a nightly catalog would cost,
and verify a teardown against the services rather than against a tag index.
About thirty minutes.

The analysis is committed as `drills/lab_lifecycle.py`, which holds the three
files below and a test that keeps them identical to this page. The runs and
checks are coldlab's `health/health.jsonl` as of 2026-11-24T00:01Z, reshaped
into two tables, with durations rounded and errors summarized. The teardown
rows are illustrative except the event source mapping, which is the case
coldlab met on its first real teardown.

**Step 1: the runs and their checks**

Each run provisions the stack, runs the steps a student is told to type,
asserts on the result and tears down. `P` and `F` are a check's result in that
run; `-` means the check did not run, because the run stopped first. Gating
checks set the exit code; advisory ones are recorded but do not.

```bash
mkdir -p lab-drill && cd lab-drill
cat > runs.csv <<'DATA'
run,seconds,passed,stopped_by
2026-11-19T23:00Z,19,no,deploy refused by an organisation policy
2026-11-23T21:22Z,398,no,lab step exited 1 (aws s3 ls on an empty prefix)
2026-11-23T21:31Z,492,yes,-
2026-11-23T21:49Z,453,yes,-
2026-11-23T23:53Z,478,yes,-
DATA
cat > checks.csv <<'DATA'
check,gating,r1,r2,r3,r4,r5
run.completed,yes,-,F,P,P,P
dlq.depth,yes,-,-,P,P,P
dlq.receive_count_at_least_max_plus_one,yes,-,-,P,P,P
dlq.receive_count_exact,no,-,-,F,-,-
dlq.receive_count_in_observed_set,no,-,-,-,P,P
dlq.sent_timestamp_preserved,yes,-,-,P,P,P
bucket.failing_file_absent,yes,-,-,P,P,P
bucket.success_file_present,yes,-,-,P,P,P
timing.redrive_within_tolerance,no,-,-,P,P,P
teardown.stack_deleted,yes,P,P,P,P,P
teardown.no_leaks,yes,P,P,P,P,P
teardown.all_tagged_resolved,yes,P,P,P,P,P
DATA
```

**Step 2: what the tag query found after a teardown**

The tagging API listed these ARNs after the stack was deleted. The second
column is the exit code of the command that asks the owning service whether
the resource still exists: zero means it does, non-zero means it does not, and
`-` means there is no command for that kind of resource.

```bash
cat > teardown.csv <<'DATA'
arn,describe_exit
arn:aws:cloudformation:us-east-2:111122223333:stack/ColdlabSqsRetry/1a2b3c,254
arn:aws:lambda:us-east-2:111122223333:event-source-mapping:6f1e2a9c,254
arn:aws:logs:us-east-2:111122223333:log-group:/aws/lambda/ColdlabWorker,0
arn:aws:states:us-east-2:111122223333:stateMachine:ColdlabRetry,-
DATA
curl -sO https://raw.githubusercontent.com/johnallred/fieldguide/main/drills/lab_lifecycle.py
```

**Step 3: run the report**

```bash
python3 lab_lifecycle.py runs.csv checks.csv teardown.csv
```

```
step 1: what the record says
  runs 5, passed 3 (60%)
  failed 2026-11-19T23:00Z after 19s: deploy refused by an organisation policy
  failed 2026-11-23T21:22Z after 398s: lab step exited 1 (aws s3 ls on an empty prefix)
  flaky: run.completed (1 of 4 runs failed)
  advisory, failed every time it ran, never decided a run: dlq.receive_count_exact
  median duration: 453s over all runs, 478s over full lifecycles

step 2: what a nightly catalogue costs in time
  200 labs x 478s = 26.6 hours, one after another
  to finish in 4 hours: 7 labs running at once

step 3: is anything left?
  stack/ColdlabSqsRetry/1a2b3c                  gone: its service says so, the index was stale
  event-source-mapping:6f1e2a9c                 gone: its service says so, the index was stale
  log-group:/aws/lambda/ColdlabWorker           LEAK: its service still describes it
  stateMachine:ColdlabRetry                     unresolved: nothing here can ask its service

  tag query alone would report: 4 leftover resource(s)
  PASS  teardown.stack_deleted
  FAIL  teardown.no_leaks  (log-group:/aws/lambda/ColdlabWorker)
  FAIL  teardown.all_tagged_resolved  (stateMachine:ColdlabRetry)
```

It exits 1, because two of the three teardown checks failed.

**Step 4: read the record**

In this snapshot, two of five runs failed, and neither failure was the lab
being wrong. The
first stopped at deploy, nineteen seconds in, because an organization policy
refused a check the deploy tool makes, so every teardown check is green and
nothing else ran. A run that fails before the lab starts is a fact about the
account, and it belongs in the record as much as a lab failure does.

The second is the useful one. `run.completed` is flaky: it failed once and
passed three times. In coldlab that was a real defect, not noise. The lab tells
the student to list an S3 prefix to confirm a file never landed, and
`aws s3 ls` exits 1 when the prefix is empty, which is the success case. The
harness treated every non-zero exit as failure. The fix was to let the lab
document declare the exit code each step expects. A flaky check is the record
pointing at an assumption someone got wrong.

`dlq.receive_count_exact` failed the only time it ran, and the run still
passed, because it was advisory. That is the mechanism working: the receive
count was 5 on the hand run and 4 on the automated ones, so an exact value was
never a real expectation. It was retired in favor of a floor, which gates,
and the values ever seen, `[5, 4]`, became a drift detector that flags a new
one without failing the run.

**Step 5: size a catalog, in time and then in money**

In this snapshot the median over all runs is 453 seconds, the figure
coldlab's generated summary showed after the run of 2026-11-23T23:53Z; the
median over runs that went the whole way is 478. Use the second for planning,
because failed runs are short, and recompute both from the record rather than
copying either. Two hundred labs is 26.6 hours
run one after another, so the first decision a catalog forces is concurrency,
not cost: seven at once to fit a four-hour window, and seven at once means
seven stacks, seven sets of quotas and seven teardowns in flight.

Then cost, in four parts: what the resources cost, what the CI costs, which
dominates, and where that says to spend effort. coldlab's README section "What
a run costs" measured it on 2026-11-23 from four recorded runs.

- **Resources.** Lambda compute and requests plus SQS requests came to about
  $0.00003 a run.
- **CI.** The same run took 8.5 minutes of a Linux 2-core [GitHub-hosted](github-actions.md)
  runner, at $0.006 a minute: $0.051.
- **Which dominates.** The runner, by about seventeen hundred times. At two
  hundred labs a night that is roughly $0.18 a month of AWS against $306 a
  month of CI, and on public repositories the CI line is zero, because standard
  runners are free there.
- **Where to spend effort.** Not on the lab's infrastructure, which is close to
  free, but on duration: the wall clock is the bill, and on a public repository
  it is the only bill. Measured in runner minutes, two hundred labs is about 28
  hours a night, a little more than the 26.6 above because the runner also
  spends time setting up the job.

Why it tracks duration: of the roughly 78 SQS requests a run makes that
CloudWatch counts, 68 are empty receives, the event source mapping polling an
empty queue for as long as the stack exists. The lab itself sends two messages.
Resource cost follows stack lifetime, not lab activity, and so do runner
minutes.

The caveats travel with the figures. The AWS lines are measured usage
multiplied by published unit prices, not a bill. The Lambda rates come from
worked examples on AWS's pricing page, which are stated for N. Virginia rather
than Ohio, where the lab runs, because the page's rate tables did not render.
The SQS rate is the one coldlab used, and its published table did not render
either, so treat that line as approximate. None of this moves the conclusion,
because the gap is three orders of magnitude. If you quote one thing, quote the
ratio.

**Step 6: read the teardown three ways**

The tag query alone reports four leftover resources. Two of them are gone: the
index was stale, which is exactly what coldlab measured when the tag query
listed an event source mapping that Lambda said did not exist. One is a real
leak, the only line that costs money. One cannot be checked at all, and is
reported as unresolved rather than as clean, because "I could not check" is
not "it is gone".

**What you built.** A reading of a lab's record that separates account
failures from lab failures, a flaky check traced to its cause, a catalog sized
in hours, and a teardown verdict that a tag index cannot fool.

## Reference

### The lifecycle

| Phase | What it does | What can go wrong |
|---|---|---|
| Provision | Deploy a fresh stack, named and tagged for this run | Policy denials, quotas, a region default that is not the one you meant |
| Run | Execute the steps the learner is told to type, from the lab document | A step whose non-zero exit means success, eventual consistency |
| Assert | Compare what happened with recorded expectations | Expectations guessed rather than measured |
| Tear down | Delete the stack in a `finally` block | A crash, timeout or kill before cleanup runs |
| Verify | Prove nothing is left | A stale index, untagged resources, resources outside the stack |
| Record | Append the run to a history | Nothing, if it is append-only and committed |

### Teardown is three checks

| Check | Catches | Misses |
|---|---|---|
| The stack is gone | Anything the stack owns that failed to delete | Resources created outside the stack |
| No tagged resource survives, after resolving each ARN | Leaks outside the stack that carry the run's tags | Resources that carry no tags |
| Every tagged ARN was resolved | Resource kinds nobody wrote a resolver for | Nothing; that is its job |

Neither of the first two is enough. In coldlab, 8 of the stack's 15 resources
carry the lab tags, because generated policies and the S3 auto-delete
provider do not, so the tag check alone misses seven of them, and the stack check misses
anything created outside it.

### Classifying a failure

Give every failed run one label, so the record shows patterns rather than a
list of red runs. The owner column is who acts first.

| Class | Typical sign in the record | Owner | Fix |
|---|---|---|---|
| Content bug | Fails at the same step on every run since a lab change | Lab author | Correct the lab; ship a new version |
| Environment change | Fails with no lab change, often in several labs at once | Platform team | Fix the shared template or dependency; ship new versions in bulk |
| Account or policy | Fails before any lab check runs | Platform team | Fix the account; the lab is not at fault |
| Quota or capacity | Fails in some regions or at some times, passes later | Platform team, with the account owner | Raise the limit, spread runs, or add a fallback region |
| Flaky check | Passes and fails on identical content | Lab author | Find the unexamined assumption: timing, consistency or an exit code |
| Checker defect | Passes on a broken lab or fails on a working one | Lab author | Repair the check and add a case that would have caught it |

Two patterns are worth reading before any pass rate. A check that sometimes
fails is an assumption nobody examined, and an advisory check that disagrees
with itself means the expectation was never a single value. A checker that
passes on the untouched lab cannot fail at all, which is why [lab code
review](lab-code-review.md) runs it there.

### Claims generated from the record

An observation belongs in the record. Only a value something asserts against
belongs in a file beside the code. coldlab keeps the receive counts ever seen,
`[5, 4]`, in `expected.yaml`, because the harness reads that set as its drift
detector: it is an expectation. Redrive timings are observations, recorded per
run in `health/health.jsonl`, and `expected.yaml` now points there instead of
listing them.

It learned that the usual way. A hand-kept list of redrive timings went stale
within three runs, disagreeing with the record it copied, and the README said
there was no nightly run for a while after there was one. Neither was a cloud
failure. Both were a claim maintained by hand next to a system that already
knew the answer. A lab environment's health claims should be generated from
its records, because a hand-maintained claim about an automated system rots at
the speed the system runs. This page follows the same rule: its figures name
the run they were read at.

### What a catalog in production adds

| Here | In production |
|---|---|
| One personal account, isolated by stack name and tag | A throwaway account per learner or per run, provisioned through the organization and closed afterward |
| One lab | A catalog, run concurrently in a window |
| One region | The [regions learners use](isolated-region-labs.md) |
| Cost from usage times published prices | Cost attributed per lab by cost allocation tags, activated in the management account |

### Why the bill could not answer

Two reasons, and the second is the one that carries over. Free tier absorbs a
run at this volume, so a personal account bills a catalog at nothing. And
coldlab's account is a linked account in an AWS Organization, where
`aws ce update-cost-allocation-tags-status` is refused: activating a cost
allocation tag needs the management account. coldlab tags every resource it
creates and still gets no cost attribution. The team that runs labs is usually
not the team that owns the management account, so "tag everything and read
Cost Explorer" is advice that fails in the common case. Usage from CloudWatch,
which is attributable by resource name and needs no billing access, multiplied
by published prices, is what works.

AWS calls its account-provisioning service Account Factory, part of Control
Tower: it provisions member accounts in an organization and can close or
repurpose them. coldlab does not use it, and nothing on this page shows it
working.

### Sources

Opened and checked on 2026-11-23, all in the coldlab repository:

- [`README.md`](https://github.com/johnallred/coldlab/blob/main/README.md): the `finally` teardown, the five measured behaviors, gating and advisory checks, and "What a run costs": the per-run figures, the method and why the bill could not be used. Its section "What it deliberately does not prove" covers account vending, one lab rather than a catalog, and a single region and account.
- [`health/HEALTH.md`](https://github.com/johnallred/coldlab/blob/main/health/HEALTH.md): the generated summary (runs, pass rate, median duration, flaky checks), current as of its last run.
- [`lab/sqs-retry/expected.yaml`](https://github.com/johnallred/coldlab/blob/main/lab/sqs-retry/expected.yaml): the stale tag index, the two required teardown checks and 8 of 15 resources tagged. It keeps `receive_count_observed` as an expectation and leaves redrive observations to the record.
- [`harness/arns.py`](https://github.com/johnallred/coldlab/blob/main/harness/arns.py) and [`harness/checks.py`](https://github.com/johnallred/coldlab/blob/main/harness/checks.py): resolution of each ARN against its service, and the three teardown checks.
- [`health/health.jsonl`](https://github.com/johnallred/coldlab/blob/main/health/health.jsonl): the five run records this drill reshapes.

And outside sources, opened the same day:

- AWS, [Provision and manage accounts with Account Factory](https://docs.aws.amazon.com/controltower/latest/userguide/account-factory.html), AWS Control Tower User Guide.
- AWS, [AWS Lambda pricing](https://aws.amazon.com/lambda/pricing/): the $0.0000166667 per GB-second and $0.20 per million requests rates appear in worked examples stated for N. Virginia; the rate table did not render.
- AWS, [Amazon SQS pricing](https://aws.amazon.com/sqs/pricing/): the request-tier table did not render, so the SQS rate was not checked here.
- GitHub, [Actions runner pricing](https://docs.github.com/en/billing/reference/actions-runner-pricing): $0.006 a minute for a standard Linux 2-core runner; and [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions): standard runners in public repositories are free.

## Building it for real

The golden path reads a record that already exists, for one lab in one account
and one region, and checks a teardown from a fixed list. In production the
harness runs a catalog on a schedule, in accounts someone else administers,
against services that change without notice. These are the questions that decide
whether it holds up, with the answer this guide would give.

**Isolation: one account with tags, or an account per run?** Start with one
dedicated account isolated by stack name and tags, and move to an account per
run once labs run concurrently or create resources outside a stack. Account
vending through the organization costs setup effort and an administrator's
cooperation, and it is the only design where closing the account is a complete
teardown.

**Teardown failures: what happens when delete fails?** Fail the run, record the
stack status, and retry the delete once from a separate cleanup job.
CloudFormation can leave a stack in a delete-failed state or skip resources a
deletion policy retains, so never treat a finished delete call as proof; run the
three verification checks after every attempt.

**Orphans: what catches resources the run never recorded?** A scheduled sweep,
separate from the lab runs, that lists everything in the lab accounts older than
a few hours and reports it. Use a dedicated tool such as aws-nuke only in
accounts that exist for labs and nothing else, with an explicit account
allowlist. Never point a bulk-delete tool at an account that holds anything you
would miss.

**Scheduling: how often should each lab run?** Nightly for labs used in the next
month, weekly for the rest, and always before a [workshop](workshops.md) or a
release. Stagger runs so concurrency stays within your quotas. A lab that has
not run since its last change should be marked untested in [lab
publishing](lab-publishing.md) rather than shown as passing.

**Expectations: where do expected values come from?** From measured runs, not
from the author's guess. Add a new check as advisory, let it collect values
across several runs, then promote it to gating with a floor or a set rather than
an exact number. Keep observations in the record and only asserted values in the
expectations file.

**Monitoring: who reads the record, and what pages someone?** Two tiers. Page
the owner for two things only: a gating failure on a lab scheduled for delivery,
and any teardown failure, because one hurts learners soon and the other costs
money now. Everything else goes to a digest the owner reads daily or weekly.
It lists two failures in a row on any lab, a run that did not happen in its
window, runs getting steadily slower and the same step failing across several
labs. It also carries falling completion or rising help requests from learners. Generate the summary from the
record on every run, and read flaky checks before the pass rate; see
[freshness monitoring](freshness-monitoring.md). Group digest items by cause,
so one retiring runtime is one item listing every lab it affects.

**Retries: should a failed run be retried before anyone is told?** Only for a
check marked as timing-sensitive, and then once, with the retry recorded beside
the failure. Every other failure is evidence and stands. A harness that retries
everything turns a flaky check into a hidden one, and a hidden flaky check is
the one that fails during a class.

**Outside changes: how do you hear about a break before a run finds it?** Keep
an inventory of what each lab depends on (runtimes, images, roles, services and
regions) in its [metadata](metadata.md) or a manifest, and compare it with
deprecation notices on a schedule. AWS notifies accounts at least 180 days
before a Lambda runtime is deprecated, through email, the Health Dashboard and
Trusted Advisor, and AWS Health events can be delivered through EventBridge, so
the comparison can run on the notice rather than on someone reading email. A
notice then becomes a query that names every affected lab and its owner, and
the fixes can ship together before the first run fails.

**Learners: what does learner data add to the record?** The cases a passing run
cannot see. Join each lab's run results with what learners do: completion by
step, time per step against the lab's stated duration, repeated retries of one
step and help requests by step. The two disagreements are the useful cases. A
lab that passes its runs while learners stall is a content or clarity problem
the harness cannot see; a lab that fails its runs while learners finish it is a
harness, checker or environment problem. Each gets an owner, and
[docs analytics](docs-analytics.md) covers collecting the learner side without
keeping more than it needs.

**Cost: how do you keep the bill from surprising anyone?** Measure cost per run
from usage and published prices, set a budget alert on each lab account, and
watch duration, because stack lifetime drives both resource and runner cost. If
the platform team can activate cost allocation tags, use them; if not, attribute
by resource name from metrics, as this page does.

**Ownership: who fixes a failing lab?** The lab's author or a named owner, not
the platform team. The platform team owns the harness, the accounts and the
resolvers; the content owner owns the steps and the expectations. Put the owner
in the lab's [metadata](metadata.md) so a failure routes to a person.

## Explaining it to your team

**How to explain it.** Lead with the record, not the harness, and say which
run you read it at. At the snapshot on this page that sounded like: "As of last
night's run, the lab has run five times and three passed. One failure was the
account refusing the deploy, and one was a bug in how we read an exit code,
which is fixed. A full run takes about eight minutes. Teardown is checked three
ways on every run and has not left anything behind." Next month the numbers
change and the shape of the sentence does not.

**The follow-up is usually "why not just check the tags?".** Because the tag
index is eventually consistent and incomplete. It reported a resource that had
already been deleted, and it never sees the untagged half of the stack. A leak
detector that cries wolf gets ignored, and then the real leak is ignored with
it, so every ARN the index returns is checked against the service that owns it.

**The tradeoff to name.** Most of a run is `cdk deploy` and `cdk destroy`,
so the obvious saving is a warm stack, reset between runs. It would cut the
dominant cost, runner time, and it would delete the check that found the stale
tag index, because a stack that is never destroyed has no teardown to verify.
coldlab keeps deploy and destroy per run, deliberately. Present it as a
decision with a cost on both sides rather than as an optimization, because
asking for teardown as an assertion and for a low cost per run is exactly where
the two pull apart. Separately: a handful of runs proves the loop closes and
says nothing yet about reliability, so do not promise a flake rate until the
record holds enough runs to state one.

**One sharper point.** The lab document should be the step list. When the
harness runs the commands a student is told to type, instead of its own copy
of them, the test cannot drift from the lab, and a step that only works on the
author's machine fails in the record before it fails in a workshop.

## Putting it into practice

**The work product.** A harness that provisions, runs, asserts, tears down
and verifies one lab, an append-only health record, and a generated summary
that says how often the lab passes and how long it takes.

**Three things to do, in order:**

1. Run the golden path, then pick the one lab in your catalog that runs
   against a cloud service and write down every assumption its steps make
   about timing, exit codes and defaults.
2. Make teardown run in a `finally` block and add the three teardown checks,
   with a resolver for each kind of resource the lab creates. An ARN with no
   resolver fails the run until someone writes one.
3. Schedule the lab nightly, append every run to a committed record, and read
   the flaky checks before reading the pass rate.

**How to tell it is working.** The drill above runs in this guide's test suite
and its output is the output quoted here. The lifecycle itself runs in coldlab
against a real account, with one lab, a young record and one cost measurement,
so the [demonstrated](../demonstrated.md) page records the concept as partial.
In your own work, the sign is that a lab breaks in the record before it breaks
in front of learners, and that nobody has opened the billing console to find
a leak.

## Further reading

Each source was opened and checked on 30 November 2026, except the last two,
checked on 9 December 2026.

- [Provision and manage accounts with Account
  Factory](https://docs.aws.amazon.com/controltower/latest/userguide/account-factory.html),
  AWS Control Tower User Guide, Amazon Web Services, undated. How member
  accounts are provisioned in a landing zone, and how they are updated, closed
  or recycled. Read it before proposing an account per run.
- [Delete a stack from the CloudFormation
  console](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/cfn-console-delete-stack.html),
  AWS CloudFormation User Guide, Amazon Web Services, undated. What a stack
  delete removes, what a deletion policy retains, and how to handle a stack
  stuck in a failed delete. The source for why a delete call is not proof.

- [GetResources](https://docs.aws.amazon.com/resourcegroupstagging/latest/APIReference/API_GetResources.html),
  Resource Groups Tagging API Reference, Amazon Web Services, undated. The tag
  query a teardown check usually starts from, including its note that it returns
  previously tagged resources and never untagged ones.

- [aws-nuke](https://github.com/ekristen/aws-nuke), ekristen on GitHub,
  undated. A maintained fork of the original rebuy-de tool that removes
  all resources from an AWS account. Useful as an orphan sweep in lab-only
  accounts, and a reminder of why such tools need guardrails.

- [Runtime deprecation](https://docs.aws.amazon.com/lambda/latest/dg/runtime-support-policy.html),
  AWS Lambda Developer Guide. The notice period, what changes at deprecation and
  when function creation and updates are blocked: the dates a dependency
  inventory is compared against.
- [What is AWS Health?](https://docs.aws.amazon.com/health/latest/ug/what-is-aws-health.html),
  AWS Health User Guide. Account events for service changes and planned
  activities, delivered through EventBridge, which is how a deprecation notice
  can trigger the inventory check.

## Related

- [Reproducible environments](reproducible-environments.md), the same idea for a local machine
- [Cold-start testing](coldstart-testing.md), testing from nothing, without a cloud account
- [Workshops and hands-on labs](workshops.md), where these environments are used
- [Documentation CI](documentation-ci.md), where a scheduled run like this one lives
- [Code-sample validation](code-sample-validation.md), the same assertion habit applied to samples
- [Lab failures in a live class](lab-incidents.md), the response when a failure reaches a class before the record catches it
