#!/usr/bin/env python3
"""Compare current BGP peer state against a JSON baseline."""

import argparse
import json
import sys
from pathlib import Path


def load_json(path: str) -> dict:
    with Path(path).open("r", encoding="utf-8") as f:
        return json.load(f)


def audit_peers(baseline: dict, current: dict) -> tuple[int, int, list[str]]:
    passed = 0
    failed = 0
    lines = []

    current_peers = {p["neighbor"]: p for p in current.get("peers", [])}

    for expected in baseline.get("peers", []):
        neighbor = expected["neighbor"]
        asn = expected["asn"]
        exp_state = expected.get("state", "Established")
        min_prefixes = expected.get("min_prefixes", 0)

        actual = current_peers.get(neighbor)
        if not actual:
            failed += 1
            lines.append(f"[FAIL] {neighbor:<14} (AS {asn}) | State: Missing     | Expected: {exp_state}")
            continue

        act_state = actual.get("state", "Unknown")
        act_prefixes = actual.get("prefixes_received", 0)

        if act_state != exp_state:
            failed += 1
            lines.append(f"[FAIL] {neighbor:<14} (AS {asn}) | State: {act_state:<11} | Expected: {exp_state}")
        elif act_prefixes < min_prefixes:
            failed += 1
            lines.append(
                f"[FAIL] {neighbor:<14} (AS {asn}) | State: {act_state:<11} | "
                f"Prefixes: {act_prefixes:<3} (expected >= {min_prefixes})"
            )
        else:
            passed += 1
            lines.append(
                f"[PASS] {neighbor:<14} (AS {asn}) | State: {act_state:<11} | "
                f"Prefixes: {act_prefixes:<3} (expected >= {min_prefixes})"
            )

    return passed, failed, lines


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit BGP peer state and prefix drift against a JSON baseline.")
    parser.add_argument("--baseline", required=True, help="Path to baseline JSON file")
    parser.add_argument("--current", required=True, help="Path to current state JSON file")
    args = parser.parse_args()

    baseline = load_json(args.baseline)
    current = load_json(args.current)

    passed, failed, lines = audit_peers(baseline, current)
    status = "ALL CHECKS PASSED" if failed == 0 else "ATTENTION REQUIRED"

    print("=== BGP Health Check Report ===")
    print(f"Status: {status} ({passed} passed, {failed} failed)\n")
    for line in lines:
        print(line)

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
