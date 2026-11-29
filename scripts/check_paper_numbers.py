#!/usr/bin/env python3
"""Programmatic numeric consistency & scholarly-register gate for `papers/lean-adoption-2026/main.tex`.

Verifies all five empirical tables (`tab:time`, `tab:fields`, `tab:elig`, `tab:builds`,
`tab:semantic`), headline prose statistics, confidence intervals, multipliers, and
scholarly-register invariants directly against the canonical git-tracked JSON artifacts:
  - `artifacts/unified_15cat_panel.json`
  - `artifacts/lean_eligibility_t2.json`
  - `artifacts/lean_eligibility_e1_t2_summary.json`

Exit code 0 if every check passes; non-zero with exact expected-vs-found diffs on drift.
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_TEX = REPO_ROOT / "papers" / "lean-adoption-2026" / "main.tex"
DEFAULT_PANEL = REPO_ROOT / "artifacts" / "unified_15cat_panel.json"
DEFAULT_ELIG_T2 = REPO_ROOT / "artifacts" / "lean_eligibility_t2.json"
DEFAULT_ELIG_E1 = REPO_ROOT / "artifacts" / "lean_eligibility_e1_t2_summary.json"

FORBIDDEN_SCHEMA_TOKENS = (
    "eng_algorithmic_proof",
    "operational_system_fv",
    "pure_math_or_tcs",
    "meta_formalization_system",
    "lean_usage_status",
    "lean_contributed",
    "Tier3_Gold",
    "Tier2_Silver",
    "Tier1_Bronze",
    "P1_paper_first_posthoc",
    "P2_lean_first",
    "P3_blueprint_sync",
    "P4_speclock_solve_distill",
    "P0_opaque_or_unspecified",
    "material_undisclosed_drift_or_risk",
    "high_faithful",
    "mostly_faithful_with_disclosed_gaps",
    "partial_or_weakened_formalization",
    "explicitly_yes",
    "explicitly_no",
    "Mode12_ProcessOpacity",
    "Mode10_ProofBloat",
    "Mode2_ScopeDowngrade",
    "Mode3_CustomDefs",
    "Mode6_SorryOrAxiomOrNativeDecide",
    "Mode7_MetaprogOrUnsafe",
    "paper_domain_role",
    "public_lean_repo",
    "broken_or_missing_repo",
    "v_latest",
    "L1_lean_amenable_math",
    "L2_mathlib_blocked_math",
    "L3_operational_spec_fv",
    "L4_heuristic_or_numerical_only",
    "L5_empirical_or_survey",
    "E1_formal_thm_proof",
    "E1_weak_or_unnumbered_math",
    "E1_no_formal_claims",
)

FORBIDDEN_INTERNAL_PATHS = (
    "src/",
    "scripts/",
    "workflows/",
    "artifacts/",
    "reports/",
    "data/survey.db",
    "data/slice_",
    "docs/",
)


def strip_tex_comments(tex: str) -> str:
    return "\n".join(re.sub(r"(?<!\\)%.*$", "", line) for line in tex.splitlines())


def clean_tex_cell(cell: str) -> str:
    s = cell.strip()
    s = re.sub(r"\\quad\s*", " ", s)
    s = re.sub(r"\\textbf\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\emph\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\texttt\{([^}]*)\}", r"\1", s)
    s = s.replace(r"\ ", " ")
    s = s.replace(r"\%", "%").replace(r"\&", "&").replace(r"\_", "_")
    s = s.replace("~", " ").replace(r"\,", "").replace("{,}", ",")
    s = s.replace("--", "-")
    return re.sub(r"\s+", " ", s).strip()


def extract_table_by_label(tex: str, label: str) -> str:
    """Return the tabular/tabularx body containing \\label{<label>}."""
    for m in re.finditer(r"\\begin\{table\*?\}.*?\\end\{table\*?\}", tex, flags=re.DOTALL):
        block = m.group(0)
        if f"\\label{{{label}}}" in block:
            tm = re.search(r"\\begin\{tabularx?\}.*?\\end\{tabularx?\}", block, flags=re.DOTALL)
            if tm:
                return tm.group(0)
    raise ValueError(f"Table with \\label{{{label}}} not found in LaTeX source")


def split_tabular_rows(tabular_block: str) -> list[list[str]]:
    """Split a LaTeX tabular/tabularx body into cleaned data rows of cells."""
    body = re.sub(
        r"^\\begin\{tabularx?\}(?:\{[^}]*\})?\{[^\n]*?\}",
        "",
        tabular_block,
        count=1,
    )
    body = re.sub(r"\\end\{tabularx?\}\s*$", "", body)
    # Strip header block up to first \midrule
    if r"\midrule" in body:
        body = body.split(r"\midrule", 1)[1]
    body = body.replace(r"\toprule", "").replace(r"\midrule", "").replace(r"\bottomrule", "")

    rows: list[list[str]] = []
    for raw_row in body.split(r"\\"):
        row_txt = raw_row.strip()
        if not row_txt:
            continue
        cells = [clean_tex_cell(c) for c in re.split(r"(?<!\\)&", row_txt)]
        if any(cells):
            rows.append(cells)
    return rows


def _find_row(rows: list[list[str]], prefix: str) -> list[str] | None:
    for r in rows:
        if r and r[0].startswith(prefix):
            return r
    return None


def _check_row(
    errors: list[str],
    table_name: str,
    rows: list[list[str]],
    prefix: str,
    expected_cols: list[str],
) -> None:
    row = _find_row(rows, prefix)
    if row is None:
        errors.append(f"{table_name}: missing row starting with {prefix!r}")
        return
    if len(row) != len(expected_cols) + 1:
        errors.append(
            f"{table_name} [{prefix}]: expected {len(expected_cols) + 1} columns, got {len(row)}: {row}"
        )
        return
    for idx, exp in enumerate(expected_cols, start=1):
        if row[idx] != exp:
            errors.append(
                f"{table_name} [{prefix}][col {idx}]: got {row[idx]!r} != expected {exp!r}"
            )


def check_table_time(tex: str, panel: dict[str, Any]) -> list[str]:
    """Verify Table 1 (`tab:time`): longitudinal counts and rates across T0/T1/T2."""
    errors: list[str] = []
    rows = split_tabular_rows(extract_table_by_label(tex, "tab:time"))
    t0, t1, t2 = panel["slices"]

    _check_row(errors, "tab:time", rows, "Unique preprints", [f"{s['total_papers']:,}" for s in (t0, t1, t2)])
    _check_row(errors, "tab:time", rows, "Lean contributions", [str(s["confirmed_v1"]["count"]) for s in (t0, t1, t2)])
    _check_row(errors, "tab:time", rows, "Share", [f"{s['confirmed_v1']['pct']:.2f}%" for s in (t0, t1, t2)])
    _check_row(
        errors,
        "tab:time",
        rows,
        "Including later revisions",
        [str(s["confirmed_v_latest"]["count"]) for s in (t0, t1, t2)],
    )
    _check_row(
        errors,
        "tab:time",
        rows,
        "Engineering algorithmic proofs",
        [str(s["roles_v1"]["eng_algorithmic_proof"]["count"]) for s in (t0, t1, t2)],
    )
    _check_row(
        errors,
        "tab:time",
        rows,
        "Excluding borderline engineering cases",
        [str(s["roles_v1"]["eng_algorithmic_proof"]["strict_core_count"]) for s in (t0, t1, t2)],
    )
    _check_row(
        errors,
        "tab:time",
        rows,
        "Pure math / theoretical CS",
        [str(s["roles_v1"]["pure_math_or_tcs"]["count"]) for s in (t0, t1, t2)],
    )
    _check_row(
        errors,
        "tab:time",
        rows,
        "Operational system verification",
        [str(s["roles_v1"]["operational_system_fv"]["count"]) for s in (t0, t1, t2)],
    )
    _check_row(
        errors,
        "tab:time",
        rows,
        "Autoformalization systems",
        [str(s["roles_v1"]["meta_formalization_system"]["count"]) for s in (t0, t1, t2)],
    )
    _check_row(
        errors,
        "tab:time",
        rows,
        "Lean full-text candidates",
        [str(s["stage2_lean_candidates"]) for s in (t0, t1, t2)],
    )
    _check_row(
        errors,
        "tab:time",
        rows,
        "Other verification-tool mentions",
        [str(s["beyond_lean_stage2"]["count"]) for s in (t0, t1, t2)],
    )
    return errors


def check_table_fields(tex: str, panel: dict[str, Any]) -> list[str]:
    """Verify Table 2 (`tab:fields`): November 2026 adoption across all 15 categories."""
    errors: list[str] = []
    rows = split_tabular_rows(extract_table_by_label(tex, "tab:fields"))
    t2 = next(s for s in panel["slices"] if s["short_id"] == "T2")
    per_cat = t2["per_category"]

    cat_row_prefixes = {
        "cs.GT": "Game theory (cs.GT)",
        "math.DS": "Dynamical systems (math.DS)",
        "math.OC": "Optimization and control (math.OC)",
        "cs.DC": "Distributed computing (cs.DC)",
        "cs.IT": "Information theory (cs.IT)",
        "cs.CR": "Cryptography and security (cs.CR)",
        "physics.flu-dyn": "Fluid dynamics (physics.flu-dyn)",
        "eess.SY": "Systems and control (eess.SY)",
        "eess.SP": "Signal processing (eess.SP)",
        "cs.PF": "Performance and queueing (cs.PF)",
        "cs.RO": "Robotics (cs.RO)",
        "cs.NI": "Networking (cs.NI)",
        "eess.IV": "Image and video (eess.IV)",
        "cs.CE": "Computational engineering (cs.CE)",
        "eess.AS": "Audio and speech (eess.AS)",
    }

    for cat, prefix in cat_row_prefixes.items():
        c = per_cat[cat]
        k = c["confirmed_v1"]["count"]
        share_str = f"{c['confirmed_v1']['pct']:.2f}%" if k > 0 else "0"
        eng_k = c["roles_v1"]["eng_algorithmic_proof"]
        _check_row(
            errors,
            "tab:fields",
            rows,
            prefix,
            [f"{c['total_papers']:,}", str(k), share_str, str(eng_k)],
        )

    _check_row(
        errors,
        "tab:fields",
        rows,
        "Deduplicated total",
        [
            f"{t2['total_papers']:,}",
            str(t2["confirmed_v1"]["count"]),
            f"{t2['confirmed_v1']['pct']:.2f}%",
            str(t2["roles_v1"]["eng_algorithmic_proof"]["count"]),
        ],
    )
    return errors


def check_table_eligibility(tex: str, elig: dict[str, Any]) -> list[str]:
    """Verify Table 3 (`tab:elig`): pooled November 2026 mathematical eligibility & adoption."""
    errors: list[str] = []
    rows = split_tabular_rows(extract_table_by_label(tex, "tab:elig"))
    cond = elig["overall_t2_pooled"]["conditional_adoption"]

    mapping = [
        ("Theorem-bearing (L1+L2)", cond["tier1_math_alg_given_thm"]),
        ("Lean-amenable math (L1)", cond["tier2a_matched_L1_given_L1"]),
        ("Library-frontier math (L2)", cond["tier2_frontier_L2_given_L2"]),
    ]
    for prefix, blk in mapping:
        est_n = f"{round(blk['denom_est']):,}"
        num = str(blk["numerator"])
        lo, hi = blk["ci_95_conservative_pct"]
        rate_ci = f"{blk['rate_pct']:.2f}% ({lo:.1f}-{hi:.1f})"
        _check_row(errors, "tab:elig", rows, prefix, [est_n, num, rate_ci])

    if _find_row(rows, "Lean-amenable + operational") is not None:
        errors.append("tab:elig: operational L1+L3 row must be excluded (Option A scope cut)")
    return errors


def _summarize_non_operational_sandbox(panel: dict[str, Any]) -> dict[str, Any]:
    """Compute RQ4 build statistics across the 20 non-operational compact repositories."""
    recs = [
        r
        for r in panel["sandbox_builds"]["records"]
        if r.get("role_4way") != "operational_system_fv"
    ]
    ootb_pass = [r for r in recs if r.get("build_status") == "pass"]
    ootb_clean = [
        r
        for r in ootb_pass
        if not r.get("nonstandard_axioms_detected")
        and not r.get("sorry_ax_detected")
        and not r.get("of_reduce_bool_detected")
        and not r.get("native_decide_detected")
    ]
    ootb_nonstd = [r for r in ootb_pass if r not in ootb_clean]
    synth_pass = [
        r
        for r in recs
        if r.get("build_status") != "pass"
        and (r.get("synthetic_env_check") or {}).get("build_status") == "pass"
    ]
    synth_clean = [
        r
        for r in synth_pass
        if not (
            (r.get("synthetic_env_check") or {}).get("nonstandard_axioms_detected")
            or (r.get("synthetic_env_check") or {}).get("sorry_ax_detected")
            or (r.get("synthetic_env_check") or {}).get("native_decide_detected")
        )
    ]
    unresolved = [
        r
        for r in recs
        if r.get("build_status") != "pass"
        and (r.get("synthetic_env_check") or {}).get("build_status") != "pass"
    ]
    thms_ootb = sum(int(r.get("total_theorems_checked") or 0) for r in ootb_pass)
    thms_synth = sum(
        int((r.get("synthetic_env_check") or {}).get("total_theorems_checked") or 0)
        for r in synth_pass
    )
    walls = [float(r["wall_time_sec"]) for r in ootb_pass if r.get("wall_time_sec") is not None]
    pinned = [r for r in recs if r.get("lean_toolchain")]
    distinct_tc = sorted({r["lean_toolchain"] for r in pinned})
    n_total = len(recs)
    return {
        "total_attempted": n_total,
        "pass_out_of_box": len(ootb_pass),
        "pass_out_of_box_pct": round(100.0 * len(ootb_pass) / max(n_total, 1), 1),
        "pass_and_standard_axioms_only": len(ootb_clean),
        "pass_with_nonstandard_axioms": len(ootb_nonstd),
        "synthetic_env_clean_among_packaging_fails": len(synth_clean),
        "unresolved": len(unresolved),
        "total_theorems_checked_ootb": thms_ootb,
        "total_theorems_checked_incl_synthetic": thms_ootb + thms_synth,
        "median_pass_wall_time_sec": round(statistics.median(walls), 2) if walls else 0.0,
        "min_pass_wall_time_sec": round(min(walls), 2) if walls else 0.0,
        "pinned_repos_count": len(pinned),
        "distinct_pinned_toolchains_count": len(distinct_tc),
    }


def check_table_builds(tex: str, panel: dict[str, Any]) -> list[str]:
    """Verify Table 4 (`tab:builds`): clean-room container build outcomes for 20 non-operational compact repos."""
    errors: list[str] = []
    rows = split_tabular_rows(extract_table_by_label(tex, "tab:builds"))
    ov = _summarize_non_operational_sandbox(panel)

    _check_row(
        errors,
        "tab:builds",
        rows,
        "Built as distributed; standard axioms only",
        [str(ov["pass_and_standard_axioms_only"])],
    )
    _check_row(
        errors,
        "tab:builds",
        rows,
        "Built as distributed; nonstandard assumptions or placeholders",
        [str(ov["pass_with_nonstandard_axioms"])],
    )
    _check_row(
        errors,
        "tab:builds",
        rows,
        "Built after supplying missing project configuration; standard axioms only",
        [str(ov["synthetic_env_clean_among_packaging_fails"])],
    )
    _check_row(
        errors,
        "tab:builds",
        rows,
        "Could not build: stale import or missing local dependencies",
        [str(ov["unresolved"])],
    )
    _check_row(errors, "tab:builds", rows, "Total", [str(ov["total_attempted"])])
    return errors


def check_table_semantic(tex: str, panel: dict[str, Any]) -> list[str]:
    """Verify Table 5 (`tab:semantic`): Layer-A semantic review verdicts for 19 T2 eng repos."""
    errors: list[str] = []
    rows = split_tabular_rows(extract_table_by_label(tex, "tab:semantic"))
    c_eng_t2 = panel["layer_a_audits"]["summary"]["eng_algorithmic_proof_t2"]
    verdicts = c_eng_t2["overall_fidelity"]

    _check_row(errors, "tab:semantic", rows, "Highly faithful", [str(verdicts.get("high_faithful", 0))])
    _check_row(
        errors,
        "tab:semantic",
        rows,
        "Mostly faithful",
        [str(verdicts.get("mostly_faithful_with_disclosed_gaps", 0))],
    )
    _check_row(
        errors,
        "tab:semantic",
        rows,
        "Partial",
        [str(verdicts.get("partial_or_weakened_formalization", 0))],
    )
    _check_row(
        errors,
        "tab:semantic",
        rows,
        "Material undisclosed drift",
        [str(c_eng_t2["material_undisclosed_count"])],
    )
    return errors


def check_headline_prose(
    tex: str,
    panel: dict[str, Any],
    elig: dict[str, Any] | None,
    elig_e1: dict[str, Any] | None,
) -> list[str]:
    """Verify headline statistics, CIs, multipliers, and provenance counts in prose."""
    errors: list[str] = []
    gt = panel["grand_totals"]
    mult = panel["multipliers"]
    t0, t1, t2 = panel["slices"]
    rc = panel["recall_calibration"]
    sb = _summarize_non_operational_sandbox(panel)
    la = panel["layer_a_audits"]
    oa = panel["off_arxiv_probe"]
    mna = panel["math_na_probe"]
    t2_v1 = t2["confirmed_v1"]
    t1_v1 = t1["confirmed_v1"]
    t2_eng = panel["t2_distributions_by_role_v1"]["eng_algorithmic_proof"]
    t1_eng = t1["roles_v1"]["eng_algorithmic_proof"]

    def _must(token: str, desc: str) -> None:
        if token not in tex:
            errors.append(f"Prose missing {desc}: expected token {token!r}")

    # Corpus & screening
    _must(f"{gt['total_papers']:,}", "total 15-category preprints")
    _must(f"{gt['fulltext_screened']:,}", "full-text screened preprints")
    _must(f"{gt['fulltext_coverage_pct']:.2f}\\%", "full-text coverage percentage")
    _must(f"{gt['meta_lean_strong_total']} strong signals", "metadata-only strong signals")
    _must(f"{gt['stage2_lean_candidates_total']} candidates", "full-text candidate count")
    _must(f"{gt['confirmed_v1_total']} first-submission adopters", "confirmed v1 total")
    _must(f"{gt['complete_eess_3slice_unique_papers']:,} unique papers", "3-slice eess unique count")
    _must(f"{gt['eess_non_sy_3slice_unique_papers']:,} papers", "3-slice non-SY eess count")

    # math.NA probe
    _must(f"{mna['total_t2_papers']} papers", "math.NA total T2 papers")
    _must(f"{mna['net_new_vs_15cat']} new", "math.NA net-new count")

    # Recall calibration
    _must(f"{rc['gh_sample_size']} November papers", "GitHub recall sample size")
    _must(f"{rc['gh_unique_repos_checked']} repositories", "GitHub unique repos checked")
    _must(f"{rc['gh_accessible_papers']} papers had an accessible repository", "accessible recall papers")
    _must(f"{rc['confirmed_fn_95pct_upper_bound_pct']:.2f}\\%", "recall 95% upper bound")
    _must(f"{rc['confirmed_acc_fn_95pct_upper_bound_pct']:.2f}\\%", "accessible recall 95% upper bound")
    _must(f"{rc['non_gh_sample_size']} papers without GitHub links", "non-GitHub recall sample")

    # Longitudinal multipliers & Wilson CIs
    _must(f"{mult['pooled_v1_t2_over_t1']:.1f}-fold", "pooled T2/T1 multiplier")
    _must(f"{mult['eng_alg_v1_t2_over_t1']:.2f}-fold", "engineering algorithmic T2/T1 multiplier")
    t0_ub = t0["confirmed_v1"]["ci_95_pct"][1]
    t1_lo, t1_hi = t1_v1["ci_95_pct"]
    t2_lo, t2_hi = t2_v1["ci_95_pct"]
    _must(f"{t1_lo:.2f}--{t1_hi:.2f}\\%", "T1 Wilson CI")
    _must(f"{t2_lo:.2f}--{t2_hi:.2f}\\%", "T2 Wilson CI")
    _must(f"{t0_ub:.2f}\\%", "T0 one-sided 95% upper bound")

    # Beyond-Lean mentions percentages
    for s in (t0, t1, t2):
        _must(f"{s['beyond_lean_stage2']['pct']:.2f}\\%", f"{s['short_id']} other-FV mention rate")

    # Paradigms, AI disclosure, LoC, static tiers (T2 initial v1)
    p1_n = t2_v1["paradigms"]["P1_paper_first_posthoc"]
    p1_pct = 100.0 * p1_n / t2_v1["count"]
    ai_n = t2_v1["ai_assistance"]["explicitly_yes"]
    ai_pct = 100.0 * ai_n / t2_v1["count"]
    _must(f"{p1_n} of {t2_v1['count']} November papers ({p1_pct:.1f}\\%)", "T2 P1 post-hoc share")
    _must(f"{ai_n} of {t2_v1['count']}", "T2 AI disclosure in abstract")
    _must(f"{ai_pct:.1f}\\%", "T2 AI disclosure share")
    _must(f"{t1_v1['median_owned_loc']:,}", "T1 median paper-owned LoC")
    _must(f"{t2_v1['median_owned_loc']:,}", "T2 median paper-owned LoC")
    _must(f"{t1_eng['median_owned_loc']:,}", "T1 engineering median LoC")
    _must(f"{t2_eng['median_owned_loc']:,}", "T2 engineering median LoC")
    _must(f"{t2_v1['total_owned_loc'] / 1e6:.2f} million lines", "T2 total paper-owned LoC")
    _must(f"{t2_v1['tiers']['Tier3_Gold']} November papers as Gold", "T2 Gold count")

    # Sandbox builds (20 non-operational compact repositories)
    _must(f"{sb['pass_out_of_box_pct']:.1f}\\%", "sandbox OOTB pass rate")
    _must(f"{sb['total_theorems_checked_ootb']:,} theorems", "sandbox OOTB theorems checked")
    _must(f"{sb['total_theorems_checked_incl_synthetic']:,}", "sandbox incl-synthetic theorems")
    _must(f"{sb['median_pass_wall_time_sec']:.1f} seconds", "sandbox median build time")
    _must(f"{sb['min_pass_wall_time_sec']:.1f} seconds", "sandbox min build time")
    _must(f"{sb['distinct_pinned_toolchains_count']} different Lean versions", "distinct Lean toolchains")

    # Ensure removed Section 5.6 operational-FV exclusive citations do not reappear
    for op_cite in ("arxiv2605_16407", "arxiv2611_10810", "arxiv2611_19551"):
        if op_cite in tex:
            errors.append(f"Scope-cut violation: excluded operational-FV citation {op_cite!r} found in LaTeX")

    # Layer-A provenance & counts
    _must(f"{la['resolved_file_line_refs']} cited source ranges", "verified file:line refs")
    _must(f"{la['total_audited']} audited repositories", "total Layer-A audited repos")

    # Off-arXiv probe
    tr_n = oa["preprint_servers"]["techrxiv"]["total_records_2025_2026"]
    ex_n = oa["preprint_servers"]["engrxiv"]["total_records_2025_2026"]
    oa_math = oa["openalex"]["mathlib_all_fields"]
    oa_eng = oa["openalex"]["engineering_field_22"]
    _must(f"{tr_n:,} TechRxiv", "TechRxiv total records")
    _must(f"{ex_n:,} engrXiv", "engrXiv total records")
    _must(f"{oa_math['count_2025']} Mathlib-matching works in 2025", "OpenAlex 2025 Mathlib count")
    _must(f"{oa_math['count_2026']:,} in 2026", "OpenAlex 2026 Mathlib count")
    _must(f"{oa_math['count_2025_2026']:,}", "OpenAlex combined Mathlib count")
    _must(f"{oa_eng['mathlib_share_of_all_mathlib_pct']:.2f}\\%", "OpenAlex engineering share")

    # Human IRR (conditional on agreed_contributed n=16)
    irr_cond = {
        m["field"]: m
        for m in panel["human_validation"]["stage4_irr"]["human_vs_llm"]["annotator_1"]["metrics"]
        if m["scope"] == "agreed_contributed"
    }
    _must("30/30", "Stage-4 IRR inclusion agreement")
    _must(f"{100.0 * irr_cond['verification_tier']['exact_agreement']:.1f}\\%", "IRR tier exact agreement")
    _must(f"{100.0 * irr_cond['authoring_paradigm']['exact_agreement']:.1f}\\%", "IRR workflow exact agreement")
    _must(f"{100.0 * irr_cond['paper_domain_role']['exact_agreement']:.1f}\\%", "IRR initial role exact agreement")
    _must(f"{irr_cond['verification_tier']['cohens_kappa']:.3f}", "IRR tier kappa")
    _must(f"{irr_cond['authoring_paradigm']['cohens_kappa']:.3f}", "IRR workflow kappa")
    _must(f"{irr_cond['ai_agent_assisted']['cohens_kappa']:.3f}", "IRR AI disclosure kappa")
    _must(f"{irr_cond['paper_domain_role']['cohens_kappa']:.3f}", "IRR initial role kappa")

    # Eligibility E1 + E2 prose
    if elig_e1 is not None:
        e1_counts = elig_e1["overall"]["e1_counts"]
        _must(f"{e1_counts['E1_formal_thm_proof']:,}", "E1 formal theorem/proof count")
        _must(f"{e1_counts['E1_weak_or_unnumbered_math']:,}", "E1 weak math count")
        _must(f"{e1_counts['E1_no_formal_claims']:,}", "E1 no formal claims count")

    if elig is not None:
        sd = elig["sampling_design"]
        pt = elig["overall_t2_pooled"]["estimates"]
        pc = elig["per_category"]
        _must(f"{sd['total_category_draws']:,} draws", "Stage E2 total category draws")
        _must(f"{sd['unique_t2_papers_classified']:,} unique papers", "Stage E2 unique papers classified")
        _must(f"{pt['tier1_theorem_bearing']['pct']:.1f}\\%", "pooled Tier-1 theorem-bearing share")
        _must(
            f"{pt['tier1_theorem_bearing']['ci_95_pct'][0]:.1f}--{pt['tier1_theorem_bearing']['ci_95_pct'][1]:.1f}\\%",
            "pooled Tier-1 95% CI",
        )
        _must(f"{pt['L1_lean_amenable_math']['pct']:.1f}\\% in L1", "pooled L1 share")
        _must(f"{pt['L2_mathlib_blocked_math']['pct']:.1f}\\% in L2", "pooled L2 share")
        _must(f"{pt['L3_operational_spec_fv']['pct']:.1f}\\%", "pooled L3 share")
        _must(f"{pt['L4_heuristic_or_numerical_only']['pct']:.1f}\\%", "pooled L4 share")
        _must(f"{pt['L5_empirical_or_survey']['pct']:.1f}\\%", "pooled L5 share")
        _must(
            f"{pc['cs.DC']['conditional_adoption']['tier1_math_alg_given_thm']['rate_pct']:.1f}\\%",
            "cs.DC Tier-1 conditional adoption",
        )
        _must(
            f"{pc['physics.flu-dyn']['conditional_adoption']['tier1_math_alg_given_thm']['rate_pct']:.1f}\\%",
            "physics.flu-dyn Tier-1 conditional adoption",
        )
        _must(
            f"{pc['math.DS']['eligibility_estimates']['L2_mathlib_blocked_math']['pct']:.1f}\\%",
            "math.DS L2 frontier share",
        )

    return errors


def check_scholarly_register(tex: str) -> list[str]:
    """Ensure no raw internal JSON schema identifiers or repo paths leak into prose."""
    errors: list[str] = []
    cleaned = strip_tex_comments(tex)
    # Ignore URLs when scanning for internal path prefixes; unescape LaTeX underscores for schema tokens
    cleaned_no_urls = re.sub(r"\\url\{[^}]*\}|\\href\{[^}]*\}", "", cleaned)
    cleaned_unescaped = cleaned_no_urls.replace(r"\_", "_")

    for tok in FORBIDDEN_SCHEMA_TOKENS:
        if tok in cleaned_unescaped:
            errors.append(f"Scholarly-register violation: raw schema token {tok!r} found in LaTeX")

    for path_tok in FORBIDDEN_INTERNAL_PATHS:
        if path_tok in cleaned_no_urls:
            errors.append(f"Scholarly-register violation: internal path {path_tok!r} found in LaTeX")

    return errors


def run_all_checks(
    tex_path: Path = DEFAULT_TEX,
    panel_path: Path = DEFAULT_PANEL,
    elig_path: Path = DEFAULT_ELIG_T2,
    elig_e1_path: Path = DEFAULT_ELIG_E1,
) -> tuple[list[str], dict[str, Any]]:
    tex = strip_tex_comments(tex_path.read_text(encoding="utf-8"))
    panel = json.loads(panel_path.read_text(encoding="utf-8"))
    elig = json.loads(elig_path.read_text(encoding="utf-8")) if elig_path.is_file() else None
    elig_e1 = json.loads(elig_e1_path.read_text(encoding="utf-8")) if elig_e1_path.is_file() else None

    errors: list[str] = []
    errors.extend(check_table_time(tex, panel))
    errors.extend(check_table_fields(tex, panel))
    if elig is not None:
        errors.extend(check_table_eligibility(tex, elig))
    errors.extend(check_table_builds(tex, panel))
    errors.extend(check_table_semantic(tex, panel))
    errors.extend(check_headline_prose(tex, panel, elig, elig_e1))
    errors.extend(check_scholarly_register(tex))

    t2 = next(s for s in panel["slices"] if s["short_id"] == "T2")
    sb_non_op = _summarize_non_operational_sandbox(panel)
    stats = {
        "total_papers": panel["grand_totals"]["total_papers"],
        "t2_confirmed_v1": t2["confirmed_v1"]["count"],
        "t2_eng_alg_v1": t2["roles_v1"]["eng_algorithmic_proof"]["count"],
        "sandbox_repos": sb_non_op["total_attempted"],
        "layer_a_audited": panel["layer_a_audits"]["total_audited"],
        "tables_verified": 5 if elig is not None else 4,
    }
    return errors, stats


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Verify numeric consistency and scholarly register of papers/lean-adoption-2026/main.tex."
    )
    ap.add_argument("--tex", type=Path, default=DEFAULT_TEX)
    ap.add_argument("--panel", type=Path, default=DEFAULT_PANEL)
    ap.add_argument("--elig-t2", type=Path, default=DEFAULT_ELIG_T2)
    ap.add_argument("--elig-e1", type=Path, default=DEFAULT_ELIG_E1)
    args = ap.parse_args()

    errors, stats = run_all_checks(
        tex_path=args.tex,
        panel_path=args.panel,
        elig_path=args.elig_t2,
        elig_e1_path=args.elig_e1,
    )
    if errors:
        print(f"Paper numeric consistency gate FAILED ({len(errors)} issue(s)):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        sys.exit(1)

    print(
        "Paper numeric consistency gate PASSED: "
        f"{stats['tables_verified']} tables + headline prose verified against artifacts "
        f"({stats['total_papers']:,} preprints, {stats['t2_confirmed_v1']} T2 v1, "
        f"{stats['sandbox_repos']} sandbox repos, {stats['layer_a_audited']} Layer-A audits)."
    )


if __name__ == "__main__":
    main()
