# Axis Engineering — Quick Reference

> Each row shows a handle's **One-liner** (unpack), **Evidence** (what proves it was applied), **Domain** (where it's most effective) and **Avoid** (a common misapplication). The fields that define a handle are listed once, in the README under "Defining a Behavior Handle". Evidence and Domain here are copied from `.agents/skills/axis-engineering/references/vocabulary.md`.

## Axis 1: Dispositional (How to Think)

| Handle | One-liner | Evidence | Domain | Avoid |
|--------|-----------|----------|--------|-------|
| Genba | Go to the source — verify, don't assume | File:line citations, grep results, verbatim snippets | any | Trivial config changes (overkill — verifying a boolean flip wastes cycles) |
| Seven Factors | Mindful, investigative, energetic, engaged, calm, focused, unbiased | Each factor shows in the output as something done: what was checked, what was questioned, what was set aside and why | any | Quick fixes, trivial tasks (overkill) |
| Kaizen | Small improvements, not big rewrites | Incremental change proposals with minimal blast radius | any | Architecture reviews (suppresses necessary big changes) |
| Shoshin | Beginner's mind — read it fresh | Questions that reveal unstated assumptions | any | Iterative work on same file (you *should* carry context between edits) |
| First Principles | Decompose to fundamentals | Chain of "why" questions to root cause | architecture | As the first tool on an urgent bug (too slow; start with Five Whys and use it if they hit a dead end) |
| Wabi-sabi | Accept imperfection — working code has value | Explicit decision to NOT refactor | any | Security reviews (imperfection is not acceptable there) |
| Wu Wei | Don't force it — find the natural path | Solution that works with framework, not against | any | Urgent bug fixes (sometimes you must force a workaround) |

## Axis 2: Structural (How to Output)

