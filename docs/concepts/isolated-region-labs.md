---
title: Labs for isolated regions
summary: Finding what stops a lab built in a commercial AWS region from running in another partition or an isolated region, and separating the lab, which can be made portable, from the tooling that tests it.
description: Finding what stops a lab built in a commercial AWS region from running in another partition or an isolated region, and separating the lab, which can be made portable, from the tooling that tests it.
diataxis: explanation
audience: developer
concept: isolated-region-labs
tags: [qa, supporting]
---

# Labs for isolated regions

*Finding what stops a lab built in a commercial AWS region from running in another partition or an isolated region, and separating the lab, which can be made portable, from the tooling that tests it.*

`supporting` · difficulty 3 · 5h

> Making a lab that runs in one AWS partition run in another, including isolated regions with no route to the public internet.

!!! warning "Nothing here ran outside a commercial region"
    No GovCloud, China or isolated-region account was available, so nothing on this page was run in one. The partition facts were checked against AWS's documentation and the partition data published in AWS's own SDK. The target service list in the golden path is invented. The audit of coldlab in step 5 is real, but it is a scan for assumptions, not a deployment: it shows what would have to change, not that the changed lab works.

**Prerequisites:** [Lab publishing pipelines](lab-publishing.md), [Multi-platform parity](multi-platform-parity.md)

## What it is

AWS groups its regions into partitions. Each partition has its own ARN
prefix, an account belongs to exactly one, and some partitions use their own
DNS suffix for service endpoints. The commercial partition is `aws`; GovCloud
is `aws-us-gov`; China is `aws-cn`; and AWS's SDKs also list isolated
partitions whose endpoints are not under `amazonaws.com` at all.
A lab that hard-codes the commercial partition fails there, which an [ephemeral environment](ephemeral-environments.md) run inside that partition would catch.

A lab written in a commercial region carries assumptions that only hold there:
an ARN that begins `arn:aws:`, an endpoint that ends `amazonaws.com`, a region
name, a `pip install` or `curl` that reaches the public internet while the lab
runs, and services that every commercial region offers and a given isolated
region may not. None of these fails where the lab was written. All of them
fail on arrival somewhere else.

## Overview

Most lab authors never see an AWS region outside the commercial partition, and
most of the regions they never see are the ones where training is hardest to
deliver. Government, sovereign and classified customers run in partitions that
are separate by design: separate accounts, separate ARNs, sometimes separate
DNS, and in some cases no route to the public internet. A lab that works
everywhere its author has tried can fail on its first step there. This concept
is the practice of finding those failures before anyone ships the lab, and of
being clear about which part of the lab system can follow it.

**Partitions are the reason a lab cannot simply be copied.** A partition is a
group of regions with its own ARN prefix and its own accounts; credentials and
roles never cross between partitions. GovCloud (US) is the best known example:
AWS describes it as isolated regions for sensitive U.S. government workloads,
with administrative access limited to U.S. citizens. China has its own partition
and endpoint suffix. AWS's SDK also lists isolated partitions with endpoint
suffixes that are not under `amazonaws.com`, and AWS markets classified regions
accredited for secret-level data. You will rarely get an account in the
strictest of these, which is why this page works from documentation and scans
rather than deployments.

**The failures fall into three kinds, and each needs a different fix.**
Literals, such as a partition prefix, an endpoint, a region or an account ID,
have portable forms: CloudFormation's `AWS::Partition` and `AWS::URLSuffix`
pseudo parameters, SDK endpoint resolution, and variables set once. Run-time
downloads, such as `pip install` or `curl` during a lab, have no substitute and
must move into the lab image or a mirror inside the target, which is the same
discipline [reproducible environments](reproducible-environments.md) apply
locally. Missing services are a design question: rewrite the step or do not
publish there.

