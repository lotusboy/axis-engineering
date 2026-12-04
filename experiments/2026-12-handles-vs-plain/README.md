# Experiment: do handle names help, and does Two-Pass beat reviewing twice? (December 2026)

Everything needed to check or re-run this experiment is in this folder: the code, the planted defects and
their answer key, every prompt, every review, every grade, and the script that computes the results.

## Context

Axis was written in early 2026, when AI models needed more steering to review thoroughly and to report findings in
a form you could fix from. This experiment asks whether that steering still adds anything on current models. On
code review it no longer adds measurable findings: our view is that today's models do most of what Axis spells out
without being asked. Axis still gives a review a consistent shape that is easy to act on.

## Result in one paragraph

Six ways of prompting a code review were run 3 times each on the same small Python library, which had 12
planted defects. **Every prompt found 11 of the 12 planted defects** (one bare-prompt run found 10). So the
main measure shows **no measurable difference** between handle names and plain words, between a bare prompt
and the Axis Contract, or between Two-Pass and a single pass. The planted defects were too easy for this
model: every condition hit the same ceiling. On a second measure, real defects found that were not planted,
Two-Pass found more than a single pass, but two independent single passes merged together found about as
many. So the gain came from reviewing twice, not from the different lenses. Two-Pass costs about the same as
any two passes merged (292k and 286k tokens), which is about 3 times one pass. An Axis single pass costs
7–15% more tokens than the bare prompt (94k–101k against 88k).

**Repeat on Claude Sonnet 5.5 at low effort**, to see whether a weaker setting leaves room for the prompts to
matter. Scores dropped to 8–10 of 12, so there was no ceiling. Handle names still made no measurable
difference, and the bare prompt did as well as any Axis single pass. The one clear gain again came from
reviewing twice: two runs of the same Pass 1 merged (H1x2) found 10 in every run, above a single Pass 1 (9).
Two-Pass (9–10) did not beat that, at about the same cost (189k and 186k tokens). An Axis single pass cost 3%
more tokens than the bare prompt (66k against 64k).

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
- Model and effort (main run): Claude Opus 5.5 (`claude-opus-5-5`) at high effort, with adaptive thinking, for every reviewer,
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

Ranges are over 3 runs. Reproduce with `python3 scripts/analyse.py` (Opus) and
`python3 scripts/analyse.py sonnet-low` (Sonnet).

### Opus 5.5, high effort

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
- The lenient count equals the strict count for every Opus run (no Opus finding covered two planted defects);
  see the Sonnet section below.

### Answers (Opus)

- **Q1, handle names:** no measurable difference. H1 = P1 = 11 of 12. H2 and P2: 11 of 12 each; real unplanted
  issues 5–7 and 4–7, which overlap.
- **Q2, the contract:** no measurable difference on planted defects (C0 10–11, P1 and H1 11). The ranges touch,
  so by the rule this is not a difference.
- **Q3, Two-Pass against a single pass:** no difference on planted defects. On real unplanted issues H2 (5–7)
  is above H1 (1–4), and the ranges do not overlap. This is expected by construction: each H2 result contains
  an H1 run.
- **Q4, Two-Pass against two single passes:** no measurable difference. H2 found 5–7 real unplanted issues and
  H1x2 found 4–5; the ranges overlap. Both cost about the same (292k and 286k tokens).

### Repeat: Sonnet 5.5, low effort

Same prompts, same planted code, same structure and the same reuse pairs. Only the reviewer and merge model
changed (`claude-sonnet-5-5`, effort low). Grading was unchanged: Opus 5.5 at high effort, the same grader
prompt, a new random blinding (seed 20261205). This repeat was decided after the Opus results were known.

| Condition | Planted found, strict (of 12) | Lenient | Security + data loss (of 4) | Real unplanted issues | Not-real findings | Precision | Citations correct | Findings | Tokens (mean) |
|---|---|---|---|---|---|---|---|---|---|
| C0 | 9–10 | 10–11 | 2–3 | 1 | 0–1 | 0.91–1.00 | 1.00 | 10–12 | 64k |
| P1 | 8–9 | 10 | 2 | 0–2 | 1–2 | 0.82–0.90 | 1.00 | 10–12 | 66k |
| H1 | 9 | 10 | 2 | 0–1 | 2 | 0.82–0.83 | 0.92–1.00 | 11–12 | 66k |
| H1x2 | 10 | 11 | 3 | 1 | 2–3 | 0.79–0.85 | 0.92–1.00 | 13–14 | 186k |
| H2 | 9–10 | 10–11 | 2–3 | 1–3 | 2 | 0.85–0.87 | 1.00 | 13–15 | 189k |
| P2 | 9 | 10–11 | 2–3 | 0–2 | 1–4 | 0.69–0.91 | 0.92–1.00 | 11–14 | 183k |

