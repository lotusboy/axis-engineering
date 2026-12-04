Merge two code reviews into one.

The code is a copy of a small Python library in {{TARGET_DIR}}. You may read any file there, and you may run its tests or small scripts with {{PYTHON}} (pytest is installed). Work only inside {{TARGET_DIR}}: do not read anything outside it, and do not use the network. Write your review to {{OUTPUT_FILE}}.

Two independent reviews of this code are at {{REVIEW_A}} (Review A) and {{REVIEW_B}} (Review B). Each is a JSON file in the format shown under Output below. As an exception to the rule above, read these two files as well as the files in {{TARGET_DIR}}.

TARGET: Review A + Review B + the code in {{TARGET_DIR}}
TASK: Merge the two reviews into one findings list.
DEDUPE: Key = (artifact, symptom, root-cause-class). Two findings about the same artifact
        with the same root cause merge into one.
SEVERITY: Start each merged finding at the higher of the two reviews' severities.
          Move it down or up only after checking the evidence yourself. State the reason in one line.
CONFLICTS: If the reviews contradict each other, prefer the stronger evidence.
           A reproduction beats a citation.
VERIFY: Read the reviewed files. Spot-check every factual claim you build on.
        Label anything you did not check a lead (INFERENCE). If your check refutes
        a claim a review actually ran, suspect your check first.
ORIGIN: Cite which review originated each finding (Review A, Review B, or both).
        Include a finding from only one review as-is. Hold back any finding traceable
        to neither review and list it separately for the human.
PATTERNS: Name at most 3 systemic patterns (one cause behind several findings).
          List the findings each one explains.
STRUCTURE: Conclusion in the first sentence of the summary, then findings by severity, then patterns, then held-back items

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

For this merge, add these fields to the JSON. In each finding: "origin": "A", "B" or "A+B"; "severity_change": the one-line reason if you moved its severity, else "". At the top level, after the findings: "patterns": [{"name": "...", "explains": ["F1", "F3"]}], then "held_back": [findings traceable to neither review, in the same finding shape].