**The lab and its tooling are separate portability problems.** A lab document
and its template are text and can be made portable with modest effort. The
harness that tests the lab nightly usually depends on hosted
[CI](documentation-ci.md) runners, a public identity provider and packages
fetched on every run, none of which may reach an isolated region. That is the
most useful finding the golden path produces, and the one most often missed: a
lab can be ready to publish somewhere it cannot yet be monitored, so its
[ephemeral environment](ephemeral-environments.md) record would stop at the
boundary.

**The alternatives are porting by trial and building strict from the start.**
Porting by trial means deploying, failing, fixing and repeating, with each round
trip needing someone who has access to the target. Writing every lab to the
strictest target costs effort on labs that will never leave a commercial region.
The page's middle position, cheap rules enforced everywhere and expensive
decisions deferred until a lab is requested elsewhere, is closer to how
[multi-platform parity](multi-platform-parity.md) handles one product on several
platforms.

**The limits are evidence and access.** A scan finds patterns, not behavior. It
cannot tell you that a service available in the target behaves differently
there, that a feature ships later, or that a policy in the customer's account
blocks a call. Service availability changes, so a target list is a snapshot with
a date. And the final proof, a run inside the target partition, needs an account
and often a person with clearance that a documentation team does not have.

**For documentation work, the value is moving the cost earlier.** Rules like "no
partition literals" and "no downloads at lab time" belong in the [lab
publishing](lab-publishing.md) gate, where they cost a commercial lab nothing.
They decide whether a later request to deliver in a new region takes an
afternoon of reading a list or a month of failed deploys.

## How this applies to your role

This matters because labs for isolated or government regions are written by people who
mostly work in commercial ones, and the cost of an assumption is paid by an
instructor in a room you cannot enter.

On a Tuesday it looks like this. A lab that has run nightly for months is
requested for a dedicated region. It deploys, then fails at step one, where
the learner runs `pip install` and there is no route out. Fixed, it fails
again, because the template attaches a managed policy by an ARN that begins
`arn:aws:`. Fixed again, the third step starts a Step Functions execution, and
the target region does not offer it. Three round trips, each one needing
someone with access to the target, for problems a scan could have listed in
seconds before anything was sent.

There is a second, quieter problem. Even when the lab is fixed, the system
that tests it usually is not portable: hosted [CI](documentation-ci.md) runners, a public identity
provider, packages installed from public indexes on every run. A lab can be
ready for an isolated region while its health checks cannot follow it there.

## The golden path

Audit a lab's template and document against a target region's service list,
then run the same audit over a real repository. About twenty-five minutes.

The audit is committed as `drills/partition_audit.py`, which holds the three
files below and a test that keeps them identical to this page. The template,
lab and target list are invented.

**Step 1: the template**

```bash
mkdir -p partition-drill && cd partition-drill
cat > template.yaml <<'DATA'
Resources:
  Queue:
    Type: AWS::SQS::Queue
  WorkerRole:
    Type: AWS::IAM::Role
    Properties:
      ManagedPolicyArns:
        - arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
  Worker:
    Type: AWS::Lambda::Function
    Properties:
      Environment:
        Variables:
          QUEUE_ENDPOINT: https://sqs.us-east-1.amazonaws.com
  Flow:
    Type: AWS::StepFunctions::StateMachine
  BucketPolicy:
    Type: AWS::S3::BucketPolicy
    Properties:
      PolicyDocument:
        Statement:
          - Resource: !Sub arn:${AWS::Partition}:s3:::${Bucket}/*
DATA
```

**Step 2: the lab document and the target**

The target list stands in for the service list of the region you are
publishing to. Real availability comes from the provider's own list for that
region; this one is invented.

````bash
cat > lab.md <<'DATA'
# Retries with a state machine

## Set up your shell

```bash
pip install boto3
curl -sO https://raw.githubusercontent.com/example/lab-helpers/main/watch.py
```

## Start the flow

```bash
aws stepfunctions start-execution --state-machine-arn "$FLOW" --region us-east-1
```

## Check the queue

