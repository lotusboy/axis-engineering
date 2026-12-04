Check whether each reported code issue is real.

The code is a copy of {{DESC}} in {{CODE_DIR}}. You may read any file there. Do not run any code. Do not read anything outside {{CODE_DIR}} except the batch file named below, and do not use the network.

The issues to check are in {{BATCH_FILE}}. Each has an id, a title, a stated root cause, locations, and up to two example reports from reviewers. The reports may be wrong. Go to the code and check.

For each issue, decide:

- **real**: the code does what the issue says, and it would matter to a user, an operator or a maintainer (wrong result, crash, data loss, security weakness, outage risk, or a maintenance hazard a competent reviewer would ask to fix).
- **not_real**: the code does not do what the issue says, or the behaviour is intended and harmless, or the claim depends on a condition the code already prevents.
- **unsure**: you cannot tell from this code alone (for example, it depends on configuration or a service not in the copy). Say what would settle it.

For a real issue, also give its severity:
- P0 = data loss, a security hole or an outage.
- P1 = wrong behaviour; fix before it ships.
- P2 = should be fixed; does not mislead.
- P3 = polish.

Output: write a single JSON file to {{OUTPUT_FILE}}:

```json
{
  "verdicts": [
    {"id": "I001", "verdict": "real | not_real | unsure", "severity": "P0 | P1 | P2 | P3 | none",
     "evidence": "path:line and what it shows", "reason": "one or two sentences"}
  ]
}
```

Give one verdict for every issue in the batch. When done, reply with one line: counts of real, not_real and unsure.
