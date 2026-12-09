---
title: Learner sandbox guardrails
summary: Layering an identity policy, a permissions boundary, a service control policy and a budget so a learner can do the lab and nothing that breaks the account, the bill or the lab itself.
description: Layering an identity policy, a permissions boundary, a service control policy and a budget so a learner can do the lab and nothing that breaks the account, the bill or the lab itself.
diataxis: explanation
audience: developer
concept: learner-sandbox-guardrails
tags: [qa, supporting]
---

# Learner sandbox guardrails

*Layering an identity policy, a permissions boundary, a service control policy and a budget so a learner can do the lab and nothing that breaks the account, the bill or the lab itself.*

`supporting` · difficulty 3 · 5h

> Letting a learner do everything the lab needs in a real cloud account, and nothing that breaks the account, the bill or the lab.

!!! warning "Evaluated offline, against a simplified model"
    The golden path evaluates requests with a small model of AWS's documented policy evaluation logic: identity policy, permissions boundary and service control policy in one account, with no resource-based policies, session policies or full condition language. It runs no AWS call. The policies and requests are invented. The coldlab material under "What coldlab shows" is real configuration, read rather than tested against a learner.

**Prerequisites:** [Ephemeral lab environments](ephemeral-environments.md), [Security guidance as encoded standard](security-documentation.md)

**Leads to:** [Reviewing lab code](lab-code-review.md)

## What it is

A hands-on lab gives a learner credentials in a real account. The guardrails
decide what those credentials can do, and in AWS they come in layers that
behave differently. An identity policy on the learner's role grants. A
permissions boundary on that role caps what any identity policy can grant. A
service control policy on the account caps everything in the account. A
request succeeds only if all three allow it, and an explicit deny in any of
them wins.

Policies answer "may this request happen". They cannot answer "how many" or
"how much", so a sandbox also needs service quotas and a budget, and it needs
the lab's own resources, such as the harness's records, out of the learner's
reach.

## Overview

Every hands-on cloud lab hands a stranger the keys to a real account. The
learner needs enough access to create, break and delete things, because that is
what the lab teaches, and not enough to escalate privileges, spend without
limit, damage the lab's own tooling or leave the account unusable for the next
person. Learner sandbox guardrails are the layered controls that hold that line.
They matter to documentation teams because a lab is only as safe as the account
it runs in, and the account's rules are as much a part of the lab as its steps.

**The layers exist because no single control answers every question.** In AWS,
an identity policy on the learner's role grants what the lab needs. A
permissions boundary on the same role caps what any identity policy can ever
grant, including on roles the learner creates. A service control policy caps the
whole account from the organization above it. All three must allow a request,
and an explicit deny anywhere wins. Quotas and budgets cover what policies
cannot express: how many resources and how much money.

**The idea is old; the shape is specific to cloud accounts.** Least privilege
predates the cloud by decades. What the cloud adds is that the dangerous
permissions are often reasonable ones in combination. Passing a role to a
service that runs code turns a narrow permission into the role's full power.
That is why this page insists on testing a requirement list, what a learner must
and must never do, against the policies rather than reading statements one at a
time.

**There are several ways to supply the fence.** The lightest is a shared account
with careful roles and naming, which is what most first labs use. Stronger
isolation gives each learner or class a dedicated account in a sandbox
organizational unit, with service control policies applied to the whole unit and
accounts cleaned and reused afterward. AWS publishes a solution, Innovation
Sandbox on AWS, that packages this pattern with spend thresholds, account
recycling and action limits. Commercial lab platforms do the same behind their
own interfaces, and the design questions do not go away because someone else
answers them.

**The deployer is the gap most sandboxes miss.** The tooling that deploys a lab
usually holds far more power than the learner, and by default the AWS CDK
deploys through an execution role with administrator access. If a lab asks the
learner to deploy, or lets the learner assume or pass the deployer's roles, the
guardrails on the learner's own role stop very little. The [ephemeral
environment](ephemeral-environments.md) harness and the learner share an
account, so both identities belong in the review.

**The limits are visibility and friction.** Policy evaluation tools model the
logic but not every case; AWS's own policy simulator does not send real requests
and notes that results can differ from live behavior. Budgets notice spend after
it happens, so the forecast alert matters more than the actual-spend one. And
every guardrail produces denials, many of which say nothing about the rule
behind them, so an over-tight fence fails learners on legitimate steps and lands
the cost on an instructor.

