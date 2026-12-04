#!/usr/bin/env python3
"""
Doc consistency tests for the Axis Engineering repository.

The same facts are stated in several places — the handle vocabulary appears in
four files, the Two-Pass run-folder convention in two, the contract template in
four, the Andon rule and the Prism artefact list in several. Nothing stopped those
copies drifting apart, and they did: a handle count said 34 while a fifth file
still said 33, the schema enum said "Seven Factors" while every doc said "Seven
Factors of Awakening" (which broke axis-validate at runtime), and README's
vocabulary table silently lost Chesterton's Fence while still claiming 36.

These tests make each of those a hard failure instead of something a human has
to notice.

Run with: python3 scripts/test_doc_consistency.py
"""

import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL = REPO_ROOT / ".agents" / "skills" / "axis-engineering"

VOCABULARY = SKILL / "references" / "vocabulary.md"
SCHEMA = SKILL / "assets" / "review-schema.json"
SKILL_MD = SKILL / "SKILL.md"
RECIPES = SKILL / "references" / "recipes.md"
README = REPO_ROOT / "README.md"
QUICK_REF = REPO_ROOT / "vocabulary-quick-ref.md"
TWO_PASS = REPO_ROOT / "two-pass-strategy.md"
PRISM = REPO_ROOT / "prism-protocol.md"
TRIANGLE = REPO_ROOT / "triangle-protocol.md"
EXAMPLES_README = REPO_ROOT / "examples" / "README.md"
CONTRACT_TEMPLATE = SKILL / "assets" / "contract-template.md"
ANTI_PATTERNS = SKILL / "references" / "anti-patterns.md"
EXAMPLE_REVIEW = SKILL / "assets" / "review-example.json"

# Every tracked methodology doc. The drift checks below read all of them, so a
# stale copy in a file nobody thought to list cannot hide.
ALL_DOCS = [
    README,
    SKILL_MD,
    RECIPES,
    ANTI_PATTERNS,
    VOCABULARY,
    CONTRACT_TEMPLATE,
    QUICK_REF,
    TWO_PASS,
    PRISM,
    TRIANGLE,
    EXAMPLES_README,
    REPO_ROOT / "seesaw-principle.md",
    REPO_ROOT / "hooks-architecture.md",
    REPO_ROOT / "axis-validate.md",
    REPO_ROOT / "experiment-results.md",
    REPO_ROOT / "CONTRIBUTING.md",
    REPO_ROOT / "examples" / "salesforce" / "salesforce-handles.md",
    REPO_ROOT / "examples" / "salesforce" / "salesforce-triangle.md",
]

# Shorter display names deliberately used in the one-page cheat sheet, where the
# column is narrow. Declared explicitly so a NEW unlisted variant fails the test:
# an abbreviation should be a decision someone made, not drift nobody noticed.
# Note "Seven Factors" — that exact short form leaking into review-schema.json is
# what broke axis-validate before, so aliases are permitted in prose only, never
# in the schema enum (see test_schema_enum_matches_vocabulary).
ALIASES = {
    "12-Factor": "12-Factor App",
    "Hexagonal": "Hexagonal Architecture",
    "Seven Factors": "Seven Factors of Awakening",
    "Fowler's Refactoring Catalog": "Fowler's Catalog",
}

# The Two-Pass run folder, as documented in two-pass-strategy.md and recipes.md.
RUN_FILES = [
    "00-contract.md",
    "01-pass1-prompt.md",
    "02-pass2-prompt.md",
    "03-synthesis-prompt.md",
    "04-pass1-output.md",
    "05-pass2-output.md",
    "06-synthesis.md",
]


def canonical(name: str) -> str:
    return ALIASES.get(name, name)


def bold_table_names(text: str) -> list:
    """Handle names from '| **Name** | ...' markdown table rows."""
    return [m.group(1).strip() for m in re.finditer(r"^\|\s*\*\*(.+?)\*\*\s*\|", text, re.M)]


def plain_table_names(text: str) -> list:
    """Handle names from '| Name | ...' rows (quick-ref uses no bold)."""
    names = []
    for m in re.finditer(r"^\|\s*([^|*\-\s][^|]*?)\s*\|", text, re.M):
        name = m.group(1).strip()
        if name and name != "Handle":
            names.append(name)
    return names


def section(text: str, start: str, end: str) -> str:
    return text.split(start, 1)[1].split(end, 1)[0]


def vocabulary_handles() -> list:
    return bold_table_names(VOCABULARY.read_text(encoding="utf-8"))


