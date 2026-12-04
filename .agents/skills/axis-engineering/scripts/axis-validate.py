#!/usr/bin/env python3
"""
axis-validate: Deterministic linter for Axis Engineering review output.

Validates the format of structured review output against the Axis Contract.
It checks form, not truth: a citation that resolves is not a citation that
supports the claim.

Usage:
    python axis-validate.py <review.json|review.md> [--repo-path PATH] [--require-schema]

Exit codes:
    0 - All checks passed
    1 - At least one hard failure, or the review file could not be read
    2 - No hard failure, but the schema shape was not checked (advisory);
        also a command-line usage error
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple


def is_path_within_repo(full_path: Path, repo_root: Path) -> bool:
    """Check if resolved path is within repo root (robust against traversal attacks)."""
    try:
        # Use relative_to which raises ValueError if not a subpath
        full_path.relative_to(repo_root)
        return True
    except ValueError:
        return False


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Validate Axis Engineering review output against contract"
    )
    parser.add_argument(
        "review_path",
        help="Path to review file (.json or .md with embedded JSON block)"
    )
    parser.add_argument(
        "--repo-path",
        default=".",
        help="Path to repository root for citation resolution (default: current directory)"
    )
    parser.add_argument(
        "--require-schema",
        action="store_true",
        help="Fail hard (exit 1) if jsonschema is not installed; default is advisory only"
    )
    return parser.parse_args()


def load_review_data(review_path: str) -> Dict[str, Any]:
    """Load review data from JSON file or extract from Markdown."""
    path = Path(review_path)
    
    if not path.exists():
        print(f"ERROR: Review file not found: {review_path}", file=sys.stderr)
        sys.exit(1)
    
    content = path.read_text(encoding="utf-8")

    # If it's a .md file, try to extract JSON from a ```json code block
    if path.suffix.lower() == ".md":
        # A doc may contain multiple ```json blocks (e.g. a schema example
        # before the actual review output) - parse each and prefer the one
        # that looks like a review document over the first block found.
        matches = list(re.finditer(r'```json\s*\n(.*?)\n```', content, re.DOTALL))
        if not matches:
            print("ERROR: No JSON code block found in Markdown file", file=sys.stderr)
            sys.exit(1)
        candidates = []
        for match in matches:
            try:
                candidates.append(json.loads(match.group(1)))
            except json.JSONDecodeError:
                continue
        if not candidates:
            print("ERROR: No valid JSON found in any ```json code block", file=sys.stderr)
            sys.exit(1)
        for candidate in candidates:
            if isinstance(candidate, dict) and "schema_version" in candidate and "findings" in candidate:
                return candidate
        return candidates[-1]

    try:
        return json.loads(content)
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid JSON: {e}", file=sys.stderr)
        sys.exit(1)


def validate_schema_version(data: Dict[str, Any]) -> Tuple[bool, str, List[Dict]]:
    """Check schema version is present and valid."""
    version = data.get("schema_version")
    if not version:
        return False, "Missing schema_version field", [{"issue": "schema_version is required"}]
    if version not in ("1.0.0", "1.1.0"):
        return False, f"Unsupported schema_version: expected 1.0.0 or 1.1.0, got {version}", [
            {"issue": f"schema_version {version} is not supported"}
        ]
    return True, f"Schema version: {version}", []


def normalise_findings(raw: Any) -> Tuple[List[Dict[str, Any]], List[Dict]]:
    """
    Return (usable findings, shape failures).
    The checks below need a list of objects. Anything else is reported as a
    failure here, so the run ends in a report and not a traceback when
    jsonschema is absent.
    """
    if not isinstance(raw, list):
        return [], [{"issue": "findings must be a list (missing or wrong type)"}]
    usable = [f for f in raw if isinstance(f, dict)]
    dropped = len(raw) - len(usable)
    if dropped:
        return usable, [{"issue": f"{dropped} entry(ies) in findings are not objects"}]
    return usable, []


def check_citation_coverage(findings: List[Dict[str, Any]], shape_failures: List[Dict] = ()) -> Tuple[bool, str, List[Dict]]:
    """
    Check 1: Citation coverage.
    Every 'defect' and 'fact' finding must have ≥1 citation.
    'recommendation' and 'absence' findings are exempt.
    shape_failures (from normalise_findings) fail this check.
    """
    failures = list(shape_failures)
    total_defect_fact = 0
    cited_defect_fact = 0
    
    for finding in findings:
        finding_type = finding.get("type", "defect")
        finding_id = finding.get("id", "unknown")
        
        if finding_type in ("defect", "fact"):
            total_defect_fact += 1
            citations = finding.get("citations", [])
            if not citations:
                failures.append({
                    "finding_id": finding_id,
                    "issue": f"{finding_type} finding has no citations (required)"
                })
            else:
                cited_defect_fact += 1
    
    if failures:
        return False, f"Citation coverage: {cited_defect_fact}/{total_defect_fact} (failures: {len(failures)})", failures
    
    return True, f"Citation coverage: {cited_defect_fact}/{total_defect_fact}", []


def check_citation_resolution(findings: List[Dict[str, Any]], repo_path: str) -> Tuple[bool, str, List[Dict]]:
    """
    Check 2: Citation resolution.
    For each citation:
    - File must exist at repo_path/file
    - Line number must be within file's actual line count
    """
    failures = []
    total_citations = 0
    resolved_citations = 0
    repo_root = Path(repo_path).resolve()
    line_count_cache: Dict[Path, int] = {}
    
    for finding in findings:
        citations = finding.get("citations") or []
        finding_id = finding.get("id", "unknown")

        if not isinstance(citations, list):
            failures.append({
                "finding_id": finding_id,
                "issue": "citations must be a list"
            })
            continue

        for citation in citations:
            total_citations += 1
            if not isinstance(citation, dict):
                failures.append({
                    "finding_id": finding_id,
                    "issue": "citation must be an object with file and line"
                })
                continue
            file_path = citation.get("file", "")
            line_num = citation.get("line", 0)
            
            # Normalize path and resolve relative to repo root
            try:
                full_path = (repo_root / file_path).resolve()
                # Ensure it's within repo root (security check - robust against traversal)
                if not is_path_within_repo(full_path, repo_root):
                    failures.append({
                        "finding_id": finding_id,
                        "citation": f"{file_path}:{line_num}",
                        "issue": "Citation path escapes repository root"
                    })
                    continue
            except Exception as e:
                failures.append({
                    "finding_id": finding_id,
                    "citation": f"{file_path}:{line_num}",
                    "issue": f"Invalid path: {e}"
                })
                continue
            
            # Check file exists
            if not full_path.exists():
                failures.append({
                    "finding_id": finding_id,
                    "citation": f"{file_path}:{line_num}",
                    "issue": f"File not found: {file_path}"
                })
                continue
            
            # Check it's a file (not directory)
            if not full_path.is_file():
                failures.append({
                    "finding_id": finding_id,
                    "citation": f"{file_path}:{line_num}",
                    "issue": f"Not a file: {file_path}"
                })
                continue
            
            # Check line number is valid (with caching)
            try:
                if full_path in line_count_cache:
                    line_count = line_count_cache[full_path]
                else:
                    line_count = sum(1 for _ in full_path.open(encoding="utf-8", errors="ignore"))
                    line_count_cache[full_path] = line_count
                if line_num < 1 or line_num > line_count:
                    failures.append({
                        "finding_id": finding_id,
                        "citation": f"{file_path}:{line_num}",
                        "issue": f"Line {line_num} out of range (file has {line_count} lines)"
                    })
                    continue
            except Exception as e:
                failures.append({
                    "finding_id": finding_id,
                    "citation": f"{file_path}:{line_num}",
                    "issue": f"Cannot read file: {e}"
                })
                continue
            
            resolved_citations += 1
    
    if failures:
        return False, f"Citation resolution: {resolved_citations}/{total_citations} (dead: {len(failures)})", failures
    
    return True, f"Citation resolution: {resolved_citations}/{total_citations}", []


def check_handle_firing(contract: Dict[str, Any], findings: List[Dict[str, Any]]) -> Tuple[bool, str, List[Dict]]:
    """
    Check 3: Handle firing.
    Every handle named in contract.axes must own ≥1 finding.
    Guards against cargo-culting ("I said STRIDE but produced zero security findings").
    """
    axes = contract.get("axes", [])
    if not isinstance(axes, list) or not all(isinstance(h, str) for h in axes):
        return False, "Handle firing: contract.axes is not a list of handle names", [
            {"issue": "contract.axes must be a list of strings"}
        ]
    contract_handles = set(axes)
    fired_handles = set()
    shape_failures = []

    for finding in findings:
        handle = finding.get("handle")
        if handle and not isinstance(handle, str):
            shape_failures.append({
                "finding_id": finding.get("id", "unknown"),
                "issue": "handle must be a string"
            })
        elif handle:
            fired_handles.add(handle)

    unfired_handles = contract_handles - fired_handles

    if shape_failures:
        return False, f"Handle firing: {len(shape_failures)} finding(s) with a handle that is not a string", shape_failures

    if unfired_handles:
        handle_list = ", ".join(sorted(unfired_handles))
        fired_in_contract = contract_handles & fired_handles
        return False, f"Handle firing: {len(fired_in_contract)}/{len(contract_handles)} (unfired: {handle_list})", [
            {"handle": h, "issue": "Named in contract but no findings produced"} for h in unfired_handles
        ]
    
    # Print only contract handles that fired. Other fired handles are not part of this check.
    return True, f"Handle firing: {', '.join(sorted(contract_handles & fired_handles))}", []


def check_ledger_integrity(assumptions: Any) -> Tuple[bool, str, List[Dict]]:
    """
    Check 4: Ledger integrity.
    The assumptions list must be present. An empty list passes.
    The caller passes the raw value with no default, so a missing key arrives as None.
    """
    if not isinstance(assumptions, list):
        return False, "Ledger integrity: assumptions list is missing", [
            {"issue": "assumptions is required and must be a list (use [] if there are none)"}
        ]

    statuses = [a.get("status") for a in assumptions if isinstance(a, dict)]
    unknown_count = statuses.count("unknown")
    verified_count = statuses.count("verified")
    refuted_count = statuses.count("refuted")
    
    return True, f"Ledger integrity: {unknown_count} unknown, {verified_count} verified, {refuted_count} refuted", []


ANDON_CATEGORIES = {"data-loss", "security"}


def check_andon_rule(findings: List[Dict[str, Any]], contract: Dict[str, Any]) -> Tuple[bool, str, List[Dict]]:
    """
    Check 5: Andon rule.
    contract.stop must be "Andon" or "None". A missing stop rule fails.
    If contract.stop == "Andon" and any finding has severity "critical" or "high"
    AND type "defect" AND category is "data-loss" or "security", then stop_triggered must be true.
    If category is omitted, falls back to conservative (triggers Andon).
    """
    stop = contract.get("stop")
    if stop == "None":
        return True, "Andon rule: not enabled (contract.stop is None)", []
    if stop != "Andon":
        return False, "Andon rule: contract has no valid stop rule", [
            {"issue": f"contract.stop must be \"Andon\" or \"None\", got {json.dumps(stop)}"}
        ]

    violations = []

    for finding in findings:
        severity = finding.get("severity", "")
        finding_type = finding.get("type", "")
        stop_triggered = finding.get("stop_triggered", False)
        finding_id = finding.get("id", "unknown")
        category = finding.get("category")

        # Category narrows Andon eligibility; None = conservative fallback
        andon_relevant = (category in ANDON_CATEGORIES) if category is not None else True

        if severity in ("critical", "high") and finding_type == "defect" and andon_relevant and not stop_triggered:
            violations.append({
                "finding_id": finding_id,
                "severity": severity,
                "issue": f"{severity} severity {category or 'defect'} but stop_triggered=false (Andon rule violation)"
            })

    if violations:
        return False, f"Andon rule: {len(violations)} violations", violations

    return True, "Andon rule: All critical/high security/data-loss defects have stop_triggered", []


def check_schema_conformance(data: Dict[str, Any], script_dir: Path, require_schema: bool = False) -> Tuple[bool, str, List[Dict], bool]:
    """
    Check 0b: Document shape conforms to review-schema.json.
    Uses jsonschema if available (hard check); degrades to advisory if not installed.
    Returns 4-tuple: (passed, message, failures, advisory)
    """
    schema_path = script_dir.parent / "assets" / "review-schema.json"
    if not schema_path.exists():
        if require_schema:
            return False, "Schema conformance: schema required but review-schema.json not found", [], False
        msg = "Schema conformance: schema file not found (skipped)"
        return False, msg, [], True  # not passed, advisory
    try:
        import jsonschema
    except ImportError:
        if require_schema:
            return False, "Schema conformance: jsonschema required but not installed", [], False
        msg = "Schema conformance: jsonschema not installed - shape NOT enforced"
        return False, msg, [], True  # not passed, advisory
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)
    errors = sorted(validator.iter_errors(data), key=lambda e: list(e.path))
    if errors:
        failures = [{"issue": f"{'/'.join(str(p) for p in e.path) or '<root>'}: {e.message}"}
                    for e in errors]
        return False, f"Schema conformance: {len(errors)} violation(s)", failures, False
    return True, "Schema conformance: valid", [], False


def count_failures(results: List[Tuple[str, bool, str, List[Dict]]], schema_advisory: bool = False) -> Tuple[int, int]:
    """Return (hard failures, advisory warnings). Only schema_conformance can be advisory."""
    hard_failures = 0
    advisory_warnings = 0
    for check_name, passed, _, _ in results:
        if passed:
            continue
        if check_name == "schema_conformance" and schema_advisory:
            advisory_warnings += 1
        else:
            hard_failures += 1
    return hard_failures, advisory_warnings


def format_conformance_report(results: List[Tuple[str, bool, str, List[Dict]]], schema_advisory: bool = False) -> str:
    """Format the conformance report for output."""
    lines = [
        "axis-validate: Contract Conformance Report",
        "==========================================",
        ""
    ]

    passed_count = sum(1 for _, p, _, _ in results if p)
    total = len(results)

    lines.append(f"Overall: {passed_count}/{total} checks passed")
    lines.append("")

    for check_name, passed, message, failures in results:
        is_advisory = (check_name == "schema_conformance" and schema_advisory)
        if passed:
            status = "✓"
        elif is_advisory:
            status = "⚠"  # warning for advisory (skipped/absent)
        else:
            status = "✗"
        lines.append(f"  {check_name}: {message} {status}")

        if failures:
            for failure in failures:
                finding_id = failure.get("finding_id", failure.get("handle", ""))
                issue = failure.get("issue", str(failure))
                if finding_id:
                    lines.append(f"      {finding_id}: {issue}")
                else:
                    lines.append(f"      {issue}")

    lines.append("")

    # The closing line follows the exit code: hard failures first, then advisory.
    hard_failures, _ = count_failures(results, schema_advisory)
    if hard_failures > 0:
        lines.append(f"{hard_failures} hard failure(s). Failures must be resolved before review is accepted.")
    elif passed_count < total:
        lines.append("No hard failures, but the schema shape was not checked. Format not fully verified.")
    else:
        lines.append("All checks passed. Format conformant.")
    lines.append("Note: this checks form, not truth. A citation that resolves is not a citation that supports the claim.")
    
    return "\n".join(lines)


def main():
    args = parse_args()
    
    # Load review data
    data = load_review_data(args.review_path)
    if not isinstance(data, dict):
        print("ERROR: Review document must be a JSON object", file=sys.stderr)
        sys.exit(1)

    # Extract components. No defaults: a missing part must fail its check,
    # with or without jsonschema.
    contract = data.get("contract")
    if not isinstance(contract, dict):
        contract = {}  # check_andon_rule then fails on the missing stop rule
    findings, findings_shape_failures = normalise_findings(data.get("findings"))
    assumptions = data.get("assumptions")
    
    # Run all checks
    results = []
    schema_conformance_advisory = False  # track if schema check is advisory
    script_dir = Path(__file__).parent

    # Check 0: Schema version
    passed, message, _ = validate_schema_version(data)
    results.append(("schema_version", passed, message, []))

    # Check 0b: Schema conformance (shape validation)
    passed, message, failures, advisory = check_schema_conformance(data, script_dir, args.require_schema)
    results.append(("schema_conformance", passed, message, failures))
    schema_conformance_advisory = advisory  # store advisory status

    # Check 1: Citation coverage
    passed, message, failures = check_citation_coverage(findings, findings_shape_failures)
    results.append(("citations", passed, message, failures))

    # Check 2: Citation resolution
    passed, message, failures = check_citation_resolution(findings, args.repo_path)
    results.append(("resolution", passed, message, failures))

    # Check 3: Handle firing
    passed, message, failures = check_handle_firing(contract, findings)
    results.append(("handles", passed, message, failures))

    # Check 4: Ledger integrity
    passed, message, failures = check_ledger_integrity(assumptions)
    results.append(("ledger", passed, message, failures))

    # Check 5: Andon rule
    passed, message, failures = check_andon_rule(findings, contract)
    results.append(("andon", passed, message, failures))

    # Output report
    report = format_conformance_report(results, schema_conformance_advisory)
    print(report)

    # Determine exit code
    # Exit 1 = at least one hard failure
    # Exit 2 = no hard failure, but the schema shape was not checked (advisory)
    # Exit 0 = all passed
    hard_failures, advisory_warnings = count_failures(results, schema_conformance_advisory)

    if hard_failures > 0:
        sys.exit(1)
    if advisory_warnings > 0:
        sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    main()
