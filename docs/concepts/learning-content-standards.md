---
title: Learning content standards
summary: SCORM, xAPI, cmi5 and LTI, what each one actually standardizes, and how to catch the defects an LMS or LRS will reject before you upload.
description: SCORM, xAPI, cmi5 and LTI, what each one actually standardizes, and how to catch the defects an LMS or LRS will reject before you upload.
diataxis: explanation
audience: developer
concept: learning-content-standards
tags: [edu, supporting]
---

# Learning content standards

*SCORM, xAPI, cmi5 and LTI, what each one actually standardizes, and how to catch the defects an LMS or LRS will reject before you upload.*

`supporting` · difficulty 2 · 5h

> Packaging courses and labs so any learning platform can launch them, and getting the tracking data back out in a form someone can use.

**Prerequisites:** [LMS administration](lms-administration.md)

## What it is

The specifications that let content built in one place run and report inside a
learning platform built by someone else. Four matter: **SCORM** packages a
course and defines how it talks to the LMS; **xAPI** records learning activity
as statements anywhere, not only in an LMS; **cmi5** uses xAPI for content an
LMS launches; and **LTI** launches an external tool, such as a hands-on lab,
from inside the LMS and can send a grade back.

They solve different problems, and most confusion about them comes from
treating them as competing versions of one thing.

## Overview

Training content rarely lives where it is made. A course is authored in one
tool, delivered through an LMS someone else runs, and reported on by a third
system the author never sees. Learning content standards are the agreements that
make that possible: how content is packaged, how it is launched, and how what
the learner did comes back as data. For a documentation team building courses or
labs, they decide whether a package imports cleanly, whether progress survives a
closed browser and whether anyone can use the tracking data afterward.

**SCORM came first and is still the common denominator.** The U.S. Department of
Defense's ADL initiative created it around 2000, released SCORM 1.2 in 2001, and
published SCORM 2004 4th Edition in 2009 as its last release. It defines a
zipped package with a manifest and a JavaScript API between content and the LMS,
with a fixed data model. Almost every LMS imports SCORM 1.2, which is why it
remains the safe choice for a self-paced course going into a platform you do not
control. Its limits come from the same design: the content must run inside the
LMS's browser window, the data model is small and the data stays in the LMS.

**xAPI separated tracking from the LMS.** Instead of a fixed data model inside a
browser session, it records statements of the form actor, verb, object, sent to
a Learning Record Store from anything: an app, a simulation, a lab environment.
The ADL repository for the specification now points readers to version 2.0,
maintained through IEEE. That freedom has a cost: xAPI says how to record
activity, not how an LMS should launch content or decide completion, and two
systems using different verbs for the same thing produce data that cannot be
combined.

**cmi5 put the LMS back in for launch, and kept xAPI for data.** It is a profile
of xAPI that specifies how an LMS launches content, which verbs the content must
send and how completion is decided through moveOn rules. ADL now recommends xAPI
and cmi5 for new e-learning acquisitions. In practice, cmi5 is the modern answer
for LMS-launched courses whose data you want to own, with less LMS support than
SCORM so far.

**LTI solves a different problem: launching a tool that lives elsewhere.**
Instead of uploading content into the LMS, an LTI 1.3 launch sends the learner
to an external tool through a signed OpenID Connect message, and the tool can
return a grade through Assignment and Grade Services. This is the natural fit
for hands-on labs, which run in their own environments and cannot be zipped. The
IMS Global Learning Consortium, which published LTI 1.3, renamed itself 1EdTech
in 2022; older specification pages still carry the first name.

**Most confusion comes from treating these as versions of one thing.** SCORM and
cmi5 package content for an LMS to launch. xAPI records activity anywhere. LTI
launches a tool hosted elsewhere. A single program often uses more than one:
SCORM courses for compliance training, an LTI-launched lab for practice, xAPI
statements from the lab to an LRS for analytics. Choosing well means asking
where the content runs and who needs the data, not which standard is newest.

**The limits are in the platforms, not the specifications.** LMSs implement
standards partially and differently, so a package that validates can still
misbehave in one platform. Suspend data limits, resume behavior and score
reporting are common places where implementations diverge. And no standard makes
the tracked data meaningful; whether a passed score means a skill was learned is
a question for [assessment](assessment.md), not for the packaging.

