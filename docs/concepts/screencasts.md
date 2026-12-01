---
title: Screencasts and video
summary: "A screencast script is a code sample with timestamps, so it can be tested; the recording cannot be fixed, which is the whole cost of the medium."
description: "A screencast script is a code sample with timestamps, so it can be tested; the recording cannot be fixed, which is the whole cost of the medium."
diataxis: how-to
audience: developer
concept: screencasts
tags: [edu, context]
---

# Screencasts and video

*A screencast script is a code sample with timestamps, so it can be tested; the recording cannot be fixed, which is the whole cost of the medium.*

`context` · difficulty 2 · 4h

> Producing short videos that show a task, and keeping them accurate as the product changes.

**Prerequisites:** [Designing tutorials](tutorial-design.md)

## What it is

A recording of someone doing the thing, usually narrated. It is the only
documentation format where the reader can see tacit detail: which pane the
output appeared in, how long the build actually took, what the error looked
like before it was tidied into a code block.

It is also the only format in this guide that cannot be diffed, searched by
phrase, copy-pasted from, [link-checked](link-checking.md), or corrected without being remade. Each
of those is a property the rest of a [docs-as-code](docs-as-code.md) toolchain depends on, so a
screencast sits outside every mechanism described elsewhere here, which is the
reason this concept is tier `context` rather than core.

## Overview

Some knowledge is easier to show than to say. Where a button lives in an
unfamiliar interface, how long a build really takes, what the screen looks like
when something goes wrong: a short recording carries that tacit detail in
seconds. Screencasts exist to capture it. The hard part is not recording them.
It is keeping them true, because a video is the one documentation format that
none of the usual docs tooling can check.

**The problem video solves is real but narrow.** It is good for orientation in a
visual interface, for the rhythm of a workflow and for results that are visual
by nature, as the reference table lists. It is also persuasive: watching someone
succeed makes a task look achievable. Outside those cases, a page is cheaper to
make, easier to search and faster to use, and video is usually requested because
it feels approachable rather than because the material needs it.

**Research on educational video points toward short, task-focused pieces.** Guo,
Kim and Rubin's study of edX course videos found that engagement dropped sharply
with length, with median viewing time around six minutes however long the video
ran, and recommended splitting material into segments under that. They also
found that viewers rewatch and skim tutorials rather than lectures, which argues
for chapters and a text companion. The page's own default of under four minutes
per video is consistent with that and a little stricter.

**A maintainable screencast has three parts.** The *script* is a structured
artifact: beats with what is said, what is run, what should appear and a
timestamp. The *recording* is produced from the script. The *companion text*
publishes the script's commands, expected output and narration as a normal page.
The golden path tests the script like a [code
sample](code-sample-validation.md), and the timestamp turns a failed check into
a pointer at the seconds of video that are now wrong. The video still cannot be
patched, but at least you know when it is lying.

**There are alternatives worth considering before recording.** Annotated
screenshots cover most "where do I click" questions and can be regenerated
automatically. Terminal recorders such as asciinema store a session as timed
text rather than pixels, so the content stays selectable and diffable. An
animated walkthrough built from the page's own steps can be rebuilt on every
release. Each trades some production polish for the ability to stay in the
[docs-as-code](docs-as-code.md) toolchain.

**The limits are maintenance, findability and accessibility.** A video becomes
wrong silently when the product changes, and nothing in a link checker or linter
notices. Its content is invisible to site search and to [AI
retrieval](agent-ready-content.md) unless the companion text exists. And it
excludes people who cannot hear the narration or see the screen unless it has
captions and a text equivalent; WCAG makes captions for prerecorded video a
Level A requirement. Each of those costs is paid in full by the companion text,
which is why the reference section calls it a rule.

**For documentation teams, the discipline is to treat video as an output of
maintained text, not a separate product.** Scripts in the repository, checks in
CI, captions generated from the script and a freshness signal that flags a video
when its beats drift. Done that way, video becomes a useful supplement for the
cases it serves best, rather than an expensive archive of how the product used
to work. It also supplies the fallback recordings a live [demo](demo-design.md)
needs.

## How this applies to your role

This matters because some things genuinely do not survive being written down, and because
people ask for video regardless.

The legitimate case is narrow and real: an unfamiliar interface where the hard
part is knowing where to look, a workflow whose shape only becomes obvious when
you watch someone move through it, or a result so visual that describing it is
absurd. For those, thirty seconds of video beats a page.

