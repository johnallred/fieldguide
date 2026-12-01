---
title: Inference serving and microservices
summary: "Batching bought 14x throughput and cost 21x latency, and past a knee at batch 16 it bought nothing and still cost."
description: "Batching bought 14x throughput and cost 21x latency, and past a knee at batch 16 it bought nothing and still cost."
diataxis: explanation
audience: developer
concept: inference-serving
tags: [dom, context]
---

# Inference serving and microservices

*Batching bought 14x throughput and cost 21x latency, and past a knee at batch 16 it bought nothing and still cost.*

`context` · difficulty 2 · 4h

> Documenting how models are served as microservices, and the agent tooling around them.

**Leads to:** [Reading an AI software stack](ai-stack.md)

## What it is

Putting a trained model behind a network interface so other services can use
it. The model is fixed; everything interesting is the serving layer: batching,
queueing, concurrency, warm-up, and which number you promise.

"Inference microservices" is the current packaging:
the model, a runtime, a server and a health check shipped as a container with
an endpoint. The documentation obligations follow from that being an operable
service rather than a library.

## Overview

Training a model is a project; serving it is an operation that never ends. Once
a model exists, other software needs to send it inputs and get answers back,
reliably, at whatever rate requests arrive, within a time budget and at a cost
someone has agreed to pay. Inference serving is the layer that makes that
happen. For a documentation person it is where AI stops being research and
becomes a service with uptime, capacity limits and configuration that readers
must get right.

**The problem it solves is putting an expensive, stateful computation behind an
ordinary network interface.** A model is large, slow to load and usually tied to
particular hardware. Applications want to call it like any other service: send a
request, get a response. A serving system loads the model once, keeps it warm in
memory, accepts requests over HTTP or gRPC, schedules them onto the hardware and
returns results. Everything difficult about it lives between accepting a request
and running it.

**Batching is the central mechanism, and the central tradeoff.** Hardware such
as a [GPU](gpu-computing.md) does far more work per second when it processes
many inputs at once, so servers group requests into batches. That raises
throughput but makes each request wait for others to arrive. Servers such as
NVIDIA Triton use dynamic batching with a maximum queue delay, so a request
never waits longer than a set bound. Generative models add a further twist:
output arrives token by token, so newer servers batch at the level of each
generation step, often called continuous or in-flight batching. The vLLM work on
PagedAttention showed how much of the gain there depends on managing memory for
the key-value cache, not just on scheduling.

**The packaging has converged on microservices.** An inference microservice
bundles a model, a runtime, a server, an API and health checks into a container
that can be deployed, scaled and replaced like any other service. That makes
deployment familiar to operations teams. It also means the documentation owes
readers everything a service owes them: the API contract, the resource
requirements, the startup behavior, the scaling characteristics and the meaning
of each health probe. Kubernetes distinguishes a process that is alive from one
that is ready for traffic, and a model server that has started but not loaded
its weights is the textbook case.

**Serving is usually compared with two alternatives.** Embedding the model in
the application as a library avoids the network and the extra service, but it
ties model updates to application releases and makes every application carry the
hardware. Calling a hosted model API removes the operational work entirely, at
the price of control over versions, data location and cost per call. Self-hosted
serving sits between them, and teams usually choose it for data control, latency
or cost at volume.

**What limits a serving system is that its performance has no single number.**
Throughput, per-request compute, median latency, tail latency, time to first
token and cold-start time all measure different things, and improving one often
worsens another. The golden path below shows batching raising throughput
fourteenfold while raising the latency a request experiences twentyfold. Any
honest characterization states a latency percentile at a stated arrival rate on
stated hardware, and anything less is a partial claim.

**This matters to documentation because readers deploy from the numbers you
publish.** A reader who sizes a cluster from a throughput figure, or promises a
latency from a compute-only figure, finds out in production. The most useful
serving documentation therefore explains the tradeoffs and how to measure them,
states configuration defaults and why they were chosen, and covers the
operational facts research teams tend to omit: memory per replica, warm-up,
readiness and the versions of the model, runtime and server. Those versions sit
on the stack described in [reading an AI software stack](ai-stack.md), and the
deadline-driven version of the same latency problem appears in [real-time
systems](realtime-systems.md).

