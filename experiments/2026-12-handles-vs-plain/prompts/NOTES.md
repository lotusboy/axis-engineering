# Prompt set: notes for the human checker

Sources read (read-only), all in this repository at commit dd95d23 (skill v2.3.0):
- `.agents/skills/axis-engineering/references/recipes.md`, lines 18-65 ("Deep code review (two-pass)"). This is the shipped v2 recipe. H1 and H2 are built from it.
- `.agents/skills/axis-engineering/references/vocabulary.md`. This is the source of every plain translation.
- `.agents/skills/axis-engineering/assets/contract-template.md`. This is the source of the severity scale and the Andon rule.
- `two-pass-strategy.md` (repo root). The skill says this file is "not bundled in the installed skill". It was used only to cross-check.
- `.agents/skills/axis-engineering/SKILL.md`.

How the files were built:
- Every prompt file is complete and ready to fill. The SETUP and OUTPUT blocks are pasted into each file from `common.md` by a script.
- A check confirmed each of the six prompt files contains the SETUP block exactly once and the OUTPUT block exactly once, byte-identical to `common.md`.
- Layout of each pass prompt: header line, then SETUP, then the contract, then OUTPUT. C0 has the same layout: task line, SETUP, OUTPUT.
- H1 and P1 have the same six contract keys in the same order (AXES, TARGET, STRUCTURE, EVIDENCE, ASSUMPTIONS, STOP). So do H2 and P2.
- H1 and P1 differ only on three lines: AXES, STRUCTURE, STOP. H2 and P2 differ only on the same three lines. A line-diff check confirmed this.

---

## (a) Handle to plain-text mapping

"Unpacks to" and "Evidence" are quoted verbatim from `vocabulary.md`. "Plain text used" is what appears in P1 / P2-pass2.

| Handle | Where | vocabulary.md "Unpacks to" | vocabulary.md "Evidence" | Plain text used |
|---|---|---|---|---|
| Seven Factors of Awakening | P1 AXES | "Mindful, Investigative, Energetic, Engaged, Tranquil, Concentrated, Equanimous" | "Each factor shows in the output as something done: what was checked, what was questioned, what was set aside and why" | "Mindful, investigative, energetic, engaged, tranquil, concentrated, equanimous. Evidence: each of these qualities shows in the output as something done: what was checked, what was questioned, what was set aside and why." |
| Genba | P1 AXES, P2 AXES | "Go to the source. Verify reality. Don't trust abstractions — read the actual artifact." | "File:line citations, grep results, verbatim snippets" | "Go to the source. Verify reality. Don't trust abstractions — read the actual artifact. Evidence: file:line citations, grep results, verbatim snippets." |
| SOLID | P1 AXES | "Single Responsibility, Open/Closed, Liskov, ISP, DIP." | "Principle violations with file:line" | "The Single Responsibility, Open/Closed, Liskov Substitution, Interface Segregation and Dependency Inversion principles. Evidence: principle violations with file:line." |
| Pre-mortem | P1 AXES | "Assume it already failed. Explain why." | "Concrete failure scenario with causal chain" | "Assume it already failed. Explain why. Evidence: a concrete failure scenario with a causal chain." |
| Pyramid Principle | P1 STRUCTURE | "Lead with the answer. Supporting detail below." | "BLUF + hierarchical supporting points" | "Lead with the answer. Supporting detail below. Evidence: conclusion in the first sentence, plus hierarchical supporting points." (BLUF inside the evidence rule is itself translated; see BLUF row.) |
| Chaos Engineering | P2 AXES | "Deliberately inject failures. Test resilience." | "Failure injection scenarios + system response" | "Deliberately inject failures. Test resilience. Evidence: failure injection scenarios and the system's response." |
| Poka-yoke | P2 AXES | "Mistake-proof it. Make wrong thing impossible." | "Guard mechanism that prevents error class" | "Mistake-proof it. Make the wrong thing impossible. Evidence: a guard mechanism that prevents an error class." |
| BLUF | P2 STRUCTURE; nested in Pyramid's evidence (P1); synthesis STRUCTURE | "Bottom Line Up Front. Conclusion in first sentence." | "Single-sentence verdict before details" | P2: "Conclusion in the first sentence, with severity-ordered risks. Evidence: a single-sentence verdict before details." P1 (nested): "conclusion in the first sentence". Synthesis: "Conclusion in the first sentence of the summary, then ...". |
| Andon | P1 STOP, P2 STOP | "Stop the line on a serious defect. Flag it at once and do not pass broken work downstream. In a review, keep reviewing after the flag." | "Finding flagged at the top of the report with its trigger condition" | "Stop the line on a serious defect (flag it at once and do not pass broken work downstream; in a review, keep reviewing after the flag; evidence: the finding is flagged at the top of the report with its trigger condition) — flag a critical or high finding of data loss or a security hole at the top and keep reviewing" |

