#!/usr/bin/env python3
"""
Regression tests for axis-validate.py

Run with: python3 scripts/test_axis_validate.py
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

# Path to the validator script
SCRIPT_DIR = Path(__file__).parent
VALIDATOR = SCRIPT_DIR / "axis-validate.py"
REPO_ROOT = SCRIPT_DIR.parent  # Skill root (scripts/ and assets/ are siblings)

# Detect jsonschema availability (determines which tests can run)
try:
    import jsonschema
    JSONSCHEMA_AVAILABLE = True
except ImportError:
    JSONSCHEMA_AVAILABLE = False


def run_validator(review_data, repo_path=None, require_schema=False):
    """Run validator with given review data, return (exit_code, stdout, stderr)."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(review_data, f)
        temp_path = f.name

    try:
        cmd = [sys.executable, str(VALIDATOR), temp_path]
        if repo_path:
            cmd.extend(['--repo-path', repo_path])
        if require_schema:
            cmd.append('--require-schema')

        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.returncode, result.stdout, result.stderr
    finally:
        os.unlink(temp_path)


def run_validator_jsonschema_absent(review_data, repo_path=None, require_schema=False):
    """
    Run validator with jsonschema made absent via a shadow stub.
    Creates a temp directory with a fake jsonschema.py that raises ImportError,
    prepends it to PYTHONPATH so the validator sees 'absent' jsonschema.
    Returns (exit_code, stdout, stderr).
    """
    # Create temp dir with stub jsonschema.py
    with tempfile.TemporaryDirectory() as stub_dir:
        stub_path = Path(stub_dir) / "jsonschema.py"
        stub_path.write_text("raise ImportError('jsonschema shadow stub')")

        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(review_data, f)
            temp_path = f.name

        try:
            cmd = [sys.executable, str(VALIDATOR), temp_path]
            if repo_path:
                cmd.extend(['--repo-path', repo_path])
            if require_schema:
                cmd.append('--require-schema')

            # Prepend stub dir to PYTHONPATH to shadow real jsonschema
            env = os.environ.copy()
            old_pythonpath = env.get('PYTHONPATH', '')
            env['PYTHONPATH'] = str(stub_dir) + (os.pathsep + old_pythonpath if old_pythonpath else '')

            result = subprocess.run(cmd, capture_output=True, text=True, env=env)
            return result.returncode, result.stdout, result.stderr
        finally:
            os.unlink(temp_path)


def test_all_pass_review():
    """Test 1: All-pass review exits 0 and prints 'All checks passed'."""
    review = {
        "schema_version": "1.0.0",
        "contract": {
            "axes": ["Genba"],
            "structure": "Pyramid",
            "stop": "None"
        },
        "bluf": "Test review that passes all checks.",
        "findings": [
            {
                "id": "F1",
                "handle": "Genba",
                "severity": "info",
                "type": "fact",
                "category": "correctness",
                "claim": "This is a test finding.",
                "citations": [
                    {"file": "assets/fixtures/login.ts", "line": 12}
                ]
            }
        ],
        "assumptions": []
    }

    exit_code, stdout, stderr = run_validator(review, str(REPO_ROOT))

    assert exit_code == 0, f"Expected exit 0, got {exit_code}. stderr: {stderr}"
    assert "All checks passed" in stdout, f"Expected 'All checks passed' in stdout. Got: {stdout}"
    assert "Format conformant" in stdout, f"Expected 'Format conformant' in stdout. Got: {stdout}"
    assert "form, not truth" in stdout, f"Expected the form-not-truth note in stdout. Got: {stdout}"
    print("✓ Test 1 passed: all-pass review exits 0 with 'All checks passed. Format conformant.'")


def test_stop_none_allows_unflagged_high():
    """Test 2: stop:'None' review with unflagged high defect passes Andon check."""
    review = {
        "schema_version": "1.0.0",
        "contract": {
            "axes": ["STRIDE"],
            "structure": "Pyramid",
            "stop": "None"  # Andon NOT enabled
        },
        "bluf": "Test review with stop:None and high defect without stop_triggered.",
        "findings": [
            {
                "id": "F1",
                "handle": "STRIDE",
                "severity": "high",
                "type": "defect",
                "category": "maintainability",
                "claim": "High severity defect without stop_triggered.",
                "citations": [
                    {"file": "assets/fixtures/login.ts", "line": 23}
                ],
                "stop_triggered": False  # Should be allowed when stop:None
            }
        ],
        "assumptions": []
    }

    exit_code, stdout, stderr = run_validator(review, str(REPO_ROOT))

    assert exit_code == 0, f"Expected exit 0, got {exit_code}. stderr: {stderr}"
    assert "Andon rule: not enabled" in stdout, f"Expected 'Andon rule: not enabled'. Got: {stdout}"
    print("✓ Test 2 passed: stop:None allows unflagged high defects")


