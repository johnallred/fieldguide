---
title: Reviewing lab code
summary: Reviewing a hands-on lab's code, policies and checker in a fixed order, does it teach, is it safe, will it run the same every time, will a failure make sense, can it be maintained, with the mechanical half left to machines.
description: Reviewing a hands-on lab's code, policies and checker in a fixed order, does it teach, is it safe, will it run the same every time, will a failure make sense, can it be maintained, with the mechanical half left to machines.
diataxis: explanation
audience: developer
concept: lab-code-review
tags: [qa, supporting]
---

# Reviewing lab code

*Reviewing a hands-on lab's code, policies and checker in a fixed order, does it teach, is it safe, will it run the same every time, will a failure make sense, can it be maintained, with the mechanical half left to machines.*

`supporting` · difficulty 2 · 3h

> Reviewing a lab's code, templates, policies and checker before learners run them in real accounts.

**Prerequisites:** [Reviewing documentation](docs-review.md), [Learner sandbox guardrails](learner-sandbox-guardrails.md)

## What it is

Review of everything a hands-on lab runs: the starter code, the functions a
learner writes or edits, the infrastructure template, the roles and policies,
the checker that scores the learner, and the scripted solution. It asks five
questions in a fixed order (does it teach, is it safe, will it run the same
every time, will a failure make sense, can it be maintained) and leaves style
to the end.

It differs from [reviewing documentation](docs-review.md) because the code
runs. Thousands of learners will run it in real accounts, on a clock, with
nobody nearby to explain a confusing error.

## Overview

Lab code is unusual code. It is written to be read and changed by people who
are learning, it runs in accounts that cost money and hold other people's
resources, and it is often written by a curriculum developer or subject expert
rather than a software engineer. A review that treats it as ordinary
application code misses what matters most, and a review that treats it as prose
misses what can hurt.

**The order of the questions is the method.** First, does the code serve the
lab's objective, with the learner writing the part the objective is about and a
checker that verifies the outcome rather than the typing? Second, is it safe:
narrow permissions, no secrets, bounded cost, nothing that reaches another
learner's resources? Third, will it run the same every time, from a clean start,
in every supported region, with nothing left behind? Fourth, when it breaks,
can the learner and the person supporting them tell what broke and what to try?
Fifth, can the next author maintain it? A review that starts with naming and
formatting spends its attention where the risk is lowest.

**Safety comes from AWS's own guidance.** The IAM best practices start with
granting only the permissions a task needs and validating policies with IAM
Access Analyzer, which AWS describes as running more than 100 policy checks.
Lambda's best practices say the same for functions: use the most restrictive
execution role, pass operational parameters such as a table name through
environment variables instead of writing them into code, and write idempotent
code because the same event can arrive more than once. A lab that teaches the
opposite habits teaches them to every learner who takes it.