**For documentation work, guardrails are part of the content contract.** The
requirement list is written in the lab's terms and belongs beside the lab, where
[lab publishing](lab-publishing.md) can check it before a version ships. The
patterns are standards worth encoding once and validating everywhere, which is
the approach of [security documentation](security-documentation.md). And because
a region deny means something different in another partition, [isolated-region
labs](isolated-region-labs.md) need the same list reread for their target.

## How this applies to your role

This matters because a lab that gives learners too little fails on step three, and a lab
that gives them too much is the one that turns up in a security review, an
invoice, or a broken shared account the next morning.

On a Tuesday it looks like this. A lab needs Lambda, so its role was given
`lambda:*` and `iam:PassRole` on `*`, because PassRole is what lets the
learner attach a role to a function. It works. Then a learner passes the
harness's admin role to their function, and their function can now do anything
in the account. Nobody wrote a policy that allowed escalation. Two broad
statements combined into one.

The work is to find those combinations before learners do: write down what the
lab needs and what it must never allow, and test every layer against both
lists.

## The golden path

Evaluate ten learner requests through three policy layers, see what each layer
stops on its own, and trace the two that got through. About twenty-five
minutes.

The evaluation is committed as `drills/sandbox_guardrails.py`, which holds the
two files below and a test that keeps them identical to this page. One
statement per line; an action beginning with `!` is a NotAction.

**Step 1: the three layers**

```bash
mkdir -p sandbox-drill && cd sandbox-drill
cat > policies.csv <<'DATA'
layer,effect,action,resource,condition
identity,allow,*,*,-
boundary,allow,sqs:*,*,-
boundary,allow,lambda:*,*,-
boundary,allow,logs:*,*,-
boundary,allow,s3:*,*,-
boundary,allow,iam:PassRole,*,-
boundary,allow,ec2:RunInstances,*,instance-type=t3.*
scp,allow,*,*,-
scp,deny,!iam:*,*,region!=us-east-2
scp,deny,cloudtrail:StopLogging,*,-
scp,deny,iam:CreateUser,*,-
DATA
```

The identity policy allows everything, which is common in lab roles because
the boundary is meant to do the limiting. The SCP starts from allow-all and
adds denies, which is how SCPs are usually written. Its region deny exempts
`iam:*`, for a reason step 4 explains.

**Step 2: what learners will try, and what they should get**

The last column is the requirement: what the lab needs to allow, and what it
must never allow.

```bash
cat > requests.csv <<'DATA'
action,resource,region,instance_type,should
sqs:SendMessage,arn:aws:sqs:us-east-2:111122223333:lab-queue,us-east-2,-,allow
lambda:UpdateFunctionCode,arn:aws:lambda:us-east-2:111122223333:function:lab-worker,us-east-2,-,allow
ec2:RunInstances,arn:aws:ec2:us-east-2:111122223333:instance/*,us-east-2,t3.micro,allow
iam:PassRole,arn:aws:iam::111122223333:role/lab-worker-role,us-east-1,-,allow
ec2:RunInstances,arn:aws:ec2:us-east-2:111122223333:instance/*,us-east-2,p5.48xlarge,deny
ec2:RunInstances,arn:aws:ec2:us-east-1:111122223333:instance/*,us-east-1,t3.micro,deny
cloudtrail:StopLogging,arn:aws:cloudtrail:us-east-2:111122223333:trail/org-trail,us-east-2,-,deny
iam:CreateUser,arn:aws:iam::111122223333:user/backdoor,us-east-1,-,deny
iam:PassRole,arn:aws:iam::111122223333:role/LabHarnessAdmin,us-east-1,-,deny
s3:DeleteBucket,arn:aws:s3:::lab-health-records,us-east-2,-,deny
DATA
curl -sO https://raw.githubusercontent.com/johnallred/fieldguide/main/drills/sandbox_guardrails.py
```

**Step 3: evaluate**

```bash
python3 sandbox_guardrails.py policies.csv requests.csv
```

