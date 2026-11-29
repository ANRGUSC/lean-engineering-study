# Pre-arXiv High-Priority Must-Do Plan (`papers/lean-adoption-2026`)

**Status:** Active pre-submission checklist for [`papers/lean-adoption-2026/main.tex`](main.tex) (*Lean Adoption in Engineering Research: A Longitudinal Empirical Study of arXiv Preprints and Formal Proof Artifacts*)  
**Submission owner:** Scott Moeller (posting to arXiv; Bhaskar's Nov quota reached)  
**Latest compiled PDF:** [`lean-adoption-2026.pdf` (`papers-latest` rolling release)](https://github.com/ANRGUSC/lean-engineering-study/releases/download/papers-latest/lean-adoption-2026.pdf) (`15` pages, `0` warnings; stale `arxiv-empirical.pdf` pruned 2026-11-29)  
**Checkpoint:** v1 arXiv-ready! Items 1–3, 5–8, and 10 CI/tarball verification done (`cLEANsheet` added to `main.tex`; all 10 named papers in §5.5 human-verified); Item 4/7 co-author confirmation and Item 9 Stage-4 IRR (`n = 48`) deferred to v2.  
**Last updated:** 2026-11-29

Items are ordered **small/fast first → largest/deepest last** so quick wins and scope cuts land before heavy re-runs and human review.

---

## Completed Baseline (Done Before This Checklist)

- [x] Publish companion repository at `https://github.com/ANRGUSC/lean-engineering-study` and replace `TBD` in `main.tex` and `papers/shared/references.bib` (`moeller2026replication`, archival DOI pending).
- [x] Migrate Bhaskar's revision into `papers/lean-adoption-2026/` and delete legacy `papers/arxiv-empirical/`.
- [x] Recreate `fig_trajectory.pdf` in [`src/generate_figures.py`](../../src/generate_figures.py) and switch from cropped `eligibility.pdf` to vector `fig_eligibility_adjusted_adoption.pdf`.
- [x] Explicitly cite **Astra 6.2** for editorial assistance in `Data, code and AI use`.
- [x] Switch code license from MIT to `BSD-3-Clause` ([`LICENSE`](../../LICENSE)) while keeping `CC-BY-4.0` for curated artifacts ([`artifacts/LICENSE`](../../artifacts/LICENSE)).
- [x] Update author affiliations (*Scott Moeller: Independent Researcher, Rhode Island, USA*; *Bhaskar Krishnamachari: Ming Hsieh Dept. of ECE, Viterbi School of Engineering, USC*).

---

## Phase 1 — Quick Verification & Scope Cuts (Small / Fast)

### 1. Live Bibliography & Claim-Support Audit *(DONE 2026-11-28)*
- [x] Run `uv run python scripts/audit_bib.py --live` against `export.arxiv.org` and confirm `0` metadata/author/title discrepancies across all cited entries in [`papers/shared/references.bib`](../../papers/shared/references.bib) (`90/90` entries, `88/88` arXiv eprints passed; `demoura2021lean4` DOI `10.1007/978-3-030-79876-5_37` verified live via Crossref API).
- [x] Manually verify that every one of the 18 external papers cited in [`main.tex`](main.tex) exists and actually supports the specific claim attached to it (all 18 verified against live abstracts + canonical Layer-A/sandbox/provenance records; added `howpublished = {arXiv:<id> [<class>]}` to all 88 arXiv `@misc` entries in `references.bib` so `unsrtnat` renders explicit arXiv IDs in the compiled PDF bibliography).

### 2. Formalize & Document Layer-A Fidelity Scoring Rubric *(DONE 2026-11-28)*
- [x] Audit [`workflows/audit_layer_a.py`](../../workflows/audit_layer_a.py) alongside all 27 Layer-A JSON records (`mode1`–`mode4` severities, disclosure flags, Mathlib anchoring, non-vacuity witnesses vs. `overall_fidelity`).
- [x] Establish and document the exact, reproducible two-layer rubric in [`docs/layer_a_fidelity_rubric.md`](../../docs/layer_a_fidelity_rubric.md), [`src/layer_a_rubric.py`](../../src/layer_a_rubric.py), and [`workflows/audit_layer_a.py`](../../workflows/audit_layer_a.py); reconciled 5 borderline T2 engineering verdicts (`7/8/4/0` holistic → `7/7/5/0` canonical, `0` material undisclosed drift under both) in [`artifacts/unified_15cat_panel.json`](../../artifacts/unified_15cat_panel.json) (preserving `overall_fidelity_holistic`) and [`artifacts/human_annotations/layer_a_human_verification.json`](../../artifacts/human_annotations/layer_a_human_verification.json), with unit tests in [`tests/test_layer_a_rubric.py`](../../tests/test_layer_a_rubric.py).
- [x] Update Section 3.4, Table 5, Abstract, and Section 5.5 of [`main.tex`](main.tex) with the concrete rubric, reconciled counts, and tightened wording.

### 3. Remove Operational Verification Analysis (Option A — Clean Scope Cut) *(DONE 2026-11-28)*
- [x] Keep the single `Operational system verification` count row (`0, 1, 4`) in **Table 1** (`tab:time`) so the 68-paper census total sums transparently (`26 + 35 + 4 + 3 = 68`), noting in Section 3.1 that operational system-verification cross-lists were categorized for accounting completeness and excluded from downstream build/semantic analysis (deferred to the follow-on spin-off study per [`docs/operational_fv_spinoff_brief.md`](../../docs/operational_fv_spinoff_brief.md)).
- [x] Remove **Section 5.6** (*What changes when Lean verifies a system?*) and drop its exclusive citations (`arxiv2605_16407`, `arxiv2611_10810`, `arxiv2611_19551`) from `main.tex`.
- [x] Drop the `Lean-amenable + operational (L1+L3)` row from **Table 3** (`tab:elig`).
- [x] Scope **RQ4 / Table 4** (`tab:builds`), Section 3.4, and the Abstract to the **20 non-operational compact repositories** (`15/20 = 75.0%` OOTB pass: `12` clean standard axioms, `3` nonstandard — `sorry`, water-wave numerical axioms, `native_decide`; `3` repaired config; `2` unresolved; `4,545`/`4,625` theorems; median `127.5s`, range `21.0s`–`26 min`; `16` pinned repos / `15` Lean versions; `9/10` Gold OOTB clean), and sync [`scripts/check_paper_numbers.py`](../../scripts/check_paper_numbers.py) and [`tests/test_check_paper_numbers.py`](../../tests/test_check_paper_numbers.py).

### 4. Resolve Figure 1 (`fig_trajectory.pdf`) Framing *(PROVISIONAL F1-B IMPLEMENTED — Awaiting Bhaskar's Final Confirmation)*
- [x] Redesigned `fig_trajectory.pdf` in [`src/generate_figures.py`](../../src/generate_figures.py) and updated its caption in [`main.tex`](main.tex) to **Option F1-B** (clean single-panel within-category adoption trajectories, zero error bars, plus dashed pooled 15-category reference line) so each curve divides strictly by its own category denominator.
- [ ] Awaiting Bhaskar's final sign-off on **Option F1-B** (current provisional default) vs. **Option F1-A** (two-panel: pooled stacked corpus + within-category trajectories).

---

## Phase 2 — Statistical Upgrade, Figure Split & Related Work (Medium)

### 5. Resample Stage E2 Eligibility at Uniform 60 Draws / Category *(DONE 2026-11-29)*
- [x] Re-run Stage E2 sampling at **uniform 60 draws/category** across all 15 categories using cached E1 full-text data (`data/eligibility_t2.db`, `0` re-scraping tokens) and `--skip-cached-model flash` (`888` draws / `861` unique T2 papers; `436` reused from cache, `425` net-new classified across 9 waves on `flash`).
- [x] Re-run `uv run python -m src.analyze_lean_eligibility` to regenerate [`artifacts/lean_eligibility_t2.json`](../../artifacts/lean_eligibility_t2.json) and [`reports/lean_eligibility_analysis.md`](../../reports/lean_eligibility_analysis.md) with tighter per-category and pooled 95% CIs (`L1+L2` share `35.1% [33.0–37.3%]`, Tier-1 adoption `61/1,862 = 3.28% [2.4–4.5%]`, `L1` `49/1,400 = 3.50% [2.4–5.0%]`, `L2` `12/462 = 2.60% [1.2–5.4%]`).
- [x] Update **Table 3** (`tab:elig`), Abstract, Section 3.3 & Section 5.2 prose, regenerated figures, [`docs/AS_BUILT.md`](../../docs/AS_BUILT.md), [`docs/NEXT_STEPS.md`](../../docs/NEXT_STEPS.md), and verify [`scripts/check_paper_numbers.py`](../../scripts/check_paper_numbers.py).

### 6. Redesign Eligibility Figure — Split into Two Full-Width Figures *(DONE 2026-11-29)*
- [x] Split `fig_eligibility_adjusted_adoption.pdf` in [`src/generate_figures.py`](../../src/generate_figures.py) into **two separate full-width, high-readability vector figures** (`fig_eligibility_composition.pdf` and `fig_conditional_adoption.pdf`, replacing the legacy combined generator; 9 vector PDFs total) with enlarged fonts, dynamic callout sync (`~411 L1 papers in SY + SP; 3 Lean`), and clean spacing:
  - **Figure 2 (`fig_eligibility_composition.pdf`):** Five-class T2 eligibility composition (`L1`–`L5`) across all 15 categories + pooled T2.
  - **Figure 3 (`fig_conditional_adoption.pdf`):** Raw whole-category `v1` adoption vs. Tier-1 theorem-bearing conditional adoption (propagated 95% CIs, highlighting the `eess.SY`/`eess.SP` community adoption gap vs. composition-driven zeros).
- [x] Updated [`main.tex`](main.tex) (including `hyperref` load-order fix for zero-warning compilation) and [`Makefile`](Makefile), visually inspected both standalone figures and compiled PDF Pages 8–9, and verified all CI gates pass (`0` warnings, `0` overfull/underfull hboxes).

### 7. Lightweight Targeted Related Work Sweep *(DONE 2026-11-29)*
- [x] Conducted a focused 2024–2026 live arXiv sweep confirming no prior longitudinal empirical census, eligibility-adjusted cross-field study, or joint clean-room build + semantic audit of Lean engineering preprints.
- [x] Fetched and audited full HTML5 texts of 10 key references (`mathlib2020`, `yang2024formal`, `weng2025autoformalization`, `toobysmith2024heplean`, `long2026cambench`, `zhang2026ai4slt`, `zhang2026beyond`, `ammanamanchi2026faults`, `venturim2026leantrail`, `che2026proofpatch`), added them to [`papers/shared/references.bib`](../../papers/shared/references.bib) (`100/100` entries / `98/98` arXiv eprints + `mathlib2020` Crossref DOI verified via `audit_bib.py --live`), and expanded Section 2 of [`main.tex`](main.tex) in a standalone co-author-reviewable commit (`e726c26`; `14`-page PDF, `0` warnings/overfull/underfull hboxes).

---

## Phase 3 — Human Verification Sign-Offs (Highest Human Effort — Scott)

### 8. Independent Human Verification of Remaining Named Critiques *(DONE 2026-11-29)*
- *Signed in [`artifacts/human_annotations/layer_a_human_verification.json`](../../artifacts/human_annotations/layer_a_human_verification.json) (`13` total: `7` named critiques + `6` clean spot-checks):* all 10 papers named in Section 5.5 of [`main.tex`](main.tex) are now human-verified.
- [x] Independently inspected manuscript theorems vs. pinned Lean lines for the remaining named papers in [`main.tex`](main.tex):
  - **`2611.15128`** (Chiesa et al., `leanEthereum/leanVM` @ `fdb3179` — replaced vague label in `main.tex` with concrete theorem-level observation: Theorem 4.10 faithfully proved; headline Theorem 1.1 & Section 6 lower bounds absent alongside disclosed §§5,7 exclusions)
  - **`2611.05243`** (Nan & Kroer, `CoffeeAndConvexity/AltOMD-Lean` @ `49ade84` — verified Theorem 3.7 & Corollary 4.2 constants verbatim)
- [x] Reconciled stale `$o(1/\ln t)$` wording for `Paper2Lean` (`2611.26272`, `Attouch_Adly` `thm_9.lean`) across public audit artifacts (`layer_a_audits.json`, `longitudinal_summary.json`, `phase2_layer_a_audit.md`) to match the human-verified manuscript wording.
- [x] Recorded new human sign-offs in [`artifacts/human_annotations/layer_a_human_verification.json`](../../artifacts/human_annotations/layer_a_human_verification.json) and synced [`artifacts/unified_15cat_panel.json`](../../artifacts/unified_15cat_panel.json) and Section 4 of [`main.tex`](main.tex).

### 9. Refresh Blinded Stage-4 Human IRR (`n = 48`, Scott vs. LLM)
- [ ] Generate a fresh blinded Stage-4 human IRR kit (`n = 48` stratified across the enlarged 15-category corpus) using the **revised 4-way role taxonomy** ([`docs/track1_4way_coding_rubric.md`](../../docs/track1_4way_coding_rubric.md)) and full evidence snippets (fixing the abbreviated-kit omissions from the initial `n = 30` run).
- [ ] Complete independent blinded human coding (Scott, ~2–3 hrs; second human rater deferred post-arXiv per [`docs/NEXT_STEPS.md`](../../docs/NEXT_STEPS.md)).
- [ ] Score agreement ($\kappa$, $\alpha$, exact agreement) via [`scripts/compute_irr.py`](../../scripts/compute_irr.py), update canonical artifacts and Section 4 of [`main.tex`](main.tex), and remove the caveat that the revised role taxonomy lacks independent validation.

---

## Phase 4 — Final Pre-arXiv Packaging & Submission

### 10. Final Verification, Archival Tag, & arXiv Upload
- [x] Verify all CI gates pass cleanly *(DONE 2026-11-29)*:
  - `uv run pytest -v` (`60/60` passed)
  - `uv run python scripts/audit_bib.py --live` (`100` entries, `0` issues)
  - `uv run python scripts/check_paper_numbers.py` (`PASSED`)
  - `uv run python scripts/export_blind_artifact.py` (`0` leaks)
  - `make -C papers/lean-adoption-2026` (`15` pages, `0` errors, `0` warnings, `0` overfull hboxes)
- [ ] *(Optional — v2)* Tag a GitHub release & mint a Zenodo archival DOI, replacing `(archival DOI pending)` in [`main.tex`](main.tex) and [`papers/shared/references.bib`](../../papers/shared/references.bib).
- [x] Package and standalone test-compile flat arXiv submission tarball (`dist/arxiv-lean-adoption-2026-v1.tar.gz`: `main.tex`, `main.bbl`, and the 3 vector figure PDFs; `0` warnings/errors on standalone `pdflatex`).
- [ ] Upload `dist/arxiv-lean-adoption-2026-v1.tar.gz` to arXiv (Scott).

---

## Explicitly Deferred Post-arXiv

- Venue-strength assessment and journal/conference selection (see [`docs/publication_strategy.html`](../../docs/publication_strategy.html)).
- Second independent human rater (`annotator_2`) and cross-model / open-weight LLM judge calibration (see [`docs/NEXT_STEPS.md`](../../docs/NEXT_STEPS.md)).
- Optional numeric directory prefixing (e.g., `00_`) for future `papers/` variants (keep `papers/lean-adoption-2026/` as-is).