The illegitimate case is more common. Video is requested because it feels more
approachable, produced because it is satisfying to make, and watched by far
fewer people than a page, having cost ten times as much and become wrong within
a quarter with nothing to detect it. That failure is not a reason to refuse;
it is a reason to build the half of the artifact that can be maintained.

## The golden path

Treat the script as code and test it, then watch the recording become wrong
anyway. About twenty-five minutes, and the second half is the point.

Committed as `drills/screencast_script.py`, which walks all three states in one
run. A test asserts it still prints the lines quoted below.

**Step 1: the script as a structured artifact**

Not a document. A list of beats, each with what is said, what is run, and what
appears:

```yaml
title: Listing your widgets
beats:
  - at: "00:12"
    say: "First we list the widgets, and you should see three of them."
    run: "python3 widget.py"
    expect: "widgets: 3"
  - at: "00:41"
    say: "Now the same thing as JSON."
    run: "python3 widget.py --json"
    expect: '{"widgets": 3}'
```

The `at` field is what makes this worth doing. Everything else is an ordinary
[validated code sample](code-sample-validation.md); the timestamp is what turns
a failure into an instruction about which four seconds of video are wrong.

**Step 2: test it like a code sample, because that is what it is**

```python
for beat in script["beats"]:
    r = subprocess.run(beat["run"].split(), capture_output=True, text=True, timeout=30)
    if beat["expect"] not in r.stdout.strip():
        bad.append(f'  {beat["at"]}  expected {beat["expect"]!r}, got {r.stdout.strip()!r}')
```

```
DRIFT  00:41  expected '{"widgets": 3}', got 'widgets: 3'
1/2 beats still match what the video shows
exit=1
```

The second beat was never true. The `--json` flag the narration describes did
not exist, and the script was written from what the author expected the tool to
do. Had this gone to recording, the video would have shown a narrator
confidently describing output nobody can reproduce.

That is the cheapest and most common video defect, and twenty lines of
script-checking catches it before the microphone is switched on.

**Step 3: implement the flag, and get a clean run**

```
2/2 beats still match what the video shows
exit=0
```

Now the recording would be accurate. Record it, publish it, move on.

**Step 4: upstream changes the output, as upstream does**

```bash
sed -i 's/print("widgets: 3")/print("3 widgets found")/' widget.py
```

```
DRIFT  00:12  expected 'widgets: 3', got '3 widgets found'
1/2 beats still match what the video shows
exit=1
```

Twelve seconds in, the video shows output the tool no longer produces. The
check caught it the next time CI ran, which is exactly what you want, and now
compare what that detection is worth in each medium:

| | A page | A screencast |
|---|---|---|
| What is wrong | One line | Four seconds of footage |
| Cost to fix | An edit | Re-record, or re-record everything after it |
| Until then | Fix it in the next commit | It is live and wrong |
| Reader's experience | None | Follows along, output differs, loses confidence |

The detection is the same. The remedy is not, and the asymmetry is the entire
argument about when to use video.

**Step 5: what the checked script actually buys**

Three things, none of which is a corrected video:

It stops wrong recordings being made, which is where most of the value is. It
tells you, by timestamp, exactly which recordings are now stale and how badly,
so a stale-video audit becomes a report rather than an afternoon of watching
your own back catalog. And it is a text artifact: searchable, diffable,
and the thing you publish next to the video so that readers who want to copy a
command, or skim in forty seconds, can.

**Step 6: the measurement that decides this for a corpus**

```
pages with code:  120
fenced blocks:    824
lines of code and output: 11118
```

Every one of those 824 blocks is checked: it renders as code, its structure is
validated, and the samples with assertions are executed. The equivalent video
corpus would have eleven thousand lines of commands with nothing checking any of
them, and no way to fix one without re-recording.

A screencast collection is only maintainable at a size where you are willing
to re-record it. That number is small, and knowing it before you start is the
difference between a useful handful of videos and a back catalog nobody dares
audit.

**What you built.** A script format that tests like a code sample, a drift
check that reports by timestamp, two caught defects (one before recording and
one after), and a clear-eyed account of what detection is worth in a medium you
cannot patch.

## Reference

### What video is actually better at

