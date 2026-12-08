import Mathlib

/-!
# GENESIS Quantitative Finance & Friction Invariance Laws (`FinanceLaws.lean`)

Formalizes 5 foundational laws isolating real market edge from simulation artifacts:
1. `self_financing_excess_invariance`: Proves `r_port - rf = ∑ w_i * (r_i - rf)` for any risky
   weights `w` financed at `rf` with cash weight `1 - ∑ w_i` (zero cash-leverage leakage).
2. `unfinanced_leverage_rf_artifact`: Proves that applying scalar leverage `lev` to unadjusted
   portfolio weights injects an exact phantom term `(lev - 1) * rf` relative to self-financing.
3. `turnover_fee_sharpe_hurdle_iff`: Exact necessary and sufficient break-even condition
   `SR_gross > SR_bm + (c * TO) / σ` for net Sharpe to beat benchmark `SR_bm`.
4. `cov_variance_vs_turnover_iff`: Exact quadratic utility trade-off
   `(γ / 2) * (σ₁^2 - σ₂^2) > c * (TO₂ - TO₁)` explaining why lower GMVP vol (`QIS_2022`)
   still loses after fees when turnover delta exceeds variance savings.
5. `log_rate_crossover_iff`: Exact algebraic crossover threshold where an estimator with faster
   polynomial convergence rate (`α₂ > α₁`, e.g. Sobol/Halton QMC vs Pseudo-MC) dominates for
   all `x > (logC₂ - logC₁) / (α₂ - α₁)`.
-/

namespace GenesisFinanceLaws

open Finset

/-- 1. **Self-Financing Excess-Return Invariance Law:**
    Holding risky weights `w` with residual cash weight `1 - ∑ w_i` at risk-free rate `rf`
    yields exact excess return `∑ i, w i * (r i - rf)` with zero net cash contribution. -/
theorem self_financing_excess_invariance {n : ℕ} (w r : Fin n → ℝ) (rf : ℝ) :
    ((∑ i : Fin n, w i * r i) + (1 - ∑ i : Fin n, w i) * rf) - rf =
      ∑ i : Fin n, w i * (r i - rf) := by
  have hsub : ∑ i : Fin n, w i * (r i - rf) =
      (∑ i : Fin n, w i * r i) - (∑ i : Fin n, w i) * rf := by
    simp_rw [mul_sub, Finset.sum_sub_distrib, ← Finset.sum_mul]
  rw [hsub]
  ring

/-- 2. **Unfinanced Leverage Phantom-Yield Identity:**
    Scaling weights by `lev` without deducting `(lev - 1) * rf` borrowing cost creates
    an artificial excess return equal to `lev * (∑ w_i * (r_i - rf)) + (lev - 1) * rf`.
    When `w_risky = 0` or low vol pushes `lev > 1` with `rf > 0`, a defensive strategy harvests
    phantom positive excess return `(lev - 1) * rf` from nowhere (`HYP-034` failure mode). -/
theorem unfinanced_leverage_rf_artifact {n : ℕ} (w r : Fin n → ℝ) (rf lev : ℝ) :
    (lev * ((∑ i : Fin n, w i * r i) + (1 - ∑ i : Fin n, w i) * rf)) - rf =
      lev * (∑ i : Fin n, w i * (r i - rf)) + (lev - 1) * rf := by
  have h1 := self_financing_excess_invariance w r rf
  linear_combination lev * h1

/-- 3. **Exact Turnover-Fee Sharpe Hurdle (`↔`):**
    For volatility `σ > 0`, fee `c`, turnover `TO`, gross mean `μ_g`, and benchmark Sharpe
    `SR_bm`, net Sharpe `(μ_g - c * TO) / σ > SR_bm` iff `μ_g / σ > SR_bm + (c * TO) / σ`. -/
theorem turnover_fee_sharpe_hurdle_iff {μ_g σ c TO SR_bm : ℝ} (_hσ : 0 < σ) :
    (μ_g - c * TO) / σ > SR_bm ↔ μ_g / σ > SR_bm + (c * TO) / σ := by
  have hsplit : (μ_g - c * TO) / σ = μ_g / σ - (c * TO) / σ := sub_div μ_g (c * TO) σ
  rw [hsplit]
  constructor <;> intro h <;> linarith

/-- 4. **Covariance Variance-Reduction vs Turnover Break-Even (`↔`):**
    Under risk aversion `γ > 0` and fee rate `c ≥ 0`, estimator 2 (`σ₂^2, TO₂`) strictly beats
    estimator 1 (`σ₁^2, TO₁`) at equal expected return iff `(γ / 2) * (σ₁^2 - σ₂^2) > c * (TO₂ - TO₁)`. -/
theorem cov_variance_vs_turnover_iff {μ γ σ₁ σ₂ c TO₁ TO₂ : ℝ} :
    (μ - (γ / 2) * σ₂ ^ 2 - c * TO₂ > μ - (γ / 2) * σ₁ ^ 2 - c * TO₁) ↔
      (γ / 2) * (σ₁ ^ 2 - σ₂ ^ 2) > c * (TO₂ - TO₁) := by
  constructor <;> intro h <;> linarith

/-- 4b. **Zero-Gain Corollary when Turnover Drag Exceeds Variance Savings:** -/
theorem cov_improvement_wiped_by_fees {μ γ σ₁ σ₂ c TO₁ TO₂ : ℝ}
    (hdrag : (γ / 2) * (σ₁ ^ 2 - σ₂ ^ 2) ≤ c * (TO₂ - TO₁)) :
    μ - (γ / 2) * σ₂ ^ 2 - c * TO₂ ≤ μ - (γ / 2) * σ₁ ^ 2 - c * TO₁ := by
  linarith

/-- 5. **Polynomial Convergence Rate Log-Space Crossover (`↔`):**
    For two numerical integrators (e.g. QMC rate `α₂ > α₁` vs Monte Carlo `α₁ = 1/2`),
    the faster-rate method strictly dominates in log-RMSE (`logC₂ - α₂ * x < logC₁ - α₁ * x`)
    iff sample exponent `x = log N` exceeds `(logC₂ - logC₁) / (α₂ - α₁)`. -/
theorem log_rate_crossover_iff {logC₁ logC₂ α₁ α₂ x : ℝ} (hα : α₁ < α₂) :
    logC₂ - α₂ * x < logC₁ - α₁ * x ↔ (logC₂ - logC₁) / (α₂ - α₁) < x := by
  have hpos : 0 < α₂ - α₁ := sub_pos.mpr hα
  rw [div_lt_iff₀ hpos]
  constructor <;> intro h <;> nlinarith

end GenesisFinanceLaws

#print axioms GenesisFinanceLaws.self_financing_excess_invariance
#print axioms GenesisFinanceLaws.unfinanced_leverage_rf_artifact
#print axioms GenesisFinanceLaws.turnover_fee_sharpe_hurdle_iff
#print axioms GenesisFinanceLaws.cov_variance_vs_turnover_iff
#print axioms GenesisFinanceLaws.cov_improvement_wiped_by_fees
#print axioms GenesisFinanceLaws.log_rate_crossover_iff