**Much of the review is already a gate.** The [lab publishing
gate](lab-publishing.md#rules-worth-enforcing-at-the-gate) refuses hardcoded
partitions and accounts, bare sleeps and reasonless exit codes, and the
[sandbox guardrails](learner-sandbox-guardrails.md) decide what a learner's role
may never do. A reviewer should not spend a comment on anything those catch.
The [boundary between judgment and automation](docs-review.md) is the same one
documentation review draws, and here it moves further toward automation,
because code can be parsed and policies can be validated.

**What is left is judgment, and it is the expensive part.** Whether a step
teaches, whether the failure a learner meets is the one the lab means to teach,
whether the design is simpler than it needs to be, and whether a newcomer
following the text will reach the step with what it assumes. No check reaches
these, so the reviewer's time belongs there.

**Feedback has to be written for the author.** Google's guidance on review
comments says to comment on the code rather than the person, to explain why,
and to label comments that are optional or minor so the author knows what
blocks the change. For a lab author who is not an engineer, the why carries
most of the weight: "this lets a learner delete any table in the account"
changes the next lab, while "use least privilege" does not.

**Its limits are coverage and standing.** A review sees the code in front of
it, not the account it will run in, so it cannot replace the [health
run](ephemeral-environments.md). And a reviewer who blocks on preferences loses
the authority to block on safety; the labels exist to protect that.

## How this applies to your role

Whoever maintains a lab catalog reviews labs, whether as a formal step in a
pull request or as the person who gets asked "does this look right?". On a
Tuesday it is a new lab from a subject expert with a role that allows
everything "to make it work". It is a fix to a checker that now passes on the
untouched lab. Or it is a function that writes the whole event to a table
because that was the shortest code that ran.

The work is deciding, for each finding, whether it is a machine's job or a
person's. The mechanical findings should come from checks, so the author hears
them from a tool before a reviewer sees the lab. The judgment findings need the
reviewer to have run the lab as a learner first, because most of them only
appear when someone follows the text.

## The golden path

Review one lab step's function and policy the way a pipeline would, run both
versions against a stand-in table, and see what is left for a person. About
twenty-five minutes, Python 3, nothing to install. Nothing calls AWS.

The review is committed as `drills/lab_review.py`, which holds the four files
below and a test that keeps them identical to this page. The step asks learners
to save a task to DynamoDB from a Lambda function. The stand-in table implements
only what these handlers use, including the `ConditionalCheckFailedException`
error that DynamoDB's PutItem reference lists for a failed condition.

**Step 1: the submitted function and role policy**

```bash
mkdir -p review-drill && cd review-drill
cat > handler.py <<'DATA'
import boto3

def handler(event, context):
    table = boto3.resource("dynamodb", region_name="us-east-1").Table("Tasks")
    table.put_item(Item=event)
    print(event)
    return "ok"
DATA
cat > policy.json <<'DATA'
{"Version": "2012-10-17",
 "Statement": [{"Effect": "Allow", "Action": "dynamodb:*", "Resource": "*"}]}
DATA
```

It works. It writes the item and returns. That is why it would pass a review
that only checks whether the step runs.

**Step 2: the version an author submits after review**

The policy is written as it would appear in the lab's CloudFormation template,
so the partition, region, account and table name are filled in at deploy time.

```bash
cat > fixed.py <<'DATA'
import os
import boto3
from botocore.exceptions import ClientError

table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])

def handler(event, context):
    missing = [k for k in ("userId", "taskId", "title") if k not in event]
    if missing:
        return {"status": "error", "message": f"Missing fields: {', '.join(missing)}"}
    item = {k: event[k] for k in ("userId", "taskId", "title")}
    try:
        table.put_item(Item=item, ConditionExpression="attribute_not_exists(taskId)")
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return {"status": "duplicate", "taskId": item["taskId"]}
        raise
    print(f"saved task {item['taskId']}")
    return {"status": "created", "taskId": item["taskId"]}
DATA
cat > fixed.json <<'DATA'
{"Version": "2012-10-17",
 "Statement": [{"Effect": "Allow", "Action": "dynamodb:PutItem",
                "Resource": "arn:${AWS::Partition}:dynamodb:${AWS::Region}:${AWS::AccountId}:table/${TableName}"}]}
DATA
curl -sO https://raw.githubusercontent.com/johnallred/fieldguide/main/drills/lab_review.py
```

**Step 3: run the review**

```bash
python3 lab_review.py handler.py policy.json fixed.py fixed.json
```

```text
step 1: review the submitted handler and policy
  MUST FIX    handler.py:4  region written into the code ('us-east-1'); let the function use the region it runs in
  MUST FIX    handler.py:4  table name written into the code ('Tasks'); read it from an environment variable
  MUST FIX    handler.py:5  writes the whole event as the item; build the item from the fields the lab teaches
  MUST FIX    handler.py:6  logs the whole event; log the task id and the result only
  MUST FIX    policy.json  action 'dynamodb:*' allows every operation; allow only the one the function calls
  MUST FIX    policy.json  resource '*' covers every table in the account; name the lab's table
  SHOULD FIX  handler.py:5  unconditional write; a retry overwrites silently
  SHOULD FIX  handler.py:7  returns 'ok'; return a status and the task id so the checker can tell what happened
  OPTIONAL    handler.py:4  client created inside the handler; create it once, outside, so warm invocations reuse it
  6 must fix, 2 should fix, 1 optional

step 2: run the submitted handler twice with the same task
  call 1: 'ok'
    log: {'userId': 'u-7', 'taskId': 't-1', 'title': 'attempt 1'}
  call 2: 'ok'
    log: {'userId': 'u-7', 'taskId': 't-1', 'title': 'attempt 2'}
  the table took 2 writes and holds 1 item, titled 'attempt 2': the retry replaced the first write silently

step 3: review the fixed handler and policy
  no automated findings

step 4: run the fixed handler
  call 1:        {'status': 'created', 'taskId': 't-1'}
    log: saved task t-1
  call 2:        {'status': 'duplicate', 'taskId': 't-1'}
  missing title: {'status': 'error', 'message': 'Missing fields: title'}
  the table holds 1 item, titled 'Write the lab'

step 5: left for a person
  - Does this step serve a stated objective, and is the learner writing the part it teaches?
  - Does the lab's checker fail on the untouched lab, and pass for more than one right answer?
  - Is the failure a learner will hit the one the lab means to teach?
  - Will a newcomer following the text reach this step with what it assumes?
```

**Step 4: read the machine's findings**

Six must-fix findings, and none of them needed a person. The region and table
name are written into the code, so the function breaks in any other region or
deployment. Lambda already gives a function its region in the reserved
`AWS_REGION` variable, and its best practices say to pass names like the table
through environment variables. The whole event is stored as the item and
printed to the log, so anything a learner sends is kept and logged. The policy
allows every DynamoDB action on every table in the account, which is the habit
the lab would be teaching. All six are patterns a parser and a policy validator
can find, so they belong in the pipeline, not in a reviewer's comments.

**Step 5: read what the two runs show**

The submitted function returns `'ok'` twice, and the second call replaces the
first item without saying so: the table took two writes and holds one item. A
learner who retries a step, or a checker that runs twice, cannot tell. The fixed
function rejects the second write with a clear `duplicate` status, refuses an
event with a missing field, and logs the task ID rather than the event.

**Step 6: read what is left**

Four questions no check here can answer. They need a reviewer who has run the
lab as a learner, and they are where the review's time should go.

**What you built.** A mechanical review that labels its findings, a run of both
versions that shows what an unconditional write does to a retry, and a short
list of questions that are a reviewer's real job. Every finding a machine made
here is a comment a reviewer no longer has to write.

## Reference

### The five questions, in order

| Question | Look for | Red flag |
|---|---|---|
| Does it teach? | Each task serves a stated objective; the learner writes the part the objective is about; the checker verifies outcomes | Steps with no objective; a checker that only looks for a resource name |
| Is it safe? | Narrow actions and resources; no secrets; bounded cost; separate resources per learner | `*` actions or resources; a credential in a sample; a shared table |
| Will it run the same every time? | Clean start, every supported region, idempotent writes, everything removed at the end | Works only the first time; depends on a hand-made resource |
| Will a failure make sense? | Specific errors with a next step; structured results; logs that name the step | Silent failure; `return "ok"`; a catch-all that hides the cause |
| Can it be maintained? | Pinned versions; each setting in one place; comments that say why | Unpinned dependencies; settings repeated across files |

### Comment labels

| Label | Use for | Blocks release? |
|---|---|---|
| Must fix | Safety, correctness, anything that will not run the same every time | Yes |
| Should fix | Clarity for learners, upkeep | Not alone; the author decides with the reviewer |
| Optional | Style, ideas, preferences | No, and say so |

Write each comment as the risk, why it matters to a learner or the team, and a
concrete fix, one sentence each. Ask when unsure ("what happens if the table
already exists?") rather than asserting.

### When to block

- A broad permission, a secret, shared state between learners, or uncontrolled cost.
- No scripted solution, or a checker that cannot fail.
- A step a newcomer following the text cannot complete.
- Anything left behind after teardown.

### What to automate, and with what

| Finding | Tool |
|---|---|
| Template errors and invalid property values | cfn-lint, which checks templates against CloudFormation's resource schemas |
| Overly broad or invalid policies | IAM Access Analyzer policy validation (`aws accessanalyzer validate-policy`) |
| Hardcoded region, table names, whole-event writes and logging | A parser over the handler, like the drill on this page; see [custom linters](custom-linters.md) |
| Hardcoded partitions and accounts, bare sleeps | The [publishing gate](lab-publishing.md) |
| Secrets in code or templates | A secrets scan in CI |
| Anything that fails when actually run | The [health run](ephemeral-environments.md), including a checker run on the untouched lab |

## Building it for real

The drill reviews one function and one policy. A real catalog has templates,
checkers, solution scripts, many authors and a release schedule. These are the
questions to settle.

**Order: read first or run first?** Run first. Deploy the lab in a fresh
sandbox account and follow the text as a learner before reading the code; the
judgment findings in step 6 mostly appear in the first ten minutes of doing the
lab and never appear from reading it. Then read the permissions and template,
where the costliest problems are, then the code and checker.

**Automation: what must pass before a person looks?** Everything in the
automation table above, run on the pull request, with messages written for the
author. A reviewer who opens a lab with failing checks should stop and say so,
not review around them.

**Checkers: how do you review the code that scores learners?** Run it on the
untouched lab, where it must fail, and on the scripted solution, where it must
pass. Then try a second correct answer, such as a different but valid policy or
key choice, and make sure it passes too. A checker that accepts only one
spelling of the right answer teaches copying.

**Policies: how far can review rely on the policy validator?** For grammar and
known risky patterns, a long way; for whether this lab needs this action, not
at all. Pair the validator with the [sandbox guardrails](learner-sandbox-guardrails.md)
check, which asks the policy simulator about the specific actions a learner must
and must not be able to take.

**Owners: who reviews what?** A content owner reviews whether the lab teaches; an
engineer reviews roles, templates, the pipeline and shared libraries. Use the
repository's code owners file so a change to a policy or a shared helper
requires an engineer even when the author is not one, as [docs review](docs-review.md)
describes for documentation.

**Disagreement: what happens when an author pushes back?** Ask what they are
trying to achieve and offer an alternative that serves it. Hold the line only on
must-fix findings, and escalate only safety. Everything labeled optional is the
author's call.

**Repeats: what do you do with a finding you keep making?** Turn it into a check.
The second time the same comment appears in a month, it belongs in the parser or
the gate, which is how the drill's checks would be found in a real catalog.

**Speed: how fast must review be?** Fast enough that authors do not batch their
changes to avoid it: a first response within a working day, and must-fix
findings returned together rather than one per round.

## Explaining it to your team

**How to explain it.** "We review labs in a fixed order: does it teach, is it
safe, will it run the same every time, will a failure make sense, can it be
maintained. The pipeline catches the mechanical problems, so the reviewer runs
the lab as a learner and spends their time on whether it teaches."

**The follow-up you will get is "isn't this a lot of process for a lab?"** A
lab is code that strangers run in real accounts with no engineer nearby. A role
that allows everything, in a lab taken by a thousand learners, is a thousand
accounts taught the wrong habit, and some of them will copy it into production.

**The tradeoff to name.** Strict review slows authors who are not engineers, and
a review that blocks too often teaches them to avoid it. The labels and the
automation are there to keep blocking rare and predictable. For a small catalog
with one author who is also the engineer, a checklist and the automated checks
may be enough.

**One sharper point.** The most valuable thing a reviewer does is run the lab.
Almost everything a machine cannot find shows up in the first ten minutes of
following the text as a newcomer would, and almost none of it shows up from
reading the code.

## Putting it into practice

**The work product.** A pull request template with the five questions, the
automated checks from the table running on every lab change, a comment label
convention, and a short written list of what blocks release.

**Three things to do, in order:**

1. Run the golden path, then add one more finding to the drill's checks that
   your own labs need, such as a resource created in a loop with no cap.
2. Take a lab you did not write, run it as a learner in a fresh account, and
   only then read its code; count how many findings came from running it.
3. Put IAM Access Analyzer policy validation and cfn-lint on every lab pull
   request, and check that the lab's checker fails on the untouched lab.

**How to tell it is working.** Review comments shift from naming and wildcards
to teaching and design, because the tools now make the mechanical ones. Authors
see must-fix findings before a reviewer does, and labs stop arriving with roles
that allow everything.

### How this would be demonstrated elsewhere

Review needs two people and a lab one of them did not write, and these
repositories have one author. The drill shows the mechanical half for real; the
half that matters most needs a reviewer and an author.

**What you need.** A lab catalog with more than one author, and a lab you did
not write.

**What a learner would do.** Review ten lab changes. For each comment, label it
must fix, should fix or optional, and record whether a check could have made it.
Then run the lab as a learner before reading its code, and note which findings
only appeared from running it.

**What you would see.**

| Comment kind | What to do with it |
|---|---|
| Mechanical: hardcoded values, wildcards, formatting | Automate; making these by hand is waste |
| Behavioral: retries, failures, cleanup | Partly automatable, through the health run |
| Teaching: objectives, the learner's part, the checker | Only a person, and only after running the lab |
| Preference with no stated reason | Label it optional, or drop it |

**How you would know it had failed.** Most comments are still mechanical after
the checks are in place, or authors stop asking for review.

**Why it does not commit.** The comments live in other people's pull requests.
What a repository can show is the checks that exist because a reviewer got tired
of making the same comment, which is what the drill is.

## Further reading

Each source was opened and checked on 9 December 2026.

- [Security best practices in
  IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html),
  AWS IAM User Guide. Least privilege, validating policies with IAM Access
  Analyzer, conditions, and temporary credentials for people and workloads.
- [IAM Access Analyzer policy
  validation](https://docs.aws.amazon.com/IAM/latest/UserGuide/access-analyzer-policy-validation.html),
  AWS IAM User Guide. The four kinds of finding, and running validation from
  the CLI or API in a pipeline.
- [Best practices for working with AWS Lambda
  functions](https://docs.aws.amazon.com/lambda/latest/dg/best-practices.html),
  AWS Lambda Developer Guide. Clients outside the handler, environment variables
  for operational parameters, least-privilege roles and idempotent code.
- [Condition expressions](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Expressions.ConditionExpressions.html),
  Amazon DynamoDB Developer Guide. Using `attribute_not_exists` so a `PutItem`
  cannot overwrite an existing item.
- [How to write code review
  comments](https://google.github.io/eng-practices/review/reviewer/comments.html),
  Google Engineering Practices. Courtesy, explaining why, guidance versus
  solutions, and labeling minor or optional comments.
- [cfn-lint](https://github.com/aws-cloudformation/cfn-lint), AWS
  CloudFormation on GitHub. The CloudFormation linter: schema validation,
  best-practice rules and custom rules.

## Related

- [Reviewing documentation](docs-review.md), the same split between judgment and automation, for prose
- [Learner sandbox guardrails](learner-sandbox-guardrails.md), what a learner's role must never allow, checked against the simulator
- [Lab publishing pipelines](lab-publishing.md), the gate that catches the mechanical rules before review
- [Custom linters](custom-linters.md), for turning a repeated review comment into a check
- [Ephemeral lab environments](ephemeral-environments.md), the run that catches what review cannot see