---

## (b) Word counts

Counted with `wc -w` (and the same split in Python). Shared blocks: SETUP = 53 words, OUTPUT = 202 words.

| File | Total words (shared blocks included) | Own words (shared blocks excluded) | Words on the AXES / STRUCTURE / STOP lines |
|---|---|---|---|
| C0.md | 262 | 7 | n/a |
| H1.md | 335 | 80 | 36 |
| P1.md | 467 | 212 | 168 |
| H2-pass2.md | 338 | 83 | 34 |
| P2-pass2.md | 434 | 179 | 130 |
| synthesis.md | 552 | 297 | n/a |
| common.md | 312 | (includes its HTML marker comments) | n/a |

Length differences:
- P1 is 132 words longer than H1 (467 vs 335, +39% total; +165% on its own words, 212 vs 80).
- P2 is 96 words longer than H2 (434 vs 338, +28% total; +116% on its own words, 179 vs 83).
- All of each gap sits on the three translated lines (36 → 168 and 34 → 130). No other line differs.
- Consequence: prompt length is confounded with handle-vs-plain. This cannot be removed without breaking the "add nothing / drop nothing" rule.

---

## (c) Judgement calls, hard translations, and source disagreements

Each item is one decision. Items marked **CHECK** are the ones most worth a human look.

### Decisions in H1 / H2 (the handle prompts)

1. **CHECK. Header line.** H1 and P1 start "Deep code review — Pass 1 (Analytical)". H2 and P2 start "Deep code review — Pass 2 (Adversarial)". This is the recipe's own heading wording (recipes.md lines 18, 20, 30), minus "(two-pass)", which is a method name. It is identical across H and P. Risk: "Pass 1" tells the reviewer that a second pass exists, which might make it leave things for later. Without the header, the contract alone never says what the task is.
2. **TARGET.** The recipe's "[specific files]" and "[same files as Pass 1]" both became "the code in {{TARGET_DIR}}".
3. **The recipe was used, not the template, where they differ.**
   - The recipe's EVIDENCE line omits "critical findings include verbatim snippet". The template (contract-template.md line 15, SKILL.md line 66) has it. H1/H2 follow the recipe, so the snippet rule is absent.
   - The recipe's STOP line omits "the artefact does not ship until it is resolved". The template has it. H1/H2 follow the recipe.
4. **Orchestration text was left out.** The recipe's note "Run it in a new conversation or a separate subagent. Pass 1's output must not be in its context" is an instruction to the operator, not the reviewer. It is satisfied structurally (Pass 2 runs in isolation).
5. **CHECK. Pass 2 "key instruction" was left out.** two-pass-strategy.md line 43 says Pass 2 gets: "Do NOT read the Pass 1 review. Approach the code fresh. Focus on what could go wrong at runtime that a document review would miss." The shipped recipe does not contain it, and two-pass-strategy.md is not in the installed skill. H2/P2 therefore omit it. Including it would push Pass 2 harder toward runtime faults.
6. **Mutation-probe variant left out.** two-pass-strategy.md line 45 describes it as a variant for refactors, not the standard set.

### Decisions in the plain translations (P1 / P2)