def test_dead_citation_fails():
    """Test 3: Review citing nonexistent file fails resolution check."""
    review = {
        "schema_version": "1.0.0",
        "contract": {
            "axes": ["Genba"],
            "structure": "Pyramid",
            "stop": "None"
        },
        "bluf": "Test review citing nonexistent file.",
        "findings": [
            {
                "id": "F1",
                "handle": "Genba",
                "severity": "info",
                "type": "fact",
                "category": "correctness",
                "claim": "This finding cites a nonexistent file.",
                "citations": [
                    {"file": "nonexistent/file/that/does/not/exist.ts", "line": 1}
                ]
            }
        ],
        "assumptions": []
    }

    exit_code, stdout, stderr = run_validator(review, str(REPO_ROOT))

    assert exit_code == 1, f"Expected exit 1 for dead citation, got {exit_code}"
    assert "File not found" in stdout, f"Expected 'File not found' in stdout. Got: {stdout}"
    print("✓ Test 3 passed: dead citation review fails with exit 1")


def test_shipped_example_passes():
    """Test 4: assets/review-example.json validates with --repo-path ."""
    example_path = SCRIPT_DIR.parent / "assets" / "review-example.json"

    cmd = [
        sys.executable, str(VALIDATOR),
        str(example_path),
        "--repo-path", str(REPO_ROOT)
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)

    assert result.returncode == 0, (
        f"Expected exit 0 for shipped example, got {result.returncode}. "
        f"stderr: {result.stderr}"
    )
    assert "All checks passed" in result.stdout, (
        f"Expected 'All checks passed' for example. Got: {result.stdout}"
    )
    print("✓ Test 4 passed: shipped review-example.json validates successfully")


def test_schema_rejects_misspelled_handle():
    """Test 5: Schema rejects misspelled handle when jsonschema installed."""
    try:
        import jsonschema
    except ImportError:
        print("⊘ Test 5 skipped: jsonschema not installed")
        return

    review = {
        "schema_version": "1.0.0",
        "contract": {
            "axes": ["Gemba"],  # Misspelled - should be "Genba"
            "structure": "Pyramid",
            "stop": "None"
        },
        "bluf": "Test with misspelled handle.",
        "findings": [
            {
                "id": "F1",
                "handle": "Gemba",  # Also misspelled here
                "severity": "info",
                "type": "fact",
                "category": "correctness",
                "claim": "Test finding.",
                "citations": [
                    {"file": "assets/fixtures/login.ts", "line": 12}
                ]
            }
        ],
        "assumptions": []
    }

    exit_code, stdout, stderr = run_validator(review, str(REPO_ROOT))

    assert exit_code == 1, f"Expected exit 1 for misspelled handle, got {exit_code}"
    assert "Schema conformance" in stdout and "violation" in stdout.lower(), (
        f"Expected schema conformance violation. Got: {stdout}"
    )
    print("✓ Test 5 passed: schema rejects misspelled handle")


def test_andon_by_category_maintainability():
    """Test 6: High maintainability defect does NOT trigger Andon (category narrows)."""
    review = {
        "schema_version": "1.0.0",
        "contract": {
            "axes": ["SOLID"],
            "structure": "Pyramid",
            "stop": "Andon"  # Andon enabled
        },
        "bluf": "Test with high maintainability defect - should pass Andon.",
        "findings": [
            {
                "id": "F1",
                "handle": "SOLID",
                "severity": "high",
                "type": "defect",
                "category": "maintainability",  # NOT security/data-loss
                "claim": "Code style issue.",
                "citations": [
                    {"file": "assets/fixtures/login.ts", "line": 12}
                ],
                "stop_triggered": False  # Should be allowed for maintainability
            }
        ],
        "assumptions": []
    }

    exit_code, stdout, stderr = run_validator(review, str(REPO_ROOT))

    assert exit_code == 0, f"Expected exit 0 for high maintainability defect, got {exit_code}"
    assert "Andon" in stdout, f"Expected Andon check in output. Got: {stdout}"
    print("✓ Test 6 passed: high maintainability defect does not trigger Andon")


