# Axis Engineering: Extended Recipe Catalog

## Light Touch

**Config change / field addition:**
```
Apply Poka-yoke and YAGNI.
```

## Code Review

**Standard code review:**
```
Approach with Shoshin and Genba. Apply Fowler's Refactoring Catalog.
Output using Pyramid Principle.
```

**Deep code review (two-pass):**

Pass 1 (Analytical):
```
AXES: Seven Factors of Awakening + Genba + SOLID + Pre-mortem
TARGET: [specific files]
STRUCTURE: Pyramid Principle
EVIDENCE: Every finding cites file:line; reproduce it where it can be run, else label it INFERENCE
ASSUMPTIONS: Ledger with Verified/Unknown for each assumption; author comments, notes and earlier-session claims start as Unknown
STOP: Andon — flag a critical or high finding of data loss or a security hole at the top and keep reviewing
```

Pass 2 (Adversarial). Run it in a new conversation or a separate subagent. Pass 1's output must not be in its context; the instruction alone is not isolation.
```
AXES: Genba + Chaos Engineering + Poka-yoke
TARGET: [same files as Pass 1]
STRUCTURE: BLUF with severity-ordered risks
EVIDENCE: Failure scenarios with triggering conditions; every finding cites file:line; reproduce it where it can be run, else label it INFERENCE
ASSUMPTIONS: Ledger with Verified/Unknown for each assumption; author comments, notes and earlier-session claims start as Unknown
STOP: Andon — flag a critical or high finding of data loss or a security hole at the top and keep reviewing
```

Synthesis. Run it after both passes return. Use a fresh context if the session that would write it also wrote the artefact under review. Give it both outputs and the reviewed files.
```
TARGET: Pass 1 output + Pass 2 output + [same files as Pass 1]
TASK: Merge the two reviews into one findings table.
DEDUPE: Key = (artifact, symptom, root-cause-class). Two findings about the same artifact
        with the same root cause merge into one.
SEVERITY: Start each merged finding at the higher of the two passes' severities.
          Move it down or up only after checking the evidence yourself. State the reason in one line.
CONFLICTS: If the passes contradict each other, prefer the stronger evidence.
           A reproduction beats a citation.
VERIFY: Read the reviewed files. Spot-check every factual claim you build on.
        Label anything you did not check a lead (INFERENCE). If your check refutes
        a claim a pass actually ran, suspect your check first.
ORIGIN: Cite which pass originated each finding (Pass 1, Pass 2, or both).
        Include a finding from only one pass as-is. Hold back any finding traceable
        to neither pass and list it separately for the human.
PATTERNS: Name at most 3 systemic patterns (one cause behind several findings).
          List the findings each one explains. In a later round, report each
          earlier pattern as closed, still open, or new instance found. A pattern
          is closed only after its sibling sites are checked.
STRUCTURE: BLUF, then findings by severity, then patterns, then held-back items
```

The three prompts above are enough to run all three steps of Two-Pass. The synthesis prompt carries the Merge Contract from `two-pass-strategy.md`. The severity scale it uses (P0 to P3, info) is in `assets/contract-template.md`.

This is the standard handle set (v2, the set tested with the contract). The lines under AXES are the Axis Contract; the contract is applied alongside the handles and is not a handle. The Andon rule and the severity scale are defined once, in `assets/contract-template.md`. The v1 set (8 handles in Pass 1, 5 in Pass 2) is superseded.

