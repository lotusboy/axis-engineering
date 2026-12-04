# Axis Engineering

> Created by **Steven Loftus** (2026) — Licensed under [CC BY 4.0](LICENSE)

**Axis Engineering is the practice of refusing the first plausible answer until the alternatives have been seen.** It is a prompt methodology for choosing *how* AI approaches a task, not just *what* it outputs.

It does this by applying a small number of named "behavior handles" (e.g. Genba, Pre-mortem, MECE) that are meant to act as compact cues to reasoning patterns the model already holds. The idea: you are not teaching the AI; you are choosing which of its existing methods to emphasise. The protocols (Triangle, Prism, Two-Pass) and the cross-cutting Seesaw diagnostic are different ways of doing the one core thing: refusing premature commitment until the solution space has been surfaced.

**Where Axis stands now (December 2026).** Axis was written in early 2026 as a way to steer AI code reviews and organise their results. Controlled tests on current models (Claude Opus 5.5 and Sonnet 5.5) found that a plain "review this code" prompt finds about as many real issues as the Axis prompts. That held on a small library with planted defects ([experiments/2026-12-handles-vs-plain](experiments/2026-12-handles-vs-plain/README.md)) and on two real production codebases ([experiments/2026-12-real-code](experiments/2026-12-real-code/README.md)). Handle names did no better than the same instructions in plain words, and Two-Pass did about as well as any two reviews merged. Reviewing twice and merging is the one thing that helped: it found more on Sonnet 5.5 at low effort, and on one of the two real codebases it pointed the same way (the ranges touched; on the lenient count they did not overlap). Model improvement is one possible reason Axis adds little today, but it is not established: the only earlier test with a plain-prompt control (March 2026, Claude Opus 4.6, one run each) also had the bare prompt ahead of the Axis single pass, at about 17 findings against 12. In our view Axis remains a useful shared vocabulary and review routine; note that the tests gave the bare prompt the same output format (severity, file:line, evidence), so that format is not something only Axis provides. You do not need Axis to get a good review from a current model. Triangle and Seesaw have not been tested against a plain prompt, and the published tests cover code review only.

## Get Started

### Try it now (60 seconds)

Add this to your next code review prompt:

```
Approach with Genba and Chaos Engineering.
Cite file:line for every finding.
Before approving, run a Pre-mortem.
```

You should see:
- Specific `file:line` issues instead of general advice
- Failure scenarios instead of surface-level suggestions
- Concrete risks tied to runtime behavior

### Zero setup (copy/paste)

If you don't want to embed anything yet, just prepend this to any prompt:

```
Approach with Genba and Pre-mortem. 
Cite file:line for findings. 
Use Pyramid Principle.
Maintain an Assumption Ledger (Verified/Unknown).
```

### Embed in your project (5 minutes)

This is the recommended path for teams. Once embedded, the AI selects and applies handles automatically on reviews, designs and bug investigations — nobody needs to memorise the vocabulary.

#### Option A: Agent Skills format (Cursor, Devin Desktop (formerly Windsurf/Cascade), OpenAI Codex, GitHub Copilot)

Install as a skill that agents can load automatically:

```bash
# One-line install (open standard path — detected by Cursor, Devin Desktop, Codex, Copilot)
curl -sL https://raw.githubusercontent.com/lotusboy/axis-engineering/main/install-skill.sh | bash
```

