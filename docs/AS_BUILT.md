# As-Built System Architecture & Reproduction Guide

**Last updated:** 2026-11-29  
**Active manuscript:** [`papers/lean-adoption-2026/main.tex`](../papers/lean-adoption-2026/main.tex) (*Lean Adoption in Engineering Research: A Longitudinal Empirical Study of arXiv Preprints and Formal Proof Artifacts*)  
**Licenses:** `BSD-3-Clause` for code ([`LICENSE`](../LICENSE)) · `CC-BY-4.0` for curated artifacts & annotations ([`artifacts/LICENSE`](../artifacts/LICENSE))

This document describes the **shipped, as-built** empirical pipeline, canonical artifacts, experimental parameters, and verification gates for `lean-engineering-study`.

---

## 1. End-to-End Data Flow

```text
arXiv OAI-PMH (arXivRaw, unbounded until; filtered on v1 date)
  │   15 whole categories (100% of eess.*) × 3 matched 19-day windows (T0, T1, T2)
  │   Total: 12,613 unique preprints
  ▼
Stage 1–3: Deterministic Zero-Token Python Pipeline (`src/`)
  ├── ingest_arxiv.py          → local SQLite (`data/`, gitignored)
  ├── fetch_and_screen.py      → 12,564/12,613 (99.61%) HTML5/PDF full-text screen → 117 Lean candidates
  ├── profile_artifacts.py     → strictly static GitHub/GitLab/Zenodo/arXiv-ancillary Lean profiler
  ├── calibrate_recall.py      → 250 GitHub-linked (410 repos) + 125 non-GitHub T2 negatives (0/250 missed; 95% UB 1.19%)
  └── screen_math_structure.py → Stage E1 full-T2 math-structure census (5,293/5,303 = 99.81%) + Neyman E2 sampling
  │
  ▼
Stage 4, 5 & E2: Read-Only Parallel LLM Workflows (`workflows/`)
  ├── classify_candidates.py        → 75 initial-v1 + 7 retroactive = 82 confirmed Lean preprints (Gemini 4 Hydrogen, High)
  ├── classify_lean_eligibility.py  → Stage E2 3-stratum Neyman SRS (n = 861 unique T2 papers; Gemini 4 Hydrogen, High)
  └── audit_layer_a.py              → 27 Layer-A semantic audits (22 Eng. Alg. + 2 Meta-Sys. + 3 Math/TCS; Gemini 4 Hydrogen, Extra High)
  │
  ▼
Dynamic Verification & External Triangulation (`sandbox/`, `scripts/`)
  ├── sandbox/run_sandbox_audit.py  → 23/23 standalone compact (<15k LoC) offline Docker builds + `Lean.collectAxioms`
  ├── scripts/probe_off_arxiv.py    → TechRxiv (7,849), engrXiv (2,662), OpenAlex (3,867 Mathlib / 55 Eng.)
  ├── scripts/pin_phase2_provenance.py → 274/274 pinned commit SHAs & verified `file:line` references
  └── scripts/compute_irr.py        → blinded Stage-4 human IRR (n = 30; 30/30 inclusion, κ = 1.000) + 11 guided Stage-5 co-reviews
  │
  ▼
Canonical Git-Tracked Artifacts (`artifacts/`, <2 MB, CC-BY-4.0)
  ├── artifacts/unified_15cat_panel.json          ← synthesized by `scripts/build_unified_15cat_artifacts.py`
  ├── artifacts/lean_eligibility_t2.json          ← produced by `src/analyze_lean_eligibility.py`
  ├── artifacts/lean_eligibility_e1_t2_summary.json
  └── artifacts/{slices,sandbox_builds,human_annotations,...}/
  │
  ▼
Figures, Manuscript & CI Gates (Zero SQLite Dependency, Zero PDFs in Git)
  ├── src/generate_figures.py       → 9 vector PDFs in `papers/shared/figures/` (gitignored)
  ├── papers/lean-adoption-2026/    → compiled via `make -C papers/lean-adoption-2026` & `.github/workflows/build-papers.yml`
  └── .github/workflows/ci.yml      → `pytest` (60 tests) + `audit_bib.py` + `check_paper_numbers.py` + `export_blind_artifact.py`
```

---

## 2. Frozen Study Scope & Methodology Specs

