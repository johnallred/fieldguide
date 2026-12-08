---
title: OpenUSD and Omniverse
summary: "USD's whole model is a resolution order, and the surprising part is that the first sublayer wins, not the last."
description: "USD's whole model is a resolution order, and the surprising part is that the first sublayer wins, not the last."
diataxis: explanation
audience: developer
concept: usd-omniverse
tags: [dom, context]
---

# OpenUSD and Omniverse

*USD's whole model is a resolution order, and the surprising part is that the first sublayer wins, not the last.*

`context` · difficulty 2 · 4h

> Documenting tools built on OpenUSD and Omniverse.

**Leads to:** [Robotics simulation, Isaac Sim and ROS](robotics-sim.md)

## What it is

OpenUSD is a scene description format and, more importantly, a **composition
engine**: several files each state opinions about the same objects, and USD
resolves them into one scene at read time. Omniverse is NVIDIA's platform built
on it, where the composition happens live across applications.
For documentation, the composition model is the part that needs an [explanation page](explanation-docs.md) in the [Diátaxis](diataxis.md) sense; the reference alone leaves readers stuck.

The format is the easy half. Everything that confuses people, and everything a
documentation role has to explain, is the resolution: when two files disagree,
which one wins.

`context` tier means the goal is to follow a conversation and know what you do
not know, not to ship scene code.

## Overview

A film shot, a factory model or a robot's test world is not one file. It is
hundreds or thousands of assets made by different people in different tools:
geometry from one application, materials from another, animation, lighting,
layout and per-shot fixes from others. The hard problem is not storing those
pieces but combining them, so that each team can change its own part without
overwriting anyone else's. OpenUSD, Universal Scene Description, was built for
exactly that problem, and Omniverse is NVIDIA's platform built on top of it.

**USD came out of production, not a standards committee.** Pixar developed it as
the core of its own 3D pipeline, where every authoring and rendering application
reads and writes it, and released it as open source. Its documentation describes
the goal as assembling many assets into sets, scenes and shots, and editing them
non-destructively as overrides. Since then it has spread from film into games,
architecture, manufacturing and simulation. The Alliance for OpenUSD, founded by
Pixar, Adobe, Apple, Autodesk and NVIDIA and affiliated with the Linux
Foundation, now works on standardizing it.

**The central idea is composition.** A USD scene, called a stage, is built from
layers. Each layer states opinions about prims, the objects in the scene
hierarchy, and their attributes. Composition arcs such as sublayers, references,
payloads, inherits, variant sets and specializes say how layers and assets are
brought together. When opinions disagree, USD resolves them in a fixed strength
order and the strongest wins. The original files are never changed. That is what
lets a studio override a vendor's asset, or a simulation team adjust a robot
model, while the source keeps receiving updates.

**This is also where readers get lost.** The format itself is simple to read,
especially in its text form. The resolution rules are not guessable, and some
run opposite to the layering systems developers already know, as the golden path
below demonstrates with sublayer order. Most support questions about USD are
therefore resolution questions: why an override is ignored, why a value changed
when a file was added, why a scene differs between two machines.

**Omniverse adds applications and live collaboration on top.** Omniverse Kit is
NVIDIA's framework for building applications and extensions over USD, with its
own renderer, scripting and user interface layers. Connectors keep other tools
in sync with an Omniverse scene. [Isaac Sim](robotics-sim.md) is one application
built on Kit, which is why robotics documentation at NVIDIA inherits USD's
vocabulary. The boundary matters: a reader's problem may belong to OpenUSD,
which has its own open documentation, or to the NVIDIA platform, which has its
own versions and requirements.

**USD is usually compared with interchange formats that move data but do not
compose it.** FBX and OBJ carry geometry and some animation from one tool to
another. glTF is a compact format for delivering finished assets to viewers and
the web. None of them has USD's model of layered, non-destructive overrides,
which is why USD is chosen for pipelines and simulation, and the others remain
common for transfer and delivery. Many tools import and export several of them.

**What limits USD is the cost of its power.** Composition is expressive enough
that a large scene's behavior can only be understood with tools that show where
each value came from. Loading heavy assets needs deliberate use of payloads.
Schemas and versions differ between applications, so a file that works in one
tool can lose information in another. And the vendor platforms around USD move
faster than the core, with their own hardware needs, such as the
[GPU](gpu-computing.md) requirements of RTX rendering.