def test_andon_security_still_fires():
    """Test 7: High security defect DOES trigger Andon (category matches)."""
    review = {
        "schema_version": "1.0.0",
        "contract": {
            "axes": ["STRIDE"],
            "structure": "Pyramid",
            "stop": "Andon"  # Andon enabled
        },
        "bluf": "Test with high security defect - should fail Andon.",
        "findings": [
            {
                "id": "F1",
                "handle": "STRIDE",
                "severity": "high",
                "type": "defect",
                "category": "security",  # IS security - Andon relevant
                "claim": "Security vulnerability without stop_triggered.",
                "citations": [
                    {"file": "assets/fixtures/login.ts", "line": 34}
                ],
                "stop_triggered": False  # Should FAIL for security
            }
        ],
        "assumptions": []
    }

    exit_code, stdout, stderr = run_validator(review, str(REPO_ROOT))

    assert exit_code == 1, f"Expected exit 1 for high security defect without stop, got {exit_code}"
    assert "Andon" in stdout and "violation" in stdout.lower(), (
        f"Expected Andon violation. Got: {stdout}"
    )
    print("✓ Test 7 passed: high security defect triggers Andon violation")


def test_schema_absent_advisory():
    """Test 8: Without jsonschema, an otherwise-valid doc exits 2 (advisory) not 0."""
    # Self-consistent doc: the Genba handle is fired by F1 with a real citation,
    # so every check passes EXCEPT schema_conformance (advisory when jsonschema absent).
    review = {
        "schema_version": "1.0.0",
        "contract": {
            "axes": ["Genba"],
            "structure": "Pyramid",
            "stop": "None"
        },
        "bluf": "Valid doc to test advisory exit when jsonschema absent.",
        "findings": [
            {
                "id": "F1",
                "handle": "Genba",
                "severity": "info",
                "type": "fact",
                "category": "correctness",
                "claim": "This is a test finding.",
                "citations": [
                    {"file": "assets/fixtures/login.ts", "line": 12}
                ]
            }
        ],
        "assumptions": []
    }

    exit_code, stdout, stderr = run_validator_jsonschema_absent(review, str(REPO_ROOT))

    # Should be advisory (exit 2), not success (exit 0)
    assert exit_code == 2, f"Expected exit 2 for advisory, got {exit_code}. stderr: {stderr}"
    assert "⚠" in stdout or "not installed" in stdout.lower(), (
        f"Expected warning marker or 'not installed' message. Got: {stdout}"
    )
    assert "All checks passed" not in stdout and "schema shape was not checked" in stdout, (
        f"Expected the advisory closing line, not a pass message. Got: {stdout}"
    )
    print("✓ Test 8 passed: absent jsonschema → exit 2 (advisory)")


def test_require_schema_hard_fail():
    """Test 9: --require-schema fails hard (exit 1) when jsonschema absent."""
    # Same self-consistent doc as Test 8; only difference is --require-schema,
    # which turns the absent-jsonschema advisory into a hard failure.
    review = {
        "schema_version": "1.0.0",
        "contract": {"axes": ["Genba"], "structure": "Pyramid", "stop": "None"},
        "bluf": "Valid doc.",
        "findings": [
            {
                "id": "F1",
                "handle": "Genba",
                "severity": "info",
                "type": "fact",
                "category": "correctness",
                "claim": "This is a test finding.",
                "citations": [
                    {"file": "assets/fixtures/login.ts", "line": 12}
                ]
            }
        ],
        "assumptions": []
    }

    exit_code, stdout, stderr = run_validator_jsonschema_absent(review, str(REPO_ROOT), require_schema=True)

    # Should fail hard (exit 1) with --require-schema
    assert exit_code == 1, f"Expected exit 1 with --require-schema, got {exit_code}"
    assert "required" in stdout.lower() or "not installed" in stdout.lower(), (
        f"Expected 'required' or 'not installed' message. Got: {stdout}"
    )
    print("✓ Test 9 passed: --require-schema → exit 1 (hard fail) when jsonschema absent")


def test_unsupported_schema_version():
    """Test 10: Unsupported schema_version string → exit 1.

    The schema_version check is a hard check. jsonschema also rejects the
    value against the enum in review-schema.json. Net result: exit 1.
    Test 16 covers the same case without jsonschema.
    """
    review = {
        "schema_version": "99.0.0",
        "contract": {"axes": ["Genba"], "structure": "Pyramid", "stop": "None"},
        "bluf": "Test with unknown schema version.",
        "findings": [
            {
                "id": "F1",
                "handle": "Genba",
                "severity": "info",
                "type": "fact",
                "category": "correctness",
                "claim": "Test finding.",
                "citations": [
                    {"file": "assets/fixtures/login.ts", "line": 12}
                ]
            }
        ],
        "assumptions": []
    }

    exit_code, stdout, stderr = run_validator(review, str(REPO_ROOT))

    assert exit_code == 1, f"Expected exit 1 for unknown schema version (schema_conformance hard-fails), got {exit_code}"
    assert "mismatch" in stdout.lower() or "not one of" in stdout.lower(), (
        f"Expected version mismatch or schema violation. Got: {stdout}"
    )
    print("✓ Test 10 passed: unsupported schema_version → exit 1 (schema_conformance hard-fails)")


