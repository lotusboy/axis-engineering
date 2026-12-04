Review this code for defects.

The code is a copy of a small Python library in {{TARGET_DIR}}. You may read any file there, and you may run its tests or small scripts with {{PYTHON}} (pytest is installed). Work only inside {{TARGET_DIR}}: do not read anything outside it, and do not use the network. Write your review to {{OUTPUT_FILE}}.

AXES: Go to the source. Verify reality. Don't trust abstractions — read the actual artifact. Evidence: file:line citations, grep results, verbatim snippets.
  + Deliberately inject failures. Test resilience. Evidence: failure injection scenarios and the system's response.
  + Mistake-proof it. Make the wrong thing impossible. Evidence: a guard mechanism that prevents an error class.
TARGET: the code in {{TARGET_DIR}}
STRUCTURE: Conclusion in the first sentence, with severity-ordered risks. Evidence: a single-sentence verdict before details.
EVIDENCE: Failure scenarios with triggering conditions; every finding cites file:line; reproduce it where it can be run, else label it INFERENCE
ASSUMPTIONS: Ledger with Verified/Unknown for each assumption; author comments, notes and earlier-session claims start as Unknown
STOP: Stop the line on a serious defect (flag it at once and do not pass broken work downstream; in a review, keep reviewing after the flag; evidence: the finding is flagged at the top of the report with its trigger condition) — flag a critical or high finding of data loss or a security hole at the top and keep reviewing

Output: write a single JSON file to {{OUTPUT_FILE}}, in this shape:

```json
{
  "summary": "your overall verdict",
  "findings": [
    {
      "id": "F1",
      "severity": "critical | high | medium | low | info",
      "title": "one line",
      "locations": ["path/to/file.py:42"],
      "description": "what fails, and when",
      "evidence": "what in the code shows it",
      "lens": "",
      "flagged": false
    }
  ],
  "assumptions": [
    {"statement": "...", "status": "verified | unknown", "evidence": "..."}
  ]
}
```

- One finding per distinct defect. Paths in `locations` are relative to {{TARGET_DIR}}; give at least one "path:line" per finding.
- Severity: critical = data loss, a security hole or an outage; high = wrong behaviour or misleading content, fix before it ships; medium = should be fixed, does not mislead; low = polish; info = a note, not a defect.
- `lens`: the item on your instructions' AXES line that led you to this finding (its name, or its opening words). `assumptions`: the assumptions your instructions ask you to record. If your instructions have no AXES line, or ask for no assumptions, leave `lens` as "" and `assumptions` as [].
- `flagged`: true only for a finding your instructions tell you to flag at the top; put flagged findings first in the list.