**For documentation work, standards are a build target like any other.** A
package is an artifact the pipeline produces, and its defects can be caught by a
checker in [documentation CI](documentation-ci.md) before an upload fails in
front of an [LMS administrator](lms-administration.md). The habit is the same
one [code-sample validation](code-sample-validation.md) applies to samples:
check what you ship against the rules of the system that will run it.

## How this applies to your role

This matters because the course or lab you build is only useful if the platform can launch
it and report on it, and both of those are governed by these standards.

On a Tuesday it looks like this. A lab you built works perfectly from its own
URL. Delivered through the LMS, it fails for every learner, and the error says
only "invalid launch". Or a course package uploads, but the second lesson is
blank. Or completion reports show nobody passed, because the statements your
content sent were rejected and nothing told you. Each of those is a specific
rule in a specific standard, and each one is checkable before upload.

The second reason is choosing. Someone will ask whether the new labs should be
SCORM, xAPI or LTI. The answer depends on what the content is and what data
anyone needs, and it is a decision that is expensive to reverse once a
catalog is built around it.

## The golden path

Write a small SCORM package, three xAPI statements and an LTI launch, check
them against the rules each specification states, fix the four defects, and
check again. About thirty minutes, with no LMS needed.

The checker is committed as `drills/content_standards.py`, which holds every
file below and a test that keeps them identical to this page.

**Step 1: a SCORM package with two lessons, one of them missing**

```bash
mkdir -p pkg && cd pkg
cat > imsmanifest.xml <<'DATA'
<?xml version="1.0" encoding="UTF-8"?>
<manifest identifier="retries-course" version="1.0"
          xmlns="http://www.imsproject.org/xsd/imscp_rootv1p1p2"
          xmlns:adlcp="http://www.adlnet.org/xsd/adlcp_rootv1p2">
  <metadata>
    <schema>ADL SCORM</schema>
    <schemaversion>1.2</schemaversion>
  </metadata>
  <organizations default="org">
    <organization identifier="org">
      <title>Retries in the widget client</title>
      <item identifier="i1" identifierref="r1"><title>Configure retries</title></item>
      <item identifier="i2" identifierref="r2"><title>Diagnose an exhausted budget</title></item>
    </organization>
  </organizations>
  <resources>
    <resource identifier="r1" type="webcontent" adlcp:scormtype="sco" href="configure.html"/>
    <resource identifier="r2" type="webcontent" adlcp:scormtype="sco" href="diagnose.html"/>
  </resources>
</manifest>
DATA
printf '<h1>Configure</h1>\n' > configure.html
```

**Step 2: xAPI statements and an LTI launch**

```bash
cat > statements.json <<'DATA'
[
  {"actor": {"mbox": "mailto:ana@example.com"},
   "verb": {"id": "http://adlnet.gov/expapi/verbs/completed"},
   "object": {"id": "https://example.com/courses/retries/configure"}},
  {"actor": {"mbox": "mailto:raj@example.com",
             "account": {"homePage": "https://lms.example.com", "name": "raj"}},
   "verb": {"id": "http://adlnet.gov/expapi/verbs/passed"},
   "object": {"id": "https://example.com/courses/retries/diagnose"}},
  {"actor": {"mbox": "mailto:li@example.com"},
   "verb": {"id": "finished"},
   "object": {"id": "https://example.com/courses/retries/diagnose"}}
]
DATA
cat > launch.json <<'DATA'
{
  "https://purl.imsglobal.org/spec/lti/claim/message_type": "LtiResourceLinkRequest",
  "https://purl.imsglobal.org/spec/lti/claim/version": "1.3.0",
  "https://purl.imsglobal.org/spec/lti/claim/deployment_id": "retries-lab-1",
  "https://purl.imsglobal.org/spec/lti/claim/target_link_uri": "https://labs.example.com/retries",
  "https://purl.imsglobal.org/spec/lti/claim/resource_link": {"id": "lab-retries-01"},
  "sub": "a6d5c443-1f51-4783-ba1a-7686ffe3b54a"
}
DATA
cd ..
curl -sO https://raw.githubusercontent.com/johnallred/fieldguide/main/drills/content_standards.py
```