def test_handle_declared_but_no_findings():
    """Test 11: Handle in contract.axes with zero findings → exit 1 (hard fail)."""
    review = {
        "schema_version": "1.1.0",
        "contract": {"axes": ["Genba", "STRIDE"], "structure": "Pyramid", "stop": "None"},
        "bluf": "Test with declared handle that has no findings.",
        "findings": [
            {
                "id": "F1",
                "handle": "Genba",
                "severity": "info",
                "type": "fact",
                "category": "correctness",
                "claim": "Test finding for Genba only.",
                "citations": [
                    {"file": "assets/fixtures/login.ts", "line": 12}
                ]
            }
            # STRIDE declared in axes but no STRIDE finding
        ],
        "assumptions": []
    }

    exit_code, stdout, stderr = run_validator(review, str(REPO_ROOT))

    assert exit_code == 1, f"Expected exit 1 for unfired handle, got {exit_code}"
    assert "STRIDE" in stdout, f"Expected STRIDE mentioned in failure. Got: {stdout}"
    print("✓ Test 11 passed: declared handle with no findings → exit 1")


def test_missing_assumptions_array():
    """Test 12: Missing assumptions array → exit 1 (hard fail on ledger check)."""
    review = {
        "schema_version": "1.1.0",
        "contract": {"axes": ["Genba"], "structure": "Pyramid", "stop": "None"},
        "bluf": "Test with missing assumptions.",
        "findings": [
            {
                "id": "F1",
                "handle": "Genba",
                "severity": "info",
                "type": "fact",
                "category": "correctness",
                "claim": "Test finding.",
                "citations": [
                    {"file": "assets/fixtures/login.ts", "line": 12}
                ]
            }
        ]
        # No "assumptions" key at all
    }

    exit_code, stdout, stderr = run_validator(review, str(REPO_ROOT))

    assert exit_code == 1, f"Expected exit 1 for missing assumptions, got {exit_code}"
    assert "Ledger integrity: assumptions list is missing ✗" in stdout, (
        f"Expected the ledger check itself to fail. Got: {stdout}"
    )
    print("✓ Test 12 passed: missing assumptions array → exit 1")


def test_path_traversal_blocked():
    """Test 13: Citation with path traversal (../../etc/passwd) → exit 1."""
    review = {
        "schema_version": "1.1.0",
        "contract": {"axes": ["Genba"], "structure": "Pyramid", "stop": "None"},
        "bluf": "Test path traversal guard.",
        "findings": [
            {
                "id": "F1",
                "handle": "Genba",
                "severity": "info",
                "type": "fact",
                "category": "correctness",
                "claim": "Test finding with traversal citation.",
                "citations": [
                    {"file": "../../etc/passwd", "line": 1}
                ]
            }
        ],
        "assumptions": []
    }

    exit_code, stdout, stderr = run_validator(review, str(REPO_ROOT))

    assert exit_code == 1, f"Expected exit 1 for path traversal, got {exit_code}"
    assert "escapes" in stdout.lower() or "outside" in stdout.lower() or "traversal" in stdout.lower(), (
        f"Expected path-escapes-repo failure. Got: {stdout}"
    )
    print("✓ Test 13 passed: path traversal citation → exit 1")


def test_null_citations_no_crash():
    """Test 14: A finding with citations: null must not crash the validator (F-01)."""
    review = {
        "schema_version": "1.1.0",
        "contract": {"axes": ["Genba"], "structure": "Pyramid", "stop": "None"},
        "bluf": "Test finding with citations explicitly set to null.",
        "findings": [
            {
                "id": "F1",
                "handle": "Genba",
                "severity": "info",
                "type": "fact",
                "category": "correctness",
                "claim": "This finding has citations: null instead of an array.",
                "citations": None
            }
        ],
        "assumptions": []
    }

    exit_code, stdout, stderr = run_validator(review, str(REPO_ROOT))

    assert "Traceback" not in stdout and "Traceback" not in stderr, (
        f"Validator crashed on citations: null. stdout: {stdout} stderr: {stderr}"
    )
    assert exit_code == 1, f"Expected exit 1 (no citations), got {exit_code}"
    assert "no citations" in stdout.lower(), f"Expected 'no citations' failure. Got: {stdout}"
    print("✓ Test 14 passed: citations: null does not crash the validator")