## How this applies to your role

This matters because the thing a reader has to get right is a tradeoff, and tradeoffs are
where documentation either earns its keep or misleads at scale.

An inference service has two performance numbers that move in opposite
directions. Vendors publish the flattering one. A reader who deploys against
the published figure and then watches their p99 is the single most common
support path in this area, and the fix is almost always a configuration
decision that a page could have explained.

## The golden path

Measure latency against throughput on a real runtime, and find the point where
the tradeoff stops being a tradeoff. About thirty minutes, CPU only, no model
download.

**Step 1: a real model on a real runtime**

ONNX Runtime, with two matmuls big enough that compute dominates:

```python
g = helper.make_graph(
    [helper.make_node("MatMul", ["x", "w1"], ["h"]),
     helper.make_node("Relu", ["h"], ["hr"]),
     helper.make_node("MatMul", ["hr", "w2"], ["y"])], "mlp", ...)
sess = ort.InferenceSession("big.onnx", providers=["CPUExecutionProvider"])
```

```
model: 33.6 MB of weights, two 1024x4096 matmuls
```

**Step 2: sweep the batch size and report both numbers**

The column that matters is the last one. Requests arriving at 500 per second
have to wait for a batch to fill before it runs, so the latency a request
experiences is that wait plus the compute:

```
  batch  batch ms   per-req ms   throughput   wait for a full batch   total latency
                    (compute)      req/s      at 500 req/s             p50 ms
      1      1.51       1.51          662                0.0             1.5
      2      1.43       0.72         1398                2.0             3.4
      4      1.45       0.36         2765                6.0             7.4
      8      1.55       0.19         5164               14.0            15.5
     16      1.69       0.11         9448               30.0            31.7
     32      3.42       0.11         9370               62.0            65.4
     64      6.78       0.11         9439              126.0           132.8
```

Three things are in that table and only one of them usually gets published.

**Throughput rises 14x**, from 662 to 9,448 requests per second. That is the
number in the benchmark.

**Per-request compute falls 14x**, from 1.51 ms to 0.11 ms. That is the number
in the datasheet, and it is true: once a batch is running, each request's share
of the work really is 0.11 ms.

**The latency a request experiences rises 21x**, from 1.5 ms to 31.7 ms,
because it spent 30 ms waiting for fifteen strangers to arrive. No request
anywhere in the system ever experienced 0.11 ms.

**Step 3: find the knee**

Past batch 16, throughput stops moving: 9,448, then 9,370, then 9,439. Within
noise, identical. Latency keeps climbing: 31.7 ms, 65.4, 132.8.

```
batch 16 -> 64:   throughput  +0%        latency  +4x
```

So there is a configuration that is simply wrong rather than a tradeoff. The
machine saturated at 16, and every batch size above it pays latency for
nothing. A reader cannot deduce where that knee is, because it depends on the
model, the hardware and the arrival rate, which is exactly why the
documentation's job is to tell them to measure it rather than to publish a
default.

**Step 4: the number to promise**

Given the table, the honest commitment is a pair with an arrival rate attached:

```
at 500 req/s, batch 16:  ~9,400 req/s capacity, p50 latency 31.7 ms
at 500 req/s, batch 1:   ~660 req/s capacity,  p50 latency 1.5 ms
```

Either row is defensible. "0.11 ms per request" is not, although it is
arithmetically true, which is what makes it the most effective misleading
number in this field.

**What you built.** A measured latency-throughput curve on a real runtime, a
saturation knee past which batching is pure loss, and two defensible ways to
state the result instead of one flattering one.

## Reference

### The numbers, and what each one hides

| Number | True when | Hides |
|---|---|---|
| Throughput, req/s | Under sustained load | What any one request waited |
| Per-request compute | Inside a running batch | The queue |
| p50 latency | Half the time | The tail that pages someone |
| p99 latency | The number users feel | Cost, since it drives headroom |
| Time to first token | Streaming models | Total completion time |
| Cold-start latency | The first request after a scale-up | Everything, on bursty traffic |

