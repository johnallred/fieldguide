---
title: Integrating with APIs
summary: "Writing a client against a real server found three defects: two in the server, and the first one in the client, because the integrator read the wrong field."
description: "Writing a client against a real server found three defects: two in the server, and the first one in the client, because the integrator read the wrong field."
diataxis: how-to
audience: developer
concept: api-integration
tags: [auto, core]
---

# Integrating with APIs

*Writing a client against a real server found three defects: two in the server, and the first one in the client, because the integrator read the wrong field.*

`core` · difficulty 2 · 4h

> Connecting your content tooling to other systems through their APIs.

**Prerequisites:** [Python for content automation](python-for-content.md)

## What it is

The third part of content automation, after automating tasks and transforming
data: making a program talk to a service it does not control. In documentation
work those services are the ones holding
content and process, a CMS, a ticket tracker, a translation vendor, a
repository host, a search index, and increasingly the documentation platform is
itself the server, answering an agent.
The [transformation](content-data-transformation.md) half decides what crosses the boundary; this half decides how it gets there.

The work divides unevenly. Calling an endpoint that behaves is twenty minutes.
Everything after that is deciding what the client does when the service
disagrees, and that is where integrations are actually written.

## Overview

Documentation work increasingly runs through other people's systems. Pages are
pulled from a CMS, tickets are opened in a tracker, strings go to a translation
vendor, builds report to a repository host, search indexes are updated by API,
and AI assistants call tools that the documentation platform itself serves. API
integration is the skill of writing a program that talks to a service you do not
control, and keeps behaving sensibly when that service does something
unexpected.

**The problem it solves is the gap between a demo and a dependable job.** A call
that works once is easy, and most tutorials stop there. The real work is
deciding what the client does when the service is slow, down, rate limited,
returns half a list, changes its response shape, or reports a failure in a field
the client was not reading. Those cases decide whether a nightly sync quietly
loses a third of its records or stops and says so.

**Every protocol has two error channels, and confusing them is the
characteristic bug.** One is the transport or protocol layer: an HTTP status, or
a JSON-RPC `error` object, meaning the request itself was not understood. The
other is the application layer: a well-formed response whose content says the
operation failed. The Model Context Protocol makes the split explicit, reporting
unknown tools and invalid arguments as protocol errors and failures inside a
tool as a normal result flagged with `isError`. HTTP APIs often do the same with
a 200 status and a failure field in the body. A client that branches on only one
channel works until something goes wrong, which is the moment it needed to work.

The patterns for surviving this are well established in distributed systems
practice. Set a timeout on every call, because many clients wait forever by
default. Retry only what is safe to retry, which in practice means idempotent
operations, and back off with randomized delays so a crowd of clients does not
hammer a struggling service in step. Respect rate-limit signals the server
sends. Check partial results against totals. Validate the response shape against
a schema. Write progress to disk as the job runs, so a failure at hour three
does not lose hours one and two. Read credentials from the environment and never
log them.

**Integration runs in both directions.** Documentation teams consume APIs, and
they also publish them: a search endpoint, a content export, an [MCP](mcp.md)
server that lets an agent query the docs. The lessons from consuming transfer
directly to publishing. Use one error channel consistently, mark failure with a
flag rather than prose, reject unknown values instead of returning a plausible
empty result, and write messages that name the fix. Standards such as Problem
Details for HTTP APIs exist so that every API need not invent its own error
format. Reference material for a published API is covered by
[OpenAPI](openapi.md) and [API reference
generation](api-reference-generation.md).

**Compared with the alternatives, a written integration is the durable one.**
Manual export and import works for a one-off and fails the second time. A
vendor's prebuilt connector is quick and hides exactly the failure handling this
page is about, so you inherit its decisions without seeing them. An
integration-platform workflow sits in between. A small script with explicit
failure handling, tested and run in CI, is the usual right answer for a
documentation team that needs to trust the result.

**The main limit is that some failures are invisible to the client.** A service
that accepts a misspelled filter and returns an empty list, or a search that
returns plausible but wrong results, raises no error at all. No amount of error
handling catches a confident wrong answer; only checks against known
expectations do, which is why [retrieval evaluation](retrieval-evaluation.md)
exists for search clients.

