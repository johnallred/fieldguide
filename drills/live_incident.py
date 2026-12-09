#!/usr/bin/env python3
"""A tabletop drill: three labs failing in live classes, triaged from the record.

    python3 drills/live_incident.py                                          # embedded samples
    python3 drills/live_incident.py reports.csv runs.csv inventory.csv notices.csv

Nothing here runs in a class or calls AWS. It is the decision half of an
incident, written down so it can be checked: given what the instructor reports,
what the health record says, what each lab depends on and what has changed
outside it, it decides for each report

1. the scope, before any cause is guessed,
2. the most likely cause, from the cheapest evidence,
3. a workaround that keeps the class moving while the fix is made,
4. which of the three fixes applies: roll back, fix forward, or fix the
   environment,
5. the update the instructor gets at minute five, and
6. what has to change afterward, including which other labs share the cause.

The labs, versions, runs and error text are invented. The one AWS behavior the
second scenario turns on is documented: after a Lambda runtime is deprecated,
the console can no longer create or update functions with it, while
CloudFormation and the CLI still can, so a health run that deploys from a
template keeps passing while a class working in the console fails.
"""

from __future__ import annotations

import csv
import io
import sys

REPORTS = """\
scenario,lab,version,step,learners,affected,region,error,minutes_left
A,sqs-retry,b2f9,4,24,24,us-east-2,AccessDenied on sqs:ReceiveMessage,40
B,lambda-basics,7c1e,3,18,18,us-west-2,the console does not offer runtime python3.9,50
C,ec2-basics,4d0a,2,30,11,us-east-1,VcpuLimitExceeded when launching the instance,35
"""

RUNS = """\
lab,version,region,date,passed,failing_step
sqs-retry,a1c3,us-east-2,2026-12-06,yes,
sqs-retry,a1c3,us-east-2,2026-12-07,yes,
sqs-retry,b2f9,us-east-2,2026-12-08,no,4
lambda-basics,7c1e,us-west-2,2026-12-07,yes,
lambda-basics,7c1e,us-west-2,2026-12-08,yes,
ec2-basics,4d0a,us-east-1,2026-12-07,yes,
ec2-basics,4d0a,us-east-1,2026-12-08,yes,
"""

INVENTORY = """\
lab,learner_path,dependencies
sqs-retry,cli,role:lab-worker-role;runtime:python3.12
s3-events,cli,role:lab-worker-role;runtime:python3.12
lambda-basics,console,runtime:python3.9
api-intro,console,runtime:python3.9;role:lab-api-role
ec2-basics,cli,instance:t3.micro
vpc-basics,cli,instance:t3.micro
"""

NOTICES = """\
dependency,status,effect
runtime:python3.9,deprecated,the console can no longer create or update functions with it; CloudFormation and the CLI still can
"""


def rows(text: str) -> list[dict[str, str]]:
    return list(csv.DictReader(io.StringIO(text)))


def triage(report, runs, inventory, notices) -> dict[str, str]:
    lab, step = report["lab"], report["step"]
    learners, affected = int(report["learners"]), int(report["affected"])
    scope = "whole class" if affected == learners else f"{affected} of {learners} learners"
    history = [r for r in runs if r["lab"] == lab and r["region"] == report["region"]]
    latest = history[-1]
    current = report["version"]
    earlier = [r for r in history if r["version"] != current]
    uses = inventory[lab]["dependencies"].split(";")
    noticed = [n for n in notices if n["dependency"] in uses]

    out = {"scope": f"{scope}, {report['region']}, version {current}"}
    if latest["passed"] == "no":
        out["health"] = f"latest run on {latest['version']} failed at step {latest['failing_step']}"
    else:
        out["health"] = f"latest run on {latest['version']} passed ({latest['date']})"

    if latest["passed"] == "no" and latest["failing_step"] == step and earlier and earlier[-1]["passed"] == "yes":
        previous = earlier[-1]["version"]
        out["health"] += f"; {previous} passed before it"
        out["cause"] = f"a lab change: failures began with version {current}"
        out["now"] = f"start learners in the checkpoint environment that begins after step {step}"
        out["fix"] = f"roll back to {previous}, which still passes; then fix {current} as a new version"
        out["short"] = "of a change in last night's version"
        shared = next(u for u in uses if u.startswith("role:"))
        out["after"] = f"gate check for the permission step {step} needs"
    elif latest["passed"] == "yes" and noticed and inventory[lab]["learner_path"] == "console":
        notice = noticed[0]
        out["cause"] = f"{notice['dependency']} {notice['status']}: {notice['effect']}"
        out["blind"] = "the health run deploys from the template, so it cannot see this"
        out["now"] = f"give learners the CLI command for step {step} from the incident note"
        out["fix"] = "fix forward: a new version on a supported runtime, three runs back to back"
        out["short"] = "the console no longer offers the runtime the lab names"
        shared = notice["dependency"]
        out["after"] = "nightly check of every pinned runtime against deprecation notices"
    elif latest["passed"] == "yes" and affected < learners and ("Limit" in report["error"] or "Throttl" in report["error"]):
        out["cause"] = f"a quota reached at class size: one run passes, {affected} of {learners} fail"
        out["now"] = f"pair the {affected} learners with classmates whose instances started"
        out["fix"] = "fix the environment: request the increase for this account and region"
        out["short"] = "the class reached an account limit that a single test run never reaches"
        shared = next(u for u in uses if u.startswith("instance:"))
        out["after"] = f"a run at class size ({learners}) before each delivery"
    else:
        out["cause"] = "not in the record: compare a failing environment with a fresh one"
        out["now"] = "switch to a different activity for the time left"
        out["fix"] = "none yet"
        out["short"] = "of a cause we have not found yet"
        shared = ""
        out["after"] = "an incident note, then decide"

    others = sorted(name for name, entry in inventory.items()
                    if name != lab and shared and shared in entry["dependencies"].split(";"))
    out["elsewhere"] = f"labs sharing {shared}: {', '.join(others) or 'none'}"
    out["update"] = (f"Update, minute 5: step {step} fails because {out['short']}. "
                     f"Until it is fixed, {out['now']}. Next update by minute 15.")
    return out


def main() -> int:
    if len(sys.argv) == 5:
        texts = [open(p, encoding="utf-8").read() for p in sys.argv[1:]]
    else:
        texts = [REPORTS, RUNS, INVENTORY, NOTICES]
    reports, runs, inventory_rows, notices = (rows(t) for t in texts)
    inventory = {r["lab"]: r for r in inventory_rows}

    for report in reports:
        result = triage(report, runs, inventory, notices)
        print(f"scenario {report['scenario']}: {report['lab']} step {report['step']}, "
              f"{report['minutes_left']} minutes left: {report['error']}")
        for key in ("scope", "health", "blind", "cause", "now", "fix", "update", "after", "elsewhere"):
            if key in result:
                print(f"  {key:<9} {result[key]}")
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