**Step 3: check all three**

```bash
python3 content_standards.py pkg/
```

```
SCORM  resource r2: diagnose.html is not in the package
xAPI   statement 2: actor has 2 identifiers (mbox, account), needs exactly 1
xAPI   statement 3: verb id 'finished' is not an IRI
LTI    launch is missing the roles claim
4 finding(s)
```

Four defects, one per rule. The manifest points at a lesson that is not in the
package, which is the blank second lesson. The second statement identifies its
learner twice, which an LRS must reject. The third uses a plain word where the
specification requires an IRI. The launch has no `roles` claim, which LTI 1.3
requires even when the list is empty.

**Step 4: fix them**

```bash
printf '<h1>Diagnose</h1>\n' > pkg/diagnose.html
cat > pkg/statements.json <<'DATA'
[
  {"actor": {"mbox": "mailto:ana@example.com"},
   "verb": {"id": "http://adlnet.gov/expapi/verbs/completed"},
   "object": {"id": "https://example.com/courses/retries/configure"}},
  {"actor": {"account": {"homePage": "https://lms.example.com", "name": "raj"}},
   "verb": {"id": "http://adlnet.gov/expapi/verbs/passed"},
   "object": {"id": "https://example.com/courses/retries/diagnose"}},
  {"actor": {"mbox": "mailto:li@example.com"},
   "verb": {"id": "http://adlnet.gov/expapi/verbs/completed"},
   "object": {"id": "https://example.com/courses/retries/diagnose"}}
]
DATA
cat > pkg/launch.json <<'DATA'
{
  "https://purl.imsglobal.org/spec/lti/claim/message_type": "LtiResourceLinkRequest",
  "https://purl.imsglobal.org/spec/lti/claim/version": "1.3.0",
  "https://purl.imsglobal.org/spec/lti/claim/deployment_id": "retries-lab-1",
  "https://purl.imsglobal.org/spec/lti/claim/target_link_uri": "https://labs.example.com/retries",
  "https://purl.imsglobal.org/spec/lti/claim/resource_link": {"id": "lab-retries-01"},
  "https://purl.imsglobal.org/spec/lti/claim/roles": [
    "http://purl.imsglobal.org/vocab/lis/v2/membership#Learner"
  ],
  "sub": "a6d5c443-1f51-4783-ba1a-7686ffe3b54a"
}
DATA
python3 content_standards.py pkg/
```

```
0 finding(s)
```

**What you built.** A SCORM package an LMS can import, statements an LRS will
accept, a launch an LTI tool can verify, and a checker that finds all four
defects before upload instead of after learners report them.

## Reference

### What each standard does

| Standard | Standardizes | Tracking goes to | Best for |
|---|---|---|---|
| SCORM 1.2 | A zipped package and a JavaScript API between content and LMS | The LMS, through a fixed data model | Self-paced courses in any LMS |
| SCORM 2004 | The same, plus separate completion and success, and sequencing | The LMS | Courses needing branching or sequencing rules |
| xAPI | Statements of the form actor, verb, object | A Learning Record Store (LRS), anywhere | Activity outside an LMS: labs, apps, simulations |
| cmi5 | How an LMS launches content and how that content uses xAPI | An LRS, with LMS launch rules | Modern LMS-launched courses |
| LTI 1.3 | A secure launch of an external tool, plus services such as grades | The tool, and grades back to the LMS | Hands-on labs and tools hosted elsewhere |

### The rules the checker enforces, and a few more

