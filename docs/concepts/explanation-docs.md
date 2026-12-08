---
title: Writing explanation
summary: The page that says why a system is built the way it is, names what was not chosen and what the choice costs, and keeps instructions out.
description: The page that says why a system is built the way it is, names what was not chosen and what the choice costs, and keeps instructions out.
diataxis: explanation
audience: developer
concept: explanation-docs
tags: [ia, supporting]
---

# Writing explanation

*The page that says why a system is built the way it is, names what was not chosen and what the choice costs, and keeps instructions out.*

`supporting` · difficulty 2 · 3h

> Writing the pages that say why a system is built the way it is, and what that design costs.

**Prerequisites:** [Diátaxis](diataxis.md)

## What it is

A page written to be understood rather than followed or consulted: why a design
is the way it is, what the alternatives were, what the choice costs and how the
parts fit together. It is the one kind of documentation in
[Diátaxis](diataxis.md) meant to be read away from the keyboard.

A useful test is that every explanation page answers a question that starts with
"why", and a reader who finishes it can predict how the system will behave in a
case the page never mentions.

## Overview

Explanation is the kind of documentation teams most often skip, and the reason
is simple: nothing breaks without it. A missing how-to guide produces a support
ticket, and a missing reference entry produces a wrong configuration. A missing
explanation produces nothing you can see. Readers carry on, follow the steps,
look up the defaults, and never form a picture of why the system behaves as it
does. The cost arrives later, when one of them changes something the design
depended on.

**Diátaxis defines it by what it does for the reader.** Daniele Procida's page on the type asks explanation to provide context (design
decisions, history, constraints) and to make connections to related ideas. It should also discuss the subject from more
than one angle including alternatives, admit opinion and perspective, and stay
bounded so that instructions and reference do not creep in. It suggests framing
each page with a "why" question to set its scope, and titling it so it reads
naturally after "About", as in "About user authentication".

**The decision record is the closest relative, and the best model.** Michael
Nygard's 2011 post on architecture decision records describes a short document
with a context, a decision, a status and its consequences, good and bad. His
argument for writing them is the argument for explanation in general: a
developer who does not know why a decision was made can only accept it blindly,
even after the context has changed, or reverse it blindly and damage whatever it
was protecting. An explanation page is often a decision record written for
readers outside the team, with the alternatives and the costs kept in.

**Good examples exist, and they are short.** Django's design philosophies page
explains principles such as loose coupling and explicit over implicit, and ties
each one to a concrete feature: the template system knows nothing about web
requests, and saving a model requires an explicit `save()` call. Python's design
and history FAQ answers questions such as why strings are immutable and why
`list.sort()` returns nothing. Both work because each entry names the decision
and its reason in a few sentences. Both are also thin on what the decisions
cost, which is the part readers most need and writers most often leave out.

**Naming the cost is what separates explanation from advocacy.** A page that
lists only the benefits of a design reads as a sales pitch, and experienced
readers discount it. A page that says what the choice gave up, and when it
would be worth reopening, gives the reader the model they need to work with the
design rather than around it. The golden path on this page checks for that
section because it is the one most often missing.

**Its limits are that it cannot be tested and rarely gets maintained.** A
how-to guide can be run and a reference can be checked against code, but no
build can tell you whether an argument still holds. Explanation drifts when the
design changes and the page does not, and because nobody consults it in a
hurry, nobody notices. The practical defenses are linking explanation to the
decisions and code it describes, giving each page an owner, and reviewing it
when the decision it explains is revisited.

## How this applies to your role

The person who owns documentation is often the only person positioned to notice
that a "why" is missing. Engineers know why the system is built as it is and do
not think to write it down; new readers do not know enough to ask. On a
Tuesday, the work looks like a repeat question in a support channel that starts
"why does it...". It also looks like a design review where a decision was argued for an hour and
recorded in one line, or a how-to guide whose second paragraph has started
explaining a design choice and needs that paragraph moved somewhere it belongs.

The skill is extraction more than prose. The reasons live in engineers' heads,
in old design documents and in pull request threads, and getting them out is
[interview work](sme-interviews.md): asking what else was considered, what it
would have cost, and what would make the team change its mind. Written down,
those answers become the page that stops the same argument happening again when
the team turns over.

## The golden path

