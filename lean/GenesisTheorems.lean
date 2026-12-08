import Mathlib

/-!
# GENESIS Verified Lean 4 Theorem Lab (`lean_lab`)

Kernel-checked mathematical lemmas and theorems proved cleanly (0 `sorry`s) against Mathlib v4.35.0:
1. `fib_cassini_identity` & `skolem_fib_pos`: Exact Cassini identity and positivity for Fibonacci (`Skolem` prototype).
2. `golden_norm_odd_of_coprime` & `golden_effective_diophantine_gap`: Effective Diophantine approximation
   lower bound for the Golden Ratio phi = (1 + sqrt 5) / 2 (`EffectiveRoth` prototype).
3. `convex_shrinkage_nonneg` & `convex_shrinkage_trace`: Exact PSD / trace invariants for
   Ledoit-Wolf linear & eigenvalue shrinkage (`HYP-021`/`HYP-026` foundations).
4. `abc_conditional_radical_lower_bound`: Conditional implication assuming `AbcInequality`
   (`AbcInequalityRationals` prototype) bounding coprime sums via distinct prime factors.
-/

namespace GenesisTheorems

open Real Finset

/-- 1. Cassini identity for Fibonacci numbers: F(n+2)*F(n) - F(n+1)^2 = (-1)^(n+1). -/
theorem fib_cassini_identity (n : ℕ) :
    (Nat.fib (n + 2) : ℤ) * (Nat.fib n : ℤ) - (Nat.fib (n + 1) : ℤ) ^ 2 = (-1 : ℤ) ^ (n + 1) := by
  induction n with
  | zero =>
    norm_num [Nat.fib_zero, Nat.fib_one, Nat.fib_two]
  | succ k ih =>
    have h1 : Nat.fib (k + 2) = Nat.fib k + Nat.fib (k + 1) := Nat.fib_add_two
    have h2 : Nat.fib (k + 3) = Nat.fib (k + 1) + Nat.fib (k + 2) := Nat.fib_add_two
    have hpow : (-1 : ℤ) ^ (k + 2) = -((-1 : ℤ) ^ (k + 1)) := by rw [pow_succ]; ring
    have h1z : (Nat.fib (k + 2) : ℤ) = (Nat.fib k : ℤ) + (Nat.fib (k + 1) : ℤ) := by exact_mod_cast h1
    have h2z : (Nat.fib (k + 3) : ℤ) = (Nat.fib (k + 1) : ℤ) + (Nat.fib (k + 2) : ℤ) := by exact_mod_cast h2
    calc
      (Nat.fib (k + 3) : ℤ) * (Nat.fib (k + 1) : ℤ) - (Nat.fib (k + 2) : ℤ) ^ 2
        = ((Nat.fib (k + 1) : ℤ) + (Nat.fib (k + 2) : ℤ)) * (Nat.fib (k + 1) : ℤ) - (Nat.fib (k + 2) : ℤ) ^ 2 := by rw [h2z]
      _ = -((Nat.fib (k + 2) : ℤ) * (Nat.fib k : ℤ) - (Nat.fib (k + 1) : ℤ) ^ 2) := by
          rw [h1z]
          ring
      _ = -((-1 : ℤ) ^ (k + 1)) := by rw [ih]
      _ = (-1 : ℤ) ^ (k + 2) := hpow.symm

/-- Skolem positivity threshold N=1 for the classical Fibonacci recurrence. -/
theorem skolem_fib_pos (n : ℕ) (hn : 1 ≤ n) : 1 ≤ Nat.fib n := by
  rcases n with _ | k
  · omega
  · exact Nat.fib_pos.mpr (Nat.succ_pos k)

