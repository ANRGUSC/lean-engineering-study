# Stage E2 Analysis: Lean 4 Eligibility & Denominator-Adjusted Adoption (T2, 2026-11)

- **Generated:** `2026-11-29T02:47:22+00:00`
- **Model:** `Gemini 4 Hydrogen (High) [gemini-4-hydrogen-tiered-high]` (`flash`, batched 5 papers/prompt, strictly blinded to `is_confirmed_lean`)
- **Sampling design:** `independent_per_category_3stratum_neyman_srs` (`60` draws/cat = `888` draws → **`861` unique T2 papers**: `425` net-new + `436` cached Pilot E0 `flash` hits)
- **T2 census frame:** `N = 5,303` (`5,293` full-text extracted in Stage E1 = `99.81%`)

## 1. Pooled T2 Denominators & Denominator-Adjusted Adoption (`N = 5,303`)

| Denominator Tier | Definition | Est. Share of T2 (95% CI) | Est. Papers (95% CI) | Matched T2 `v1` Lean | Conditional Rate (95% CI) |
|---|---|---:|---:|---:|---:|
| **Tier 0 (`N`)** | All T2 preprints | `100.0%` | `5,303` | `68` (all) | **`1.28%`** |
| **Tier 1 (`L1 ∪ L2`)** | Theorem-Bearing Math | `35.1%` [33.0%, 37.3%] | `1862` `[1750, 1980]` | `61` (Math+Alg) | **`3.28%`** [2.4%, 4.5%] |
| **Tier 2a (`L1`, Matched)** | Lean-Amenable Math | `26.4%` [24.1%, 28.8%] | `1400` `[1276, 1526]` | `49` (`L1` Math+Alg) | **`3.50%`** [2.4%, 5.0%] |
| **Tier 2-Frontier (`L2`, Matched)** | Mathlib-Blocked / Frontier | `8.7%` [7.2%, 10.4%] | `462` `[382, 551]` | `12` (`L2` Math+Alg) | **`2.60%`** [1.2%, 5.4%] |
| **Tier 2b (`L1 ∪ L3`, Matched)** | Broad Lean-Applicable | `28.9%` [26.3%, 31.5%] | `1533` `[1394, 1673]` | `53` (`L1∪L3` Non-Meta) | **`3.46%`** [2.4%, 4.9%] |