A service characterized by one of these is characterized by none of them. The
pair worth documenting is a latency percentile at a stated arrival rate.

### Batching strategies

| Strategy | Latency | Throughput | Use |
|---|---|---|---|
| None, one request per call | Best | Worst | Interactive, low volume |
| Fixed batch, wait to fill | Worst | Best | Offline and bulk |
| Dynamic batch with a timeout | Bounded | Most of the gain | The usual right answer |
| Continuous or in-flight batching | Good | Best, for generative | Token-by-token models |

The timeout in row three is the parameter that makes the tradeoff tunable, and
it is the one most often left at a default nobody measured.

### What an inference microservice has to document

| Item | Why |
|---|---|
| The latency-throughput curve, with arrival rate | Otherwise the reader picks a batch size blind |
| The saturation point | Above it, configuration is loss, not tradeoff |
| Cold-start time | Determines whether autoscaling can work |
| Warm-up requirement | First-call latency is often 10x |
| Input shape and dtype contract | The commonest integration failure |
| Health against readiness | A loaded model is not a ready one |
| Memory per replica, at the chosen batch | Capacity planning needs it |
| Version of model, runtime and server | Three numbers, see the [stack](ai-stack.md) |

Rows six and seven are the ones that turn a demo into something operable, and
they are the ones a research-led team is least likely to write.

### Health against readiness

| Probe | Should mean |
|---|---|
| Liveness | The process is not wedged |
| Readiness | The model is loaded and warm |

Conflating them produces a service that receives traffic before its weights are
in memory, so the first requests after every deploy are the slowest, and the
dashboard blames the network.

### Where latency actually goes

| Stage | Typically |
|---|---|
| Network and serialization | Small, until payloads are images |
| Queue wait | Dominant under batching; see step 2 |
| Preprocessing | Often on the critical path, often forgotten |
| Model compute | The only part benchmarks measure |
| Postprocessing | Same as preprocessing |
| Cold start | Enormous, and excluded from averages |

Preprocessing is the one to raise in a review. It runs per request, is usually
single-threaded Python, and is absent from every published figure.

## Building it for real

The golden path sweeps one model on one CPU with a simulated arrival rate. A
real inference service runs on shared GPUs, under bursty traffic, with several
model versions, autoscaling and an on-call rotation. These are the questions
documentation for it has to answer.

**Performance figures: what must every published number carry?** The hardware,
the model and its precision, the runtime and server versions, the batch
configuration, the arrival rate or concurrency, and which percentile is
reported. Prefer a curve to a point. Publish the load-generation script beside
it, and refuse to publish a per-request compute time as latency.

**Defaults: should the docs recommend a batch size or queue delay?** Recommend a
starting point with the reasoning, then tell readers how to find their own knee
with a short sweep. The right value depends on their model, hardware and
traffic, so a default presented as optimal is a future support ticket.

**Capacity planning: what does a reader need to size a deployment?** Memory per
replica at the chosen batch size and sequence length, throughput per replica at
the target latency, and cold-start time. Give a worked sizing example with the
arithmetic shown. Without cold-start time, readers cannot tell whether
autoscaling will keep up with their bursts.

**Health and readiness: what should each probe mean?** Liveness means the
process is not wedged; readiness means the model is loaded, warmed and able to
meet its latency target. Document how long readiness takes for each model size,
and what the server does with requests before then. Link to the orchestrator's
own probe documentation rather than restating it.

**API contract: how do you keep the reference accurate?** Generate it from the
server's schema, as [OpenAPI](openapi.md) and [API reference
generation](api-reference-generation.md) describe, and include the input shapes,
data types, limits and error codes. The commonest integration failure is a shape
or type mismatch, so every error response gets an example and a fix.

**Model versions: how do readers know what they are calling?** Every response,
log line and metric should identify the model version, and the docs should say
how to pin one. When a model is replaced, publish what changed in behavior, not
just the new name, in the [release notes](release-notes.md), and keep the old
version's docs available until it is retired.

