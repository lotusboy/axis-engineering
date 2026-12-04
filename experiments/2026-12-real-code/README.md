# Axis against a bare prompt on real code (December 2026)

## Context

Axis was written in early 2026. This experiment asks whether its prompts find more real issues than a plain
prompt on current Claude models, on real production code.

## Result in one paragraph

The handles-vs-plain experiment ([../2026-12-handles-vs-plain](../2026-12-handles-vs-plain/README.md)) used a small
library with planted defects. This experiment asks the same question on real production code with natural defects.
Two private codebases were reviewed: a Node.js Azure Functions service (T1) and its deployment tooling (T2: Bash,
Bicep and a CI pipeline). Each was reviewed by four kinds of prompt, 3 times each, on Claude Opus 5.5 at high
effort. On both targets, the Axis prompts found about as many real issues as a bare "review this code" prompt. An Axis
single pass (handles + contract) was level with the bare prompt on T1, and on T2 a little lower, with overlapping ranges. Two-Pass was
level with a bare prompt run twice and merged, at the same cost. Running the bare prompt twice and merging was
level with running it once by the pre-registered rule; on T1 the ranges only touched.

## 1. What was asked (written before any run)

- **Q1, single pass:** does Axis Pass 1 (H1: handles + contract) find more real issues than a bare prompt (C0)?
- **Q2, two reviews:** does Two-Pass (H2) find more than a bare prompt run twice and merged (C0×2)? Both cost
  about the same.
- **Q3, reviewing twice:** does C0×2 find more than C0?

Handle names against plain words were not re-tested; the earlier experiment found no difference on two models.

## 2. Method

### Material

| Target | What | Size |
|---|---|---|
| T1 | `src/` of a Node.js Azure Functions service | ~450 KB of JavaScript |
| T2 | The same service's deployment tooling: 10 Bash scripts, a Bicep template, Node build helpers, a Bitbucket pipeline | ~240 KB |

- Both are private production code. Each was exported at one fixed commit into a scratch folder; the source
  repositories were not touched.
- An earlier Axis Two-Pass review of each target, from March 2026, exists. Its findings were used only for the
  secondary "March reference" measure below. No run could read them (see Isolation).
- A third target (a TypeScript CLI) was planned and not run; see section 5.

### Conditions

| Condition | Prompt | Runs per target |
|---|---|---|
| C0 | Bare: "Review this code for defects. Cite file:line." plus the shared output format | 6 (r1–3 are C0; r1+r4, r2+r5, r3+r6 feed C0×2) |
| C0×2 | Two C0 runs merged by the shared synthesis prompt | 3 merges |
| H1 | Axis Pass 1: Seven Factors + Genba + SOLID + Pre-mortem, with the Axis Contract | 3 |
| H2 | H1 run N merged with Axis Pass 2 run N (Genba + Chaos Engineering + Poka-yoke, with the contract) | 3 Pass 2 runs + 3 merges |

