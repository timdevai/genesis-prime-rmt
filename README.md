# Goldilocks Prime Frames, grh-compact Audit & Self-Financing QMC Tools

Reproducible experiments, verified JSON artifacts, explainer figures, and `28` zero-`sorry` Lean `v4.35.0` theorems accompanying our cross-field study of prime-indexed Legendre-symbol Gram matrices and `grh-compact` formal verification.

![Audit Scorecard](figures/post1_verified_stack_scorecard.png)

---

## Key Verified Findings

1. **Local Kernel Verification of `lsernau/grh-lean` (`grh-compact`, commit `72fead1`)**
   - Independently built all `9,841` Lean `v4.35.0` jobs (`lake build Main`, `exit 0`).
   - `scripts/PrintAxioms.lean` depends strictly on `[propext, Classical.choice, Quot.sound]` (`0` `sorry`s, `0` custom axioms).
   - Verified `(_root_.RiemannHypothesis : Prop) = _root_.RiemannZetaZerosOnLine := rfl` against Mathlib `riemannZeta` and `@DirichletCharacter.LFunction`.
   - Separate announcement tarball `statements_only.tar.gz` (`41` `.lean` files) contains unproved theorem statements (`1` `sorry` per file); see [lean/MasonStothers.lean](lean/MasonStothers.lean) for our own complete `0`-`sorry` Polynomial `abc` proof.

2. **The Goldilocks Prime Frame Window (`CONJ-002`: `sqrt(X) << q << X`)**
   - Evaluating normalized quadratic-character frames `M_{ij} = (p_j | q_i) / ||row_i||_2` over primes `p_j <= X` against i.i.d. Rademacher coin flips produces three regimes:
     - **`q < sqrt(X)`:** Off-diagonal RMS is low (`0.848 / sqrt(T)`), but omitted prime squares cause negative Chebyshev bias `-pi(sqrt(X)) / (2 * pi(X))` and a rank-1 BBP outlier (`16*K*P < pi(sqrt(X))^2*(K-1)^2`, hurting condition number).
     - **Goldilocks Window (`sqrt(X) << q << X`, `log q / log X in [0.65, 0.91]`):** Pairwise conductors `q_i * q_j > X` (`u = q^2 / X >= 2.0`) collapse rank-1 alignment (`0.905 -> 0.011`) while single moduli `q < X` retain sub-random prime variance (`off_rms * sqrt(T) = 0.8858`). Condition number `kappa(G)` beats random Rademacher coins by **`-4.7` to `-6.8` sigma** (`1.6488` vs `1.7431 +- 0.0139`, `10/10` disjoint blocks at `T=10k, K=200`).
     - **`q > X`:** Saturates back to i.i.d. Marchenko-Pastur (`1.7469`).
   - **Honest scope boundary:** Holds for `K x K` Frame Potential `Tr(G^2)` (`goldilocks_frame_potential_saving` in Lean 4) and `kappa(G)`. Does **not** outperform Rademacher on external isotropic `d=40` JL projection or chronological-permuted asset covariance sketching.

![Goldilocks Window](figures/post2_goldilocks_zone.png)

3. **Double Transition, `Pi(X)` Debiasing & Almost-Prime `Omega(n)` Mirror (`CONJ-001` & `CONJ-003`)**
   - Adding the `+(1/2) * pi(sqrt(X))` explicit-formula counter-term eliminates the rank-1 outlier across `X = 200k..2M` (`rho = -0.000743 -> -0.000005`, `ev_min = 0.9371 -> 0.9720 > MP_lo` at `X=2M`).
   - Across `Omega(n) = 1..4` (`X=500k, K=160`), stripping squares forces every `Squarefree` family below `MP_lo` (`ev0 = 0.793..0.839`), removing `125` prime squares in `Omega=2` flips `rho` by exact `-125/86282 = -0.001449`, and `All_Odd Omega=4` (`p1^2*p2^2`) produces a top BBP spike `ev_max = 1.4585 >> MP_hi = 1.1416` (`|vmax.1| = 0.981`).

4. **Verified Finance Engineering (`28` Custom Lean 4 Theorems + `41.1x` QMC Engine)**
   - Macro/equity/intraday timing strategies (`34/34`) failed after `10` bps fees once omitted dividends and unfinanced cash-leverage artifacts were fixed in [genesis/backtest_core.py](genesis/backtest_core.py) and [lean/FinanceLaws.lean](lean/FinanceLaws.lean).
   - Combining standardized `QIS_2022` covariance shrinkage with prime-base Halton/Sobol QMC in [genesis/risk_qmc_engine.py](genesis/risk_qmc_engine.py) cuts 11-ETF basket call RMSE **`41.10x`** at `N=8,192` (`$0.00347` vs `$0.14252`) with sub-`0.0002` Black-Scholes & analytical CVaR precision.

---

## Quick Reproduction

```bash
pip install -r requirements.txt

# Run unit tests (zero external parquets required)
python tests/test_validation.py
python tests/test_backtest_core.py
python tests/test_risk_qmc_engine.py

# Run prime-matrix & Goldilocks experiments
python scripts/exp_conj001_double_transition.py
python scripts/exp_goldilocks_super_mp.py
```

All `4` Lean files in `lean/` compile cleanly with `0` `sorry`s and standard axioms `[propext, Classical.choice, Quot.sound]` against Mathlib (`leanprover/lean4:v4.35.0`).
