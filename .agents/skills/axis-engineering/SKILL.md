---
name: axis-engineering
description: AI Operating System with 36 behavior handles for critical thinking, plus four protocols — Prism (modelling raw materials → system shape), Triangle (architecture tradeoffs), Seesaw (3-pole imbalance diagnostic), Two-Pass (review existing artefacts). Use when running any of those protocols, or when performing code review, architecture review, bug investigation, security review, domain modelling, or any task requiring structured reasoning.
license: CC-BY-4.0
compatibility: Designed for Claude Code, Devin Desktop (formerly Windsurf/Cascade), Cursor, and similar agentic tools
metadata:
  author: Steven Loftus
  version: "2.3.0"
tags: [framework, thinking, methodology, prism, triangle, seesaw, two-pass, genba, pre-mortem, stride]
---

# Axis Engineering

> Created by **Steven Loftus** (2026) — Licensed under [CC BY 4.0](LICENSE) · [GitHub](https://github.com/lotusboy/axis-engineering)

Axis Engineering is a prompt methodology that changes *how* AI thinks, not just *what* it outputs.

It does this by applying a small number of named "behavior handles" (e.g. Genba, Pre-mortem, MECE) that act as high-density tokens, activating existing reasoning patterns inside the model's training data.

## Quick Start

```
Approach with Genba and Chaos Engineering.
Cite file:line for every finding.
Before approving, run a Pre-mortem.
```

**Rule of thumb:** Pick 2–3 handles across different axes.

**For non-routine work, pick a protocol first:** Triangle (architecture tradeoffs) · Prism (modelling from raw materials) · Two-Pass (review existing artefacts) · Single-pass with handles (routine). Seesaw is a cross-cutting diagnostic that fires inside any of them. See [README.md](https://github.com/lotusboy/axis-engineering/blob/main/README.md) "Protocol selector" or `references/recipes.md` for full mechanics.

**All three multi-agent protocols save their working by default** to `axis/runs/<YYYY-MM-DD>-<subject>-<protocol>/` in the repository under review — prompts, raw outputs, synthesis — so findings can be judged against the prompts that produced them. Two-Pass has a proven file shape (see [two-pass-strategy.md](https://github.com/lotusboy/axis-engineering/blob/main/two-pass-strategy.md), not bundled in the installed skill); Prism and Triangle don't, so name their output files however fits the run. Tell the user the folder was created; skip it if they decline. Before committing a run folder to a public repository, scan it for private names (customers, people, private files or repos) and machine paths, or keep the run in a private location instead. Prompts routinely quote the materials they were given. See `references/recipes.md`.

## The Five Axes

| Axis | Question | Example Handles |
|------|----------|-----------------|
| **Dispositional** | How should it think? | Genba, Shoshin, First Principles |
| **Structural** | How should it report? | MECE, Pyramid Principle, Five Whys |
| **Pattern-oriented** | What should it recognise? | SOLID, Fowler's Catalog, DDD (software-first) |
| **Adversarial** | What should it try to break? | Chaos Engineering, Pre-mortem, STRIDE |
| **Contextual** | How big is this problem? | Cynefin, YAGNI, Poka-yoke, Chesterton's Fence |

*Note: The Pattern-oriented axis is software-specific. SOLID, DDD, Fowler's, STRIDE have no purchase on strategy docs, plans, or people/mentoring artefacts. On non-code work, skip this axis entirely or substitute a domain-appropriate pattern set.*

See `references/vocabulary.md` for the full 36-handle reference.

## Recipes (Handle Combinations)

| Task | Handles |
|------|---------|
| Config change | Poka-yoke + YAGNI |
| Code review | Shoshin + Genba + Fowler's + Pyramid |
| Architecture review | Cynefin + DDD + Hexagonal + Pre-mortem |
| Security review | Red Team + STRIDE |
| Bug investigation | Genba + Five Whys + First Principles |

## The Axis Contract Template

Use this for any non-trivial task:

```
AXES:         [2-3 named handles]
TARGET:       [specific artifacts — files, endpoints, docs]
STRUCTURE:    [output format — Pyramid, MECE, BLUF]
EVIDENCE:     [every finding must cite file:line; reproduce it where it can be run, else label it INFERENCE; critical findings include verbatim snippet]
ASSUMPTIONS:  [maintain a Verified/Unknown ledger of all assumptions made; author comments, notes and earlier-session claims start as Unknown]
STOP:         [Andon — flag a critical or high finding of data loss or a security hole at the top of the report and keep reviewing; the artefact does not ship until it is resolved]
```

This block is a copy of the template in `assets/contract-template.md`. That file also holds the one definition of the Andon rule and the one severity scale (P0-P3 and info). The contract is applied alongside the handles; it is not a handle and does not go on the AXES line.

## Execution Strategies

| Strategy | When to use | Output |
|----------|-------------|--------|
| Single pass, no contract | Routine code review | Findings |
| Single pass, with contract | Feature review | Findings + assumptions list |
| Two-pass, fresh sessions | Pre-production audit | Deduplicated findings from two isolated passes |
| Triangle Protocol | Architecture tradeoffs | 3 designs + synthesis |
| Prism Protocol | Modelling: raw materials → system shape | 3 lens-sets (+ optional N=2 synthesis) |

Do not aim for a finding count. Report what the evidence supports. Forcing a count manufactures noise.

**Cross-cutting diagnostic:** the **Seesaw Principle** fires *inside* any of the strategies above when a 3-pole tension (e.g. Test↔Design↔Implementation, Actor↔Model↔Framework) surfaces an imbalance. Log a ticket and fix upstream — don't paper over downstream.

**Measured (one run each):** with the Axis Contract, citations per finding rose from 1.5 to about 2.6. The contract prompt required citations, so this measures compliance with that instruction. Use the contract for anything above routine.

See [experiment-results.md](https://github.com/lotusboy/axis-engineering/blob/main/experiment-results.md) for full data from 9 controlled reviews and 31 real-world applications.

## Why This Works

LLMs don't "understand" Genba. The idea is that a name like "Genba mindset" brings up a **co-occurrence cluster**: the language that usually appears near it in training data, such as verification, ground-truth checking and artifact-first reasoning.

On this theory, you are using the model's existing knowledge, not teaching it something new. That is the reasoning for using compressed terms instead of verbose instructions. One test has compared a handle name with the same instruction written out in plain words, on code review only (December 2026, Claude Opus 5.5 and Sonnet 5.5). There was no measurable difference in defects found, and a bare prompt did as well. On one of the two model settings (Sonnet 5.5, low effort), merging two reviews found more than one review. See [experiments/2026-12-handles-vs-plain](https://github.com/lotusboy/axis-engineering/tree/main/experiments/2026-12-handles-vs-plain).

## Anti-patterns

- **Over-stacking:** Use 2-3 handles per prompt, 4 at most. More than that risks superficial application
- **Wrong hammer:** Using DDD for a checkbox field (use Cynefin to size first)
- **Keyword cargo-culting:** Name-dropping handles without evidence
- **Verification theatre:** Saying "I checked" without citing file:line
- **Adversarial-curdle on people/process docs:** Pointing Pre-mortem at mentoring plans or people docs without a safety rail, producing character verdicts ("Person X is disengaged") instead of plan critiques ("cadence will slip"). Every Pre-mortem finding on human systems must complete "The plan fails because...", never "Person X is..."

See `references/anti-patterns.md` for full details.

## Composition with Other Skills

Axis Engineering is designed to be **composed into** other skills rather than being technology-specific.

Example: A `bug-fixing` skill would reference Axis handles:
```
Step 1: Apply Genba to read error logs and source
Step 2: Apply Five Whys to trace root cause  
Step 3: Apply Poka-yoke to design the fix
```

This keeps Axis pure (cognitive framework) while domain skills handle technology specifics.

## Known Limitations

1. **Model specificity:** The March 2026 controlled experiments used Claude Opus 4.6. Cross-model transfer is unverified. Only the December 2026 code-review tests have run on the Claude 5 family; on those current models a plain prompt reviewed about as well as the Axis prompts.
2. **Context window decay:** Handle effects weaken over long conversations. Re-anchor periodically.
3. **Automated contract validation available:** Use `scripts/axis-validate.py` to check conformance. See Automated Contract Validation below.
4. **English-centric:** Handle effectiveness depends on English training data density.
5. **Context-independence is not model- or input-independence:** Parallel passes and lenses are blind to each other, but they share the underlying model and read the same inputs. A shared assumption survives any number of reviewers: in one field run, a design's assumption about how source documents were structured passed every review and was broken only by opening the real files; in another, two different vendors' models were both misled by the same input pack. Only contact with the real artefact breaks a shared assumption — budget at least one Genba pass against the real inputs per design cycle.

## Files in This Skill

| File | Purpose |
|------|---------|
| `SKILL.md` | Core skill — quick start, recipes, contract (this file) |
| `references/vocabulary.md` | Full 36-handle reference with Evidence/Domain fields |
| `references/recipes.md` | Extended recipe catalog |
| `references/anti-patterns.md` | Detailed anti-patterns and mitigations |
| `assets/contract-template.md` | Copy-paste contract template |
| `assets/review-schema.json` | Structured output schema for automated validation |
| `assets/review-example.json` | Worked example of valid review output |
| `assets/fixtures/login.ts` | Small source file that the worked example reviews |
| `scripts/axis-validate.py` | Deterministic linter for contract conformance |
| `scripts/test_axis_validate.py` | Regression tests for the linter |
| `scripts/requirements.txt` | Python dependency for the schema check (`jsonschema`) |
| `LICENSE` | CC BY 4.0 licence text |

## Installation

Run the installer from your project root. It installs every file in the table above to `.agents/skills/axis-engineering/` (the open standard path, scanned by Cursor, Devin Desktop (formerly Windsurf/Cascade), Codex, and GitHub Copilot):

```bash
curl -sL https://raw.githubusercontent.com/lotusboy/axis-engineering/main/install-skill.sh | bash
```

Claude Code scans `.claude/skills/`, not `.agents/skills/`. For Claude Code, add the `--claude` flag:

```bash
curl -sL https://raw.githubusercontent.com/lotusboy/axis-engineering/main/install-skill.sh | bash -s -- --claude
```

To update, run the installer again. If a download fails, it stops and leaves the existing skill unchanged.

## Automated Contract Validation

`axis-validate` runs seven checks on a structured review: schema version, schema conformance, citation coverage, citation resolution, handle firing, ledger integrity, and the Andon rule. Schema conformance needs `jsonschema`; the other six run without it. A review with no `assumptions` list fails ledger integrity (write `[]` if there are none). A review with no `contract.stop` fails the Andon rule (use `"Andon"` or `"None"`). Exit 0 means all seven checks passed and the format is conformant. Exit 1 means at least one hard failure, or the review file could not be read. Exit 2 means no hard failure, but the schema shape was not checked: `jsonschema` is not installed, or `review-schema.json` is missing. Pass `--require-schema` to turn that into exit 1. Exit 2 is also returned for a command-line usage error, so check the command before treating exit 2 as advisory. The tool checks form, not truth: a citation that resolves is not a citation that supports the claim. See [axis-validate.md](https://github.com/lotusboy/axis-engineering/blob/main/axis-validate.md) (not bundled in the installed skill) for details.

### Setup

```bash
pip install -r scripts/requirements.txt  # installs jsonschema, which the schema conformance check needs
```

### Running It

Run from the skill directory: `python scripts/axis-validate.py <review.json> --repo-path .`

### Output Schema

Use `assets/review-schema.json` for structured output format. Example:

```json
{
  "schema_version": "1.1.0",
  "contract": {
    "axes": ["SOLID", "STRIDE", "YAGNI"],
    "target": "assets/fixtures/login.ts",
    "structure": "Pyramid",
    "evidence_rule": "file:line for every finding",
    "stop": "Andon"
  },
  "bluf": "Authentication service violates SRP and exposes timing side-channel.",
  "findings": [...],
  "assumptions": [...]
}
```

See `assets/review-example.json` for a complete worked example. Validate it with:

```bash
python scripts/axis-validate.py assets/review-example.json --repo-path . --require-schema
```

### Automated Validation

`axis-validate` gives a deterministic format check: output → validator → pass/fail. The closed-loop regeneration (validate → on fail, feed failures back → regenerate) is future work.

## Provenance & Legal

Original synthesis by Steven Loftus (2026). Licensed under CC BY 4.0.

Third-party frameworks (Toyota Production System, McKinsey, etc.) remain property of their originators, used under fair use for educational purposes.