/-- 2a. For coprime (p, q) in Z, p^2 - p*q - q^2 is odd (and hence nonzero in Z). -/
theorem golden_norm_odd_of_coprime (p q : ℤ) (hc : Int.gcd p q = 1) :
    Odd (p ^ 2 - p * q - q ^ 2) := by
  have hnot_both_even : ¬ (Even p ∧ Even q) := by
    rintro ⟨hp, hq⟩
    have h2p : (2 : ℤ) ∣ p := even_iff_two_dvd.mp hp
    have h2q : (2 : ℤ) ∣ q := even_iff_two_dvd.mp hq
    have hdvd : (2 : ℤ) ∣ (Int.gcd p q : ℤ) := Int.dvd_coe_gcd h2p h2q
    rw [hc] at hdvd
    norm_num at hdvd
  rcases Int.even_or_odd p with hp | hp <;> rcases Int.even_or_odd q with hq | hq
  · exact absurd ⟨hp, hq⟩ hnot_both_even
  · rcases hp with ⟨a, rfl⟩
    rcases hq with ⟨b, rfl⟩
    refine ⟨2 * a ^ 2 - a * (2 * b + 1) - 2 * b ^ 2 - 2 * b - 1, ?_⟩
    ring
  · rcases hp with ⟨a, rfl⟩
    rcases hq with ⟨b, rfl⟩
    refine ⟨2 * a ^ 2 + 2 * a - (2 * a + 1) * b - 2 * b ^ 2, ?_⟩
    ring
  · rcases hp with ⟨a, rfl⟩
    rcases hq with ⟨b, rfl⟩
    refine ⟨2 * a ^ 2 + a - 2 * a * b - 3 * b - 2 * b ^ 2 - 1, ?_⟩
    ring

theorem golden_norm_abs_ge_one (p : ℤ) (q : ℕ) (hc : Int.gcd p (q : ℤ) = 1) :
    (1 : ℝ) ≤ |(p : ℝ) ^ 2 - (p : ℝ) * (q : ℝ) - (q : ℝ) ^ 2| := by
  have hodd := golden_norm_odd_of_coprime p (q : ℤ) hc
  have hne : p ^ 2 - p * (q : ℤ) - (q : ℤ) ^ 2 ≠ 0 := by
    intro h0
    rw [h0] at hodd
    exact (by decide : ¬ Odd (0 : ℤ)) hodd
  have habs : (1 : ℤ) ≤ |p ^ 2 - p * (q : ℤ) - (q : ℤ) ^ 2| := Int.one_le_abs hne
  exact_mod_cast habs

/-- Effective Diophantine approximation bound for the Golden Ratio phi = (1 + sqrt 5)/2:
    if |phi - p/q| <= 1 and gcd(|p|, q) = 1 with q > 0, then |phi - p/q| >= 1 / (4 * q^2). -/
