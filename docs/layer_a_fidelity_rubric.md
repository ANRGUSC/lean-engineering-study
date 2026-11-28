# Layer-A Semantic Fidelity Scoring Rubric (v1.0)

**Last updated:** 2026-11-28  
**Implementation:** [`src/layer_a_rubric.py`](../src/layer_a_rubric.py) · [`workflows/audit_layer_a.py`](../workflows/audit_layer_a.py) · [`scripts/build_unified_15cat_artifacts.py`](../scripts/build_unified_15cat_artifacts.py)

This document formalizes the reproducible decision rules mapping the four Layer-A failure-mode severities (`mode1`–`mode4`), per-theorem alignment verdicts, and headline-theorem scope status onto the four `overall_fidelity` ratings reported in Table 5 of [`papers/lean-adoption-2026/main.tex`](../papers/lean-adoption-2026/main.tex).

---

## 1. Motivation & Audit of Original Holistic Verdicts

In the initial Phase-2 LLM audit runs (`workflows/audit_layer_a.py`), `AUDIT_SCHEMA` collected structured severity ratings (`none`, `minor_disclosed`, `minor_undisclosed`, `moderate`, `severe`) for Modes #1–#4 alongside per-theorem `alignment_verdict`s, `has_non_vacuity_witnesses`, and `mathlib_anchoring_quality`, but `AUDIT_RUBRIC` did not prescribe an aggregation rule for `overall_fidelity`. Auditing all 27 frozen LLM JSON outputs revealed six borderline cross-paper inconsistencies:

1. **`2611.16781` (T2 eng):** Rated `high_faithful` despite `mode1 = minor_undisclosed` and `1/5` `undisclosed_hypothesis_strengthening` (same mode vector as `2611.04876`, rated `mostly_faithful_with_disclosed_gaps`).
2. **`2611.18220` (T2 eng):** Rated `high_faithful` despite `mode4 = minor_undisclosed` (unguarded boundary cases including `N = 0` in `Template.lean` and zero non-vacuity witnesses).
3. **`2611.11713` (T2 eng):** Rated `mostly_faithful_with_disclosed_gaps` despite `(minor_disclosed, minor_disclosed, none, none)`, `5/5` `faithful` theorems, `wit = True`, and an executive verdict opening *"High-fidelity formalization of all three headline theorems."*
4. **`2611.14475` (T2 eng):** Rated `mostly_faithful_with_disclosed_gaps` despite matching `2611.09615` (`high_faithful`) across every structured field (`(minor_disclosed, minor_disclosed, none, none)`, `wit = False`, `strong_mathlib`, `4/5` `faithful`, `1/5` `disclosed_narrower` for an omitted polynomial-time complexity proof).
5. **`2611.07395` (T2 eng):** Rated `mostly_faithful_with_disclosed_gaps` despite `mode2 = moderate` (two monolithic Julia/Arb axioms leave the ~12k-LoC analytic library uninstantiated on the $N=150$ certificate), whereas all four other T2 engineering repositories with `mode2 = moderate` were rated `partial_or_weakened_formalization`.
6. **`2605.09552` (T1 eng):** Rated `mostly_faithful_with_disclosed_gaps` despite sharing the exact six-field profile `(minor_undisclosed, moderate, none, none, wit=True, strong_mathlib)` with `2611.15128` (`partial_or_weakened_formalization`).

---

## 2. Two-Layer Reproducible Scoring Rubric (v1.0)

Verdicts are assigned strictly top-to-bottom by **deterministic severity ceilings** (Rules 1–3b) plus **one explicit qualitative scope criterion** (Rule 3c vs. Rule 4):

