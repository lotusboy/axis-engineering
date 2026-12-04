# Axis Engineering — Automated Contract Validation

> A deterministic linter that checks the format of a structured review against the Axis Contract. It checks form, not truth.
>
> See also: [main methodology](README.md) | [vocabulary](vocabulary-quick-ref.md) | [two-pass strategy](two-pass-strategy.md)

---

## The Problem

The Axis Contract is a powerful prompt discipline, but it relies on the AI self-reporting compliance. Nothing prevents an AI from leaving out the citations, naming a handle that produced no finding, or dropping the assumptions list. The contract is a soft constraint — you trust the output rather than verifying it.

`axis-validate` makes the format of the contract mechanical: a deterministic Python linter that reads a structured review document and enforces the contract's format rules with real exit codes.

### What it does not check

**The tool checks form, not truth. A citation that resolves is not a citation that supports the claim.**

- It checks that a cited file exists and that the cited line number is in range. It does not read the line.
- It checks that each contract handle owns a finding. It does not check that the finding is sound.
- It checks that the assumptions list is present. It does not check that a `verified` assumption was verified.

A review can pass every check and still be wrong. A person, or a second review pass, must still open each cited line and confirm it shows what the finding claims.

---

## What It Validates

Seven checks run against every review document. The name in the second column is the name printed in the report.

| # | Check | Report name | What it enforces |
|---|-------|-------------|-----------------|
| 1 | **Schema version** | `schema_version` | Document declares a supported `schema_version` (`1.0.0` or `1.1.0`) |
| 2 | **Schema conformance** | `schema_conformance` | Document shape matches `review-schema.json` (requires `jsonschema`) |
| 3 | **Citation coverage** | `citations` | `findings` is a list, and every `defect` and `fact` finding has ≥1 `file:line` citation |
| 4 | **Citation resolution** | `resolution` | Every cited file exists inside `--repo-path`; every cited line number is in range |
| 5 | **Handle firing** | `handles` | Every handle named in `contract.axes` owns ≥1 finding |
| 6 | **Ledger integrity** | `ledger` | `assumptions` list is present (an empty list `[]` passes; a missing list fails) |
| 7 | **Andon rule** | `andon` | `contract.stop` is `"Andon"` or `"None"` (a missing stop rule fails); under `"Andon"`, critical/high `data-loss` or `security` defects have `stop_triggered: true` |

Checks 1 and 3–7 are hard checks. They run, and can fail, with or without `jsonschema`. Check 2 is the only check that can be advisory.

**Exit codes:**

| Code | Meaning |
|------|---------|
| `0` | All seven checks passed — format conformant |
| `1` | At least one hard failure: any of checks 1 and 3–7 failed, check 2 found a shape violation, or `--require-schema` was passed and check 2 could not run (`jsonschema` is not installed, or `review-schema.json` is missing). Also returned when the review file cannot be read (file not found, invalid JSON, no JSON block in a Markdown file, or the document is not a JSON object) |
| `2` | Advisory — no hard failure, but check 2 did not run because `jsonschema` is not installed (or `review-schema.json` is missing). Also returned for a command-line usage error |

An unsupported `schema_version` is a hard failure (exit `1`), not an advisory.

---

## Setup

```bash
# From the skill directory
pip install -r scripts/requirements.txt   # installs jsonschema for full enforcement
```

Without `jsonschema`, schema shape checks (check 2) degrade to advisory (exit 2). All other checks run regardless.

---

## Usage

```bash
# From the skill directory (.agents/skills/axis-engineering/, or .claude/skills/axis-engineering/ for Claude Code)
python scripts/axis-validate.py <review.json> --repo-path <path-to-repo>

# With strict schema enforcement (recommended for CI)
python scripts/axis-validate.py <review.json> --repo-path <path-to-repo> --require-schema

# Validate the shipped example (run from skill dir)
python scripts/axis-validate.py assets/review-example.json --repo-path . --require-schema
```

`--repo-path` is the root against which citation file paths are resolved. For validating a review of your own codebase, pass the path to that repo.

---

## Output

This is the report for the shipped example:

```
axis-validate: Contract Conformance Report
==========================================

Overall: 7/7 checks passed

  schema_version: Schema version: 1.1.0 ✓
  schema_conformance: Schema conformance: valid ✓
  citations: Citation coverage: 3/3 ✓
  resolution: Citation resolution: 11/11 ✓
  handles: Handle firing: SOLID, STRIDE, YAGNI ✓
  ledger: Ledger integrity: 2 unknown, 1 verified, 0 refuted ✓
  andon: Andon rule: All critical/high security/data-loss defects have stop_triggered ✓

All checks passed. Format conformant.
Note: this checks form, not truth. A citation that resolves is not a citation that supports the claim.
```

Failures report the specific finding IDs and violations, not just a pass/fail count.

The closing line follows the exit code:

| Exit | Closing line |
|------|--------------|
| `0` | `All checks passed. Format conformant.` |
| `1` | `N hard failure(s). Failures must be resolved before review is accepted.` |
| `2` | `No hard failures, but the schema shape was not checked. Format not fully verified.` |

---

## Review Document Format

Reviews must be valid JSON conforming to `assets/review-schema.json`. The required top-level fields:

```json
{
  "schema_version": "1.1.0",
  "contract": {
    "axes": ["SOLID", "STRIDE"],
    "structure": "Pyramid",
    "stop": "Andon"
  },
  "bluf": "One-sentence verdict.",
  "findings": [
    {
      "id": "F1",
      "handle": "SOLID",
      "severity": "critical",
      "type": "defect",
      "category": "security",
      "claim": "Specific, grounded claim.",
      "citations": [{"file": "src/auth.ts", "line": 42}],
      "stop_triggered": true
    }
  ],
  "assumptions": [
    {"statement": "...", "status": "verified", "evidence": "..."}
  ]
}
```

**Key rules:**
- `type` must be one of: `defect`, `recommendation`, `fact`, `absence`
- `defect` and `fact` findings **must** have citations
- Always set `category` on findings — omitting it triggers conservative Andon treatment (any `critical`/`high` defect without a category is treated as Andon-relevant)
- `contract.stop` must be `"Andon"` or `"None"` — a review with no stop rule fails
- `stop_triggered: true` is required for `critical` or `high` `security`/`data-loss` defects when `contract.stop` is `"Andon"`
- `assumptions` must be present — write `[]` if the review made none

See `assets/review-example.json` for a complete worked example. It reviews `assets/fixtures/login.ts`. Each citation in the example points at the fixture line that shows the claim, and a regression test pins that.

---

## CI Integration

Add to your CI pipeline to gate merges on contract conformance:

```yaml
- run: pip install -r .agents/skills/axis-engineering/scripts/requirements.txt
- run: |
    python .agents/skills/axis-engineering/scripts/axis-validate.py \
      review.json \
      --repo-path . \
      --require-schema
```

Exit `0` from this gate means the review is well-formed. It does not mean the findings are true.

The `axis-validate-ci.yml` workflow in this repo runs the full regression suite (with and without `jsonschema`) on every push and PR.

---

## Regression Tests

```bash
# Run from repo root
python .agents/skills/axis-engineering/scripts/test_axis_validate.py
```

The suite has 26 tests. The same command runs in both modes:

- **With `jsonschema` installed:** all 26 tests run.
- **Without `jsonschema`:** 14 tests run (8, 9, 14–17, 19–26). The other 12 (1–7, 10–13, 18) are skipped, because they expect a result that needs the schema check.

Both modes must exit 0. The suite is the safety net for the validator — do not merge changes to `axis-validate.py` without running it.