```bash
aws sqs get-queue-attributes --queue-url "$QUEUE" --attribute-names All --region "$REGION"
```
DATA
cat > target.csv <<'DATA'
service,available
sqs,yes
lambda,yes
s3,yes
iam,yes
logs,yes
cloudformation,yes
stepfunctions,no
DATA
curl -sO https://raw.githubusercontent.com/johnallred/fieldguide/main/drills/partition_audit.py
````

**Step 3: run the audit**

```bash
python3 partition_audit.py template.yaml lab.md target.csv
```

```
step 1: what is written as a literal
  template.yaml:8  literal partition 'arn:aws:'; use ${AWS::Partition} or read it from the ARN you were given
  template.yaml:14  literal DNS suffix; use ${AWS::URLSuffix} or let the SDK resolve the endpoint
  template.yaml:14  literal region 'us-east-1'; take it from a variable
  lab.md:13  literal region 'us-east-1'; take it from a variable

step 2: what is fetched from outside while it runs
  lab.md:6  fetches at run time: pip install boto3
  lab.md:7  fetches at run time: curl -sO https://raw.githubusercontent.com/example/lab-helpe

step 3: what the target region does not offer
  the lab uses: iam, lambda, s3, sqs, stepfunctions
  MISSING  stepfunctions: redesign the step or do not publish there

7 thing(s) to fix before this lab runs in another partition or an isolated region
```

It exits 1.

**Step 4: read it, and fix the template the way it already shows**

Every literal has a portable form, and the template already uses one: the
bucket policy writes `arn:${AWS::Partition}:s3:::`, which CloudFormation
fills in with whatever partition the stack is in. The managed-policy ARN on
line 8 needs the same treatment, and the endpoint on line 14 should use
`${AWS::URLSuffix}` or be left to the SDK, which already knows the endpoint
for the region it is in. The region in the lab document should come from the
variable the rest of the lab already uses.

The two downloads cannot be fixed by substitution. The packages a learner
needs go into the lab image or a mirror inside the target, and the helper
script goes into the lab package. The missing service is a design question:
rewrite the step, or do not publish the lab there.

**Step 5: run it over a real repository**

