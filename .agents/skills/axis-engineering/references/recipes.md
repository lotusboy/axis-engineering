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
ASSUMPTIONS: Ledger with Verified/Unknown for each assumption
STOP: Andon — flag a critical or high finding of data loss or a security hole at the top and keep reviewing
```

Pass 2 (Adversarial). Run it in a new conversation or a separate subagent. Pass 1's output must not be in its context; the instruction alone is not isolation.
```
AXES: Genba + Chaos Engineering + Poka-yoke
TARGET: [same files as Pass 1]
STRUCTURE: BLUF with severity-ordered risks
EVIDENCE: Failure scenarios with triggering conditions; every finding cites file:line
ASSUMPTIONS: Ledger with Verified/Unknown for each assumption
STOP: Andon — flag a critical or high finding of data loss or a security hole at the top and keep reviewing
```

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
ASSUMPTIONS: Ledger with Verified/Unknown for each assumption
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
AXES: Genba + Five Whys + Andon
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

Agent TQ:
```
CONSTRAINT: Optimize Time + Quality, sacrifice Cost
[Task description]
OUTPUT: Architecture + Assumptions + Tradeoffs + Risks
```

Agent TC:
```
CONSTRAINT: Optimize Time + Cost, sacrifice Quality
[Same task description]
OUTPUT: Architecture + Assumptions + Tradeoffs + Risks
```

Agent CQ:
```
CONSTRAINT: Optimize Cost + Quality, sacrifice Time
[Same task description]
OUTPUT: Architecture + Assumptions + Tradeoffs + Risks
```

Synthesis:
```
AXES: Cynefin + MECE
TARGET: TQ output, TC output, CQ output
STRUCTURE: Convergences + Divergences + Blind Spots
EVIDENCE: Cite specific agent outputs for each finding
```

## Prism Protocol Recipes

Use Prism for **modelling**: turning raw customer materials (SOWs, transcripts, samples) into a stable, reviewable outline of the system. Different problem from Triangle — Prism asks "which viewpoint are we missing?", not "which constraint do we sacrifice?".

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

STOP: Andon — halt if a requirement is genuinely contradictory across two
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

**Use `axis-validate` to enforce the contract deterministically.**

This closes the methodology loop: AI produces output → linter validates → pass/fail. The output schema (`assets/review-schema.json`) and linter (`scripts/axis-validate.py`) convert the Axis Contract from a prompt instruction (soft) into an enforced invariant (hard).

**Invocation:**
```bash
python scripts/axis-validate.py <review.json> --repo-path .
```

**Checks performed:**
1. **Citation coverage:** Every `defect` and `fact` finding must have ≥1 citation
2. **Citation resolution:** Cited files exist; line numbers in range
3. **Handle firing:** Every handle in `contract.axes` owns ≥1 finding (guards against cargo-culting)
4. **Ledger integrity:** Assumptions array present; tracks unknown vs verified
5. **Andon rule:** Critical/high `data-loss`/`security` defects must have `stop_triggered: true`

**Exit codes:**
- `0` — All checks passed (conformant)
- `1` — Hard failures (must fix citations, handles, or Andon)
- `2` — Advisory warnings only (schema version drift)

**CI Integration:**
```yaml
- name: Install validator dependencies
  run: pip install jsonschema
- name: Validate Axis Review Output
  run: python scripts/axis-validate.py review-output.json --repo-path .
  if: always()  # Run even if previous steps fail
```

This enables the path toward software score 9+ on the Axis methodology — the automated validator provides deterministic output checking that previously required manual verification. Closed-loop regeneration (auto-fix on failure) is future work.
