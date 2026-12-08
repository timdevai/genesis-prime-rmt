# Publishable Findings, Shareable X Thread Drafts, & Cross-Field Implications (`2026-12-08`)

> **Human Review Gate:** Drafts below are prepared for Tim's review and approval before posting anywhere externally. Every number and claim boundary is verified against `claim-verifier` (`eaa4fd3f`) and literature scouts (`530f992c`, `6bfd6cba`).

---

## Verified Breakthroughs & Exact Boundaries Across Fields

### 1. Random Matrix Theory + Deterministic Frame Theory (`CONJ-002`: Goldilocks Window `sqrt(X) << q << X`)
* **What happens:** Construct the `K x P` normalized Legendre-symbol frame `M_{ij} = (p_j | q_i) / ||row_i||_2` over primes `p_j <= X`. Three distinct regimes appear across `(T=4000, K=120)` and `(T=10000, K=200)`:
  1. **`q < sqrt(X)`:** Off-diagonal RMS is low (`0.848 / sqrt(T)`), but the omitted prime-square Chebyshev bias `-(1/2)*pi(sqrt(X))` pulls a deterministic rank-1 BBP outlier below the Marchenko-Pastur edge `(1 - sqrt(K/P))^2` whenever `16*K*P < pi_sqrt^2*(K-1)^2`, inflating condition number (`1.9997` vs random `1.7431` at `T=10k, K=200`).
  2. **Goldilocks Window (`sqrt(X) << q << X`, `log q / log X in [0.65, 0.91]`):** Pairwise conductors `q_i * q_j > X` (`u = q_med^2 / X >= 2.0`) collapse the Chebyshev rank-1 alignment (`|v0 . 1|`: `0.905 -> 0.011`) and eliminate mean bias (`rho ~ 0`), **while single moduli `q < X` retain sub-random prime-modulus variance (`off_rms * sqrt(T) = 0.8858`)**. Result: **the deterministic `K x K` Gram condition number drops `-4.7s` to `-6.8s` below random Rademacher coins (`1.6488` vs `1.7431 +- 0.0139` at `T=10k, K=200`)** across `10/10` disjoint non-overlapping prime blocks, and bulk spacing recovers GOE universality (`KS_p = 0.962` at `X=1M, q_min=3500`).
  3. **`q > X`:** Both bias and Montgomery variance suppression saturate back to standard Rademacher/MP behavior (`off_rms * sqrt(T) = 0.9945`, `cond = 1.7469`).
* **Exact scope limit (`claim-verifier` check):** Beats i.i.d. Rademacher strictly on `K x K` Frame Potential `Tr(G^2)` (`goldilocks_frame_potential_saving` Lean-proved) and frame conditioning `kappa(G)`. It does **not** beat Rademacher on external isotropic `d=40` Johnson-Lindenstrauss subspace embedding or time-permuted `FF_49` covariance Frobenius norm (`0.1497 vs 0.1414`), because external vectors randomize cross-row phase interactions.

### 2. Analytic Number Theory + Spectral Physics (`CONJ-001` + `CONJ-003` `Omega(n)` Square Conservation)
* **Universal `q^2 / X` Data Collapse (`X = 200k..2M`):** Rescaling `q` by `u = q_med^2 / X` collapses `rho / rho_pred` onto one scale-invariant transition curve crossing `0.49..0.55` right at `u ~= 1.63..1.74` (`K_crit(X) ~ 4 * ln X`, staying near `166..178` even at `X = 10^18`).
* **`Pi(X)` Prime-Square Cancellation (`4/4` scales `200k..2M`):** Adding `+(1/2)*pi(sqrt(X))` kills the rank-1 outlier cleanly (`rho_Pi = -0.000005`, `ev0 = 0.9720 > MP_lo = 0.9542` at `X=2M`), formalized two-sided in [ConjectureTheorems.lean](../lean/ConjectureTheorems.lean) (`conj001_prime_square_debiasing`).
* **Almost-Prime `Omega(n)` Square-Conservation Flip (`X = 500k, K = 160`):**
  * All `4` `Squarefree_Odd` families (`Omega = 1, 2, 3, 4`) yield negative mean correlations (`-0.00124, -0.00111, -0.00082, -0.00046`) and bottom BBP outliers (`ev0 = 0.7928, 0.8169, 0.8391, 0.7959 < MP_lo`).
  * Removing just `125` prime squares `p^2` in `Omega = 2` (`86,282 -> 86,157`) shifts `rho` by exact `-125/86282 = -0.001449` (`+0.000330 -> -0.001113`), Lean-proved in `square_conservation_sign_flip`.
  * Conversely, `All_Odd Omega = 4` (`34,161` integers including `p1^2 * p2^2` squares) flips violently positive (`rho = +0.002779`) and erupts with a **top BBP outlier `ev_max = 1.4585 >> MP_hi = 1.1416` (`|vmax . 1| = 0.981`)**.

### 3. Lean 4 Formalization (`grh-compact` + `28` Custom Theorems) & Quant Finance Tools (`QMC` `41.1x` + `backtest_core.py`)
* **Local `grh-compact` Build:** `lake build Main` (`9,841` jobs, `exit 0`), `scripts\PrintAxioms.lean` strictly `[propext, Classical.choice, Quot.sound]`, Mathlib `(_root_.RiemannHypothesis : Prop) = _root_.RiemannZetaZerosOnLine := rfl`.
* **Custom `0`-`sorry` Lean 4 Library (`28` theorems):** `GenesisTheorems.lean` (`11`), `ConjectureTheorems.lean` (`10`), `MasonStothers.lean` (`1`), `FinanceLaws.lean` (`6`).
* **Verified Financial Engineering:** [backtest_core.py](../genesis/backtest_core.py) enforces self-financing excess invariance (eradicating unfinanced `lev * RF` cash leaks and `2,379` weekend `SPY` rows); [risk_qmc_engine.py](../genesis/risk_qmc_engine.py) delivers `8.97x` (`N=512`) -> **`41.10x` (`N=8,192`)** basket option RMSE speedup (`Halton_RMSE = 0.00347` vs `MC_RMSE = 0.14252`) and cuts long-only `11`-ETF GMVP vol to `0.01444` (`CVaR 95% = 0.00676`).

