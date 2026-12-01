---
title: Real-time and graphics systems
summary: "The median completion time barely moved while the deadline miss rate went from zero to a quarter, and then the system fell off a cliff."
description: "The median completion time barely moved while the deadline miss rate went from zero to a quarter, and then the system fell off a cliff."
diataxis: explanation
audience: developer
concept: realtime-systems
tags: [dom, context]
---

# Real-time and graphics systems

*The median completion time barely moved while the deadline miss rate went from zero to a quarter, and then the system fell off a cliff.*

`context` · difficulty 2 · 4h

> Documenting graphics, simulation and real-time systems, where timing is part of correctness.

## What it is

Systems where being late is being wrong. A real-time system is not a fast
system; it is one with a **deadline**, and a result delivered after the
deadline has no value, or negative value. Graphics is the familiar case: a
frame that misses the display refresh is not a slightly slower frame, it is a
dropped frame, and the user sees a stutter rather than a delay.

That one property changes which numbers matter, and it is the thing documentation
in this domain most often gets wrong.

## Overview

Most software is judged by whether its answer is right and, separately, by how
fast it arrives. Real-time software folds the two together: an answer that
arrives after its deadline is a wrong answer. Graphics, physics simulation,
audio, robot control and sensor processing all work this way. For a
documentation person coming from web services or APIs, this is the domain where
the habits that served well, such as quoting averages and calling a system fast,
actively mislead readers.

**The problem real-time design solves is predictability, not speed.** A renderer
at 60 Hz has about 16.6 ms to produce each frame. A motor controller might have
a millisecond or less to compute its next command. Neither benefits much from
being faster on average; both suffer badly from being late occasionally. So
real-time engineering is about bounding the worst case: knowing how long the
work takes at most, leaving headroom, and keeping anything unpredictable off the
critical path.

**The field distinguishes how much a missed deadline costs.** In a hard
real-time system, such as flight control, a miss is a failure that may be
unsafe. In a firm system, such as video playback, the late result is simply
thrown away. In a soft system, such as an interface animation, lateness degrades
the experience without breaking it. The distinction comes from real-time
scheduling research and decides what documentation should promise: a guarantee,
or a description of how the system degrades.

**General-purpose operating systems are built for the opposite goal.** Linux,
Windows and macOS schedule for overall throughput and fairness, which means any
thread can be delayed by other work, interrupts, page faults or power
management. The golden path below shows the result: identical work on a shared
machine missed between a quarter and four fifths of its deadlines across runs.
Real-time work narrows that variance with real-time kernels such as Linux's
PREEMPT_RT, dedicated cores, locked memory, priority settings and code that
avoids allocation in its hot path. Tools such as cyclictest exist to measure how
late the scheduler wakes a thread, because that latency is part of every budget.

**Graphics engines and simulators manage the same problem with structure.** A
typical game loop separates a fixed simulation step, which keeps physics stable
and reproducible, from rendering, which runs as often as the hardware allows and
interpolates between steps. That pattern explains settings readers will meet in
[robotics simulation](robotics-sim.md) and [USD-based tools](usd-omniverse.md):
physics rates, rendering rates and what happens when the simulation cannot keep
up. It also explains why the [GPU](gpu-computing.md) work in a frame has to be
scheduled and measured against the same budget as the CPU work.

**What limits real-time claims is measurement.** A worst case observed in
testing is not a guaranteed bound; it is only the worst case that happened to
occur. Timing depends on the hardware, the kernel, the background load and the
configuration, so numbers measured on one machine rarely transfer to another.
Formal worst-case execution time analysis exists for hard systems, and it is
expensive enough that most products rely on measurement with margin instead.

**This matters to documentation because timing is part of the specification.** A
page that says a feature is real-time without stating the deadline, the miss
rate and the conditions of measurement has made a claim nobody can check. The
useful documentation here states budgets in milliseconds, gives tail percentiles
and maximums, says what happens when a deadline is missed, and names the kernel,
hardware and configuration the numbers depend on. The same discipline about
percentiles applies to [inference serving](inference-serving.md), where a
deadline is a service-level target instead of a frame. A writer who understands
why the median hides failure here will ask better review questions everywhere
else.

## How this applies to your role

This matters because the metric conventions a documentation writer brings from web services
are actively misleading here, and graphics, simulation, [robotics](robotics-sim.md) and real-time systems all share
this property.

In a web service, a slow request is a degraded request and the mean is a
reasonable summary. In a real-time system, the mean is close to irrelevant: a
system that meets its deadline 99 percent of the time and misses one percent
has a one percent failure rate, and the mean will look excellent either way.
Writing "average frame time 8 ms" about a 60 Hz target is technically true and
tells the reader nothing about whether their frames land.