Take a stub that calls itself an explanation, check whether it is one, then
rewrite it around a question and check again. Thirty minutes, Python 3, nothing
to install. The subject is the same widget queue as the split in the
[Diátaxis golden path](diataxis.md#the-golden-path), whose explanation page was
only a sketch.

**Step 1: the explanation page most teams have**

````bash
mkdir -p exp-demo && cd exp-demo
cat > draft.md <<'MDEOF'
# Delivery guarantees

The widget queue delivers every item at least once.

To make a consumer safe, record each item's ID before processing it:

```bash
widgetq consume --dedupe-table processed_ids
```

| Option | Default | Description |
|---|---|---|
| `--visibility-timeout` | `30s` | How long a claimed item stays hidden. |
| `--max-retries` | `5` | Attempts before an item is dead-lettered. |
MDEOF
````

It states one fact, gives an instruction and lists two options. It does not say
why anything is the way it is.

**Step 2: a check for the parts an explanation must have and must not have**

The check looks for two kinds of problem. The first is creep: commands, numbered
steps or an options table, which belong in a how-to guide or reference. The
second is omission: no title framed as a subject or a question, no section on
the alternatives that were not chosen, and no section on what the choice costs.

```bash
cat > explain_check.py <<'EOF'
"""Check that an explanation page stays an explanation.

Usage: python3 explain_check.py PAGE.md
"""
import re
import sys
from pathlib import Path

text = Path(sys.argv[1]).read_text()
headings = " ".join(re.findall(r"^#+ (.+)$", text, re.M)).lower()
problems = []

# Bounded: nothing a reader would execute or look up belongs here.
if re.search(r"^```(?:bash|sh|console|shell)$", text, re.M):
    problems.append("contains commands: they belong in a how-to guide")
if re.search(r"^\d+\. ", text, re.M):
    problems.append("contains numbered steps: they belong in a how-to guide")
if re.search(r"^\|.*\b(?:Option|Flag|Default)\b.*\|$", text, re.M):
    problems.append("contains an options table: link the reference instead")

# Complete: a decision explained without its alternatives and its price is a claim.
if not re.match(r"# (About|Why) ", text):
    problems.append("title should name the subject ('About ...') or the question ('Why ...')")
if not re.search(r"alternative|instead|rejected|considered", headings):
    problems.append("no section on the alternatives that were not chosen")
if not re.search(r"cost|price|tradeoff|downside", headings):
    problems.append("no section on what the choice costs")

for problem in problems:
    print(f"FAIL  {problem}")
print("ok: bounded, and names its alternatives and costs" if not problems else f"{len(problems)} problem(s)")
sys.exit(1 if problems else 0)
EOF
python3 explain_check.py draft.md
```

```text
FAIL  contains commands: they belong in a how-to guide
FAIL  contains an options table: link the reference instead
FAIL  title should name the subject ('About ...') or the question ('Why ...')
FAIL  no section on the alternatives that were not chosen
FAIL  no section on what the choice costs
5 problem(s)
```

Every problem is real, and none of them is a writing problem in the usual sense.
The sentences are fine. The page is answering the wrong question.

**Step 3: rewrite it around "why at least once?"**

Before writing, answer three questions, which are the same ones to ask an
engineer: what problem forced a choice, what else could have been done, and what
does the choice cost the people who use it? Then write the page around the
answers, and link the command and the options to the pages where they belong.

```bash
cat > about-delivery.md <<'MDEOF'
# About delivery guarantees

The widget queue delivers every item at least once. Most of the time that means
exactly once; after a worker crash or a slow consumer it means twice. This page
explains why the queue was built that way and what it asks of you in return.

## The problem it had to solve

A worker claims an item, processes it and acknowledges it. If the worker dies
between processing and acknowledging, the queue cannot tell whether the work
happened. It has to choose: deliver the item again and risk doing the work
twice, or drop it and risk never doing it at all.

## The alternatives that were considered

**At most once** acknowledges an item when it is claimed. Nothing is ever
processed twice, and anything in flight during a crash is lost. For widgets,
which carry orders, a lost item is a lost sale.

**Exactly once** needs the acknowledgment and the consumer's own write to commit
together, which means a distributed transaction between the queue and every
consumer's datastore. It was rejected because it would couple every consumer to
one transaction protocol and put a coordinator on the critical path.

## What the choice costs

Every consumer must be idempotent: processing the same item twice must leave the
same result as processing it once. That work is pushed onto every team that
reads from the queue, and it is the honest price of the decision. The
[configuration reference](../reference/cli.md) lists the timeout that decides how
long a slow consumer has before its item is delivered again.

## When to revisit it

If every consumer comes to write to one datastore that the queue can commit
with in a single transaction, exactly once becomes affordable and this
decision should be reopened.
MDEOF
python3 explain_check.py about-delivery.md
```

```text
ok: bounded, and names its alternatives and costs
```

**Step 4: test the page on a reader's question, by hand**

The check cannot tell you whether the page explains anything. This step can.
Read `about-delivery.md`, then answer this question without looking anything
up: *a consumer sends an email for every item it processes; what happens to the
customer when a worker crashes after sending and before acknowledging?* The page
never mentions email, and a reader who understood it can still answer: the item
is delivered again, the email is sent twice, and the consumer needed to record
what it had already sent. The draft in step 1 could not have produced that
answer.

**What you built.** An explanation page framed by a "why" question, with the
problem, the alternatives, the cost and the condition for reopening the
decision, and a check that keeps commands, steps and option tables out of it.
The check confirms the structure; the question in step 4 is the test of whether
it explains, and that test needs a reader.

## Reference

### What an explanation page contains

| Part | Purpose | Often missing because |
|---|---|---|
| A framing question | Sets the scope: "why at least once?" | The page was named after a feature, not a question |
| The problem or context | The forces that made a decision necessary | The author takes them for granted |
| The decision | What was chosen, stated plainly | Rarely missing |
| Alternatives | What else was possible and why it lost | Losing options feel irrelevant once rejected |
| Costs | What the choice gave up, and who pays | Writing it feels disloyal to the design |
| When to revisit | The change that would reopen the decision | Nobody asked |
| Connections | Links to related designs and the pages that act on this one | The page was written in isolation |

### Forms explanation takes

| Form | Good for | Example |
|---|---|---|
| "About" page | A subject with several connected decisions | "About delivery guarantees" |
| Design principles | A set of values the whole product follows | Django's design philosophies |
| Design and history FAQ | Many small "why" questions readers actually ask | Python's design and history FAQ |
| Decision record | One decision, at the time it was made | An architecture decision record in the repository |
| Architecture overview | How the parts fit and why they are divided that way | A diagram with a page of reasoning |

### Signals an explanation page is doing another page's job

| Signal | Usually means |
|---|---|
| A command block | A how-to guide leaking in |
| Numbered steps | A how-to guide leaking in |
| A table of options or defaults | Reference leaking in |
| Only benefits, no costs | Advocacy rather than explanation |
| A title that names a feature, not a subject or question | The page has no scope, so it grows to cover everything |

## Building it for real

The golden path rewrites one page. A real corpus has explanation scattered
through how-to guides, decisions recorded in pull requests, designs that change
after the page is written, and engineers too busy to be interviewed. These are
the questions to answer.

**Sources: where do the reasons come from?** From the people and records that
hold them: design documents, decision records, pull request discussions and the
engineers who made the call. [Interviewing subject matter
experts](sme-interviews.md) is the reliable route, with three questions that
produce most of a page: what forced a decision, what else was considered, and
what would make you change it. Record where each claim came from, because the
next reader to doubt it will want to check.

**Decision records: should explanation live in the repository or the docs?**
Both, for different readers. Decision records belong next to the code, written
by the team at the moment of the decision and never rewritten, so the history
stays intact. Explanation pages belong in the docs, written for readers outside
the team, and should link to the records they draw on. When a decision is
superseded, the record gets a new successor and the page gets rewritten.

**Extraction: what do you do with explanation buried in other pages?** Move it.
When a how-to guide or a reference entry carries a paragraph of reasoning, cut it
to a link, and collect the paragraphs on an explanation page per subject. The
[Diátaxis](diataxis.md) audit finds them; [docs review](docs-review.md) stops
new ones arriving with a single question, "does this paragraph help the reader
do the task?"

**Priority: which explanation pages are worth writing first?** The ones readers
are already asking for. [Repeat questions](repeat-questions.md) and [search
logs](search-log-analysis.md) that begin "why" point to them, and so does any
design decision that new team members argue about every year. A decision that
has to be defended repeatedly is a page that has not been written.

**Maintenance: how does explanation stay true?** Tie each page to what it
explains. Link it from the decision record and from the code that implements the
design, give it an owner, and add it to the checklist for revisiting the
decision, so changing the design means changing the page. [Freshness
monitoring](freshness-monitoring.md) can flag pages whose linked records have
changed since the page's last review.

**Diagrams: when does a picture help?** When the explanation is about structure:
how components divide responsibilities, where data flows, which parts know about
which. Keep the diagram in source form with [diagrams as
code](diagrams-as-code.md) so it changes in the same pull request as the design,
and put the reasoning in prose beside it, because a diagram shows what, not why.

**Machine use: how should an AI layer treat explanation?** As the answer to
"why" questions and as background, not as instructions. Mark the type in
[metadata](metadata.md) so a retriever routes "why does" questions to
explanation first and "how do I" questions away from it, and include "why"
questions in the [retrieval evaluation](retrieval-evaluation.md) set, because
they are the ones a corpus without explanation answers worst.

## Explaining it to your team

**How to explain it.** "Explanation pages answer why. Why the system is built
this way, what else we could have done, what it costs us and when we would
change it. They have no steps and no option tables; they link to the pages that
do."

**The follow-up you will get is "who reads these?"** Fewer people than read the
how-to guides, and the ones who matter most: new engineers, people about to
change the design, and support staff explaining behavior to customers. The
measure is not page views; it is how often the same "why" question stops being
asked once the page exists.

**The tradeoff to name.** Explanation is the most expensive kind of
documentation per reader. It needs interviews to write, it cannot be tested, and
it goes stale without anyone noticing. A team with a small product and a stable
design may be better served by a handful of decision records in the repository
than by a section of polished pages, and writing explanation for designs that
are about to change is wasted effort.

**One sharper point.** The section that makes explanation worth reading is the
one about cost. A page that says why a design is good is advocacy, and readers
learn to skim it. A page that says what the design gave up, and what would make
the team choose differently, is the one an engineer can use to decide whether
their change is safe, and it is the section writers most often leave out.

## Putting it into practice

**The work product.** A small set of explanation pages, each framed by a "why"
question that readers actually ask, each naming its alternatives, costs and the
condition for revisiting, and each linked to the decision records and code it
describes.

**Three things to do, in order:**

1. **Run the golden path.** Keep `draft.md` and `about-delivery.md` side by side.
   The draft is what most corpora call explanation, and the comparison makes the
   case faster than any argument.
2. **Find your top three "why" questions.** Search support channels, search logs
   and design reviews for questions that start "why does" or "why can't", and
   pick the three asked most often.
3. **Write one page with an engineer.** Take the most frequent question,
   interview the engineer who knows the answer using the three questions above,
   write the page, and ask them to check the costs section. Then link it from
   every how-to guide and reference entry where the question comes up.

**How to tell it is working.** The question the page answers stops recurring,
or recurs with a link to the page as the reply. Design changes start arriving
with "this reopens the decision in" and a link, and new team members stop
re-arguing settled decisions because they can read why they were settled.

## Further reading

Each source was opened and checked on 7 December 2026.

- [Explanation](https://diataxis.fr/explanation/), Daniele Procida, Diátaxis.
  The framework's definition: context, connections, alternatives and
  perspective, bounded so instructions and reference stay out, framed by a "why"
  question and titled to read after "About".
- [Documenting architecture
  decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions),
  Michael Nygard, November 2011. The original decision record: context,
  decision, status and consequences, and the argument for recording why
  decisions were made.
- [Design philosophies](https://docs.djangoproject.com/en/stable/misc/design-philosophies/),
  Django documentation. A short, long-lived example of explanation, with each
  principle tied to a concrete feature of the framework.
- [Design and History FAQ](https://docs.python.org/3/faq/design.html), Python
  documentation. Explanation as questions readers actually ask, such as why
  strings are immutable and why `list.sort()` returns nothing.
- [Concept template](https://www.thegooddocsproject.dev/template/concept), The
  Good Docs Project. A template for explaining one concept, with guidance on
  scope, background and comparisons, and on leaving instructions out.

## Related

- [Diátaxis](diataxis.md), the framework that names explanation as one of the four kinds
- [Extracting tribal knowledge](sme-interviews.md), how to get the reasons out of the people who hold them
- [Writing how-to guides](how-to-guides.md), where explanation most often leaks in and has to be moved out
- [Writing reference documentation](reference-docs.md), the other page explanation links to rather than repeats
- [Diagrams as code](diagrams-as-code.md), for explanation about structure that needs a picture
