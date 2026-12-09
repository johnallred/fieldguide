---
title: Lab publishing pipelines
summary: Gating a lab document before it ships, promoting immutable lab versions on evidence, and deciding between rollback and fix-forward when a published lab breaks.
description: Gating a lab document before it ships, promoting immutable lab versions on evidence, and deciding between rollback and fix-forward when a published lab breaks.
diataxis: explanation
audience: developer
concept: lab-publishing
tags: [qa, supporting]
---

# Lab publishing pipelines

*Gating a lab document before it ships, promoting immutable lab versions on evidence, and deciding between rollback and fix-forward when a published lab breaks.*

`supporting` · difficulty 3 · 5h

> Shipping hands-on labs through gates, versions and channels, so a broken lab is stopped before learners meet it and a published one can be pulled or rolled back.

**Prerequisites:** [Ephemeral lab environments](ephemeral-environments.md), [Documentation CI](documentation-ci.md)

**Leads to:** [Lab failures in a live class](lab-incidents.md), [Labs for isolated regions](isolated-region-labs.md)

## What it is

The path a lab takes from a curriculum developer's draft to the catalog
learners and instructors use. It does three things a documentation pipeline
does not have to.
Its gates run in CI, often [GitHub Actions](github-actions.md), and the most important one is a [cold-start test](coldstart-testing.md) of the lab itself.

It gates the lab document itself, because the document is not only prose: its
commands are what the learner types and what the health harness runs. It
versions labs immutably and moves a version between channels, such as beta
and prod, only on evidence recorded against that exact version. And it decides
what happens when a published lab breaks, which for a lab is a harder question
than for software, because a lab can break without anyone changing it.

## Overview

A documentation site publishes when a change merges, and that is usually safe: a
wrong sentence is cheap to fix and nobody is running it. A lab is different. Its
commands are executed by learners and by a health harness, it runs against
services that change underneath it, and it is used in rooms where an instructor
has no time to debug. Lab publishing is the pipeline that sits between a
curriculum developer's draft and the catalog, and it exists to answer three
questions any pipeline for labs eventually faces: is this document safe to run,
which version did learners use, and what do we do when it breaks.

**The pipeline borrows from software release engineering.** Gates in
[CI](documentation-ci.md) check each change before it merges. Immutable versions
mean a released package never changes; Semantic Versioning states the same rule
for software, that a released version's contents must not be modified. Channels
such as beta and prod are a form of staged rollout, the idea Google's SRE
workbook calls canarying: expose a change to a small, time-limited slice and
compare before going further. What labs add is the evidence: a version is
promoted because health runs from [ephemeral
environments](ephemeral-environments.md) passed against that exact content.

**Its parts are a gate, a package, channels and a rule for failure.** The gate
lints the lab document as executable input, rejecting things like bare sleeps,
run-time downloads and partition literals. The package names a version by a hash
of what the learner uses, so two people saying "version 3" mean the same bytes.
Channels move a version from beta to prod on recorded runs. The failure rule
decides between rolling back and fixing forward, and depends on whether the
failure started with a content change.

**The alternative most teams start with is merge and rebuild.** It is fast, and
it removes every answer an instructor needs when a class fails: which version
ran, whether the previous one works, and whether reverting would help. A manual
review before each release is the other common alternative; it catches style and
accuracy problems and misses the ones that only appear when the lab runs, which
is where [cold-start testing](coldstart-testing.md) earns its place as the most
important gate.

**What makes labs harder than software is that they break without edits.** A
service changes a default, a quota tightens, a policy appears, and a lab nobody
touched fails. Release engineering assumes a failure has a cause in a change you
can revert. For labs, that assumption is wrong often enough that the version
history has to show which kind of failure you have before anyone acts on it. A
rollback that changes nothing wastes the day and teaches instructors to distrust
the pipeline.

**The limits are speed and coverage.** Promotion on evidence makes a fix wait
for its runs, which is too slow when a lab has been pulled, so exceptions need
deciding in advance. A gate only checks what someone wrote a rule for. And a
health run tests the path the harness takes, not every path a learner might
take, so a passing record is a strong signal rather than a guarantee.

**For documentation teams, the pipeline is how writers keep ownership without
becoming release engineers.** Writers edit and merge as they do for any page;
the pipeline turns that into a versioned, tested release, and gives the team a
factual answer when someone asks whether a lab is safe to teach on Thursday. It
connects to [versioning](versioning.md) for the documentation around a lab, to
[release readiness](release-readiness.md) when a product launch depends on labs,
and to [content retirement](content-retirement.md) when a pulled lab never comes
back.