| Standard | Rule |
|---|---|
| SCORM | The manifest is `imsmanifest.xml`, at the root of the package |
| SCORM 1.2 | The API is `LMSInitialize("")` and `LMSFinish("")`; status is one element, `cmi.core.lesson_status` |
| SCORM 2004 | The API is `Initialize("")` and `Terminate("")`; `cmi.completion_status` and `cmi.success_status` are separate |
| SCORM | `cmi.suspend_data` holds 4096 characters in 1.2, 64000 in 2004 3rd and 4th editions |
| xAPI | A statement must have actor, verb and object |
| xAPI | An Agent has exactly one identifier: `mbox`, `mbox_sha1sum`, `openid` or `account` |
| xAPI | A verb id is an IRI, and one IRI means one thing |
| cmi5 | The course structure file in a package is `cmi5.xml` |
| cmi5 | Its defined verbs are launched, initialized, completed, passed, failed, abandoned, waived, terminated and satisfied |
| cmi5 | An AU's moveOn is Passed, Completed, CompletedAndPassed, CompletedOrPassed or NotApplicable |
| LTI 1.3 | Launch is an OpenID Connect login, and the launch message is a signed JWT (`id_token`) |
| LTI 1.3 | A resource link launch needs message_type `LtiResourceLinkRequest`, version `1.3.0`, deployment_id, target_link_uri, resource_link with an id, and roles |
| LTI | Grades go back through Assignment and Grade Services: line items, write-only scores, read-only results |

### Choosing

| If the content is | Prefer | Because |
|---|---|---|
| A self-paced course for an LMS you do not control | SCORM 1.2 | It imports almost everywhere; its limits are known |
| A course whose data you want outside the LMS | cmi5 | LMS launch with xAPI data you own |
| A hands-on lab in its own environment | LTI 1.3 | The lab stays where it runs; the LMS launches it and gets a grade |
| Activity with no LMS at all | xAPI | Statements from anything to an LRS |

### Sources

Opened and checked on 2026-11-23:

- [xAPI specification, data](https://github.com/adlnet/xAPI-Spec/blob/master/xAPI-Data.md): statement requirements, inverse functional identifiers, verbs.
- [cmi5 specification](https://github.com/AICC/CMI-5_Spec_Current/blob/quartz/cmi5_spec.md): relationship to xAPI, defined verbs, moveOn values, `cmi5.xml`.
- [LTI 1.3 core specification](https://www.imsglobal.org/spec/lti/v1p3) and [Assignment and Grade Services 2.0](https://www.imsglobal.org/spec/lti-ags/v2p0), 1EdTech.
- Rustici Software, [SCORM run-time reference](https://scorm.com/scorm-explained/technical-scorm/run-time/run-time-reference/) and [SCORM glossary](https://scorm.com/scorm-explained/scorm-resources/glossary/).

## Building it for real

The golden path checks a few small, invented packages and messages against a
handful of rules. Real delivery means many courses, several LMSs with different
quirks, packages built by authoring tools you do not control, labs launched by
LTI, and data someone wants in a report next quarter. These are the questions to
answer, with the answer this guide would give.

**Choosing: which standard should a new course use?** SCORM 1.2 if it must
import into LMSs you do not control, cmi5 if you control the LMS and want the
data, LTI 1.3 for labs and tools that run elsewhere. Do not pick SCORM 2004 for
sequencing unless a customer requires it; its sequencing is the part LMSs
implement least consistently.

**Testing: how do you know a package works in a given LMS?** Validate it in CI
against the specification rules, then import it into a test course in each
target LMS and run it to completion, including closing and resuming. Keep a
short per-LMS matrix of what passed. A specification checker finds defects; only
the LMS finds its own quirks.

**Authoring tools: what if the package comes from a tool you do not control?**
Check its output the same way, on every export, because a tool update can change
the package. Record the tool version with the package. When the tool produces a
defect, fix it in the tool's settings rather than by editing the zip by hand, or
the fix disappears on the next export.

**xAPI vocabulary: who decides the verbs?** One owner for the organization's
vocabulary, published as a list of verb and activity type IRIs with their
meanings, and reuse of an existing published IRI where one fits. A new verb
needs a reason. Without that discipline, the LRS fills with statements that
cannot be compared, and the data never answers a question.

**LTI security: what must the tool verify on every launch?** The signature on
the launch token against the platform's published keys, the issuer, the
audience, the deployment, the nonce and the expiry. Reject anything else. Treat
the platform's registration details as configuration under change control, and
rotate the tool's keys on a schedule.

**Grades: what does the lab send back?** One score per line item, sent when the
lab's own checks pass, with the lab's record of why. Keep the authoritative
result in the lab and the LMS gradebook as a copy. Decide in advance what a
retry does to a sent score, and write it in the lab for learners.

**Versions: what happens to learners mid-course when a package changes?** Most
LMSs treat a replaced package as new content, and learner progress can reset or
mismatch. Version packages immutably, publish a new version for new enrollments,
and let in-flight learners finish on the old one. [Lab
publishing](lab-publishing.md) uses the same rule for labs.

**Data ownership: where should tracking data end up?** In a store you control,
not only in the LMS. With SCORM that means an export routine; with xAPI and cmi5
it is the LRS. Agree on retention and personal data handling with the LMS owner
first, because learning records are personal data and [docs
analytics](docs-analytics.md) rules apply.

## Explaining it to your team

**How to explain it.** Lead with what each one is for. "SCORM is a package an
LMS plays. xAPI is a record of what someone did, stored anywhere. cmi5 is the
modern way for an LMS to play content and keep xAPI records. LTI is how an LMS
opens a tool that lives somewhere else, such as a lab, and gets a grade back.
They are not versions of each other."

**The follow-up is usually "should we move everything to xAPI".** Usually not
all at once. SCORM 1.2 is old and limited, and it is also the format every LMS
imports without argument. Move content whose data you need outside the LMS,
and leave the rest until there is a reason.

**The tradeoff to name.** Standards buy portability and cost you control. A SCORM
package can only report what its data model allows, and an LTI tool keeps the
detail of what learners did in the tool, not the LMS. Anything richer means
running an LRS or building the reporting yourself, which is real
infrastructure with real cost.

**One sharper point.** The defects that hurt are silent. An LRS rejecting a
statement, or a manifest pointing at a missing file, does not show an error to
the person who built the content; it shows up weeks later as a report where
nobody passed. A check like the golden path's belongs in CI for every package
and every statement template, the same way [code-sample
validation](code-sample-validation.md) belongs in documentation CI.

## Putting it into practice

**The work product.** A checker in CI that validates every course package,
statement template and launch configuration before it ships, and a written
decision about which standard each kind of content uses.

**Three things to do, in order:**

1. Run the golden path, then run the checker against one real package you
   maintain. Expect at least one resource the manifest names that is not in the
   zip, or one statement template with two identifiers.
2. Write the one-page decision: which standard for courses, which for labs,
   which for activity outside the LMS, and why.
3. Add the checker to the [pipeline that builds your packages](lab-publishing.md), so a defect fails
   the build instead of a learner.

**How to tell it is working.** The drill above runs in this guide's test suite
and its output is the output quoted here. It checks files against rules quoted
from the specifications; it has not been run against a real LMS, LRS or LTI
platform, so the [demonstrated](../demonstrated.md) page records the concept as
partial. In your own work, the sign is that package imports and statement
uploads stop failing in production because they fail in CI first.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Sharable Content Object Reference Model
  (SCORM)](https://adlnet.gov/past-projects/scorm/), Advanced Distributed
  Learning (ADL), undated. SCORM's history from 2000 to the 2004 4th Edition,
  and ADL's current recommendation of xAPI and cmi5 for new work. The best short
  account of where SCORM stands.
- [xAPI-Spec](https://github.com/adlnet/xAPI-Spec), ADL on GitHub, undated. The
  1.0.3 specification in full, with statement, agent and verb rules, and a
  pointer to the current version 2.0. Read the data document before designing
  statements.
- [cmi5 Specification Profile for
  xAPI](https://github.com/AICC/CMI-5_Spec_Current/blob/quartz/cmi5_spec.md),
  AICC, Quartz 1st Edition, June 2016. How an LMS launches content, the verbs
  content must send and the moveOn rules for completion. The specification
  behind every rule in the cmi5 rows of the reference table.
- [Learning Tools Interoperability Core Specification
  1.3](https://www.imsglobal.org/spec/lti/v1p3), IMS Global Learning Consortium,
  final release April 2019. The launch, message and security model for
  connecting an LMS to an external tool. Read it with the Assignment and Grade
  Services specification if your lab sends grades.

## Related

- [LMS administration](lms-administration.md), the platform these packages are delivered through
- [Code-sample validation](code-sample-validation.md), the same check-before-ship habit for documentation
- [Documentation CI](documentation-ci.md), where the checker belongs
- [Assessment and checks for understanding](assessment.md), what the tracked scores are supposed to mean
- [Reproducible environments](reproducible-environments.md), the lab half of what LTI launches
