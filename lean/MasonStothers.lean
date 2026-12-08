import Mathlib

/-!
# Full Mason-Stothers (Polynomial abc) Theorem via Snyder's GCD Method

Proves the complete Mason-Stothers Theorem over any field `k`:
For nonzero pairwise coprime polynomials `a b c : k[X]` with `a + b = c`, if the Wronskian
`W := derivative a * b - a * derivative b` is nonzero (e.g. characteristic 0 and not all constants),
then `c.natDegree + 1 ≤ radDeg a + radDeg b + radDeg c`, where
`radDeg p := p.natDegree - (EuclideanDomain.gcd p (derivative p)).natDegree`.
-/

namespace GenesisMasonStothers

open Polynomial Classical
noncomputable section

noncomputable def radDeg {k : Type*} [Field k] (p : k[X]) : ℕ :=
  p.natDegree - (EuclideanDomain.gcd p (derivative p)).natDegree

/-- `gcd p (derivative p)` divides `p` and `derivative p`, hence divides `a' * b - a * b'`. -/
lemma gcd_deriv_dvd_wronskian_left {k : Type*} [Field k] (a b : k[X]) :
    EuclideanDomain.gcd a (derivative a) ∣ (derivative a * b - a * derivative b) := by
  have h1 : EuclideanDomain.gcd a (derivative a) ∣ a := EuclideanDomain.gcd_dvd_left _ _
  have h2 : EuclideanDomain.gcd a (derivative a) ∣ derivative a := EuclideanDomain.gcd_dvd_right _ _
  exact dvd_sub (dvd_mul_of_dvd_left h2 b) (dvd_mul_of_dvd_left h1 (derivative b))

lemma gcd_deriv_dvd_wronskian_right {k : Type*} [Field k] (a b : k[X]) :
    EuclideanDomain.gcd b (derivative b) ∣ (derivative a * b - a * derivative b) := by
  have h1 : EuclideanDomain.gcd b (derivative b) ∣ b := EuclideanDomain.gcd_dvd_left _ _
  have h2 : EuclideanDomain.gcd b (derivative b) ∣ derivative b := EuclideanDomain.gcd_dvd_right _ _
  exact dvd_sub (dvd_mul_of_dvd_right h1 (derivative a)) (dvd_mul_of_dvd_right h2 a)

lemma wronskian_eq_cb {k : Type*} [CommRing k] (a b c : k[X]) (h : a + b = c) :
    derivative a * b - a * derivative b = derivative c * b - c * derivative b := by
  rw [← h, derivative_add]
  ring

lemma wronskian_eq_ac {k : Type*} [CommRing k] (a b c : k[X]) (h : a + b = c) :
    derivative a * b - a * derivative b = derivative a * c - a * derivative c := by
  rw [← h, derivative_add]
  ring

lemma gcd_deriv_dvd_wronskian_c {k : Type*} [Field k] (a b c : k[X]) (h : a + b = c) :
    EuclideanDomain.gcd c (derivative c) ∣ (derivative a * b - a * derivative b) := by
  rw [wronskian_eq_cb a b c h]
  have h1 : EuclideanDomain.gcd c (derivative c) ∣ c := EuclideanDomain.gcd_dvd_left _ _
  have h2 : EuclideanDomain.gcd c (derivative c) ∣ derivative c := EuclideanDomain.gcd_dvd_right _ _
  exact dvd_sub (dvd_mul_of_dvd_left h2 b) (dvd_mul_of_dvd_left h1 (derivative b))

lemma coprime_gcd_deriv {k : Type*} [Field k] {p q : k[X]} (hpq : IsCoprime p q) :
    IsCoprime (EuclideanDomain.gcd p (derivative p)) (EuclideanDomain.gcd q (derivative q)) := by
  exact hpq.of_isCoprime_of_dvd_left (EuclideanDomain.gcd_dvd_left _ _)
    |>.of_isCoprime_of_dvd_right (EuclideanDomain.gcd_dvd_left _ _)

