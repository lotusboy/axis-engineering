# Axis Contract Template

Copy and customize this template for any non-trivial task.

This file is the single source for three things: the contract template, the Andon rule, and the severity scale. Other files copy the template exactly or point here.

---

## Standard Contract

```
AXES:         [2-3 named handles]
TARGET:       [specific artifacts — files, endpoints, docs]
STRUCTURE:    [output format — Pyramid, MECE, BLUF]
EVIDENCE:     [every finding must cite file:line; reproduce it where it can be run, else label it INFERENCE; critical findings include verbatim snippet]
ASSUMPTIONS:  [maintain a Verified/Unknown ledger of all assumptions made; author comments, notes and earlier-session claims start as Unknown]
STOP:         [Andon — flag a critical or high finding of data loss or a security hole at the top of the report and keep reviewing; the artefact does not ship until it is resolved]
```

The contract is applied alongside the handles. It is not a handle, so it never appears on the AXES line.

**AXES limit:** 2-3 handles per prompt, 4 at most. See "Over-stacking" in `references/anti-patterns.md`.

**INFERENCE** means reasoned, not run. A finding is a **FACT** when a command shows it, or when a cited line states it directly and the claim is only about what the code or document says. See "Verification Theatre" in `references/anti-patterns.md`.

---

## The Andon Rule (STOP)

This is the one definition of Andon in Axis Engineering.

- **Trigger:** a critical or high finding of data loss or a security hole.
- **Behaviour:** flag it at the top of the report and keep reviewing. The artefact does not ship until it is resolved.

Andon does not end the review. A review that halts at its first serious finding misses the rest.

A protocol or a contract may add a stop condition of its own on the STOP line. For example, Prism adds a requirement that contradicts itself across two actor lenses. An added condition is defined where it is written. It does not change the rule above.

---

## Severity Scale

This is the one severity scale in Axis Engineering. Use it for every finding, so that two passes can be merged.

| Level | Name | Meaning |
|-------|------|---------|
| **P0** | critical | Data loss, a security hole, an outage, or guidance that would cause harm. |
| **P1** | high | Wrong behaviour or misleading content. Fix before it ships. |
| **P2** | medium | Should be fixed. Does not mislead. |
| **P3** | low | Polish. |
| **info** | info | A note, not a defect. |

The names in the second column are the values `review-schema.json` accepts in a finding's `severity` field.

---

## Example: Code Review Contract

```
AXES:         Shoshin + Genba + Fowler's Catalog + Pyramid Principle
TARGET:       src/services/*.ts, tests/services/*.test.ts
STRUCTURE:    Pyramid Principle (verdict first, then severity-ordered findings)
EVIDENCE:     Every finding must cite file:line. Every claim verified by grep/read.
              Critical findings must include a verbatim snippet (≤25 words) from source.
ASSUMPTIONS:  List every assumption. Mark each Verified (with evidence) or Unknown
              (with proposed verification step). Include at end of review.
STOP:         Andon — flag a critical or high finding of data loss or a security hole
              at the top of the report and keep reviewing.
```

---

## Example: Architecture Review Contract

```
AXES:         Cynefin + DDD + Hexagonal + Pre-mortem
TARGET:       docs/architecture/*.md, src/domain/**/*, src/infrastructure/**/*
STRUCTURE:    MECE (bounded contexts, then ports/adapters, then failure modes)
EVIDENCE:     Every architectural claim maps to code location or documented decision.
              Every Pre-mortem scenario includes triggering condition and impact.
ASSUMPTIONS:  Ledger tracking: domain boundaries, technology choices, scale assumptions.
STOP:         Andon (see The Andon Rule above).
```

---

## Example: Security Review Contract

```
AXES:         Red Team + STRIDE + Andon
TARGET:       src/auth/**/*, src/api/**/*, config/security*
STRUCTURE:    STRIDE categories (Spoofing, Tampering, Repudiation, Info Disclosure, DoS, Elevation)
EVIDENCE:     Every threat includes exploitation steps and concrete code location.
              Severity on the scale above (P0-P3).
ASSUMPTIONS:  Trust boundaries, threat actor capabilities, mitigations in place.
STOP:         Andon (see The Andon Rule above).
```

---

## Example: Bug Investigation Contract

```
AXES:         Genba + Five Whys + First Principles
TARGET:       Error logs, stack traces, relevant source files, related issues
STRUCTURE:   Five Whys chain leading to BLUF fix recommendation
EVIDENCE:    Log entries with timestamps. Code snippets showing error path.
             Root cause verified by reproduction or code analysis.
ASSUMPTIONS:  Error conditions, user impact scope, reproduction steps.
STOP:         Andon (see The Andon Rule above). Also flag at the top any sign
              of ongoing damage to the running system.
```

---

## Contract Checklist

- [ ] AXES: 2-3 handles across different axes (4 at most)?
- [ ] TARGET: Specific artifacts identified?
- [ ] STRUCTURE: Output format specified?
- [ ] EVIDENCE: Proof-of-work rules defined?
- [ ] ASSUMPTIONS: Verification ledger included?
- [ ] STOP: Andon rule stated, plus any stop condition specific to this task?
