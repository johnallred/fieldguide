---
title: Landing pages
summary: A landing page is navigation, and it works when every task readers arrive with is one click away, in the reader's own words.
description: A landing page is navigation, and it works when every task readers arrive with is one click away, in the reader's own words.
diataxis: explanation
audience: developer
concept: landing-pages
tags: [ia, supporting]
---

# Landing pages

*A landing page is navigation, and it works when every task readers arrive with is one click away, in the reader's own words.*

`supporting` · difficulty 2 · 3h

> Writing the home and section pages that send each reader to the page for the job they came to do.

**Prerequisites:** [Information architecture](information-architecture.md), [Diátaxis](diataxis.md)

## What it is

The home page of a documentation site and the index page of each section. Its
job is not to teach, instruct or describe. It routes: a reader arrives with a
task, and the page sends them to the page that does it.

It is the one common kind of page that sits outside the four in
[Diátaxis](diataxis.md), because it is navigation rather than content. That is
also why it can be tested against something concrete: the tasks readers
actually arrive with.

## Overview

Every documentation site has landing pages, and most of them are written last.
The home page gets a welcome paragraph and a list of sections, each section
gets an index page that lists its children, and nobody looks at them again.
They are also the most visited pages on most sites, because every reader who
does not arrive from search arrives through one of them.

**Diátaxis says what a landing page should read like.** Daniele Procida's page
on complex hierarchies describes landing pages, the home page included, as
contents pages that give an overview of the material beneath them. It asks for
an introduction rather than a bare list: headings and short introductory text,
written for a human reader. It also suggests that about seven items is a
comfortable limit for a list, and that a longer list should be split into
groups.

**Large documentation teams codify the same thing.** GitLab's documentation
guidelines define a top-level page type for the head of each section. It
introduces the workflow briefly and lists only the pages one level below it,
in the order the navigation shows them. Its title is an active verb describing
the workflow, such as "Manage your infrastructure". GitLab's topic-type
guidance also tells writers to avoid pages that are exclusively links, with one
exception: top-level pages that aid navigation. The rule and its exception
together say what a landing page is for.

**The central decision is what the groups are.** The default is product
structure: one group per component, named the way the team names it. That is
easy to maintain and hard to use, because readers do not arrive thinking in
components. The alternative is reader intent: learn it, get something done,
look something up, understand it, which is the Diátaxis split applied to
navigation. A third option is audience, with one entry point per role. Large
sites usually combine two of these, such as audience at the top and intent
within each audience's section.

**Link text is where landing pages most often fail.** A reader scanning a
landing page is matching words: the words of their task against the words on
the page. "Configuration" does not match "change the number of workers", even
though the configuration reference is exactly where that answer lives. A link
with a one-line description in the reader's vocabulary does match. [Search
logs](search-log-analysis.md) supply that vocabulary, which is why the golden
path on this page starts from a list of tasks rather than a list of pages.

**Landing pages also serve machines.** A search engine treats a section index
as a hub, and its title and description are often what a searcher sees first.
An [llms.txt](llms-txt.md) file is a landing page for AI agents: a summary and
a grouped list of links in the same shape. Both reward the same things as human
readers do: descriptive link text, short summaries and groups that mean
something.

**Its limits are that a page cannot test a reader's choice.** A check can
confirm that every known task has a link and that the link uses the task's
words. It cannot tell whether readers pick the right group, or whether the task
list is the right one. Those need [docs analytics](docs-analytics.md): which
links on the landing page get clicked, and how often a reader clicks through
and then searches anyway.

## How this applies to your role

Whoever owns the information architecture owns the landing pages, and on most
teams nobody has claimed them. On a Tuesday, the work looks like a new page that
nobody can find because no index links to it. It looks like a section index
that has grown to thirty links in the order they were written. Or it is a
search log showing that readers who land on the home page search
immediately for something it links to under another name.

The skill is translation. The team's names for things are usually component
and feature names, and the readers' names are task names. A landing page is
where the two meet, and writing it well means taking the readers' words from
the evidence rather than from the team's vocabulary.

## The golden path

Take a landing page written the usual way, test it against the tasks readers
arrive with, and rewrite it until every task is one click away in the reader's
words. Twenty-five minutes, Python 3, nothing to install.

**Step 1: a small site**

Five pages, one of each Diátaxis kind plus a second how-to guide, each with a
title and a summary.