7. **CHECK. Pyramid Principle and BLUF were translated.** They are not in the brief's list of names, but they are handles in vocabulary.md (Axis 2) and sit on the STRUCTURE lines. The rule "no handle name may appear anywhere" therefore covers them.
8. **CHECK. "Bottom Line Up Front" was dropped.** BLUF unpacks to "Bottom Line Up Front. Conclusion in first sentence." The first sentence is the handle's own name spelled out, so keeping it would leave a handle in the plain prompt. Only "Conclusion in first sentence" plus the evidence rule were kept. This arguably breaks "drop nothing".
9. **CHECK. SOLID is the weakest translation.** Its definition is a list of five named principles. The plain text is therefore still five named concepts, not plain behaviour. Two edits go beyond grammar: "Liskov" became "Liskov Substitution", and the acronyms "ISP" and "DIP" became "Interface Segregation" and "Dependency Inversion". Reason: an acronym is itself a compressed handle. "The ... principles" was added so the line parses.
10. **Seven Factors.** "Each factor shows ..." became "each of these qualities shows ...". Reason: "factor" only makes sense next to the handle name. The seven adjectives were lowercased after the first. Nothing else changed. A verb ("Be ...") was not added; the bare list is kept, matching how the handle sits bare on the AXES line.
11. **Evidence rules carry an "Evidence:" label.** Each translated item is "<Unpacks to text>. Evidence: <Evidence text>." The label is the column name in vocabulary.md. In H1/H2 the handle carries no evidence text at all, so the evidence rules are new content relative to H. They are included because the brief says the plain meaning is "what it activates" plus its evidence rule.
12. **CHECK. Andon wording.** The recipe line is "Andon — flag a critical or high finding ... and keep reviewing". In P, "Andon" is replaced by its definition in parentheses, then the recipe's dash and rule follow unchanged. The definition overlaps the rule ("flag ... keep reviewing" appears twice). "Stop the line" is Toyota idiom, but it is the definition's own text, so it stays. It could be misread as "halt"; the definition itself says "keep reviewing after the flag".
13. **Grammar-only edits.** "Make wrong thing impossible" became "Make the wrong thing impossible". "+" inside evidence rules became "and" (because "+" separates AXES items). Articles were added ("a concrete failure scenario", "a guard mechanism").
14. **Layout of the AXES line.** H1's AXES line is one line: "A + B + C + D". P1's is four lines, each continuation starting "  + ". The item count and separator are the same.
15. **Poka-yoke reads as a build instruction, not a review instruction.** "Mistake-proof it" tells the agent to add guards. two-pass-strategy.md glosses it for review as "(are mistake-proofing guards in place?)". P2 follows vocabulary.md as instructed. The reviewer must infer "check whether guards exist". H2 has the same ambiguity, hidden inside the handle.
16. **vocabulary.md and two-pass-strategy.md disagree on Chaos Engineering.** two-pass-strategy.md line 35 glosses it as "(what if this field is null? this list empty? this API down?)". vocabulary.md says "Deliberately inject failures. Test resilience." P2 uses vocabulary.md, as instructed. The strategy gloss is more concrete and more review-shaped.
17. **The contract key "AXES" stays in P1/P2 and appears in common.md.** It is the contract's structure, not a handle name, and the brief asks for identical structure. The grep below does not match it ("axes" is not "axis").

### Decisions in common.md (shared by every condition, so not a variable between conditions)

18. **CHECK. Severity scale in OUTPUT.** The pass recipes do not define severities; the template does. A shared scale is needed so severities are comparable and so "critical or high" in the STOP rule means something. The scale is from contract-template.md, with "guidance that would cause harm" dropped as it does not apply to a code library. Side effect: C0 also receives the Axis severity definitions.
19. **Fields added beyond the brief's list.**
    - `summary` (overall verdict). Reason: the STRUCTURE line (verdict first) needs a place to land in JSON.
    - `flagged` (boolean), plus "put flagged findings first". Reason: the STOP rule ("flag at the top") needs a place to land in JSON.
    - "One finding per distinct defect". Reason: makes script grading cleaner.
20. **`lens` wording.** "the item on your instructions' AXES line that led you to this finding (its name, or its opening words)". The "opening words" option exists because P items have no names. C0 sees this sentence and the word "AXES" too; it is told to leave `lens` empty when there is no AXES line.
21. **Assumption status values** are "verified | unknown", matching the contract's Verified/Unknown ledger. The schema's third value, "refuted", is not offered.
22. **CHECK. SETUP says "Work only inside {{TARGET_DIR}}".** Any scratch script a reviewer writes lands inside the target copy. The orchestrator should give each run a fresh copy, or diff the copy afterwards.

### Decisions in synthesis.md

The shipped synthesis is the code block at recipes.md lines 41-61. It contains one handle (BLUF) and the labels "Pass 1 / Pass 2". Exact changes:

23. Added a task line: "Merge two code reviews into one."
24. Added a paragraph naming the inputs: "{{REVIEW_A}} (Review A) and {{REVIEW_B}} (Review B)", with an explicit exception to SETUP's "do not read anything outside it". The exception is needed because the review files are outside {{TARGET_DIR}}.
25. TARGET: "Pass 1 output + Pass 2 output + [same files as Pass 1]" became "Review A + Review B + the code in {{TARGET_DIR}}".
26. TASK: "one findings table" became "one findings list" (the output is JSON).
27. Every "pass" became "review": "the two passes' severities" → "the two reviews' severities"; "If the passes contradict" → "If the reviews contradict"; "a claim a pass actually ran" → "a claim a review actually ran"; ORIGIN "(Pass 1, Pass 2, or both)" → "(Review A, Review B, or both)"; "from only one pass" → "from only one review"; "traceable to neither pass" → "traceable to neither review".
28. **CHECK. PATTERNS: two sentences removed.** "In a later round, report each earlier pattern as closed, still open, or new instance found. A pattern is closed only after its sibling sites are checked." Reason: each merge here is a single round; there are no earlier patterns. Side effect: the sibling-site check is gone too.
29. STRUCTURE: "BLUF, then findings by severity, then patterns, then held-back items" became "Conclusion in the first sentence of the summary, then findings by severity, then patterns, then held-back items". This is the only handle removed from the shipped synthesis.
30. Added JSON fields after OUTPUT: per finding `origin` ("A", "B" or "A+B") and `severity_change` (one-line reason); top level `patterns` and `held_back`. These give the ORIGIN, SEVERITY, PATTERNS and hold-back rules a place to land.
31. Not taken from two-pass-strategy.md: its conflict rule "prefer Pass 2 if it has stronger evidence ... Pass 2 reads code fresh". The recipe's neutral version is used, which also suits the "two Pass-1 runs" condition.
32. **CHECK. Grading note.** Findings in `held_back` are, by the prompt's own rule, traceable to neither review. The grader should probably score them separately, not as merged findings.
33. **CHECK. Contamination note.** The synthesis prompt is handle-free, but its inputs are not always. Reviews from H1/H2 may put handle names in their `lens` fields. So the handle-condition merges will see handle names in their input data. The plain-condition merge will not. This is a property of the condition, not of the prompt.

---

## (d) Grep: no handle name in C0, common, P1, P2-pass2, synthesis

Pattern: every handle in vocabulary.md, plus the method names, case-insensitive, whole words:

```
PAT='genba|seven factors|awakening|kaizen|shoshin|first principles|wabi-sabi|wabi|wu wei|mece|pyramid|bluf|bottom line up front|five whys|eisenhower|gang of four|fowler|solid|ddd|feathers|kent beck|hexagonal|12-factor|cognitive load|google sre|sre|red team|pre-?mortem|pre mortem|stride|chaos|muda|andon|devil|cynefin|poka-?yoke|poka|jidoka|yagni|occam|theory of constraints|chesterton|two-pass|two pass|axis'
for f in C0.md common.md P1.md P2-pass2.md synthesis.md H1.md H2-pass2.md; do grep -c -i -w -E "$PAT" $f; done
```

Output:

```
C0.md: 0 matching lines
common.md: 0 matching lines
P1.md: 0 matching lines
P2-pass2.md: 0 matching lines
synthesis.md: 0 matching lines
H1.md: 3 matching lines
H2-pass2.md: 3 matching lines
--- H matches (expected):
H1.md:5:Seven Factors
H1.md:5:Awakening
H1.md:5:Genba
H1.md:5:SOLID
H1.md:5:Pre-mortem
H1.md:7:Pyramid
H1.md:10:Andon
H2-pass2.md:5:Genba
H2-pass2.md:5:Chaos
H2-pass2.md:5:Poka-yoke
H2-pass2.md:7:BLUF
H2-pass2.md:10:Andon
```

The H1/H2 matches are the positive control: the pattern does find handles where they are meant to be.

Not matched by the grep, and present in P1 by design: "Liskov", "Open/Closed", "Single Responsibility", "Interface Segregation", "Dependency Inversion" (the SOLID definition; see item 9). Also present in all contract prompts: "INFERENCE" and "Verified/Unknown", which are contract terms, not handles.