def test_multi_json_block_picks_review():
    """Test 15: A Markdown doc with a decoy JSON block before the real review
    output must validate the review, not the decoy (F-05)."""
    review = {
        "schema_version": "1.1.0",
        "contract": {"axes": ["Genba"], "structure": "Pyramid", "stop": "None"},
        "bluf": "Real review buried after a decoy JSON block.",
        "findings": [
            {
                "id": "F1",
                "handle": "Genba",
                "severity": "info",
                "type": "fact",
                "category": "correctness",
                "claim": "This is the real finding.",
                "citations": [
                    {"file": "assets/fixtures/login.ts", "line": 12}
                ]
            }
        ],
        "assumptions": []
    }

    md_content = (
        "# Example\n\n"
        "Here is the schema shape:\n\n"
        "```json\n"
        '{"example": true, "not": "a review"}\n'
        "```\n\n"
        "Actual review output:\n\n"
        "```json\n"
        f"{json.dumps(review)}\n"
        "```\n"
    )

    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
        f.write(md_content)
        temp_path = f.name

    try:
        cmd = [sys.executable, str(VALIDATOR), temp_path, "--repo-path", str(REPO_ROOT)]
        result = subprocess.run(cmd, capture_output=True, text=True)
    finally:
        os.unlink(temp_path)

    # Without jsonschema, schema_conformance is always advisory (exit 2 even for
    # a fully valid doc - see Test 8), so the expected exit code depends on
    # whether jsonschema is available, not on the block-selection fix itself.
    expected_exit = 0 if JSONSCHEMA_AVAILABLE else 2
    assert result.returncode == expected_exit, (
        f"Expected exit {expected_exit}, got {result.returncode}. "
        f"stdout: {result.stdout} stderr: {result.stderr}"
    )
    # The real signal that the decoy block was skipped: the real finding's
    # citation resolved, proving the second block (not {"example": true}) was parsed.
    assert "Citation coverage: 1/1" in result.stdout and "Citation resolution: 1/1" in result.stdout, (
        f"Expected the real review's citation to resolve. Got: {result.stdout}"
    )
    print("✓ Test 15 passed: decoy JSON block before the real review is skipped")


def test_bad_schema_version_hard_fails_without_jsonschema():
    """Test 16: An unsupported schema_version must hard-fail (exit 1) even
    when jsonschema is absent, not silently pass (F-06)."""
    review = {
        "schema_version": "99.0.0",
        "contract": {"axes": ["Genba"], "structure": "Pyramid", "stop": "None"},
        "bluf": "Test with unknown schema version and jsonschema absent.",
        "findings": [
            {
                "id": "F1",
                "handle": "Genba",
                "severity": "info",
                "type": "fact",
                "category": "correctness",
                "claim": "Test finding.",
                "citations": [
                    {"file": "assets/fixtures/login.ts", "line": 12}
                ]
            }
        ],
        "assumptions": []
    }

    exit_code, stdout, stderr = run_validator_jsonschema_absent(review, str(REPO_ROOT))

    assert exit_code == 1, (
        f"Expected exit 1 for unsupported schema_version without jsonschema, got {exit_code}. "
        f"stdout: {stdout}"
    )
    assert "unsupported" in stdout.lower(), f"Expected 'unsupported' in output. Got: {stdout}"
    print("✓ Test 16 passed: unsupported schema_version hard-fails even without jsonschema")


def _valid_review():
    """A review that passes every check. Tests 17-22, 25 and 26 remove or change one part."""
    return {
        "schema_version": "1.1.0",
        "contract": {"axes": ["Genba"], "structure": "Pyramid", "stop": "None"},
        "bluf": "Valid review.",
        "findings": [
            {
                "id": "F1",
                "handle": "Genba",
                "severity": "info",
                "type": "fact",
                "category": "correctness",
                "claim": "Test finding.",
                "citations": [
                    {"file": "assets/fixtures/login.ts", "line": 12}
                ]
            }
        ],
        "assumptions": []
    }


def test_missing_assumptions_fails_without_jsonschema():
    """Test 17: A review with no assumptions key fails the ledger check
    (exit 1) when jsonschema is absent. It used to default to [] and pass."""
    review = _valid_review()
    del review["assumptions"]

    exit_code, stdout, stderr = run_validator_jsonschema_absent(review, str(REPO_ROOT))

    assert exit_code == 1, f"Expected exit 1 for missing assumptions, got {exit_code}. stdout: {stdout}"
    assert "Ledger integrity: assumptions list is missing ✗" in stdout, (
        f"Expected the ledger check to fail. Got: {stdout}"
    )
    print("✓ Test 17 passed: missing assumptions fails the ledger check without jsonschema")


