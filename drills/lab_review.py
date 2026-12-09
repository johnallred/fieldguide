#!/usr/bin/env python3
"""Review a lab's function and policy, by machine where it can, then run both versions.

    python3 drills/lab_review.py                                          # embedded samples
    python3 drills/lab_review.py handler.py policy.json fixed.py fixed.json

A lab step asks learners to save a task to DynamoDB from a Lambda function.
This drill does the mechanical half of reviewing that step's code:

1. reads the submitted handler and its role policy and reports the findings a
   machine can find, each labeled must fix, should fix or optional;
2. runs the submitted handler twice with the same task against an in-memory
   stand-in for the table, to show what its unconditional write does;
3. reviews the fixed handler and policy the same way;
4. runs the fixed handler against the same stand-in; and
5. prints what is left for a person, because no check here can judge it.

Nothing calls AWS. The stand-in table implements only what these handlers use:
`put_item`, and a condition of the form `attribute_not_exists(<key>)` that
raises a `ClientError` whose code is `ConditionalCheckFailedException`, the
error DynamoDB's PutItem reference lists for a failed condition. The fixed
policy is written as it would appear in the lab's CloudFormation template, with
the partition, region, account and table name substituted at deploy time.
"""

from __future__ import annotations

import ast
import contextlib
import io
import json
import os
import re
import sys
import types

HANDLER = """\
import boto3

def handler(event, context):
    table = boto3.resource("dynamodb", region_name="us-east-1").Table("Tasks")
    table.put_item(Item=event)
    print(event)
    return "ok"
"""

POLICY = """\
{"Version": "2012-10-17",
 "Statement": [{"Effect": "Allow", "Action": "dynamodb:*", "Resource": "*"}]}
"""

FIXED = """\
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
"""

FIXED_POLICY = """\
{"Version": "2012-10-17",
 "Statement": [{"Effect": "Allow", "Action": "dynamodb:PutItem",
                "Resource": "arn:${AWS::Partition}:dynamodb:${AWS::Region}:${AWS::AccountId}:table/${TableName}"}]}
"""

REGION = re.compile(r"^[a-z]{2}(-gov)?-[a-z]+-\d$")


def review_code(source: str, name: str) -> list[tuple[str, str]]:
    """Findings a machine can make about a handler: (label, message)."""
    tree = ast.parse(source)
    found: list[tuple[str, str]] = []
    handler = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "handler")
    event = handler.args.args[0].arg

    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and REGION.match(node.value):
            found.append(("must fix", f"{name}:{node.lineno}  region written into the code ({node.value!r}); "
                                      "let the function use the region it runs in"))
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
            continue
        method = node.func.attr
        if method == "Table" and node.args and isinstance(node.args[0], ast.Constant):
            found.append(("must fix", f"{name}:{node.lineno}  table name written into the code "
                                      f"({node.args[0].value!r}); read it from an environment variable"))
        if method == "put_item":
            keywords = {k.arg: k.value for k in node.keywords}
            item = keywords.get("Item")
            if isinstance(item, ast.Name) and item.id == event:
                found.append(("must fix", f"{name}:{node.lineno}  writes the whole event as the item; "
                                          "build the item from the fields the lab teaches"))
            if "ConditionExpression" not in keywords:
                found.append(("should fix", f"{name}:{node.lineno}  unconditional write; a retry "
                                            "overwrites silently"))

    for node in ast.walk(handler):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "resource":
            found.append(("optional", f"{name}:{node.lineno}  client created inside the handler; "
                                      "create it once, outside, so warm invocations reuse it"))
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "print"
                and any(isinstance(a, ast.Name) and a.id == event for a in node.args)):
            found.append(("must fix", f"{name}:{node.lineno}  logs the whole event; log the task id "
                                      "and the result only"))
        if isinstance(node, ast.Return) and isinstance(node.value, ast.Constant):
            found.append(("should fix", f"{name}:{node.lineno}  returns {node.value.value!r}; return a "
                                        "status and the task id so the checker can tell what happened"))
    return found


def review_policy(text: str, name: str) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    for statement in json.loads(text)["Statement"]:
        actions = statement["Action"] if isinstance(statement["Action"], list) else [statement["Action"]]
        resources = statement["Resource"] if isinstance(statement["Resource"], list) else [statement["Resource"]]
        for action in actions:
            if action == "*" or action.endswith(":*"):
                found.append(("must fix", f"{name}  action {action!r} allows every operation; "
                                          "allow only the one the function calls"))
        if "*" in resources:
            found.append(("must fix", f"{name}  resource '*' covers every table in the account; "
                                      "name the lab's table"))
    return found


