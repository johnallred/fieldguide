---
title: Lab failures in a live class
summary: When a lab fails for a whole class mid-session, scope it before guessing a cause, keep the class moving with a workaround, fix through the pipeline, and make sure the same failure cannot reach a class unnoticed again.
description: When a lab fails for a whole class mid-session, scope it before guessing a cause, keep the class moving with a workaround, fix through the pipeline, and make sure the same failure cannot reach a class unnoticed again.
diataxis: explanation
audience: developer
concept: lab-incidents
tags: [qa, supporting]
---

# Lab failures in a live class

*When a lab fails for a whole class mid-session, scope it before guessing a cause, keep the class moving with a workaround, fix through the pipeline, and make sure the same failure cannot reach a class unnoticed again.*

`supporting` · difficulty 2 · 3h

> Getting a class moving again when a lab fails during a live session, then making sure the same failure cannot reach a class unnoticed again.

**Prerequisites:** [Lab publishing pipelines](lab-publishing.md)

## What it is

The response when an instructor reports that a step of a hands-on lab is
failing for the class in front of them. It has five parts in a fixed order:
find the scope, keep the class moving, find the cause, fix it through the
[publishing pipeline](lab-publishing.md), and change something so the same
failure is caught before the next class meets it.

The order matters because the class is a clock. Every minute the room waits
costs every learner in it, so a workaround comes before a diagnosis, and the
diagnosis starts from the evidence that is quickest to read.

## Overview

A lab that fails for one learner is a support ticket. A lab that fails for a
room of thirty, with an instructor watching the time, is an incident, and it
needs the habits teams use for incidents in software operations rather than
the habits of a help desk.

**The practices come from site reliability engineering.** Google's chapter on
managing incidents separates the roles in a response, so that one person holds
the overall picture, one works on the fix and one handles communication, and
keeps a live incident document that becomes the record afterward. It also says
to declare an incident early, for example when a second team must be involved
or when the problem is visible to the people the system serves. A failing lab
in a live class meets the second test by definition. PagerDuty's published
incident response guide uses the same structure, with an incident commander, a
scribe and liaisons for customers and internal teams. A small lab team will not
staff every role, but it should still name one person the instructor talks to.

**Scope comes before cause.** Whether a failure hits the whole class or some of
it, one region or several, the current version or an older one, narrows the
search more than any log line. A whole class failing at one step points at the
lab or its environment. Some learners failing points at limits that only bite
at class size, or at something about those learners' setup. One class failing
while the scheduled [health run](ephemeral-environments.md) passes points at
something the health run does not exercise.

**The workaround runs alongside the diagnosis, not after it.** The instructor
needs a way to keep teaching within minutes: a checkpoint environment that
starts after the broken step, a command to paste, a recorded demonstration, or
a different activity for the time left. Preparing those in advance is most of
what makes the first five minutes calm.