- The prompts are the ones published in [../2026-12-handles-vs-plain/prompts](../2026-12-handles-vs-plain/prompts/),
  with one change: the setup line names the target ("a Node.js Azure Functions service", or "the deployment tooling
  (Bash and Bicep scripts, Node build helpers) and CI pipeline of an Azure Functions service") and says "Do not run
  any code". Installing dependencies would need the network. See [scripts/make_runs2.py](scripts/make_runs2.py).
- Per target: 12 reviews and 6 merges. Model: Claude Opus 5.5, high effort, every run a fresh subagent.

### Isolation

- Each run had its own folder holding only a copy of the code and its instructions.
- After the runs, every tool call in every transcript was checked for paths outside the run folder
  ([scripts/iso_check.py](scripts/iso_check.py)). No run read the March reviews, the owner's notes, the source
  repositories or another run's files.

### Grading (fixed before any finding was read)

1. **Blinding:** [scripts/blind2.py](scripts/blind2.py) shuffled the 12 results per target into G01–G12 (seed
   20261210 for T1, 20261211 for T2), replaced handle names with [term], and kept only severity, title, locations,
   description and evidence.
2. **Issue catalogue:** one Opus agent grouped every finding into issues, one root cause each
   ([grading-prompts/catalogue.md](grading-prompts/catalogue.md)). A script checked that each finding was assigned
   exactly once.
3. **Verdicts:** Opus agents, with read access to the code only, judged each issue real, not real or unsure, and
   gave real issues a severity P0–P3 ([grading-prompts/verdict.md](grading-prompts/verdict.md)).
4. **Spot-check:** an AI agent, not a person: Claude Fable 5.2, a different model from the graders, briefed as a
   senior engineer in the target's field and blind to the first verdicts. It re-judged 15 issues per target, drawn at random with seed 42.
5. **Measures per result:** real issues (primary; distinct issues a result's findings belong to that were judged
   real); lenient real issues (also counting secondary causes a finding names); real P0/P1 issues; not-real
   findings; precision; tokens. [scripts/analyse2.py](scripts/analyse2.py) computes them.
6. **Decision rule:** as in the earlier experiment, a difference counts only if the 3-run ranges do not overlap.

## 3. Results

### T1, service code

| Condition | Real issues | Lenient | Real P0/P1 | Not-real findings | Precision | Findings | Tokens (mean) |
|---|---|---|---|---|---|---|---|
| C0, bare | 32–42 | 43–46 | 17–19 | 0–1 | 0.98–1.0 | 32–42 | 221k |
| C0×2, bare twice merged | 41–50 | 49–51 | 18–21 | 0–1 | 0.98–1.0 | 41–50 | 629k |
| H1, Axis Pass 1 | 34–39 | 40–46 | 15–17 | 0 | 1.0 | 35–41 | 225k |
| H2, Axis Two-Pass | 38–43 | 46–51 | 16–19 | 0 | 1.0 | 39–45 | 610k |

- 488 findings grouped into 68 issues: 64 real, 3 not real, 1 unsure. 60 real issues were found by at least one result as
  the main cause of a finding; the other 4 appear only as a secondary ("also") cause, so they count only in the lenient column.
- Spot-check: the expert agent (Claude Fable 5.2) agreed with 14 of 15 verdicts and 12 of 15 severities. The one
  disagreement was an issue the grader judged not real and the expert agent judged real at P3.

### T2, deployment tooling

| Condition | Real issues | Lenient | Real P0/P1 | Not-real findings | Precision | Findings | Tokens (mean) |
|---|---|---|---|---|---|---|---|
| C0, bare | 45–53 | 50–61 | 12–15 | 0–2 | 0.96–1.0 | 47–56 | 183k |
| C0×2, bare twice merged | 49–53 | 55–64 | 12–14 | 0–2 | 0.96–1.0 | 51–56 | 565k |
| H1, Axis Pass 1 | 36–47 | 48–55 | 10–13 | 0 | 1.0 | 37–48 | 186k |
| H2, Axis Two-Pass | 42–53 | 52–60 | 14 | 0 | 1.0 | 43–54 | 569k |

- 585 findings grouped into 88 issues: 81 real, 3 not real, 4 unsure. 75 real issues were found by at least one result as
  the main cause of a finding; the other 6 appear only as a secondary ("also") cause, so they count only in the lenient column.
- Spot-check: the expert agent (Claude Fable 5.2) agreed with 14 of 15 verdicts and 13 of 15 severities. The one
  disagreement was an issue the grader marked unsure and the expert agent judged real at P2.

Merged results cost the two inputs plus the merge. Per-run figures are in [results/](results/).

### Answers

| Question | T1 | T2 |
|---|---|---|
| Q1, H1 against C0 | 34–39 against 32–42: overlap, no difference | 36–47 against 45–53: overlap (45–47), no difference; H1 lowest |
| Q2, H2 against C0×2 | 38–43 against 41–50: overlap, no difference | 42–53 against 49–53: overlap, no difference |
| Q3, C0×2 against C0 | 41–50 against 32–42: ranges touch at 41–42, no difference. Lenient: 49–51 against 43–46, no overlap | 49–53 against 45–53: overlap, no difference |

### March reference (secondary)

The serious (P0/P1) findings of the March 2026 Axis Two-Pass review of each target were matched by hand to the
issue catalogue. This list came from an Axis review, so the measure favours Axis.

| Condition | T1 (of 17) | T2 (of 11 distinct issues) |
|---|---|---|
| C0 | 11–12 | 8–10 |
| C0×2 | 13–14 | 8–10 |
| H1 | 11–13 | 5–10 |
| H2 | 11–15 | 10–11 |

All ranges overlap. On each target, one March finding was found by none of the 12 new results.

### Cost

- T1: reviews and merges 3.72M tokens; grading 0.62M.
- T2: reviews and merges 3.40M tokens; grading 0.69M.
- One review of code this size costs about 180k–230k tokens, with or without Axis.

## 4. What this does and does not show

- It shows that on two real production targets, with natural defects, an Axis prompt found no more real issues
  than a bare prompt, and Two-Pass found no more than a bare prompt run twice. This agrees with the
  planted-defect experiment on two models.
- It shows that nearly every issue reported by any condition was real (precision 0.96–1.0). On this code the
  prompts differ in how many real issues they list, not in how many false alarms they raise.
- It does **not** show that Axis never helps. Three runs per condition can show only large differences. Design
  review, Prism, Triangle and Seesaw were not tested. The value of the handles as a vocabulary for the person
  writing the prompt is not measured here.

## 5. Limits and deviations

- **No answer key.** "Real" is a grader's judgement with the code in hand, checked on a random sample of 15
  issues per target. The same model family wrote the reviews and the main verdicts.
- **Two targets, not three.** The plan had three targets. After T1 (run as a pilot to measure cost) and T2, the
  owner chose to stop: both pointed the same way, and the third target was the same kind of code as T1.
- **One model setting** (Opus 5.5, high effort), 3 runs per condition.
- **"Do not run code".** The earlier experiment let reviewers run tests; this one did not, for every condition.
  Two merge agents ran small Python scripts over the two review files they were merging (not over the target
  code), and two wrote helper files just outside their run folder. Neither touched forbidden material.
- **Private material.** The code, raw reviews, blinded files, issue catalogues and verdicts are not published,
  because they quote private production code. Outsiders cannot re-check the grades. Prompts, scripts, per-result
  numbers and token counts are published.
- **Lenient count.** As in the earlier experiment, the lenient column is reported next to the primary measure,
  not instead of it.

## 6. Files

| Path | What |
|---|---|
| [scripts/make_runs2.py](scripts/make_runs2.py), [scripts/make_syn2.py](scripts/make_syn2.py) | Build run and merge folders from the published prompts |
| [scripts/blind2.py](scripts/blind2.py) | Blinding |
| [scripts/analyse2.py](scripts/analyse2.py) | Measures per result and per condition |
| [scripts/iso_check.py](scripts/iso_check.py) | Isolation check over transcripts (private folder patterns removed) |
| [grading-prompts/](grading-prompts/) | Issue-catalogue and verdict prompts |
| [results/](results/) | Per-result measures (`results-t1.json`, `results-t2.json`), tokens per run, tokens per grading step |