```bash
mkdir -p landing-demo && cd landing-demo
cat > make_site.sh <<'EOF'
# Five pages, one of each kind plus a second how-to, with titles and summaries.
page() { mkdir -p "docs/$(dirname "$1")"; printf -- '---\ntitle: %s\nsummary: %s\n---\n\n# %s\n' "$2" "$3" "$2" > "docs/$1"; }
page tutorials/first-queue.md "Your first queue" "Push a widget through a queue and watch a consumer handle it."
page how-to/install.md "Install the widget queue" "Install the queue on a laptop or a server."
page how-to/drain-before-deploy.md "Drain a queue before a deploy" "Stop new claims and wait for in-flight items."
page reference/configuration.md "Configuration reference" "Every option: workers, batch size, timeouts."
page explanation/delivery-guarantees.md "About delivery guarantees" "Why an item can arrive twice, and what that asks of consumers."
EOF
bash make_site.sh
find docs -type f | sort
```

```text
docs/explanation/delivery-guarantees.md
docs/how-to/drain-before-deploy.md
docs/how-to/install.md
docs/reference/configuration.md
docs/tutorials/first-queue.md
```

**Step 2: the tasks readers arrive with**

In a real project these come from search logs and support questions. Each line
is a task in the reader's words and the page that answers it.

```bash
cat > tasks.txt <<'EOF'
install on my laptop | how-to/install.md
drain the queue before a deploy | how-to/drain-before-deploy.md
change the number of workers | reference/configuration.md
why do items arrive twice | explanation/delivery-guarantees.md
EOF
```

**Step 3: the landing page most sites have**

```bash
cat > docs/index.md <<'MDEOF'
# Welcome to the widget queue documentation

The widget queue is a high-throughput, horizontally scalable message queue
built for burst traffic. It was created in 2019 when synchronous processing
could no longer keep up with launches, and it now carries every order the
platform takes. Its at-least-once delivery model, pluggable storage and
first-class observability make it the backbone of the platform.

## Contents

- [Getting started](tutorials/first-queue.md)
- [Installation](how-to/install.md)
- [Configuration](reference/configuration.md)
- [Architecture](explanation/architecture.md)
- [Operations](how-to/operations.md)
MDEOF
```

**Step 4: a check that reads the page the way a reader scans it**

The check finds every link and the words around it, without the URL, because a
reader never reads the URL. It reports broken links, a long introduction before
the first link, and any group over seven links. Then, for each task, it asks
two questions. Is the answering page linked from here? And do the words beside
the link share a word with the task?

```bash
cat > landing_check.py <<'EOF'
"""Check a landing page against the tasks readers arrive with.

Usage: python3 landing_check.py docs/index.md tasks.txt
"""
import re
import sys
from pathlib import Path

page = Path(sys.argv[1])
text = page.read_text()
STOP = {"a", "an", "the", "to", "of", "on", "my", "do", "does", "how", "i", "is", "and", "for", "in", "before", "can"}


def words(s):
    return {w.rstrip("s") for w in re.findall(r"[a-z]+", s.lower())} - STOP


# A list item, with its wrapped lines, is what a reader scans next to a link.
items = re.split(r"\n(?=- |\S)", text)
links = {}  # target -> the words around it, without the URL
for item in items:
    for target in re.findall(r"\]\(([^)]+)\)", item):
        links[target] = re.sub(r"\]\([^)]+\)", "]", item)
problems = []

for target in links:
    if not (page.parent / target).exists():
        problems.append(f"broken link: {target}")

intro = re.sub(r"^#.*$", "", text.split("[", 1)[0], flags=re.M)
intro_words = len(re.findall(r"\w[\w'-]*", intro))
if intro_words > 40:
    problems.append(f"{intro_words} words before the first link")

for group in re.split(r"^## ", text, flags=re.M)[1:]:
    count = len(re.findall(r"^- \[", group, re.M))
    if count > 7:
        problems.append(f"group '{group.splitlines()[0]}' has {count} links; split it")

for line in Path(sys.argv[2]).read_text().splitlines():
    task, target = (part.strip() for part in line.split("|"))
    if target not in links:
        problems.append(f"'{task}': no link to {target}")
    elif not words(task) & words(links[target]):
        problems.append(f"'{task}': the link to {target} shares no word with the task")
    else:
        print(f"ok    '{task}' -> {target}")

for problem in problems:
    print(f"FAIL  {problem}")
print("ok: every task is one click away, in the reader's words" if not problems else f"{len(problems)} problem(s)")
sys.exit(1 if problems else 0)
EOF
python3 landing_check.py docs/index.md tasks.txt
```

```text
FAIL  broken link: explanation/architecture.md
FAIL  broken link: how-to/operations.md
FAIL  54 words before the first link
FAIL  'install on my laptop': the link to how-to/install.md shares no word with the task
FAIL  'drain the queue before a deploy': no link to how-to/drain-before-deploy.md
FAIL  'change the number of workers': the link to reference/configuration.md shares no word with the task
FAIL  'why do items arrive twice': no link to explanation/delivery-guarantees.md
7 problem(s)
```

