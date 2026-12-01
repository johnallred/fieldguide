---
title: GPU computing and CUDA
summary: "No GPU was available, so this page measures arithmetic intensity on a CPU and verifies the compatibility rules by reading them: the promise is one line and its exceptions are five."
description: "No GPU was available, so this page measures arithmetic intensity on a CPU and verifies the compatibility rules by reading them: the promise is one line and its exceptions are five."
diataxis: explanation
audience: developer
concept: gpu-computing
tags: [dom, context]
---

# GPU computing and CUDA

*No GPU was available, so this page measures arithmetic intensity on a CPU and verifies the compatibility rules by reading them: the promise is one line and its exceptions are five.*

`context` · difficulty 2 · 4h

> Documenting software that runs on GPUs, well enough to follow the engineers who build it.

!!! warning "No GPU was available"
    This machine has no NVIDIA device, so nothing on this page was run on a GPU. The measurement in step 1 is a CPU analog of a GPU lesson and is labeled as such; the compatibility material in step 3 was verified by opening NVIDIA's own documentation. Where this page reasons rather than demonstrates, it says so.

## What it is

Running computation on a processor with thousands of simple cores instead of a
few complex ones. The programming model is a grid of threads executing the same
instruction over different data, which suits dense regular arithmetic and
suits nothing else.

For a documentation role the useful framing is not the hardware. It is that GPU
performance is governed by **data movement rather than arithmetic**, and that
the toolchain's compatibility rules are the largest source of reader pain.

## Overview

A graphics processing unit was built to shade millions of pixels, each with the
same small program, every frame. That turns out to be the shape of a great deal
of other work: matrix arithmetic, physics, image processing and, above all,
neural networks. GPU computing is the practice of running that kind of work on a
GPU, and CUDA is NVIDIA's platform for doing it. For a documentation person at a
company in graphics, simulation, robotics or AI infrastructure, it is the layer
that most other products assume.

**The core idea is throughput over latency.** A CPU has a few powerful cores
designed to finish one task quickly. A GPU has thousands of simpler cores
designed to finish many identical tasks at once. CUDA exposes that as a grid of
threads, grouped into blocks, all running the same function, called a kernel,
over different data. Work that is regular, dense and independent fits that model
well. Work with branches, irregular memory access or long chains of dependent
steps fits it badly, and runs no faster or slower.

**Where it came from explains its vocabulary.** Before CUDA, researchers did
general computation on GPUs by disguising it as graphics, writing their
arithmetic as pixel shaders. CUDA gave them a C-like language and a runtime
instead. Its terms, such as warps, shared memory and compute capability,
describe NVIDIA hardware directly. Alternatives exist: AMD's ROCm and HIP,
Intel's oneAPI and SYCL, the vendor-neutral OpenCL, and the compute shaders in
graphics APIs such as Vulkan. Most deep learning software still targets CUDA
first, which is why a reader's problem is usually a CUDA problem.

**Performance is governed by data movement, not arithmetic.** The roofline
model, published by Williams, Waterman and Patterson, frames this simply. Every
kernel has an arithmetic intensity, the work it does per byte it moves. Below
the device's ratio of compute to bandwidth, the kernel is limited by memory;
above it, by compute. The golden path below measures that ratio on a CPU,
because the lesson transfers even though the numbers do not. Data must also
cross from host memory to device memory and back, and for small jobs that
transfer can cost more than the work.

**The toolchain is a stack of separately versioned parts.** A CUDA program is
compiled by `nvcc` for one or more compute capabilities, either to machine code
for a specific architecture or to PTX, an intermediate form the driver compiles
at load time. It links against the CUDA runtime and often against libraries such
as cuBLAS and cuDNN. It then runs on whatever driver the reader has installed.
Each of those has a version, and the rules between them, set out in NVIDIA's
compatibility documentation, are where most reader failures start. The wider
chain above the driver is covered in [reading an AI software
stack](ai-stack.md).

**What limits GPU computing is mostly honest arithmetic.** Not every workload
has enough parallelism or enough arithmetic per byte to benefit. Kernel launches
have overhead, so tiny jobs lose. Timing is easy to get wrong, because launches
return before the work finishes. Frameworks may fall back to the CPU when they
cannot see a device, and say nothing. Each of these is a documentable fact, and
each one saves a reader a day.

**For documentation work, the GPU is a context you write inside.** You will
rarely document a kernel. You will document products that need a particular GPU,
driver and toolkit: [inference servers](inference-serving.md), simulators,
[real-time renderers](realtime-systems.md) and [robotics
stacks](robotics-sim.md). The questions readers bring are whether a feature will
be faster, what hardware they need, and why the sample will not load. Answering
them well needs the vocabulary on this page, the ratio in step 2, and the habit
of stating hardware and version requirements as numbers. A writer who can do
that can follow the engineers, ask the right review questions and write
requirements a reader can check before installing anything.

