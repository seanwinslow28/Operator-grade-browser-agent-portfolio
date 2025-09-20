#!/usr/bin/env python3
"""
Audit log verification script for the example-form scenario.
Verifies that the contact form submission was properly logged.
"""

import json
import pathlib
import sys


def verify_audit_logs(audit_file: pathlib.Path) -> bool:
    """
    Verify audit logs contain the expected actions for the example-form scenario.

    Returns:
        bool: True if all assertions pass, False otherwise
    """
    if not audit_file.exists():
        print(f"[ERROR] Audit file not found: {audit_file}")
        return False

    # Load audit log entries
    try:
        lines = audit_file.read_text().strip().split("\n")
        events = [json.loads(line) for line in lines if line.strip()]
    except Exception as e:
        print(f"[ERROR] Error reading audit file: {e}")
        return False

    print(f"[INFO] Found {len(events)} audit events")

    # Assertion 1: Contact form was opened
    open_url_events = [
        e for e in events if e["kind"] == "open_url" and "contact_form.html" in e["url"]
    ]
    if not open_url_events:
        print("[FAIL] Assertion 1 FAILED: No contact_form.html open_url event found")
        return False
    print("[PASS] Assertion 1 PASSED: Contact form was opened")

    # Assertion 2: Form fields were filled (name, email, message)
    fill_events = [e for e in events if e["kind"] == "fill"]
    required_fills = ["#name", "#email", "#message"]
    found_fills = {e["selector"] for e in fill_events}

    if not all(selector in found_fills for selector in required_fills):
        missing = set(required_fills) - found_fills
        print(f"[FAIL] Assertion 2 FAILED: Missing form fills: {missing}")
        return False
    print("[PASS] Assertion 2 PASSED: All form fields were filled (name, email, message)")

    # Assertion 3: Submit button was clicked and success message extracted
    click_events = [
        e for e in events if e["kind"] == "click" and e["selector"] == "#submit" and e["ok"]
    ]
    extract_events = [
        e
        for e in events
        if e["kind"] == "extract_text" and "Message Sent Successfully" in (e.get("value") or "")
    ]

    if not click_events:
        print("[FAIL] Assertion 3 FAILED: No successful submit click found")
        return False
    if not extract_events:
        print("[FAIL] Assertion 3 FAILED: No success message extraction found")
        return False
    print("[PASS] Assertion 3 PASSED: Submit clicked successfully and success message extracted")

    print(
        "\n[SUCCESS] All audit log assertions passed! The example-form scenario executed correctly."
    )
    return True


def main():
    if len(sys.argv) < 2:
        print("Usage: python verify_audit.py <run_dir>")
        print("Example: python verify_audit.py .artifacts/run-20250830-002929")
        sys.exit(1)

    run_dir = pathlib.Path(sys.argv[1])
    audit_file = run_dir / "audit.jsonl"

    print(f"[VERIFY] Verifying audit logs in: {run_dir}")
    success = verify_audit_logs(audit_file)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