def test_missing_stop_rule_fails():
    """Test 18: A contract with no stop rule fails the Andon check (exit 1).
    It used to report 'not enabled' and pass."""
    review = _valid_review()
    del review["contract"]["stop"]

    exit_code, stdout, stderr = run_validator(review, str(REPO_ROOT))

    assert exit_code == 1, f"Expected exit 1 for missing stop rule, got {exit_code}. stdout: {stdout}"
    assert "Andon rule: contract has no valid stop rule ✗" in stdout, (
        f"Expected the Andon check to fail. Got: {stdout}"
    )
    assert "not enabled" not in stdout, f"Missing stop rule must not read as 'not enabled'. Got: {stdout}"
    print("✓ Test 18 passed: missing stop rule fails the Andon check")


def test_missing_stop_rule_fails_without_jsonschema():
    """Test 19: Missing stop rule, and missing contract, both fail the Andon
    check (exit 1) when jsonschema is absent."""
    no_stop = _valid_review()
    del no_stop["contract"]["stop"]
    no_contract = _valid_review()
    del no_contract["contract"]

    for label, review in (("no stop", no_stop), ("no contract", no_contract)):
        exit_code, stdout, stderr = run_validator_jsonschema_absent(review, str(REPO_ROOT))
        assert exit_code == 1, f"[{label}] Expected exit 1, got {exit_code}. stdout: {stdout}"
        assert "Andon rule: contract has no valid stop rule ✗" in stdout, (
            f"[{label}] Expected the Andon check to fail. Got: {stdout}"
        )
        assert "not enabled" not in stdout, f"[{label}] Must not read as 'not enabled'. Got: {stdout}"
    print("✓ Test 19 passed: missing stop rule or contract fails without jsonschema")


def test_closing_message_reflects_hard_failure():
    """Test 20: One hard failure must not close with 'Minor issues detected'."""
    review = _valid_review()
    review["contract"] = {"axes": ["STRIDE"], "structure": "Pyramid", "stop": "Andon"}
    review["findings"][0].update({
        "handle": "STRIDE", "severity": "high", "type": "defect",
        "category": "security", "stop_triggered": False
    })

    for runner in (run_validator, run_validator_jsonschema_absent):
        if runner is run_validator and not JSONSCHEMA_AVAILABLE:
            continue
        exit_code, stdout, stderr = runner(review, str(REPO_ROOT))
        assert exit_code == 1, f"Expected exit 1 for Andon violation, got {exit_code}. stdout: {stdout}"
        assert "Minor issues" not in stdout, f"Hard failure reported as minor. Got: {stdout}"
        assert "1 hard failure(s). Failures must be resolved" in stdout, (
            f"Expected the hard-failure closing line. Got: {stdout}"
        )
        assert "Format conformant" not in stdout, f"Hard failure reported as conformant. Got: {stdout}"
    print("✓ Test 20 passed: closing message reflects a hard failure")


def test_handle_firing_numerator_counts_contract_handles():
    """Test 21: The fired count is contract handles that fired, not every
    handle that owns a finding."""
    review = _valid_review()
    review["contract"]["axes"] = ["Genba", "STRIDE"]
    extra = dict(review["findings"][0], id="F2", handle="SOLID")  # SOLID is not in the contract
    review["findings"].append(extra)

    exit_code, stdout, stderr = run_validator_jsonschema_absent(review, str(REPO_ROOT))

    assert exit_code == 1, f"Expected exit 1 for unfired STRIDE, got {exit_code}. stdout: {stdout}"
    assert "Handle firing: 1/2 (unfired: STRIDE)" in stdout, (
        f"Expected 'Handle firing: 1/2 (unfired: STRIDE)'. Got: {stdout}"
    )
    print("✓ Test 21 passed: handle firing counts only contract handles")


def test_wrong_shape_reports_without_traceback():
    """Test 22: Without jsonschema, a wrong-shaped findings or contract value
    gives a report and exit 1, not a Python traceback."""
    cases = {
        "findings is a string": ("findings", "none"),
        "findings is missing": ("findings", None),
        "findings holds a non-object": ("findings", ["not an object"]),
        "contract is a list": ("contract", ["Genba"]),
    }
    for label, (key, value) in cases.items():
        review = _valid_review()
        if value is None:
            del review[key]
        else:
            review[key] = value
        if key == "findings":
            review["contract"]["axes"] = []  # isolate the findings failure from handle firing
        exit_code, stdout, stderr = run_validator_jsonschema_absent(review, str(REPO_ROOT))
        assert "Traceback" not in stdout and "Traceback" not in stderr, (
            f"[{label}] Validator crashed. stdout: {stdout} stderr: {stderr}"
        )
        assert exit_code == 1, f"[{label}] Expected exit 1, got {exit_code}. stdout: {stdout}"
        assert "Contract Conformance Report" in stdout, f"[{label}] Expected a report. Got: {stdout}"
        if key == "findings":
            citations_block = stdout.split("citations:")[1].split("resolution:")[0]
            assert "✗" in citations_block and "findings" in citations_block, (
                f"[{label}] Expected the citations check to name the findings problem. Got: {stdout}"
            )
    print("✓ Test 22 passed: wrong-shaped findings or contract → report and exit 1, no traceback")