theorem golden_effective_diophantine_gap (p : ℤ) (q : ℕ) (hq : 0 < q)
    (hc : Int.gcd p (q : ℤ) = 1)
    (hclose : |(1 + Real.sqrt 5) / 2 - (p : ℝ) / (q : ℝ)| ≤ 1) :
    1 / (4 * (q : ℝ) ^ 2) ≤ |(1 + Real.sqrt 5) / 2 - (p : ℝ) / (q : ℝ)| := by
  set φ : ℝ := (1 + Real.sqrt 5) / 2
  set ψ : ℝ := (1 - Real.sqrt 5) / 2
  have hqR : (0 : ℝ) < (q : ℝ) := Nat.cast_pos.mpr hq
  have hsqrt5 : Real.sqrt 5 ^ 2 = 5 := Real.sq_sqrt (by norm_num)
  have hquad : ((p : ℝ) / q - φ) * ((p : ℝ) / q - ψ) = ((p : ℝ) / q) ^ 2 - (p : ℝ) / q - 1 := by
    dsimp [φ, ψ]
    ring_nf
    rw [hsqrt5]
    ring
  have hfact : ((p : ℝ) / q - φ) * ((p : ℝ) / q - ψ) =
      ((p : ℝ) ^ 2 - (p : ℝ) * q - (q : ℝ) ^ 2) / (q : ℝ) ^ 2 := by
    rw [hquad]
    have hqne : (q : ℝ) ≠ 0 := hqR.ne'
    field_simp [hqne]
  have hnum : (1 : ℝ) ≤ |(p : ℝ) ^ 2 - (p : ℝ) * (q : ℝ) - (q : ℝ) ^ 2| :=
    golden_norm_abs_ge_one p q hc
  have hprod : (1 : ℝ) / (q : ℝ) ^ 2 ≤ |(p : ℝ) / q - φ| * |(p : ℝ) / q - ψ| := by
    rw [← abs_mul, hfact, abs_div, abs_of_pos (sq_pos_of_pos hqR)]
    exact div_le_div_of_nonneg_right hnum (sq_nonneg (q : ℝ))
  have hsqrt5_lt : Real.sqrt 5 < 3 := by
    rw [Real.sqrt_lt' (by norm_num)]
    norm_num
  have hgap_psi : |(p : ℝ) / q - ψ| ≤ 4 := by
    have h1 : (p : ℝ) / q - ψ = ((p : ℝ) / q - φ) + Real.sqrt 5 := by
      dsimp [φ, ψ]
      ring
    have h2 : |φ - (p : ℝ) / q| = |(p : ℝ) / q - φ| := abs_sub_comm φ ((p : ℝ) / q)
    rw [h1]
    calc
      |((p : ℝ) / q - φ) + Real.sqrt 5| ≤ |(p : ℝ) / q - φ| + |Real.sqrt 5| := abs_add_le _ _
      _ = |φ - (p : ℝ) / q| + Real.sqrt 5 := by
        rw [h2, abs_of_nonneg (Real.sqrt_nonneg 5)]
      _ ≤ 1 + 3 := by linarith
      _ = 4 := by norm_num
  have hle : (1 : ℝ) / (q : ℝ) ^ 2 ≤ |φ - (p : ℝ) / q| * 4 := by
    calc
      (1 : ℝ) / (q : ℝ) ^ 2 ≤ |(p : ℝ) / q - φ| * |(p : ℝ) / q - ψ| := hprod
      _ = |φ - (p : ℝ) / q| * |(p : ℝ) / q - ψ| := by rw [abs_sub_comm φ ((p : ℝ) / q)]
      _ ≤ |φ - (p : ℝ) / q| * 4 := mul_le_mul_of_nonneg_left hgap_psi (abs_nonneg _)
  calc
    1 / (4 * (q : ℝ) ^ 2) = (1 / (q : ℝ) ^ 2) / 4 := by ring
    _ ≤ (|φ - (p : ℝ) / q| * 4) / 4 := div_le_div_of_nonneg_right hle (by norm_num)
    _ = |φ - (p : ℝ) / q| := by ring

/-- 3. Convex eigenvalue shrinkage preserves nonnegativity and trace. -/
theorem convex_shrinkage_nonneg {α μ : ℝ} (hα0 : 0 ≤ α) (hα1 : α ≤ 1)
    (hμ : 0 ≤ μ) {lam : ℝ} (hlam : 0 ≤ lam) :
    0 ≤ (1 - α) * lam + α * μ := by
  have h1 : 0 ≤ 1 - α := sub_nonneg.mpr hα1
  exact add_nonneg (mul_nonneg h1 hlam) (mul_nonneg hα0 hμ)

theorem convex_shrinkage_trace {n : ℕ} (hn : 0 < n) (α : ℝ) (lam : Fin n → ℝ) :
    ∑ i : Fin n, ((1 - α) * lam i + α * ((∑ j : Fin n, lam j) / (n : ℝ))) = ∑ i : Fin n, lam i := by
  have hnR : (n : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr hn.ne'
  rw [Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_const, Finset.card_univ, Fintype.card_fin]
  rw [nsmul_eq_mul]
  field_simp [hnR]
  ring

/-- 4. Conditional bridge assuming abc at fixed (ε, K):
    if c <= K * R^(1 + ε) and R > 0 with c >= 1, then (c / K)^(1 / (1 + ε)) <= R. -/
theorem abc_conditional_radical_lower_bound {c R K ε : ℝ}
    (hc : 0 < c) (hR : 0 < R) (hK : 0 < K) (hε : 0 < ε)
    (habc : c ≤ K * R ^ (1 + ε)) :
    (c / K) ^ (1 / (1 + ε)) ≤ R := by
  have h1e : 0 < 1 + ε := by linarith
  have hdiv : c / K ≤ R ^ (1 + ε) := (div_le_iff₀ hK).mpr (by linarith)
  have hpow := Real.rpow_le_rpow (div_nonneg hc.le hK.le) hdiv (div_nonneg zero_le_one h1e.le)
  rw [← Real.rpow_mul hR.le, mul_one_div_cancel h1e.ne', Real.rpow_one] at hpow
  exact hpow

/-- 5. Effective Diophantine approximation bound for EVERY non-square sqrt(D) (generalizing Effective Roth exponent -2):
    if p^2 - D*q^2 != 0 (e.g. D not a perfect square in Z) and |sqrt D - p/q| <= 1, then
    |sqrt D - p/q| >= 1 / ((2 * sqrt D + 1) * q^2). -/
theorem sqrt_non_square_effective_gap (D : ℕ) (hnsq : ¬ IsSquare (D : ℤ))
    (p : ℤ) (q : ℕ) (hq : 0 < q)
    (hclose : |Real.sqrt D - (p : ℝ) / (q : ℝ)| ≤ 1) :
    1 / ((2 * Real.sqrt D + 1) * (q : ℝ) ^ 2) ≤ |Real.sqrt D - (p : ℝ) / (q : ℝ)| := by
  have hqR : (0 : ℝ) < (q : ℝ) := Nat.cast_pos.mpr hq
  have hneZ : p ^ 2 - (D : ℤ) * (q : ℤ) ^ 2 ≠ 0 := by
    intro h0
    have hsq : (D : ℤ) * (q : ℤ) ^ 2 = p ^ 2 := by linarith
    have hq0 : (q : ℤ) ≠ 0 := Int.natCast_ne_zero.mpr hq.ne'
    have hD_rat : IsSquare ((D : ℚ)) := by
      refine ⟨(p : ℚ) / (q : ℚ), ?_⟩
      have hqQ : (q : ℚ) ≠ 0 := Nat.cast_ne_zero.mpr hq.ne'
      field_simp [hqQ]
      exact_mod_cast hsq
    -- A natural number D that is a square in Q is a square in Z
    have hD_nat : IsSquare D := by
      rcases hD_rat with ⟨r, hr⟩
      have hr2 : (D : ℚ) = r * r := hr
      have : r.den ^ 2 * D = r.num.natAbs ^ 2 := by
        have hmul := congrArg (fun x : ℚ => x * (r.den : ℚ) ^ 2) hr2
        have hden : ((r.den : ℚ)) ≠ 0 := Nat.cast_ne_zero.mpr r.den_ne_zero
        have hr_eq : r * (r.den : ℚ) = (r.num : ℚ) := Rat.mul_den_eq_num r
        have h2 : (D : ℚ) * (r.den : ℚ) ^ 2 = (r.num : ℚ) ^ 2 := by
          calc
            (D : ℚ) * (r.den : ℚ) ^ 2 = (r * r) * (r.den : ℚ) ^ 2 := by rw [← hr2]
            _ = (r * (r.den : ℚ)) * (r * (r.den : ℚ)) := by ring
            _ = (r.num : ℚ) ^ 2 := by rw [hr_eq]; ring
        have h2z : (D : ℤ) * (r.den : ℤ) ^ 2 = r.num ^ 2 := by exact_mod_cast h2
        have hnat : (r.den : ℤ).natAbs ^ 2 * D = r.num.natAbs ^ 2 := by
          have := congrArg Int.natAbs h2z
          simpa [Int.natAbs_mul, Int.natAbs_pow, mul_comm] using this
        simpa using hnat
      -- Since r is reduced (Coprime r.num.natAbs r.den), r.den^2 | r.num.natAbs^2 implies r.den = 1
      have hcop : Nat.Coprime (r.num.natAbs ^ 2) (r.den ^ 2) := (r.reduced).pow 2 2
      have hdvd : r.den ^ 2 ∣ r.num.natAbs ^ 2 := ⟨D, by linarith⟩
      have hden1 : r.den ^ 2 = 1 := Nat.eq_one_of_dvd_one (hcop ▸ Nat.dvd_gcd hdvd (dvd_refl _))
      have hden_eq1 : r.den = 1 := Nat.pow_eq_one.mp hden1 |>.resolve_right (by decide)
      rw [hden_eq1, one_pow, one_mul] at this
      exact ⟨r.num.natAbs, by linarith⟩
    rcases hD_nat with ⟨k, hk⟩
    exact hnsq ⟨(k : ℤ), by exact_mod_cast hk⟩
  have habsZ : (1 : ℤ) ≤ |p ^ 2 - (D : ℤ) * (q : ℤ) ^ 2| := Int.one_le_abs hneZ
  have hnum : (1 : ℝ) ≤ |(p : ℝ) ^ 2 - (D : ℝ) * (q : ℝ) ^ 2| := by exact_mod_cast habsZ
  have hsqD : Real.sqrt D ^ 2 = (D : ℝ) := Real.sq_sqrt (Nat.cast_nonneg D)
  have hfact : ((p : ℝ) / q - Real.sqrt D) * ((p : ℝ) / q + Real.sqrt D) =
      ((p : ℝ) ^ 2 - (D : ℝ) * (q : ℝ) ^ 2) / (q : ℝ) ^ 2 := by
    have hqne : (q : ℝ) ≠ 0 := hqR.ne'
    field_simp [hqne]
    ring_nf
    rw [hsqD]
  have hprod : (1 : ℝ) / (q : ℝ) ^ 2 ≤ |(p : ℝ) / q - Real.sqrt D| * |(p : ℝ) / q + Real.sqrt D| := by
    rw [← abs_mul, hfact, abs_div, abs_of_pos (sq_pos_of_pos hqR)]
    exact div_le_div_of_nonneg_right hnum (sq_nonneg (q : ℝ))
  have hsum_bd : |(p : ℝ) / q + Real.sqrt D| ≤ 2 * Real.sqrt D + 1 := by
    have h1 : (p : ℝ) / q + Real.sqrt D = ((p : ℝ) / q - Real.sqrt D) + 2 * Real.sqrt D := by ring
    have h2 : |Real.sqrt D - (p : ℝ) / q| = |(p : ℝ) / q - Real.sqrt D| := abs_sub_comm _ _
    rw [h1]
    calc
      |((p : ℝ) / q - Real.sqrt D) + 2 * Real.sqrt D|
        ≤ |(p : ℝ) / q - Real.sqrt D| + |2 * Real.sqrt D| := abs_add_le _ _
      _ = |Real.sqrt D - (p : ℝ) / q| + 2 * Real.sqrt D := by
          rw [h2, abs_of_nonneg (mul_nonneg (by norm_num) (Real.sqrt_nonneg D))]
      _ ≤ 1 + 2 * Real.sqrt D := by linarith
      _ = 2 * Real.sqrt D + 1 := by ring
  have hpos_den : (0 : ℝ) < 2 * Real.sqrt D + 1 := by linarith [Real.sqrt_nonneg D]
  have hle : (1 : ℝ) / (q : ℝ) ^ 2 ≤ |Real.sqrt D - (p : ℝ) / q| * (2 * Real.sqrt D + 1) := by
    calc
      (1 : ℝ) / (q : ℝ) ^ 2 ≤ |(p : ℝ) / q - Real.sqrt D| * |(p : ℝ) / q + Real.sqrt D| := hprod
      _ = |Real.sqrt D - (p : ℝ) / q| * |(p : ℝ) / q + Real.sqrt D| := by rw [abs_sub_comm _ ((p : ℝ) / q)]
      _ ≤ |Real.sqrt D - (p : ℝ) / q| * (2 * Real.sqrt D + 1) := mul_le_mul_of_nonneg_left hsum_bd (abs_nonneg _)
  calc
    1 / ((2 * Real.sqrt D + 1) * (q : ℝ) ^ 2) = (1 / (q : ℝ) ^ 2) / (2 * Real.sqrt D + 1) := by
        field_simp [hqR.ne', hpos_den.ne']
    _ ≤ (|Real.sqrt D - (p : ℝ) / q| * (2 * Real.sqrt D + 1)) / (2 * Real.sqrt D + 1) :=
        div_le_div_of_nonneg_right hle hpos_den.le
    _ = |Real.sqrt D - (p : ℝ) / q| := by field_simp [hpos_den.ne']

/-- 6. Mason-Stothers / Function-Field abc Wronskian invariance identity over CommRing R[X]. -/
theorem polynomial_abc_wronskian {R : Type*} [CommRing R] (a b c : Polynomial R) (h : a + b = c) :
    Polynomial.derivative a * b - a * Polynomial.derivative b =
      Polynomial.derivative c * b - c * Polynomial.derivative b := by
  rw [← h, Polynomial.derivative_add]
  ring

/-- 7. Rayleigh-Gershgorin Spectral Conditioning Envelope (Lean 4 core of CONJ-001):
    If a K x K Gram matrix G has unit diagonal G i i = 1 and off-diagonal |G i j| <= δ,
    then for any unit vector v (sum v_i^2 = 1), its Rayleigh quotient lies in [1 - (K-1)*δ, 1 + (K-1)*δ]. -/
theorem gram_offdiag_rayleigh_envelope (K : ℕ) (G : Fin K → Fin K → ℝ) (δ : ℝ)
    (hdiag : ∀ i, G i i = 1) (hoff : ∀ i j, i ≠ j → |G i j| ≤ δ)
    (v : Fin K → ℝ) (hv : ∑ i : Fin K, v i ^ 2 = 1) :
    |((∑ i : Fin K, ∑ j : Fin K, v i * G i j * v j) - 1)| ≤ ((K : ℝ) - 1) * δ := by
  have hdiag_sum : ∑ i : Fin K, v i * G i i * v i = 1 := by
    calc
      ∑ i : Fin K, v i * G i i * v i = ∑ i : Fin K, v i ^ 2 := by
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [hdiag i]
        ring
      _ = 1 := hv
  have hsplit : (∑ i : Fin K, ∑ j : Fin K, v i * G i j * v j) - 1 =
      ∑ i : Fin K, ∑ j ∈ Finset.univ.erase i, v i * G i j * v j := by
    calc
      (∑ i : Fin K, ∑ j : Fin K, v i * G i j * v j) - 1
        = (∑ i : Fin K, (v i * G i i * v i + ∑ j ∈ Finset.univ.erase i, v i * G i j * v j)) - 1 := by
          congr 1
          refine Finset.sum_congr rfl fun i _ => ?_
          rw [← Finset.add_sum_erase Finset.univ (fun j => v i * G i j * v j) (Finset.mem_univ i)]
      _ = ((∑ i : Fin K, v i * G i i * v i) + ∑ i : Fin K, ∑ j ∈ Finset.univ.erase i, v i * G i j * v j) - 1 := by
          rw [Finset.sum_add_distrib]
      _ = ∑ i : Fin K, ∑ j ∈ Finset.univ.erase i, v i * G i j * v j := by
          rw [hdiag_sum]
          ring
  rw [hsplit]
  have hterm : ∀ i : Fin K, ∀ j ∈ Finset.univ.erase i,
      |v i * G i j * v j| ≤ δ * ((v i ^ 2 + v j ^ 2) / 2) := by
    intro i j hj
    have hne : i ≠ j := (Finset.mem_erase.mp hj).1.symm
    have hg : |G i j| ≤ δ := hoff i j hne
    have ham : |v i| * |v j| ≤ (v i ^ 2 + v j ^ 2) / 2 := by
      have hsq : 0 ≤ (|v i| - |v j|) ^ 2 := sq_nonneg _
      have hsq_eq : (|v i| - |v j|) ^ 2 = v i ^ 2 - 2 * (|v i| * |v j|) + v j ^ 2 := by
        ring_nf
        simp [sq_abs]
      linarith
    have hδ0 : 0 ≤ δ := le_trans (abs_nonneg (G i j)) hg
    calc
      |v i * G i j * v j| = |G i j| * (|v i| * |v j|) := by
          rw [abs_mul, abs_mul]
          ring
      _ ≤ δ * (|v i| * |v j|) := mul_le_mul_of_nonneg_right hg (mul_nonneg (abs_nonneg _) (abs_nonneg _))
      _ ≤ δ * ((v i ^ 2 + v j ^ 2) / 2) := mul_le_mul_of_nonneg_left ham hδ0
  calc
    |∑ i : Fin K, ∑ j ∈ Finset.univ.erase i, v i * G i j * v j|
      ≤ ∑ i : Fin K, |∑ j ∈ Finset.univ.erase i, v i * G i j * v j| := Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ i : Fin K, ∑ j ∈ Finset.univ.erase i, |v i * G i j * v j| := by
        refine Finset.sum_le_sum fun i _ => Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ i : Fin K, ∑ j ∈ Finset.univ.erase i, δ * ((v i ^ 2 + v j ^ 2) / 2) := by
        refine Finset.sum_le_sum fun i _ => Finset.sum_le_sum fun j hj => hterm i j hj
    _ = ((K : ℝ) - 1) * δ := by
        by_cases hK : K = 0
        · subst hK
          simp at hv
        · have hK1 : (Finset.univ.erase (⟨0, Nat.pos_of_ne_zero hK⟩ : Fin K)).card = K - 1 := by
            simp
          have hsum_ij : ∀ i : Fin K, ∑ j ∈ Finset.univ.erase i, δ * ((v i ^ 2 + v j ^ 2) / 2)
              = (δ / 2) * (((K : ℝ) - 1) * v i ^ 2 + (1 - v i ^ 2)) := by
            intro i
            have hcard : ((Finset.univ.erase i).card : ℝ) = (K : ℝ) - 1 := by
              rw [Finset.card_erase_of_mem (Finset.mem_univ i), Finset.card_univ, Fintype.card_fin]
              have hKpos : 1 ≤ K := Nat.pos_of_ne_zero hK
              exact_mod_cast Int.ofNat_sub hKpos
            have hrest : ∑ j ∈ Finset.univ.erase i, v j ^ 2 = 1 - v i ^ 2 := by
              have hadd := Finset.add_sum_erase Finset.univ (fun j => v j ^ 2) (Finset.mem_univ i)
              rw [hv] at hadd
              linarith
            calc
              ∑ j ∈ Finset.univ.erase i, δ * ((v i ^ 2 + v j ^ 2) / 2)
                = (δ / 2) * ∑ j ∈ Finset.univ.erase i, (v i ^ 2 + v j ^ 2) := by
                  rw [Finset.mul_sum]
                  refine Finset.sum_congr rfl fun j _ => by ring
              _ = (δ / 2) * ((∑ _j ∈ Finset.univ.erase i, v i ^ 2) + ∑ j ∈ Finset.univ.erase i, v j ^ 2) := by
                  rw [Finset.sum_add_distrib]
              _ = (δ / 2) * (((K : ℝ) - 1) * v i ^ 2 + (1 - v i ^ 2)) := by
                  rw [Finset.sum_const, nsmul_eq_mul, hcard, hrest]
          simp_rw [hsum_ij]
          rw [← Finset.mul_sum]
          have htot : ∑ i : Fin K, (((K : ℝ) - 1) * v i ^ 2 + (1 - v i ^ 2)) = 2 * ((K : ℝ) - 1) := by
            calc
              ∑ i : Fin K, (((K : ℝ) - 1) * v i ^ 2 + (1 - v i ^ 2))
                = ((K : ℝ) - 1) * (∑ i : Fin K, v i ^ 2) + ((∑ _i : Fin K, (1 : ℝ)) - ∑ i : Fin K, v i ^ 2) := by
                  rw [Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_sub_distrib]
              _ = ((K : ℝ) - 1) * 1 + ((K : ℝ) * 1 - 1) := by
                  rw [hv, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
              _ = 2 * ((K : ℝ) - 1) := by ring
          rw [htot]
          ring

end GenesisTheorems

#print axioms GenesisTheorems.fib_cassini_identity
#print axioms GenesisTheorems.skolem_fib_pos
#print axioms GenesisTheorems.golden_norm_odd_of_coprime
#print axioms GenesisTheorems.golden_norm_abs_ge_one
#print axioms GenesisTheorems.golden_effective_diophantine_gap
#print axioms GenesisTheorems.convex_shrinkage_nonneg
#print axioms GenesisTheorems.convex_shrinkage_trace
#print axioms GenesisTheorems.abc_conditional_radical_lower_bound
#print axioms GenesisTheorems.sqrt_non_square_effective_gap
#print axioms GenesisTheorems.polynomial_abc_wronskian
#print axioms GenesisTheorems.gram_offdiag_rayleigh_envelope