## How this applies to your role

This matters because the people writing labs are usually not the people running the
pipeline, and the pipeline is what turns their drafts into something an
instructor can rely on [in front of a room](workshops.md).

On a Tuesday it looks like this. A curriculum developer merges an edit to a
lab: a `sleep 120` where a wait used to be declared, and a `pip install` added
for a helper. The site rebuilds and the lab goes live. On Thursday a class in
a network with no route to the public package index fails at that step, and the
health run starts failing intermittently on the sleep. Nobody can say which
version the class used, whether the previous one still works, or whether
pulling the edit would fix it. Every one of those questions has an answer if
the pipeline records versions and evidence; none does if publishing is "merge
and rebuild".

The pipeline's job is to make those questions cheap: a gate that stops the
edit, a version history that says what ran, and a rule for what to do when
prod fails.

## The golden path

Gate a candidate lab document, decide which lab versions move to prod, and
decide rollback or fix-forward for two failing labs. About thirty minutes.

The decisions are committed as `drills/lab_publish.py`, which holds the three
files below and a test that keeps them identical to this page. The labs,
versions and runs are invented. The directive syntax, written as shell
comments so it runs harmlessly if a learner copies a block, is the one
[coldlab](https://github.com/johnallred/coldlab)'s `harness/extract.py` reads.

**Step 1: the candidate document**

A lab document as a curriculum developer would submit it. `# step:` names a
block, and `# exits 1: <why>` declares a non-zero exit that means success.

````bash
mkdir -p publish-drill && cd publish-drill
cat > candidate.md <<'DATA'
# Retries and dead-letter queues

## Send a message

```bash
# step: send
aws sqs send-message --queue-url "$QUEUE_URL" --message-body '{"file":"invoice-9001.csv"}'
```

## Wait for the redrive

```bash
sleep 120
```

## Confirm the file never landed

```bash
# step: confirm absent
# exits 1:
aws s3 ls "s3://$BUCKET/landed/"
```

## Inspect the worker

```bash
# step: inspect worker
pip install sqs-inspect
aws lambda get-function --function-name arn:aws:lambda:us-east-2:111122223333:function:Worker
```
DATA
````

**Step 2: the versions and the health runs**

Each version is named by a hash of its content and never edited after
publishing. Each run records which version it tested and in which channel.

```bash
cat > versions.csv <<'DATA'
lab,version,content,published
sqs-retry,1,a1b2c3,2026-09-30
sqs-retry,2,c3d4e5,2026-11-02
sqs-retry,3,e5f6a7,2026-11-19
s3-events,1,0a0b0c,2026-09-15
s3-events,2,1c1d1e,2026-11-18
ec2-basics,1,9f8e7d,2026-08-01
vpc-basics,1,4d5e6f,2026-10-10
vpc-basics,2,7a8b9c,2026-11-21
DATA
cat > runs.csv <<'DATA'
lab,version,date,channel,passed
sqs-retry,2,2026-11-17,prod,yes
sqs-retry,2,2026-11-18,prod,yes
sqs-retry,2,2026-11-19,prod,yes
sqs-retry,3,2026-11-20,beta,yes
sqs-retry,3,2026-11-21,beta,yes
sqs-retry,3,2026-11-22,beta,yes
s3-events,1,2026-11-16,prod,yes
s3-events,1,2026-11-17,prod,yes
s3-events,2,2026-11-19,prod,no
s3-events,2,2026-11-20,prod,no
s3-events,1,2026-11-20,beta,yes
ec2-basics,1,2026-11-19,prod,yes
ec2-basics,1,2026-11-20,prod,yes
ec2-basics,1,2026-11-21,prod,no
ec2-basics,1,2026-11-22,prod,no
vpc-basics,1,2026-11-20,prod,yes
vpc-basics,1,2026-11-21,prod,yes
vpc-basics,1,2026-11-22,prod,yes
vpc-basics,2,2026-11-22,beta,yes
DATA
curl -sO https://raw.githubusercontent.com/johnallred/fieldguide/main/drills/lab_publish.py
```

**Step 3: run the pipeline's decisions**

```bash
python3 lab_publish.py candidate.md versions.csv runs.csv
```

```
step 1: can this document be published?
  candidate content 768d87, 4 runnable blocks
  BLOCKED  Wait for the redrive: no '# step:' name, so a failure cannot say which step broke
  BLOCKED  Wait for the redrive: bare sleep; declare what the harness waits for instead
  BLOCKED  confirm absent: '# exits 1:' gives no reason, so the exception becomes permanent
  BLOCKED  inspect worker: downloads at lab time, which fails wherever there is no route out
  BLOCKED  inspect worker: hardcodes a partition or account, which fails in any other

step 2: what moves to prod
  sqs-retry   v3 PROMOTE: 3 passing beta runs on this exact content
  s3-events   v2 in prod; nothing newer
  ec2-basics  v1 in prod; nothing newer
  vpc-basics  v2 stays in beta: 1 of 3 passing runs on its content

step 3: prod is failing; roll back or fix forward?
  s3-events   v2 failed 2 times since content 1c1d1e was published
              v1 still passes: ROLL BACK prod to v1, then fix v2
  ec2-basics  v1 passed in prod, then failed 2 times with unchanged content
              the environment changed, not the lab: rolling back cannot help;
              pull it from the catalogue, tell instructors, fix forward
```

It exits 1, because the candidate is blocked.

**Step 4: read the gate**

Five problems, and each one would ship a lab that is less testable or less
portable than the one before it. An unnamed block means a failing run reports
a heading instead of a step. A bare `sleep` either wastes time or fails a run
that was merely early, which is how a lab's flakiness gets blamed on a
learner. An exit code exception with no reason is how an exception becomes
permanent. A download at lab time fails anywhere without a route out, and an
ARN written with the commercial partition and one account fails in any other.
None of these would fail a documentation build, and none is caught by reading
the page.

**Step 5: read the promotions**

`sqs-retry` v3 has three passing beta runs on its own content, so it moves.
`vpc-basics` has four passing runs for the lab, but only one is against v2's
content; the three prod runs tested v1. Counting runs per lab rather than per
version would have promoted it.

**Step 6: read the two failures**

They look the same in a health dashboard, two red runs in prod, and they need
opposite responses. `s3-events` began failing when v2 was published, and v1
still passes, so the previous version is the fix: roll back, then fix v2.
`ec2-basics` passed for weeks and then failed with no change to its content.
The lab did not change; the service, a default or a quota did. There is
nothing to roll back to, so the lab is pulled from the catalog, instructors
are told, and the fix goes forward as a new version.

**What you built.** A publishing gate that encodes what the health harness
needs from a lab document, a promotion rule that counts evidence per version,
and a rule that separates the two kinds of prod failure.

## Reference

### The stages

| Stage | What it checks | What it produces |
|---|---|---|
| Lint the document | Directives, step names, waits, portability | A document the harness can run unchanged |
| Build the package | Content hash, assets, the infrastructure template | An immutable version |
| Cold run in beta | The full lifecycle against a fresh environment | Health runs recorded against that version |
| Promote | Enough consecutive passes on that version | The prod channel points at it |
| Watch prod | Nightly runs of what learners are using | The signal for pull, roll back or fix forward |

### Rules worth enforcing at the gate

| Rule | Why |
|---|---|
| Every runnable block has a step name | A failure has to name the step that broke |
| No bare sleeps; declare what to wait for | Fixed sleeps make labs slow or flaky |
| Every exception carries a reason | Reasonless exceptions become permanent |
| No downloads while the lab runs | Fails where there is no route out, and changes when the upstream does |
| No hardcoded partition or account | Fails in any other partition or account |
| Step names are unique | Health records are keyed by step |

coldlab enforces a lab-specific version of this: `extract.py` refuses a
document that would weaken the test, such as a short-polled read or a bare
sleep, and raises rather than running fewer steps than the document claims.
It also names an unnamed block after its heading rather than refusing it; the
gate in this drill is stricter.

coldlab also has the promotion half. `harness/publish.py` names a lab version
by a hash of the files a learner uses, and every nightly run records the
version it tested. A version is copied into `published/` for learners only
after three consecutive passing runs against that exact content. The nightly
workflow runs the promotion itself, so it happens on evidence rather than by
decision.
Because a published version must already have passed with its content, a
published version that later fails points at the environment, and the tool's
status says to fix forward; a rollback command points learners back at the
previous copy for the rarer case. The first promotion came on 27 November
2026, after three nightly passes on one version; it could not come sooner,
because runs recorded before versioning carry no version.

### Roll back or fix forward

| Pattern | Means | Do |
|---|---|---|
| Failures begin with a new version, the previous still passes | The edit broke it | Roll back, then fix the new version |
| Failures begin with a new version, the previous has no recent pass | Unknown | Pull the lab; do not roll back blind |
| Failures begin with no content change | The environment changed | Pull, notify instructors, fix forward |
| One failure, then passes | A flaky check | Read the check, not the pass rate |

### A real gate, smaller

This guide is published the same way at a smaller scale. Its workflow,
`.github/workflows/gates.yml`, runs five gate jobs on every change, and the
deploy job `needs:` all five and runs only on a push to `main`. The comment at
the top records why: it was once two workflows that raced, so a deploy could
publish a commit whose gates were still running or already red. A lab pipeline
needs the same property, with the health runs as one of the gates.

### Sources

Opened and checked on 2026-11-23:

- coldlab, [`harness/extract.py`](https://github.com/johnallred/coldlab/blob/main/harness/extract.py): the four directives, the required reasons, and validation that refuses a weakened document.
- This guide's [`.github/workflows/gates.yml`](https://github.com/johnallred/fieldguide/blob/main/.github/workflows/gates.yml): the five gate jobs and the deploy that needs them.

## Building it for real

The golden path runs the gate and the promotion logic over invented labs and
runs. A real catalog has many authors, many labs on different schedules,
instructors who need answers the same day, and failures that do not respect the
release calendar. These are the questions to answer, with the answer this guide
would give.

**Versions: what identifies a lab version?** A hash of the files the learner
uses, recorded with every health run and shown on the published lab.
Human-friendly version numbers can sit beside it, but decisions key on the hash.
If you cannot say which hash a class used, you cannot decide between rollback
and fix forward. A semantic version makes a useful label for instructors and
support: a patch for wording, a minor version for added steps or hints, a major
version when the objectives or the environment change. Either way a published
version is never edited; a fix is a new version, and learners part way through
a lab keep the version they started. Use the pull request description as the
release note, so the author writes it once.

**Promotion: how much evidence before prod?** A fixed number of consecutive
passing runs on the same version in beta, chosen once and applied to every lab.
This guide's example uses three. Lower it for labs with long histories of
stability if you must, but never promote a version that has no passing run of
its own.

**Emergencies: what may skip the wait?** Restoring a version that already passed
in prod, and pulling a lab. Both should be one command with a recorded reason. A
new fix does not skip the wait; if speed matters, run its beta passes back to
back rather than nightly, with one approver. The fast route shortens waiting and
approval, never testing. GitHub environments can add a required reviewer to the
prod step if your team wants a named approver. Rollback may happen
automatically only when failures begin with a newly promoted version and the
previous version still passes. Any other failure in prod goes to a person,
because a version that passed and then failed with no content change will fail
the same way after a rollback. [Lab failures in a live
class](lab-incidents.md) covers the response when the failure is in front of
learners.

**Pulling a lab: what do learners and instructors see?** A clear unavailable
notice in the catalog with the date and a contact, not a missing page. Notify
every instructor with a scheduled delivery of that lab, from a list the pipeline
can query. Treat a lab pulled for more than a few weeks as a candidate for
[retirement](content-retirement.md).

**Authors: how strict should the gate be for new writers?** As strict as for
anyone, with error messages written for a writer, not an engineer. Each rule
should say what to do instead, for example declaring what to wait for rather
than sleeping. Publish the rules in the [style guide](style-guide.md) so they
are learned before the gate rejects anything.

**Author experience: what should a curriculum developer see?** Content changes
without a terminal where possible, and one status per pull request with each
stage green or red and a sentence a writer can act on, such as "the lab names a
runtime Lambda no longer supports; pick a newer one". Add a [preview
link](preview-deployments.md) to the lab as a learner will see it, the run's
result per step, and a [scaffold](templates-scaffolding.md) that starts a new
lab with its manifest, checker and solution script in place. Every failure
should name who acts: the author for content, the platform team for the
environment and the pipeline. Measure how long authors wait and how often they
need an engineer to get a change live; those numbers are the pipeline's
usability.

**Security: what can the pipeline itself be trusted with?** As little as each
stage needs. The test stage creates resources only in sandbox accounts and the
release stage only publishes to the catalog; no stage holds administrator
rights. Use short-lived credentials through OpenID Connect rather than stored
keys, with the role's trust policy limited to the repository and branch or
environment that may assume it. Keep build, test, pre-production and production
in separate accounts under organization policies the pipeline cannot change.
Require an engineer's review for changes to the pipeline, IAM policies and
shared libraries through a code owners file and branch protection, so a content
approval alone cannot merge them. Pin dependencies, take base images and
runtimes from an approved list, and keep a record of who approved which version
and where it went.

**Measurement: how do you know the pipeline is working?** Count, for every
failure that reached learners, how many learners met it before the team knew.
That number should fall toward zero, and each incident that raises it names a
check to add. Beside it, track the time from an author's change to prod and how
often a published version is rolled back or pulled.

**Delivery copies: what about labs copied into an LMS or a partner's catalog?**
Publish them from the same versioned package and record which version each
destination holds. A copy that drifts from the pipeline is an unmonitored lab.
[LMS administration](lms-administration.md) and [partner
documentation](partner-documentation.md) cover the destinations.

**Ownership: who owns a lab in prod?** A named content owner per lab, recorded
in its metadata, who decides on pulls and fixes. The platform team owns the
pipeline and the harness. When nobody can be named, the lab is already on its
way to retirement and the catalog should say so.

## Explaining it to your team

**How to explain it.** Lead with the two failures from step 6. "Both labs went
red twice in prod. One broke because we published an edit, and the previous
version still passes, so we rolled back. The other broke without any edit, so
a rollback would have changed nothing; we pulled it and told instructors. The
pipeline told those apart because it records which version every run tested."

**The follow-up is usually "why can't writers just merge?".** They can; the
merge is not the publish. A lab document is executable, so the gate checks the
things a harness and a learner need, and the beta channel gives a new version
real runs before a class depends on it. A writer's edit should reach learners
quickly, but not before anything has run it.

**The tradeoff to name.** Promotion on evidence means a fix waits for its runs.
Three nightly passes is three days before a corrected lab reaches prod, which
is too slow when a lab is pulled. Decide in advance which changes may skip the
wait, such as restoring a known-good version, and record each time one does.

**One sharper point.** A lab can break without anyone touching it, which
software mostly cannot. Any process that assumes "find the change that broke
it and revert it" will be wrong for those labs every time, and the version
history is what shows which kind of failure you have.

## Putting it into practice

**The work product.** A gate over your lab documents, a version table with a
content hash per version, health runs keyed by version and channel, and a
written rule for pull, roll back and fix forward.

**Three things to do, in order:**

1. Run the golden path, then run the gate's rules by hand over one of your own
   labs and count how many would block it.
2. Start recording, for every health run, which version of the lab it tested.
   Without that column, none of the promotion or rollback decisions can be
   made from data.
3. Write the rollback rule down before the next failure, including who tells
   instructors when a lab is pulled.

**How to tell it is working.** The drill above runs in this guide's test suite
and its output is the output quoted here. The drill's labs and runs are
invented. The real pipeline is in coldlab, which promoted its one lab to
learners on evidence, so the [demonstrated](../demonstrated.md) page records it
as full for that lab; there is still no catalog of many labs. In
your own work, the sign is that an instructor's report of a broken lab can be
answered with a version number and a decision, the same day.

## Further reading

Each source was opened and checked on 30 November 2026, except the last two,
checked on 9 December 2026.

- [Canarying Releases](https://sre.google/workbook/canarying-releases/), Alec
  Warner and Štěpán Davidovič, The Site Reliability Workbook, Google and
  O'Reilly, 2018. Partial, time-limited deployment with comparison against a
  control, and when to roll back. The model behind beta and prod channels.
- [Semantic Versioning 2.0.0](https://semver.org/), Tom Preston-Werner, undated.
  The short specification most version numbers follow, including the rule that a
  released version is never modified. Read it for the immutability rule even if
  you key lab versions on hashes.
- [Managing environments for
  deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments),
  GitHub Docs, GitHub, undated. Required reviewers, wait timers and branch
  restrictions on a deployment environment: the GitHub features for putting a
  human or a delay in front of prod.
- [Configuring OpenID Connect in Amazon Web
  Services](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws),
  GitHub Docs. Short-lived AWS credentials for a workflow without stored keys,
  and the trust policy condition that limits which repository, branch or
  environment can assume the role.
- [About code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners),
  GitHub Docs. Automatic review requests for the files a team owns, and branch
  protection that makes the owner's approval required before merging.

## Related

- [Ephemeral lab environments](ephemeral-environments.md), the health runs this pipeline promotes on
- [Documentation CI](documentation-ci.md), the same gates for prose
- [Release readiness](release-readiness.md), content ready on the day a product ships
- [Versioning](versioning.md), versioning documentation rather than labs
- [Retiring content](content-retirement.md), what pulling a lab permanently becomes