Every task fails. Two of the five links point at pages that were planned and
never written, which is common on home pages written before the content. The
"Installation" link goes to the right page and still fails. "Installation" is
the team's word, and "install on my laptop" is the reader's. The check's word
match is crude on purpose, and it stands in for a reader scanning a list for
the word in their head.

**Step 5: rewrite it around what readers came to do**

One sentence of context, four groups named for the reader's intent, and a
description beside each link written from the page's summary and the task's
words.

```bash
cat > docs/index.md <<'MDEOF'
# Widget queue documentation

The widget queue moves orders between services, delivering each item at least
once. Start with the group that matches what you came to do.

## Learn it

- [Your first queue](tutorials/first-queue.md): push a widget through a queue
  and watch a consumer handle it, in about ten minutes.

## Get something done

- [Install the widget queue](how-to/install.md) on a laptop or a server.
- [Drain a queue before a deploy](how-to/drain-before-deploy.md), so no item
  is in flight when the schema changes.

## Look something up

- [Configuration reference](reference/configuration.md): every option,
  including the number of workers, batch size and timeouts.

## Understand it

- [About delivery guarantees](explanation/delivery-guarantees.md): why an
  item can arrive twice, and what that asks of consumers.
MDEOF
python3 landing_check.py docs/index.md tasks.txt
```

```text
ok    'install on my laptop' -> how-to/install.md
ok    'drain the queue before a deploy' -> how-to/drain-before-deploy.md
ok    'change the number of workers' -> reference/configuration.md
ok    'why do items arrive twice' -> explanation/delivery-guarantees.md
ok: every task is one click away, in the reader's words
```

The history of the product is gone from the home page. It belongs on an
[explanation page](explanation-docs.md) if anyone needs it, and nobody arriving
to install the queue does.

**What you built.** A landing page grouped by what readers came to do, with a
description beside every link, and a check that holds it to a list of real
tasks. It fails when a page it links to disappears, and when a task has no
link or no words a reader would recognize. Add a task to `tasks.txt` whenever
search logs show a new one, and the check tells you whether the page serves it.

## Reference

### Kinds of landing page

| Kind | Routes | Grouped by |
|---|---|---|
| Site home page | Every reader, including those who do not yet know the product | Intent or audience |
| Section index | Readers already inside one area | Intent within the area, then task |
| Product or component home | Readers of one product on a multi-product site | Intent |
| Role or audience entry | One kind of reader, such as operators or API users | Task |
| Version home | Readers on one release | The same groups as the current version |

### Anatomy

| Part | Holds | Common failure |
|---|---|---|
| Title | What the area is, or what the reader can do in it | "Welcome to the documentation" |
| Opening | One or two sentences: what this is and how to choose | A paragraph of history and marketing |
| Groups | Up to about seven links each, named for intent or audience | One flat list in the order pages were written |
| Link text | The page's title, ideally a task | Component names: "Configuration", "Operations" |
| Description | One line, in the reader's words, saying what the page gives them | Missing, so the reader must guess |
| Way out | Search, and a route for readers who are in the wrong place | None |

### Signals a landing page needs work

| Signal | Usually means |
|---|---|
| Readers search right after arriving | The words they need are not on the page |
| One link takes most of the clicks | That task deserves a more prominent place, or its own entry point |
| A page in the section is linked from nowhere | The index was not updated when the page was added |
| A group has more than seven links | It needs splitting or a further level of grouping |
| Links to pages marked "coming soon" | The page was written before the content |

## Building it for real

The golden path checks one page against four tasks. A real site has dozens of
section indexes, hundreds of pages, readers from several roles and a task list
that changes. These are the questions to answer.

**Tasks: where does the list come from?** From the evidence of what readers
try to do. [Search log analysis](search-log-analysis.md) gives the queries and
the words readers use, [repeat questions](repeat-questions.md) give the tasks
the docs do not yet serve, and [user stories](user-stories.md) give the goals
behind them. Keep the list in the repository beside the landing page, with the
answering page for each task, so the check can run.

**Generation: should the link list be generated?** Partly. Generate the list of
child pages from front matter, so a new page cannot be missing from its
section's index and a deleted one cannot linger. Write the grouping, the
opening and the descriptions by hand, because they are the judgment. A
[content model](content-model.md) with a required `summary` field gives the
generator a description to start from.

**Checks: what belongs in CI?** Broken links, which [link
checking](link-checking.md) already covers, and orphans: pages that no index
links to. The task check from the golden path can run in [documentation
CI](documentation-ci.md) too, failing when a task loses its link. Keep the
word match as a warning rather than an error, since it is a heuristic.