| Situation | Why video wins |
|---|---|
| An unfamiliar GUI | Knowing where to look is the hard part |
| The shape of a workflow | Sequence and rhythm do not survive prose |
| A visual result | Describing it is absurd |
| Convincing someone it is easy | Watching someone succeed is persuasive |
| A conference talk recording | The artifact already exists |

Everything else is a page that someone wanted to be a video.

### What video cannot do

| Property | Consequence |
|---|---|
| Not searchable by phrase | Invisible to readers who search, and to retrieval |
| Not copy-pasteable | Viewers retype commands and mistype them |
| Not diffable | No review, no history of what changed |
| Not link-checkable | A URL on screen rots silently |
| Not patchable | A one-line fix means re-recording |
| Not skimmable | No way to find the one part you need |
| Not [agent-readable](agent-ready-content.md) | Absent from every retrieval pipeline |

The last row is newly expensive. A corpus whose answers live in video is a
corpus an assistant cannot answer from, which in practice means those answers
have stopped existing.

### The companion-text rule

Every screencast ships with a text twin: the commands, the expected output,
and the narration's substance. It costs little once the script exists in the
format above, and it is what makes the video findable at all, since in practice
the page is what people arrive at and the video is what some of them play.

| Artifact | Maintained | Found by search | Copy-pasteable |
|---|---|---|---|
| Video alone | No | Barely | No |
| Video plus auto-transcript | No | Poorly | No |
| Video plus checked script | The script is | Yes | Yes |

### Production decisions that matter, briefly

| Decision | Default |
|---|---|
| Length | Under four minutes, or chapter it |
| One task per video | Yes; compilations get abandoned partway |
| Show the failure | Yes, briefly; it is the tacit knowledge video is for |
| Terminal size and font | Large enough for a phone, which is where it is watched |
| Narration | Scripted; unscripted costs more in edit than it saves |
| [Captions](accessibility.md) | Always, and they double as the transcript |

### When to refuse

| Request | Better answer |
|---|---|
| "Can we have a video of the [quickstart](quickstarts.md)?" | Fix the quickstart |
| "A video series for the whole product" | One video, then count plays |
| "Video because the docs are confusing" | The confusion will be in the video too |
| "Record the workshop and publish it" | Publish the handout; the recording is three hours long |

The third row is the one worth saying out loud in a planning meeting. Video
does not fix unclear material, it embeds it in a format you cannot edit.

## Building it for real

The golden path tests one two-beat script against a toy program and watches it
drift. A real video program has dozens of recordings, several presenters, a UI
that changes every release, localization requests and a hosting platform with
its own rules. These are the questions to answer, with the answer this guide
would give.

**Ownership: who owns a video after it is published?** The owner of the page its
companion text lives on, recorded in the script's metadata with the product
version it shows. Videos made by an events or marketing team and embedded in
docs need an explicit handover, or they become nobody's problem the first time
they drift.

**Detecting drift: how do you know a video is wrong?** Run every script's beats
in CI on a schedule and on releases, as the golden path does, and route failures
to [freshness monitoring](freshness-monitoring.md) with the timestamp. For
UI-only videos with nothing to run, compare a screenshot taken at each beat's
timestamp against the current product and flag large visual changes for review.

**Fixing drift: re-record, patch or retire?** Re-record when the task's steps
changed. Patch with an on-screen note or a pinned comment only for cosmetic
changes, such as a renamed button, and only once. Retire when the task no longer
exists, and remove the embed in the same change. A video with three corrections
overlaid should be remade.

**Hosting: where should videos live?** On a platform that serves captions,
chapters and a stable embed URL, with the source script and the edited master
file kept in your own storage. Never let the only copy of the master live in
someone's account on a hosting service. Record the hosting URL in the script so
link checks can cover it.

**Captions and transcripts: how do you produce them reliably?** Generate
captions from the script, then correct them against the recording, rather than
relying on automatic captions alone. The script is already accurate on product
names and commands, which automatic speech recognition gets wrong most often.
Publish the transcript as part of the companion text.
[Accessibility](accessibility.md) covers audio description for visual-only
content.

**Localization: do you record a version per language?** Usually not. Localize
the captions and the companion text, and record separate audio only for the few
videos with heavy traffic in a language. Keep on-screen text minimal so the
visuals work across languages. [Localization](localization.md) covers the
workflow.

**Measurement: how do you know a video is worth keeping?** Plays, average view
duration against length and whether viewers of the page complete the task more
often than those who skip the video. A video watched for ten seconds on average
is not doing the job, whatever its view count. Retire videos with little use
rather than maintaining them.

