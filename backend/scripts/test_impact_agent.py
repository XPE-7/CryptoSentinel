"""
Runs impact_node against a KYC-threshold-style diff and checks that the
three profiles produce materially different verdicts — a CEX should be
hit hard, a DeFi protocol should be untouched, a custodian should land
somewhere in between. This is the first half of the Phase 4 checkpoint.

    cd backend
    python scripts/test_impact_agent.py
"""

import sys
from pathlib import Path

sys.stdout.reconfigure(errors="replace")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents.nodes.impact import run_impact_assessment  # noqa: E402
from agents.state import SemanticDiff  # noqa: E402

diff = SemanticDiff(
    what_changed="India lowered the KYC verification threshold for VASP customer transactions from Rs. 50,000 to Rs. 10,000 per day.",
    old_obligation="VASPs must verify customer identity for transactions exceeding Rs. 50,000 in a single day.",
    new_obligation="VASPs must verify customer identity for transactions exceeding Rs. 10,000 in a single day.",
    change_type="tightened",
    effective_date=None,
    cited_passages=["exceeding Rs. 10,000 in a single day"],
)


def main() -> None:
    impacts = run_impact_assessment(diff)

    for profile, assessment in impacts.items():
        print(f"\n[{profile}]")
        print(f"  level: {assessment.level}")
        print(f"  why: {assessment.why_it_matters}")
        print(f"  action: {assessment.action_required}")

    cex_level = impacts["cex"].level
    defi_level = impacts["defi"].level

    print("\n--- checks ---")
    cex_ok = cex_level in ("critical", "high")
    print(f"CEX is critical/high: {cex_ok} (got {cex_level})")

    defi_ok = defi_level == "not_applicable"
    print(f"DeFi is not_applicable: {defi_ok} (got {defi_level})")

    distinct_ok = cex_level != defi_level
    print(f"CEX and DeFi verdicts differ: {distinct_ok}")

    if not (cex_ok and defi_ok and distinct_ok):
        sys.exit(1)


if __name__ == "__main__":
    main()
