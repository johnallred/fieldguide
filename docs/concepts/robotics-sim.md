---
title: Robotics simulation, Isaac Sim and ROS
summary: "Two frames, both required, that disagree on purpose: one drifts without bound and never jumps, the other stays accurate and jumps, and differentiating the wrong one invents 1.2 m/s of velocity."
description: "Two frames, both required, that disagree on purpose: one drifts without bound and never jumps, the other stays accurate and jumps, and differentiating the wrong one invents 1.2 m/s of velocity."
diataxis: explanation
audience: developer
concept: robotics-sim
tags: [dom, context]
---

# Robotics simulation, Isaac Sim and ROS

*Two frames, both required, that disagree on purpose: one drifts without bound and never jumps, the other stays accurate and jumps, and differentiating the wrong one invents 1.2 m/s of velocity.*

`context` · difficulty 2 · 4h

> Documenting robotics simulation with Isaac Sim and ROS.

!!! warning "No simulator was run"
    No ROS, no Isaac Sim and no robot were available here. The measurement in step 2 is a simulation of the frame properties that ROS specifies, written to demonstrate why the specification says what it does; the specification itself in step 1 was verified by opening it. Nothing on this page is experience of operating a robot.

**Prerequisites:** [OpenUSD and Omniverse](usd-omniverse.md)

## What it is

Running a robot's software against a simulated body and world instead of
hardware. Isaac Sim is NVIDIA's simulator, built on Omniverse and therefore on
[USD](usd-omniverse.md); ROS is the middleware most robot software is written
against, and the two meet through a bridge.

For a documentation role the domain's defining difficulty is not physics. It is
that a robot's software maintains **several descriptions of where it is**, those
descriptions disagree, and the disagreement is deliberate.

## Overview

A robot is expensive, slow to test on, and capable of damaging itself and its
surroundings. Simulation lets its software run against a virtual body and world
first: thousands of runs, in parallel, with no hardware at risk and every
variable under control. For a documentation person at a robotics or simulation
company, the domain has two halves that meet in the middle. One is the
simulator, which models physics, sensors and scenes. The other is the robot
software, most often written against ROS, which does not care whether its sensor
data comes from a camera or from a renderer.

**ROS is the plumbing most robot software is built on.** Despite the name, the
Robot Operating System is middleware, not an operating system. Programs run as
nodes that exchange messages over named topics, call services and run longer
actions. Shared conventions sit on top of that plumbing, such as message types
for sensor data and the coordinate frame rules in REP 105 that the golden path
examines. ROS 2 was a ground-up redesign of the original, aimed at the
production-grade needs the original lacked, and its maintainers have described
the design and how it is used in deployed robots.

**The simulator supplies everything the robot would sense.** NVIDIA's Isaac Sim,
built on Omniverse and therefore on [OpenUSD](usd-omniverse.md), imports robot
descriptions from formats such as URDF, MJCF and USD, simulates their physics,
renders camera and lidar data, and connects to ROS 2 so the same robot stack can
run against simulation or hardware. Gazebo and MuJoCo are common alternatives,
with different tradeoffs in physics fidelity, rendering quality, speed and
hardware needs. Isaac Sim's rendering and sensor simulation depend on high-end
NVIDIA GPUs, which shapes who can run its samples.

**Simulation is now also a data source.** Beyond testing, simulators generate
synthetic training data for perception models and train control policies through
reinforcement learning, often far faster than real time and across many copies
at once. That connects robotics to the [AI stack](ai-stack.md) and to [GPU
computing](gpu-computing.md), and it is why simulator documentation increasingly
covers data generation and training workflows alongside robot testing.

**The central limit is the sim-to-real gap.** No simulator models friction,
contact, sensor noise, latency and actuator response exactly, so a behavior that
works in simulation can fail on hardware. Domain randomization, proposed by
Tobin and colleagues, varies textures, lighting and physics parameters during
training so a model does not overfit to one simulated world. It narrows the gap
without closing it, and a simulator can also hide problems, such as localization
jumps, by making them too perfect.

**Timing is the second limit.** A simulator runs on simulation time, which can
be faster or slower than real time, paused or stepped. Robot software that reads
the system clock behaves differently under simulation than on a robot, and
control loops tuned in simulation may meet different deadlines on real hardware,
as described in [real-time systems](realtime-systems.md). Both are frequent
causes of a sample that works for its author and not for the reader.