| Tier | Canonical Value | Exact Criteria | Rule ID(s) |
| :--- | :--- | :--- | :--- |
| **Material undisclosed drift** | `material_undisclosed_drift_or_risk` | Any mode rated `severe`; **or** `mode1 = moderate` paired with systemic undisclosed drift ($\ge 3$ modes at `moderate`, or $\ge 3$ compared theorems rated `undisclosed_hypothesis_strengthening` / `undisclosed_conclusion_weakening`) contradicting claimed faithfulness. | `R1a`, `R1b` |
| **Partial** | `partial_or_weakened_formalization` | Not Material drift, **and** at least one of `mode1`–`mode4` is rated `moderate` (substantial headline-to-certificate scope downgrade, custom-definition substitution, or moderate algebraic-surrogate weakening). | `R2` |
| **Mostly faithful** | `mostly_faithful_with_disclosed_gaps` | No `moderate`/`severe` modes, **and** at least one of: (a) any `minor_undisclosed` rating in `mode1`–`mode4`; (b) `mode3 = minor_disclosed` (disclosed custom-abstraction boundary such as abstracted eigenvalues or cost models); or (c) disclosed Mode-2 scope restrictions or unproved external premises affecting **headline theorems**. | `R3a`, `R3b`, `R3c` |
| **Highly faithful** | `high_faithful` | All four modes in `{none, minor_disclosed}`, `mode3 = none`, zero `minor_undisclosed` flags, **and** all headline theorems formalized unconditionally at full generality (disclosed omissions confined to peripheral remarks, secondary corollaries, or asymptotic runtime complexity). | `R4` |

### Note on the Single Judgment Boundary (`R3c` vs. `R4`)

Mode severities `(M1, M2, M3, M4)` alone cannot separate *Highly faithful* from *Mostly faithful* when all four modes are `none`/`minor_disclosed` and `M3 = none`, because both complete formalizations omitting only runtime complexity (`2611.09615`, `2611.14475`) and formalizations with substantive disclosed restrictions on headline theorems (`2611.10902`, `2611.12585`, `2611.05136`, `2611.08172`) share the vector `(minor_disclosed, minor_disclosed, none, none)`. The rubric isolates this single judgment boundary in boolean `headline_scope_restricted`:

- **`headline_scope_restricted = true` (`R3c` $\to$ *Mostly faithful*):** `2611.10902` (Theorem 4 proved only for $K = 2$, not general $K$), `2611.12585` (main theorem conditioned on external premise `P1` and unproved continuous-PDE equivalence `[7, Theorem 2.2]`), `2611.05136` (formalizes Theorem 9.9 only; headline lattice/PRF/ReLU reductions omitted), and `2611.08172` (Section 11 general-curve criterion and Corollary B Schur-cube fullness omitted).
- **`headline_scope_restricted = false` (`R4` $\to$ *Highly faithful*):** All headline theorems formalized unconditionally at full generality (`2611.05243`, `2611.09050`, `2611.09615`, `2611.11713`, `2611.11805`, `2611.13584`, `2611.13872`, `2611.14475`, `2611.18455`).

---

## 3. Complete 27-Repository Reconciliation Table

Raw LLM JSON files under `artifacts/slices/` remain unmodified for provenance; `scripts/build_unified_15cat_artifacts.py` applies `src/layer_a_rubric.py` when synthesizing `artifacts/unified_15cat_panel.json` and records both `overall_fidelity` (canonical rubric-reconciled) and `overall_fidelity_holistic` (raw LLM).