**Production cost: how much polish is worth it?** Enough to be legible on a
phone and audible with no background noise, and no more. Scripted narration, a
large font and one task per video matter far more than studio quality. Spend the
budget on keeping a few videos accurate, not on many polished ones that drift.

## Explaining it to your team

**Lead with the asymmetry.** "A screencast script is a code sample with
timestamps, so I test it in CI like any other sample. What that buys is not a
corrected video: a one-line change to a tool means four seconds of
footage are wrong, and the fix is re-recording. The detection is identical to a
page's and the remedy is not, which is the whole argument about when video is
worth it."

**The follow-up is what the checking caught.** Two things, and the order
matters. Before recording, a beat whose narration described a flag that did not
exist, which is the commonest video defect and is free to catch. After
recording, an upstream output change twelve seconds in, which the check flagged
by timestamp, so a stale-video audit is a report instead of an afternoon
rewatching your own back catalog.

**The scale point.** My corpus has 829 code blocks over 11,261 lines, all
checked. A video corpus of that size would have nothing checking any of it and
no way to fix one line. Screencasts are maintainable only at a size you are
willing to re-record, that number is small, and deciding it before you start is
what separates a useful handful from a back catalog nobody dares audit.

**The tradeoff to name.** I am skeptical of video and it does win
sometimes: an unfamiliar interface where knowing where to look is the hard
part, or a workflow whose shape does not survive prose. For those, thirty
seconds beats a page. What I would not do is answer "the docs are confusing"
with a video, because the confusion ends up in the video too, in a format
nobody can edit.

**One sharper point.** Video is now absent from retrieval. A corpus whose
answers live in recordings is one an assistant cannot answer from, and since
that is increasingly how people reach documentation, those answers have
effectively stopped existing. The companion text is no longer a courtesy.

## Putting it into practice

**The work product.** A script format with timestamps, expected output and
narration, plus a CI job that runs every beat and reports drift by timestamp.

**Three things to do, in order:**

1. Take your most-watched screencast and run its commands by hand. Predict
   first whether they still produce what the video shows; the prediction is the
   exercise.
2. Write the script for your next video in the beats format and run the checker
   before recording anything. Step 2 above caught a narration describing a flag
   that did not exist, which is the defect this prevents for free.
3. Count the videos you currently publish and ask honestly whether you would
   re-record all of them for a one-line output change. The number you
   would re-record is the number you should maintain.

**How to tell it is working.** The script checker above was
executed, caught a beat that was never true, passed cleanly after the flag was
implemented, and caught the upstream output change by timestamp; the corpus
figures of 829 blocks and 11,261 lines come from this guide's own pages. What
does not exist is a screencast: no video has been recorded, so the production
guidance is conventional practice rather than measured, and the
[demonstrated](../demonstrated.md) page records screencasts as a partial
demonstration: the script is tested, and no video exists.

## Further reading

Each source was opened and checked on 30 November 2026.

- [How Video Production Affects Student Engagement: An Empirical Study of MOOC
  Videos](https://www.cs.rochester.edu/hci/pubs/pdfs/edX-MOOC-video-production-and-engagement_LAS-2014.pdf),
  Philip J. Guo, Juho Kim and Rob Rubin, Learning at Scale (L@S), 2014. Evidence
  from edX courses on video length and style, with concrete recommendations,
  including keeping segments short and supporting skimming in tutorials.
- [Understanding Success Criterion 1.2.2: Captions
  (Prerecorded)](https://www.w3.org/WAI/WCAG22/Understanding/captions-prerecorded.html),
  W3C Web Accessibility Initiative, updated 2026. What captions must include,
  when they are required and the techniques that satisfy the requirement.
- [asciicast v2](https://docs.asciinema.org/manual/asciicast/v2/), asciinema
  documentation, Marcin Kulik, undated. The file format for terminal recordings
  stored as timed text events, useful when deciding whether a terminal session
  needs to be video at all.

## Related

- [Designing tutorials](tutorial-design.md), the structure a script borrows
- [Code-sample validation](code-sample-validation.md), the mechanism step 2 reuses
- [Workshops and hands-on labs](workshops.md), the synchronous version of the same material
- [Agent-ready content](agent-ready-content.md), why the companion text now matters more
- [Freshness monitoring](freshness-monitoring.md), where a stale-video report belongs
