---
title: A systems mindset
summary: Fixing the condition that produced a defect rather than the defect, and knowing when not to.
description: Fixing the condition that produced a defect rather than the defect, and knowing when not to.
diataxis: explanation
audience: developer
concept: systems-mindset
tags: [craft, core]
---

# A systems mindset

*Fixing the condition that produced a defect rather than the defect, and knowing when not to.*

`core` · difficulty 2 · 2h

> Fixing the class of problem rather than the single instance in front of you.


**Leads to:** [Giving architecture owners implementation feedback](implementation-feedback.md), [Prioritizing documentation work](docs-prioritization.md)

## What it is

Treating a defect as evidence about the process that produced it. You fix the
broken link, and then you ask what allowed a broken link to reach a reader, and
you change that.
[Freshness monitoring](freshness-monitoring.md) is the same habit applied to pages that have stopped being true.

The second half is what makes it a mindset rather than a slogan: it includes
knowing when the answer is "nothing, this was genuinely a one-off", because
building a system for every instance is its own failure.

## Overview

Documentation teams spend much of their time fixing things readers report: a
broken link, a sample that no longer runs, a page that uses the wrong term, a
feature that shipped without a page. Each fix takes minutes, and each leaves the
conditions that produced the defect in place. A systems mindset treats the
defect as evidence about those conditions. You still fix the instance, and then
you ask what let it reach a reader and change that, so the next one is caught or
cannot happen.

**The problem it solves is a backlog that grows with the product.** A team that
only fixes instances has as much work next quarter as this one, plus whatever
the product added. A team that turns recurring defects into gates has a backlog
that grows with what is genuinely new, which is much slower. The difference
compounds, and it is the main reason two documentation teams of the same size
can end up in very different places.

**The idea comes from several fields that reached it independently.** Systems
thinkers such as Donella Meadows argued that the rules of a system, its
information flows and its feedback loops are far stronger places to intervene
than individual quantities. Site reliability engineering made it operational.
Google's SRE book describes blameless postmortems that look for systemic causes
rather than at the person involved, and it defines toil as manual, repetitive,
automatable work that grows with the service and should be engineered away.
Manufacturing has long had error-proofing: designing a part so that it cannot be
assembled the wrong way.

**In practice it is four questions asked in order.** What allowed this to reach
a reader? What is the smallest thing that closes the whole class? What does that
gate not cover? And is this class worth a gate at all? The answers usually point
to something in this guide: [link checking](link-checking.md), [code-sample
validation](code-sample-validation.md), [cold-start
testing](coldstart-testing.md), [prose linting](prose-linting.md), a required
field in the [content model](content-model.md). The pages for those concepts are
long because each is one answer to the first question.

**The strongest answers make the defect impossible rather than detectable.** A
gate catches a mistake after someone makes it. A [closed
vocabulary](taxonomy.md) means an invalid value cannot be written down, and a
[generator](templates-scaffolding.md) means the conforming page is also the
easiest one to start. This is what "the right way is easier than the wrong way"
means, and it is stronger than validation, which only makes the right way
mandatory.

**It is easier to see against the alternatives.** Heroics, fixing every report
quickly and personally, feel responsive and scale with headcount. More review
catches more defects but adds the same cost to every change, including the ones
that were fine. Blaming or retraining the person who made the mistake treats a
missing gate as a character flaw, which the postmortem literature argues against
for good reason: people act reasonably on what the system shows them.

**Its limits are the costs of gates themselves.** Every check is friction on
every future contributor, and the people who pay it are not the ones who
benefit. A check that fails spuriously teaches people to ignore red builds,
which is worse than having no check. Two instances are not yet a pattern, and a
gate built on a guess gets routed around. And some classes belong to someone
else: if the API changes without warning, a documentation gate is a workaround,
and the real fix is a conversation with engineering through [implementation
feedback](implementation-feedback.md).