## The golden path

Run the same work against tightening deadlines and watch the summary statistics
stay healthy while the system fails. About twenty-five minutes, pure Python, no
hardware.

**Step 1: a periodic task, and the work it does**

```python
for i in range(N):
    target = start + (i + 1) * period / 1000
    now = time.perf_counter()
    if target > now:
        time.sleep(target - now)
    sum(x * x for x in range(WORK))            # the work
    done.append((time.perf_counter() - target) * 1000)
```

```
the work itself: mean 2.068 ms per cycle
```

About two milliseconds of work. Now give it less and less room.

**Step 2: sweep the deadline**

One run, on a shared two-core cloud machine:

```
  period  misses        completion time (ms)
    (ms)              mean     p50     p99     max
    10.0     0/250    2.363   1.762   4.314   4.551
     5.0     0/250    1.702   1.521   3.108   4.332
     2.0    67/250    3.308   1.482  22.912  24.702
     1.5   250/250   39.945  42.665  47.797  49.909
```

Read the `p50` column down the first three rows: **1.762, 1.521, 1.482 ms.** It
does not rise. It improves.

Now read the miss column beside it: **0, then 0, then 67 of 250.**

**A quarter of deadlines missed, and the median is better than it was on the
row with no misses at all.** A dashboard plotting median completion time would
show a healthy, improving line. The mean rises from 2.4 to 3.3 ms, which nobody
pages anyone about. The columns that noticed are `p99`, which went to 22.9 ms,
fifteen times the median, and the miss count.

**Step 3: the numbers move, and the shape does not**

Repeating the sweep is itself instructive. At the 2 ms period, across six runs:

```
misses at period 2.0 ms:  67, 81, 164, 176, 202, 205  (of 250)
```

A factor of three, from nothing but what else the machine was doing. So the
specific counts above are one sample and not a property of the code, which is
worth saying before quoting any of them.

Three things were stable across every run:

```
a loose deadline (10 ms)   0 misses, always
a tight one (1.5 ms)       250/250, always
the median, before the cliff  stayed between 1.4 and 4 ms
```

The median never tracked the miss rate, in any run. That is the transferable
finding, and the variance is the second one: a general-purpose machine cannot
give a repeatable answer here, which is precisely why real-time work reaches
for a dedicated kernel, pinned cores and locked memory rather than better
averages.

**Step 4: the cliff**

Wherever the transition falls, it is not gradual:

```
  2.0 ms period:   67/250 missed,  p50  1.5 ms
  1.5 ms period:  250/250 missed,  p50 42.7 ms
```

Completion time goes from 1.5 ms to 42.7 ms, a factor of 28, for a 25 percent
tightening of the deadline. Once the work cannot fit in the period, each cycle
starts late, so the next starts later, and lag compounds without limit. There is
no gentle region: the system is fine, then it is unrecoverable.

That is the characteristic failure shape of this whole domain, and it is why
headroom is discussed differently here. A web service at 80 percent
utilization is busy. A real-time system at 80 percent utilization is one
scheduling hiccup from the cliff.

**Step 5: what this means for the writing**

Three consequences, each a concrete documentation decision:

```
state the deadline, not the average      "16.6 ms at 60 Hz", never "fast"
publish the miss rate                    the mean cannot express failure
publish the tail, p99 and max            the median hides a 22.9 ms p99 at p50 1.5
```

And one more that is easy to miss. In the run above, the work took 2.07 ms and
median completion at a 10 ms period was 1.76 ms, which looks impossible. They
are different statistics, a mean against a median, on a machine whose timings
vary by a factor of three. That is the lesson rather than a
footnote: on this hardware the overhead of being scheduled is not separable
from the noise, so any budget a page offers has to be stated with the margin
included and the measurement conditions named.

**What you built.** A deadline sweep showing a median that improves while a
quarter of deadlines are missed, a variance measurement showing the counts are
not reproducible, the cliff where lag starts compounding, and the things a page
in this domain has to publish instead of an average.

## Reference

### Hard, firm and soft

| Kind | A missed deadline | Example |
|---|---|---|
| Hard | System failure, possibly unsafe | Flight control, motor commutation |
| Firm | The result is worthless, no harm | A dropped video frame |
| Soft | Value degrades with lateness | A UI animation, a game's physics |

Most things called real-time are firm or soft. The distinction matters in
writing because it decides whether the correct advice is "guarantee it" or
"degrade gracefully", and those are different pages.

### Which numbers to publish