lemma coprime_add_left {k : Type*} [CommRing k] {a b c : k[X]} (hab : IsCoprime a b) (h : a + b = c) :
    IsCoprime a c := by
  rcases hab with ⟨u, v, huv⟩
  refine ⟨u - v, v, ?_⟩
  rw [← h]
  linear_combination huv

lemma coprime_add_right {k : Type*} [CommRing k] {a b c : k[X]} (hab : IsCoprime a b) (h : a + b = c) :
    IsCoprime b c := by
  rcases hab with ⟨u, v, huv⟩
  refine ⟨v - u, u, ?_⟩
  rw [← h]
  linear_combination huv

lemma natDegree_derivative_add_le {k : Type*} [Field k] (a b : k[X]) (ha : a ≠ 0) (hb : b ≠ 0)
    (hW : derivative a * b - a * derivative b ≠ 0) :
    (derivative a * b - a * derivative b).natDegree + 1 ≤ a.natDegree + b.natDegree := by
  have h1 : (derivative a * b).natDegree + 1 ≤ a.natDegree + b.natDegree := by
    by_cases hda : derivative a = 0
    · simp only [hda, zero_mul, natDegree_zero, zero_add]
      have ha_pos : 1 ≤ a.natDegree ∨ a.natDegree = 0 := by omega
      rcases ha_pos with hge | h0
      · omega
      · -- Wait if a.natDegree = 0 and derivative a = 0 and b.natDegree = 0, then derivative b = 0 so W = 0!
        by_cases hdb : derivative b = 0
        · exfalso; apply hW; simp [hda, hdb]
        · have hbd : 1 ≤ b.natDegree := by
            by_contra hb0
            have hb_deg0 : b.natDegree = 0 := by omega
            have := natDegree_eq_zero.mp hb_deg0
            rcases this with ⟨c0, rfl⟩
            exact hdb (derivative_C)
          omega
    · have hnd : (derivative a * b).natDegree = (derivative a).natDegree + b.natDegree :=
        natDegree_mul hda hb
      have ha_ne0 : a.natDegree ≠ 0 := by
        intro h0
        rcases natDegree_eq_zero.mp h0 with ⟨c0, rfl⟩
        exact hda derivative_C
      have hdle : (derivative a).natDegree + 1 ≤ a.natDegree := by
        have := natDegree_derivative_lt ha_ne0
        omega
      omega
  have h2 : (a * derivative b).natDegree + 1 ≤ a.natDegree + b.natDegree := by
    by_cases hdb : derivative b = 0
    · simp only [hdb, mul_zero, natDegree_zero, zero_add]
      by_cases hda : derivative a = 0
      · exfalso; apply hW; simp [hda, hdb]
      · have had : 1 ≤ a.natDegree := by
          by_contra ha0
          have ha_deg0 : a.natDegree = 0 := by omega
          rcases natDegree_eq_zero.mp ha_deg0 with ⟨c0, rfl⟩
          exact hda derivative_C
        omega
    · have hnd : (a * derivative b).natDegree = a.natDegree + (derivative b).natDegree :=
        natDegree_mul ha hdb
      have hb_ne0 : b.natDegree ≠ 0 := by
        intro h0
        rcases natDegree_eq_zero.mp h0 with ⟨c0, rfl⟩
        exact hdb derivative_C
      have hdle : (derivative b).natDegree + 1 ≤ b.natDegree := by
        have := natDegree_derivative_lt hb_ne0
        omega
      omega
  have hsub := natDegree_sub_le (derivative a * b) (a * derivative b)
  omega

/-- **Full Mason-Stothers Theorem (`polynomial_abc`):**
    If `a + b = c` for nonzero coprime polynomials `a, b, c : k[X]` over a field `k`
    with nonzero Wronskian `a' * b - a * b' != 0`, then:
      `max(deg a, deg b, deg c) + 1 ≤ radDeg a + radDeg b + radDeg c`. -/