**Monitoring: what should operators be told to watch?** Queue depth, tail
latency, batch fill rate, GPU memory and utilization, error rate and cold
starts. Document which of these predicts trouble first for this server, and what
to change when it does. A dashboard without a runbook only tells someone when to
worry.

**Security: what does serving documentation owe on data handling?** State where
inputs and outputs are logged, for how long, and how to turn that off. Say which
endpoints need authentication and how. For generative endpoints, describe the
input limits and filtering in place, and do not imply protections the server
does not provide; [security documentation](security-documentation.md) covers the
general practice.

## Explaining it to your team

**Lead with the two numbers moving in opposite directions.** "An inference
service has a throughput number and a latency number and batching trades one
for the other. I measured it on ONNX Runtime: going from batch 1 to 16 bought
14x throughput, 662 to 9,400 requests a second, and cost 21x latency, 1.5 ms to
31.7, because at 500 arrivals a second a request waits 30 ms for fifteen
strangers before any compute happens."

**Then the number that is true and misleading.** Per-request compute falls from
1.51 ms to 0.11 ms, and that is arithmetically correct: inside a running batch
each request's share really is 0.11 ms. No request in the system ever
experienced it. That is the figure that ends up on a datasheet, and the support
path it creates is a reader deploying against it and then looking at their p99.

**The finding I would actually bring to a planning meeting.** Past batch 16 the
throughput stopped moving, 9,448 then 9,370 then 9,439, while latency went to
65 and then 133 ms. Above the knee it is not a tradeoff, it is a wrong setting.
And a reader cannot work out where the knee is, since it depends on model,
hardware and arrival rate, so the documentation's job is to tell them to
measure it rather than to ship a default that looks authoritative.

**Be honest about the depth.** This is a CPU runtime, one model shape, no GPU,
no real server, no autoscaler and no production traffic. It is enough to reason
correctly about the tradeoff and to know which questions to ask, and it is not
operational experience of running inference at scale. For a documentation role
I would rather state that boundary than imply the other thing.

## Putting it into practice

**The work product.** A latency-throughput sweep on whatever runtime you have, with
queue wait included and the knee identified.

**Three things to do, in order:**

1. Run the sweep in step 2 on any model you have. Include the queue wait
   column; it is the one that changes the decision and the one no benchmark
   prints.
2. Find a published per-request latency for a service you use and work out
   whether it is compute-only. If the batch size is not stated next to it, it
   is.
3. Time the first request after a restart against the hundredth. The ratio
   decides whether autoscaling is viable, and it is rarely documented.

**How to tell it is working.** The measurements ran against
ONNX Runtime 1.29 with a 33.6 MB two-matmul model on this machine's CPU, and
the sweep is a short script. What is absent is everything operational: no GPU,
no Triton or comparable server, no containers, no autoscaling, no real traffic
and no tail-latency work under contention. The [demonstrated](../demonstrated.md)
page records this as partial on that basis, and `context` tier is the honest
claim.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Batchers](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/user_guide/batcher.html),
  NVIDIA Triton Inference Server documentation, undated. How Triton's dynamic
  batcher forms batches and how the maximum queue delay bounds each request's
  wait. The page's own tuning advice matches the sweep in the golden path.
- [Efficient Memory Management for Large Language Model Serving with
  PagedAttention](https://arxiv.org/abs/2309.06180), Woosuk Kwon et al., 2023.
  The paper behind vLLM, explaining why memory for the key-value cache limits
  batching for generative models. Read it to understand what continuous batching
  servers are optimizing.
- [Configure Liveness, Readiness and Startup
  Probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/),
  Kubernetes documentation, last modified June 2026. The orchestrator's
  definition of each probe, including startup probes for slow-starting
  containers. Read it before documenting what a model server's health endpoints
  mean.

## Related

- [Reading an AI software stack](ai-stack.md), the versions underneath this
- [GPU computing and CUDA](gpu-computing.md), where the compute usually runs
- [Real-time and graphics systems](realtime-systems.md), the same tail-latency problem with a deadline
- [Time to first success](time-to-first-success.md), the documentation metric with the same shape