**For documentation work, it is what turns the role from producing pages into
building mechanisms.** Pages are one mechanism among several, alongside [tests](doc-test-harness.md),
[templates](templates-scaffolding.md), [validators](custom-linters.md), defaults and [guided workflows](guided-workflows.md). The
same habit applies to social problems: a page an engineer keeps getting wrong
has a class, and the fix is usually a template or a [review](docs-review.md)
checklist rather than another conversation.

## How this applies to your role

The short version is: you fix the class of problem, not just the instance. The
goals around it explain why: build systems where the right way is easier than
the wrong way, and turn documentation, standards and [tribal knowledge](sme-interviews.md) into
tooling, [templates](templates-scaffolding.md) and [self-service paths](guided-workflows.md), so fewer people have to ask "how do
I".

Read those together and the work becomes clear. This is not a documentation job
with some automation attached. **It is a job whose output is mechanisms**, and
pages are one kind of mechanism among several.

On a Tuesday it is a fork in the road, several times a day. Someone reports that
a code sample in the quickstart no longer runs. The instance fix is five
minutes. The class fix is
[a test that executes every sample](code-sample-validation.md), which is an
afternoon and which means that specific report never happens again. Doing the
instance fix feels responsive and leaves you doing it again next quarter.

The reason it is tagged `core` rather than filed as attitude: it is the thing
that determines whether your backlog shrinks. A documentation team that only
does instance fixes has a backlog that grows with the product. A team that
converts recurring instances into gates has a backlog that grows with the
*novelty* of the product, which is much slower.

## The golden path

Take one instance, find its class, and build the smallest gate that closes it.
About thirty minutes.

**Step 1: the instance**

```bash
mkdir -p systems-drill && cd systems-drill
mkdir -p docs
cat > docs/install.md <<'EOF'
# Install

Run `pip install widget`.
EOF
cat > docs/configure.md <<'EOF'
# Configure

First, [install the widget](install.md). Then see the
[tuning guide](tuning.md) for performance options.
EOF
ls docs/
```

`tuning.md` does not exist. That is the instance. The instance fix is obvious:
create the page or remove the link.

**Step 2: ask the question that turns it into a class**

```bash
cat > analysis.md <<'EOF'
INSTANCE   A link in configure.md points to a page that does not exist.

Q: What allowed this to reach a reader?
A: Nothing checks whether internal links resolve.

CLASS      Any link to a nonexistent page, in any page, ever.

Q: What is the smallest thing that makes the class impossible?
A: A check that resolves every internal link, run before merge.

Q: What does the gate NOT cover?  (Ask this, always.)
A: External links. Anchors within a page. Links in generated output.
   Images. Redirects that resolve but go somewhere wrong.
EOF
cat analysis.md
```

That last question is the one people skip, and it is what separates a gate from
a false sense of security. A link checker that silently ignores anchors will
convince a team that links are handled.

**Step 3: build the gate**

```bash
cat > check_links.py <<'PY'
"""Fail if any internal Markdown link points at a file that does not exist."""
import re
import sys
from pathlib import Path

LINK = re.compile(r"\[[^\]]*\]\((?!https?://|mailto:)([^)#]+)(?:#[^)]*)?\)")

def main(root: Path) -> int:
    broken = []
    for page in sorted(root.rglob("*.md")):
        for target in LINK.findall(page.read_text(encoding="utf-8")):
            if not (page.parent / target).resolve().exists():
                broken.append(f"{page}: {target}")
    for item in broken:
        print(f"broken link  {item}", file=sys.stderr)
    print(f"{'FAIL' if broken else 'ok'}: {len(broken)} broken internal link(s)")
    return 1 if broken else 0

if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "docs")))
PY
python3 check_links.py docs
```

It fails, naming the file and the target.

**Step 4: confirm the gate works in both directions**

A gate you have only seen fail is half-tested. The dangerous failure is a gate
that passes when it should not.