## How this applies to your role

Documentation in graphics, simulation, [robotics](robotics-sim.md) and [real-time systems](realtime-systems.md) all sits
on CUDA. The work is writing for people whose code already works and is
slower than they expected, or does not build at all.

Both of those have documentable causes, and neither is about kernel
programming. The first is arithmetic intensity, which is arithmetic a reader
can do before porting anything. The second is a version matrix.

## The golden path

Measure why moving work to a faster processor often changes nothing. About
twenty minutes.

**Step 1: arithmetic intensity, measured on the processor that is here**

Four operations on 2048×2048 float32 arrays, timed with their bytes moved and
their floating-point operations counted:

```python
ops = [("copy  A -> C", lambda: np.copyto(C, A),        2*N*N*4,  0),
       ("add   A + B",  lambda: np.add(A, B, out=C),    3*N*N*4,  N*N),
       ("2A + B",       lambda: np.add(2*A, B, out=C),  4*N*N*4,  2*N*N),
       ("matmul A @ B", lambda: np.matmul(A, B, out=C), 3*N*N*4,  2*N**3)]
```

```
operation                     ms       GB/s      GFLOP/s flops/byte
copy        A -> C          2.06       16.3          0.0       0.00
add         A + B           4.64       10.9          0.9       0.08
scale+add   2A + B          7.48        9.0          1.1       0.12
matmul      A @ B         139.40        0.4        123.2     341.33
```

The three elementwise operations all land near 9 to 16 GB/s and achieve about
one GFLOP/s. The matmul achieves **123 GFLOP/s, over a hundred times more
compute**, on the same arrays, on the same chip, in the same library.

The reason is the last column. Matmul does 341 flops for each byte it
moves; `add` does one flop for every twelve. The elementwise operations are not
compute-limited at all, they are waiting for memory, and a processor with more
arithmetic units would not help them.

**That is the GPU lesson, and it is why this CPU measurement is worth
publishing.** A kernel at 0.08 flops per byte moved to a device with ten times
the compute and three times the bandwidth gets roughly three times faster, not
ten, and then the transfer across PCIe is subtracted from even that. The
question "will the GPU help" is answerable with a division before anybody
writes a kernel.

The honest limits of the analog: a GPU's bandwidth, its memory hierarchy,
coalescing rules, occupancy and warp divergence are all absent here. The ratio
argument transfers; none of the numbers do.

**Step 2: the arithmetic a page should hand the reader**

```
arithmetic intensity = flops performed / bytes moved
if  intensity  <  device_flops / device_bandwidth   ->  memory bound
```

A page that states the device's ratio and shows the reader how to compute
theirs has answered the most common pre-port question in this domain. Most
documentation instead explains how to launch a kernel.

**Step 3: the compatibility rules, verified by reading them**

The second thing readers arrive with is a build or load failure, and the rules
are genuinely intricate. From NVIDIA's own compatibility documentation, opened
and read rather than recalled:

Minor version compatibility means an application built with a toolkit in a
major release family runs on any driver meeting a minimum version, 580 or newer
for CUDA 13.x, 525 for 12.x, 450 for 11.x. The page then states five
qualifications:

```
1  feature set is limited; newer-driver features fail with
   cudaErrorCallRequiresNewerDriver
2  code compiled to PTX does not work on older drivers
3  a target architecture must be passed to nvcc, such as -arch=sm_xx
4  without the minimum driver installed, calls return an initialisation error
5  libraries have interdependencies: each cuDNN version requires a
   particular cuBLAS
```

**The promise is one sentence and its exceptions are five.** The structural
observation is the transferable one: any summary of this short enough for a
reader to remember is wrong, so a compatibility page cannot be simplified into
a sentence, and the instinct to try is the thing to resist. What works instead
is a table with the carve-outs as rows and a symptom column, because readers
arrive with a symptom.