- **15 Whole arXiv Categories (100% of `eess.*`):** `math.OC`, `cs.DC`, `cs.IT`, `cs.CR`, `eess.SY`, `eess.SP`, `cs.NI`, `cs.RO`, `cs.GT`, `math.DS`, `physics.flu-dyn`, `cs.PF`, `eess.IV`, `eess.AS`, `cs.CE`. Cross-listed papers are retained and deduplicated in pooled totals.
- **Matched 19-Day First-Submission (`v1`) Windows:**
  - `T0`: Nov 1–19, 2025 (`3,164` unique preprints; `0` `v1` / `2` incl. revisions)
  - `T1`: May 1–19, 2026 (`4,146` unique preprints; `7` `v1` / `11` incl. revisions)
  - `T2`: Nov 1–19, 2026 (`5,303` unique preprints; `68` `v1` / `69` incl. revisions)
- **Failure-Mode & Authoring Taxonomy:** [`docs/proof-methods.md`](proof-methods.md) (12 failure modes across Layers A/B/C; paradigms `P0`–`P4`; static verification tiers Gold/Silver/Bronze).
- **Layer-A Fidelity Scoring Rubric:** [`docs/layer_a_fidelity_rubric.md`](layer_a_fidelity_rubric.md) & [`src/layer_a_rubric.py`](../src/layer_a_rubric.py) (reproducible two-layer mapping from Modes #1–#4 severities and headline scope to canonical `overall_fidelity`, preserving raw holistic LLM verdicts for provenance).
- **4-Way Domain-Role Rubric:** [`docs/track1_4way_coding_rubric.md`](track1_4way_coding_rubric.md) (sequential Gate 1 → Gate 4 assignment: Autoformalization pipelines → Operational system FV → Engineering algorithmic proofs → Pure math / TCS cross-lists).
- **Eligibility Denominators (`L1`–`L5`):** [`docs/lean_eligibility_plan.md`](lean_eligibility_plan.md) & [`reports/lean_eligibility_analysis.md`](../reports/lean_eligibility_analysis.md).
- **Operational-FV Scope Boundary:** [`docs/operational_fv_spinoff_brief.md`](operational_fv_spinoff_brief.md) (`cs.AR`, `cs.DB`, `cs.OS`, `cs.SE`, `cs.PL` intentionally deferred to a dedicated spin-off study; `papers/lean-adoption-2026/main.tex` retains operational cross-lists in Table 1 census counts and excludes them from Table 3/4/RQ4—reporting the `20` non-operational compact builds—while the replication archive retains all `23` compact builds and the `8`-paper boundary audit in [`reports/track3_operational_fv_pilot.md`](../reports/track3_operational_fv_pilot.md)).

---

## 3. Reproducibility Parameters

- **OAI-PMH Harvesting:** `https://oaipmh.arxiv.org/oai` (`metadataPrefix=arXivRaw`) with unbounded `until` for historical slices, filtering strictly on `v1` submission timestamps (preventing 31–36% revision-datestamp omission).
- **Deterministic Sampling Seeds:**
  - Stage-2 recall calibration: `20261122` (200 GitHub + 100 non-GitHub initial-8) and `20261125` (+50 GitHub + 25 non-GitHub for the remaining 7 categories; total `250` GitHub / `125` non-GitHub).
  - Blinded Stage-4 human IRR (`n = 30`): `20261123`.
  - Stage E2 eligibility estimation: `20261125` (45-paper random pilot) and seed prefix `e2_20261126` (per-category 3-stratum Neyman SRS: up to 60 draws/category, floors `no-formal ≤ 4`, `formal ≥ 10`, `weak ≥ 6`; 888 draws / `861` unique T2 papers; 8,000 Beta-Binomial MC draws/category; 2,000 stratified bootstrap replicates for pooled Hájek CIs).
- **Clean-Room Docker Isolation (`sandbox/`):** Ephemeral `docker run --rm` with `--network=none`, `--user 65534:65534`, `--cap-drop=ALL`, `--security-opt=no-new-privileges:true`, `--cpus=4`, `--memory=10g`, `--pids-limit=512`, read-only source/cache mounts, `1,800s` build timeout, `900s` axiom-collection timeout, and `core.hooksPath=/dev/null` during host clones.
- **Paper-Owned LoC Harmonization (`scripts/build_unified_15cat_artifacts.py`):** Excludes multi-paper sibling subpackages (`PolynomialRealizationsProgram`, `leanVM`), vendored third-party trees (`vendor/`, `Vendor/`, `OAI/`, `RellichKondrachov/`, `PrimeNumberTheoremAnd/`), `25.7M` lines of exploration scratch logs (`research/` in `2611.06896`), and `6.8k` unproved `OpenProblem/` stubs (`2511.13056`).
- **Off-arXiv Bibliometric Endpoints (`scripts/probe_off_arxiv.py`):** TechRxiv (Crossref prefix `10.36227`), engrXiv (Crossref prefix `10.31224`), and OpenAlex Engineering (`fields/22`) over `2025-01-01`–`2026-11-25` with manual adjudication of raw hits.

---

## 4. Common Reproduction Commands

### A. Zero-DB Artifact Verification, Figures, and Paper Build (Works in Any Fresh Clone)
```bash
uv sync --dev

# Run unit tests (60 tests) and CI integrity gates
uv run pytest -v
uv run python scripts/audit_bib.py          # add --live to query export.arxiv.org
uv run python scripts/check_paper_numbers.py

# Regenerate all 9 vector PDF figures from git-tracked artifacts/
uv run python -m src.generate_figures

# Compile papers/lean-adoption-2026/main.pdf (auto-regenerates figures if needed)
make -C papers/lean-adoption-2026

# Export & verify anonymized double-blind review archive (0 author/institution leaks)
uv run python scripts/export_blind_artifact.py
```

### B. Full Pipeline Reproduction (Requires Network, `gh`, Docker, and LLM Workflow Runner)
```bash
# 1. Stage 1–3: OAI-PMH ingest, full-text pre-screen, static profiling, recall calibration
uv run python -m src.ingest_arxiv --source oai --since 2026-11-01 --until 2026-11-19
uv run python -m src.fetch_and_screen --workers 6 --min-interval 0.25
uv run python -m src.profile_artifacts
uv run python -m src.calibrate_recall --gh-sample 200 --non-gh-sample 100

# 2. Stage E1/E2 eligibility census & post-stratified analysis
uv run python -m src.screen_math_structure
# Run workflows/classify_lean_eligibility.py, then:
uv run python -m src.analyze_lean_eligibility

# 3. Stage 4/5 classification & Layer-A semantic audits
uv run python -m src.export_workflow_inputs --unclassified-only --lean-only --out data/workflow_inputs.json
# Run workflows/classify_candidates.py and workflows/audit_layer_a.py, then import reports:
uv run python -m src.report_phase1 --outputs data/workflow_outputs.json
uv run python -m src.report_phase2 --outputs data/phase2_outputs.json

# 4. Clean-room Docker kernel verification on all 23 compact (<15k LoC) repos
docker build -t lean-survey-sandbox:v1 sandbox/
uv run python sandbox/run_sandbox_audit.py                     # initial-8 compact (n=14)
uv run python sandbox/run_sandbox_audit.py --cohort plus7      # +7 eng compact (n=3)
uv run python sandbox/run_sandbox_audit.py --cohort plus7_math # +7 math/TCS compact (n=6)

# 5. Off-arXiv probe, provenance pinning, IRR scoring, and canonical artifact synthesis
uv run python scripts/probe_off_arxiv.py
uv run python scripts/pin_phase2_provenance.py
uv run python scripts/compute_irr.py
uv run python scripts/build_unified_15cat_artifacts.py
```

---

## 5. CI Workflows (`.github/workflows/`)

- **[`ci.yml`](../.github/workflows/ci.yml):** Runs on every push/PR — `uv sync --frozen --dev`, `pytest -v`, `scripts/audit_bib.py`, `scripts/check_paper_numbers.py`, zero-tracked-PDF check (`git ls-files '*.pdf'`), and `scripts/export_blind_artifact.py`.
- **[`build-papers.yml`](../.github/workflows/build-papers.yml):** Regenerates all 9 vector PDF figures from `artifacts/`, compiles every `papers/*/main.tex` variant (excluding `papers/shared/`), uploads build artifacts (90-day retention), and publishes `lean-adoption-2026.pdf` durably to the rolling [`papers-latest`](https://github.com/ANRGUSC/lean-engineering-study/releases/download/papers-latest/lean-adoption-2026.pdf) GitHub pre-release on pushes to `main`.