**For documentation work, the stakes are content integrity.** Integrations move
the corpus between systems, so a silent failure means missing pages, stale
translations or an assistant answering from half an index. The
[transformation](content-data-transformation.md) step decides what crosses the
boundary, and [Python for content](python-for-content.md) supplies the tools to
write the client. This page is about getting it across reliably, and knowing
when it did not.

## How this applies to your role

This matters because the content a documentation team needs is almost never in the
repository. It is in the issue tracker, the CMS, the analytics product and the
localization vendor, and the only way to ask a question spanning two of them is
a program.

There is a second reason that is newer, and it is why this concept is `core`
rather than supporting: the documentation platform is now on the other side of
the line. An [MCP server](mcp.md) over a corpus is an API that other people's
agents integrate against, so a documentation engineer writes clients *and*
publishes one. The two halves teach each other, and the fastest way to learn
what a published API owes its consumers is to be a bad consumer of your own.

## The golden path

Write a client against a real server, deliberately misuse it, and see what the
integration has to survive. About thirty minutes. The target is the companion
repository's [MCP server](mcp.md), so there is no network and no credential
involved.

**Step 1: the smallest honest client**

JSON-RPC over stdio, which is a pipe, a line of JSON, and a line back:

```python
proc = subprocess.Popen([sys.executable, SERVER, "--docs", DOCS],
                        stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE, text=True, bufsize=1)

def call(method, params=None, rid=[0]):
    rid[0] += 1
    req = {"jsonrpc": "2.0", "id": rid[0], "method": method}
    if params is not None:
        req["params"] = params
    proc.stdin.write(json.dumps(req) + "\n")
    proc.stdin.flush()
    line = proc.stdout.readline()
    return json.loads(line) if line else {"__dead__": True}
```

The `__dead__` branch is there from the first version, because the commonest
failure of a subprocess transport is the other end exiting, and `readline()` on
a closed pipe returns an empty string rather than raising.

```
initialize        -> {'name': 'docpack-docs', 'version': '0.3.0'}
tools/list        -> search_docs, get_page, list_pages

search_docs  {"query": "how do I make the chunks smaller"}         3300 chars
search_docs  {"query": "...", "diataxis": "how-to"}                4106 chars
list_pages   {}                                                    1815 chars
get_page     {"path": "how-to/pack-for-rag.md"}                    2253 chars
```

Four calls, four answers. By the usual standard the integration is finished.

**Step 2: misuse it on purpose**

The part worth writing is the next table: six requests a real client will
eventually make by accident.

```
  unknown method         rpc-error -32601 method not found: tools/frobnicate
  unknown tool           ok        Error: 'unknown tool: nope'
  missing argument       ok        Error: 'path'
  path outside the tree  ok        Error: path escapes the documentation tree.
  bad diataxis value     ok        No matches for 'x'.
  empty query            ok        No matches for ''.

still alive after all of that: True
```

The server survives everything, refuses the path traversal, and reports one
case as a protocol error. Five come back as **successful calls**, three of
them with text beginning "Error:", which would mean a client can detect failure only by
string-matching prose.

That reading is wrong, and the mistake is the useful part of this page.

**Step 3: the first defect was in the client**

MCP reports a tool-level failure as a successful JSON-RPC response whose result
carries `isError: true`. The server was setting it. My client checked only for
a JSON-RPC `error` key, printed `ok` for everything else, and produced a table
that blamed the server for my own bug.

```
  unknown tool           TOOL-ERR  Error: 'unknown tool: nope'
  missing argument       TOOL-ERR  Error: 'path'
  path outside the tree  ok        Error: path escapes the documentation tree.
  bad diataxis value     ok        No matches for 'x'.
  empty query            ok        No matches for ''.
```

Worth dwelling on, because it is the characteristic integration bug and it is
not a coding mistake. The protocol has two error channels with different
meanings, the client implemented one, and every response was still structurally
valid. Nothing threw. The client was reading a field that does not carry the
answer, and the output looked like evidence.

**Step 4: now the two real defects**

With the flag read correctly, two rows are genuinely wrong.

A rejected path traversal reports `isError: false` while its text says "Error:".
The flag and the prose disagree, the flag is the documented thing to check, and
so a careful client is told that a refused security-relevant lookup succeeded.
The cause is that `get_page` returned an error *string* instead of raising,
bypassing the handler that sets the flag:

```python
if not target.is_relative_to(self.docs_dir.resolve()):
    return "Error: path escapes the documentation tree."    # before
    raise ToolError("path escapes the documentation tree")  # after
```

And an unknown filter value came back as "No matches", indistinguishable from a
question the corpus genuinely cannot answer. A typo in an enum and an empty
result set are different answers and were the same response:

```python
if diataxis is not None and diataxis not in DIATAXIS_TYPES:
    raise ToolError(f"unknown diataxis type {diataxis!r}; expected one of ...")
```

The third row, `Error: 'path'`, was a bare `KeyError` whose `str()` is the key
name, so the message named the problem without stating it.

```
  unknown method         rpc-error -32601 method not found: tools/frobnicate
  unknown tool           TOOL-ERR  Error: unknown tool: nope; expected one of search_docs, ...
  missing argument       TOOL-ERR  Error: get_page requires a 'path' argument
  path outside the tree  TOOL-ERR  Error: path escapes the documentation tree
  bad diataxis value     TOOL-ERR  Error: unknown diataxis type 'nonsense'; expected one of ...
  empty query            ok        No matches for ''.
```

One channel, actionable messages, and the single remaining `ok` is a real empty
result.

**Step 5: the finding that only appeared in a test**

Writing the test for that empty result produced a surprise. A query of apparent
gibberish returned four confident matches, because [BM25](vector-stores.md) tokenizes "zzzqqq no
such term anywhere" and matches on `term` and `anywhere`. A genuinely empty
result needs out-of-vocabulary tokens throughout.

```python
#: Genuinely out of vocabulary. "no such term anywhere" matches on `term`.
call(server, "search_docs", {"query": "zzzqqq wwwvvv xxxyyy"})
```

So an integrator cannot use an empty result set to detect a bad query. Empty is
rare, and the normal failure of a search API is a **confident low-relevance
match**: a client branching on `if not results` has written a branch that
practically never runs, against a silent failure that happens constantly.

**What you built.** A working client, a misuse table, one client bug that
produced false evidence, two server defects fixed so failure travels on one
channel, and fourteen tests that assert on the flag rather than the prose.

## Reference

### What to write before the happy path works

| Concern | Why first |
|---|---|
| The transport dying | A closed pipe returns empty, it does not raise |
| A timeout on every call | The default in most clients is to wait forever |
| Which field means failure | See step 3; there is usually more than one |
| Retry policy, and what is safe to retry | A retried write is a duplicate |
| What a partial result looks like | Pagination truncates silently |
| Logging the request, not only the error | An error without its request is unactionable |

### The two error channels, in any protocol

| Channel | Means | Example |
|---|---|---|
| Transport or protocol | The request was not understood | HTTP 400, JSON-RPC `error` |
| Application or tool | Understood, and the answer is a failure | `isError: true`, a 200 with `"status": "failed"` |

Nearly every real API has both, they are easy to confuse, and confusing them
produces a client that works until something goes wrong. The question to settle
before writing any client: *which field do I branch on, and what does the other
one mean when it disagrees?*

### Failure modes a client has to handle

| Mode | Detected by | Usually forgotten |
|---|---|---|
| The service is down | A timeout | No |
| The service is slow | A timeout you set | Yes |
| Authentication expired mid-run | A 401 on call 400 of 900 | Yes |
| Rate limited | 429, or silence | Yes |
| A partial page of results | Comparing count to total | Yes |
| An enum value it does not know | Only if the server checks | Yes, on both sides |
| A confident wrong answer | Nothing; only a human | Always |
| The response shape changed | A schema check | Yes |

The last four are the ones that cost a day, and three of them are a server
choosing to be permissive where it should have refused.

### Publishing an API, learned from consuming one

| Obligation | Because |
|---|---|
| One error channel, used consistently | A client can only branch on one |
| A flag, not prose, for failure | Text is for humans; flags are for code |
| Messages naming the fix, not the symptom | `Error: 'path'` names a key, not a problem |
| Reject unknown enum values | A typo otherwise returns a plausible empty set |
| Refuse by raising, not by returning text | Any other path bypasses the flag |
| List what you accept, in the error | Saves the client reading the schema |
| A test per failure mode, asserting the flag | They regress silently |

