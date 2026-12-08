"""CONJ-001 Discovery & Adversarial Verification:
Chebyshev-Bias Rank-1 BBP Outlier Law in Prime-Character Gram Matrices.

Conjecture CONJ-001:
For K distinct odd prime moduli q_1, ..., q_K evaluated over primes p <= X (P = pi(X)),
the normalized Legendre Gram matrix G_ij(X) = (1/P) sum_{p<=X} (p/q_i)(p/q_j) exhibits:
  1. Mean off-diagonal correlation rho_bar(X) ~ -1 / sqrt(X) (specifically -pi(sqrt(X)) / (2*P)),
     absent on matched random odd-integer controls.
  2. A deterministic rank-1 BBP outlier eigenvalue lambda_min(G) dropping below the lower
     Marchenko-Pastur edge (1 - sqrt(K/P))^2 in the asymptotic conductor regime (observable
     already below K_c(X) ~ 4*log(X), e.g. K=50 at X=2M where 4*log(2e6)=58.03),
     while the remaining K-1 eigenvalues stay bounded inside the MP bulk.
Tests BOTH small primes (q=3..547) AND disjoint large primes (q in 5000..7000) plus p>2 control.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.exp_conj001_prime_character_rmt import build_character_gram, sieve_primes

OUT = Path(__file__).resolve().parents[1] / "results" / "conj001_phase_transition.json"


def main() -> None:
    all_p = sieve_primes(2_000_000)
    small_mods = [int(q) for q in all_p if q >= 3][:100]
    large_mods = [int(q) for q in all_p if q > 5000][:100]

    records = []
    for label, mods in [("small_primes_3_547", small_mods), ("large_disjoint_primes_5003_5869", large_mods)]:
        for X in [50_000, 200_000, 500_000, 1_000_000, 2_000_000]:
            # Strictly odd primes 2 < p <= X so (2/q) is excluded and only odd reciprocity runs
            ps = all_p[(all_p > 2) & (all_p <= X)]
            P = len(ps)
            sqrt_X = int(math.isqrt(X))
            pi_sqrt = int(np.sum(all_p <= sqrt_X))
            pred_rho = -0.5 * pi_sqrt / float(P)
            asymp_rho = -1.0 / math.sqrt(float(X))

            for K in [10, 25, 50, 100]:
                G = build_character_gram(mods[:K], ps)
                ev, vecs = np.linalg.eigh(G)
                off = G - np.eye(K)
                mean_off = float(np.sum(off) / (K * (K - 1)))
                mp_lo = (1.0 - math.sqrt(K / float(P))) ** 2
                mp_hi = (1.0 + math.sqrt(K / float(P))) ** 2
                ones_align = float(abs(np.dot(vecs[:, 0], np.ones(K) / math.sqrt(K))))
                records.append({
                    "mod_family": label,
                    "X": int(X),
                    "P": int(P),
                    "K": int(K),
                    "pred_rho_chebyshev": float(pred_rho),
                    "asymp_rho_inv_sqrtX": float(asymp_rho),
                    "obs_mean_off_diag": mean_off,
                    "ratio_obs_to_cheb": float(mean_off / pred_rho),
                    "ev_min": float(ev[0]),
                    "ev_second": float(ev[1]),
                    "ev_max": float(ev[-1]),
                    "mp_lo": float(mp_lo),
                    "mp_hi": float(mp_hi),
                    "ev0_below_mp_lo": bool(ev[0] < mp_lo),
                    "ev1_inside_mp_lo": bool(ev[1] >= mp_lo),
                    "evmax_inside_mp_hi": bool(ev[-1] <= mp_hi),
                    "v0_ones_alignment": ones_align,
                    "k_over_4logX": float(K / (4.0 * math.log(float(X)))),
                })

    OUT.write_text(json.dumps({"conjecture_id": "CONJ-001", "records": records}, indent=2), encoding="utf-8")
    for r in records:
        if r["K"] in (25, 100):
            print(
                f"{r['mod_family'][:14]:14s} X={r['X']:7d} K={r['K']:3d} | "
                f"rho_obs={r['obs_mean_off_diag']:+.5f} pred={r['pred_rho_chebyshev']:+.5f} (ratio={r['ratio_obs_to_cheb']:.3f}) | "
                f"ev0={r['ev_min']:.4f}<MP={r['mp_lo']:.4f}? {str(r['ev0_below_mp_lo']):5s} | "
                f"bulk_in=[{r['ev1_inside_mp_lo']},{r['evmax_inside_mp_hi']}] | v0·1={r['v0_ones_alignment']:.3f}",
                flush=True,
            )


if __name__ == "__main__":
    main()
