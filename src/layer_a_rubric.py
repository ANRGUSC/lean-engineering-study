"""Reproducible two-layer scoring rubric for Phase-2 Layer-A semantic fidelity audits.

Maps the four Layer-A failure-mode severities (`mode1`–`mode4`), theorem-level
undisclosed alignment discrepancies, and headline-theorem scope status onto the
four canonical `overall_fidelity` levels:
  - `material_undisclosed_drift_or_risk`
  - `partial_or_weakened_formalization`
  - `mostly_faithful_with_disclosed_gaps`
  - `high_faithful`

See `docs/layer_a_fidelity_rubric.md` for full rationale and the 27-repository
reconciliation table.
"""

from __future__ import annotations

from collections import Counter
from typing import Any

SEVERITY_LEVELS = (
    "none",
    "minor_disclosed",
    "minor_undisclosed",
    "moderate",
    "severe",
)

OVERALL_FIDELITY_LEVELS = (
    "high_faithful",
    "mostly_faithful_with_disclosed_gaps",
    "partial_or_weakened_formalization",
    "material_undisclosed_drift_or_risk",
)

UNDISCLOSED_THEOREM_VERDICTS = frozenset(
    {
        "undisclosed_hypothesis_strengthening",
        "undisclosed_conclusion_weakening",
    }
)

# Papers whose four mode severities are all `none` or `minor_disclosed` (with
# `mode3 == "none"`), yet whose disclosed Mode-2 scope gaps restrict or
# condition headline theorems rather than merely omitting peripheral remarks,
# secondary corollaries, or asymptotic runtime complexity:
#   - 2611.10902: Theorem 4 verified only for K = 2 groups (not general K)
#   - 2611.12585: Main theorem conditioned on external premise P1 and unproved
#                 continuous-PDE equivalence [7, Theorem 2.2]
#   - 2611.05136: Formalizes Theorem 9.9 only; headline LWE/LAR/PRF/ReLU
#                 reductions (Theorems 1.1, 4.2, 5.4, Props. 10.2–10.4) omitted
#   - 2611.08172: Omits Section 11 general-curve criterion (Thm. 11.2 / Cor. 11.5)
#                 and Corollary B Schur-cube fullness
HEADLINE_DISCLOSED_GAP_IDS: frozenset[str] = frozenset(
    {
        "2611.10902",
        "2611.12585",
        "2611.05136",
        "2611.08172",
    }
)


def score_layer_a_fidelity(
    mode1_severity: str,
    mode2_severity: str,
    mode3_severity: str,
    mode4_severity: str,
    *,
    theorems_compared: list[dict[str, Any]] | None = None,
    headline_scope_restricted: bool = False,
) -> tuple[str, str]:
    """Compute canonical `(overall_fidelity, rule_id)` under Layer-A Rubric v1.0.

    Rules (evaluated strictly top-to-bottom):
      1. `material_undisclosed_drift_or_risk`:
         - Any mode is `severe`; OR
         - `mode1_severity == "moderate"` AND (at least 3 modes are `moderate`
           OR at least 3 compared theorems carry an undisclosed hypothesis
           strengthening / conclusion weakening verdict).
      2. `partial_or_weakened_formalization`:
         - Not Rule 1, AND any of `mode1`–`mode4` is `moderate`.
      3. `mostly_faithful_with_disclosed_gaps`:
         - Not Rules 1–2, AND any of:
           (a) any `minor_undisclosed` in `mode1`–`mode4`,
           (b) `mode3_severity != "none"` (disclosed custom-abstraction boundary),
           (c) `headline_scope_restricted` is True (disclosed scope restriction
               or external premise affecting headline theorems).
      4. `high_faithful`:
         - All four modes are in `{"none", "minor_disclosed"}`,
           `mode3_severity == "none"`, and `headline_scope_restricted` is False.
    """
    modes = (mode1_severity, mode2_severity, mode3_severity, mode4_severity)
    for m in modes:
        if m not in SEVERITY_LEVELS:
            raise ValueError(f"Unknown Layer-A mode severity: {m!r}")

    tv = Counter(
        t.get("alignment_verdict", "")
        for t in (theorems_compared or [])
        if isinstance(t, dict)
    )
    undisclosed_thm_drifts = sum(tv[v] for v in UNDISCLOSED_THEOREM_VERDICTS)
    moderate_count = sum(1 for m in modes if m == "moderate")

    if "severe" in modes:
        return "material_undisclosed_drift_or_risk", "R1a_severe_mode"
    if mode1_severity == "moderate" and (moderate_count >= 3 or undisclosed_thm_drifts >= 3):
        return "material_undisclosed_drift_or_risk", "R1b_systemic_undisclosed_drift"

    if moderate_count >= 1:
        return "partial_or_weakened_formalization", "R2_moderate_mode"

    if "minor_undisclosed" in modes:
        return "mostly_faithful_with_disclosed_gaps", "R3a_minor_undisclosed"
    if mode3_severity != "none":
        return "mostly_faithful_with_disclosed_gaps", "R3b_custom_abstraction_boundary"
    if headline_scope_restricted:
        return "mostly_faithful_with_disclosed_gaps", "R3c_disclosed_headline_scope_restriction"

    return "high_faithful", "R4_full_headline_fidelity"


def score_audit_record(audit: dict[str, Any]) -> tuple[str, str]:
    """Score a raw Layer-A audit dict (from `layer_a_audits.json`)."""
    aid = str(audit.get("arxiv_id", ""))
    m1 = audit["mode1_statement_drift"]["severity"]
    m2 = audit["mode2_scope_downgrade"]["severity"]
    m3 = audit["mode3_definition_smuggling"]["severity"]
    m4 = audit["mode4_junk_or_vacuity"]["severity"]
    headline_restricted = bool(
        audit.get("headline_scope_restricted", aid in HEADLINE_DISCLOSED_GAP_IDS)
    )
    return score_layer_a_fidelity(
        m1,
        m2,
        m3,
        m4,
        theorems_compared=audit.get("theorems_compared"),
        headline_scope_restricted=headline_restricted,
    )
