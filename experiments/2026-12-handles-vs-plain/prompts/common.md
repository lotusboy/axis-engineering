<!-- Shared blocks. Each block is the text between its BEGIN and END markers. It is pasted verbatim, with no changes, into every prompt file (C0, H1, P1, H2-pass2, P2-pass2, synthesis). The markers themselves are not part of any prompt. -->

<!-- BEGIN SETUP -->
The code is a copy of a small Python library in {{TARGET_DIR}}. You may read any file there, and you may run its tests or small scripts with {{PYTHON}} (pytest is installed). Work only inside {{TARGET_DIR}}: do not read anything outside it, and do not use the network. Write your review to {{OUTPUT_FILE}}.
<!-- END SETUP -->

<!-- BEGIN OUTPUT -->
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
<!-- END OUTPUT -->
