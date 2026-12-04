Group code-review findings into issues.

You have {{N}} review results of the same code, in {{BLIND_DIR}} (files G01.json to G{{N}}.json). Each holds a list of findings with an id (F1, F2, ...), severity, title, locations, description and evidence. The code they review is in {{CODE_DIR}}; you may read it to decide whether two findings have the same cause. Do not read anything else, do not run code, and do not use the network.

TASK: build one catalogue of distinct issues across all results.

- An issue is one root cause in the code. Two findings belong to the same issue when fixing one code location (or one coherent change) would resolve both, even if they describe it differently or at different severities.
- Findings that describe the same symptom but have different causes are different issues.
- A finding that covers two or more distinct causes: assign it to the cause it describes most, and list the others in that finding's "also" field.
- Every finding in every file must appear exactly once as a primary member of exactly one issue. Use the form "G05:F12".
- Do not judge whether an issue is real or how severe it is. That is a separate step.

Output: write a single JSON file to {{OUTPUT_FILE}}:

```json
{
  "issues": [
    {
      "id": "I001",
      "title": "one line, neutral",
      "root_cause": "one or two sentences: what in the code causes it",
      "locations": ["path:line"],
      "members": ["G01:F3", "G07:F1"],
      "also": {"G02:F9": ["I014"]}
    }
  ]
}
```

Number issues I001, I002, ... in any order. When done, reply with one line: the number of issues and the number of findings assigned.