def test_vocabulary_has_no_duplicates():
    handles = vocabulary_handles()
    dupes = {h for h in handles if handles.count(h) > 1}
    assert not dupes, f"vocabulary.md lists the same handle twice: {sorted(dupes)}"
    print(f"✓ vocabulary.md has {len(handles)} unique handles (source of truth)")


def test_schema_enum_matches_vocabulary():
    """The schema enum must match vocabulary.md EXACTLY — no aliases.

    A mismatch here is not cosmetic: axis-validate rejects any review whose
    contract names a handle the enum doesn't carry.
    """
    handles = set(vocabulary_handles())
    enum = set(json.loads(SCHEMA.read_text(encoding="utf-8"))["$defs"]["handleEnum"]["enum"])

    missing = sorted(handles - enum)
    extra = sorted(enum - handles)
    assert not missing, f"In vocabulary.md but missing from review-schema.json enum: {missing}"
    assert not extra, f"In review-schema.json enum but not in vocabulary.md: {extra}"
    print(f"✓ review-schema.json enum matches vocabulary.md exactly ({len(enum)} handles)")


def test_readme_documents_every_handle():
    handles = set(vocabulary_handles())
    readme = section(README.read_text(encoding="utf-8"), "## Vocabulary Reference", "## The Axis Contract")
    documented = {canonical(n) for n in bold_table_names(readme)}

    missing = sorted(handles - documented)
    extra = sorted(documented - handles)
    assert not missing, f"Handles missing from README's Vocabulary Reference: {missing}"
    assert not extra, f"In README's Vocabulary Reference but not in vocabulary.md: {extra}"
    print(f"✓ README documents all {len(handles)} handles")


def test_quick_ref_documents_every_handle():
    handles = set(vocabulary_handles())
    documented = {canonical(n) for n in plain_table_names(QUICK_REF.read_text(encoding="utf-8"))}

    missing = sorted(handles - documented)
    extra = sorted(documented - handles)
    assert not missing, f"Handles missing from vocabulary-quick-ref.md: {missing}"
    assert not extra, (
        f"In vocabulary-quick-ref.md but not in vocabulary.md: {extra}. "
        f"If this is a deliberate short form, add it to ALIASES."
    )
    print(f"✓ vocabulary-quick-ref.md documents all {len(handles)} handles")


MIN_VOCABULARY_CLAIM = 10


def test_handle_count_claims_are_accurate():
    """Every claim about the SIZE OF THE VOCABULARY must match reality.

    A count claim in any wording is checked: "36 terms", "36 named handles",
    "36 behavior handles", "(36 handles, ...", "36-handle reference", "(36 total)".

    Prose like "pick 2-3 handles per prompt" or "one pass with 8 handles" is
    advice about usage, not a claim about the vocabulary. Usage advice never
    reaches double figures, so a number below MIN_VOCABULARY_CLAIM is skipped.
    """
    expected = len(vocabulary_handles())
    pattern = re.compile(
        r"(\d+)\s+(?:terms|named\s+handles|behavior\s+handles|handles)\b"
        r"|(\d+)-handle\b"                    # "the full 36-handle reference"
        r"|\((\d+)\s+total\)"                 # review-schema.json enum description
    )

    failures = []
    found = 0
    for path in [README, SKILL_MD, QUICK_REF, VOCABULARY, SCHEMA, RECIPES, TWO_PASS,
                 PRISM, TRIANGLE, EXAMPLES_README, CONTRACT_TEMPLATE, ANTI_PATTERNS]:
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for m in pattern.finditer(line):
                claimed = int(next(g for g in m.groups() if g))
                if claimed < MIN_VOCABULARY_CLAIM:
                    continue
                found += 1
                if claimed != expected:
                    rel = path.relative_to(REPO_ROOT)
                    failures.append(f"{rel}:{lineno} claims {claimed}, expected {expected}")

    assert not failures, "Stale handle-count claims:\n  " + "\n  ".join(failures)
    # Guard against the test silently passing because a rewording stopped it
    # matching anything at all. Silence is not success.
    assert found >= 4, (
        f"Only found {found} handle-count claims — expected at least 4. "
        f"Did a doc reword its count claim? Update the pattern in this test."
    )
    print(f"✓ all {found} vocabulary-size claims say {expected}")