def report(findings: list[tuple[str, str]]) -> None:
    order = ("must fix", "should fix", "optional")
    for label in order:
        for found_label, message in sorted(findings, key=lambda f: f[1]):
            if found_label == label:
                print(f"  {label.upper():<11} {message}")
    counts = [sum(1 for f in findings if f[0] == label) for label in order]
    print("  no automated findings" if not findings else
          f"  {counts[0]} must fix, {counts[1]} should fix, {counts[2]} optional")


class _ClientError(Exception):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.response = {"Error": {"Code": code, "Message": "The conditional request failed"}}


class _Table:
    def __init__(self) -> None:
        self.items: dict[str, dict] = {}
        self.writes = 0

    def put_item(self, Item, ConditionExpression=None):  # noqa: N803 (boto3's names)
        key = Item.get("taskId", "")
        if ConditionExpression:
            attribute = re.fullmatch(r"attribute_not_exists\((\w+)\)", ConditionExpression).group(1)
            if key in self.items and attribute in self.items[key]:
                raise _ClientError("ConditionalCheckFailedException")
        self.writes += 1
        self.items[key] = dict(Item)


def load(source: str, table: _Table):
    """Execute a handler module with boto3 and botocore replaced by the stand-in."""
    boto3 = types.ModuleType("boto3")
    boto3.resource = lambda *a, **k: types.SimpleNamespace(Table=lambda name: table)
    exceptions = types.ModuleType("botocore.exceptions")
    exceptions.ClientError = _ClientError
    botocore = types.ModuleType("botocore")
    botocore.exceptions = exceptions
    saved = {k: sys.modules.get(k) for k in ("boto3", "botocore", "botocore.exceptions")}
    sys.modules.update({"boto3": boto3, "botocore": botocore, "botocore.exceptions": exceptions})
    os.environ["TABLE_NAME"] = "Tasks"
    try:
        namespace: dict = {}
        exec(compile(source, "<handler>", "exec"), namespace)
        return namespace["handler"]
    finally:
        for k, v in saved.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v


def call(run, event) -> str:
    """Invoke a handler, showing what it logged under its result."""
    logged = io.StringIO()
    with contextlib.redirect_stdout(logged):
        result = run(event, None)
    lines = [f"{result!r}"] + [f"    log: {line}" for line in logged.getvalue().splitlines()]
    return "\n".join(lines)


def main() -> int:
    if len(sys.argv) == 5:
        handler, policy, fixed, fixed_policy = (open(p, encoding="utf-8").read() for p in sys.argv[1:])
    else:
        handler, policy, fixed, fixed_policy = HANDLER, POLICY, FIXED, FIXED_POLICY
    task = {"userId": "u-7", "taskId": "t-1", "title": "Write the lab"}

    print("step 1: review the submitted handler and policy")
    report(review_code(handler, "handler.py") + review_policy(policy, "policy.json"))

    print("\nstep 2: run the submitted handler twice with the same task")
    table = _Table()
    run = load(handler, table)
    for n in (1, 2):
        print(f"  call {n}: {call(run, dict(task, title=f'attempt {n}'))}")
    print(f"  the table took {table.writes} writes and holds {len(table.items)} item, "
          f"titled {table.items['t-1']['title']!r}: the retry replaced the first write silently")

    print("\nstep 3: review the fixed handler and policy")
    report(review_code(fixed, "fixed.py") + review_policy(fixed_policy, "fixed.json"))

    print("\nstep 4: run the fixed handler")
    table = _Table()
    run = load(fixed, table)
    print(f"  call 1:        {call(run, dict(task))}")
    print(f"  call 2:        {call(run, dict(task, title='attempt 2'))}")
    print(f"  missing title: {call(run, {'userId': 'u-7', 'taskId': 't-2'})}")
    print(f"  the table holds {len(table.items)} item, titled {table.items['t-1']['title']!r}")

    print("\nstep 5: left for a person")
    for question in (
        "Does this step serve a stated objective, and is the learner writing the part it teaches?",
        "Does the lab's checker fail on the untouched lab, and pass for more than one right answer?",
        "Is the failure a learner will hit the one the lab means to teach?",
        "Will a newcomer following the text reach this step with what it assumes?",
    ):
        print(f"  - {question}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