**Audiences: one home page or several?** One, with an entry point per audience
when the audiences want different things. Operators and API users rarely share
tasks, and making each scan the other's links costs both. Below each entry
point, group by intent. Avoid parallel trees of content per audience; the
entry points route into shared pages.

**Depth: how many levels of landing page?** As few as the corpus allows. Add a
level when a group passes about seven links, as Diátaxis suggests. Each level
is another click and another page to keep current, so a section of twelve pages
needs one index, not three.

**Search engines and agents: does the landing page need anything extra?** A
descriptive title and meta description, which [SEO for docs](seo-for-docs.md)
covers, and links whose text describes their target. For AI agents, keep an
[llms.txt](llms-txt.md) that follows the same groups, and make sure each linked
page carries its own summary in [metadata](metadata.md), so an agent choosing a
link has the same information as a person.

**Measurement: how do you know it works?** Track clicks per link, the share of
arrivals who leave or search without clicking, and the search queries of
readers who started on the landing page. [Docs analytics](docs-analytics.md)
covers the instrumentation. A redesign worked if those queries shift from
"where is" to questions about the content itself.

**Versions: what happens to landing pages across releases?** Each published
version keeps its own, with the same groups, so a reader moving between
versions finds things in the same place. [Versioning](versioning.md) covers
the publishing side. New tasks that only exist in a new release are added to
that version's page and its task list.

## Explaining it to your team

**How to explain it.** "A landing page is a routing page. Readers arrive with a
task, scan for words that match it, and click. So we group links by what
readers came to do, write the link text and a one-line description in their
words, and check the page against the tasks they actually search for."

**The follow-up you will get is "but we need to explain what the product is."**
One or two sentences, yes. A paragraph of history and positioning, no: every
reader pays for it on every visit, and the ones who need it can follow a link to
an explanation page or the product's marketing site.

**The tradeoff to name.** Grouping by reader intent is harder to maintain than
grouping by product structure. When a component gains a page, an
intent-grouped landing page needs a decision about where it goes, and a
component-grouped one does not. Task lists also go stale, and a check against
a stale list gives false confidence. For a small site with one audience, a
well-ordered single list with good descriptions may be all it needs.

**One sharper point.** The landing page is usually the most visited page on a
documentation site and the least tested. Every other page can be checked for
accuracy; this one can be checked against the reader's tasks, and almost no
team does. A list of the top ten tasks from search logs and a check that each
is one click away in the reader's words is a day's work. It finds problems no
amount of content work fixes.

## Putting it into practice

**The work product.** A home page and section indexes grouped by reader intent,
a task list for each drawn from search logs and support, and a check in CI that
fails when a task loses its link or a page loses its index.

**Three things to do, in order:**

1. **Run the golden path.** Keep both versions of `index.md` and the two
   outputs. The "Installation" failure is the clearest way to show a team that
   their words and the readers' words differ.
2. **Build a task list for your home page.** Take the twenty most common search
   queries and support questions, write each as a task with the page that
   answers it, and run the check against your current home page. Count how
   many tasks fail.
3. **Rewrite one landing page and measure it.** Regroup it by intent, add
   descriptions in the readers' words, and compare the share of arrivals who
   search without clicking, for a month before and a month after.

**How to tell it is working.** The task check passes and stays passing as pages
are added. Fewer readers search immediately after landing, and the clicks on
the page spread across the tasks the list predicted. New pages arrive with
their index entry in the same pull request, because the orphan check makes
them.

## Further reading

Each source was opened and checked on 7 December 2026.

- [Complex hierarchies](https://diataxis.fr/complex-hierarchies/), Daniele
  Procida, Diátaxis. Landing pages as contents pages that should read like an
  introduction, the suggestion of about seven items per list, and when to add a
  further level of grouping.
- [Top-level page
  type](https://docs.gitlab.com/development/documentation/topic_types/top_level_page),
  GitLab documentation guidelines. A codified landing page: a brief
  introduction, only the pages one level below in navigation order, an active
  verb title and a description naming three or four features.
- [Documentation topic
  types](https://docs.gitlab.com/development/documentation/topic_types/),
  GitLab documentation guidelines. The rule against pages that are only links,
  and its exception for top-level pages that aid navigation.

## Related

- [Information architecture](information-architecture.md), the structure a landing page is the visible top of
- [Findability](findability.md), the wider problem of readers reaching the right page
- [Search log analysis](search-log-analysis.md), where the readers' words for their tasks come from
- [llms.txt](llms-txt.md), the landing page written for AI agents
- [Diátaxis](diataxis.md), whose four kinds make a useful first set of groups