**For documentation, the opportunity is to explain the model before the API.**
Accurate reference material for each arc already exists. What readers lack is
the resolution order stated plainly, the counter-intuitive cases demonstrated,
and the debugging calls that show where a value came from. A writer who can
build a three-file example and print its resolution can produce the page most
USD documentation sets are missing, and can help readers in
[real-time](realtime-systems.md) and simulation tools that sit on the same
foundation.

## How this applies to your role

This matters because USD underpins a growing share of simulation and graphics tooling, and
because the documentation failure around it is unusually clear-cut.

USD's reference material describes composition as a set of **arcs**:
sublayers, references, payloads, inherits, variant sets, specializes. Each is
documented accurately. A reader finishes knowing six mechanisms and still
cannot answer the only question they came with, which is why their override is
being ignored.

That gap is the documentable thing. The arcs are a feature list; the reader
needs an ordering.

## The golden path

Build a layered stage and find out which opinion wins. About twenty-five
minutes, and the second result is the one worth remembering.

```bash
pip install usd-core
```

**Step 1: a base asset, and an override that does not touch it**

```python
base = Usd.Stage.CreateNew("base.usda")
arm = UsdGeom.Cube.Define(base, "/Robot/Arm")
arm.GetPrim().CreateAttribute("payload_kg", Sdf.ValueTypeNames.Float).Set(2.5)

over = Usd.Stage.CreateNew("studio.usda")
over.GetRootLayer().subLayerPaths = ["./base.usda"]
ov = over.OverridePrim("/Robot/Arm")
ov.CreateAttribute("payload_kg", Sdf.ValueTypeNames.Float).Set(4.0)
```

```
base.usda        payload_kg = 2.5
studio.usda      payload_kg = 4.0   <- the override wins

base file on disk, unchanged:
          custom float payload_kg = 2.5
```

That is the point of the format in one result. A studio changes a vendor's
asset without editing the vendor's file, and the vendor can ship an update.

USD will also tell you exactly where a value came from, which is the single
most useful debugging call in the API:

```python
for spec in attr.GetPropertyStack(Usd.TimeCode.Default()):
    print(spec.layer.identifier, spec.default)
```

```
  studio.usda                  4.0
  base.usda                    2.5
```

**Step 2: two layers disagree, and the ordering is not what you expect**

Two sublayers, both setting `speed`, one to 10 and one to 20:

```python
root.GetRootLayer().subLayerPaths = ["./a.usda", "./b.usda"]
```

```
subLayerPaths = ['./a.usda', './b.usda']   a sets 10, b sets 20
  resolved speed = 10
  stack, strongest first:
    a.usda       10.0
    b.usda       20.0
```

```
subLayerPaths = ['./b.usda', './a.usda']   the same two files, reordered
  resolved speed = 20
```

**The first sublayer wins.** Not the last.

That is the opposite of nearly every ordering a developer already knows. CSS
later-wins, a shell `source` later-wins, a dict update later-wins, a Docker layer later-wins. Here the list is strongest-first, and a
reader who assumes otherwise has a scene that silently uses the wrong value,
with no error anywhere.

**Step 3: a local opinion beats a reference**

```python
inst.GetPrim().GetReferences().AddReference("./asset.usda", "/Asset")
```

```
reference only:          mass = 100
local opinion added:     mass = 7   <- local beats the reference
```

This is the LIVERPS ordering, long written LIVRPS: **L**ocal, **I**nherits,
**V**ariant sets, r**E**locates, **R**eferences, **P**ayloads, **S**pecializes,
strongest first. The E is recent, for relocates, a namespace remapping, and
both spellings are still in use. One order, and knowing the acronym answers the
override question that the individual arc pages do not.

**Step 4: what this says about documenting it**

The reference material was accurate throughout. What was missing is a page that
leads with the order and demonstrates the counter-intuitive case, because the
counter-intuitive case is the one that generates the support question.

A [golden path](golden-paths.md) for USD is three files and one printed
resolution, and it is worth more than six accurate arc pages. That is the
general shape of this problem. A reader whose mental model is wrong in one
specific way needs that specific correction, and complete reference material
will not deliver it.