Pointed at a directory, the audit runs steps 1 and 2 over every text file and
groups the results by what the file is for. Run over
[coldlab](https://github.com/johnallred/coldlab) at commit d38115f on
2026-11-23, the result was this:

- **What the learner runs** (the lab document and its expectations): one hit,
  `region: us-east-2` in `expected.yaml`. It records where a measurement was
  taken, so it is a fact, not a setting, and needs no change. The lab sets its
  region once, in a variable, and every command reads it.
- **What the lab deploys** (the CDK app): one hit, a region in a docstring
  explaining a past mistake. Nothing to change. The CDK constructs and the
  bootstrap templates already build ARNs from `${AWS::Partition}`.
- **What tests and publishes it** (the harness, workflows, runbook and
  bootstrap): about forty hits. [GitHub-hosted](github-actions.md) runners, GitHub's OIDC provider,
  `pip install` and `npm install` on every run, and `us-east-2` throughout the
  runbook.

So the lab is close to portable and the harness is not. That is the common
shape, and it means a lab can be ready for an isolated region before anything
can prove it nightly there.

**What you built.** A list of what stops a lab from running elsewhere, the
portable form of each literal, a decision for each missing service, and a
reading of a real repository that separates the lab from its test tooling.

## Reference

### Partitions

| Partition | ARN prefix | Endpoint suffix |
|---|---|---|
| Commercial regions | `arn:aws:` | `amazonaws.com` |
| GovCloud (US) | `arn:aws-us-gov:` | `amazonaws.com` |
| China | `arn:aws-cn:` | `amazonaws.com.cn` |
| Isolated partitions (`aws-iso`, `aws-iso-b` and others in the SDK data) | `arn:aws-iso:` and so on | Not under `amazonaws.com` |

An account belongs to one partition, so credentials, roles and ARNs never
cross from one to another.

### Portable forms

| Literal | Portable form |
|---|---|
| `arn:aws:...` in a template | `!Sub arn:${AWS::Partition}:...` |
| `arn:aws:...` in code | Read the partition from an ARN you were given, or from the SDK's region data |
| `https://sqs.us-east-1.amazonaws.com` | Let the SDK resolve it, or `${AWS::URLSuffix}` |
| A region name | A variable, set once |
| An account ID | `${AWS::AccountId}`, or the caller's identity |
| `pip install`, `curl` while the lab runs | Packages in the lab image or an internal mirror; files in the lab package |

### What usually does not carry, and where it lives

| Part | Usually portable? | Why |
|---|---|---|
| The lab document | Yes, once literals are removed | It is text and commands |
| The infrastructure template | Yes, with pseudo parameters | CloudFormation and CDK resolve the partition |
| The services the lab uses | Not always | Each region offers its own set |
| The test harness's runner | Rarely | Hosted CI runners live outside the target |
| The identity the harness uses | Rarely | A public OIDC provider may not be reachable or trusted there |
| Dependencies installed per run | No | Public package indexes are outside |

### Sources

Opened and checked on 2026-11-23:

- AWS, [Identify AWS resources with Amazon Resource Names (ARNs)](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference-arns.html), IAM User Guide: the ARN format, and partitions as groups of regions, each account scoped to one.
- AWS, [Pseudo parameters reference](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/pseudo-parameter-reference.html), CloudFormation User Guide: `AWS::Partition` and `AWS::URLSuffix`. Its own basic example hardcodes `arn:aws:`, which is the mistake this page is about.
- AWS, [Amazon Resource Names (ARNs) in AWS GovCloud (US)](https://docs.aws.amazon.com/govcloud-us/latest/UserGuide/using-govcloud-arns.html): GovCloud ARNs begin `arn:aws-us-gov`.
- AWS, `botocore` 1.44.10, `botocore/data/partitions.json`: the partitions the SDK knows, with their DNS suffixes, including the isolated partitions in the table above.
- coldlab at commit d38115f: `lab/sqs-retry/lab.md`, `infra/`, `bootstrap/oidc-role.yaml` and `.github/workflows/`, scanned with the drill and read.

## Building it for real

The golden path audits one invented lab against an invented service list and
scans one real repository without deploying it. Doing this for a real target
means a catalog of labs, a service list that changes, a customer whose account
you cannot see and a harness that has to follow the lab or admit it cannot.
These are the questions to answer, with the answer this guide would give.

**Which rules belong in every lab: what should the gate enforce for labs that
will never leave a commercial region?** Partition, endpoint and account
literals, and run-time downloads. They are cheap to fix at authoring time and
expensive to find later. Leave service availability out of the general gate,
because it depends on a target nobody has named yet.

**Service lists: where does availability come from, and how fresh is it?** From
the provider's published list for the specific target region, saved with the
date you read it, and rechecked before each delivery. Never infer availability
from the partition, since regions within one partition differ. A missing service
is a decision recorded in the lab's [metadata](metadata.md), not a comment in a
ticket.

**Dependencies: how does a lab get its packages with no route out?** Bake them
into the lab image or workspace, pinned by version and hash, and test the lab
with networking to public indexes blocked. If the target supplies a mirror,
document which one and test against a copy of it. A lab that needs the internet
to start is not ready for an isolated region.

**Testing in the target: who runs the lab there, and how?** Someone with an
account in the target partition, with a harness that runs on infrastructure
inside it and an identity the target trusts. Until that exists, label the lab as
scanned, not tested, in the target. Do not reuse a commercial-region health
record as evidence for another partition.

**Hand-off: what do you give the team that delivers it?** The audit output, the
fixed lab, the list of services it needs, the dependency bundle with hashes, and
a short runbook for a first dry run. Write the runbook for an instructor with
access you do not have, using the habits in [workshops](workshops.md) and
[release readiness](release-readiness.md).

**Variants: one lab with branches or one lab per target?** One lab with
variables, as long as the differences are values. Once a target needs a
different step, because a service is missing or works differently, fork that lab
into a variant with its own owner rather than adding conditionals the learner
has to read. [Single-sourcing](single-sourcing.md) covers when shared content
stops paying for itself.

**Security review: what does the customer need to approve?** Assume the target's
security team reviews every resource and permission the lab uses before a
learner sees it. Ship a plain list of resources, managed policies and network
access alongside the lab, and keep it generated from the template so it cannot
drift; [security documentation](security-documentation.md) covers the format.

## Explaining it to your team

**How to explain it.** Lead with step 5's result. "The lab is nearly portable:
the template already uses the partition parameter and the lab sets its region
once. What is not portable is everything that tests it: hosted runners, a
public identity provider, and packages installed on every run. Before we
promise this lab in an isolated region, we need a way to run its health checks
there."

**The follow-up is usually "why not just find and replace `arn:aws`?".**
Because a scan finds the easy half. Downloads need packaging, missing services
need redesign, and some literals are facts rather than settings: the audit
flagged a measurement record and a docstring in coldlab, and both were right as
they stood. A scan produces a list for someone to read, not a patch.

**The tradeoff to name.** Writing every lab to the strictest target from the
start costs effort on labs that will never leave a commercial region, and
packaging dependencies makes labs heavier to update. Writing them loosely
makes every port a series of round trips through people with access. A useful
middle: enforce the cheap rules everywhere, such as no partition or account
literals, and leave service and dependency decisions to the labs that are
actually requested elsewhere.

**One sharper point.** The gate in [lab publishing pipelines](lab-publishing.md)
already blocks a download at lab time and a hardcoded partition. Rules like
these cost nothing for a commercial lab and decide whether a port takes an
afternoon or a month, which is the strongest argument for putting them in the
gate rather than in a porting checklist.

## Putting it into practice

**The work product.** A portability audit for each lab, the fixes for every
literal, a service decision for each target, and a statement of which parts of
the test tooling would have to move with the lab.

**Three things to do, in order:**

1. Run the golden path, then run the audit over one of your own lab
   repositories and sort the findings into the three groups from step 5.
2. Fix the literals in the lab and its template, and add the partition and
   download rules to your publishing gate so new labs start portable.
3. For one target region, list the services your labs use that it does not
   offer, and the parts of your test harness that could not run there.

**How to tell it is working.** The drill above runs in this guide's test suite
and its output is the output quoted here. Nothing was deployed outside a
commercial region, so the [demonstrated](../demonstrated.md) page records the
concept as partial. In your own work, the sign is that a request to publish a
lab in a new region starts with a list rather than a first failed deploy.

## Further reading

Each source was opened and checked on 30 November 2026.

- [What Is AWS GovCloud
  (US)?](https://docs.aws.amazon.com/govcloud-us/latest/UserGuide/whatis.html),
  AWS GovCloud (US) User Guide, Amazon Web Services, undated. Who GovCloud is
  for, how it is isolated and which compliance regimes it addresses. Start here
  before writing a lab for a government customer.
- [Get AWS values using pseudo
  parameters](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/pseudo-parameter-reference.html),
  AWS CloudFormation User Guide, Amazon Web Services, undated. The reference for
  `AWS::Partition`, `AWS::URLSuffix` and the other values that replace literals
  in a template.
- [partitions.json](https://github.com/boto/botocore/blob/develop/botocore/data/partitions.json),
  botocore, AWS on GitHub, undated. The SDK's own data on partitions and their
  DNS suffixes, including the isolated and sovereign ones. The most direct
  answer to "which partitions exist?".
- [AWS Secret Cloud](https://aws.amazon.com/federal/secret-cloud/), Amazon Web
  Services, updated 2026. AWS's description of its classified region and who it
  serves. Useful context for how far from a commercial account a lab may have to
  travel.

## Related

- [Multi-platform parity](multi-platform-parity.md), the same problem for one product reached through several platforms
- [Lab publishing pipelines](lab-publishing.md), where the cheap rules belong
- [Ephemeral lab environments](ephemeral-environments.md), the health runs that would have to follow a lab into a new region
- [Reproducible environments](reproducible-environments.md), packaging dependencies so nothing is fetched at run time