def test_example_citations_show_what_they_claim():
    """Test 23: Every citation in the shipped example points at the fixture
    line that shows the claim. The validator cannot check this (it checks
    form, not truth), so this test pins it by hand."""
    example = json.loads((SCRIPT_DIR.parent / "assets" / "review-example.json").read_text(encoding="utf-8"))
    # finding id -> text each cited line must contain, in citation order
    expected = {
        "F1": ["users.findByEmail(email)", "hashPassword(", "generateToken(user)", "store.create("],
        "F2": ["if (!user)", "!== user.passwordHash"],
        "F4": ["dept: user.department", "mgr: user.manager", "verifyToken(token).sub"],
        "F5": ["interface SessionStore", "store: SessionStore"],
    }
    target = example["contract"]["target"]
    cited = {}
    for finding in example["findings"]:
        citations = finding.get("citations", [])
        if citations:
            cited[finding["id"]] = citations
    assert set(cited) == set(expected), f"Cited findings changed: {sorted(cited)} vs {sorted(expected)}"

    for finding_id, citations in cited.items():
        assert len(citations) == len(expected[finding_id]), f"{finding_id}: citation count changed"
        for citation, needle in zip(citations, expected[finding_id]):
            assert citation["file"] == target, (
                f"{finding_id}: cites {citation['file']} but contract.target is {target}"
            )
            lines = (REPO_ROOT / citation["file"]).read_text(encoding="utf-8").splitlines()
            line = lines[citation["line"] - 1]
            assert needle in line, (
                f"{finding_id}: {citation['file']}:{citation['line']} is {line.strip()!r}, "
                f"expected it to contain {needle!r}"
            )

    for assumption in example["assumptions"]:
        if assumption["status"] == "verified":
            assert "hypothetical" not in assumption.get("evidence", "").lower(), (
                f"Verified assumption rests on a hypothetical source: {assumption}"
            )
    fixture = (REPO_ROOT / target).read_text(encoding="utf-8").splitlines()
    hash_lines = [n for n, line in enumerate(fixture, 1) if "passwordHash" in line]
    assert hash_lines == [10, 39], (
        f"The verified assumption says passwordHash appears only at lines 10 and 39. Found: {hash_lines}"
    )
    print("✓ Test 23 passed: example citations show what the findings claim")


def test_require_schema_fails_when_schema_file_missing():
    """Test 24: --require-schema is a hard failure (exit 1) when
    review-schema.json itself is missing. Without the flag it stays advisory."""
    import shutil
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        # A copy of the skill with no review-schema.json in assets/
        (tmp_path / "scripts").mkdir()
        (tmp_path / "assets" / "fixtures").mkdir(parents=True)
        shutil.copy(VALIDATOR, tmp_path / "scripts" / "axis-validate.py")
        assets = SCRIPT_DIR.parent / "assets"
        shutil.copy(assets / "review-example.json", tmp_path / "assets" / "review-example.json")
        shutil.copy(assets / "fixtures" / "login.ts", tmp_path / "assets" / "fixtures" / "login.ts")
        cmd = [
            sys.executable, str(tmp_path / "scripts" / "axis-validate.py"),
            str(tmp_path / "assets" / "review-example.json"),
            "--repo-path", str(tmp_path),
        ]
        strict = subprocess.run(cmd + ["--require-schema"], capture_output=True, text=True)
        lenient = subprocess.run(cmd, capture_output=True, text=True)

    assert strict.returncode == 1, (
        f"Expected exit 1 with --require-schema and no schema file, got {strict.returncode}. "
        f"stdout: {strict.stdout}"
    )
    assert "review-schema.json not found" in strict.stdout, f"Got: {strict.stdout}"
    assert "1 hard failure(s)" in strict.stdout, f"Got: {strict.stdout}"
    assert lenient.returncode == 2, (
        f"Expected exit 2 (advisory) without --require-schema, got {lenient.returncode}. "
        f"stdout: {lenient.stdout}"
    )
    print("✓ Test 24 passed: --require-schema fails when review-schema.json is missing")