**What you built.** A layered stage, an override that leaves its base file
untouched, the resolution order printed from the API, and the one ordering fact
most newcomers get backwards.

## Reference

### The arcs, in strength order

| Arc | Use | Mnemonic position |
|---|---|---|
| Local opinions | Direct edits in this layer | L, strongest |
| Inherits | Class-like shared edits | I |
| Variant sets | Switchable alternatives | V |
| References | Pulling in another asset | R |
| Payloads | References you can defer loading | P |
| Specializes | Fallbacks that stay weaker | S, weakest |

Within the local layer stack, earlier sublayers are stronger. Both orderings
have to be known; neither is guessable.

### References against payloads

| | Reference | Payload |
|---|---|---|
| Loaded | Always | On request |
| Use for | Composition you always need | Heavy geometry |
| Cost | Paid at open | Deferred |

A scene that opens slowly is usually references where payloads belong, and that
is the commonest performance question in USD documentation.

### Terms worth recognizing

| Term | Means |
|---|---|
| Prim | A node in the scene hierarchy |
| Attribute, relationship | A prim's typed value, or its link to another prim |
| Stage | The composed result of one or more layers |
| Layer | One file of opinions, `.usda` text or `.usdc` binary |
| Opinion | A value stated by a layer, which may lose |
| Over | An edit to a prim defined elsewhere |
| Schema | A typed API over prims, such as `UsdGeom` |
| Stage traversal | Walking the composed hierarchy |

`.usda` is text and diffable; `.usdc` is binary and is not. For documentation
work, always show `.usda`.

### Where Omniverse sits

| Layer | What it is |
|---|---|
| OpenUSD | The open format and composition engine |
| Omniverse Kit | NVIDIA's application framework over USD |
| Connectors | Live sync between Omniverse and other tools |
| Isaac Sim | A robotics simulator built on Kit |

Being clear about this boundary matters in writing: a reader's problem is often
with USD and not with the vendor platform, or the reverse, and the two have
separate documentation sets and separate failure modes.

### What usually goes wrong

| Symptom | Cause |
|---|---|
| "My override is ignored" | Sublayer ordering, or a weaker arc |
| "The value changed when I added a file" | A stronger opinion appeared |
| "It works for me and not in the pipeline" | A different layer stack |
| "The scene takes a minute to open" | References where payloads belong |
| "The diff is unreadable" | `.usdc` instead of `.usda` |

Every row is a resolution question, which is the argument for leading the
documentation with resolution.

## Building it for real

The golden path composes three small text layers with the open-source library on
one machine. Documenting a USD-based product means the OpenUSD core and a vendor
platform with different version numbers, large binary assets, schemas that
differ between tools, and GPU requirements for anything that renders. These are
the questions to answer.

**Versions: which USD version does the product use, and does it matter?** Always
state both the OpenUSD version and the platform version, because applications
embed their own USD builds and behavior differs between releases. Publish a
matrix of product release against bundled OpenUSD version. A sample written
against standalone `usd-core` may not run unchanged inside a vendor application.

**Upstream changes: who tracks OpenUSD releases?** Assign an owner to read each
OpenUSD release's notes and glossary changes and check the docs against them.
Composition rules, schemas and terminology do evolve, and a page that describes
an older ordering or arc list will quietly become wrong. Record the OpenUSD
version each conceptual page was checked against.

**Sample assets: how do you ship them?** Keep teaching examples in `.usda` text
so they can be read and diffed in review, store heavy production assets
separately with pinned versions, and record each asset's license and origin. A
sample whose asset lives at a moving URL breaks without any change to its code.

**Reproducing samples: how does a reader confirm they got the right result?**
Every sample ends by printing the resolved values it is about and, where it
matters, the property stack showing which layer won. That turns "it looks wrong"
into a comparison a reader and support can both make. See [code-sample
validation](code-sample-validation.md).

**Hardware requirements: when do they apply?** Composition and scripting with
the core library run on ordinary machines; rendering and simulation in the
vendor platform need specific GPUs and drivers. Say on each page which of the
two it needs, so readers learning the model are not told they need hardware they
do not.

**Schemas: how do you document custom ones?** Treat each schema like an API:
generate its reference from the schema definition, document which applications
understand it, and say what happens when a tool that does not know the schema
opens the file. Silent data loss between tools is the failure to warn about.