**This matters to documentation because readers act on what the docs say the
robot will do.** Most of a robotics reader's mistakes come from models rather
than APIs: which frame a position is in, which clock a sample reads, what the
simulator does not model. A page that states those explicitly, marks which
claims were verified on hardware and which only in simulation, and gives exact
requirements for the simulator's hardware and software prevents failures that
otherwise show up late and look like hardware faults. The writer's job is to
make the assumptions visible.

## How this applies to your role

This matters because the concept that costs readers the most is a choice between two things
that both look correct.

Robotics sits with graphics, simulation and [real-time systems](realtime-systems.md), and documentation
in all four has to explain a model before it can explain an API.
In robotics, the model is the transform tree, and the specific thing that bites
is which frame to read a position from. Getting it wrong produces software that
works in a demo and misbehaves on a robot, which is the most expensive class of
documentation failure in this domain because the feedback arrives late and
looks like a hardware fault.

## The golden path

Read what ROS actually specifies about coordinate frames, then demonstrate why
it specifies it. About twenty-five minutes.

**Step 1: the specification, opened and read**

ROS standardizes this in REP 105, which names four frames and a strict
single-parent tree:

```
earth  ->  map  ->  odom  ->  base_link
```

Each frame has exactly one parent, so attaching `base_link` to both `map` and
`odom` is forbidden. The two interesting frames carry opposite guarantees:

```
odom   the pose of a robot in the odom frame is guaranteed to be continuous,
       and can drift over time, without any bounds

map    the map frame is not continuous; its pose can change in discrete
       jumps at any time
```

And each transform has an owner: an odometry source publishes
`odom` → `base_link`; the localization component publishes `map` → `odom`,
deliberately **not** `map` → `base_link`, by taking the odometry transform and
correcting it; `earth` → `map` is static.

