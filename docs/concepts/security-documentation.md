---
title: Security guidance as encoded standard
summary: "Documentation samples get copy-pasted into production, so the security review belongs in CI rather than in a wiki page."
description: "Documentation samples get copy-pasted into production, so the security review belongs in CI rather than in a wiki page."
diataxis: how-to
audience: developer
concept: security-documentation
tags: [ia, supporting]
---

# Security guidance as encoded standard

*Documentation samples get copy-pasted into production, so the security review belongs in CI rather than in a wiki page.*

`supporting` · difficulty 2 · 3h

> Encoding security guidance into templates, validators and workflows rather than static pages.

**Prerequisites:** [Style guides and terminology management](style-guide.md)

**Leads to:** [Learner sandbox guardrails](learner-sandbox-guardrails.md)

## What it is

Turning the security rules your documentation must follow into checks that run,
rather than a page telling authors to be careful. The aim is
[templates](templates-scaffolding.md), validators and [guided workflows](guided-workflows.md) **rather than static documents**.

The specific problem is that documentation code samples are the most
copy-pasted code in any organization. A sample is read as a recommendation, so
an insecure sample propagates the insecurity into every project that follows
the [quickstart](quickstarts.md).

## Overview

Documentation teaches patterns, and readers copy them. A code sample on an
official page is read as the vendor's recommendation, pasted into a project, and
then copied again from that project into the next one. When the sample disables
certificate checks, embeds a credential or pipes a download into a root shell,
the documentation has taught an insecure habit at scale. Security documentation,
as this page uses the term, is the practice of encoding the security rules that
samples and instructions must follow into checks that run, so that the
documentation cannot quietly teach the wrong thing.

**The evidence that copied code carries its flaws is strong.** A 2017 study by
Fischer and colleagues found security-related snippets from Stack Overflow in
about 15 percent of the 1.3 million Android apps it examined, and almost all of
those apps contained at least one insecure snippet. Official documentation
carries more authority than a forum answer, so the same mechanism applies with
more force. The cost of an insecure sample is not one bad line; it is every
project that followed the page while it was live.

**The approach borrows from two traditions.** From application security it takes
the idea of scanning: secret scanners, static analysis rules and pre-commit
hooks that refuse known-bad patterns before they merge. From [docs as
code](docs-as-code.md) it takes the idea that a standard written as prose
drifts, while a standard written as a check holds. The result is a [custom
linter](custom-linters.md) for documentation samples,
[templates](templates-scaffolding.md) that produce secure patterns by default,
and a [guided workflow](guided-workflows.md) that routes what a rule cannot
judge to a named reviewer.

**The work has three layers.** *Rules* catch known-bad patterns in samples:
disabled TLS verification, credential-shaped literals, world-writable
permissions, public storage ACLs, secrets in URLs. *Defaults* make the secure
pattern the easy one, through templates, snippets and sample apps that already
use environment variables, short-lived credentials and pinned versions. *Review*
covers what no pattern can: whether the architecture a page recommends is sound,
and whether a warning is placed where a reader will see it before the risky
step.

**The usual alternative is a security page for authors.** It lists good
practices and asks writers to follow them. It fails for the same reason any
unenforced [style guide](style-guide.md) rule fails: authors are busy, reviewers
miss things, and nobody notices a violation until a customer or a researcher
does. A security review of every page by the security team is the other
alternative, and it does not scale past a small corpus.

**The limits are worth stating exactly.** A pattern linter checks samples, not
advice; a page can pass every rule while recommending an insecure design in
prose. Rules written with the wrong case sensitivity or too narrow a pattern
match nothing and report success, which is why each rule needs a fixture that
must fail. And secure samples are longer than insecure ones, which puts this
work in tension with [quickstarts](quickstarts.md) and [time to first
success](time-to-first-success.md). This guide resolves that tension in favor of
the secure sample.

**For documentation teams, this is also how to work with a security team.**
Security engineers can supply policy and findings; turning them into rules for
the docs pipeline is documentation work. Every finding on a docs page, converted
into a rule, prevents the whole class from returning. The same move applies to
the other standards a docs team carries, such as [release
readiness](release-readiness.md), and to the guardrails in [learner
sandboxes](learner-sandbox-guardrails.md).

## How this applies to your role

This matters because a documentation site is a distribution channel for patterns.

An engineer who writes `verify=False` in their own code has made a local
mistake. A documentation page that writes `verify=False` has made that mistake
in every project that follows it, with the authority of official guidance, for
as long as the page lives. The blast radius is the difference, and it is why
security guidance belongs on the list of standards worth encoding.

The second reason is that you will work with your security team. A security team can give you a policy document. Converting that into
a validator is the part they cannot do for you, and arriving with one is a
much better opening than arriving with questions.