**Diagrams: how do you show composition?** Show the layer stack and arcs as a
generated or text-based diagram that lives with the example, as [diagrams as
code](diagrams-as-code.md) describes, and pair it with the printed resolution. A
hand-drawn diagram of composition drifts from the example the first time anyone
edits it.

**Terminology: whose vocabulary wins?** OpenUSD's own glossary, for anything
that exists in the core. Use the platform's terms only for platform features,
and define both in the [style guide](style-guide.md). Readers move between
OpenUSD and vendor documentation constantly, and the same word meaning different
things in each is a reliable source of confusion.

## Explaining it to your team

**Lead with composition rather than the format.** "USD is a scene format and
really a composition engine: several files state opinions about the same
objects and USD resolves them at read time. So a studio can override a vendor's
asset without touching the vendor's file, and the vendor can still ship
updates. The format is the easy half."

**The concrete thing to bring.** The first sublayer wins, not the last. I
checked it by building two layers that disagree and reordering them, and the
resolved value flips. That is the opposite of CSS, shell `source` and Docker
layers, so a developer's existing intuition is reliably wrong in one
specific direction, and they get a silently incorrect scene rather than an
error.

**The documentation point, which is the reason this is worth raising with your
team.** USD's reference material documents each composition arc
accurately, and a reader finishes it able to name every one and unable to answer
why their override is ignored. The arcs are a feature list; what the reader
needs is the resolution order, LIVERPS (long written LIVRPS), plus a
demonstration of the counter-intuitive case. Three files and one printed
resolution beat a page per arc, and `GetPropertyStack` prints exactly where a winning value
came from, which is the first thing I would put in a troubleshooting page.

**Be honest about the depth.** I have composed layers, resolved overrides and
read the API; I have not shipped a production scene graph, tuned payload
loading on heavy assets, or used Omniverse itself. For documentation work that is the
right amount: enough to write the page that is missing and to know which
questions to take to an engineer.

## Putting it into practice

**The work product.** Three `.usda` files and a script that prints the resolution
order, which fits in a gist and shows the thing newcomers get wrong.

**Three things to do, in order:**

1. Install `usd-core` and run step 2. Predict which sublayer wins before you
   run it; the prediction is the exercise.
2. Call `GetPropertyStack` on an attribute with more than one opinion. It is
   the answer to most USD support questions and it is not where a newcomer
   looks.
3. Write the paragraph that states the resolution order and names the
   intuition it violates. It is the page that does not exist.

**How to tell it is working.** Every result above was
executed against `usd-core` 0.26.11 on this machine, and the files are three
short scripts. What is absent is the platform: no Omniverse, no Kit, no live
Connector, no heavy asset, and no production pipeline, so this is familiarity
with the composition model rather than experience of the product. The
[demonstrated](../demonstrated.md) page records it that way, and `context` tier
is the honest claim.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Introduction to USD](https://openusd.org/release/intro.html), OpenUSD
  documentation, version 26.11, undated. The project's own explanation of what
  USD is for, its origins in Pixar's pipeline and its model of non-destructive
  overrides. Start here before any vendor documentation.
- [USD Terms and Concepts](https://openusd.org/release/glossary.html), OpenUSD
  documentation, version 26.11, undated. The authoritative glossary, including
  every composition arc and the strength ordering. Check it whenever a page
  states the resolution rules, because it reflects the current release.
- [Omniverse Kit
  Manual](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/index.html),
  NVIDIA, last updated October 2026. The guide to Kit, the application framework
  under Omniverse and Isaac Sim, and its parts such as the renderer, extensions
  and scripting. Read it to see where the platform ends and OpenUSD begins.
- [The Alliance for OpenUSD](https://aousd.org/), Alliance for OpenUSD, undated.
  The standards body working on an OpenUSD specification, with its founding
  members and working groups. Useful for following where the format is headed.

## Related

- [Robotics simulation, Isaac Sim and ROS](robotics-sim.md), the platform built on this
- [Golden paths](golden-paths.md), the shape the USD documentation is missing
- [Diátaxis](diataxis.md), why a reference set alone left the reader stuck
- [Real-time and graphics systems](realtime-systems.md), the neighboring domain