*(Verified by opening
[REP 105](https://reps.openrobotics.org/rep-0105/). The frame names, the tree
ordering, the continuity language and the ownership of each transform are from
that document.)*

Two frames, both required, with contradictory properties. That is the model a
page has to land before any API appears.

**Step 2: why those properties are the way round they are**

Simulate twenty meters of travel with two percent wheel slip and a
localization fix every twenty-five steps:

```python
odom += V * DT * (1 + rng.normal(0, 0.02))       # integrates slip, smoothly
if fix_arrives:
    map_est = truth + rng.normal(0, 0.03)        # snaps to the fix
else:
    map_est += V * DT * (1 + rng.normal(0, 0.02))
```

```
                                 odom frame    map frame
error at the end                   -0.045 m     -0.024 m
worst error                         0.050 m      0.070 m
largest single-step change         0.0065 m     0.1203 m
```

The last row is the whole point. The `odom` frame's error never changes by more
than 6.5 mm in a step; the `map` frame's jumps by 120 mm the instant a fix
lands.

Now consider a controller that estimates velocity by differentiating position,
which is an ordinary thing to do:

```
a controller differentiating the map frame sees 1.2 m/s of phantom velocity
```

On a robot traveling at 1.0 m/s, reading the globally-accurate frame produces
a **120 percent velocity error** at every localization update, out of nowhere,
with every component behaving correctly. Read `odom` instead and the velocity is
smooth and the position slowly wrong, which for a controller is the right
trade.

So the rule a page should state plainly: **differentiate `odom`, navigate in
`map`, and never mix them in one calculation.** The specification implies it;
saying it outright is the documentation contribution.

**Step 3: what this says about writing for the domain**

The transform tree is a prerequisite, not a reference topic. A reader who has
not understood that two frames disagree on purpose cannot use any of the API
correctly, and will write code that passes in simulation, where slip can be
zero and fixes can be perfect.

That is the sim-to-real gap in its documentable form: a simulator can be
configured so that the distinction this page is about does not appear, which
means a tutorial that only runs in simulation can teach the wrong model
without ever failing.

**What you built.** A verified reading of the frame specification, a
demonstration of why its two guarantees are opposite, and a one-line rule with
a measured consequence behind it.

## Reference

### The frames, and who owns each transform

| Transform | Published by | Continuous | Drifts |
|---|---|---|---|
| `earth` → `map` | Static, or localization | n/a | No |
| `map` → `odom` | Localization | No, jumps | No |
| `odom` → `base_link` | Odometry source | Yes | Yes, unbounded |

Reading a pose in `map` composes a jumping transform with a smooth one, which
is why the result jumps. Reading in `odom` omits the correction, which is why
it drifts.

### Choosing a frame

| For | Use | Because |
|---|---|---|
| Velocity, by differentiation | `odom` | Continuity; see step 2 |
| Local obstacle avoidance | `odom` | Short horizon, needs smoothness |
| Navigation to a goal | `map` | Global accuracy |
| Logging a trajectory | Both, labeled | They answer different questions |
| Anything spanning a localization update | `odom`, then transform once | Mixing invents motion |

### Terms worth recognizing

| Term | Means |
|---|---|
| TF, tf2 | The transform library and its tree |
| Odometry | Pose estimated by integrating motion |
| SLAM | Building a map while localizing in it |
| URDF, SDF | Robot description formats; USD in Isaac Sim |
| Joint state | Positions and velocities of the articulated parts |
| Twist | A linear and angular velocity command |
| Node, topic, service, action | The ROS communication primitives |
| Sim-to-real gap | Behavior that holds in simulation and not on hardware |
| Domain randomisation | Varying simulation parameters to close that gap |

### Where the sim-to-real gap comes from

| Source | How a simulator usually differs |
|---|---|
| Sensor noise | Absent or Gaussian, rather than structured |
| Contact and friction | Approximated; the hardest part of physics |
| Latency | Zero, or constant, rather than variable |
| Timing | Simulation time, which can pause |
| Actuator dynamics | Instantaneous, rather than ramped |
| Localization quality | Can be made perfect, hiding the step 2 problem |

The bottom row is the one that interacts with documentation: a tutorial written
and tested entirely in simulation can be correct, reproducible, CI-verified and
still teach a model that fails on a robot.

### Simulation time against wall-clock time

A simulator can run faster or slower than real time and can be stepped or
paused. Code that reads the system clock instead of the simulation clock
behaves differently under simulation, and this is a documentation obligation
rather than a footnote: any sample that times anything has to say which clock
it uses.

### What a page in this domain owes the reader

| Owes | Rather than |
|---|---|
| The frame model, before any API | A tf2 API reference |
| Which frame to use for which question | "Use tf2 to transform" |
| An explicit statement that frames disagree | Leaving it implied |
| Which clock a sample reads | Assuming wall-clock |
| What the simulator does not model | Implying parity with hardware |
| A hardware-verified claim marked as such | Mixing simulated and real results |

## Building it for real

The golden path simulates the properties of two frames in a short script and
reads one specification. Documenting a real robotics simulation product means
GPU and driver requirements, ROS distributions, simulator versions, samples that
need hardware, and readers who will run your instructions on a physical robot.
These are the questions to answer.

**Compatibility: which versions does each sample support?** Publish one matrix
per simulator release listing the supported ROS 2 distributions, operating
systems, GPU driver versions and Python versions, generated from the CI jobs
that ran them. Each sample states the exact combination it was tested on.
NVIDIA's own requirements page names the driver versions it was tested with,
which is the right model to follow.

**Hardware requirements: how should they be stated?** As checkable numbers: GPU
model or class, VRAM, driver version, CPU, memory, disk and operating system,
with what each tier is good for. Say what is excluded, as Isaac Sim's
requirements do for GPUs without RT cores. A reader should know before
installing whether their machine can run the sample.

**Simulated against verified on hardware: how do you mark the difference?**
Label every claim about robot behavior with where it was verified: in
simulation, on a named robot, or both. Never present a simulated result as a
hardware result. Readers building physical systems need to know which statements
have met reality.

**Safety: what must content about moving robots include?** Any procedure that
leads to running code on a physical robot includes a safety note: a clear area,
an emergency stop within reach, reduced speed limits for first runs, and what
the robot does if communication drops. The robot's own safety documentation
takes precedence, and the page links to it. Safety wording is reviewed by the
engineer who owns that behavior.

**Reproducing samples: what does a sample need to run anywhere?** A pinned
container or environment with the simulator version, ROS distribution and every
package, a fixed random seed where possible, a stated clock source, and a check
at the end that prints whether the expected outcome occurred. [Reproducible
environments](reproducible-environments.md) and [code-sample
validation](code-sample-validation.md) apply directly.

**Simulator assets: who owns robot models and scenes?** Version robot
descriptions and scenes with the samples that use them, in the same repository
or a pinned asset store, and record their source and license. A sample that
loads an asset from a moving URL breaks without any change to the sample.

**Performance claims: how do you state simulation speed?** As a real-time factor
or steps per second, on named hardware, for a named scene, sensor set and
physics settings. Synthetic data throughput needs the same detail. A speed
figure without the scene and hardware is not comparable with anything.

**ROS distributions: what happens when a distribution reaches end of life?**
Keep the old distribution's docs under [versioning](versioning.md) with a
visible end-of-life notice, move samples to the newer one in a planned release,
and say in the [release notes](release-notes.md) which samples changed and why.

## Explaining it to your team

**Lead with the boundary and then the model.** "I have not operated a robot.
What I can do is the documentation reasoning, and in robotics that starts with
the transform tree, because a robot maintains several descriptions of where it
is and they disagree on purpose."

**Then the specification, precisely.** ROS's REP 105 defines a single-parent
tree, `earth` to `map` to `odom` to `base_link`, and gives two of those frames
opposite guarantees: `odom` is guaranteed continuous and drifts without bound,
`map` is explicitly not continuous and can jump at any time. Localization
publishes `map` → `odom` rather than `map` → `base_link`, specifically so the
correction is applied in one place.

**Then why that matters, with the number.** I simulated twenty meters with two
percent slip and periodic fixes. The `odom` frame's error never moved more than
6.5 mm in a step; the `map` frame's jumped 120 mm when a fix landed. A
controller differentiating position to get velocity sees 1.2 m/s of phantom
velocity on a robot doing 1.0, so a 120 percent error, with every component
behaving correctly. The rule is to differentiate `odom`, navigate in `map`, and
never mix them in one calculation, and that sentence is what most API
documentation leaves the reader to infer.

**The documentation point I would raise in a planning meeting.** A simulator can
be configured with perfect localization, which makes the distinction above
invisible. So a tutorial that is correct, reproducible and verified in CI can
teach a model that fails on hardware, and nothing in the pipeline notices. That
is the sim-to-real gap as a documentation problem rather than a physics one, and
the mitigation is editorial: mark which claims were verified on hardware.

**What I would not claim.** No ROS, no Isaac Sim, no robot. The frame reasoning
and the simulated demonstration are mine; the operating experience is not, and
`context` tier is the accurate label.

## Putting it into practice

**The work product.** A short simulation showing the two frames' properties, and a
page stating which frame answers which question.

**Three things to do, in order:**

1. Run step 2 and predict which frame has the larger single-step change before
   you look. People reliably guess the drifting one.
2. Take any robotics tutorial you have and check whether it says which frame
   its poses are in. Most say "the pose" and mean one of two incompatible
   things.
3. Check whether a sample that times anything reads the simulation clock or the
   system clock. Under a simulator that can pause, the difference is not subtle.

**How to tell it is working.** REP 105's frame names,
ordering, continuity guarantees and transform ownership were verified by opening
the specification, and the drift-against-jump measurement is a short script that
ran here. What is absent is the entire stack: no ROS installation, no Isaac Sim,
no USD robot description driven through a simulator, and no hardware. The
[demonstrated](../demonstrated.md) page records this concept as a partial
demonstration, `drills/frames.py`, for exactly that reason.

## Further reading

Each source was opened and checked on 30 November 2026.

- [What Is Isaac
  Sim?](https://docs.isaacsim.omniverse.nvidia.com/latest/index.html), NVIDIA,
  last updated October 2026. The simulator's own overview: importing robots from
  URDF, MJCF and USD, physics and sensor simulation, synthetic data and ROS 2
  integration. Start here to learn the product's vocabulary.
- [Isaac Sim
  Requirements](https://docs.isaacsim.omniverse.nvidia.com/latest/installation/requirements.html),
  NVIDIA, last updated October 2026. Minimum and recommended GPUs, VRAM,
  operating systems and tested driver versions. A good example of requirements
  stated as checkable numbers, with exclusions named.
- [Robot Operating System 2: Design, Architecture, and Uses In The
  Wild](https://arxiv.org/abs/2211.07752), Steve Macenski, Tully Foote, Brian
  Gerkey, Chris Lalancette and William Woodall, 2022. A review by ROS 2's
  maintainers of why it was redesigned and how it is used in deployed robots.
  Read it for the architecture behind nodes, topics and the communication layer.
- [Domain Randomization for Transferring Deep Neural Networks from Simulation to
  the Real World](https://arxiv.org/abs/1703.06907), Josh Tobin et al., 2017.
  The paper that introduced domain randomization as a way across the sim-to-real
  gap. Read it to understand what synthetic data generation in simulators is
  trying to achieve.

## Related

- [OpenUSD and Omniverse](usd-omniverse.md), the scene description Isaac Sim is built on
- [Real-time and graphics systems](realtime-systems.md), the deadline half of the same domain
- [GPU computing and CUDA](gpu-computing.md), what the simulator runs on
- [Code-sample validation](code-sample-validation.md), why a CI-green tutorial can still teach the wrong model

## Sources

- [REP 105, Coordinate Frames for Mobile Platforms](https://reps.openrobotics.org/rep-0105/), opened and read for the frame names, the single-parent tree, the continuity guarantees and the ownership of each transform.