| Statistic | Says | Verdict here |
|---|---|---|
| Mean | Typical throughput | Nearly useless; see step 2 |
| Median | Typical experience | Actively misleading; it was flat at 27% misses |
| p99, p99.9 | The tail that fails | Essential |
| Max over a run | The worst case observed | Essential, and not a bound |
| Deadline miss rate | The failure rate | The number that matters |
| Jitter, max minus min | Predictability | Often the real requirement |
| Worst-case execution time | A provable bound | Hard systems only, and expensive |

A page that quotes a mean in this domain has chosen the one statistic that
cannot express the failure mode.

### Frame budgets, as the familiar case

| Refresh | Budget per frame |
|---|---|
| 30 Hz | 33.3 ms |
| 60 Hz | 16.6 ms |
| 90 Hz | 11.1 ms |
| 120 Hz | 8.3 ms |
| 144 Hz | 6.9 ms |

The budget covers everything: simulation, culling, draw submission, present,
and the scheduling overhead from step 5. Documentation that gives a per-feature
cost without saying what the budget is leaves the reader unable to add up.

### Why a general-purpose OS is not real-time

| Source of lateness | Typical scale |
|---|---|
| Scheduler granularity | Tens of microseconds to milliseconds |
| Another process being runnable | Unbounded |
| Page faults and memory allocation | Microseconds to milliseconds |
| Garbage collection, where present | Milliseconds, unpredictably |
| Interrupt handling | Microseconds |
| Frequency and thermal management | Milliseconds, and invisible |

Measured here: the same sweep gave between 67 and 205 deadline misses out of
250 across six runs, a factor of three from nothing but neighboring load. A
page claiming a sub-millisecond guarantee on a stock kernel is claiming
something the kernel does not offer, and this is why real-time work reaches for
`PREEMPT_RT`, core pinning, locked memory and allocation-free hot paths.

### Terms worth recognizing

| Term | Means |
|---|---|
| Jitter | Variation in timing, often worse than latency |
| Determinism | The same input gives the same timing |
| Priority inversion | A low-priority task blocking a high-priority one |
| Starvation | A task that never gets scheduled |
| Admission control | Refusing work to protect the deadline |
| Headroom | Unused capacity, which is the safety margin |
| WCET | Worst-case execution time, a proved upper bound |

### Things to put in a page in this domain

| Do | Instead of |
|---|---|
| State the deadline in milliseconds | "Real-time", "fast", "low latency" |
| Publish a miss rate | A mean |
| Give the tail and the max | A single number |
| Include scheduling overhead in budgets | Quoting the work alone |
| Say what degrades when the deadline is missed | Leaving the failure mode implicit |
| Name the required kernel or configuration | Implying stock hardware suffices |

## Building it for real

The golden path runs one Python loop on one shared machine and shows the
statistics a page should publish. Documenting a real-time product means timing
claims on specific hardware, safety-relevant behavior, configuration readers
must apply themselves, and numbers that change with every driver and kernel.
These are the questions to answer.

**Timing claims: what must a published number include?** The deadline, the miss
rate over a stated run length, the p99 and maximum, and the full measurement
conditions: hardware, operating system and kernel, configuration, background
load and duration. A timing figure without its conditions is not reproducible,
and a reader cannot tell whether their system should match it.

**Hard, firm or soft: how should the docs say which one applies?** State it
explicitly at the top of the relevant page, along with what the system does on a
miss: drop the frame, hold the last command, stop safely or degrade. Never use
the word real-time without that sentence. Readers integrating with
safety-relevant systems need the failure behavior more than the typical timing.

**Safety: who reviews content about timing failures?** Anything describing
behavior on a missed deadline, a watchdog, an emergency stop or a fallback mode
is reviewed by the engineer who owns that behavior, and by safety or compliance
staff where the product has them. The writer does not paraphrase safety behavior
from memory or from a demo; the wording comes from the specification and is
checked against it.

**System configuration: how do you document tuning readers must do?** As a
checklist with a verification step for each item: the kernel variant, core
isolation, CPU frequency settings, memory locking and priority. Each item says
how to confirm it took effect. Tuning a reader cannot verify becomes a support
ticket that starts with "did you set it?"

**Benchmarks: how do you keep published timings honest over time?** Run the
timing tests in CI on the reference hardware, store the results with their
configuration, and regenerate the published table from them. When a driver or
kernel update moves the numbers, the page changes in the same release. See
[documentation CI](documentation-ci.md) and [freshness
monitoring](freshness-monitoring.md).

**Reproducing samples: what should a sample report about its own timing?** Every
sample that has a deadline prints its miss count and tail latency at the end of
a run, not only its output. That lets a reader see at once whether their machine
meets the requirement, and it gives support a number to ask for.

