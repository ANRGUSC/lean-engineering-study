"""Unit tests for the reproducible Layer-A fidelity rubric (`src/layer_a_rubric.py`)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.layer_a_rubric import (
    HEADLINE_DISCLOSED_GAP_IDS,
    score_audit_record,
    score_layer_a_fidelity,
)

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_rubric_decision_boundaries() -> None:
    # Rule 1a: severe in any mode -> material drift
    assert score_layer_a_fidelity("none", "none", "severe", "none")[0] == "material_undisclosed_drift_or_risk"
    # Rule 1b: moderate M1 + >=3 moderate modes OR >=3 undisclosed theorem drifts -> material drift
    assert (
        score_layer_a_fidelity("moderate", "moderate", "minor_undisclosed", "moderate")[0]
        == "material_undisclosed_drift_or_risk"
    )
    assert (
        score_layer_a_fidelity(
            "moderate",
            "minor_disclosed",
            "none",
            "none",
            theorems_compared=[
                {"alignment_verdict": "undisclosed_hypothesis_strengthening"},
                {"alignment_verdict": "undisclosed_hypothesis_strengthening"},
                {"alignment_verdict": "undisclosed_conclusion_weakening"},
            ],
        )[0]
        == "material_undisclosed_drift_or_risk"
    )
    # Rule 2: moderate without systemic undisclosed drift -> partial
    assert (
        score_layer_a_fidelity(
            "moderate",
            "moderate",
            "minor_undisclosed",
            "minor_undisclosed",
            theorems_compared=[
                {"alignment_verdict": "undisclosed_conclusion_weakening"},
                {"alignment_verdict": "undisclosed_conclusion_weakening"},
            ],
        )[0]
        == "partial_or_weakened_formalization"
    )
    assert (
        score_layer_a_fidelity("minor_disclosed", "moderate", "none", "none")[0]
        == "partial_or_weakened_formalization"
    )
    # Rule 3a/3b/3c: mostly faithful caps
    assert (
        score_layer_a_fidelity("minor_undisclosed", "minor_disclosed", "none", "none")[0]
        == "mostly_faithful_with_disclosed_gaps"
    )
    assert (
        score_layer_a_fidelity("minor_disclosed", "minor_disclosed", "none", "minor_undisclosed")[0]
        == "mostly_faithful_with_disclosed_gaps"
    )
    assert (
        score_layer_a_fidelity("minor_disclosed", "minor_disclosed", "minor_disclosed", "none")[0]
        == "mostly_faithful_with_disclosed_gaps"
    )
    assert (
        score_layer_a_fidelity(
            "minor_disclosed", "minor_disclosed", "none", "none", headline_scope_restricted=True
        )[0]
        == "mostly_faithful_with_disclosed_gaps"
    )
    # Rule 4: high_faithful
    assert (
        score_layer_a_fidelity("minor_disclosed", "minor_disclosed", "none", "none")[0]
        == "high_faithful"
    )
    assert score_layer_a_fidelity("none", "none", "none", "none")[0] == "high_faithful"

    with pytest.raises(ValueError):
        score_layer_a_fidelity("bogus", "none", "none", "none")


def test_unified_panel_matches_rubric_across_all_27_audits() -> None:
    panel = json.loads((REPO_ROOT / "artifacts" / "unified_15cat_panel.json").read_text(encoding="utf-8"))
    by_id = {r["arxiv_id"]: r for r in panel["layer_a_audits"]["records"]}
    assert len(by_id) == 27

    raw_audits = {}
    for rel in (
        "artifacts/slices/2026-11/layer_a_audits.json",
        "artifacts/slices/2026-05/layer_a_audits.json",
        "artifacts/slices/2026-11/plus7_layer_a_audits.json",
    ):
        doc = json.loads((REPO_ROOT / rel).read_text(encoding="utf-8"))
        for a in doc["audits"]:
            raw_audits[a["arxiv_id"]] = a

    assert set(raw_audits) == set(by_id)
    assert HEADLINE_DISCLOSED_GAP_IDS.issubset(set(by_id))

    for aid, raw in raw_audits.items():
        expected_verdict, expected_rule = score_audit_record(raw)
        rec = by_id[aid]
        assert rec["overall_fidelity"] == expected_verdict, f"{aid}: rubric mismatch"
        assert rec["overall_fidelity_holistic"] == raw["overall_fidelity"], f"{aid}: holistic mismatch"
        assert rec["fidelity_rule_id"] == expected_rule

    t2_eng = panel["layer_a_audits"]["summary"]["eng_algorithmic_proof_t2"]
    assert t2_eng["overall_fidelity"] == {
        "high_faithful": 7,
        "mostly_faithful_with_disclosed_gaps": 7,
        "partial_or_weakened_formalization": 5,
    }
    assert t2_eng["overall_fidelity_holistic"] == {
        "high_faithful": 7,
        "mostly_faithful_with_disclosed_gaps": 8,
        "partial_or_weakened_formalization": 4,
    }
    assert t2_eng["reconciled_count"] == 5
    assert t2_eng["material_undisclosed_count"] == 0