theorem mason_stothers {k : Type*} [Field k] (a b c : k[X])
    (ha : a ≠ 0) (hb : b ≠ 0) (hc : c ≠ 0) (hab : IsCoprime a b) (h : a + b = c)
    (hW : derivative a * b - a * derivative b ≠ 0) :
    max (max a.natDegree b.natDegree) c.natDegree + 1 ≤ radDeg a + radDeg b + radDeg c := by
  set ga : k[X] := EuclideanDomain.gcd a (derivative a)
  set gb : k[X] := EuclideanDomain.gcd b (derivative b)
  set gc : k[X] := EuclideanDomain.gcd c (derivative c)
  set W : k[X] := derivative a * b - a * derivative b
  have hga_ne : ga ≠ 0 := by
    intro h0
    have hd : ga ∣ a := EuclideanDomain.gcd_dvd_left _ _
    rw [h0, zero_dvd_iff] at hd
    exact ha hd
  have hgb_ne : gb ≠ 0 := by
    intro h0
    have hd : gb ∣ b := EuclideanDomain.gcd_dvd_left _ _
    rw [h0, zero_dvd_iff] at hd
    exact hb hd
  have hgc_ne : gc ≠ 0 := by
    intro h0
    have hd : gc ∣ c := EuclideanDomain.gcd_dvd_left _ _
    rw [h0, zero_dvd_iff] at hd
    exact hc hd
  have hac : IsCoprime a c := coprime_add_left hab h
  have hbc : IsCoprime b c := coprime_add_right hab h
  have hcab : IsCoprime ga gb := coprime_gcd_deriv hab
  have hcac : IsCoprime ga gc := coprime_gcd_deriv hac
  have hcbc : IsCoprime gb gc := coprime_gcd_deriv hbc
  have hd_ab : ga * gb ∣ W := hcab.mul_dvd (gcd_deriv_dvd_wronskian_left a b) (gcd_deriv_dvd_wronskian_right a b)
  have hcab_c : IsCoprime (ga * gb) gc := hcac.mul_left hcbc
  have hd_abc : ga * gb * gc ∣ W := hcab_c.mul_dvd hd_ab (gcd_deriv_dvd_wronskian_c a b c h)
  have hdeg_div : (ga * gb * gc).natDegree ≤ W.natDegree := natDegree_le_of_dvd hd_abc hW
  have hdeg_prod : (ga * gb * gc).natDegree = ga.natDegree + gb.natDegree + gc.natDegree := by
    have hgab_ne : ga * gb ≠ 0 := mul_ne_zero hga_ne hgb_ne
    rw [natDegree_mul hgab_ne hgc_ne, natDegree_mul hga_ne hgb_ne]
  have hga_le : ga.natDegree ≤ a.natDegree := natDegree_le_of_dvd (EuclideanDomain.gcd_dvd_left _ _) ha
  have hgb_le : gb.natDegree ≤ b.natDegree := natDegree_le_of_dvd (EuclideanDomain.gcd_dvd_left _ _) hb
  have hgc_le : gc.natDegree ≤ c.natDegree := natDegree_le_of_dvd (EuclideanDomain.gcd_dvd_left _ _) hc
  have hW_ab : W.natDegree + 1 ≤ a.natDegree + b.natDegree := natDegree_derivative_add_le a b ha hb hW
  have hW_cb : W.natDegree + 1 ≤ c.natDegree + b.natDegree := by
    have hWcb : W = derivative c * b - c * derivative b := wronskian_eq_cb a b c h
    rw [hWcb]
    apply natDegree_derivative_add_le c b hc hb
    rwa [← hWcb]
  have hW_ac : W.natDegree + 1 ≤ a.natDegree + c.natDegree := by
    have hWac : W = derivative a * c - a * derivative c := wronskian_eq_ac a b c h
    rw [hWac]
    apply natDegree_derivative_add_le a c ha hc
    rwa [← hWac]
  have hrad_a : radDeg a = a.natDegree - ga.natDegree := rfl
  have hrad_b : radDeg b = b.natDegree - gb.natDegree := rfl
  have hrad_c : radDeg c = c.natDegree - gc.natDegree := rfl
  rw [hrad_a, hrad_b, hrad_c]
  omega

end

end GenesisMasonStothers

#print axioms GenesisMasonStothers.mason_stothers
