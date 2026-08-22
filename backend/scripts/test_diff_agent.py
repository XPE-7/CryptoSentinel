"""
Feeds diff_node five hand-built before/after pairs and checks that it
gets the right answer on each: the correct change_type when something
real changed, and has_changed=False when the only difference is
cosmetic. This is the Phase 3 checkpoint from the build brief.

    cd backend
    python scripts/test_diff_agent.py
"""

import sys
import time
from pathlib import Path

# Windows consoles default to cp1252, which can't print every character a
# model might produce (curly quotes, non-breaking spaces, etc). Replacing
# undisplayable characters beats crashing the whole test run over cosmetics.
sys.stdout.reconfigure(errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents.nodes.differ import run_diff  # noqa: E402

# Each case: (name, previous, current, expected_change_type or None for "no change")
CASES = [
    (
        "KYC threshold tightened (India)",
        """FIU-IND Guidance on Virtual Digital Asset Service Providers

VASPs must complete Know Your Customer (KYC) verification for any customer transaction
exceeding Rs. 50,000 in a single day. Transactions below this threshold do not require
identity verification under this guidance.

Last updated: 2026-01-14""",
        """FIU-IND Guidance on Virtual Digital Asset Service Providers

VASPs must complete Know Your Customer (KYC) verification for any customer transaction
exceeding Rs. 10,000 in a single day. Transactions below this threshold do not require
identity verification under this guidance.

Last updated: 2026-03-02""",
        "tightened",
    ),
    (
        "New requirement added (Travel Rule)",
        """FinCEN Guidance on Virtual Asset Service Providers

VASPs must maintain records of all transactions above $3,000 for a period of five years.""",
        """FinCEN Guidance on Virtual Asset Service Providers

VASPs must maintain records of all transactions above $3,000 for a period of five years.
Effective July 1, 2026, VASPs must also transmit originator and beneficiary information
(the "Travel Rule") for any transfer exceeding $1,000 to the receiving financial institution.""",
        "new_requirement",
    ),
    (
        "Requirement relaxed (DeFi exemption)",
        """ESMA MiCA Guidance on Crypto-Asset Service Providers

All entities facilitating the exchange or custody of crypto-assets, including software
protocols with no identifiable operator, must obtain CASP authorization before offering
services to EU residents.""",
        """ESMA MiCA Guidance on Crypto-Asset Service Providers

All entities facilitating the exchange or custody of crypto-assets must obtain CASP
authorization before offering services to EU residents. Fully decentralized protocols with
no identifiable operator, owner, or controlling party are exempt from this authorization
requirement.""",
        "relaxed",
    ),
    (
        "Definition changed (what counts as a security)",
        """SEC Framework for Digital Asset Analysis

A digital asset is analyzed as a security under the Howey test when purchasers have a
reasonable expectation of profit derived from the managerial efforts of a third party,
regardless of the token's underlying technology.""",
        """SEC Framework for Digital Asset Analysis

A digital asset is analyzed as a security under the Howey test when purchasers have a
reasonable expectation of profit derived from the managerial efforts of a third party.
Tokens issued by a network that has reached genuine decentralization, such that no single
party's managerial efforts remain essential to the enterprise, are not securities under
this framework.""",
        "new_definition",  # carves a new exclusion into what "security" covers
    ),
    (
        "Cosmetic only — nav and date stamp, no legal change",
        """[Skip to main content] [Home] [Press Releases] [Contact Us]

RBI Press Release: Guidelines on Crypto-Asset Related Activities

Regulated entities must continue to exercise customer due diligence in line with existing
Master Directions on KYC.

Page last reviewed: 2026-02-10 | Feedback""",
        """[Skip to main content] [Home] [Press Releases] [About RBI] [Contact Us]

RBI Press Release: Guidelines on Crypto-Asset Related Activities

Regulated entities must continue to exercise customer due diligence in line with existing
Master Directions on KYC.

Page last reviewed: 2026-04-22 | Feedback | Site Map""",
        None,
    ),
]


def main() -> None:
    passed = 0
    for i, (name, previous, current, expected) in enumerate(CASES):
        if i > 0:
            time.sleep(3)  # Gemini's free tier is generous, but no need to hammer it

        print(f"\n[{i + 1}/{len(CASES)}] {name}")
        diff = run_diff(previous, current)

        if expected is None:
            ok = diff is None
            print(f"  expected: no change | got: {'no change' if diff is None else diff.change_type}")
        else:
            ok = diff is not None and diff.change_type == expected
            got = diff.change_type if diff else "no change"
            print(f"  expected: {expected} | got: {got}")
            if diff:
                print(f"  what_changed: {diff.what_changed}")

        print("  PASS" if ok else "  FAIL")
        passed += ok

    print(f"\n{passed}/{len(CASES)} cases correct.")
    if passed != len(CASES):
        sys.exit(1)


if __name__ == "__main__":
    main()