Pooled 5-class composition (`N = 5,303`): `L1` = **26.4%**, `L2` (Mathlib-blocked) = **8.7%**, `L3` (Op-FV) = **2.5%**, `L4` (Heuristic/Num) = **12.5%**, `L5` (Empirical/Survey) = **49.8%**. *(Note: Matched `L1` and `L2` numerators use each confirmed T2 `v1` adopter's strictly blinded Pilot E0 `flash` class, preventing `L2` frontier adopters in `math.DS`/`math.OC` from inflating `L1` denominators.)*

## 2. Per-Category Nested Denominators & Strictly Matched Conditional Adoption (All 15 Categories)

| Category | `N` | `L1`% | `L2`% | `L3`% | Tier 1 (`L1∪L2`) | Tier 2a (`L1`) | Raw `v1` | **Tier 1 (`Math+Alg \| L1∪L2`)** | **Tier 2a Matched (`L1 \| L1`)** | **Tier 2b Matched (`L1∪L3`)** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `math.OC` | 724 | 56.5% | 24.2% | 0.0% | 584 (80.7%) | 409 (56.5%) | 2.62% (19) | **2.7%** (16) [1.6%, 4.3%] | **2.9%** (12) [1.6%, 5.1%] | **2.9%** (12) [1.6%, 5.1%] |
| `cs.DC` | 335 | 16.9% | 0.0% | 17.5% | 57 (16.9%) | 57 (16.9%) | 1.79% (6) | **8.8%** (5) [2.5%, 16.2%] | **8.8%** (5) [2.3%, 17.0%] | **5.2%** (6) [1.9%, 11.8%] |
| `cs.IT` | 338 | 68.7% | 4.9% | 0.0% | 249 (73.7%) | 232 (68.7%) | 1.78% (6) | **2.4%** (6) [1.0%, 4.8%] | **2.6%** (6) [1.1%, 5.2%] | **2.6%** (6) [1.1%, 5.2%] |
| `cs.CR` | 629 | 20.2% | 0.0% | 20.7% | 127 (20.2%) | 127 (20.2%) | 1.11% (7) | **3.1%** (4) [0.8%, 6.8%] | **3.1%** (4) [0.8%, 6.8%] | **2.7%** (7) [1.1%, 5.7%] |
| `eess.SY` | 738 | 39.6% | 4.3% | 0.0% | 324 (43.9%) | 292 (39.6%) | 0.41% (3) | **0.9%** (3) [0.2%, 2.4%] | **1.0%** (3) [0.3%, 2.7%] | **1.0%** (3) [0.3%, 2.6%] |
| `eess.SP` | 462 | 25.8% | 2.4% | 0.0% | 130 (28.1%) | 119 (25.8%) | 0.00% (0) | **0.0%** (0) [0.0%, 2.7%] | **0.0%** (0) [0.0%, 2.9%] | **0.0%** (0) [0.0%, 2.9%] |
| `cs.NI` | 196 | 15.5% | 0.0% | 2.1% | 30 (15.5%) | 30 (15.5%) | 0.00% (0) | **0.0%** (0) [0.0%, 9.5%] | **0.0%** (0) [0.0%, 9.5%] | **0.0%** (0) [0.0%, 8.6%] |
| `cs.RO` | 1159 | 5.6% | 0.0% | 0.0% | 65 (5.6%) | 65 (5.6%) | 0.00% (0) | **0.0%** (0) [0.0%, 3.9%] | **0.0%** (0) [0.0%, 3.9%] | **0.0%** (0) [0.0%, 3.9%] |
| `cs.GT` | 166 | 91.2% | 1.8% | 0.7% | 154 (93.0%) | 151 (91.2%) | 9.04% (15) | **9.7%** (15) [5.9%, 15.3%] | **9.9%** (15) [5.9%, 15.4%] | **9.8%** (15) [5.9%, 15.3%] |
| `math.DS` | 360 | 37.2% | 55.8% | 0.0% | 335 (92.9%) | 134 (37.2%) | 3.89% (14) | **4.2%** (14) [2.5%, 6.8%] | **4.5%** (6) [1.8%, 9.8%] | **4.5%** (6) [1.8%, 9.7%] |
| `physics.flu-dyn` | 278 | 0.9% | 7.5% | 0.0% | 23 (8.4%) | 3 (0.9%) | 0.72% (2) | **8.6%** (2) [1.6%, 22.2%] | **76.9%**† (2) [4.7%, 98.0%] | **76.9%**† (2) [4.8%, 98.2%] |
| `cs.PF` | 94 | 13.8% | 1.1% | 1.1% | 14 (14.9%) | 13 (13.8%) | 0.00% (0) | **0.0%** (0) [0.0%, 18.0%] | **0.0%** (0) [0.0%, 19.0%] | **0.0%** (0) [0.0%, 18.1%] |
| `eess.IV` | 175 | 4.6% | 0.0% | 0.0% | 8 (4.6%) | 8 (4.6%) | 0.00% (0) | **0.0%** (0) [0.0%, 22.3%] | **0.0%**† (0) [0.0%, 22.3%] | **0.0%**† (0) [0.0%, 22.3%] |
| `eess.AS` | 134 | 1.5% | 0.0% | 0.0% | 2 (1.5%) | 2 (1.5%) | 0.00% (0) | **0.0%** (0) [0.0%, 40.7%] | **0.0%**† (0) [0.0%, 40.1%] | **0.0%**† (0) [0.0%, 40.4%] |
| `cs.CE` | 146 | 10.3% | 4.5% | 0.0% | 22 (14.9%) | 15 (10.3%) | 0.00% (0) | **0.0%** (0) [0.0%, 13.3%] | **0.0%** (0) [0.0%, 17.3%] | **0.0%** (0) [0.0%, 17.1%] |

*† Small-denominator flag (`N_hat < 10` papers): prefer Tier 1 (`L1 ∪ L2`) for stable rate comparisons.*

## 3. Stage E1 Deterministic Bucket vs. Stage E2 LLM Class (`n = 439` Unique T2 Papers)

| E1 Bucket | `L1` | `L2` | `L3` | `L4` | `L5` | Total |
|---|---:|---:|---:|---:|---:|---:|
| `E1_formal_thm_proof` | 274 | 63 | 11 | 13 | 18 | 379 |
| `E1_weak_or_unnumbered_math` | 9 | 4 | 8 | 122 | 279 | 422 |
| `E1_no_formal_claims` | 1 | 0 | 2 | 5 | 52 | 60 |

## 4. Mathlib-Blocked (`L2`) Barrier Breakdown (Across Sampled `L2` Papers)

- `pde_sobolev_continuum`: **20**
- `other`: **17**
- `stochastic_sde_ito`: **14**
- `measure_prob_asymptotics`: **10**
- `operator_spectral_infinite_dim`: **6**