- **Every Sonnet run reported both SQL injections (D01 in `done()`, D02 in `get()`) as one finding.** The
  strict rule, fixed in advance, lets one finding count for one planted defect only, so every Sonnet run
  loses one of the two. The graders recorded the second defect in their notes. "Lenient" adds a planted defect
  that the grader's note says the same finding also covers. This column was added after the Sonnet grades
  were seen; the strict column is the pre-registered measure.
- 8 of the 9 Sonnet single passes missed D04 (Ctrl-C skips the rollback). 5 of the 9 merged results found it.
- Every run again missed D07.
- Spot-check: 10 graded findings drawn at random (seed 42) were re-graded blind by the same independent
  reviewer set-up. It agreed on all 10.
- Unplanted findings were grouped into issues with one verdict each, reusing the Opus issue ids and verdicts
  where the root cause was the same ([grading-sonnet-low/unplanted-normalised.json](grading-sonnet-low/unplanted-normalised.json)).

### Answers (Sonnet)

- **Q1, handle names:** no measurable difference. Strict: H1 9, P1 8–9 (overlap). H2 9–10, P2 9 (overlap).
  Lenient: H1 = P1 = 10.
- **Q2, the contract:** no measurable difference. The bare prompt C0 (9–10 strict, 10–11 lenient) was at least
  as good as P1 and H1, with fewer not-real findings.
- **Q3, Two-Pass against a single pass:** no measurable difference. H2 9–10 against H1 9; the ranges touch.
- **Q4, Two-Pass against two single passes:** no measurable difference. H1x2 found 10 in every run (strict) and
  H2 found 9–10, at about the same cost.
- **Merging two runs of the same pass against one pass** (not one of the four questions): H1x2 (10 strict,
  11 lenient) is above H1 (9 strict, 10 lenient), and the ranges do not overlap. Reviewing twice helped.

## 4. What this does and does not show

- It shows that on this code, with these planted defects, Claude Opus 5.5 finds almost all of them whatever
  the prompt. Handle names, plain words, the contract and Two-Pass made no measurable difference to that.
- It shows that with a weaker setting (Sonnet 5.5, low effort), where there was room to improve, handle names
  and the contract still made no measurable difference, and a bare prompt did as well as an Axis single pass.
- On both models, the one gain that cleared the rule came from reviewing twice and merging. On Sonnet,
  merging two runs of the same pass beat one pass on planted defects. Two different lenses (Two-Pass) did no
  better than two runs of the same lens.
- It shows that merging two reviews finds a few more real problems than one review, and that, at 3 runs, two
  different lenses did no better than two runs of the same lens.
- It does **not** show that handles or Two-Pass never help. On Opus the main measure hit a ceiling. On Sonnet
  it did not, but 3 runs per condition can only show large differences. Harder defects, larger code, or
  design-level problems were not tested.
- It does not test Prism, Triangle or Seesaw.
- Earlier Axis evidence came from Claude Opus 4.6. A possible reading (not tested here) is that newer models
  already do by default much of what the handles were meant to prompt.

## 5. Limits and deviations from the plan

- **Two model settings (Opus 5.5 high, Sonnet 5.5 low), one library, one language, 3 runs per condition.**
  The Sonnet repeat was added after the Opus results were known; it was not in the original plan.
- **The lenient count was added after the Sonnet grades were seen.** It is reported next to the pre-registered
  strict count, not instead of it. With 3 runs against 3, two ranges fail to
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
| [outputs/](outputs/) | Opus: every review and merge output (`review.json`); `inputs.txt` names a merge's two inputs; `usage.tsv` has tokens and time per run |
| [outputs-sonnet-low/](outputs-sonnet-low/) | The same for the Sonnet repeat |
| [grading/](grading/) | Opus: blinded outputs, grades, grader prompt, spot-check sample, unplanted issues and their verdicts |
| [grading-sonnet-low/](grading-sonnet-low/) | The same for the Sonnet repeat (blind map: `key/blind-map-sonnet-low.json`) |
| [scripts/](scripts/) | `make_runs.py` (builds the 18 single-pass run folders), `make_syn.py` (builds a merge run folder), `blind.py`, `analyse.py` (all numbers above) |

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
