# Open Next Steps (Archival & Follow-On Work)

**Last updated:** 2026-11-29  
**Pre-arXiv must-do checklist:** [`papers/lean-adoption-2026/PRE_ARXIV_TODO.md`](../papers/lean-adoption-2026/PRE_ARXIV_TODO.md)  
**Current shipped baseline:** [`papers/lean-adoption-2026/main.tex`](../papers/lean-adoption-2026/main.tex) (`14` pages; pre-arXiv Items 1–3 & 5–7 complete; Item 4 provisional Figure 1 F1-B and Item 7 Section 2 commit `e726c26` awaiting Bhaskar's review; Phase 3 Items 8–9 ready next) + canonical 15-category artifacts (`12,613` preprints, `82` confirmed Lean papers, `888`-draw / `861`-paper eligibility audit, `27` Layer-A audits, `23` compact Docker builds [`20` non-operational in manuscript], `30/30` Stage-4 IRR, `100` live-verified BibTeX entries). Rolling PDF published at [`papers-latest`](https://github.com/ANRGUSC/lean-engineering-study/releases/download/papers-latest/lean-adoption-2026.pdf).

All core data collection, eligibility modeling, dynamic verification, human co-review, and manuscript integration milestones for the November 2026 preprint are **complete** (historical logs archived in [`docs/archive/`](archive/README.md)). The remaining open items target archival journal/conference submission and 2027 follow-on waves:

1. **Archival Release & DOI Minting**
   - [ ] Mint a permanent Zenodo DOI / GitHub release tag for the replication package and replace `(archival DOI pending)` in [`papers/lean-adoption-2026/main.tex`](../papers/lean-adoption-2026/main.tex) and [`papers/shared/references.bib`](../papers/shared/references.bib) (`moeller2026replication`).
   - [x] Removed the stale legacy `arxiv-empirical.pdf` asset from the rolling `papers-latest` GitHub Release (2026-11-29; only `lean-adoption-2026.pdf` remains).

2. **Phase B2 Dual-Rater 4-Way Role IRR (`47 → 82` Papers)**
   - [ ] Refresh `artifacts/human_annotations/track1_4way_coding_blank.csv` to cover all `82` confirmed 15-category papers (or a stratified subset) and run independent dual-rater coding (`annotator_1` + `annotator_2`) on the revised 4-way taxonomy ([`docs/track1_4way_coding_rubric.md`](track1_4way_coding_rubric.md)).
   - [ ] Optionally run Checkpoint 4 blinded human IRR on a `n = 45` stratified subset of Stage E2 eligibility labels.

3. **Cross-Model & Higher-Reasoning-Tier Judge Calibration**
   - [ ] Re-run Stage-4 classifications across the confirmed + borderline cohort using a stronger / independent model family (e.g., Gemini 4 Neon and an open-weight LLM judge) and report inter-model agreement ($\kappa$/$\alpha$) against the primary Gemini 4 Hydrogen (High) runs.
   - [ ] Spot-check a stratified subset of Stage-5 Layer-A semantic audits across a second model family to bound single-model auditing risk.

4. **Venue Selection & Tailored Manuscript Fork (`papers/<venue>/`)**
   - [ ] Select the primary archival target from [`docs/publication_strategy.html`](publication_strategy.html) (e.g., *CACM* / *IEEE Software* vs. *EMSE* / *ACM TOSEM* vs. *ITP 2027* vs. *NeurIPS 2027 D&B*), fork a venue-specific `papers/<venue>/` variant sharing `papers/shared/`, and adapt the AI-use disclosure wording to the publisher's policy.
   - [ ] Optional courtesy outreach to authors of named critique papers (`2611.26272`, `2611.04876`, `2605.16407`, `2611.14586`, `2611.07395`, `2605.14610`, `2605.02856`) before archival publication.

5. **Extended Verification & 2027 Longitudinal Wave**
   - [ ] Scale clean-room Docker builds beyond compact (`<15k` LoC) repositories to medium/large projects and add `lake comparator` / alternative-kernel replay checks where applicable.
   - [ ] Add a `T3` (`2027-02`) longitudinal snapshot and consider a scoped ML-theory arm (`cs.LG` / `stat.ML`) plus conference-deadline confounder checks.
   - [ ] Execute the chartered Operational-FV spin-off study (`cs.AR`, `cs.DB`, `cs.OS`, `cs.SE`, `cs.PL`) per [`docs/operational_fv_spinoff_brief.md`](operational_fv_spinoff_brief.md).