def test_run_folder_filenames_agree():
    """The Two-Pass run-folder convention is stated in two files; they must match."""
    for path in [TWO_PASS, RECIPES]:
        text = path.read_text(encoding="utf-8")
        found = set(re.findall(r"\b(\d\d-[a-z0-9-]+\.md)\b", text))
        rel = path.relative_to(REPO_ROOT)

        missing = sorted(set(RUN_FILES) - found)
        unknown = sorted(found - set(RUN_FILES))
        assert not missing, f"{rel} is missing run-folder files: {missing}"
        assert not unknown, f"{rel} names run-folder files not in the convention: {unknown}"
    print(f"✓ run-folder convention consistent across {len(RUN_FILES)} files in 2 docs")


# --- Facts that are stated in more than one file -----------------------------
#
# Each check below guards one fact that had drifted between copies. The rule is
# the same every time: one file is the source, and every other copy must match
# it or point to it.

NUMBER_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}
PRISM_ARTEFACTS = 4


def test_prism_artefact_count_is_consistent():
    """Prism produces four artefacts (v1.0). No copy may still say three."""
    pattern = re.compile(r"\b(one|two|three|four|five|six|\d+)\s+(?:distinct\s+)?artefacts\b", re.I)
    failures = []
    found = 0
    for path in [PRISM, README, RECIPES, SKILL_MD]:
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for m in pattern.finditer(line):
                word = m.group(1).lower()
                claimed = NUMBER_WORDS.get(word) or int(word)
                found += 1
                if claimed != PRISM_ARTEFACTS:
                    rel = path.relative_to(REPO_ROOT)
                    failures.append(f"{rel}:{lineno} says {claimed} artefacts, expected {PRISM_ARTEFACTS}")
    assert not failures, "Stale Prism artefact counts:\n  " + "\n  ".join(failures)
    assert found >= 3, f"Only found {found} Prism artefact-count claims — expected at least 3."

    # The fourth artefact must be named wherever the artefacts are listed.
    recipes = section(RECIPES.read_text(encoding="utf-8"), "## Prism Protocol Recipes", "## Seesaw Triggers")
    assert recipes.lower().count("mermaid") >= 3, (
        "recipes.md Prism recipes must name the mermaid diagram in the output list, "
        "the synthesis target and the synthesis structure"
    )
    print(f"✓ all {found} Prism artefact-count claims say {PRISM_ARTEFACTS}; skill recipes include the mermaid step")


def contract_blocks(text: str) -> list:
    """Fenced blocks that are a copy of the contract TEMPLATE (placeholders in
    square brackets), as opposed to a filled-in example contract."""
    blocks = re.findall(r"^```[a-z]*\n(.*?)^```", text, re.S | re.M)
    return [b for b in blocks if re.match(r"AXES:\s+\[", b)]


def test_contract_template_copies_are_identical():
    """assets/contract-template.md holds the template. Every other copy must be
    the same text, character for character."""
    source = contract_blocks(CONTRACT_TEMPLATE.read_text(encoding="utf-8"))
    assert len(source) == 1, f"contract-template.md must hold exactly one template block, found {len(source)}"
    canonical_block = source[0]
    for field in ["AXES:", "TARGET:", "STRUCTURE:", "EVIDENCE:", "ASSUMPTIONS:", "STOP:"]:
        assert field in canonical_block, f"contract-template.md template is missing {field}"

    copies = 0
    for path in [README, SKILL_MD, QUICK_REF, RECIPES, ANTI_PATTERNS, TWO_PASS]:
        rel = path.relative_to(REPO_ROOT)
        blocks = contract_blocks(path.read_text(encoding="utf-8"))
        assert len(blocks) <= 1, f"{rel} holds {len(blocks)} copies of the contract template; keep one and point to it"
        for block in blocks:
            copies += 1
            assert block == canonical_block, (
                f"{rel} holds a contract template that differs from assets/contract-template.md. "
                f"Copy the block from that file exactly, or replace it with a pointer."
            )
    for path in [README, SKILL_MD, QUICK_REF]:
        rel = path.relative_to(REPO_ROOT)
        assert "contract-template.md" in path.read_text(encoding="utf-8"), f"{rel} must point to contract-template.md"
    print(f"✓ {copies} copies of the contract template match assets/contract-template.md")