The installer writes to `.agents/skills/` — the [open standard](https://agentskills.io) cross-vendor path. Most agents (Cursor, Devin Desktop — formerly Windsurf/Cascade — OpenAI Codex, GitHub Copilot) scan this path automatically. When the installer runs inside Claude Code, it detects that and writes to `.claude/skills/` instead.

The installer is the one supported install route. It fetches every file the skill needs, not only `SKILL.md`. To update, run it again. A re-install overwrites the skill's files. It does not delete a file that was removed upstream, so delete the skill folder first if you want an exact copy. If a download fails, the installer stops and leaves the existing skill unchanged.

**Claude Code users:** Anthropic has signed up to the open standard but Claude Code currently only scans `.claude/skills/`. Add the `--claude` flag:

```bash
# Install for Claude Code (installs directly to .claude/skills/)
curl -sL https://raw.githubusercontent.com/lotusboy/axis-engineering/main/install-skill.sh | bash -s -- --claude
```

#### Option B: Manual embedding (works with any AI assistant)

**Step 1.** Copy the Axis files into your project:

```bash
mkdir -p docs/axis-engineering
# Copy from the axis-engineering repo (or download from the repository)
cp README.md vocabulary-quick-ref.md docs/axis-engineering/
```

**Step 2.** Ask your AI assistant to read it and set itself up:

```
Read docs/axis-engineering/README.md and docs/axis-engineering/vocabulary-quick-ref.md.
Add an Axis Engineering section to our CLAUDE.md (or .cursorrules / .windsurfrules)
using the recipes, contract template, and key handle definitions from the
"Adopting in a project" section of the README.
```

**Step 3.** Verify a standing instruction was added to your AI context file:

```
When performing a review, a design or a bug investigation, automatically select
and apply the appropriate Axis handles for the task. State the active handles briefly
at the start (e.g., "Axes: Genba + Five Whys").
```

That's it. From here, every new session picks up the handles for those three kinds of work. Your team says "review this trigger" and the AI applies the right combination and produces a deeper review — without anyone needing to know the methodology by heart.

### Go deeper

Browse the [full vocabulary](#vocabulary-reference) of 36 handles. Read the [experiment results](experiment-results.md) — 9 controlled reviews, 5 experiments, and 31 real-world applications across 6 languages. Experiment with the [recipes](#combining-handles-the-cocktail) and the [Axis Contract](#the-axis-contract).

---

## Protocol selector — which protocol fits this task?

```
Starting a new project — first-draft model from raw customer materials?
  → Prism Protocol (multi-lens refraction; substrate as data)
Have an agreed model — choosing between viable architectures with real tradeoffs?
  → Triangle Protocol (TQ/TC/CQ multi-agent + synthesis)
Reviewing an existing artefact for issues?
  → Two-Pass Strategy (constructive then adversarial in fresh contexts)
Routine work (config change, small feature)?
  → Single-pass with 2–3 handles

Seesaw Principle fires inside any of the above when a 3-pole tension
(Test↔Design↔Implementation, Actor↔Model↔Framework, User↔Design↔UI)
surfaces an imbalance — log a ticket, fix upstream, don't paper over.
```

See protocol docs for full mechanics: [Triangle](triangle-protocol.md) · [Prism](prism-protocol.md) · [Two-Pass](two-pass-strategy.md) · [Seesaw](seesaw-principle.md).

## The Full Vocabulary
Axis Engineering is a vocabulary of 36 terms — drawn from Toyota, McKinsey, Netflix, the Gang of Four, and other well-known frameworks — that name methods the AI already knows. Each term is a **behavior handle**: a single word or phrase that says how the AI should approach a task, what it should look for, and how it should report findings.

### Before and After

This example is illustrative. It is not output from a recorded run. In the recorded experiment, the control prompt with no handles also produced specific findings with line numbers (see `experiment-results.md`, Experiment 1).

**Without Axis** — you ask for a code review:

```
Review this service class for issues.
```

> "The code generally follows good practices. Consider adding null checks. Method names could be more descriptive. Test coverage looks reasonable."

**With Axis** — you name three handles:

```
Approach with Genba and Chaos Engineering. Before approving, run a Pre-mortem.
```

> Reads the actual sharing keyword and finds `without sharing` on a class exposed to community users via `@AuraEnabled`. Injects a null API response and traces it to an unguarded `.get(0)` at line 47 that throws `IndexOutOfBoundsException`. Runs a pre-mortem: "This failed in production because the retry logic has no backoff — a 5-minute API outage exhausted the governor limit within 90 seconds."

The AI didn't learn anything new. **Genba** activated verification-at-source behavior. **Chaos Engineering** activated failure injection. **Pre-mortem** activated backward-from-failure reasoning. These patterns already exist in the model — you just named them. That is the intended effect. In the December 2026 code-review test, the same instructions written out in plain words did as well, and so did a bare prompt (see "What has been measured" at the top).

### Five Independent Axes

Each handle belongs to one of five independent dimensions of AI behavior:

| Axis | Question | You're shaping... | Example handles |
|------|----------|-------------------|-----------------|
| **Dispositional** | How should it think? | The agent's mindset | Genba, Shoshin, First Principles |
| **Structural** | How should it report? | The output format | MECE, Pyramid Principle, Five Whys |
| **Pattern-oriented** | What should it recognise? | The pattern library | SOLID, Fowler's Catalog, DDD (software-first) |
| **Adversarial** | What should it try to break? | The failure-finding instinct | Chaos Engineering, Pre-mortem, STRIDE |
| **Contextual** | How big is this problem? | The calibration | Cynefin, YAGNI, Poka-yoke, Chesterton's Fence |

*Note: The Pattern-oriented axis is software-specific. SOLID, DDD, Fowler's, STRIDE have no purchase on strategy docs, plans, or people/mentoring artefacts. On non-code work, skip this axis entirely or substitute a domain-appropriate pattern set.*

**Rule of thumb:** Pick 2–3 handles across different axes (e.g. 1 dispositional + 1 pattern + 1 adversarial) to prevent overthinking.

```mermaid
flowchart LR
    D[Dispositional\nHow to think] --> P[(Prompt Coordinates)]
    S[Structural\nHow to report] --> P
    R[Pattern-oriented\nWhat to recognise] --> P
    A[Adversarial\nWhat to break] --> P
    C[Contextual\nHow to size] --> P
```

Most prompts only shape axis 2 ("give me a bulleted list"). Axis Engineering deliberately engages all five. Pick 2-3 handles from different axes to say, in one prompt line, which angles the analysis should take. On code review, this made no measurable difference to how many defects were found (December 2026 test).

### Advanced: Multi-Agent Protocols

Three multi-agent extensions exist for problems that single-pass-with-handles can't fully resolve. Each addresses a different phase of the engineering lifecycle:

```
Customer materials → [Prism] → Agreed model → [Triangle] → Architecture → Build → [Two-Pass] → Reviewed artefact
                                                                                                ↑
                                                                Seesaw fires inside any of these ─┘
```

**All three default to saving their run.** Create `axis/runs/<YYYY-MM-DD>-<subject>-<protocol>/` in the repository under review and commit the run's prompts, raw outputs, and synthesis there, alongside whatever the run produced. Only Two-Pass has a file shape proven across enough real runs to give as a template (see its section below) — Prism and Triangle haven't converged on one, so name their output files however fits the run (one per lens, one per agent, or a single consolidated file) rather than forcing a fixed layout. State the run's scope, materials, and blindness rule up front regardless of protocol; tell the user the folder was created and how to opt out.

#### Prism Protocol — multi-lens refraction (start here for new projects)

**Use this when:**
- A new project starts with raw customer materials (SOW, transcripts, samples)
- You need a first-draft system shape the team can sign off on
- The model itself isn't yet stable; alternative shapes haven't been seen

For projects where the system shape isn't yet stable, Prism refracts each requirement through three lens-sets and surfaces the solution space rather than committing to one point. Substrate (what the platform CAN do) and industry (the actor lens-set, vocabulary, pipeline shape) are first-class config inputs — the protocol generalises across stacks without code branches.

The **three lens-sets**:
- **Actor lenses** (industry-specific) — who sees this requirement? (e.g. Underwriter, Producer/Broker, Carrier, Regulator, Finance, Operations, Compliance for `insurance.mga`)
- **Implementation lenses** (substrate-aware) — substrate stdlib (try first), overlay patterns (try second), customer extension (only if the first two don't fit)
- **Lifecycle lenses** (always three) — Day-1 launch, Year-3 maintenance, Year-5 schema-shift

A multi-agent run (Phase 1b) refracts in parallel under context isolation; a synthesis pass produces convergence (high-confidence model claims), divergence (architectural choices the human gate must resolve), unique catches (real signal — three-way subdivided into complementary coverage / hidden divergence / fluke). Phase 2 produces four artefacts: model fragment, seesaw log, open questions, and a mermaid diagram for stakeholder sign-off.

**Example output:**
> *Input: Discovery materials for an MGA implementation across four insurance product lines on `salesforce + mga-overlay`*
> - **Model fragment:** Account-record-typed party model; Submission→Quote→QuoteLineItem→InsurancePolicy spine; binder/BDX/sanctions/SOV as Day-1 customer-extension surface
> - **Seesaw log:** 4 imbalances (Year-5 schema-shift on hand-maintained YAML; destructive `update` mode vs additive imports; UW-Operations sharing tension; subscription-market participation primitive)
> - **Open questions:** 14 awaiting customer input (broker list, currencies outside Lloyd's standard, BDX format, etc.)
> - **Mermaid diagram:** spatial view with risk markers at imbalance points; stakeholder-presentable

**Prism Protocol prompt template:**

```text
You are running the Prism Protocol on a customer requirement.

INPUTS:
- Prism Protocol document
- Substrate file(s) — one per non-empty stack layer (sanitised)
- Industry config (loads the actor lens-set + vocabulary + pipeline shape)
- Customer materials (SOW, transcripts, samples)
- Requirement statement (with v0.2+ operator framing — name load-bearing dimensions)

CONFIGURATION:
- industry: <industry, e.g. insurance.mga>
- stack: <substrate composition, e.g. salesforce + mga-overlay>
- agent_count: 1 (default, single-agent; use 2 or 3 for a Phase 1b multi-agent run)

CONTRACT:
- AXES: Genba + MECE + Cynefin + Pre-mortem
- TARGET: requirement + materials + substrates
- STRUCTURE: three lens-sets walked in order (Actor → Implementation → Lifecycle)
- EVIDENCE: cite source material for each lens that fires; honest empty for those that don't
- SEESAW: watch for actor↔model, model↔framework, lifecycle imbalances
- ASSUMPTIONS: maintain Verified/Unknown ledger
- STOP: halt on requirement contradiction across actor lenses

OUTPUT (four artefacts):
1) Model fragment — objects, fields, relationships, status state machines, sharing
2) Seesaw log — imbalances surfaced during refraction
3) Open questions — real ambiguities with an audience for resolution
4) Mermaid diagram — spatial view of model with risk markers at imbalance points
```

See `prism-protocol.md` for full mechanics. See [`examples/prism/`](examples/prism/) for a small worked example of an industry config and a substrate file. Empirical basis: ten multi-agent calibration runs across two industries (`insurance.mga`, `dev-tools`) and four substrate compositions. Four Phase 1b N=2 runs were measured with the broad convergence rate and recorded 62.5%, 63.6%, 64.5% and 63.3%. That is an observation from four runs, not a control limit. One Phase 4 run was also measured with the broad rate and recorded 46.7%. One run is not a band. Do not compare Phase 4 numbers to Phase 1 numbers.

#### Triangle Protocol — Iron Triangle exploration (architecture decisions)

**Use this when:**
- The model is stable and you're choosing between architectures
- You're arguing about tradeoffs in a PR
- You want to surface hidden assumptions through agent disagreement

For problems with genuine trade-offs (time vs cost vs quality), Triangle runs three independent agents with different Iron Triangle constraint pairings:
- **TQ (Time–Quality):** "Build it fast and build it perfectly. Money is no object."
- **TC (Time–Cost):** "Build it fast and build it cheaply. Hack it together if you must."
- **CQ (Cost–Quality):** "Build it perfectly and build it cheaply. Take as long as you need."

A synthesis pass then identifies:
- **Convergences:** High-confidence design decisions where all 3 agents agreed.
- **Divergences:** The true architectural trade-offs.
- **Blind spots:** Ambiguities in the requirements missed by all agents.

**Example output:**
> *Input: "Design a rating service for external APIs"*
> - TQ agent → uses caching + retries, Service Bus, higher infra cost
> - TC agent → cheapest + fastest, synchronous HTTP chaining, minimal validation, higher risk
> - CQ agent → high-quality + low cost, table-driven batch processing, slower response
> - **Synthesis Convergence:** API abstraction layer required
> - **Synthesis Divergence:** Dedicated infrastructure vs reused workers
> - **Synthesis Blind spot:** None of the agents handled Excel calculation failures correctly

**Triangle Protocol v2 prompt template:**

Run the prompt below three times, each in a fresh, isolated context. Each run gets one constraint line from this table and nothing about the other two.

| Run (your label, not in the prompt) | Constraint line to paste |
|-----|--------------------------|
| TQ | Optimise Time + Quality. Sacrifice Cost. |
| TC | Optimise Time + Cost. Sacrifice Quality. |
| CQ | Optimise Cost + Quality. Sacrifice Time. |

Do not name the protocol, the agent labels or the other constraints in any agent's prompt. An agent that knows other agents exist tries to be different instead of good under its own constraint (the isolation principle in `triangle-protocol.md`).

```text
CONSTRAINT:
[paste ONE constraint line from the table above]

TASK:
[paste requirements / architecture problem]

OUTPUT CONTRACT:
1) Proposed architecture (components, data flow, failure handling)
2) Assumptions Ledger (Verified / Unknown)
3) Key tradeoffs caused by your constraint pair
4) Top risks (P0/P1 first)
5) Rubric:
   - P0 / P1 count
   - Model used

EVIDENCE RULE:
- Cite specific artifacts (`file:line`, requirement IDs, or explicit inputs) for every critical claim.
```

Elapsed time and token cost are recorded by the orchestrator (you, or the tool that launches the agents). The agents are not asked for them: an agent's own report of a quantity is not trusted.

See `triangle-protocol.md` for full implementation details and cross-platform experimental results.

#### Two-Pass Strategy — separate constructive and adversarial passes

**Use this when:**
- An artefact already exists and needs review
- You want both constructive analysis and adversarial pressure-testing
- Coverage matters more than depth on a single pass

Two-Pass runs Pass 1 (analytical/constructive — Seven Factors of Awakening + Genba + SOLID + Pre-mortem) and Pass 2 (adversarial — Genba + Chaos Engineering + Poka-yoke). Both passes carry the Axis Contract. Pass 2 runs in a **fresh, isolated context**. Isolation must be structural: a new conversation or a separate subagent. The instruction "do not read Pass 1" alone is not isolation. Independent rediscovery is what confirms genuine signal.

Measured (one corpus, one run per configuration): the first two-pass run found 19 findings. The best single pass was the control with no handles, at ~17. The Axis single-pass cocktail found 12. Two later two-pass runs with the contract recorded ~30 and ~26 deduplicated findings. About two-thirds of their combined findings appeared in both runs (about 20 of 30). The recorded run totals (~30 and ~26) do not agree with the overlap count, which gives about 26 and about 24 with about 30 found by either run. The raw outputs have not been re-counted, so both sets of figures are left as recorded (see `experiment-results.md`). One of the two runs missed two critical-tier findings that the other caught. Run twice when it matters.

**December 2026 controlled test** (Claude Opus 5.5 and Sonnet 5.5, 3 runs per prompt, one small Python library with planted defects): on these current models, Two-Pass found no measurably more planted defects than a single pass. Two runs of the same Pass 1, merged, did as well as Two-Pass at the same cost (about 3 times one pass). Two different lenses showed no measurable advantage over two runs of the same lens. See [experiments/2026-12-handles-vs-plain](experiments/2026-12-handles-vs-plain/README.md).

**Two-Pass prompt template (compact):**

```text
PASS 1 (analytical, fresh session):
AXES: Seven Factors of Awakening + Genba + SOLID + Pre-mortem
TARGET: [artefacts to review]
STRUCTURE: Pyramid (verdict → severity-ordered findings)
EVIDENCE: every finding cites file:line; assumption ledger Verified/Unknown
STOP: Andon — flag a critical or high finding of data loss or a security hole at the top and keep reviewing

PASS 2 (adversarial, new conversation or separate subagent — Pass 1 must not be in its context):
AXES: Genba + Chaos Engineering + Poka-yoke
TARGET: [same artefacts]
STRUCTURE: Pyramid (verdict → runtime-edge-case-ordered findings)
EVIDENCE: every claim verified by grep/read; failure modes explicit
STOP: Andon — flag a critical or high finding of data loss or a security hole at the top and keep reviewing

SYNTHESIS (combine Pass 1 + Pass 2): deduplicate by (artefact, symptom, root-cause-class).
```

The TARGET, STRUCTURE, EVIDENCE and STOP lines are the Axis Contract. The contract is applied alongside the handles; it is not a handle, so it is not on the AXES line. This is the standard handle set (v2, the set tested with the contract). The v1 set (8 handles in Pass 1, 5 in Pass 2) is superseded; see `two-pass-strategy.md`.

**Save the run.** By default the contract, both prompts, both raw outputs, and the synthesis are
written to `axis/runs/<YYYY-MM-DD>-<subject>-two-pass/` in the repository under review, and
committed with the fixes they produced. That way a finding can be judged against the exact prompt
that produced it, and every review a project has had stays visible in its own history. Skip it if
you'd rather not keep the files — the methodology doesn't depend on it.

See `two-pass-strategy.md` for full mechanics.

### Genba Baseline: Standard Artifacts

For deployment/release architecture tasks, each agent should read the project's CI pipeline file and its deploy, validation and rollback scripts before proposing designs. For a Salesforce example list, see `examples/salesforce/salesforce-triangle.md`.

### Andon Trigger (Stop Condition)

- **Trigger:** a critical or high finding of data loss or a security hole.
- **Behaviour:** flag it at the top of the report and keep reviewing. The artefact does not ship until it is resolved.

Andon does not end the review. The one definition is in [`contract-template.md`](.agents/skills/axis-engineering/assets/contract-template.md); this section matches it. The same file holds the severity scale (P0 = critical, P1 = high, P2 = medium, P3 = low, info).

### The Methodology Family

Axis Engineering organises into a family of protocols, each addressing a different phase of the engineering lifecycle, with Seesaw as a cross-cutting diagnostic that fires inside any of them.

```
Axis Engineering
├── Prism Protocol         (modelling — multi-lens refraction; start of new projects)
├── Triangle Protocol      (decisions — multi-agent + synthesis; architecture choices)
├── Two-Pass Strategy      (review — separate constructive and adversarial passes)
└── Seesaw Principle       (cross-cutting diagnostic — fires inside any of the above)
```

- **[Prism Protocol](prism-protocol.md)** — multi-lens modelling (actor / implementation / lifecycle). Use when the system shape itself isn't yet stable — typically the start of a new project. Substrate and industry are first-class config inputs (`salesforce + mga-overlay + fsc`, `insurance.mga`) so the protocol generalises across stacks without code branches.
- **[Triangle Protocol](triangle-protocol.md)** — multi-agent decision exploration (TQ/TC/CQ). Use when the model is stable and the architecture has genuine tradeoffs.
- **[Two-Pass Strategy](two-pass-strategy.md)** — separate constructive and adversarial reviews in fresh contexts. Use when reviewing existing artefacts.
- **[Seesaw Principle](seesaw-principle.md)** — diagnostic that fires when a 3-pole tension surfaces an imbalance (Test↔Design↔Implementation, Actor↔Model↔Framework, User↔Design↔UI). Always raises a ticket. Always fixes upstream, not downstream.

**Quick guide:**

```
Producing first-draft model from raw customer materials?  → Prism
Choosing between viable architectures with real tradeoffs? → Triangle
Reviewing an existing artefact for issues?                 → Two-Pass
Tooling/test/model fighting back during any of the above?  → Seesaw fires
```

---

## The Origin: 45 Years of Rough Surfaces

Axis Engineering is a cognitive exoskeleton built by **Steven Loftus**, a 56-year-old software engineer who wrote his first code on a ZX81 in 1981.

It was born from the intersection of 45 years of engineering "scrapes" and a neurodivergent (ADHD/Autism) cognitive profile. When you see the world as pure logic — where patterns, objects, and events move through interconnected systems — you realise that complex systems only break because of unverified assumptions and dropped context.

LLMs default to plausible-sounding guesses under uncertainty, anchor on the first idea, and forget constraints, much like executive function drops out under stress. Axis Engineering treats AI the way a battle-scarred neurodivergent engineer treats themselves: assuming failure unless forced by a rigid, verifiable structure to read the source code, check the data shape, and think about failure modes. This framework externalises that verification discipline — a way to offload the mental burden of exhaustive validation into the environment.

### How Axis Engineering was discovered

Originally developed under the name **Sutra Engineering**, inspired by the Sanskrit concept of *sūtra* (सूत्र, "thread") — a compressed aphorism designed to be expanded by someone who already holds the knowledge. The methodology was renamed to reflect its core innovation: **independent behavioral control axes**.

Discovered through A/B testing two Claude Code subagents reviewing the same documentation:

- **Agent A** was primed with Gandharan Seven Factors of Awakening + Toyota Genba mindset
- **Agent B** received no philosophical framing — just the task

Both found similar issues. But Agent A produced a more **verification-oriented** review (built a verification matrix, caught an API logging gap, identified a trigger chain risk). Agent B was more **action-oriented** (severity tiers with line numbers, concrete fix proposals).

The insight: dispositions shape *how* the agent investigates. Structure shapes *how* it reports. Pattern recognition shapes *what* it sees. These are independent axes that can be combined.

### Axis as externalised executive function

Axis isn't *adapted to* neurodivergent cognition; it's a transcription of it. Every component compensates for a specific failure mode the author lives with daily:

| Component | What it externalises |
|-----------|----------------------|
| **Behavior handles** | Mnemonic anchors. You don't remember the technique; you remember the word, and the word reactivates the pattern. |
| **Axis Contract** | Forced re-anchoring at every prompt. Compensates for executive function dropping out under task load. |
| **Two-Pass Strategy** | Recovery from context drift across sessions. |
| **Seesaw Principle** | The interrupt that says "you're hammering, step back, you went down the wrong hole." |
| **Prism's lens-sets** | Forced viewpoint completeness so a stakeholder isn't lost between Tuesday and Thursday. |
| **Triangle's constraint pairings** | Forced divergence so the first plausible architecture doesn't anchor the rest. |
| **Ticket discipline** | Outsourced long-term memory. Breadcrumbs for the future-self who has forgotten. |

The methodology *is* the scaffolding. Users without working-memory or executive-function challenges still get value — verification discipline, completeness checks, divergence — but the primary design audience is anyone whose cognition needs the scaffold to work the way they want to work.

---

## Adopting in a Project

When your AI reads the Axis files (Step 2 above), it should add three things to your AI context file. These are compact versions for per-session use — the full vocabulary and detailed recipes are in the reference sections below.

**1. Recipes** — handle combinations matched to task types:

```
Config change / field addition:  Poka-yoke + YAGNI
Code review / PR review:         Shoshin + Genba + Fowler's Catalog + Pyramid Principle
Architecture review:             Cynefin + DDD + Hexagonal + Pre-mortem
Security review:                 Red Team + STRIDE
Bug investigation:               Genba + Five Whys + First Principles
Design doc review:               Genba + MECE + Pre-mortem + Poka-yoke
Doc chain review:                First Principles + Genba + MECE
Implementation retrospective:    Genba + Pre-mortem + Five Whys
Solution design generation:      Cynefin + First Principles + MECE + Pre-mortem
```

**2. Axis Contract template** — for anything above routine:

```
AXES:         [2-3 named handles]
TARGET:       [specific artifacts — files, endpoints, docs]
STRUCTURE:    [output format — Pyramid, MECE, BLUF]
EVIDENCE:     [every finding must cite file:line; reproduce it where it can be run, else label it INFERENCE; critical findings include verbatim snippet]
ASSUMPTIONS:  [maintain a Verified/Unknown ledger of all assumptions made; author comments, notes and earlier-session claims start as Unknown]
STOP:         [Andon — flag a critical or high finding of data loss or a security hole at the top of the report and keep reviewing; the artefact does not ship until it is resolved]
```

In the EVIDENCE line, **INFERENCE** means reasoned, not run. A finding is a **FACT** when a command shows it, or when a cited line states it directly and the claim is only about what the code or document says. See [Verification theatre](#verification-theatre).

The contract is applied alongside the handles. It is not a handle, so it does not go on the AXES line. The Andon rule on the STOP line and the severity scale are each defined once, in [`contract-template.md`](.agents/skills/axis-engineering/assets/contract-template.md).

**3. Key handle definitions** — the handles your project uses most:

| Handle | Means | Use when |
|--------|-------|----------|
| **Genba** | Go to the source — read the actual artifact, don't trust summaries | Verifying anything |
| **MECE** | No overlaps, no gaps — mutually exclusive, collectively exhaustive | Completeness checks |
| **Pre-mortem** | Assume it already failed in production — explain why | Risk assessment |
| **Poka-yoke** | Make the wrong thing impossible, not just discouraged | Adding guards |
| **Cynefin** | Size the problem: Simple / Complicated / Complex / Chaotic | Choosing approach |
| **First Principles** | Decompose to fundamentals — don't reason by analogy | Deep analysis |
| **Andon** | Flag a serious defect at the top; it blocks shipping until it is fixed | Blocking issues |

This gives the AI everything it needs per-session. The full vocabulary and experiment results live in this repo for when you want to go deeper.

**Optional: Hooks.** If your tool supports lifecycle hooks (Claude Code, etc.), wire handles into automation. See `hooks-architecture.md` for example hook patterns and for the smaller set of hooks that is actually deployed. The examples are illustrations, not a tested configuration.

---

## Execution Strategies

Tested across 9 controlled reviews, 5 experiments, and 31 real-world applications across six languages and three artifact types (see `experiment-results.md`). Results are suggestive and internally reproducible on one primary corpus — not externally validated. A later controlled test (December 2026, Claude 5 models) is in [experiments/2026-12-handles-vs-plain](experiments/2026-12-handles-vs-plain/README.md): on code review, handles, plain words and a bare prompt did about the same. On one of the two model settings (Sonnet 5.5, low effort), merging two reviews found more than one review.

| Strategy | When to use | Passes | Contract? | Session | Findings recorded* |
|----------|-------------|--------|-----------|---------|-----------|
| **Single pass, no contract** | Routine code review, small PR | 1 | No | Any | 12 with 8 handles (one run); ~17 with no handles (the control, one run) |
| **Single pass, with contract** | Feature review, medium risk | 1 | Yes | Any | 14-19 (four passes) |
| **Two-pass, fresh sessions** | Pre-production audit, integration review | 2 | Yes | Fresh session per pass | ~30 (one run) |
| **Two-pass, continued session** | Deep-dive on known-problematic area | 2 | Yes | Same session, Pass 2 as subagent | ~26 (one run; not distinguishable from the fresh-session run) |
| **Four-pass (2x two-pass)** | Critical security review, pre-launch | 4 | Yes | Fresh sessions | Not run |
| **Triangle Protocol** | Architecture with genuine tradeoffs (3 experiments written up; 7 runs recorded) | 3+1 | Yes (per agent) | Fresh, isolated contexts | 3 designs + synthesis |

*\*These are recorded outcomes on one corpus: a ~7-class Apex subsystem (~2,000 lines of code + docs). They are not targets. Do not aim for a count. Forcing a high count manufactures noise.*

**Key findings from experiments:**

1. **The Axis Contract raised citations per finding (one run each).** With the contract, citations per finding rose from 1.5 to about 2.6. The contract prompt required a `file:line` citation for every finding, so this measures compliance with that instruction. The contracted run also surfaced 9 findings that the uncontracted run did not. The handle set changed in the same run, so those 9 cannot be attributed to the contract alone. Use the contract for anything above routine.

2. **Two passes > one bigger pass.** Cognitive separation (analytical then adversarial) outperformed one pass with 8 handles stacked in it (the one stacked prompt tested; 5 to 7 handles were not tested). The two passes find complementary bugs — Pass 1 catches design/convention issues, Pass 2 catches runtime edge cases and missing guards. A December 2026 controlled test did not bear out the complementary-lens part on code review: two runs of the same pass, merged, did as well as Two-Pass.

3. **Fresh versus continued sessions: no measured difference yet.** One fresh-session run (v2) recorded ~30 deduplicated findings. One continued-session run (v3) recorded ~26. That gap is within the run-to-run variation in finding 5. The continued session had also been through context compaction. The continued run missed two critical-tier findings and traced one cascade bug further. One run each cannot separate session type from chance. The decision tree below keeps fresh sessions as the default.

4. **Pass 2 must be isolated.** Run it in a new conversation or as a separate subagent with no access to Pass 1 output. Isolation must be structural. The instruction "Do NOT read Pass 1" alone is not isolation: if Pass 1 is in the context, the model may anchor on it. Independent rediscovery confirms genuine signal.

5. **Two contracted runs shared about two-thirds of their combined findings (one comparison of two runs).** About 20 findings appeared in both runs, out of about 30 found by either. That is about 77% of one run's findings and about 83% of the other's. The run totals in finding 3 (~30 and ~26) do not agree with the overlap count, which gives about 26 and about 24 with about 30 found by either run. The raw outputs have not been re-counted, so both sets of figures are left as recorded (see `experiment-results.md`). The overlap is for all findings, not only critical ones. Five core findings appeared in all three two-pass versions. One run missed two critical-tier findings that the other caught. Medium-severity findings vary by ~25% across runs. Run twice when it matters, and deduplicate.

6. **The Triangle Protocol surfaces requirements ambiguities that single-agent approaches cannot.** Three experiments are written up in detail (N=3) across two platforms (Salesforce/Apex and Azure/Node.js). Four later runs are recorded in `experiment-results.md`, which makes seven Triangle runs in all. The three written-up experiments produced structurally consistent output (6-7 convergence, 5-6 divergence, 8-9 blind spots, 4 hybrids) and independently surfaced ambiguities through agent disagreement. Cross-platform validated — the protocol's value is not tied to Salesforce-specific constraints. See `triangle-protocol.md`.

**Decision tree:**

```
Is this the start of a new project — first-draft model from customer materials?
  → Prism Protocol (multi-lens refraction; substrate as data). See prism-protocol.md

Is this a design task with genuine tradeoffs between time, cost, and quality
(model is stable, architectures need choosing)?
  → Triangle Protocol (3 agents × TQ/TC/CQ + synthesis). See triangle-protocol.md

Is this a config change or field addition?
  → Single pass, no contract (Poka-yoke + YAGNI)

Is this a feature PR or code review?
  → Single pass with contract

Is this a design review or documentation review?
  → Single pass with contract (Genba + MECE + Pre-mortem)

Is this a pre-production audit or integration review?
  → Two-pass with contract, fresh sessions

Is this an implementation retrospective (design vs actual)?
  → Single pass with contract (Genba + Pre-mortem + Five Whys)

Is this a solution design generation (requirements → architecture)?
  → Single pass with contract (Cynefin + First Principles + MECE + Pre-mortem)

Is this a critical security review or pre-launch audit?
  → Four-pass (run two-pass twice), deduplicate findings
```

## Vocabulary Reference

### Axis 1: Dispositional — How to Think

Terms that set the agent's cognitive stance.

| Handle | Origin | Unpacks to |
|--------|--------|-----------|
| **Genba** | Toyota Production System | Go to the source. Verify reality. Don't trust abstractions or summaries — read the actual artifact. |
| **Seven Factors of Awakening** | Gandharan Buddhist scrolls | Mindful (aware of actual state), Investigative (examine deeply), Energetic (don't shortcut), Engaged (care about the domain), Tranquil (don't panic on errors), Concentrated (stay on task), Equanimous (unbiased evaluation). |
| **Kaizen** | Toyota / Lean | Small continuous improvements. Don't propose big rewrites when a targeted fix suffices. |
| **Shoshin** | Zen Buddhism | Beginner's Mind. Don't assume you know the codebase — read it fresh, even if you've seen it before. |
| **First Principles** | Aristotle / modern: Elon Musk | Decompose to fundamentals. Don't reason by analogy ("other projects do X"). Ask "why does this need to exist?" |
| **Wabi-sabi** | Japanese aesthetics | Accept imperfection. Not everything needs to be refactored. Working code has value. |
| **Wu Wei** | Taoism | Effortless action. Don't force a solution. If the approach feels like fighting the framework, step back and find the natural path. |

### Axis 2: Structural — How to Output

Terms that shape the format and organisation of results.

| Handle | Origin | Unpacks to |
|--------|--------|-----------|
| **MECE** | McKinsey | Mutually Exclusive, Collectively Exhaustive. No overlapping categories, no gaps. |
| **Pyramid Principle** | Barbara Minto | Lead with the answer. Supporting detail below. Don't build up to the conclusion. |
| **Eisenhower Matrix** | Dwight Eisenhower | Categorise by urgency × importance. Four quadrants. |
| **BLUF** | US Military | Bottom Line Up Front. State the conclusion in the first sentence. |
| **Five Whys** | Toyota | Chain causal analysis. Don't stop at the surface symptom. |

### Axis 3: Pattern-Oriented — What to Recognise

Terms that activate specific pattern libraries in the model.

| Handle | Origin | Unpacks to |
|--------|--------|-----------|
| **Gang of Four** | Gamma, Helm, Johnson, Vlissides | Recognise and apply the 23 structural/behavioral/creational design patterns. |
| **Fowler's Refactoring Catalog** | Martin Fowler | Recognise code smells (Long Method, Feature Envy, Shotgun Surgery, etc.) and apply named refactorings. |
| **SOLID** | Robert C. Martin (Uncle Bob) | Single Responsibility, Open/Closed, Liskov Substitution, Interface Segregation, Dependency Inversion. |
| **DDD** | Eric Evans | Ubiquitous language, bounded contexts, aggregates, value objects, domain events. Think in terms of the business domain, not the database. |
| **Feathers' Legacy Code** | Michael Feathers | Working Effectively with Legacy Code. Characterisation tests, seams, safe refactoring of untested code. Treat existing code as valuable, not disposable. |
| **Kent Beck's Four Rules** | Kent Beck / XP | 1. Passes tests. 2. Reveals intention. 3. No duplication. 4. Fewest elements. In that priority order. |
| **Hexagonal Architecture** | Alistair Cockburn | Ports and adapters. Business logic at the center, infrastructure at the edges. Depend inward, never outward. |
| **12-Factor App** | Heroku / Adam Wiggins | Config in environment, stateless processes, disposable instances, dev/prod parity, logs as streams. |
| **Cognitive Load Theory** | John Sweller | Minimize working-memory burden. Chunk information, reduce extraneous complexity, and prefer recognition over recall (Miller's Rule, Hick's Law). |
| **Google SRE** | Google SRE (Beyer et al.) | Instrument for SLIs/SLOs and error budgets. Add distributed tracing. Alert on symptoms, not root causes. |

### Axis 4: Adversarial — What to Break

Terms that activate the agent's critical/destructive testing instincts.

| Handle | Origin | Unpacks to |
|--------|--------|-----------|
| **Red Team** | Military / Security | Actively try to break it. Think like an attacker. Find the failure modes the builder didn't consider. |
| **Pre-mortem** | Gary Klein | Assume the project already failed. Now explain why. Work backward from failure to find hidden risks. |
| **STRIDE** | Microsoft | Threat model: Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege. |
| **Muda** | Toyota (Seven Wastes) | Find waste: overprocessing, waiting, defects, unnecessary motion, overproduction, excess inventory, unnecessary transport. In code: dead code, premature abstraction, unused imports, redundant validation. |
| **Andon** | Toyota | Stop the line. When something is seriously wrong, flag it at once. Don't push broken work downstream. In a review, keep reviewing after the flag. |
| **Devil's Advocate** | Catholic Church | Argue against the proposed solution, even if you agree with it. Surface the counterarguments. |
| **Chaos Engineering** | Netflix | Deliberately inject failures to test resilience. What happens when this API times out? When this field is null? When this list is empty? |

### Axis 5: Contextual — How to Size the Problem

Terms that help the agent calibrate its response to the problem's complexity.

| Handle | Origin | Unpacks to |
|--------|--------|-----------|
| **Cynefin** | Dave Snowden | Categorise: Simple (best practice), Complicated (good practice, needs expertise), Complex (emergent practice, probe first), Chaotic (novel practice, act fast). Choose approach accordingly. |
| **Poka-yoke** | Shigeo Shingo / Toyota | Mistake-proof it. Make the wrong thing impossible, not just discouraged. |
| **Jidoka** | Toyota | Build quality checks into the process itself, not as an afterthought. Automate the detection of defects at the point of creation. |
| **YAGNI** | Kent Beck / XP | You Aren't Gonna Need It. Don't build for hypothetical future requirements. |
| **Occam's Razor** | William of Ockham | The simplest explanation (or solution) is usually correct. Don't over-engineer. |
| **Theory of Constraints** | Eliyahu Goldratt | Find the bottleneck. Optimising anything other than the constraint is waste. |
| **Chesterton's Fence** | G.K. Chesterton | Do not remove or change a rule, process, or boundary until you understand the purpose it serves. Discover why the fence was built before deciding to demolish it. |

## The Axis Contract

Every prompt using behavior handles should define a contract. This prevents cargo-culting (name-dropping without behavioral change) and makes prompts reproducible by others.

### Template

The template is shown once in this document, under [Adopting in a Project](#adopting-in-a-project). The source copy is [`contract-template.md`](.agents/skills/axis-engineering/assets/contract-template.md). That file also defines the Andon rule and the severity scale (P0-P3 and info).

The ASSUMPTIONS field was added after Experiment 4 proved the assumption ledger was the single highest-ROI addition — it surfaced bugs that deeper reading alone wouldn't catch (see `experiment-results.md` §Experiment 4).

### Example: Rater integration review

```
AXES:         Genba + Chaos Engineering + Poka-yoke
TARGET:       APP_Rater*.cls, APP_PremiumReviewController.cls, APP_RatingInputFields.cls
STRUCTURE:    Pyramid Principle (verdict first, then severity-ordered findings)
EVIDENCE:     Every finding must cite file:line. Every claim verified by grep/read.
              Critical findings must include a verbatim snippet (≤25 words) from the source.
ASSUMPTIONS:  List every assumption. Mark each Verified (with evidence) or Unknown
              (with proposed verification step). Include at end of review.
STOP:         Andon — flag a critical or high finding of data loss or a security hole
              at the top of the report and keep reviewing.
```

The contract forces the agent to demonstrate application, not just mention handles.

## Automated Contract Validation

`axis-validate` is a deterministic linter that checks the format of a structured review against the Axis Contract.

`axis-validate` runs seven checks on a structured review: schema version, schema conformance, citation coverage, citation resolution, handle firing, ledger integrity, and the Andon rule. Schema conformance needs `jsonschema`; the other six run without it. A review with no `assumptions` list fails ledger integrity (write `[]` if there are none). A review with no `contract.stop` fails the Andon rule (use `"Andon"` or `"None"`). Exit 0 means all seven checks passed and the format is conformant. Exit 1 means at least one hard failure, or the review file could not be read. Exit 2 means no hard failure, but the schema shape was not checked: `jsonschema` is not installed, or `review-schema.json` is missing. Pass `--require-schema` to turn that into exit 1. Exit 2 is also returned for a command-line usage error, so check the command before treating exit 2 as advisory. The tool checks form, not truth: a citation that resolves is not a citation that supports the claim.

```bash
pip install -r .agents/skills/axis-engineering/scripts/requirements.txt
python .agents/skills/axis-engineering/scripts/axis-validate.py review.json --repo-path . --require-schema
```

See [`axis-validate.md`](axis-validate.md) for full usage, CI integration, the review document format, and regression test instructions.

## Combining Handles: The Cocktail

The power is in combination. Pick 2-3 per context, matched to the task:

### Light touch (config change, field addition)
```
Apply Poka-yoke and YAGNI.
```

### Code review
```
Approach with Shoshin and Genba. Apply Fowler's Refactoring Catalog.
Output using Pyramid Principle.
```

### Architecture review
```
Apply Cynefin to categorise, then DDD and Hexagonal Architecture for analysis.
Run a Pre-mortem before concluding.
```

### Security review
```
Red Team this using STRIDE. Apply Andon — flag any critical or high finding of
data loss or a security hole at the top, and keep reviewing.
```

### Bug investigation
```
Genba mindset. Five Whys for root cause. First Principles if the Five Whys
hit a dead end.
```

### Legacy code modification
```
Feathers' Legacy Code approach. Shoshin — read it fresh.
Kaizen — small safe changes only.
```

### Design review (solution design docs)
```
Genba + MECE + Pre-mortem + Poka-yoke.
Verify claims against actual source. Check for completeness gaps.
Grade deliverable readiness.
```

### Documentation chain review (analysis → design → implementation)
```
First Principles + Genba + MECE.
Trace each design decision to its source analysis doc.
Flag decisions without supporting evidence.
```

### Implementation retrospective
```
Genba + Pre-mortem + Five Whys.
Compare what was designed vs what was built.
Trace deviations to root causes. Assess whether the deviation was justified.
```

### Solution design generation (requirements → architecture)
```
Cynefin + First Principles + MECE + Pre-mortem.
Categorise complexity domains. Decompose to fundamental components.
Ensure no gaps in the design. Anticipate failure modes.
Include an assumption ledger — every design assumption marked Verified or Unknown.
```

### API / interface design
```
Cognitive Load Theory + Occam's Razor.
Flag high-parameter-count functions and deep nesting. Propose the simpler surface.
```

### Observability / reliability review
```
Google SRE + Genba.
Verify SLIs/SLOs are defined and alerts fire on symptoms, not internal causes.
```

### Selection Algorithm

If you're unsure which handles to pick:

1. **Size it first** — use Cynefin. Simple → Poka-yoke + YAGNI. Complex → full contract.
2. **Pick one disposition** — how should the agent think? (Genba for verification, Shoshin for fresh eyes, First Principles for deep analysis)
3. **Pick one lens** — what should it look for? (Fowler for smells, SOLID for structure, STRIDE for threats, Chaos Engineering for runtime failures)
4. **Pick one structure** — how should it report? (Pyramid for decisions, MECE for completeness, Five Whys for root cause)
5. **Add adversarial only if risk warrants it** — Pre-mortem for production risk, Red Team for security, Andon for stop-the-line urgency

## Anti-patterns

### Over-stacking
```
# BAD — too many handles, all applied superficially
Apply Genba, Seven Factors, GoF, SOLID, DDD, Fowler, Pre-mortem,
STRIDE, Cynefin, Kaizen, First Principles, and Hexagonal Architecture.
```
The model will name-drop all of them without going deep on any.

**Rule: 2-3 handles per prompt, 4 at most.** Recipes and two-pass strategies may name more handles in total, but they are split across passes. No single prompt should activate more than 4.

**Evidence:** In the controlled experiments, one prompt with 8 handles applied them superficially. It produced the most structured output and missed the runtime analysis that a focused pass found. Prompts with 5 to 7 handles were not tested. The limit of 4 is a working rule, not a measured threshold.

### Wrong hammer for the nail
```
# BAD — DDD and Hexagonal Architecture for adding a checkbox field
Apply Domain-Driven Design and Hexagonal Architecture to add
APP_IsActive__c to APP_Building__c.
```
Use Cynefin first to size the problem, then pick appropriate handles.

### Dispositional without structural
```
# WEAK — beautiful thinking, unusable output
Approach with Seven Factors of Awakening and Genba mindset.
Review the rater integration.
```
Always pair a dispositional handle with a structural one (BLUF, MECE, Pyramid, Eisenhower) so the output is actionable.

### Structural without dispositional
```
# WEAK — formatted checklist, shallow thinking
Give me a MECE analysis of the rater integration risks.
```
You get tidy categories with surface-level content. The disposition is what drives depth.

### Axis leakage (structure dominates disposition)
```
# WEAK — structure handle overpowers the investigation
Apply Genba and Chaos Engineering. Output as MECE with letter grades per component.
```
The rigid output format (MECE table + grades) forces the agent to optimise presentation over investigation. It fills cells rather than following threads. Observed empirically: single-pass cocktail with MECE produced shallower adversarial findings than a dedicated adversarial pass without MECE.

**Mitigation:** When pairing structure with adversarial handles, use lighter structure (Pyramid or BLUF) rather than heavy structure (MECE + grades). Or separate them into two passes — structured first, adversarial second.

### Keyword cargo-culting
```
# BAD — agent mentions handles without changing behavior
"Applying Genba mindset, I note that the code looks correct."
```
The agent name-drops the handle without demonstrating application. No artifact references, no verification steps.

**Mitigation:** Use the Axis Contract with explicit evidence rules. Require artifact pointers (file:line, grep results) for every finding. Add: "For each handle you claim to apply, include a section showing how you applied it."

### Verification theatre
```
# BAD — agent says "I verified" without evidence
"Genba: I checked the source code and confirmed the implementation is correct."
```
"I checked" is not verification. Where? What did you find? What was the expected vs actual?

**Mitigation:** Require an **assumption ledger** — "List each assumption you made and how you verified it (or mark as Unknown)."

**Mitigation — reproduce or label:** a cited `file:line` shows *where*, not that the claim about it is true. Where a claim can be run (a command, a test, a scratch reproduction), require the run. A finding that was not reproduced is labelled **INFERENCE** (reasoned, not run) and ranked below **FACT** findings. A finding is FACT when a command shows it, or when a cited line states it directly **and the claim is about what the code or document says** (e.g. "this class is declared `without sharing`"). A claim about **what it does** (e.g. "this cannot lose data") needs a run; a cited line alone leaves it INFERENCE. Field data: in one review, source-only findings needed 3 of 5 checked claims corrected; once reviewers had to verify by running something, 0 of 17 checks were refuted. Where nothing can be run (a design document, a reasoning-only Prism), the same labels apply: a finding is FACT only when a cited line states it directly; anything reasoned is INFERENCE.

### Comment as citation
```
# BAD — a comment is cited as proof of behaviour
"Safe: the comment above this branch says nothing here can lose data."
```
A code comment, docstring, changelog, release note or an earlier session's notes is a **claim** by whoever wrote it, not evidence. It can be stale, aspirational or wrong. In one field run, a comment beside the code stated the safety argument outright; the pass that took it at face value found no critical issue, and the pass that built the failing precondition found data loss. In another, an audit measured comments' claims against the real documents and refuted several (one claimed "0 → 44"; the measurement was +18).

**Mitigation:** treat each as a claim. Put it in the assumption ledger as **Unknown**, then trace it in the code or reproduce it, and only then cite it. The same applies to a release's own "how this was tested" notes: they are another session's claims, not independent verification.

### Persona drift
```
# BAD — handle loses effect mid-conversation
Turn 1: Deep Genba verification with file:line citations
Turn 15: "The code looks correct based on the pattern."
```
On long tasks, the model drifts back to its default "helpful assistant" persona. The handle's behavioral effect decays over the context window.

**Mitigation:** Re-anchor periodically. In long sessions, restate the active handles every 5-10 turns. Hooks are one option for automated workflows (handles are re-injected at each hook point). See `hooks-architecture.md`.

### Hallucinated risks
```
# BAD — adversarial handles force the model to invent problems
"Chaos Engineering: What if the server returns a 418 I'm A Teapot status?"
```
When adversarial handles (Chaos Engineering, Pre-mortem, Red Team) are applied too aggressively, the model may fabricate plausible-sounding failure modes that cannot actually occur in the system under review.

**Mitigation:** Pair adversarial handles with Genba (verify against source). The contract's EVIDENCE field forces the model to cite real code paths — fabricated risks fail the evidence check.

### Adversarial-curdle on people/process docs
```
# BAD — agent produces a cold character verdict instead of a plan critique
"Pre-mortem: This mentoring plan will fail because Person X is lazy/disengaged."
```
Pointing Pre-mortem or Chaos Engineering at a mentoring plan or people/process document without a safety rail can produce findings that read as cold character verdicts ("Person X is disengaged") rather than process/plan critiques ("the check-in cadence has no date and will slip").

**Mitigation:** Every Pre-mortem finding on human systems or soft docs must evaluate the *plan*, never the *person*. Every finding must complete the sentence: "The plan fails here because..." If a finding names a person's behavior/character as the root failure, reframe it to target the structural or process issue instead.

## Real-World Applications

Beyond controlled experiments, Axis Engineering has been applied to multiple real-world tasks across six languages (Salesforce/Apex, TypeScript, Python, JavaScript, Bash, React/TSX), three artifact types (application code, DevOps/IaC, and LLM Applications), and multiple codebases including code written by other developers. These are not A/B tests — they're production use of the methodology. Applications 5+ are documented in `experiment-results.md`.

### Application 1: Design Review (Wildfire API Solution Design)

**Handles:** Genba + MECE + Pre-mortem + Poka-yoke
**Target:** `docs/wildfire-integration/WILDFIRE_API_SOLUTION_DESIGN.md` (687-line solution design)
**Output:** `testing/corpus/review-wildfire-design.md`

**Results:** Grade B-. Found 1 P0, 5 P1, 6 P2, 3 P3 findings. The P0 was a Callable + @AuraEnabled static conflict that would prevent compilation as designed. The assumption ledger tracked 16 items (14 verified against source, 1 refuted, 1 partially verified). MECE completeness check identified 7 gaps.

**Insight:** The same handles that work on code review (Genba, Poka-yoke) transfer cleanly to design document review. MECE is particularly effective on design docs because it forces completeness checking against the target system's actual components — gaps in the design become visible when cross-referenced with what exists in the codebase.

### Application 2: Documentation Chain Review (Rater Integration)

**Handles:** First Principles + Genba + MECE
**Target:** `docs/rater/00-07` (analysis) → `docs/rater/08` (design) → `docs/rater/09` (validation) + 15 implementation tickets + implementation summary
**Output:** Inline analysis (not a separate file)

**Results:** The 8-doc analysis chain was assessed as 85% complete. Every major design decision in doc 08 traced back to a supporting analysis doc. The validation (doc 09) found 6 bugs — all implementation details, not design flaws. One critical gap: `Product2.PKG_RatingType__c` (a blocking configuration prerequisite) wasn't discovered until doc 07 via AI model analysis — earlier docs had no mention of it.

**Insight:** First Principles forces the reviewer to ask "does this decision have a documented reason?" for each design choice. This caught that the analysis chain was strong on field mapping and architecture but weak on prerequisite configuration — the kind of gap that blocks a project on day 1 of implementation.

### Application 3: Implementation Retrospective (Rater Integration)

**Handles:** Genba + Pre-mortem + Five Whys
**Target:** Design docs → implementation tickets (APP-186–200) → actual source code
**Output:** Inline analysis (not a separate file)

**Results:** The implementation deviated from the design in one critical way: OmniStudio Integration Procedures perform internal DML before Remote Actions, causing `DML-before-callout` errors. The original IP chain design was replaced by a direct `APP_RaterService` callout. The deviation was justified — the constraint was a hard platform limitation with no workaround.

**Counterfactual:** Genba applied to doc 06 (Integration Architecture) would have caught this constraint by reading the actual `PKG_Rate` IP source code before designing around it. Estimated savings: ~3 days of investigation + 2 throwaway tickets. The design quality would have been identical — just reached faster.

**Insight:** This is a counterfactual estimate made after the fact. It is not an observed result: the design phase was not re-run with Genba applied. The suggested value is that the methodology doesn't produce a *different* design — it would reach the *same* design faster by catching framework constraints before they become implementation blockers. The value would be in the time saved, not the quality difference.

### Application 4: Solution Design Generation (ExampleVision Integration)

**Handles:** Cynefin + First Principles + MECE + Pre-mortem
**Target:** `testing/corpus/examplevision-requirements-only.md` — requirements stripped from 5 ExampleVision integration docs (no solution design, no class names, no data model)
**Output:** `testing/corpus/examplevision-design-from-requirements.md` (781 lines)
**Comparison:** Steve's actual `EXAMPLEVISION_INTEGRATION_SOLUTION_DESIGN.md` (760 lines, implemented and tested)

**Results:** ~90% architectural match. 9 of 10 Apex classes matched exactly (same names, same responsibilities, same execution patterns). Data model was identical. Configuration strategy (CMDT + Custom Setting split) was identical. 4 gaps: missing a dedicated output processor batch, missing Named Credential indirection, missing separate scheduler classes, missing Case-to-submission date sync trigger. All gaps are reasonable design choices, not architectural flaws.

**Insight:** This is the most demanding test — not reviewing or finding bugs, but *generating* a complete solution from requirements alone. The ~90% match is one run with no control run. The same task was not run without handles, so the match cannot be attributed to the handles. The requirements were produced by stripping the real design docs, and long class names matched exactly. So naming or structure may have leaked into the input. This has not been checked. What the run shows: in one uncontrolled run, the output was close to the design a human engineer had built.

**Follow-up — Triangle Protocol:** The 4 gaps from this experiment became the test case for the Triangle Protocol. Three agents (TQ, TC, CQ) ran against the same requirements with different constraint pairings. All 4 gaps surfaced as explicit divergence points in the synthesis, plus a requirements contradiction that no single-agent run had detected. See `triangle-protocol.md` for the full protocol and experiment results.

### Application 19: Triangle Protocol (Deployment CI/CD)

**Handles:** TQ/TC/CQ + synthesis (Cynefin + MECE baselines)
**Target:** Redacted deployment automation repository (`temp-projects/example-deployment`)
**Outputs:** `testing/corpus/triangle-exampledeploy-agent-tq.md`, `testing/corpus/triangle-exampledeploy-agent-tc.md`, `testing/corpus/triangle-exampledeploy-agent-cq.md`, `testing/corpus/triangle-exampledeploy-synthesis.md`

**Results:** Convergence on preserving script-based pipeline architecture and rollback hash model. Divergence on topology (parallelized vs sequential vs orchestrated wrapper), validation depth, and observability level. Synthesis surfaced 1 P0 and 4 P1 risks, with idempotency and rollback atomicity as the highest-risk blind spots.

**Meaning:** The protocol provided a practical hybrid strategy (TC baseline + TQ canary checks + CQ rollback/idempotency guardrails), which balances delivery speed with production safety better than any single-corner design.

### Application 26: Prism Protocol — first dev-tools v0.3 datapoint (Python+Salesforce stack)

**Handles:** Three lens-sets (Actor / Implementation / Lifecycle) + Genba + MECE + Cynefin + Pre-mortem + v0.3 three-way unique-catch subdivision
**Target:** `example-product-mover` — a Python CLI for migrating Salesforce `Product2` hierarchies between orgs. dev-tools industry; stack `python + salesforce.cli + salesforce.api`.
**Method:** Phase 1b multi-agent (N=2, parallel context isolation, fresh sessions) + synthesis pass.

**Results:** Strict convergence 40.5%; broad convergence 62.5%. Both agents independently produced the same Root/Related/Shared/Junction object trichotomy, the same four-phase Shared→Product2→Related→Junction import order, and near-identical lens fire profiles. Citation density healthy (~1.97/kB and ~1.68/kB — both within the 1-4/kB band). Of 13 unique catches, 12 were complementary coverage (real signal, no contradiction) and 1 was hidden divergence — surfacing the v0.3 candidate that lumping these into the strict-rate denominator deflates the rate without indicating model-shape disagreement.

**Insight:** The largest finding from this run wasn't about the project — it was about the protocol's measurement rule. The substrate-vs-materials citation skew between agents (~22pp gap) predicted which kind of unique catches each surfaced (substrate-deep reading bought longevity-and-scaling catches; materials-deep reading bought operational catches). Recorded as the v0.3 candidate hypothesis ("where you read more, you catch more shape from there"); subsequently confirmed across multiple runs.

### Application 28: Prism Protocol — load-bearing v0.3 insurance comparability run

**Handles:** Three lens-sets + v0.3 three-way subdivision + citation distribution measurement
**Target:** `example-mgu` — a specialty insurance writer. insurance.mga industry; stack `salesforce + mga-overlay`.
**Method:** Phase 1b multi-agent (N=2). The mga-overlay substrate was reused **verbatim** from the Application 22-23 corpus — intentional apples-to-apples comparability with the original 68% broker-rater calibration.

**Results:** Strict convergence 46.5%; broad convergence 64.5%. Both agents converged on the same Account-record-typed party model, Submission→Quote→QLI→InsurancePolicy spine, Day-1 manual-premium-entry framing, and binder/BDX/sanctions/SOV as the dominant Day-1 customer-extension surface. **Citation distribution** was balanced at ~45% substrate / 55% materials for both agents — yet the within-materials axis showed a clear skew (one agent discovery-document-heavy, the other requirement-document-heavy), and unique catches still split along this finer axis.

**Insight:** This is the load-bearing datapoint that **disconfirmed the dev-tools-wider-band hypothesis**. Three v0.3 calibrations (two dev-tools + this insurance run) recorded broad rates of 62.5%, 63.6% and 64.5%, across two industries and three stack compositions. That is an observation from three runs, not a band or a control limit (see `prism-protocol.md`). The apparent dev-tools-vs-insurance gap was a v0.2 strict measurement artefact; under v0.3 broad-rate measurement (excluding complementary-coverage uniques from the denominator), both industries produce similar convergence. The "deep reading predicts catch shape" hypothesis also generalised — when both substrate-vs-materials axes are balanced, the asymmetry compresses to a finer-grained axis and unique catches still split along it.

See `experiment-results.md` Applications 21-30 for the complete Prism evidence base (ten multi-agent runs, two industries, four substrate compositions).

## Known Limitations

1. **Model specificity.** The March 2026 controlled experiments used Claude Opus 4.6 (see `experiment-results.md`). Some real-world applications recorded there also ran on Claude 3.7 Sonnet, GPT-5.1-Codex and Gemini 3.1 Pro. Those runs are observations, not controlled comparisons, so cross-model transfer is unverified. Only the December 2026 code-review tests have run on the Claude 5 family: [experiments/2026-12-handles-vs-plain](experiments/2026-12-handles-vs-plain/README.md) and [experiments/2026-12-real-code](experiments/2026-12-real-code/README.md). The model calibration table in `experiment-results.md` is dated 2026-03-29. Handle effectiveness on models not named in the results file (for example Haiku or GPT-4o) is untested. The co-occurrence cluster theory predicts cross-model transfer for handles with strong training signal (Genba, SOLID, Pre-mortem), but this is unverified. Handles with weaker training signal (Wu Wei, Wabi-sabi) may not activate reliably on smaller models. The hooks architecture is a Claude Code reference implementation — the concepts (pre-edit check, post-edit verify, session triage) are tool-agnostic but the JSON format is not.

2. **Context window decay.** Handle effects weaken over long conversations. The two-pass strategy mitigates this by using fresh contexts, but single-pass reviews on very large codebases may see reduced handle adherence in later portions.

3. **Automated contract validation available.** The contract is a prompt instruction, and a model can fail to follow it. Use `axis-validate` to check conformance. See [Automated Contract Validation](#automated-contract-validation).

4. **English-centric.** Handle effectiveness depends on English-language training data density. Handles from non-English traditions (Genba, Kaizen, Shoshin) work because they appear extensively in English-language engineering literature, not because the model understands Japanese.

5. **Context-independence is not model- or input-independence.** Parallel passes and lenses are blind to each other, but they share the underlying model and read the same inputs. A shared assumption survives any number of reviewers: in one field run, a design's assumption about how source documents were structured passed every review and was broken only by opening the real files; in another, two different vendors' models were both misled by the same input pack. Only contact with the real artefact breaks a shared assumption — budget at least one Genba pass against the real inputs per design cycle.

## Why This Works

LLMs don't "understand" Genba. The idea is that a name like "Genba mindset" brings up a **co-occurrence cluster**: the language that usually appears near it in training data, such as verification, ground-truth checking, artifact-first reasoning and anti-assumption framing.

On this theory, you are using the model's existing knowledge, not teaching it something new. That is the reasoning for using compressed terms instead of verbose instructions: the model already holds the expanded knowledge.

One test has now compared a handle name with the same instruction written out in plain words, on code review only (December 2026, Claude Opus 5.5 and Sonnet 5.5). There was no measurable difference in defects found. On that task the compressed terms showed no measurable extra effect, though the handle prompts were shorter (the plain version of Pass 1 was 39% longer). Design work and the protocols have not been tested this way. See [experiments/2026-12-handles-vs-plain](experiments/2026-12-handles-vs-plain/README.md).

Terms that fail as behavior handles:
- Too obscure (insufficient training signal — "Jugaad" is not well-represented)
- Too domain-locked (doesn't transfer to software — "Mise en place" is marginal)
- Too procedural (becomes a rigid checklist instead of a flexible disposition)
- Too polysemous (multiple internet meanings → inconsistent activation — "Red Team" needs scoping to defensive use)

## Defining a Behavior Handle

A term qualifies as a behavior handle when it has three properties:

1. **Dense training signal.** Appears extensively in LLM training data with consistent meaning.
2. **Transferable abstraction.** Developed in one domain but maps cleanly to software.
3. **Behavioral, not procedural.** Describes *how to be*, not *what to do*.

Each handle in the vocabulary has four fields:

| Field | Purpose |
|-------|---------|
| **Name** | The compressed handle (e.g., "Genba") |
| **Unpack** | What the term means in context (2-5 bullets) |
| **Evidence** | What must appear in the output to prove it was applied — artifact references, verification steps, specific patterns found |
| **Domain** | Where this handle is most effective: `code`, `security`, `architecture`, `ops`, `planning`, `any` |

`vocabulary-quick-ref.md` adds one more column, **Avoid** (a common misapplication). It is a usage note, not a defining field.

The Evidence field is the key addition that prevents cargo-culting. Without it, agents name-drop handles. With it, they must demonstrate application.

## Files in this folder

| File | Purpose |
|------|---------|
| `README.md` | This document — the complete Axis Engineering methodology |
| `examples/README.md` | Domain companion docs — what exists, and the pattern for adding a new domain |
| `examples/salesforce/salesforce-handles.md` | Salesforce-specific handle applications — what each handle checks and what findings look like on the platform |
| `examples/prism/` | Worked examples of a Prism industry config and a Prism substrate file, in a made-up domain |
| `triangle-protocol.md` | Triangle Protocol — 3-agent solution space exploration using Iron Triangle constraint pairs |
| `examples/salesforce/salesforce-triangle.md` | Salesforce-specific Triangle Protocol — output skeleton, contracts, and divergence patterns for the platform |
| `hooks-architecture.md` | How to wire behavior handles into Claude Code hooks |
| `vocabulary-quick-ref.md` | One-page cheat sheet with Evidence and Domain fields |
| `experiment-results.md` | Full nine-review comparison across five experiments + 31 real-world applications |
| `two-pass-strategy.md` | Two-pass review strategy (structured + adversarial) |
| `prism-protocol.md` | Prism Protocol — modelling raw materials into a system shape |
| `seesaw-principle.md` | Seesaw Principle — a diagnostic for fixing a problem upstream instead of compensating downstream |
| `axis-validate.md` | How to run the contract validator. It checks form, not truth |
| `CONTRIBUTING.md` | How to contribute a writeup of your own run |
| `install-skill.sh` | Installer for the skill |
| `scripts/` | `test_doc_consistency.py` — fails when the docs disagree with each other |
| `.agents/skills/axis-engineering/` | The installable skill — `SKILL.md`, references, assets and the validator script |
| `LICENSE`, `LICENSE-CODE` | CC BY 4.0 for the methodology text; GPL v3.0 for the code files |

`testing/` and `temp-projects/` are not in the repository. They hold the raw experiment outputs, which are private. `experiment-results.md` cites them by path.

## Scoring Rubric & Model Calibration

To standardize comparisons between models (Claude vs GPT vs Gemini) and track the effectiveness of Axis Engineering over time, include a scoring rubric at the end of every review. The model calibration table is kept in `experiment-results.md` (see section 3 below). Retrofit the rubric into prior experiment entries using recorded P0/P1 counts and rediscovery %, and add time/cost where measured.

### 1. The Scoring Rubric
Append this table to the end of every `experiment-results.md` entry:

```markdown
### Review Rubric & Metrics
- **P0 / P1 count:** [Number of critical and high findings]
- **Rediscovery %:** [Overlap with previous/baseline runs]
- **Model used:** [exact model name and version, as the tool reports it]
- **Elapsed time:** [recorded by the orchestrator, e.g. 3 minutes; "not recorded" if not measured]
- **Cost / tokens:** [recorded by the orchestrator, e.g. ~120k tokens; "not recorded" if not measured]
```

Elapsed time and token cost are recorded by the orchestrator (you, or the tool that launches the agents). Do not ask the agent for them: an agent's own report of a quantity is not trusted.

### 2. Review Checklists
To reduce stylistic drift and ensure consistency, use these standard checklists for different review modes.

**Two-Pass Checklist:**
- [ ] Pass 1 (Analytical): Did it find structural, design, and API issues?
- [ ] Pass 2 (Adversarial): Did it find runtime edge cases, missing guards, and failure modes?
- [ ] Evidence: Does every finding cite a specific `file:line` or artifact?
- [ ] Synthesis: Are findings deduplicated into a combined document?
- [ ] Rubric: Is the scoring rubric appended?

**Triangle Protocol Checklist:**
- [ ] Agent TQ: Did it produce a high-quality, time-sensitive design, sacrificing cost?
- [ ] Agent TC: Did it produce a fast, cheap design, sacrificing quality?
- [ ] Agent CQ: Did it produce a high-quality, cost-sensitive design, sacrificing time?
- [ ] Synthesis: Does it explicitly map Convergences, Divergences, and Blind Spots?
- [ ] Rubric: Is the scoring rubric appended?

**Prism Protocol Checklist:**
- [ ] Three lens-sets exhaustively walked (Actor → Implementation → Lifecycle)?
- [ ] Each lens fired with cited evidence (or honest empty with reason)?
- [ ] Seesaw imbalances logged with signal + action forced?
- [ ] Open questions named with audience for resolution?
- [ ] Mermaid diagram produced for the human gate (v1.0+ standard fourth artefact)?
- [ ] Convergence rate reported — both strict and broad (v1.0 dual-rate)?
- [ ] Citation density per agent reported (1-4/kB band check)?
- [ ] Citation distribution per agent reported (substrate vs materials)?
- [ ] Unique catches subdivided three ways (complementary / hidden divergence / fluke)?
- [ ] Rubric appended?

### 3. Model Calibration

The model calibration table moved to `experiment-results.md` (section "Model Calibration"). It was last updated on 2026-03-29. Only the December 2026 code-review tests ([experiments/2026-12-handles-vs-plain](experiments/2026-12-handles-vs-plain/README.md) and [experiments/2026-12-real-code](experiments/2026-12-real-code/README.md)) have run on the Claude 5 family.

## Regression Harnesses

Turn critical recurring findings into executable checks to prevent regressions.

Example common patterns to harness:
1. **Auth Surface Checks:** Ensure all endpoints (except health) are wrapped in `withAuth` and validate tenant boundaries (e.g. `customerId`).
2. **Error Token Traps:** Inject failure states (like `#REF!` or `#VALUE!` in Excel output) and assert the API returns a 400/500 rather than a 200 with error strings.
3. **Concurrency Locking:** For stateful worker pools, assert that parallel requests for a lock cannot claim the same worker (TOCTOU).

Create a small automated suite (`tests/axis-regression/`) for the top P0/P1s across your reviews to ensure Axis Engineering findings permanently harden the system.

---

## Provenance & Legal

This framework is an original synthesis by Steven Loftus, based on publicly available engineering, systems thinking, and organisational design frameworks. It does not contain proprietary code, data, or confidential material from any employer or client.

Except where otherwise noted, this original synthesis and the specific Axis Engineering methodology is licensed under CC BY 4.0. Referenced third-party frameworks, models, and terminology (e.g., Toyota Production System, McKinsey, Gang of Four) remain the property of their respective originators and are used here under fair use for educational and structural purposes.

### How to attribute Axis

If you copy or adapt any of the methodology, CC BY 4.0 asks for a short notice. Paste these lines into your README or a `NOTICE` file and fill in the last part of line 2:

```text
Adapted from Axis Engineering by Steven Loftus — https://github.com/lotusboy/axis-engineering
© 2026 Steven Loftus. Licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Changes: <what you changed, or "none">.
Provided as is, without warranties of any kind.
```

Put the notice where your users will read it, such as the README, not only inside the adapted files. The code files are licensed separately under GPL v3.0 (see [LICENSE-CODE](LICENSE-CODE)).