By default, save the run to `axis/runs/<YYYY-MM-DD>-<subject>-two-pass/` as you go —
`00-contract.md`, `01-pass1-prompt.md`, `02-pass2-prompt.md`, `03-synthesis-prompt.md`,
`04-pass1-output.md`, `05-pass2-output.md`, `06-synthesis.md` as a starting shape, adapted to fit
(e.g. one pass1/pass2 pair per component under review) — then tell the user the folder exists and
how to opt out. Skip it for quick ad hoc reviews or if the user declines. Full rationale in
[two-pass-strategy.md](https://github.com/lotusboy/axis-engineering/blob/main/two-pass-strategy.md)
(not bundled in the installed skill — fetch it if you need the full text). The same folder
convention and default-on discipline apply to Prism and Triangle runs — see
[prism-protocol.md](https://github.com/lotusboy/axis-engineering/blob/main/prism-protocol.md) and
[triangle-protocol.md](https://github.com/lotusboy/axis-engineering/blob/main/triangle-protocol.md)
for each, since neither has a file shape proven stable enough to give as a template.

## Architecture Review

**Standard architecture review:**
```
Apply Cynefin to categorise, then DDD and Hexagonal Architecture for analysis.
Run a Pre-mortem before concluding.
```

**Solution design generation:**
```
AXES: Cynefin + First Principles + MECE + Pre-mortem
TARGET: [requirements document]
STRUCTURE: Pyramid Principle
EVIDENCE: Every design decision traces to requirement
ASSUMPTIONS: Ledger with Verified/Unknown for each assumption; author comments, notes and earlier-session claims start as Unknown
```

## Security Review

**Standard security review:**
```
Red Team this using STRIDE. Apply Andon — flag any critical or high finding of
data loss or a security hole at the top, and keep reviewing.
```

**Deep security review (four-pass):**
Run two-pass strategy twice with fresh sessions, then deduplicate.

## Bug Investigation

**Standard bug investigation:**
```
Genba mindset. Five Whys for root cause. First Principles if the Five Whys hit a dead end.
```

**Production incident:**
```
AXES: Genba + Five Whys
TARGET: Error logs, stack traces, relevant source files
STRUCTURE: Five Whys chain + BLUF recommendation
EVIDENCE: Log entries with timestamps, code snippets
STOP: Andon (see assets/contract-template.md); also flag ongoing system damage at the top
```

## Legacy Code

**Legacy code modification:**
```
Feathers' Legacy Code approach. Shoshin — read it fresh.
Kaizen — small safe changes only.
```

## Design Documentation

**Design doc review:**
```
Genba + MECE + Pre-mortem + Poka-yoke.
Verify claims against actual source. Check for completeness gaps.
Grade deliverable readiness.
```

**Documentation chain review:**
```
First Principles + Genba + MECE.
Trace each design decision to its source analysis doc.
Flag decisions without supporting evidence.
```

## Retrospectives

**Implementation retrospective:**
```
Genba + Pre-mortem + Five Whys.
Compare what was designed vs what was built.
Trace deviations to root causes. Assess whether the deviation was justified.
```

## Triangle Protocol Recipes

**Architecture with trade-offs:**

Run three agents, each in a fresh, isolated context. Each prompt carries only its own constraint. Do not name the protocol, the other agents or their constraints in any agent's prompt. The labels TQ, TC and CQ are for you, not for the agents.

Every agent prompt ends with the same output skeleton. Paste it into each one. The synthesis compares the three designs section by section, so all three must use the same sections. Adapt sections 3-5 to your domain before you run the agents.

```
OUTPUT SKELETON:
  1. Executive Summary (Pyramid Principle — answer first, ≤10 lines)
  2. Cynefin Assessment (Simple / Complicated / Complex domains)
  3. Data Model (entities, schemas, relationships)
  4. Configuration (environment-specific settings, credentials, feature flags)
  5. Component Inventory (modules/classes/services with responsibilities)
  6. Key Design Decisions (each citing requirement + constraint influence)
  7. What This Design Sacrifices (explicit acknowledgment of the tradeoff)
  8. Components Considered and Rejected (what was NOT built, and why)
  9. Work Estimate (component count, approximate complexity per component)
  10. Assumption Ledger
```

Agent TQ:
```
AXES: Cynefin + MECE + First Principles + Pre-mortem
TARGET: [requirements document]
CONSTRAINT: Optimise for TIME and QUALITY. Ship fast and ship correctly.
            Accept higher operational cost, more infrastructure, larger team burden
            if it means delivering a robust solution sooner.
            Your sacrifice (Cost) is a deprioritisation, not an elimination.
            Ask: "What's the best architecture if we can throw resources at it?"
STRUCTURE: Pyramid Principle
SKELETON: Follow the output skeleton below (sections 1-10).
EVIDENCE: Every design choice cites the requirement it satisfies.
          For each major choice, state how the Time+Quality priority influenced it.
          If a choice would be the same regardless of constraint, say so.
ASSUMPTIONS: Ledger with Verified/Unknown for each assumption
STOP: halt if a design choice creates a single point of failure
      or violates a hard constraint.
[paste the OUTPUT SKELETON here]
```

Agent TC:
```
AXES: Cynefin + MECE + YAGNI + Theory of Constraints
TARGET: [same requirements document]
CONSTRAINT: Optimise for TIME and COST. Ship fast and ship cheap.
            Accept reduced robustness, less test coverage, thinner error handling
            if it reduces delivery time and operational surface.
            Your sacrifice (Quality) is a deprioritisation, not an elimination.
            Ask: "What is the minimum viable architecture?"
STRUCTURE: Pyramid Principle
SKELETON: Follow the output skeleton below (sections 1-10).
EVIDENCE: Every design choice cites the requirement it satisfies.
          For each major choice, state how the Time+Cost priority influenced it.
          Every simplification states what quality it sacrifices and why that is acceptable.
ASSUMPTIONS: Ledger with Verified/Unknown for each assumption
STOP: halt if a simplification would violate a hard constraint
      or make the system unshippable.
[paste the OUTPUT SKELETON here]
```

Agent CQ:
```
AXES: Cynefin + MECE + Muda + Kent Beck's Four Rules
TARGET: [same requirements document]
CONSTRAINT: Optimise for COST and QUALITY. Build it right and build it to last.
            Accept a longer delivery timeline if it means lower total cost of ownership,
            cleaner architecture, and less load on the team maintaining it over 2+ years.
            Your sacrifice (Time) is a deprioritisation, not an elimination.
            Ask: "What will a new developer understand in 6 months?"
STRUCTURE: Pyramid Principle
SKELETON: Follow the output skeleton below (sections 1-10).
EVIDENCE: Every design choice cites the requirement it satisfies.
          For each major choice, state how the Cost+Quality priority influenced it.
          Every component must justify its existence. If it is waste (Muda), cut it.
ASSUMPTIONS: Ledger with Verified/Unknown for each assumption
STOP: halt if a design choice introduces unnecessary operational fragility
      or maintenance burden.
[paste the OUTPUT SKELETON here]
```

Synthesis. Run it in a fresh context after all three return. Give it the three outputs and the requirements document. The blind-spot step needs the requirements. It compares; it does not pick a winner. The human decides.
```
AXES: Cynefin + MECE + First Principles
TARGET: TQ output, TC output, CQ output, [same requirements document]
TASK: Compare and synthesise three architecture proposals.
      Do NOT pick a winner — the human decides.
      Do not use "best", "recommended", "preferred", "lean toward" or "consider choosing".
      Present options with tradeoffs only. Every comparison states what is gained AND what is lost.
STRUCTURE: MECE (no overlaps, no gaps in comparison)
OUTPUT:
  0. Executive summary — 10 lines max. Count of convergence points, count of divergence
     points, and the single highest-stakes tradeoff the human must decide.
  1. Convergence — where all three designs independently made the same choice.
  2. Divergence — where the designs made different choices, with each one's rationale.
  3. Tradeoff matrix — for each divergence point: what you gain and what you lose
     under each constraint pair.
  4. Effort comparison — component count and complexity per design, in a common unit
     (hours or days). Drawn from each design's section 9.
  5. Hybrid opportunities — combinations across designs. Give effort as a range.
  6. Risk register — Pre-mortem for each hybrid: what fails if the combination does not hold?
  7. Blind spots — requirements no design addressed, or that all three handled identically
     without justification. Rank each: P0 = blocks the architecture choice,
     P1 = resolve before sprint planning, P2 = resolve during or after implementation.
     (This ranks decisions. It is separate from the severity scale for findings.)
  8. Next steps — the order of the decisions the human must make, with prerequisites.
     Do NOT recommend which option to choose.
EVIDENCE: Every comparison point cites the specific section of each design.
          Read all three designs in full before writing any comparison.
STOP: Flag any design that contradicts the requirements.
      Flag any requirement that two designs interpret differently
      (a requirements ambiguity; resolve it before design).
```

Agreement between the three designs is not proof. The agents share one model and one set of inputs, so a shared assumption can pass all three (see Known Limitations in `SKILL.md`). Full protocol: [triangle-protocol.md](https://github.com/lotusboy/axis-engineering/blob/main/triangle-protocol.md) (not bundled in the installed skill).

## Prism Protocol Recipes

Use Prism for **modelling**: turning raw customer materials (SOWs, transcripts, samples) into a stable, reviewable outline of the system. Different problem from Triangle — Prism asks "which viewpoint are we missing?", not "which constraint do we sacrifice?".

Prism needs two config documents besides the customer materials: an **industry config** (actor set, pipeline shape, vocabulary, lifecycle constraints) and one **substrate file** per stack layer (what the platform can do). They are documents. Paste them into the prompt with the materials. Worked examples in a made-up domain, not bundled in the installed skill:

- Industry config: <https://github.com/lotusboy/axis-engineering/blob/main/examples/prism/industries/lending.tool-library.yaml>
- Substrate file: <https://github.com/lotusboy/axis-engineering/blob/main/examples/prism/substrates/example-records-platform.yaml>

**Phase 1 — Single-agent refraction (default mode):**

```
You are running the Prism Protocol on a modelling task.

INVOCATION:
  industry:    [e.g. insurance.mga]                    // dotted-path config
  stack:       [e.g. salesforce + mga-overlay + fsc]   // composed substrate
  materials:   [SOW, transcripts, samples, …]
  requirement: [the requirement statement]

AXES: Genba + MECE + Cynefin + Pre-mortem

REFRACTION (walk three lens-sets in order):
  1. Actor lenses — set is industry-specific (loaded from industry config).
     Each lens asks "what do I need from this system to do my job?"
     Cite source materials for every lens that fires. Honest "fires weakly"
     or "doesn't fire because [reason]" is signal, not failure — do not pad.
  2. Implementation lenses — substrate stdlib first, overlay pattern second,
     customer extension only with rationale.
  3. Lifecycle lenses — Day-1 launch, Year-3 maintenance, Year-5 schema-shift.

SEESAW (during refraction, watch for):
  - Actor-view ↔ model imbalance (stakeholder doesn't fit any model slot)
  - Model ↔ framework imbalance (model can't sit in stdlib + overlay)
  - Lifecycle imbalance (Day-1 model breaks under Year-3 / Year-5)
  Each imbalance is a ticket to log, not a problem to paper over.

OUTPUT (four distinct artefacts, not interleaved):
  1. Model fragment — objects, fields, relationships, status state machines
  2. Seesaw log — imbalances surfaced, with signal and forced action
  3. Open questions — real ambiguities, each with audience for resolution
  4. Mermaid model diagram — a spatial view of the model fragment for the
     human gate, with risk markers at the Seesaw imbalance points

STOP: halt if a requirement is genuinely contradictory across two
      actor lenses (requirements-level ambiguity; resolve before continuing).
```

**Phase 1b — Multi-agent refraction (high-stakes / ambiguous requirements):**

Run N=2 (or N=3) agents in parallel under context isolation. Each receives the identical Phase 1 prompt above — same protocol, same materials, same industry+stack, same requirement. Agents must not see each other's output.

```
You are Agent A (or B, or N) in a Prism Protocol multi-agent run.
[Identical Phase 1 prompt — see above]
You will not see other agents' output. Synthesis happens after all complete.
```

**Phase 2 — Synthesis (multi-agent only):**

```
AXES: MECE + First Principles
TARGET: N agent outputs (model fragments + seesaw logs + open questions
        + mermaid diagrams)
TASK: Compare and synthesise. Do NOT pick a winner — the human decides.
STRUCTURE:
  - Convergence (multiple agents agreed — high confidence)
  - Divergence (genuine architectural choices the human must decide)
  - Unique catches (an edge case caught by only one agent)
  - Mermaid comparison (where the agents' diagrams agree and differ)
  - Meta-findings (signals about the protocol's behaviour itself)
EVIDENCE: Cite each agent's output for every comparison point.
          Read all agent outputs in full before writing comparison.
          You may read the materials. Spot-check every fact you build on
          against them; label anything unchecked a lead (INFERENCE).
          Hold back any finding that traces to no agent. If your check
          refutes a claim an agent ran, suspect your check first.
STOP: Flag any case where two agents interpret the same requirement
      differently (requirements-level ambiguity, must be resolved).
```

**Observed so far:** four N=2 runs recorded a broad convergence rate of 62.5–64.5% under v1.0 dual reporting (see the tuning diagnostic in [prism-protocol.md](https://github.com/lotusboy/axis-engineering/blob/main/prism-protocol.md), not bundled in the installed skill). That is an observation from four runs. It is not a pass mark or a threshold. The first N=2 blind runs on insurance.mga regulatory integration measured ~70% under the earlier v0.2 method, with 3 architectural divergences and 4 unique edge-case catches per agent. The rate is sensitive to how findings are counted. If your synthesis reports >90% convergence, treat the requirement as overdetermined and default to single-agent next time. That is a rule of thumb.

## Seesaw Triggers (cross-cutting)

The Seesaw Principle is a **diagnostic that fires inside other protocols**, not a recipe of its own. When a 3-pole tension surfaces an imbalance during Triangle, Prism, or Two-Pass work, Seesaw fires.

**Subtypes (recognise and name):**

- **Test ↔ Design ↔ Implementation** — testing harness fights the design (e.g., test relies on accessibility-impaired selectors → fix the component, not the test).
- **Test ↔ Design ↔ Component** — test struggles → component-shape problem.
- **User ↔ Design ↔ UI** — UX struggles → design problem, not a UI patch.
- **Actor ↔ Model ↔ Framework** — modelling tension; the subtype that fires inside Prism's refraction.
- **Actor ↔ Design ↔ Implementation** — generalised form (any actor struggling with any implementation is signal to look at the design in the middle).

**Response (always the same):**

```
1. Identify which end is heavy. Name the subtype.
2. Find the fulcrum — the design contract (spec, ticket, wireframe, model fragment).
3. Raise a ticket — always. Say what the imbalance is and which pole struggled.
4. Move the weight — fix upstream, not downstream. Fix the code, not the test.
   Fix the design, not the workaround. Fix the model, not the test that papers over it.
5. Close the ticket with the fix. Reference the commit.
6. Re-balance — re-run the test, re-test with a user, or re-refract. Did it get easier?
```

These are the six steps of "The Response" in [seesaw-principle.md](https://github.com/lotusboy/axis-engineering/blob/main/seesaw-principle.md) (not bundled in the installed skill).

**Don't paper over.** Seesaw's discipline is that the visible struggle is *signal* about the upstream artefact, not a problem to suppress with a workaround.

## Non-Code Artefacts

Use these recipes when reviewing non-code artefacts (strategy docs, mentoring plans, policy/process documents).

*Note: The Pattern-oriented axis is software-first. SOLID, DDD, Fowler's, STRIDE have no purchase on strategy docs, plans, or people/mentoring artefacts. On non-code work, skip this axis entirely or substitute a domain-appropriate pattern set.*

**Strategy / planning doc review:**
```
AXES: Genba + MECE + Pre-mortem
NOTE: Pattern-oriented axis does not apply. Do not aim for a finding count; report what the evidence supports.
EVIDENCE: file:line for every factual claim. Forward-looking intentions are exempt from citation but must be flagged as unverified.
STOP: Pre-mortem findings about people should target the plan, not the person.
```

**People / mentoring / 1:1 review:**
```
AXES: Genba + Pre-mortem
NOTE: Seesaw is a diagnostic, not a handle. Apply the Seesaw response above if the plan keeps needing workarounds.
CAUTION: Adversarial-curdle risk. Pre-mortem fires on the plan, not on character.
Every finding should complete: "The plan fails here because..." not "Person X is..."
If the artefact has a people-rules layer, cite it as a counterweight to adversarial findings.
```

**Policy / process doc review:**
```
AXES: First Principles + MECE + Poka-yoke
Poka-yoke here = "Is this action dated and actionable, or just an intention?"
Flag every soft action ("may", "consider", "might") as an undated commitment risk.
```

## Selection Algorithm

If unsure which handles to pick:

1. **Size it first** — use Cynefin. Simple → Poka-yoke + YAGNI. Complex → full contract.
2. **Pick one disposition** — how should the agent think? (Genba for verification, Shoshin for fresh eyes, First Principles for deep analysis)
3. **Pick one lens** — what should it look for? (Fowler for smells, SOLID for structure, STRIDE for threats, Chaos Engineering for runtime failures)
4. **Pick one structure** — how should it report? (Pyramid for decisions, MECE for completeness, Five Whys for root cause)
5. **Add adversarial only if risk warrants it** — Pre-mortem for production risk, Red Team for security, Andon for stop-the-line urgency

## Loop Closure: Automated Contract Validation

**Use `axis-validate` to check the format of a structured review deterministically.**

This closes the methodology loop for format: AI produces output → linter validates → pass/fail. The output schema is `assets/review-schema.json` and the linter is `scripts/axis-validate.py`.

`axis-validate` runs seven checks on a structured review: schema version, schema conformance, citation coverage, citation resolution, handle firing, ledger integrity, and the Andon rule. Schema conformance needs `jsonschema`; the other six run without it. A review with no `assumptions` list fails ledger integrity (write `[]` if there are none). A review with no `contract.stop` fails the Andon rule (use `"Andon"` or `"None"`). Exit 0 means all seven checks passed and the format is conformant. Exit 1 means at least one hard failure, or the review file could not be read. Exit 2 means no hard failure, but the schema shape was not checked: `jsonschema` is not installed, or `review-schema.json` is missing. Pass `--require-schema` to turn that into exit 1. Exit 2 is also returned for a command-line usage error, so check the command before treating exit 2 as advisory. The tool checks form, not truth: a citation that resolves is not a citation that supports the claim. See [axis-validate.md](https://github.com/lotusboy/axis-engineering/blob/main/axis-validate.md) (not bundled in the installed skill) for details.

**Invocation:**
```bash
python scripts/axis-validate.py <review.json> --repo-path .
```

**CI Integration:**
```yaml
- name: Install validator dependencies
  run: pip install jsonschema
- name: Validate Axis Review Output
  run: python scripts/axis-validate.py review-output.json --repo-path .
  if: always()  # Run even if previous steps fail
```

The validator checks the format of the output. Whether each finding is true still needs a person or a second pass. Closed-loop regeneration (auto-fix on failure) is future work.