ANDON_TRIGGER = "**Trigger:** a critical or high finding of data loss or a security hole."
ANDON_BEHAVIOUR = (
    "**Behaviour:** flag it at the top of the report and keep reviewing. "
    "The artefact does not ship until it is resolved."
)
# Wordings of the older, conflicting Andon definitions. None may come back.
ANDON_FORBIDDEN = [
    r"stop on (?:the )?first (?:critical )?(?:finding|defect)",
    r"stop the line on first defect",
    r"P0 or P1\W* finding is an automatic",
    r"must be true for critical/high defects\)",
    r"Andon on (?:P0|Critical)",
    r"halt (?:and flag )?(?:on|if) (?:you find )?(?:a )?data-loss",
]


def test_andon_rule_is_single_sourced():
    """The Andon rule is defined once, in assets/contract-template.md."""
    template = CONTRACT_TEMPLATE.read_text(encoding="utf-8")
    failures = []
    if ANDON_TRIGGER not in template:
        failures.append("contract-template.md does not state the Andon trigger")
    if ANDON_BEHAVIOUR not in template:
        failures.append("contract-template.md does not state the Andon behaviour")
    for path in ALL_DOCS + [SCHEMA]:
        rel = path.relative_to(REPO_ROOT)
        text = path.read_text(encoding="utf-8")
        for lineno, line in enumerate(text.splitlines(), 1):
            for pattern in ANDON_FORBIDDEN:
                if re.search(pattern, line, re.I):
                    failures.append(f"{rel}:{lineno} uses a superseded Andon wording (/{pattern}/)")
        # A file that restates the rule must restate it exactly.
        if path != CONTRACT_TEMPLATE and re.search(r"\*\*Trigger:\*\*[^\n]*(?:finding|defect)", text):
            if ANDON_TRIGGER not in text or ANDON_BEHAVIOUR not in text:
                failures.append(f"{rel} restates the Andon rule in different words from contract-template.md")
    assert not failures, "Andon rule has drifted:\n  " + "\n  ".join(failures)

    for path in [README, SKILL_MD, RECIPES, TWO_PASS, SCHEMA]:
        rel = path.relative_to(REPO_ROOT)
        assert "contract-template.md" in path.read_text(encoding="utf-8"), (
            f"{rel} mentions Andon and must point to contract-template.md"
        )
    print("✓ Andon rule is defined once (contract-template.md); no superseded wording in any doc")


def test_version_strings_agree():
    """The schema version is written in the schema, the worked example and two
    docs. The skill version in SKILL.md must be a plain semantic version."""
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    version = schema["version"]
    supported = schema["properties"]["schema_version"]["enum"]
    assert version in supported, f"review-schema.json version {version} is not in its own schema_version enum {supported}"
    assert version == supported[-1], f"review-schema.json version {version} is not the newest supported version {supported[-1]}"

    failures = []
    found = 0
    for path in [SKILL_MD, REPO_ROOT / "axis-validate.md", EXAMPLE_REVIEW, README, RECIPES]:
        rel = path.relative_to(REPO_ROOT)
        text = path.read_text(encoding="utf-8")
        for m in re.finditer(r'"schema_version":\s*"([^"]+)"|Schema version: (\d+\.\d+\.\d+)', text):
            claimed = m.group(1) or m.group(2)
            found += 1
            if claimed != version:
                failures.append(f"{rel} shows schema version {claimed}, schema says {version}")
    assert not failures, "Schema version strings disagree:\n  " + "\n  ".join(failures)
    assert found >= 3, f"Only found {found} schema-version strings in the docs — expected at least 3."

    m = re.search(r'^\s*version:\s*"([^"]+)"\s*$', SKILL_MD.read_text(encoding="utf-8"), re.M)
    assert m, "SKILL.md frontmatter has no version"
    assert re.fullmatch(r"\d+\.\d+\.\d+", m.group(1)), f"SKILL.md version {m.group(1)!r} is not MAJOR.MINOR.PATCH"
    print(f"✓ schema version {version} agrees in {found} places; skill version is {m.group(1)}")


def heading_titles(text: str, level: str) -> set:
    """Lower-cased heading titles at one level, e.g. level='##'."""
    return {m.group(1).strip().lower() for m in re.finditer(rf"^{level} (.+)$", text, re.M)}


def test_anti_pattern_lists_match():
    """README and the skill's anti-patterns.md must carry the same set."""
    readme = section(README.read_text(encoding="utf-8"), "## Anti-patterns", "## Real-World Applications")
    in_readme = heading_titles(readme, "###")
    in_skill = heading_titles(ANTI_PATTERNS.read_text(encoding="utf-8"), "##")
    only_readme = sorted(in_readme - in_skill)
    only_skill = sorted(in_skill - in_readme)
    assert not only_readme, f"Anti-patterns in README but not in anti-patterns.md: {only_readme}"
    assert not only_skill, f"Anti-patterns in anti-patterns.md but not in README: {only_skill}"
    print(f"✓ README and anti-patterns.md carry the same {len(in_readme)} anti-patterns")