**The fix is one of three, and the pipeline already decides which.** If the
failure began with a new version and the previous one still passes, roll back.
If the content did not change, the environment did, and the fix goes forward as
a new version. If the lab is sound and the account is not, fix the environment.
The [roll back or fix forward](lab-publishing.md#roll-back-or-fix-forward)
table on the publishing page makes this decision from the version history, and
this page relies on it rather than repeating it.

**A health run can pass while a class fails.** The health run and the learner
do not always take the same path. AWS's Lambda runtime policy is a clear case:
once a runtime is deprecated, the Lambda console can no longer create or update
functions with it, while CloudFormation and the CLI still can. A health run that
deploys from a template keeps passing; a class that follows console steps stops
at the step that picks the runtime. The golden path on this page works through
that case.

**The incident is not over when the class is.** Google's chapter on postmortem
culture defines a blameless postmortem as a record of the impact, the mitigation, the
root causes and the follow-up actions, focused on systems rather than people.
Among the usual triggers it lists a rollback, and a problem found by a person
rather than by monitoring. Both are true of most live lab failures.
The follow-up that matters most is a check that would have caught this failure
before a class did, and a search for other labs that share its cause.

**Its limits are preparation and authority.** Nothing in the room can be fixed
faster than the pipeline allows, so a team without checkpoint environments,
without a fast route through its own gates, or without access to the class's
accounts will spend the incident waiting. Those are decided before the class,
which is why most of this page is about what to have ready.

## How this applies to your role

Whoever owns a lab catalog is on the other end of the instructor's message,
whether or not anyone called it on-call. The work on a Tuesday is a chat message
saying step 4 fails for everyone, forty minutes left in the session. It is
answering it within a minute and asking the questions that narrow the scope.
And it is reading the health record before reading any logs.

The longer-running work is preparation: a checkpoint environment for each
long lab, a list of which labs share which roles, runtimes and infrastructure templates, a
template for status updates, and a fast route through the
[publishing pipeline](lab-publishing.md) that shortens the wait without
skipping the evidence. The incident tests all of these at once, in front of an
audience.

## The golden path

A tabletop drill: three labs failing in three classes, triaged from the
instructor's report, the health record, a list of what each lab depends on and
the outside notices. About thirty minutes. Nothing runs in a class or calls
AWS; the decisions are the exercise.

The drill is committed as `drills/live_incident.py`, which holds the four files
below and a test that keeps them identical to this page. The labs, versions,
runs and error text are invented. The deprecation behavior in scenario B is
AWS's documented policy for Lambda runtimes.

**Step 1: the three reports**

What each instructor said, after the scope questions: which lab and version,
which step, how many learners are affected out of how many, the region, the
error and the time left.

```bash
mkdir -p incident-drill && cd incident-drill
cat > reports.csv <<'DATA'
scenario,lab,version,step,learners,affected,region,error,minutes_left
A,sqs-retry,b2f9,4,24,24,us-east-2,AccessDenied on sqs:ReceiveMessage,40
B,lambda-basics,7c1e,3,18,18,us-west-2,the console does not offer runtime python3.9,50
C,ec2-basics,4d0a,2,30,11,us-east-1,VcpuLimitExceeded when launching the instance,35
DATA
```

**Step 2: the health record**

The scheduled runs for each lab in the class's region, with the version each
run tested.

```bash
cat > runs.csv <<'DATA'
lab,version,region,date,passed,failing_step
sqs-retry,a1c3,us-east-2,2026-12-06,yes,
sqs-retry,a1c3,us-east-2,2026-12-07,yes,
sqs-retry,b2f9,us-east-2,2026-12-08,no,4
lambda-basics,7c1e,us-west-2,2026-12-07,yes,
lambda-basics,7c1e,us-west-2,2026-12-08,yes,
ec2-basics,4d0a,us-east-1,2026-12-07,yes,
ec2-basics,4d0a,us-east-1,2026-12-08,yes,
DATA
```

**Step 3: what each lab depends on, and what changed outside it**

The inventory says how learners do each lab, in the console or with the CLI,
and what it depends on. The notices are what has changed in the world.

```bash
cat > inventory.csv <<'DATA'
lab,learner_path,dependencies
sqs-retry,cli,role:lab-worker-role;runtime:python3.12
s3-events,cli,role:lab-worker-role;runtime:python3.12
lambda-basics,console,runtime:python3.9
api-intro,console,runtime:python3.9;role:lab-api-role
ec2-basics,cli,instance:t3.micro
vpc-basics,cli,instance:t3.micro
DATA
cat > notices.csv <<'DATA'
dependency,status,effect
runtime:python3.9,deprecated,the console can no longer create or update functions with it; CloudFormation and the CLI still can
DATA
curl -sO https://raw.githubusercontent.com/johnallred/fieldguide/main/drills/live_incident.py
```

**Step 4: triage all three**

```bash
python3 live_incident.py reports.csv runs.csv inventory.csv notices.csv
```

```text
scenario A: sqs-retry step 4, 40 minutes left: AccessDenied on sqs:ReceiveMessage
  scope     whole class, us-east-2, version b2f9
  health    latest run on b2f9 failed at step 4; a1c3 passed before it
  cause     a lab change: failures began with version b2f9
  now       start learners in the checkpoint environment that begins after step 4
  fix       roll back to a1c3, which still passes; then fix b2f9 as a new version
  update    Update, minute 5: step 4 fails because of a change in last night's version. Until it is fixed, start learners in the checkpoint environment that begins after step 4. Next update by minute 15.
  after     gate check for the permission step 4 needs
  elsewhere labs sharing role:lab-worker-role: s3-events

scenario B: lambda-basics step 3, 50 minutes left: the console does not offer runtime python3.9
  scope     whole class, us-west-2, version 7c1e
  health    latest run on 7c1e passed (2026-12-08)
  blind     the health run deploys from the template, so it cannot see this
  cause     runtime:python3.9 deprecated: the console can no longer create or update functions with it; CloudFormation and the CLI still can
  now       give learners the CLI command for step 3 from the incident note
  fix       fix forward: a new version on a supported runtime, three runs back to back
  update    Update, minute 5: step 3 fails because the console no longer offers the runtime the lab names. Until it is fixed, give learners the CLI command for step 3 from the incident note. Next update by minute 15.
  after     nightly check of every pinned runtime against deprecation notices
  elsewhere labs sharing runtime:python3.9: api-intro

scenario C: ec2-basics step 2, 35 minutes left: VcpuLimitExceeded when launching the instance
  scope     11 of 30 learners, us-east-1, version 4d0a
  health    latest run on 4d0a passed (2026-12-08)
  cause     a quota reached at class size: one run passes, 11 of 30 fail
  now       pair the 11 learners with classmates whose instances started
  fix       fix the environment: request the increase for this account and region
  update    Update, minute 5: step 2 fails because the class reached an account limit that a single test run never reaches. Until it is fixed, pair the 11 learners with classmates whose instances started. Next update by minute 15.
  after     a run at class size (30) before each delivery
  elsewhere labs sharing instance:t3.micro: vpc-basics
```

**Step 5: read scenario A, the easy one**

The whole class fails at the step where last night's health run also failed,
and the previous version passed the night before. The scope and the record
agree, so the cause is the new version and the fix is a rollback to a version
that has already passed. The learners move to a checkpoint environment while
the rollback runs, and the follow-up is a gate check for the permission the
step needs, plus a look at `s3-events`, which uses the same role.

**Step 6: read scenario B, where the health run is blind**

The health run passed last night and the lab did not change, yet the whole class
is stuck. The inventory says learners create the function in the console; the
notice says the console no longer offers that runtime. The health run deploys
from a template, which still works, so it could not have seen this coming. There
is nothing to roll back to: the fix is a new version, sent through the fast
route of three back-to-back runs rather than skipping them. `api-intro` names
the same runtime and will fail the same way in its next class.

**Step 7: read scenario C, where only some learners fail**

Eleven of thirty fail, and the health run, which launches one instance, passes.
That is the shape of a limit reached at class size. The lab is sound, so the fix
is to the account, and pairing learners keeps everyone working. The follow-up is
a run at class size before each delivery, which no single-learner health run can
replace.

**What you built.** A triage that decides scope, cause, workaround, fix and
follow-up from four small files, and three cases that need three different
fixes. Only one of them would have been caught by the health run, which is the
argument for the inventory and the notices.

## Reference

### The first five minutes

| Minute | Do | Why |
|---|---|---|
| 0 to 1 | Acknowledge, name one contact, promise the next update time | Silence reads as nobody looking |
| 1 to 3 | Ask the scope questions below | Scope narrows the search more than logs do |
| 1 to 5 | Read the latest health run for this lab and region; check what changed | The record answers most incidents before a log is opened |
| By 5 | Give the instructor a workaround, even with the cause unknown | The class is the clock |
| 5 onward | Reproduce in a fresh environment in the class's region and version | Confirms the cause before changing anything |

### Questions for the instructor, in order

1. Which lab, which version (shown in the lab), and which step?
2. What do learners see: the error text, a screenshot, nothing?
3. Is it everyone or some learners, and in one region or several?
4. Did the earlier steps work, and did anyone get past this one?
5. Was this lab used in a class earlier today or yesterday without trouble?
6. How much time is left, and what could you teach instead if needed?

### Likely causes and the quickest check

| Cause | Points to it | Quickest check |
|---|---|---|
| A recent lab change | Health run fails at the same step since a new version | Run the previous version |
| Permissions | The error names a denied action | Read the role's policy; check for an organization policy above it |
| A quota at class size | Some learners fail; the health run passes; the error names a limit | Compare usage with the quota for that account and region |
| A deprecated runtime, image or version | The error names an unavailable version; the console differs from the template | Compare the lab's pinned versions with deprecation notices |
| A service change or regional problem | Several labs fail at once with no change of yours | AWS Health; another region |
| Instruction drift | Learners cannot find a control or a value | Follow the written steps in the live console |
| A class-specific setup | One class fails; others and the health run pass | Venue network, proxy, browser or account differences |

An organization policy can block an action even when the account's own IAM
policy allows it: AWS's documentation says this holds even for a role with
`AdministratorAccess`. Look above the account before rewriting a role.

### The status update

| Part | Example |
|---|---|
| What is known | "Step 4 fails because of a change in last night's version." |
| What to do now | "Start learners in the checkpoint environment after step 4." |
| What is being done | "We are restoring the previous version." |
| When the next update comes | "Next update by minute 15." |

Plain words, no guesses about the cause said aloud, and the next update on time
even when there is no news. If the lab cannot be fixed within the session, say
so early and offer the best substitute for the time left.

### After the class

| Step | Done when |
|---|---|
| Incident note within a day | Timeline, scope, cause, fix and what to do differently, written about the system |
| Root cause, not only the trigger | "A permission was removed" is the trigger; "the release never ran the lab as a learner would" is closer to the root |
| A check that would have caught it | It fails on the broken version and passes on the fixed one |
| The same cause elsewhere | Every lab sharing the dependency is checked or fixed |
| The instructor told | Cause, fix and date, and thanks for a clear report |
| Measured | Time to acknowledge, to a workaround, to a fix, and learners affected |

### Lambda runtime deprecation, as documented

| When | What changes |
|---|---|
| At least 180 days before deprecation | AWS notifies affected accounts by email, the Health Dashboard and Trusted Advisor |
| At deprecation | Lambda may stop applying security patches, and functions lose technical support; the console can no longer create or update functions with the runtime; CloudFormation, the CLI and AWS SAM still can |
| At least 30 days after | Creating new functions with the runtime is blocked |
| At least 60 days after | Updating existing functions' code and configuration is blocked |
| After that | Existing functions keep running and can still be invoked |

## Building it for real

The drill decides three incidents from four files. A real catalog adds people,
time zones, accounts the team does not control and classes that start while the
fix is still running. These are the questions to settle before the first
incident, not during it.

**Contact: how does an instructor reach the team during a class?** One channel
for live classes, staffed during scheduled sessions, with a response time
measured in minutes. Publish the class schedule to whoever covers it, so the
person answering knows which labs are in use today.

**Checkpoints: which labs need a prepared workaround?** Any lab longer than a
few steps used in a live class. A checkpoint environment that starts after a
step, built by the same template and tested by the same health run, turns "wait"
into "continue". It costs a second template and a second run, which is why it
belongs to the labs used most.

**The fast route: how quickly can a fix ship?** As fast as its evidence allows.
Run the new version's passes back to back rather than nightly, with one
approver, and let only a restore of an already-passing version skip the runs,
as the [publishing page](lab-publishing.md) says. In coldlab a run takes about
eight minutes, so three in a row fit in under half an hour.

**Rollback: may it happen automatically?** Only when the failure began with a
newly promoted version and the previous version still passes. A version that
passed and then failed with no content change points at the environment, and
rolling it back changes nothing.

**A second class: what if another class starts the same lab?** Treat it as one
incident. Hold the affected version in the catalog, tell every instructor with
that lab scheduled before the fix is confirmed, and give them the workaround in
advance. The [publishing page](lab-publishing.md) covers pulling a lab and who
gets told.

**Dependencies: how do you find the other labs with the same cause?** Keep an
inventory of each lab's roles, runtimes, images, infrastructure templates and regions, in the
lab's [metadata](metadata.md) or a manifest the pipeline reads. A deprecation
notice then becomes a query that names every affected lab and its owner. AWS
Health events can be delivered through EventBridge, so the notices can feed the
same check automatically.

**Quotas: how do you catch limits before a class does?** Know which quotas each
lab consumes per learner, check the class's account before the session, and run
the lab at class size before the first delivery in a new account or region.
Quota increases take time to review and approve, so a request made during a
class rarely helps that class.

**Records: where do incident notes live, and who reads them?** In one place the
team searches, next to the lab's health record, reviewed at a regular meeting.
Google's postmortem chapter notes that an unreviewed postmortem might as well
not exist. Track the follow-up checks to completion; the incident is closed when
the check is merged, not when the class ends.

**Practice: how do you get good at this before it happens?** Run a tabletop
like the golden path once a quarter with the real inventory and a real failure
from the record. The gaps it finds, such as a lab with no checkpoint or no owner,
are cheaper to fix on a quiet afternoon.

## Explaining it to your team

**How to explain it.** "When a lab fails in a live class, we get the class
moving first and find the cause second. Scope tells us where to look, the health
record usually tells us what changed, and the fix goes through the same
pipeline as any release, just faster."

**The follow-up you will get is "why not just fix it by hand in their
accounts?"** Because a hand fix in thirty accounts is thirty unrecorded
changes, and the next class gets the broken version again. If there is truly no
alternative, record every change so it can be repeated and cleaned up, and still
ship the real fix as a new version.

**The tradeoff to name.** Preparation is expensive. Checkpoint environments,
an inventory, class-size runs and a staffed channel all cost time that a small
catalog used in few live classes may not justify. For that catalog, a written
status template, a named contact and a habit of checking the health record
first may be enough.

**One sharper point.** A passing health run is not evidence that a class will
pass. It is evidence that the path the health run takes works. Every incident
where the health run was green is a map of a path it does not take, and the fix
for that incident is to make it take it.

## Putting it into practice

**The work product.** A written response for live-class failures: the contact
channel, the scope questions, the status update template, a checkpoint for each
heavily used lab, an inventory of lab dependencies, and an incident note format
with a follow-up check for every incident.

**Three things to do, in order:**

1. Run the golden path, then change one row of `runs.csv` so scenario A's
   previous version also failed, and see what the right decision becomes.
2. Build the inventory for your own labs: for each one, how learners do it and
   which roles, runtimes and images it depends on. Count the labs that share
   each dependency.
3. Pick the lab used most in live classes and prepare its workaround: a
   checkpoint environment or a command a learner can paste, tested by the same
   health run.

**How to tell it is working.** The first update reaches the instructor within a
minute and a workaround within five. Over a quarter, more failures are found by
the health run, the inventory or the notices than by an instructor, and each
incident note ends with a check that has been merged.

### How this would be demonstrated elsewhere

A live incident needs a live class, an instructor and a lab failing in front of
them, and none of the three exists in these repositories. The drill above is a
tabletop: it shows the decisions, not the response under time pressure.

**What you need.** A team that delivers labs in live sessions, a health record
per lab and region, and the standing to run an exercise with an instructor.

**What a learner would do.** Run a game day. Break a copy of a heavily used lab in a sandbox account,
by removing one permission the lab needs or pinning a runtime the console no
longer offers. Schedule a practice session with an instructor and a few
colleagues as learners, and respond as if it were real, from the first message
to the incident note.

**What you would see.**

| Measure | A prepared team | An unprepared team |
|---|---|---|
| Time to first reply | Under a minute | Whenever someone notices the message |
| Time to a workaround | Under five minutes | After the cause is found, if at all |
| Fix path | Chosen from the health record and the version history | Chosen by guessing, often a hand fix |
| Follow-up | A merged check and a list of labs sharing the cause | An apology |

**How you would know it had failed.** The workaround arrives after the fix, the
instructor gets no update between the first reply and the last, or the incident
note ends without a check that fails on the broken version.

**Why it does not commit.** The evidence is a timeline from a real session and
a merged check in a real catalog's repository. What this guide can commit is the
decision logic and its test, which is the drill.

## Further reading

Each source was opened and checked on 9 December 2026.

- [Managing Incidents](https://sre.google/sre-book/managing-incidents/), Andrew
  Stribblehill, Site Reliability Engineering, Google and O'Reilly. Separate roles
  in a response, a live incident document, clear handoffs, and when to declare
  an incident early.
- [Postmortem Culture: Learning from
  Failure](https://sre.google/sre-book/postmortem-culture/), John Lunney and Sue
  Lueder, Site Reliability Engineering. What a blameless postmortem contains,
  what triggers one, and why its action items need review to count.
- [Incident Response Guide](https://docs.pagerduty.com/ops-guides/incident-response-guide),
  PagerDuty. A public version of one company's incident process, with role
  guides for the incident commander, scribe and liaisons, and a postmortem
  process.
- [Runtime deprecation](https://docs.aws.amazon.com/lambda/latest/dg/runtime-support-policy.html),
  AWS Lambda Developer Guide. The notice period, what stops at deprecation, the
  console's behavior, and when creating and updating functions are blocked.
- [What is AWS Health?](https://docs.aws.amazon.com/health/latest/ug/what-is-aws-health.html),
  AWS Health User Guide. Account events for service changes and planned
  activities, and delivery of those events through EventBridge.
- [Service control policies](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html),
  AWS Organizations User Guide. Why an action allowed by IAM can still be denied
  in a member account.

## Related

- [Lab publishing pipelines](lab-publishing.md), the versions, gates and rollback rule every fix here goes through
- [Ephemeral lab environments](ephemeral-environments.md), the health runs that are the first evidence in any incident
- [Learner sandbox guardrails](learner-sandbox-guardrails.md), the permissions most likely to be named in the error
- [Workshops](workshops.md), the live sessions where these failures cost the most
- [Playbooks](playbooks.md), for turning the response into steps a person can follow under pressure
