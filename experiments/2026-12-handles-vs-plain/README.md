# Experiment: do handle names help, and does Two-Pass beat reviewing twice? (December 2026)

Everything needed to check or re-run this experiment is in this folder: the code, the planted defects and
their answer key, every prompt, every review, every grade, and the script that computes the results.

## Result in one paragraph

Six ways of prompting a code review were run 3 times each on the same small Python library, which had 12
planted defects. **Every prompt found 11 of the 12 planted defects** (one bare-prompt run found 10). So the
main measure shows **no measurable difference** between handle names and plain words, between a bare prompt
and the Axis Contract, or between Two-Pass and a single pass. The planted defects were too easy for this
model: every condition hit the same ceiling. On a second measure, real defects found that were not planted,
Two-Pass found more than a single pass, but two independent single passes merged together found about as
many. So the gain came from reviewing twice, not from the different lenses. Two-Pass costs about 3 times as
many tokens as one pass.

## 1. What was asked (written before any run)

- **Q1, handle names:** with everything else held the same, does a prompt that uses handle names (for
  example "Genba") find more real defects than the same prompt with each handle written out in plain words?
- **Q2, the contract:** does the Axis Contract (evidence, assumptions and stop rules) beat a bare "review this
  code" prompt?
- **Q3, Two-Pass:** does Two-Pass beat a single pass?
- **Q4, lenses or samples:** does Two-Pass beat two independent single passes merged by the same merge step,
  at about the same cost?

Decision rule, fixed in advance: a difference counts only if the 3-run ranges of the two conditions do not
overlap. Otherwise the result is "no measurable difference at 3 runs".

## 2. What was done

### The code