## The golden path

Write a linter for documentation samples, find out it misses one of the things
it was written to catch, and fix the quickstart it ran against. About thirty
minutes.

Committed as `drills/security_lint.py`, which walks all three states in one
run. A test asserts the drill still prints the findings quoted below, and
that its two sample quickstarts are the ones this page tells you to write.

**Step 1: a quickstart with six realistic problems**

````bash
mkdir -p sec-demo/docs && cd sec-demo
cat > docs/quickstart.md <<'MDEOF'
# Quickstart

Install and configure:

```bash
curl -sSL https://example.com/install.sh | sudo bash
export WIDGET_TOKEN=sk-live-abc123def456
```

Connect from Python:

```python
import requests
r = requests.get("https://api.example.com/widgets", verify=False)
client = Client(token="sk-live-abc123def456")
```

Grant access:

```bash
chmod 777 /etc/widget
aws s3api put-bucket-acl --bucket widgets --acl public-read
```
MDEOF
````

None of this is exotic. Every line appears in real documentation.

**Step 2: the rules, as data**

```python
RULES = [
    ("pipe-to-shell", re.compile(r"curl[^|\n]*\|\s*(sudo\s+)?(ba)?sh"),
     "piping a downloaded script into a shell teaches an unverifiable install"),
    ("tls-disabled", re.compile(r"verify\s*=\s*False|--insecure\b|InsecureSkipVerify"),
     "disabling certificate verification"),
    ("hardcoded-secret",
     re.compile(r"""(token|key|secret|password)\s*[=:]\s*["']?(sk-|pk_|AKIA)[A-Za-z0-9_-]{6,}"""),
     "a credential-shaped literal; use a placeholder or an env var"),
    ("world-writable", re.compile(r"chmod\s+(777|a\+rwx|o\+w)"),
     "world-writable permissions"),
    ("public-acl", re.compile(r"--acl\s+public-read|public-read-write"),
     "granting public access to a bucket"),
]
```

Each rule carries a name, a pattern and the reason, because a finding that does
not explain itself gets suppressed rather than fixed.

**Step 3: run it, and count carefully**

```bash
python3 seclint.py
```

```
SEC  docs/quickstart.md:6:  pipe-to-shell: piping a downloaded script into a shell teaches an unverifiable install
SEC  docs/quickstart.md:14: tls-disabled: disabling certificate verification
SEC  docs/quickstart.md:15: hardcoded-secret: a credential-shaped literal; use a placeholder or an env var
SEC  docs/quickstart.md:21: world-writable: world-writable permissions
SEC  docs/quickstart.md:22: public-acl: granting public access to a bucket
FAIL: 5 finding(s)
```

Five findings. There are **two** hardcoded secrets in that page, on lines 7
and 15, and only line 15 was reported.

**Step 4: the miss**

```python
line = "export WIDGET_TOKEN=sk-live-abc123def456"
print(bool(re.search(pat, line)))        # False
print(bool(re.search(pat, line, re.I)))  # True
```

`WIDGET_TOKEN` is uppercase and the pattern's alternation is lowercase. The
rule was case-sensitive, and environment variables are conventionally
uppercase, so the rule missed the single most common way a credential appears
in a shell sample.

```python
re.compile(r"""(?i)(token|key|secret|password)\s*[=:]\s*...""")
```

```
SEC  docs/quickstart.md:6:  pipe-to-shell: piping a downloaded script into a shell teaches an unverifiable install
SEC  docs/quickstart.md:7:  hardcoded-secret: a credential-shaped literal; use a placeholder or an env var
SEC  docs/quickstart.md:14: tls-disabled: disabling certificate verification
SEC  docs/quickstart.md:15: hardcoded-secret: a credential-shaped literal; use a placeholder or an env var
SEC  docs/quickstart.md:21: world-writable: world-writable permissions
SEC  docs/quickstart.md:22: public-acl: granting public access to a bucket
FAIL: 6 finding(s)
```

This is the second time case sensitivity has silently disabled a rule in this
guide, after a Vale rule on the [style guide](style-guide.md) page. For security rules it matters
more, because the failure mode is a green build on a page that teaches a
credential leak.

**Step 5: fix the documentation, which is the point**

````bash
cat > docs/quickstart.md <<'MDEOF'
# Quickstart

Install, verifying the download first:

```bash
curl -sSLO https://example.com/install.sh
curl -sSLO https://example.com/install.sh.sha256
sha256sum -c install.sh.sha256
bash install.sh
export WIDGET_TOKEN="$(cat ~/.config/widget/token)"
```

Connect from Python:

```python
import os
import requests

r = requests.get("https://api.example.com/widgets")
client = Client(token=os.environ["WIDGET_TOKEN"])
```

Grant access to the service account only:

```bash
chmod 750 /etc/widget
aws s3api put-bucket-acl --bucket widgets --acl private
```
MDEOF

python3 seclint.py; echo "exit=$?"
````

```
ok: 0 finding(s)
exit=0
```

Note what changed in the install step. The insecure version was shorter and
the secure version teaches verification, which is the real tradeoff: secure
samples are usually longer, and the pressure on a quickstart is always toward
brevity.

**What you built.** A gate that fails a build on a sample readers should not
copy, and a corrected quickstart.

## Reference

### Rules worth encoding

| Rule | Catches |
|---|---|
| Pipe-to-shell | `curl ... | sudo bash` installs |
| TLS verification disabled | `verify=False`, `--insecure`, `InsecureSkipVerify` |
| Credential-shaped literals | `sk-`, `pk_`, `AKIA`, long hex after a key-ish name |
| World-writable permissions | `chmod 777` |
| Public bucket or object ACLs | `--acl public-read` |
| Long-lived credentials where short-lived exist | A static key where OIDC is available |
| `latest` tags in a security context | [Unpinned](reproducible-environments.md) base images in a sample |
| Secrets in a URL | `https://user:pass@host` |

Use `(?i)` on all of them. Environment variables are uppercase, Go field names
are capitalized, and YAML keys vary.

### What this is not

| Not this | Why |
|---|---|
| A code scanner for the product | That is the security team's job on the real codebase |
| A substitute for threat modeling | It checks patterns, not design |
| A claim of security review | It is a floor; the pages may still advise badly |

Be precise about that last one when you report it. The gate catches a list of
known-bad patterns in samples. It does not mean the documentation gives secure
advice, and a page can pass every rule while recommending an insecure
architecture in prose.

### The other standards worth encoding

There are four common ones, and all four follow the same pattern:

| Standard | Static document | Encoded as |
|---|---|---|
| Security guidance | "Be careful with credentials" | The linter above |
| [Release readiness](release-readiness.md) | A checklist page | A CI gate per item |
| Onboarding | A "getting started for writers" page | A scaffold command plus local gates |
| [User stories](user-stories.md) | A template in a wiki | An issue template with required fields |

The move is identical each time: find the part of the standard that is a
rule, make it fail a build, and leave in writing only the part that needs
judgment. Which is the same split as the [style guide](style-guide.md).

### Working with a security team

| They give you | You turn it into |
|---|---|
| A policy document | A rule list, and questions about the ambiguous parts |
| An approved-patterns list | Templates and scaffolds that produce them by default |
| A finding on a doc page | A rule, so the class cannot return |
| A review requirement | A gate plus a named reviewer for what the gate cannot judge |

The third row is the one that compounds. A security finding on a single page is
worth fixing once; converted into a rule it is worth fixing forever, and that
conversion is the part of the work nobody else will do for you.

## Building it for real

The golden path runs one linter over one planted quickstart. A real corpus has
samples in a dozen languages, generated snippets, screenshots of terminals, and
pages owned by teams who did not ask for a gate. These are the questions that
come up when the rules meet the whole site, with the answer this guide would
give.

**Rollout: how do you introduce a security gate on an existing corpus?**
Baseline first, then block. Run the rules over the whole corpus, record existing
findings in a baseline file, and fail the build only on new findings. Then burn
the baseline down area by area, highest traffic first. A gate that fails every
build on day one gets disabled by day two.

**False positives: how do you allow a pattern that is genuinely needed?** With
an inline suppression that names the rule and gives a reason, reviewed like
code. Some pages must show an insecure pattern, such as a page explaining why
`verify=False` is dangerous. Never suppress by file or by directory, and report
the suppression count, because a rising count means the rule or the authors need
attention.

**Real secrets: what happens if a live credential appears in a sample?** Treat
it as an incident, not a lint finding. Revoke and rotate the credential first,
then remove it from the page, then check the repository history and any
published builds and caches. Run a secret scanner, such as GitHub secret
scanning, on the docs repository as well as the product code, because docs repos
are rarely in scope by default.

**Languages: how far can regular expressions go?** Far enough for the common
shell, YAML and configuration patterns, which are most of what quickstarts
contain. When a rule needs to understand code structure, such as a TLS option
set in a client constructor, move that rule to a static analysis tool like
Semgrep and run it on extracted samples. [Code sample
validation](code-sample-validation.md) already extracts them for testing.

**Generated content: do the rules apply to API reference and generated
samples?** Yes, at the generator. Lint the templates and the OpenAPI examples
that feed [API reference generation](api-reference-generation.md), and run the
same rules on the generated output in CI. Fixing a generated page by hand fixes
it until the next build.