def limitation_titles(text: str) -> list:
    body = text.split("## Known Limitations", 1)[1].split("\n## ", 1)[0]
    return [m.group(1).strip(" .:").lower() for m in re.finditer(r"^\d+\.\s+\*\*(.+?)\*\*", body, re.M)]


def test_known_limitations_match():
    """README and SKILL.md must list the same Known Limitations, in order."""
    in_readme = limitation_titles(README.read_text(encoding="utf-8"))
    in_skill = limitation_titles(SKILL_MD.read_text(encoding="utf-8"))
    assert in_readme == in_skill, (
        f"Known Limitations differ.\n  README:   {in_readme}\n  SKILL.md: {in_skill}"
    )
    print(f"✓ README and SKILL.md list the same {len(in_readme)} Known Limitations")


def table_rows(text: str) -> dict:
    """{handle name: [other cells]} for every handle row in a markdown table."""
    rows = {}
    for line in text.splitlines():
        if not line.startswith("|") or line.startswith("|--"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        name = cells[0].strip("*").strip()
        if name and name != "Handle":
            rows[canonical(name)] = cells[1:]
    return rows


def test_quick_ref_evidence_and_domain_match_vocabulary():
    """vocabulary.md owns Evidence and Domain. The quick-ref copies them."""
    vocab = table_rows(VOCABULARY.read_text(encoding="utf-8"))      # Origin, Unpack, Evidence, Domain
    quick = table_rows(QUICK_REF.read_text(encoding="utf-8"))       # One-liner, Evidence, Domain, Avoid
    failures = []
    for name in vocabulary_handles():
        if name not in quick:
            continue  # reported by test_quick_ref_documents_every_handle
        if vocab[name][2:4] != quick[name][1:3]:
            failures.append(f"{name}: vocabulary.md {vocab[name][2:4]} vs quick-ref {quick[name][1:3]}")
    assert not failures, "Evidence/Domain differ between the two vocabulary tables:\n  " + "\n  ".join(failures)
    print(f"✓ quick-ref Evidence and Domain match vocabulary.md for all {len(vocab)} handles")


def test_axes_lines_name_only_handles():
    """An AXES line lists handles. The Axis Contract and Seesaw are not handles."""
    handles = set(vocabulary_handles())
    failures = []
    found = 0
    for path in ALL_DOCS:
        rel = path.relative_to(REPO_ROOT)
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            m = re.match(r"^(?:- )?AXES:\s+(.+)$", line)
            if not m or "[" in m.group(1):
                continue  # not an AXES line, or a template placeholder
            found += 1
            for name in m.group(1).split(" + "):
                if canonical(name.strip()) not in handles:
                    failures.append(f"{rel}:{lineno} AXES names {name.strip()!r}, which is not a handle")
    assert not failures, "Non-handles on AXES lines:\n  " + "\n  ".join(failures)
    assert found >= 10, f"Only found {found} AXES lines — expected at least 10."
    print(f"✓ all {found} AXES lines name only vocabulary handles")


TESTS = [
    test_vocabulary_has_no_duplicates,
    test_schema_enum_matches_vocabulary,
    test_readme_documents_every_handle,
    test_quick_ref_documents_every_handle,
    test_handle_count_claims_are_accurate,
    test_run_folder_filenames_agree,
    test_prism_artefact_count_is_consistent,
    test_contract_template_copies_are_identical,
    test_andon_rule_is_single_sourced,
    test_version_strings_agree,
    test_anti_pattern_lists_match,
    test_known_limitations_match,
    test_quick_ref_evidence_and_domain_match_vocabulary,
    test_axes_lines_name_only_handles,
]


def main() -> int:
    print("Running doc consistency tests...\n")
    failed = 0
    for test in TESTS:
        try:
            test()
        except AssertionError as e:
            print(f"✗ {test.__name__}: {e}")
            failed += 1
        except Exception as e:  # noqa: BLE001 - report and keep going
            print(f"✗ {test.__name__}: unexpected error: {e}")
            failed += 1

    print()
    if failed:
        print(f"{failed} of {len(TESTS)} checks failed.")
        return 1
    print("All doc consistency checks passed!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