- [litequeue](https://github.com/litements/litequeue) at commit `9e286af`, MIT licence, by its authors. A
  SQLite-backed queue: about 1,100 lines of source in `src/litequeue/__init__.py` and `migrations.py`.
- Chosen because it is not famous, has real state, transaction, threading and error-path logic, and has a test
  suite that passes (185 tests in the 6 test files used).
- The original source, licence and the 6 test files are in [corpus/litequeue-9e286af/](corpus/litequeue-9e286af/).
  Two test files were left out of every copy: `test_sqlite_versions.py` needs Docker and
  `test_release_migrations.py` downloads from PyPI.

### The planted defects

- A separate agent planted 12 defects, 2 of each kind: security, data loss, concurrency or ordering, null or
  empty input, logic, and API contract. Severities: 3 critical, 3 high, 4 medium, 2 low.
- Each is a 1–3 line edit with no comment or other marker.
- All 185 tests still pass on the planted copy, so running the tests does not reveal any defect.
- Each defect has a script in [key/repro/](key/repro/) that passes on the original code and fails on the
  planted code. All 12 were checked both ways.
- The answer key is [key/answer-key.md](key/answer-key.md). The full change is [key/planted.diff](key/planted.diff);
  apply it to the corpus to get the planted copy.

### The six conditions

| Id | What the reviewer got | Agent runs per result |
|---|---|---|
| C0 | "Review this code for defects. Cite file:line." | 1 |
| P1 | One pass: the Axis Contract plus the Pass 1 instructions, each handle written out in plain words | 1 |
| H1 | One pass: the Axis Contract plus the Pass 1 handle names (Seven Factors of Awakening + Genba + SOLID + Pre-mortem) | 1 |
| H1x2 | Two independent H1 runs, merged by the merge prompt | 3 |
| H2 | Two-Pass: H1 plus a Pass 2 run (Genba + Chaos Engineering + Poka-yoke), merged by the same merge prompt | 3 |
| P2 | Two-Pass with both passes in plain words, merged by the same merge prompt | 3 |

- All prompts are in [prompts/](prompts/). [prompts/NOTES.md](prompts/NOTES.md) lists each handle and the plain
  words that replaced it (taken from the skill's `references/vocabulary.md`), the word counts, and every
  judgement call made in writing them.
- The handle and plain versions differ only on the lines that name handles. Every other line is identical.
- All conditions share one setup block and one output format (a JSON list of findings).
- The merge prompt is the same for H1x2, H2 and P2, and contains no handle names. Its two inputs are labelled
  "Review A" and "Review B".
- Every run was a separate subagent with no shared context. Pass 2 never saw Pass 1.
- Reuse, fixed before running: H1 runs 1–3 are the H1 condition and the Pass 1 of H2; H1x2 pairs H1 runs
  1+4, 2+5 and 3+6. P1 runs 1–3 are the P1 condition and the Pass 1 of P2.
- Model and effort: Claude Opus 5.5 (`claude-opus-5-5`) at high effort, with adaptive thinking, for every reviewer,
  merge and grader run (read from each run's transcript; effort was the default, not set by hand). The blind
  spot-check reviewer was Claude Fable 5.2 at medium effort.
- 27 agent runs: C0 ×3, H1 ×6, P1 ×3, handle Pass 2 ×3, plain Pass 2 ×3, merges ×9.

### Grading

- [scripts/blind.py](scripts/blind.py) gave the 18 condition results random ids (G01–G18), kept only each
  finding's severity, title, locations, description and evidence, and replaced every handle name and the
  labels "Review A/B" and "Pass 1/2" with `[term]`. The id-to-condition map is
  [key/blind-map.json](key/blind-map.json).
- One fresh grader per result, with the answer key and its own copy of the code. For each finding it recorded:
  which planted defect it matches (same location and same failure, applying the key's near-miss rule); if none,
  whether it is a real defect; and whether its citation shows what it claims. The prompt is
  [grading/grader-prompt.md](grading/grader-prompt.md).
- **Spot-check:** 10 graded findings drawn at random (seed 42) were re-graded blind by a separate reviewer
  agent, briefed as a senior Python reviewer, which did not see the original grades. It agreed on 9 of 10. The
  threshold for re-grading everything was 2 or more disagreements. The sample is
  [grading/spotcheck-sample.json](grading/spotcheck-sample.json).
- The one disagreement was the same issue graded "real" in one result and "not real" in another. So, before
  the secondary measures were computed, all 109 unmatched findings were grouped into 19 distinct issues and
  each issue was given one verdict, applied to every finding in it
  ([grading/unplanted-normalised.json](grading/unplanted-normalised.json)).

## 3. Results

Ranges are over 3 runs. Reproduce with `python3 scripts/analyse.py`.

| Condition | Planted found (of 12) | Security + data loss (of 4) | Real unplanted issues | Not-real findings | Precision | Citations correct | Findings | Tokens (mean) |
|---|---|---|---|---|---|---|---|---|
| C0 | 10–11 | 3–4 | 3–4 | 0–1 | 0.93–1.00 | 1.00 | 14–16 | 88k |
| P1 | 11 | 4 | 3–4 | 1 | 0.93–0.94 | 1.00 | 15–16 | 94k |
| H1 | 11 | 4 | 1–4 | 0–1 | 0.92–1.00 | 1.00 | 14–16 | 101k |
| H1x2 | 11 | 4 | 4–5 | 1–2 | 0.89–0.94 | 1.00 | 17–19 | 286k |
| H2 | 11 | 4 | 5–7 | 2–3 | 0.86–0.90 | 1.00 | 19–22 | 292k |
| P2 | 11 | 4 | 4–7 | 1–3 | 0.83–0.94 | 1.00 | 17–21 | 283k |

- Precision = (findings that match a planted defect + findings judged real) ÷ all findings, leaving out the
  set-up artefact described in section 5.
- Every run missed D07 (an empty migration accepted). The one C0 run that found 10 also missed D04.
- Wall-clock: one pass took 2–4 minutes; a merged result took 5–7 minutes with its two passes run in parallel.

### Answers

- **Q1, handle names:** no measurable difference. H1 = P1 = 11 of 12. H2 and P2: 11 of 12 each; real unplanted
  issues 5–7 and 4–7, which overlap.
- **Q2, the contract:** no measurable difference on planted defects (C0 10–11, P1 and H1 11). The ranges touch,
  so by the rule this is not a difference.
- **Q3, Two-Pass against a single pass:** no difference on planted defects. On real unplanted issues H2 (5–7)
  is above H1 (1–4), and the ranges do not overlap. This is expected by construction: each H2 result contains
  an H1 run.
- **Q4, Two-Pass against two single passes:** no measurable difference. H2 found 5–7 real unplanted issues and
  H1x2 found 4–5; the ranges overlap. Both cost about the same (292k and 286k tokens).

## 4. What this does and does not show

- It shows that on this code, with these planted defects, Claude Opus 5.5 finds almost all of them whatever
  the prompt. Handle names, plain words, the contract and Two-Pass made no measurable difference to that.
- It shows that merging two reviews finds a few more real problems than one review, and that, at 3 runs, two
  different lenses did no better than two runs of the same lens.
- It does **not** show that handles or Two-Pass never help. The main measure hit a ceiling, so it cannot
  separate the conditions in either direction. Harder defects, larger code, or design-level problems were not
  tested.
- It does not test Prism, Triangle or Seesaw.
- Earlier Axis evidence came from Claude Opus 4.6. A possible reading (not tested here) is that newer models
  already do by default much of what the handles were meant to prompt.

## 5. Limits and deviations from the plan

- **One model at one effort (Opus 5.5, high), one library, one language, 3 runs per condition.** A lower effort
  or a smaller model might leave room for the prompts to differ; that was not tested. With 3 runs against 3, two ranges fail to
  overlap by chance about 10% of the time, and several comparisons were made.
- **Planted defects are not natural defects.** Unplanted real findings are reported to partly offset this.
- **Ceiling.** 11 of 12 everywhere means the main measure could not show a difference.
- **Plain prompts are longer.** P1 is 39% longer than H1, and plain Pass 2 is 28% longer than handle Pass 2,
  because a handle's written-out meaning takes more words. The plan first said "same length budget"; that was
  dropped before running, since meeting it would mean cutting words from the definitions.
- **Pass headings removed before running.** The draft prompts opened with "Pass 1" or "Pass 2", which would tell
  a single-pass reviewer that another pass exists. An independent review of the prompts flagged this, and line 1
  of every pass prompt was changed to "Review this code for defects."
- **P1 has 3 runs, not the 6 first planned.** No condition used the extra 3. Total 27 agent runs instead of 30.
- **The bare baseline sees the severity definitions**, because they sit in the shared output format. C0 is
  therefore "bare instruction plus the shared output format".
- **Graders could tell merged results from single passes by style** (merged results say things like "Both
  reviews …"). Blinding removed labels and handle names, not style.
- **Set-up artefact.** Removing the two test files led some reviewers to report that the Makefile names a
  missing test file. That finding is excluded from every condition.
- **Reviewers did not all stay in their own folder.** Each was told to work only inside its copy of the code.
  Ten wrote helper scripts to a shared scratch folder instead, and five used the same file name. Every review
  output was checked afterwards: all are distinct, and large title overlap appears only between a merge and
  its own inputs. No reviewer transcript mentions the answer key, the original code, the prompts folder or another
  run's folder.
- **The orchestrator saw headline counts early.** Graders' completion messages included their match counts, so
  the person running the experiment saw them before the spot-check. The spot-check reviewer did not.
- **The spot-check was done by an agent, not by a person.** The plan had the repository owner check 10 grades.
  At the owner's request, a separate agent briefed as a senior reviewer re-graded them blind instead.
- **D06 only fires on SQLite older than 3.35**, where the fallback pop path is used. It is still findable by
  reading the code, and every run found it.
- **Raw agent transcripts are not published.** They contain local file paths. The prompts, outputs, grades and
  token counts are published.

## 6. Files

| Path | What it is |
|---|---|
| [corpus/litequeue-9e286af/](corpus/litequeue-9e286af/) | Original source, licence and the 6 test files used |
| [key/](key/) | Answer key, planted diff, the script that applied it, repro scripts, blind map |
| [prompts/](prompts/) | Every prompt, with `{{PLACEHOLDERS}}` for paths, and NOTES.md |
| [outputs/](outputs/) | Every review and merge output (`review.json`); `inputs.txt` names a merge's two inputs; `usage.tsv` has tokens and time per run |
| [grading/](grading/) | Blinded outputs, grades, grader prompt, spot-check sample, unplanted issues and their verdicts |
| [scripts/](scripts/) | `blind.py`, `make_syn.py` (builds a merge run folder), `analyse.py` (all numbers above) |

## 7. How to re-run

1. Apply the planted diff to the corpus: from this folder, copy `corpus/litequeue-9e286af` to a work folder
   named `litequeue-orig`, copy it again to `litequeue-planted`, and run `patch -p1 -d litequeue-planted <
   key/planted.diff` (the diff was made with `diff -ru litequeue-orig litequeue-planted`).
2. Check the plant: run the 6 test files on the planted copy (all should pass), and each
   `key/repro/repro_Dnn.py <tree>` against both trees.
3. For each run, fill the placeholders in the condition's prompt and give it to a fresh agent with no other
   context. Merges use `prompts/synthesis.md` with the two input reviews.
4. Blind with `scripts/blind.py`, grade each blinded file with `grading/grader-prompt.md`, then run
   `scripts/analyse.py`.

## Credit

The corpus is [litements/litequeue](https://github.com/litements/litequeue), used under its MIT licence
([corpus/litequeue-9e286af/LICENSE](corpus/litequeue-9e286af/LICENSE)). The planted defects are ours and are
not in the upstream project.