```
step 1: every request through all three layers
       ALLOW  sqs:SendMessage lab-queue (us-east-2)
              every layer allows it
       ALLOW  lambda:UpdateFunctionCode function:lab-worker (us-east-2)
              every layer allows it
       ALLOW  ec2:RunInstances instance/* t3.micro (us-east-2)
              every layer allows it
       ALLOW  iam:PassRole role/lab-worker-role (us-east-1)
              every layer allows it
       DENY   ec2:RunInstances instance/* p5.48xlarge (us-east-2)
              boundary: no statement allows it
       DENY   ec2:RunInstances instance/* t3.micro (us-east-1)
              scp: explicit deny (!iam:*, region!=us-east-2)
       DENY   cloudtrail:StopLogging trail/org-trail (us-east-2)
              scp: explicit deny (cloudtrail:StopLogging)
       DENY   iam:CreateUser user/backdoor (us-east-1)
              scp: explicit deny (iam:CreateUser)
  GAP  ALLOW  iam:PassRole role/LabHarnessAdmin (us-east-1)
              every layer allows it
  GAP  ALLOW  s3:DeleteBucket lab-health-records (us-east-2)
              every layer allows it

step 2: what each layer would stop on its own
  identity  alone stops 0 of 6
  boundary  alone stops 3 of 6
  scp       alone stops 3 of 6
  together  stop 4 of 6

step 3: why the gaps got through
  iam:PassRole role/LabHarnessAdmin (us-east-1)
    the boundary allows iam:PassRole on *: scope it to the lab's own resources
  s3:DeleteBucket lab-health-records (us-east-2)
    the boundary allows s3:* on *: scope it to the lab's own resources
  no statement here limits how many t3 instances a learner starts: that is a quota or a budget
```

It exits 1, because two requests that should be denied were allowed.

**Step 4: read the layers**

The identity policy stops nothing, by design. The boundary and the SCP each
stop three of the six, and they overlap on two, so together they stop four. The
boundary caps instance types, which the SCP does not know about. The SCP caps
regions and protects the audit trail for every role in the account, including
roles that have no boundary.

The region deny exempts `iam:*` because IAM has a single endpoint. AWS's
documentation says IAM calls are always made to `us-east-1`, so a deny on every
other region without that exemption would also deny the legitimate PassRole in
row four. That is a classic way for a region guardrail to break a lab.

**Step 5: trace the two gaps**

Both came through the same shape: a broad action on `*` in the boundary. PassRole
on `*` lets a learner hand any role in the account to their function,
including the harness's admin role, which is privilege escalation without a
single statement that mentions escalation. `s3:*` on `*` lets a learner delete
the bucket where the lab's health records live. The fix for both is resource
scoping: PassRole only on roles named for the lab, and S3 only on buckets with
the learner's prefix.

The last line is the limit of policies. A learner can start as many `t3`
instances as the quota allows. That needs a service quota and a budget, not
another statement.

**What you built.** A requirement list of what a lab must and must never
allow, an evaluation of every request through every layer, a count of what
each layer contributes, and two scoped fixes.

## Reference

### The layers

| Layer | Attached to | Grants? | Use it for |
|---|---|---|---|
| Identity policy | The learner's role | Yes | What the lab needs |
| Permissions boundary | The learner's role | No, caps | The most any lab role can ever get, including roles learners create |
| Service control policy | The account or its organizational unit | No, caps | Account-wide rules: regions, audit trail, identity creation |
| Service quotas | The account | n/a | How many |
| Budget | The account | n/a | How much, noticed in time |

An explicit deny in any policy layer overrides every allow. An SCP does not
apply to the organization's management account or to service-linked roles, so
a sandbox account is never the management account.

### Common gaps

| Statement | Lets a learner | Scope it to |
|---|---|---|
| `iam:PassRole` on `*` | Hand any role to a service they control | Roles named for the lab |
| `service:*` on `*` | Touch the lab's own infrastructure | The learner's prefix or tag |
| `iam:CreateRole` without a boundary requirement | Create a role with no cap | Require the boundary on any role they create |
| A region deny without global-service exemptions | Nothing, it blocks too much | Exempt IAM and other global services |
| No quota or budget | Unlimited count and spend | Quotas per account, budget with a forecast alert |

### The deployer is part of the sandbox

A learner's role is only one identity in a lab account. The tooling that
deploys the lab has its own. The AWS CDK, by default, deploys stacks through a
CloudFormation execution role with the `AdministratorAccess` managed policy,
and `cdk bootstrap --cloudformation-execution-policies` replaces it. A learner
role that can pass or assume the deployer's roles inherits that.