```bash
printf '# Tuning\n\nSet the batch size.\n' > docs/tuning.md
python3 check_links.py docs

# And now the case the gate does NOT cover, which you wrote down in step 2.
cat >> docs/configure.md <<'EOF'

See [the batch size section](tuning.md#batch-size).
EOF
python3 check_links.py docs
echo "^ passed, but #batch-size does not exist. Known gap, not a surprise."
```

**What you built.** A gate that makes one class of defect impossible, plus a
written record of what it does not cover. The record is the deliverable that
distinguishes this from enthusiasm: you now know that anchors are unchecked, so
when an anchor breaks nobody concludes the link checker is broken, and the next
increment is obvious.

## Reference

### The four questions, in order

| Question | Purpose |
|---|---|
| What allowed this to reach a reader? | Finds the missing gate rather than the bad actor |
| What is the smallest thing that closes the class? | Prevents building a platform to fix a typo |
| What does the gate not cover? | Stops false confidence, names the next increment |
| Is this class worth a gate at all? | The brake. Some instances are genuinely singular |

### Instance and class, worked examples

| Instance | Class | The gate |
|---|---|---|
| A broken link | Any unresolvable internal link | [Link checking](link-checking.md) |
| A sample that no longer runs | Any sample drifting from the API | [Code-sample validation](code-sample-validation.md) |
| A quickstart that fails on a clean machine | Any undeclared dependency | [Cold-start testing](coldstart-testing.md) |
| A page using "repo" where the glossary says "repository" | [Terminology drift](terminology-drift.md) | [Prose linting](prose-linting.md) |
| A page with no owner and no [review](docs-review.md) date | Unmaintainable content | [Content model](content-model.md) with a required `updated` |
| A page nobody can find | Structure invisible to search | [Metadata](metadata.md) and [findability](findability.md) |
| The same question in support three times | Missing self-service path | [Repeat-question analysis](repeat-questions.md) |
| A release shipped undocumented | Docs outside the definition of done | [Release readiness](release-readiness.md) |

That table is most of what this kind of work asks of you, which is why this page
is short and the others are long.

### When the instance fix is correct

Worth stating plainly, because this mindset has a failure mode:

- **The class has one member.** A typo in a page title is a typo.
- **The gate would cost more than the defects.** A linter for a three-page site.
- **You do not understand the class yet.** Two instances is not a pattern;
  building a gate on a guess produces a gate people route around.
- **The gate would be unreliable.** A check that fails spuriously trains people
  to ignore red builds, which is worse than no check. This is the big one.
- **The real fix belongs to someone else.** If the class is "the API changes
  without warning", a documentation gate is a workaround and the conversation
  belongs with engineering.

### The strongest version of the idea

A gate catches a defect after someone makes it. The better move, where it is
available, is to make the defect **unrepresentable**: a
[closed vocabulary](taxonomy.md) means an invalid page type cannot be written
down, not merely that it is caught. A [generator](templates-scaffolding.md)
means a conforming page is the path of least resistance.

The phrase for this is "systems where the right way is easier than the wrong
way", and it is a stronger claim than validation. Validation makes the
right way mandatory, which is a different and more annoying thing.

## Building it for real

The golden path turns one defect into one gate in one repository. In a real
organization, gates accumulate, contributors outnumber the people who built the
checks, some classes cross team boundaries, and every check has to keep earning
its place. These are the questions that come up when you run a documentation
operation this way, with the answer this guide would give.

**Choosing: which instance fixes become class fixes?** The ones you have seen at
least twice, that reached a reader, and that a reliable check can detect. Keep a
simple log of instance fixes with a class label; review it monthly and build the
gate for the class that recurs most and costs readers most. Building on the
first instance is guessing, and guessing produces gates that misfire.