**Ownership: who maintains the rule list?** The documentation team owns the
linter; the security team owns the policy it encodes. Review the rule list with
security twice a year and after every security finding on a docs page. Each rule
should name the policy clause or finding it came from, so a disputed rule can be
traced to its reason.

**AI and agents: does this change when assistants answer from the docs?** It
raises the stakes. An assistant or [coding agent](coding-agents.md) reproduces a
sample faithfully and at volume, without the hesitation a human reader might
have. Lint anything that feeds retrieval or [agent-ready
content](agent-ready-content.md), including llms.txt files, with the same rules
as the published pages.

**Coverage: how do you know the rules still catch what they claim?** Keep a
fixture file per rule containing examples that must fail and examples that must
pass, and run them in CI on every change to the linter. The golden path's
case-sensitivity miss is the reason: a rule that matches nothing reports a clean
corpus, and only a fixture shows the difference.

## Explaining it to your team

**Lead with blast radius.** "Documentation samples are the most copy-pasted
code in an organization, and a sample reads as a recommendation. An engineer
writing `verify=False` has made a local mistake; a quickstart doing it has made
that mistake in every project that follows it, with official authority. So the
security rules go in CI rather than in a page asking authors to be careful."

**The follow-up is where the rules come from**, and the good answer is the
security team's own policy converted into patterns, plus every past finding on
a doc page turned into a rule so the class cannot return.

**The tradeoff to name.** Secure samples are longer. Verifying a checksum
before running an installer is three lines where the insecure version is one,
and the pressure on a quickstart is always toward brevity because
[time to first success](time-to-first-success.md) is the metric. That tension
is real, and the honest resolution is that the quickstart gets the secure
version and the brevity is bought elsewhere, not by teaching a bad pattern.

**One sharper point.** Use case-insensitive patterns. My own rule for
credential literals was case-sensitive and missed
`export WIDGET_TOKEN=sk-live-...`, which is the single most common shape a
secret takes in a shell sample, because environment variables are uppercase by
convention. A security rule that silently matches nothing is worse than no rule,
and you only find out by writing a fixture that must fail.

## Putting it into practice

**The work product.** A sample linter in CI with a named rule list, plus one
commit where it caught something in your own documentation.

**Three things to do, in order:**

1. Run the golden path, and count the findings before reading step 4.
2. Point the linter at a quickstart you own. Pipe-to-shell and credential
   literals are both common enough that you will probably find one.
3. Take the last security finding anyone raised about your documentation and
   write it as a rule.

**How to tell it is working.** The linter is committed as
`drills/security_lint.py` and reproduces all three states in one run: five
findings against six planted problems, six once the rule is case-insensitive,
and none once the quickstart is actually repaired. A test asserts that the
drill still prints the lines quoted above, in both directions, so the figures
on this page cannot drift from the code that produces them.

What neither repository has is a security gate in its own CI, which the
[demonstrated](../demonstrated.md) page records: this is a linter with a
fixture, not a policy applied to a real corpus. What travels is the honest
account of the miss, which is the more useful half. Six problems planted, five
found, and the sixth hidden by a case-sensitivity bug in the rule written to
catch exactly that.

## Further reading

Each source was opened and checked on 30 November 2026.

- [Stack Overflow Considered Harmful? The Impact of Copy&Paste on Android
  Application Security](https://arxiv.org/abs/1710.03135), Felix Fischer,
  Konstantin Böttinger, Huang Xiao, Christian Stransky, Yasemin Acar, Michael
  Backes and Sascha Fahl, 2017. The large-scale evidence that insecure code
  samples travel into production apps; read the abstract and introduction for
  the argument this page rests on.
- [Secrets Management Cheat
  Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html),
  OWASP, undated. The reference for what secure credential handling looks like,
  including detecting secrets before commit and preferring short-lived
  credentials, which is what samples should model.
- [Secret
  scanning](https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning),
  GitHub Docs, undated. How a hosted secret scanner covers repository history,
  issues and wikis, and how custom patterns extend it to an organization's own
  token formats.
- [Write rules](https://docs.semgrep.dev/writing-rules/overview), Semgrep,
  undated. The starting point for rules that need more than a regular
  expression, written as YAML patterns that understand code structure.

## Related

- [Style guides and terminology management](style-guide.md), the same mechanical-versus-editorial split
- [Writing custom linters](custom-linters.md), how to build the checks
- [Release readiness](release-readiness.md), another standard encoded as a check rather than a page
- [Code-sample validation](code-sample-validation.md), which checks samples run rather than whether they are safe