**Frame budgets: how do you document the cost of features?** Give each feature's
cost in milliseconds on named hardware, alongside the total budget at the
supported refresh rates, so readers can add costs up. A percentage of frame time
is only useful if the page says which frame time.

**Terminology: how do you keep timing words consistent?** Define latency,
jitter, deadline, frame time and miss in the [style guide](style-guide.md) and
use them the same way everywhere. Engineering teams use these words loosely, and
a page that mixes them makes a precise claim impossible to read.

## Explaining it to your team

**Lead with the definition, because it is the whole thing.** "A real-time
system is not a fast system, it is one with a deadline, and a result after the
deadline has no value. A frame that misses the refresh is not a slow frame, it
is a dropped frame. That changes which numbers mean anything."

**Then the measurement, which is the part worth bringing.** I ran a fixed piece
of work against tightening periods. At a 10 ms deadline, no misses and a median
of 1.76 ms. At 2 ms, sixty-seven misses out of 250 and a median of 1.48,
*better* than the row with no misses, while p99 went to 22.9 ms, fifteen times
the median. A quarter of deadlines missed and every summary statistic looking
healthy or improving.

**The second finding, which I would not have had without repeating it.** The
miss count at that period ranged from 67 to 205 across six runs, a factor of
three from neighboring load alone. So the counts are not a property of the
code, and the transferable claim is the shape: the median never tracked the miss
rate in any run. The variance is itself the argument for why this domain uses
dedicated kernels and pinned cores rather than better averages.

**The third, which is about headroom.** Tightening the deadline by 25 percent,
from 2 ms to 1.5, took it from sixty-seven misses to all 250 and the median from
1.5 ms to 42.7. Once the work does not fit, every cycle starts later than the
last and lag compounds, so there is no gentle region. That is why utilization
reads differently here: 80 percent in a web service is busy, and in a real-time
system it is one hiccup from the cliff.

**Be honest about the depth.** This is Python on a general-purpose kernel,
which is the right vehicle for showing why general-purpose kernels are not
real-time and the wrong one for anything else. No `PREEMPT_RT`, no GPU, no
frame capture, no graphics pipeline. The reasoning about statistics and budgets
transfers; the engineering does not, and `context` tier is the honest claim.

## Putting it into practice

**The work product.** A deadline sweep over a workload of yours, reported as a miss
rate and a tail rather than an average.

**Three things to do, in order:**

1. Run the sweep in step 2. Predict the period at which misses begin, then look
   at what the median does on either side of it.
2. Take any latency claim in your own documentation and work out whether it
   could be true while the system fails a third of the time. If the claim is a
   mean or a median, it can.
3. Add the scheduling or framework overhead to one published cost figure. Here it
   varied with what else the machine was doing, which is the point: readers
   budget with the number you give them.

**How to tell it is working.** The sweep ran on this
machine and the script is a dozen lines, so the flat median against a 30 per
cent miss rate and the cliff between 2.0 and 1.5 ms are both reproducible.
What is absent is the domain's actual engineering: no real-time kernel, no
graphics pipeline, no frame profiler, no hardware timing. The
[demonstrated](../demonstrated.md) page records this as the statistics rather
than the systems work.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Real-time preemption](https://docs.kernel.org/core-api/real-time/index.html),
  Linux kernel documentation, undated (7.4.0-rc5 documentation). The kernel
  developers' guide to how PREEMPT_RT works and how real-time kernels differ
  from stock ones. Read the theory of operation and hardware sections for what
  the configuration in a product's tuning guide is really doing.
- [Cyclictest](https://wiki.linuxfoundation.org/realtime/documentation/howto/tools/cyclictest/start),
  Linux Foundation real-time Linux wiki, last modified August 2023. How the
  standard tool measures scheduling latency, and why its maximum is not a
  guaranteed worst case. Useful whenever a product's requirements cite
  cyclictest results.
- [Game Loop](https://gameprogrammingpatterns.com/game-loop.html), Robert
  Nystrom, from Game Programming Patterns, undated chapter (site copyright 2009
  to 2021). A clear explanation of fixed simulation steps, variable rendering
  and what happens when a frame runs long. The best short introduction to the
  loop structure behind graphics engines and simulators.

## Related

- [Inference serving and microservices](inference-serving.md), the same tail problem without a deadline
- [GPU computing and CUDA](gpu-computing.md), where frame work actually runs
- [Robotics simulation, Isaac Sim and ROS](robotics-sim.md), deadlines plus physics
- [Cognitive load in technical content](cognitive-load.md), where the per-item against aggregate lesson recurs
