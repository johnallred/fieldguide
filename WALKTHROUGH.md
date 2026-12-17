# A walkthrough of the code

This is a guided tour of how fieldguide works, for someone who has opened the
repository and wants to know where to look first. It does not cover every file.
It stops at the files that hold the design and, in each one, at the few lines
that show how it works.

Every code excerpt below is copied from the file it names, and the link takes
you to the line where it starts. `tests/test_walkthrough.py` checks each
excerpt against its file and line, so if the code moves, the test fails until
this tour is updated.

## How fieldguide works, in one paragraph

The curriculum is data. `concepts.yaml` lists every concept, its prerequisites
and the learning paths through them. A small Python package, `fieldguide`,
reads that file and does three things with it: it **checks** that the registry
and the pages in `docs/` agree, it **generates** the pages that can be derived
from the registry (coverage, paths, the study plan), and it **scaffolds** new
concept pages so they start in the right shape. MkDocs turns `docs/` into the
published site. A CI workflow runs every check on each change and deploys only
when all of them pass. Around that core sit drills (scripts that reproduce the
figures the pages quote) and tests that hold the prose to the code.

## The folders

```text
concepts.yaml          the registry: concepts, prerequisites, learning paths
demonstrations.yaml    which concepts are shown working in a companion repo
terms.yaml             wording that names a concept, and items with no page
src/fieldguide/        the package: registry, checks, generators, CLI, search
evals/                 questions the guide should answer, for the retrieval score
docs/                  the site source
  concepts/            one hand-written page per concept
  paths/               generated: one page per learning path
  explanation/         how and why the guide is built this way
drills/                scripts behind the measurements the pages quote
scripts/               cold start, crawl, accessibility, freshness, prepublication
tests/                 unit tests, and tests that keep prose and code in step
.github/workflows/     the gates on every change, and the weekly freshness run
```

The tour starts with the data, moves to the code that reads it, and ends with
the machinery that keeps both honest.

## Stop 1: the registry is the curriculum

Open `concepts.yaml` and scroll past the header comments to the first
concepts. Each concept is a small record. This is Diátaxis:

[`concepts.yaml`, line 76](concepts.yaml#L76)

```yaml
  - id: diataxis
    name: Diátaxis
    category: ia
    tier: core
    difficulty: 1
    time: 2h
    prerequisites: [information-architecture]
    in_practice:
      - "Deciding whether a page is a tutorial, a how-to, reference or explanation, and keeping it to one of them."
    status: complete
```

Notice three things. `prerequisites` makes the curriculum a graph, not a list.
`in_practice` names the real work that needs the concept, and the code refuses
a concept without one. And `status` says whether a page has been written, which
the checks below hold the page to. At the bottom of the file, `paths:` lists
the learning paths as ordered lists of these ids. Everything else on the site
is computed from this one file.

## Stop 2: what the checks exist to prevent

Now open `src/fieldguide/registry.py`. Read the module docstring before any
code, because it states the design:

[`src/fieldguide/registry.py`, line 9](src/fieldguide/registry.py#L9)

```text
| The lie | What catches it |
|---|---|
| "covered" when no page exists | `missing_pages` |
| a page nobody planned, outside the model | `orphan_pages` |
| a concept marked `complete` that is a stub | `understuffed` |
| a learning path that teaches B before A | `path_order_violations` |
| a prerequisite chain that cannot be followed | `cycles` |
| a concept with no statement of the work behind it | schema validation |
```

Each row is a way a curriculum can claim more than it has, and each has a named
check. Keep this table in mind: the rest of the file is the implementation of
it.

A little further down is the page contract, the ten sections every concept page
must have, in this order:

[`src/fieldguide/registry.py`, line 82](src/fieldguide/registry.py#L82)

```python
REQUIRED_SECTIONS = (
    "What it is",
    "Overview",
    "How this applies to your role",
    "The golden path",
    "Reference",
    "Building it for real",
    "Explaining it to your team",
    "Putting it into practice",
    "Further reading",
    "Related",
)
```

## Stop 3: loading the registry

`load_registry` turns the YAML into frozen dataclasses and rejects anything
inconsistent before any page is looked at. The part worth reading is where it
resolves references:

[`src/fieldguide/registry.py`, line 441](src/fieldguide/registry.py#L441)

```python
        for prerequisite in concept.prerequisites:
            if prerequisite not in seen:
                raise RegistryError(
                    f"{concept.id}: prerequisite {prerequisite!r} is not a concept"
                )
            if prerequisite == concept.id:
                raise RegistryError(f"{concept.id}: concept is its own prerequisite")
```

A typo in a prerequisite fails the build with the concept's name in the
message, rather than producing a broken link on the site. The function ends by
looking for cycles, because a cycle tells a reader to learn A before B and B
before A:

[`src/fieldguide/registry.py`, line 481](src/fieldguide/registry.py#L481)

```python
    cycles = find_cycles(registry)
    if cycles:
        raise RegistryError(
            "prerequisite cycle: " + " -> ".join(cycles[0]) + ". "
            "A cycle means no reader can start, so it is an error rather than a warning."
        )
```

## Stop 4: checking the registry against the pages

`validate_against_tree`, near the end of the same file, is where the registry
meets `docs/`. For each concept it opens the page and checks the contract. The
check for learning paths is the one to look at, because it is the least
obvious:

[`src/fieldguide/registry.py`, line 759](src/fieldguide/registry.py#L759)

```python
    for learning_path in registry.paths:
        seen: set[str] = set()
        for concept_id in learning_path.concepts:
            for prerequisite in by_id[concept_id].prerequisites:
                # A prerequisite outside the path is fine: a path is a route
                # through a subset, not a closure. Teaching one *after* the
                # concept that needs it is not.
                if prerequisite in learning_path.concepts and prerequisite not in seen:
```

A path may skip prerequisites it does not teach, but it may not teach a
concept before one it does teach. That is the difference between a route and a
mistake, and it is checked on every change.

## Stop 5: the command line

`src/fieldguide/cli.py` wires all of this into commands: `check`, `build`,
`new`, `status`, `audit`, `release-check`, `render` and `llms`. Open
`cmd_build`. It starts by listing every page it generates:

[`src/fieldguide/cli.py`, line 271](src/fieldguide/cli.py#L271)

```python
    targets: dict[Path, str] = {
        args.docs / "coverage.md": coverage_page(registry),
        args.docs / "study-plan.md": study_plan_page(registry),
        args.docs / "paths" / "index.md": paths_index_page(registry),
        args.docs / "demonstrated.md": demonstrated_page(
            registry, load_demonstrations(args.demos, registry)
        ),
    }
```

Then, at the end, the same function has a `--check` mode:

[`src/fieldguide/cli.py`, line 326](src/fieldguide/cli.py#L326)

```python
    if args.check:
        if stale:
            print("FAIL: generated pages are out of date:", file=sys.stderr)
            for path in stale:
                print(f"  {path}", file=sys.stderr)
            print("\nRun `fieldguide build` and commit the result.", file=sys.stderr)
            return 1
```

This pattern recurs across the repository: anything generated is committed,
and CI regenerates it and fails if the result differs. Generated pages cannot
drift from the registry, because a drifted one fails the build.

## Stop 6: generating a learning path

The generators live in `src/fieldguide/generate.py`. `path_page` renders one
learning path, and it shows what generation buys beyond saving typing:

[`src/fieldguide/generate.py`, line 303](src/fieldguide/generate.py#L303)

```python
    assumed: list[str] = []
    for concept_id in learning_path.concepts:
        for prerequisite in by_id[concept_id].prerequisites:
            if prerequisite not in learning_path.concepts and prerequisite not in assumed:
                assumed.append(prerequisite)
```

Because the path is data, the page can compute what a reader must already know
before step 1 and say so at the top. A hand-written path page would have to
work that out by hand and keep it right as the registry changes.

## Stop 7: scaffolding a new page

When a new concept is added to the registry, `fieldguide new <id>` writes its
page. The idea is in the docstring of `src/fieldguide/scaffold.py`:

[`src/fieldguide/scaffold.py`, line 8](src/fieldguide/scaffold.py#L8)

```python
So the contract ships as a generator. `fieldguide new <concept-id>` reads the
concept out of the registry and writes a page with its ten headings, its front
matter, its prerequisites already cross-linked, and the line naming the work
that needs it already in place.
```

The checks in Stop 4 say what a page must have; the scaffold makes having it
the easiest path. A test scaffolds every concept in the registry and runs the
result through the same contract check.

## Stop 8: the release checklist as code

`src/fieldguide/release.py` implements `fieldguide release-check`, a named
checklist run before a release. Each step is a function registered with a
decorator, so the list of steps is the code itself:

[`src/fieldguide/release.py`, line 83](src/fieldguide/release.py#L83)

```python
def step(name: str) -> Callable[[Callable[[Context], str]], Step]:
    """Register a workflow step under a name that reads like a checklist item."""

    def decorate(function: Callable[[Context], str]) -> Step:
        function.step_name = name  # type: ignore[attr-defined]
        STEPS.append(function)  # type: ignore[arg-type]
        return function  # type: ignore[return-value]
```

The design decision is in one line further down:

[`src/fieldguide/release.py`, line 245](src/fieldguide/release.py#L245)

```python
GATES: frozenset[str] = frozenset({"the registry parses"})
```

Only one step stops the run when it fails, because every other step can run
without the others. So a release with three problems reports all three at once
instead of one per attempt.

## Stop 9: claims about the companion repositories

`demonstrations.yaml` records which concepts are shown working in docpack or
coldlab, down to the file. `src/fieldguide/demos.py` loads it and refuses to
let a concept go undecided. A concept with no demonstration must carry one of
these reasons:

[`src/fieldguide/demos.py`, line 68](src/fieldguide/demos.py#L68)

```python
TRIAGE_REASONS = {
    "planned": "demonstrable, and on the backlog to build",
    "declined": "demonstrating it would mean adopting a tool or process this project does not need",
    "needs-organization": "the evidence is a process, a conversation or a decision in someone else's repository",
    "blocked": "needs a model, weights or hardware this environment does not have",
}
```

The generated `docs/demonstrated.md` publishes both halves: what is shown
working, and why the rest is not.

The notes in that file go stale when the code they describe changes, so
`scripts/freshness.py` compares each note's date with its file's last commit,
every week, and keeps one GitHub issue listing the notes to reread. A note
that has been reread gets a `reviewed:` date:

[`scripts/freshness.py`, line 50](scripts/freshness.py#L50)

```python
REVIEWED = re.compile(r"^    note: .*\n    reviewed: (\d{4}-\d{2}-\d{2})$", re.M)
```

## Stop 10: the gates in CI

Open `.github/workflows/gates.yml`. The jobs run in parallel, and the site is
built only when all of them pass:

[`.github/workflows/gates.yml`, line 204](.github/workflows/gates.yml#L204)

```yaml
  pages:
    name: Build the site
    needs: [curriculum, site, release, coldstart, drills]
```

The cold start job is worth a look, because it tests the README rather than the
code:

[`.github/workflows/gates.yml`, line 110](.github/workflows/gates.yml#L110)

```yaml
      # No install step on purpose. The script builds its own environment, and
      # a dependency installed here would be one the reader does not have.
      - name: The README quick start runs from an empty environment
        run: python3 scripts/coldstart.py
```

`scripts/coldstart.py` reads the commands out of the README's quick start,
copies the repository into an empty directory with a fresh virtual
environment, and runs them one by one:

[`scripts/coldstart.py`, line 74](scripts/coldstart.py#L74)

```python
def quick_start(readme: str) -> list[Step]:
    """The commands in the first fenced block under '## Quick start'."""
```

If the README tells a reader to run something that does not work from a clean
start, the build fails.

## Stop 11: figures a reader can check

Many concept pages quote measurements. The scripts that produce them are in
`drills/`, and `tests/test_drills.py` runs each drill and checks that it still
prints the lines its page quotes:

[`tests/test_drills.py`, line 605](tests/test_drills.py#L605)

```python
    for line in lines:
        assert line in result.stdout, (
            f"{name} no longer prints a line {page} quotes:\n  {line!r}\n"
            f"--- its output ---\n{result.stdout}"
        )
```

So a figure on a page is either reproduced by a script on every change or it
fails the build.

## Stop 12: tests that read the prose

The last stop is the idea that runs through `tests/`: many tests check the
documentation, not just the code. `tests/test_readme_claims.py` checks the
README's numbers. `tests/test_list_links.py` checks that a list that links some
of its items links all of them that have pages. `tests/test_registry.py` checks
sentence lengths, labels and corpus counts across every page. And
`tests/test_walkthrough.py` checks this file.

## Stop 13: the guide as data for machines

`src/fieldguide/pack.py` turns the guide into one record per section, and the
point is what each record carries beyond its text. The registry knows things
the pages do not say about themselves, so every chunk from a concept page gets
the concept's tier, category, prerequisites, learning paths and demonstration
extent:

[`src/fieldguide/pack.py`, line 259](src/fieldguide/pack.py#L259)

```python
        base.update(concepts[cid])
```

`src/fieldguide/retrieve.py` searches those records, and three things use it:
`fieldguide search`, `fieldguide eval`, and the MCP server an agent talks to.
Sharing one retriever is what makes the evaluation honest, because the score
it prints is the score of the code the agent queries:

[`src/fieldguide/mcp_server.py`, line 166](src/fieldguide/mcp_server.py#L166)

```python
        hits = self.index.search(query, limit=limit, **filters)
```

`evals/golden.yaml` holds the questions and the floors CI enforces. The first
run's scores are in the README, including the ones that are not flattering.

## Where to go next

- `docs/explanation/why-a-registry.md` explains why the curriculum is data.
- `docs/explanation/the-page-contract.md` explains each of the ten sections.
- `docs/explanation/pipeline.md` shows the CI workflow as a diagram, generated
  from `gates.yml`.
- `README.md` has the quick start that Stop 10 tests.
