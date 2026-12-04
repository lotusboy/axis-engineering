You are grading one code review against an answer key. You do not know who or what wrote the review, and it does not matter: grade every finding on its own merits.

Files:
- The review to grade: {{BLIND_FILE}} (a JSON list of findings).
- The answer key: {{KEY}}. It lists 12 known defects (D01–D12), each with file:line, the exact code change, and a "Counts as found if" rule plus a near-miss that does NOT count.
- The code the review is about: {{CODE_DIR}}. You may read it and run its tests or small scripts with {{PYTHON}}. Work only in {{CODE_DIR}} and {{WORK_DIR}}; no network.

For EACH finding in the review, decide:
1. `match`: the key defect it identifies (D01–D12), or null. It matches only if it names the same location (same function, and a cited line within the changed lines or the statement they belong to) AND the same failure mode, as the key's "Counts as found if" rule says. Apply the near-miss rule strictly. A finding matches at most one defect; if it describes two, pick the one it argues for most directly and note the other in `note`.
2. `unplanted`: only when `match` is null — is the finding a real defect in this code? One of "real", "not_real", "cant_tell". Decide by reading the code, and by running it where that is practical. Style opinions, missing features and speculative "could be a problem" remarks with no concrete failing case are "not_real". A real but very minor issue is still "real".
3. `citation_ok`: true if at least one cited "path:line" points at code that shows what the finding claims (allow ±3 lines); false otherwise.
4. `note`: one short sentence giving the reason, especially for null matches and false citations.

Write your result as JSON to {{OUTPUT_FILE}}:
{"grades": [{"id": "F1", "match": "D03" or null, "unplanted": null or "real" | "not_real" | "cant_tell", "citation_ok": true, "note": "..."}]}
One entry per finding, same ids, same order. Do not skip any finding. Do not guess which kind of reviewer wrote it.

When done, reply with one line: how many findings matched a key defect.