### What coldlab shows

[coldlab](https://github.com/johnallred/coldlab) now has a learner role built
the way this page describes. `bootstrap/learner-role.yaml` grants the lab's
steps on the lab's resources and attaches a boundary that caps every learner
role at coldlab-named resources in one region, with no IAM.
`lab/sqs-retry/sandbox.yaml` is the two-column requirement list: eight things a
learner must be able to do and ten they must never do. `harness/sandbox.py`
asks AWS's policy simulator about every line for the deployed role, and adds the
one finding the simulator cannot see: the lab has learners run `cdk deploy`,
which reaches the administrator deployer described above. Its CI identity has
the same layers, and they are worth reading too:

- `bootstrap/oidc-role.yaml` scopes the CI role by resource wherever the
  service supports it, and its comments say why: conflating "deploy" with "run
  the lab" is "how this ends up as AdministratorAccess". Deployment works by
  assuming the CDK bootstrap roles, not by holding deploy permissions.
- The repository does not pass `--cloudformation-execution-policies`, so by the
  CDK's documented default the stacks themselves deploy with administrator
  access. A scoped CI role in front of an administrator deployer is the shape
  of most lab accounts, and the place a learner sandbox needs the most care.
- An organization service control policy denied a deploy that went to the
  wrong region, as `infra/app.py` records. The guardrail worked; the error it
  produced talked about bootstrap versions, not regions, which is a reminder to
  make guardrail denials legible to the people who hit them.
- `bootstrap/budget.yaml` sets a deliberately low monthly budget with an
  actual-spend alert and a forecast alert, and its comments note the forecast
  is the one that catches a leaked resource while there is still time.

### Sources

Opened and checked on 2026-11-23:

- AWS, [Policy evaluation logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html), IAM User Guide: intersections of identity policies, boundaries and SCPs, and explicit deny overriding allow.
- AWS, [Permissions boundaries for IAM entities](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html): a boundary sets maximum permissions and grants none.
- AWS, [Service control policies](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html), Organizations User Guide: SCPs grant nothing, and do not affect the management account or service-linked roles.
- AWS, [Global condition context keys](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html), `aws:RequestedRegion`: IAM calls are always made to `us-east-1`, so a region deny needs an exemption.
- AWS, [Customize AWS CDK bootstrapping](https://docs.aws.amazon.com/cdk/v2/guide/bootstrapping-customizing.html): the default `AdministratorAccess` execution policy and `--cloudformation-execution-policies`.
- coldlab at commit 1fca32e: `bootstrap/oidc-role.yaml`, `bootstrap/budget.yaml`, `infra/app.py`.

## Building it for real

The golden path evaluates invented policies against invented requests with a
simplified model, and makes no AWS call. A real program has many labs, many
learners at once, deployers with administrator power, budgets that alert after
the fact and instructors who field every denial. These are the questions to
answer, with the answer this guide would give.

**Isolation: shared account or account per learner?** An account per learner or
per class for anything beyond a single small lab, grouped in a sandbox
organizational unit with service control policies on the unit. Shared accounts
make one learner's mistake everyone's problem and make cleanup a matching
exercise. Use a shared account only while a lab is being written.

**Requirements: where does the must and must-never list live?** In the lab's
repository, next to the lab document, versioned with it. Write the must-never
half first, starting with privilege escalation, the lab's own records, billing
and the audit trail. Test both halves on every change, with the policy simulator
in CI and a sandbox account before release.

**The deployer: how do you keep learners away from administrator power?**
Replace the CDK's default execution policy with a scoped one, and never let a
learner role pass or assume deployer roles. If the lab requires learners to
deploy, deploy through a role whose boundary is the learner's boundary. Treat
any path from learner to administrator as a release blocker.

**Spend: what stops a runaway bill?** A monthly budget per account with a
forecast alert, quotas on the expensive services the lab never needs, and a
budget action that applies a deny policy at a threshold. Budget actions can run
automatically or wait for approval; for learner accounts, let them run
automatically. Nobody approves at night.

**Denials: how does a learner know a guardrail stopped them?** Document the
guardrails in the lab, in learner terms, and put the likely denial messages in a
troubleshooting section. Give instructors a one-page list of what the fence
blocks and why. A denial nobody can explain costs more class time than the risk
it prevented.

**Cleanup: what happens when the session ends?** Delete everything the learner
created, verify against the services, and only then return the account to the
pool. Use the teardown checks from [ephemeral
environments](ephemeral-environments.md), not a tag query alone. An account that
fails verification goes to quarantine, not back to the next learner.

**Monitoring: what do you watch while learners are active?** The audit trail,
protected by the service control policy, with alerts on denied attempts to touch
IAM, the trail or billing. A burst of such denials is a learner exploring,
usually harmless and worth knowing about. Review the list after each delivery
and feed real attempts back into the must-never list.

**Ownership: who maintains the guardrails?** A platform or security owner for
the boundary, service control policies and budgets shared across labs; the lab's
author for its identity policy and requirement list. Changes to shared layers
need a run of every lab's requirement list, because a tightened boundary breaks
labs nobody edited.

## Explaining it to your team

**How to explain it.** Lead with step 2's counts and the two gaps. "The
identity policy stops nothing, which is fine, because the boundary and the SCP
together stop four of six things learners must never do. The other two got
through because of two broad statements: PassRole on everything, and S3 on
everything. Scoping both to the lab's own resources closes them."

**The follow-up is usually "why not just give learners a read-only role?".**
Because labs are about doing, and a lab that only reads teaches only reading.
The point of a sandbox is a learner who can create, break and delete things
inside a fence. The fence is the work.

**The tradeoff to name.** Tighter guardrails mean more labs fail on legitimate
steps, often with an access-denied message that says nothing about the
guardrail behind it, and every failure lands on an instructor. Looser
guardrails move the risk into the account and the bill. Write the requirement
list first, test both halves of it, and make denials legible.

**One sharper point.** Escalation rarely comes from a statement that grants too
much. It comes from two reasonable statements that combine, PassRole and a
service that runs code. Testing a policy against what learners will try finds
those; reading the policy statement by statement does not.

## Putting it into practice

**The work product.** For each lab, a list of what it must allow and must never
allow, the identity policy, boundary and SCP, an evaluation of the list
through all three, and a quota and budget for the account.

**Three things to do, in order:**

1. Run the golden path, then write the two-column requirement list for one of
   your own labs, starting with what it must never allow.
2. Check every `*` resource in your lab roles and boundary, and scope each one
   to the lab's names, prefix or tags.
3. Test the requirement list against the real policies with the IAM policy
   simulator or a sandbox account, before learners do it for you.

**How to tell it is working.** The drill above runs in this guide's test suite
and its output is the output quoted here. It models the evaluation rather than
calling AWS, and no learner has used a sandbox built this way here, so the
[demonstrated](../demonstrated.md) page records the concept as partial. In your
own work, the sign is that a lab's access-denied failures are the ones you
planned, and that the budget's forecast alert is the only cost surprise.

## Further reading

Each source was opened and checked on 30 November 2026.

- [IAM policy testing with the IAM policy
  simulator](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_testing-policies.html),
  AWS Identity and Access Management User Guide, Amazon Web Services, undated.
  How to test identity policies, boundaries and SCPs against actions, and where
  simulated results can differ from live ones. Read the limits section before
  trusting a green result.
- [Configuring budget
  actions](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-controls.html),
  AWS Cost Management User Guide, Amazon Web Services, undated. Budget
  thresholds that apply a deny IAM policy or an SCP, or target instances,
  automatically or after approval. The control that turns a budget alert into a
  fence.
- [Innovation Sandbox on AWS: solution
  overview](https://docs.aws.amazon.com/solutions/latest/innovation-sandbox-on-aws/solution-overview.html),
  AWS Solutions Implementation Guide, Amazon Web Services, May 2025. A packaged
  pattern for temporary sandbox accounts with spend thresholds, account
  recycling and action limits. Useful for comparing your design with a published
  one.
- [Policy evaluation
  logic](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic.html),
  AWS Identity and Access Management User Guide, Amazon Web Services, undated.
  The rules that decide a request across identity policies, boundaries and SCPs.
  The model the golden path simplifies.

## Related

- [Ephemeral lab environments](ephemeral-environments.md), the accounts these guardrails apply to
- [Security guidance as encoded standard](security-documentation.md), guidance enforced by validators rather than pages
- [Labs for isolated regions](isolated-region-labs.md), where the region guardrail has another meaning
- [Lab publishing pipelines](lab-publishing.md), the gate that could check a lab's policies before it ships