| arXiv ID | Slice | Role | `(M1, M2, M3, M4)` | Raw Holistic | Canonical Rubric | Rule | Reconciled? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| `2611.05243` | T2 | Eng. Alg. | `(none, m_disc, none, none)` | Highly faithful | Highly faithful | `R4` | — |
| `2611.09615` | T2 | Eng. Alg. | `(m_disc, m_disc, none, none)` | Highly faithful | Highly faithful | `R4` | — |
| `2611.11713` | T2 | Eng. Alg. | `(m_disc, m_disc, none, none)` | Mostly faithful | **Highly faithful** | `R4` | **Yes** |
| `2611.11805` | T2 | Eng. Alg. | `(m_disc, m_disc, none, none)` | Highly faithful | Highly faithful | `R4` | — |
| `2611.13584` | T2 | Eng. Alg. | `(m_disc, none, none, none)` | Highly faithful | Highly faithful | `R4` | — |
| `2611.14475` | T2 | Eng. Alg. | `(m_disc, m_disc, none, none)` | Mostly faithful | **Highly faithful** | `R4` | **Yes** |
| `2611.18455` | T2 | Eng. Alg. | `(m_disc, m_disc, none, none)` | Highly faithful | Highly faithful | `R4` | — |
| `2611.04876` | T2 | Eng. Alg. | `(m_undisc, m_disc, none, none)` | Mostly faithful | Mostly faithful | `R3a` | — |
| `2611.10902` | T2 | Eng. Alg. | `(m_disc, m_disc, none, none)` | Mostly faithful | Mostly faithful | `R3c` | — |
| `2611.12585` | T2 | Eng. Alg. | `(m_disc, m_disc, none, none)` | Mostly faithful | Mostly faithful | `R3c` | — |
| `2611.12680` | T2 | Eng. Alg. | `(m_undisc, m_disc, m_disc, none)` | Mostly faithful | Mostly faithful | `R3a` | — |
| `2611.14756` | T2 | Eng. Alg. | `(m_disc, m_disc, m_disc, none)` | Mostly faithful | Mostly faithful | `R3b` | — |
| `2611.16781` | T2 | Eng. Alg. | `(m_undisc, m_disc, none, none)` | Highly faithful | **Mostly faithful** | `R3a` | **Yes** |
| `2611.18220` | T2 | Eng. Alg. | `(m_disc, m_disc, none, m_undisc)` | Highly faithful | **Mostly faithful** | `R3a` | **Yes** |
| `2611.07395` | T2 | Eng. Alg. | `(m_disc, mod, m_disc, m_disc)` | Mostly faithful | **Partial** | `R2` | **Yes** |
| `2611.14586` | T2 | Eng. Alg. | `(mod, mod, m_undisc, m_undisc)` | Partial | Partial | `R2` | — |
| `2611.15128` | T2 | Eng. Alg. | `(m_undisc, mod, none, none)` | Partial | Partial | `R2` | — |
| `2611.23762` | T2 | Eng. Alg. | `(m_disc, mod, none, none)` | Partial | Partial | `R2` | — |
| `2611.26140` | T2 | Eng. Alg. | `(m_disc, mod, none, none)` | Partial | Partial | `R2` | — |
| `2605.02856` | T1 | Eng. Alg. | `(m_undisc, mod, mod, m_undisc)` | Partial | Partial | `R2` | — |
| `2605.09552` | T1 | Eng. Alg. | `(m_undisc, mod, none, none)` | Mostly faithful | **Partial** | `R2` | **Yes** |
| `2605.14610` | T1 | Eng. Alg. | `(m_undisc, m_disc, mod, m_undisc)` | Partial | Partial | `R2` | — |
| `2611.13872` | T2 | Meta-Sys. | `(m_disc, m_disc, none, m_disc)` | Highly faithful | Highly faithful | `R4` | — |
| `2611.26272` | T2 | Meta-Sys. | `(mod, mod, m_undisc, mod)` | Material drift | Material drift | `R1b` | — |
| `2611.09050` | T2 | Math/TCS | `(none, none, none, none)` | Highly faithful | Highly faithful | `R4` | — |
| `2611.05136` | T2 | Math/TCS | `(m_disc, m_disc, none, none)` | Mostly faithful | Mostly faithful | `R3c` | — |
| `2611.08172` | T2 | Math/TCS | `(m_disc, m_disc, none, none)` | Mostly faithful | Mostly faithful | `R3c` | — |

*Abbreviations:* `m_disc` = `minor_disclosed`; `m_undisc` = `minor_undisclosed`; `mod` = `moderate`.

### Summary Count Comparison

| Cohort | Scoring | Highly faithful | Mostly faithful | Partial | Material drift |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **T2 Engineering (`n = 19`)** | Raw holistic LLM | 7 | 8 | 4 | 0 |
| **T2 Engineering (`n = 19`)** | **Canonical rubric (v1.0)** | **7** | **7** | **5** | **0** |
| **All Engineering (`n = 22`)** | Raw holistic LLM | 7 | 9 | 6 | 0 |
| **All Engineering (`n = 22`)** | **Canonical rubric (v1.0)** | **7** | **7** | **8** | **0** |
| **All Audited (`n = 27`)** | Raw holistic LLM | 9 | 11 | 6 | 1 |
| **All Audited (`n = 27`)** | **Canonical rubric (v1.0)** | **9** | **9** | **8** | **1** |