Every row came from being a bad consumer of this server for twenty minutes.

### Where credentials live

| Approach | Verdict |
|---|---|
| Environment variable, read once | Fine |
| A secrets manager | Better, where one exists |
| A config file outside the repository | Acceptable |
| In the repository, encrypted | No; the history is forever |
| Hardcoded for a quick script | Becomes permanent within a week |

An integration script's credentials end up in CI eventually, so write it as
though they already are: read from the environment, fail loudly when absent,
and never log request headers.

### Rate limits and bulk work

| Pattern | Use |
|---|---|
| Sequential with a small sleep | A few hundred calls; honest and slow |
| Respecting `Retry-After` | Always, when the server sends it |
| Exponential backoff with jitter | Anything unattended |
| Checkpointing to disk per batch | Any job over a few minutes |
| Concurrency | Last; it multiplies every other failure mode |

The checkpoint is the one that pays. A four-hour extraction that dies at hour
three having written nothing is the most expensive mistake available here, and
appending JSONL as you go prevents it.

## Building it for real

The golden path writes one client against one local server, run by hand, with no
credentials, no rate limits and no other users. Real integrations run unattended
against remote services that change without notice, carry secrets, and move
content that other teams depend on. These are the questions that come up, with
the answer this guide would give.

**Credentials: where do secrets live, and who can rotate them?** In the CI
platform's secret store or a secrets manager, injected as environment variables
at run time. Use a dedicated service account with the narrowest scope the job
needs, never a person's token. Document who owns the account and how to rotate
the key, and make the job fail loudly when the variable is missing.

**Retries: what is safe to retry, and how often?** Reads, and writes that carry
an idempotency key or are naturally idempotent, such as "set this field to this
value". Never blindly retry a create. Use exponential backoff with jitter, a
small maximum number of attempts, and honor `Retry-After` when the server sends
it. Retry in one layer only; retries stacked in several layers multiply.

**Bulk jobs: how do you move ten thousand records without losing any?**
Checkpoint after every batch to an append-only file, make the job resumable from
the last checkpoint, and compare the final count with the source's total. Run
sequentially first; add concurrency only when the sequential job is correct and
too slow, and cap it below the service's rate limit.

**Change: how do you find out the service changed its API?** Validate every
response against a schema you keep in the repository, and fail on unknown
required fields or missing ones. Pin the API version where the service offers
it. Run a small contract test against the real service on a schedule, so a
change is caught by a test rather than by a broken publish.

**Monitoring: how do you know an unattended job worked?** Record, per run,
records read, written, skipped and failed, and the duration. Alert on a failed
run, and also on a successful run whose counts moved far from the previous one.
A job that succeeds with zero records is the failure to watch for.

**Testing: how do you test against a service you do not control?** Record real
responses, including the failures, and replay them in unit tests. Write one test
per failure mode in the reference tables, asserting the client's behavior, not
just that it did not crash. Keep a thin, separate set of live tests against a
sandbox account, and never point tests at production data.

**Publishing: what do you owe the people calling your API?** One error channel
used consistently, a machine-readable failure flag, messages that name the fix,
rejection of unknown values, and a changelog with deprecation notice before any
breaking change. Document every error the client can receive with
[OpenAPI](openapi.md) or the protocol's own schema, and test each one.

**Ownership: who maintains an integration once it works?** The team whose
content it moves, named in the repository beside the code. Integrations rot when
their author moves on, because the service changes and nobody is watching. Put
the runbook (what it does, how to rerun it, how to rotate its key) next to the
script.

## Explaining it to your team

**Lead with where the work actually is.** "Calling an endpoint that behaves is
twenty minutes. The integration is everything after: which field means failure,
what is safe to retry, what a partial result looks like. I write the
transport-died branch and the timeout before the happy path, because a closed
pipe returns empty rather than raising."

**Then the story, which is worth telling precisely because it does not
flatter.** I wrote a client against an MCP server I also maintain, and produced
a table showing five failure modes reported as successes. The server was
correct: MCP signals a tool failure as a successful response carrying
`isError: true`, my client checked only the JSON-RPC error key, and my output
looked like evidence against the server. That is the characteristic integration
bug. Two error channels with different meanings, the client implementing one,
nothing throwing, every response structurally valid.