def test_pass_line_lists_only_contract_handles():
    """Test 25: When the handle check passes, its line names only contract
    handles that fired. A fired handle that is not in the contract is left out."""
    review = _valid_review()
    for i, handle in enumerate(("STRIDE", "YAGNI"), start=2):  # neither is in the contract
        review["findings"].append(dict(review["findings"][0], id=f"F{i}", handle=handle))

    exit_code, stdout, stderr = run_validator_jsonschema_absent(review, str(REPO_ROOT))

    assert exit_code == 2, f"Expected exit 2 (advisory only), got {exit_code}. stdout: {stdout}"
    assert "handles: Handle firing: Genba ✓" in stdout, (
        f"Expected 'Handle firing: Genba ✓'. Got: {stdout}"
    )
    assert "STRIDE" not in stdout and "YAGNI" not in stdout, (
        f"Handles outside the contract must not be listed. Got: {stdout}"
    )
    print("✓ Test 25 passed: the pass line lists only contract handles that fired")


def test_malformed_values_report_without_traceback():
    """Test 26: A wrong-typed axes, citations, citation or handle value gives
    a report and exit 1, not a Python traceback. Runs with jsonschema absent,
    and with it present when it is installed."""
    def axes_null(r): r["contract"]["axes"] = None
    def citation_is_string(r): r["findings"][0]["citations"] = ["a.ts:1"]
    def citations_is_string(r): r["findings"][0]["citations"] = "a.ts:1"
    def handle_is_list(r): r["findings"][0]["handle"] = ["SOLID"]

    cases = {
        "axes is null": (axes_null, "handles:", "contract.axes must be a list of strings"),
        "a citation is a string": (citation_is_string, "resolution:", "citation must be an object"),
        "citations is a string": (citations_is_string, "resolution:", "citations must be a list"),
        "handle is a list": (handle_is_list, "handles:", "handle must be a string"),
    }
    runners = [run_validator_jsonschema_absent]
    if JSONSCHEMA_AVAILABLE:
        runners.append(run_validator)
    for label, (mutate, check, expected) in cases.items():
        for runner in runners:
            review = _valid_review()
            mutate(review)
            exit_code, stdout, stderr = runner(review, str(REPO_ROOT))
            assert "Traceback" not in stdout and "Traceback" not in stderr, (
                f"[{label}] Validator crashed. stdout: {stdout} stderr: {stderr}"
            )
            assert exit_code == 1, f"[{label}] Expected exit 1, got {exit_code}. stdout: {stdout}"
            assert "Contract Conformance Report" in stdout, f"[{label}] Expected a report. Got: {stdout}"
            block = stdout.split("\n  " + check)[1]
            assert "✗" in block.splitlines()[0] and expected in block, (
                f"[{label}] Expected the {check} check to fail with '{expected}'. Got: {stdout}"
            )
    print("✓ Test 26 passed: wrong-typed axes, citations or handle → report and exit 1, no traceback")


def main():
    """Run all regression tests."""
    print("Running axis-validate regression tests...")
    print()

    try:
        # Baseline tests require jsonschema to pass (schema check is now mandatory)
        if JSONSCHEMA_AVAILABLE:
            test_all_pass_review()
            test_stop_none_allows_unflagged_high()
            test_dead_citation_fails()
            test_shipped_example_passes()
            test_schema_rejects_misspelled_handle()
            test_andon_by_category_maintainability()
            test_andon_security_still_fires()
            test_unsupported_schema_version()
            test_handle_declared_but_no_findings()
            test_missing_assumptions_array()
            test_path_traversal_blocked()
            test_missing_stop_rule_fails()
        else:
            print("⊘ Tests 1-7, 10-13, 18 skipped: requires jsonschema")

        # These tests don't depend on jsonschema and always run
        test_null_citations_no_crash()
        test_multi_json_block_picks_review()
        test_example_citations_show_what_they_claim()

        # These tests simulate jsonschema absence and always run
        test_schema_absent_advisory()
        test_require_schema_hard_fail()
        test_bad_schema_version_hard_fails_without_jsonschema()
        test_missing_assumptions_fails_without_jsonschema()
        test_missing_stop_rule_fails_without_jsonschema()
        test_closing_message_reflects_hard_failure()
        test_handle_firing_numerator_counts_contract_handles()
        test_wrong_shape_reports_without_traceback()
        test_require_schema_fails_when_schema_file_missing()
        test_pass_line_lists_only_contract_handles()
        test_malformed_values_report_without_traceback()
        print()
        print("All tests passed!")
        return 0
    except AssertionError as e:
        print(f"✗ Test failed: {e}")
        return 1
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