**Reliability: what false positive rate is acceptable?** Close to none for a
blocking check. Start every new check as a warning or a report, measure how
often it is wrong on the real corpus, and promote it to blocking only when
nearly every failure is real. Give it a narrow, visible escape hatch with a
limit, as the Explaining section's skip-ratio example does, because an unlimited
skip becomes the default.

**Ownership: who maintains a gate after it is built?** The team that built it,
named in the check's configuration, with a documented way to report a false
positive. An unowned check outlives the people who understood it and becomes the
kind of mystery failure contributors disable. Put every gate in a list with its
owner, what class it closes and when it last caught something.

**Pruning: how do you know when to remove a gate?** When it has caught nothing
real in a long period, or when its warnings are routinely ignored. Removing a
check is as much a systems fix as adding one; [content
retirement](content-retirement.md) is the same discipline applied to pages.
Review the list of gates on a schedule, for example twice a year, and remove or
demote at least the worst one.

**Cross-team classes: what if the cause is in someone else's system?** Build the
cheapest detection on your side, so the problem is visible with a named cause,
and take the class fix to the owning team with evidence: count, examples and
cost to readers. [Working with engineers](working-with-engineers.md) and
[implementation feedback](implementation-feedback.md) cover the conversation. Do
not build an elaborate workaround that hides the problem from the people who
could fix it.

**Contributors: how do you keep gates from driving people away?** Make every
failure message say what is wrong, where, and how to fix it, and make the common
fix automatic where you can. Run the same checks locally as in CI, through
[documentation CI](documentation-ci.md) and pre-commit hooks, so contributors
learn about a failure in seconds rather than after a push. A gate that teaches
is tolerated; a gate that only blocks is resented.

**Measurement: how do you show the mindset is paying off?** Track recurring
defects by class over time: reports per class before and after its gate, and the
share of new reports that fall into a class you already gate. The second number
should fall. If the backlog still grows at the rate the product grows, you are
fixing instances under another name. [Docs analytics](docs-analytics.md) and
[repeat questions](repeat-questions.md) supply the reader-side numbers.

**Judgment: how do you avoid over-engineering?** Before building a gate,
estimate what the class costs readers per quarter and what the gate will cost
contributors per day, and write both numbers in the pull request that adds it.
If you cannot estimate the first, you do not understand the class yet. If the
second is larger, fix the instance and move on.

## Explaining it to your team

**How to explain it.** Tell a two-level story with a number.
"A reader reported a broken sample. I fixed it, then wrote a test that extracts
and executes every Python block in the docs. It found four more that day.
Then I added a skip marker with an assertion that skips stay under a quarter of
the samples, because an escape hatch with no limit becomes the default."

That third sentence is the signal. It shows you expect your own mechanism to be
worked around and designed for it.

**The follow-up is "when have you over-engineered this",** and a manager who
asks it is checking for judgment rather than enthusiasm. Have a real answer.
The most common honest one in this field is a linter rule too aggressive for its
corpus, producing dozens of warnings everyone learned to ignore, which left the
corpus worse than before because now there was a check that meant nothing.

**The tradeoff to name.** Every gate is permanent friction on everyone who
contributes afterward, and the people who pay it are not the people who
benefited from it. A check that saves you an hour a quarter and costs eleven
contributors thirty seconds a day is a net loss that will never show up in any
metric you look at. Gates need the same scrutiny as features, including the
question of what to remove, which is why
[retiring content](content-retirement.md) and retiring checks are the same
discipline.

**One sharper point.** The highest-leverage version of this mindset is applied to
**social** problems, not technical ones. "An engineer rewrote a page badly" has
a class, and the class fix is usually a template or a review checklist rather
than a conversation. Most documentation people apply systems thinking to
pipelines and instance thinking to humans. Saying that out loud is unusual, and
it is what a collaborative working style looks like in practice.

## Putting it into practice

**The work product.** A commit pair: the instance fix, and the gate that closes its
class. In the same history, visible as two commits.

**Three things to do, in order:**