**Then what was genuinely wrong, which reading the right field exposed.** Two
defects. A refused path traversal reported success while its text said "Error:",
because that branch returned an error string instead of raising and so bypassed
the flag. And an unknown filter value returned "No matches", making a typo in an
enum indistinguishable from a question the corpus cannot answer. Both are a
server being permissive where it should refuse, and both are now tests that
assert on the flag rather than the prose.

**One sharper point.** A search API almost never returns nothing. Writing the
test for an empty result, my gibberish query matched four chunks because BM25
tokenized it and hit on `term` and `anywhere`. So a client branching on
`if not results` has a branch that practically never runs, and the real
failure, a confident low-relevance match, has no branch at all. That is why
retrieval needs [evaluation](retrieval-evaluation.md) rather than error
handling.

**The tradeoff to name.** All of this was learned against a local server
with no auth, no network and no rate limit, which is the easiest integration
there is. It taught the contract questions well and taught nothing about
credentials expiring mid-run, pagination over a moving dataset, or a vendor
whose staging and production behavior differ. Those need the real service, and
I would not claim them from a stdio pipe.

## Putting it into practice

**The work product.** A client of yours with a misuse table, and whichever end you
control fixed so that failure travels on one channel.

**Three things to do, in order:**

1. Take an API you already integrate with and establish which field means
   failure and what the other does when they disagree. Predict first; this page
   exists because I got that wrong on a server I maintain.
2. Send your client six deliberately malformed requests and tabulate the
   replies. Twenty minutes, and it will find something.
3. Add a checkpoint to the longest extraction script you own. It prevents the
   most expensive failure in this area and the fix is an append.

**How to tell it is working.** The client is a short script driving `docpack`'s `mcp_server/server.py` over
stdio. The two server defects are fixed in that file with the reasoning left
in comments. `tests/test_mcp_server.py` holds fourteen tests asserting on
`isError` rather than on message text, including one that a bad filter value
is distinguishable from an empty result. That client involves no network: no
authentication, no rate limiting, no pagination, no third-party service.

The network half is in this guide. `scripts/github_api.py` is the client the
[freshness monitor](freshness-monitoring.md) uses against the GitHub REST API
every week. It sends a bearer token from the environment, and paginates by
following the `Link` header rather than counting pages. It waits out a rate
limit when the reset is near and reports it when it is not, obeys
`Retry-After`, and retries server errors with backoff. It sends ETags back, so
an unchanged answer costs nothing, and its errors carry GitHub's own message. Its first local run, unauthenticated,
spent the 60-request hourly allowance and stopped with the reset time rather
than retrying into it. Nine tests drive every branch through a scripted
transport.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Timeouts, retries, and backoff with
  jitter](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter),
  Marc Brooker, Amazon Web Services, 2019. The clearest practical account of why
  every call needs a timeout, when retries help and hurt, and why backoff needs
  randomness.
- [JSON-RPC 2.0 Specification](https://www.jsonrpc.org/specification), JSON-RPC
  Working Group, 2010, updated 2013. A short specification worth reading in
  full; its rule that a response carries either a result or an error, never
  both, is the protocol-level half of the two-channel problem.
- [Tools](https://modelcontextprotocol.io/specification/2025-06-18/server/tools),
  Model Context Protocol specification, version 2025-06-18. The error handling
  section defines protocol errors and tool execution errors flagged with
  `isError`, the exact distinction the golden path trips over.
- [RFC 9457: Problem Details for HTTP
  APIs](https://www.rfc-editor.org/rfc/rfc9457.html), M. Nottingham, E. Wilde
  and S. Dalal, IETF, 2023. The standard JSON format for HTTP API errors; the
  thing to adopt when you publish an API rather than inventing an error shape.

## Related

- [Python for content automation](python-for-content.md), the proficiency underneath
- [Transforming content as data](content-data-transformation.md), what usually crosses the boundary
- [MCP](mcp.md), the server integrated against here
- [Retrieval evaluation](retrieval-evaluation.md), why a search client cannot rely on error handling
- [Security documentation](security-documentation.md), where credential handling gets enforced
