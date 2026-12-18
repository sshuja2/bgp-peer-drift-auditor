# BGP Peer Drift Auditor

CLI audit utility that detects BGP peering state changes and prefix-count drift against a JSON baseline using synthetic lab data.

> **Security & Safety Note:** This repository uses strictly synthetic lab data (RFC 1918 private IPv4 addresses and 4-byte private ASNs in the 4200004000s). No production credentials, live configs, or internal topologies are included.

## Features
- **Zero-risk validation:** Compares live/mocked neighbor states against a JSON baseline before or after maintenance windows.
- **Drift detection:** Flags `Down`, `Idle`, `Active`, or missing peers, plus unexpected prefix count drops.
- **CI/CD friendly:** Returns exit code `0` on full pass and `1` if any peer fails validation.
- **Standard library only:** Runs with Python 3.8+ with no external dependencies.

## Quick Start
```bash
python3 check_bgp.py --baseline sample_data/baseline.json --current sample_data/current.json

```
## Sample Output
```text
=== BGP Health Check Report ===
Status: ATTENTION REQUIRED (2 passed, 2 failed)

[PASS] 10.255.0.2     (AS 4200004001) | State: Established | Prefixes: 120 (expected >= 100)
[PASS] 10.255.0.10    (AS 4200004002) | State: Established | Prefixes: 45  (expected >= 40)
[FAIL] 192.168.255.15 (AS 4200004003) | State: Active      | Expected: Established
[FAIL] 10.255.0.9     (AS 4200004004) | State: Established | Prefixes: 5   (expected >= 50)
```

## Roadmap
- Add optional Netmiko/NAPALM collector adapter for live lab devices (EVE-ng/container lab).
- Add GitHub Actions workflow to run automated checks on pull requests.