1. **Run the golden path, then find a real instance.** Any project. Fix it,
   then write the smallest gate. Twenty lines is fine; the point is not the
   sophistication.
2. **Write down what the gate does not cover, in the gate.** A comment or a
   README line. This is the cheapest improvement on this page, because
   almost nobody does it and the next maintainer will rely on it.
3. **Find one gate to remove.** A check that has never caught anything, or
   whose warnings everyone ignores. Removing it is the same skill pointed the
   other way, and it is the harder half to practice. If you cannot find a
   check that has never caught anything, you have either a young pipeline or
   no record of what your gates catch, and the second is the more common
   answer.

**How to tell it is working.** A repository where you can point at the red build,
the fix, and the gate that followed, and a backlog that grows more slowly than
the product. The strongest version includes a gate you later deleted.

### How this would be demonstrated elsewhere

A repository can hold the output of this thinking and not the thinking. What
would demonstrate it is a record of decisions and their consequences, which is
a thing you accumulate rather than build.

**Where the skill is exercised.** In the choice to fix a class rather than an
instance. In noticing that two unrelated-looking failures share a cause. In
declining to add a check because the check would be ignored.

**What a learner would do.** Take the last five defects you fixed, in anything,
and for each write down the instance you fixed and the class it belonged to.
Then ask which of the five you closed at the class level. Most people find one.
That ratio is the measurement, and it is available today without any tooling.

Then do the inverse on something you own: find a check that fires often and ask
what it is really telling you. A link checker that reports twenty dead links a
month is not a link problem, it is a publishing problem, and the systems answer
is to find out what keeps breaking them.

**What competence looks like.**

| Evidence | Why it carries weight |
|---|---|
| A fix whose commit message names the class | The class was seen, not just the bug |
| A check added after a defect, in the same change | The instinct is present, not retrofitted |
| A check *removed* because it was noise | Harder than adding, and rarer |
| Two problems diagnosed as one cause | The actual skill |
| A deliberate decision not to automate | Judgment rather than reflex |

**What this guide can point at instead.** The closest thing to evidence here is
the pattern in its own history. A prerequisite label was standardized and
asserted in a test rather than corrected on one page. A word-count gate was
re-derived after a generator was added. A fence parser was written after three
naive versions returned plausible wrong numbers. A `Related` section was
promoted from convention to contract once one page was found without it. Each
of those is an instance closed as a class, and the record of them is the
nearest a repository gets.

**Why it is still not a demonstration.** Those decisions are visible in
hindsight and the reasoning is not. A reader cannot tell from the commit whether
the class was seen at the time or found later during an audit, and in at least
two of those four cases it was found later. Saying so is the only honest version
of this page.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Leverage Points: Places to Intervene in a
  System](https://donellameadows.org/archives/leverage-points-places-to-intervene-in-a-system/),
  Donella Meadows, Donella Meadows Project archive. The ranked list of places to
  intervene, from parameters at the bottom to rules, information flows and
  paradigms above them. The clearest short case for changing structure instead
  of adjusting numbers.
- [Postmortem Culture: Learning from
  Failure](https://sre.google/sre-book/postmortem-culture/), John Lunney and Sue
  Lueder, Google SRE book, 2017. How blameless postmortems find systemic causes
  and produce preventive fixes. A template for the first of the four questions
  on this page.
- [Eliminating Toil](https://sre.google/sre-book/eliminating-toil/), Vivek Rau,
  Google SRE book, 2017. A precise definition of toil and the argument for
  engineering it away. Maps closely onto the instance fixes that fill
  documentation backlogs.

## Related

- [Giving architecture owners implementation feedback](implementation-feedback.md), this applied upward
- [Templates and scaffolding](templates-scaffolding.md), making the right way easier
- [Prioritizing documentation work](docs-prioritization.md), choosing which class to close
- [Documentation CI](documentation-ci.md), where the gates live