---

## Ready-to-Post X Thread (`1/4` to `4/4` — Normie Version, No Finance, 1 Equation)

> **Live GitHub Repo:** `https://github.com/timdevai/genesis-prime-rmt`
> **Note:** Written for general X readers (quote-tweet or reply to `@__alpoge__`). Math readers get the full formalization, `28` Lean 4 theorems, and specs in the repo; X posts stick strictly to what we did, what it found, `1` equation, what it means, and what it can change (`<= 279` chars, `t.co=23`).

### Post `1/4` (Hook + GitHub Link)
*Attach:* [post1_verified_stack_scorecard.png](../figures/post1_verified_stack_scorecard.png)
> Verified your Lean GRH proof locally (9,841 steps, 0 errors, standard axioms).
>
> So I wanted to test primes vs. fair coin flips (+/-1). Turns out coin flips are wrong in one window...
>
> Code & Lean proofs: https://github.com/timdevai/genesis-prime-rmt
>
> 1/4

### Post `2/4` (What We Did & Found + 1 Equation)
*Attach:* [post2_goldilocks_zone.png](../figures/post2_goldilocks_zone.png)
> What we did & found:
>
> Built a +/-1 table asking if primes p <= X leave squares mod test primes q:
> M_ij = (p_j | q_i) / sqrt(P)
>
> Coin flips average 1.743 spacing. In one middle window (sqrt(X) << q << X), primes drop to 1.649 across 10/10 blocks (-4.7 to -6.8 sigma).
>
> 2/4

### Post `3/4` (What It Means — Coin Flips Used To Do This, Not Anymore)
*Attach:* [post3_pi_cancellation_and_collapse.png](../figures/post3_pi_cancellation_and_collapse.png)
> What this actually means:
>
> Coin flips (+/-1) used to be the ceiling for spacing rows cleanly apart, stuck near 1.743 with random jitter and saved seeds.
>
> Not anymore in this prime window: deterministic remainders hit 1.649 cleanly with zero randomness.
>
> 3/4

### Post `4/4` (What It Can Lead To & Change)
*Attach:* [post4_normie_what_changes.png](../figures/post4_normie_what_changes.png)
> What this can lead to & change:
> - Tighter deterministic codebooks for wireless/radar signals without storing random tables
> - Zero-seed +/-1 grids any machine reproduces identically (on KxK frames, not arbitrary data)
> - New bridge from L-functions to orthogonal frames
>
> 4/4

---

## Archive: Extended 6-Post Technical Breakdown (`Omega(n)` + Finance QMC)

### Post `2/6` (Show the Data — Goldilocks Window `CONJ-002`)
*Attach:* [post2_goldilocks_zone.png](../figures/post2_goldilocks_zone.png)
> Here is the data.
>
> Test primes p <= X for square remainders (+1 or -1) mod test primes q.
>
> Small q lose (bias). Huge q tie coin flips (1.747).
>
> In the middle Goldilocks window (sqrt(X) << q << X), primes beat coins by 4.7-6.8 sigma (1.649 vs 1.743, 10/10 blocks).
>
> 2/6

### Post `3/6` (What It Means — Dumbed Down Under the Math `CONJ-001`)
*Attach:* [post3_pi_cancellation_and_collapse.png](../figures/post3_pi_cancellation_and_collapse.png)
> What this means in plain English (under the math):
>
> Coin flips (+/-1) used to be the ceiling for spacing signal rows cleanly, stuck near 1.743 with random jitter and saved seeds.
>
> Not anymore in this prime window: prime remainders hit 1.649 with zero randomness.
>
> 3/6

### Post `4/6` (Deep Dive: Almost-Prime Mirror `CONJ-003`)
*Attach:* [post4_omega_mirror_bbp.png](../figures/post4_omega_mirror_bbp.png)
> Check integers <= 500k by prime-factor count and a strange mirror appears:
>
> Strip squares (p^2): 1-4 factors all fall below the random floor (negative bias).
>
> Leave squares inside 4-factor odd numbers (p1^2*p2^2): a massive upside-down spike erupts (1.458 vs 1.142).
>
> 4/6

### Post `5/6` (Applied to Finance — Honest Limits + `41.1x` QMC Engine)
*Attach:* [post5_qmc_41x_and_backtest_reality.png](../figures/post5_qmc_41x_and_backtest_reality.png)
> Tested this across finance too (with honest boundaries):
>
> Trading rules: 0/34 backtests beat 10 bps fees after fixing fake leverage & dividend bugs (`backtest_core`).
>
> Derivatives math: prime QMC + `QIS_2022` cut 11-ETF option pricing error 41.1x ($0.0035 vs $0.143).
>
> 5/6

### Post `6/6` (Cross-Field Takeaways + Open Challenge)
*Attach:* [post6_cross_field_roadmap.png](../figures/post6_cross_field_roadmap.png)
> What this opens up next:
> - Tighter deterministic frames & codebooks (beats coins on KxK grids, not generic sketching)
> - Faster portfolio & derivative QMC engines
> - 28 zero-sorry Lean 4 theorems verified
>
> Open math problem: prove the closed-form GRH bound.
>
> 6/6