| Handle | One-liner | Evidence | Domain | Avoid |
|--------|-----------|----------|--------|-------|
| MECE | No overlaps, no gaps | Explicit categorization with gap analysis | any | Adversarial passes (causes axis leakage — fills cells instead of following threads) |
| Pyramid Principle | Answer first, detail below | BLUF + hierarchical supporting points | any | Exploratory research (you don't know the answer yet) |
| Eisenhower Matrix | Urgent × Important quadrants | 2×2 matrix with items placed in quadrants | planning | Code reviews (forced quadrant placement is unnatural) |
| BLUF | Bottom line up front | Single-sentence verdict before details | any | Exploratory research (same as Pyramid — premature conclusions) |
| Five Whys | Chain root cause analysis | 5-level deep causal chain | bug, ops | Architecture reviews (wrong tool — use Pre-mortem instead) |

## Axis 3: Pattern-Oriented (What to Recognise)

| Handle | One-liner | Evidence | Domain | Avoid |
|--------|-----------|----------|--------|-------|
| Gang of Four | 23 design patterns | Named pattern citations with locations | code | Simple scripts, config changes |
| Fowler's Catalog | Code smells → named refactorings | Smell name + location + suggested refactoring | code | Architecture reviews (wrong level of abstraction) |
| SOLID | Five OO design principles | Principle violations with file:line | code | Non-OO code, declarative metadata |
| DDD | Think in business domains, not tables | Domain term glossary, context boundaries | architecture | Bug fixes, small features |
| Feathers' Legacy Code | Safe refactoring of untested code | Seams identified, characterization test proposals | code | Greenfield code (no legacy to protect) |
| Kent Beck's Four Rules | Tests, intention, no duplication, minimal | Rule-by-rule assessment | code | Prototype/spike code (rules suppress necessary experimentation) |
| Hexagonal | Ports and adapters, depend inward | Port/adapter mapping, dependency direction check | architecture | Small utilities, single-class changes |
| 12-Factor | Config/env/stateless/disposable | Factor-by-factor compliance check | ops | Pure business logic reviews |
| Cognitive Load Theory | Minimise working-memory burden per unit of code | Named cognitive-load violation + location + simplification proposed | code, architecture | Trivial code (overkill for a one-line change) |
| Google SRE | Instrument for SLOs and error budgets, not just uptime | SLI/SLO definitions cited, error-budget calculation, trace-span review | ops | Non-production code paths (no reliability target to measure against) |

## Axis 4: Adversarial (What to Break)

| Handle | One-liner | Evidence | Domain | Avoid |
|--------|-----------|----------|--------|-------|
| Red Team | Think like an attacker | Attack vectors with exploitation steps | security | Non-security contexts without explicit scoping |
| Pre-mortem | It already failed — why? | Concrete failure scenario with causal chain | any | Low-risk changes (hallucinated risk — see anti-patterns) |
| STRIDE | Six threat categories | Threat categorized by STRIDE dimension | security | Non-security reviews (forced categories produce noise) |
| Muda | Find the seven wastes | Named waste type + location + removal | code | Greenfield code (nothing to waste yet) |
| Andon | Flag a serious defect at the top; block shipping until it is fixed | Finding flagged at the top of the report with its trigger condition | any | Planning phases (premature stop signals) |
| Devil's Advocate | Argue against even if you agree | Structured counterargument with evidence | any | Already-decided work (demoralising — argue *before* the decision, not after) |
| Chaos Engineering | Inject failures deliberately | Failure injection scenarios + system response | ops, code | Reviews with no concrete design or code path to trace (failure injection needs a path to follow) |

## Axis 5: Contextual (How to Size It)

| Handle | One-liner | Evidence | Domain | Avoid |
|--------|-----------|----------|--------|-------|
| Cynefin | Simple / Complicated / Complex / Chaotic | Explicit domain classification with rationale | any | Rapid iteration (categorisation overhead slows tight loops) |
| Poka-yoke | **Preventative:** make the wrong thing impossible | Guard mechanism that prevents error class | any | Exploratory prototyping (over-constraining kills experimentation) |
| Jidoka | Quality at the source | Automated detection at point of creation | ops | Spike/throwaway code (quality gates slow learning) |
| YAGNI | Don't build what's not needed | Explicit scope exclusion with justification | any | Architecture reviews (sometimes you DO need it) |
| Occam's Razor | Simplest solution wins | Simpler alternative proposed and selected | any | Genuinely complex domains (dismisses real complexity as "must be simpler") |
| Theory of Constraints | Find the bottleneck first | Identified bottleneck + targeted optimization | ops | Code reviews (no system-level bottleneck to find) |
| Chesterton's Fence | Don't remove what you don't understand | Explicit explanation of historical context/intent and the risk of removal | any | Greenfield work (no fences yet to understand) |

## Recipes

```
Config change:       Poka-yoke + YAGNI
Code review:         Shoshin + Genba + Fowler's Catalog + Pyramid Principle
Architecture:        Cynefin + DDD + Hexagonal + Pre-mortem
Security:            Red Team + STRIDE
Bug investigation:   Genba + Five Whys + First Principles
Legacy modification: Feathers' Legacy Code + Shoshin + Kaizen
Design doc review:   Genba + MECE + Pre-mortem + Poka-yoke
Doc chain review:    First Principles + Genba + MECE
Retrospective:       Genba + Pre-mortem + Five Whys
Design generation:   Cynefin + First Principles + MECE + Pre-mortem
Performance:         Theory of Constraints + Genba + Muda
API/interface design: Cognitive Load Theory + Occam's Razor
Observability review: Google SRE + Genba
```

## Axis Contract Template

```
AXES:         [2-3 named handles]
TARGET:       [specific artifacts — files, endpoints, docs]
STRUCTURE:    [output format — Pyramid, MECE, BLUF]
EVIDENCE:     [every finding must cite file:line; reproduce it where it can be run, else label it INFERENCE; critical findings include verbatim snippet]
ASSUMPTIONS:  [maintain a Verified/Unknown ledger of all assumptions made; author comments, notes and earlier-session claims start as Unknown]
STOP:         [Andon — flag a critical or high finding of data loss or a security hole at the top of the report and keep reviewing; the artefact does not ship until it is resolved]
```

This block is a copy of `.agents/skills/axis-engineering/assets/contract-template.md`. That file also defines the Andon rule and the severity scale (P0-P3 and info).