*(Verified by opening
[NVIDIA's minor version compatibility page](https://docs.nvidia.com/deploy/cuda-compatibility/minor-version-compatibility.html).
The driver versions, the error constant and all five carve-outs are quoted from
that page. I have not run CUDA on any machine in this project.)*

**What you built.** A measured demonstration that performance follows data
movement rather than arithmetic, the division a reader should do before porting
anything, and a verified account of why the compatibility story cannot be
compressed.

## Reference

### The model, in the terms readers will meet

| Term | Means | Why documentation mentions it |
|---|---|---|
| Kernel | A function run by many threads | The unit of GPU work |
| Thread, block, grid | The launch hierarchy | Launch configuration questions |
| Warp | 32 threads executing together | Divergence costs |
| Occupancy | Active warps against the maximum | The usual tuning knob |
| Coalescing | Neighboring threads reading neighboring memory | The usual performance bug |
| Shared memory | Fast memory local to a block | The usual optimization |
| Host and device | CPU and GPU, with separate memory | The usual correctness bug |
| Stream | A queue of asynchronous work | Overlapping transfer and compute |
| Compute capability | A device's feature level, such as `sm_90` | Build flags and support matrices |

### Why ported code is often not faster

| Cause | Check |
|---|---|
| The kernel is memory bound | Arithmetic intensity, step 1 |
| Transfers dominate | Time the copy separately from the kernel |
| The work is too small | Launch overhead exceeds the work |
| Uncoalesced access | A profiler, or the access pattern |
| Warp divergence | Branches depending on thread index |
| Synchronization each step | Measure with the synchronize removed |
| Timing without synchronizing | The launch is asynchronous; the timer lies |

The last row produces reports of impossibly fast kernels and belongs in any
getting-started page, because a reader who measures wrongly will optimize
wrongly for a week.

### The version matrix a reader needs

| Axis | Example | Symptom when wrong |
|---|---|---|
| Driver version | 580, 525, 450 | Initialisation error |
| Toolkit version | CUDA 13.1 | Build failure |
| Compute capability | `sm_90` | No kernel image for device |
| PTX against cubin | `-arch` flags | Fails on older drivers |
| Library pairings | cuDNN with cuBLAS | Load-time symbol errors |
| Framework build | A wheel pinned to a CUDA minor | Silent CPU fallback |

The last row is the quiet one: a framework that cannot see the GPU often falls
back to CPU and reports success, so the reader's job runs correctly and
twenty times slower with no error anywhere.

### What a GPU page should contain, and usually does not

| Should | Usually has |
|---|---|
| The arithmetic for "will this help" | How to launch a kernel |
| A support matrix with symptoms | A prose paragraph on compatibility |
| How to time correctly, with synchronization | Timings with no caveat |
| The transfer cost, separately | Kernel time only |
| A detection snippet for silent CPU fallback | An assumption it worked |
| The minimum driver, stated numerically | "A recent driver" |

## Building it for real

The golden path measures one idea on one CPU and reads one compatibility page.
Documenting GPU software for real means hardware you may not have, several
architectures, drivers readers do not control, and performance claims that
marketing would like to round up. These are the questions to answer.

**Hardware requirements: how should a page state them?** As numbers a reader can
check: the minimum compute capability, the minimum driver version, the minimum
GPU memory and the supported operating systems. "A recent NVIDIA GPU" is not a
requirement. Put the same block at the top of every installation page and
generate it from one source, so it cannot disagree with itself.

**Test hardware: what do you do without a GPU?** Do not document GPU behavior
you have not seen run. Arrange access to the real targets for release testing,
through a shared lab machine or cloud instances, and keep a CPU path for daily
checks of everything else. Label any content you could not run on the target, as
this page does.

**Compatibility matrix: how is it maintained?** Generate it from the CI jobs
that tested each driver, toolkit and architecture combination, and key each
failure row to the symptom a reader sees. Link to NVIDIA's compatibility
documentation for the driver rules rather than restating them, because they
change. [Reading an AI software stack](ai-stack.md) covers the layers above.

**Performance claims: what must accompany a benchmark?** The GPU model, driver,
toolkit and library versions, precision, batch or problem size, and whether
timing synchronized and included transfers. Publish the script that produced the
number. Any speedup claim names its baseline, and a claim you cannot reproduce
from the page does not go on the page.

**Silent CPU fallback: how do samples guard against it?** Every sample that
needs a GPU checks for one at startup, prints which device it found, and exits
with a clear error if there is none. A sample that quietly runs on the CPU
produces correct output and a misleading experience, and the reader never learns
why it was slow.

**Multiple vendors: should you document ROCm or oneAPI alongside CUDA?** Only
for platforms the product actually tests and supports. Where you do, give each
platform its own requirements and its own tested matrix, and say plainly which
features are missing on which platform. One page with "or equivalent" scattered
through it helps no one.

**Driver and toolkit releases: who watches them?** Assign an owner for upstream
release notes, and run the samples against each new driver and toolkit release
before readers install it. A new release is when the support queue fills, so the
troubleshooting entry should already exist. Wire the runs into [documentation
CI](documentation-ci.md).

**Review: who checks GPU content?** An engineer who works on the kernels or the
build reviews every performance statement and every requirement. The writer owns
clarity and completeness; the engineer owns whether it is true. See [working
with engineers](working-with-engineers.md).

## Explaining it to your team

**Lead with the honest boundary, because it is better than bluffing.** "I have
not shipped CUDA. What I can do is the reasoning a documentation role needs:
GPU performance follows data movement rather than arithmetic, and the
compatibility rules are the main source of reader pain. I measured the first
part on a CPU, which is where the lesson is visible without a device."

**Then the measurement.** On the same arrays with the same library, elementwise
operations hit about one GFLOP/s and a matmul hit 123, a hundredfold
difference, because matmul does 341 flops per byte moved and `add` does one per
twelve bytes. So the elementwise work is not compute-limited, it is waiting for memory,
and moving it to a device with more arithmetic units does nearly nothing. "Will
the GPU help" is a division a reader can do before porting anything, and most
documentation teaches kernel launches instead.

**The compatibility point, with the source named.** NVIDIA's minor version
compatibility page promises that applications in a major family run on any
driver above a minimum, 580 for 13.x, 525 for 12.x, 450 for 11.x, and then
carves out five exceptions: feature set, PTX, the `-arch` requirement, the
minimum driver actually being present, and library interdependencies. One line
of promise, five of exceptions. No summary short enough to remember is correct,
so the page has to be a table keyed by symptom, since symptoms are what readers
arrive with.

**The thing I would add to any getting-started page.** Kernel launches are
asynchronous, so a reader who times without synchronizing measures the launch
rather than the work and reports an impossibly fast kernel. And a framework
that cannot see the device often falls back to CPU and reports success, so the
job runs correctly and twenty times slower with nothing in the logs. Both are
cheap to document and both cost readers days.

**What I would not claim.** No kernel I have written, no profiler I have run,
no occupancy I have tuned. For a documentation role at `context` depth that is
the right boundary, and I would want an engineer's review on anything past the
arithmetic.

## Putting it into practice

**The work product.** An arithmetic-intensity table for the operations your readers
actually run, and a symptom-keyed compatibility matrix.

**Three things to do, in order:**

1. Run step 1 on any machine. Predict the ratio between the elementwise GFLOP/s
   and the matmul's before you look; a hundredfold gap surprises most people.
2. Compute arithmetic intensity for one kernel your team is thinking of
   porting, and compare it with the device's flops-per-byte. That division has
   canceled porting projects.
3. Find a timing claim in GPU documentation you rely on and check whether it
   synchronized. If the page does not say, assume it did not.

**How to tell it is working.** The intensity measurement ran
here on CPU with numpy and is reproducible, and the compatibility figures were
verified by opening NVIDIA's documentation, which is cited as reading. No GPU,
no CUDA, no kernel, no profiler: the [demonstrated](../demonstrated.md) page
records this concept as a partial demonstration, `drills/arithmetic_intensity.py`,
with the ratio argument transferring to a GPU and none of the numbers, and
`context` tier is the claim being made.

## Further reading

Each source was opened and checked on 30 November 2026.

- [CUDA C++ Best Practices
  Guide](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/), NVIDIA,
  version 13.5, undated. NVIDIA's guide to making CUDA code fast, organized
  around its assess, parallelize, optimize, deploy cycle. Read the performance
  metrics section for how to time kernels correctly and the memory section for
  host and device transfers.
- [Roofline: An Insightful Visual Performance Model for Floating-Point Programs
  and Multicore
  Architectures](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2008/EECS-2008-134.html),
  Samuel Williams, Andrew Waterman and David Patterson, UC Berkeley, 2008. The
  original statement of the model behind step 1. Read it to see why arithmetic
  intensity decides whether faster hardware helps.
- [CUDA Compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/),
  NVIDIA, last updated November 2026. The full guide to minor version and
  forward compatibility between toolkits and drivers, of which step 3 reads one
  part. Read it before writing any requirements or support page.

## Related

- [Reading an AI software stack](ai-stack.md), the layers above the driver
- [Inference serving and microservices](inference-serving.md), the usual workload
- [Real-time and graphics systems](realtime-systems.md), where frame budgets come from
- [Reproducible environments](reproducible-environments.md), how a version matrix gets pinned

## Sources

- [Minor Version Compatibility, NVIDIA CUDA Compatibility documentation](https://docs.nvidia.com/deploy/cuda-compatibility/minor-version-compatibility.html), opened and read for the driver versions, the `cudaErrorCallRequiresNewerDriver` constant and all five carve-outs.
