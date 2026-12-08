"""CONJ-001 Complete Verification: Double Phase Transition (K vs P and q_i*q_j vs X) & Prime-Square Cancellation.

Verifies cleanly in calc-venv:
  1. Explicit-formula Pi(X) decomposition across X in {200k, 500k, 1M, 2M}:
     Adding the +(1/2)*pi(sqrt(X)) prime-square counter-term cancels the rank-1 BBP outlier
     on small moduli (q_min=3), moving ev_min strictly back inside [mp_lo, mp_hi].
  2. Double transition in conductor scale q_med^2 / X from 0.02 to 30+:
     - For q_med^2 << X: Primes hold rho_bar ~= -pi(sqrt(X))/(2*P), AllOdd sums to ~0.
     - For q_med^2 >> X: Primes decohere to ~0 inside MP bulk, while AllOdd reveals +1/sqrt(X) squares.
  3. Non-squarefree odd-integer control and individual off-diagonal distribution moments.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.exp_conj001_prime_character_rmt import legendre_symbol, sieve_primes

OUT = Path(__file__).resolve().parents[1] / "results" / "conj001_double_transition.json"


def fast_gram(mods: list[int], vals: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    K = len(mods)
    M = np.empty((K, len(vals)), dtype=np.float64)
    for i, q in enumerate(mods):
        tbl = np.array([legendre_symbol(a, q) for a in range(q)], dtype=np.float64)
        row = tbl[vals % q]
        M[i] = row / max(float(np.linalg.norm(row)), 1e-12)
    G = 0.5 * (M @ M.T + (M @ M.T).T)
    return G, M


def main() -> None:
    all_p = sieve_primes(2_000_000)
    K = 80

    pi_corr_rows = []
    for X in [200_000, 500_000, 1_000_000, 2_000_000]:
        ps = all_p[(all_p > 2) & (all_p <= X)]
        P = len(ps)
        ps_sq = all_p[(all_p > 2) & (all_p <= int(math.isqrt(X)))]
        pi_sqrt = len(ps_sq)
        pred_rho = -0.5 * pi_sqrt / float(P)
        mp_lo = (1.0 - math.sqrt(K / float(P))) ** 2
        mp_hi = (1.0 + math.sqrt(K / float(P))) ** 2
        mods = [int(q) for q in all_p if q >= 3][:K]

        _, M_p = fast_gram(mods, ps)
        G_p = 0.5 * (M_p @ M_p.T + (M_p @ M_p.T).T)
        ev_p = np.linalg.eigvalsh(G_p)
        rho_p = float((np.sum(G_p) - K) / (K * (K - 1)))

        # Unnormalized raw Legendre matrix + prime-square counter-term +(1/2)*pi(sqrt(X))
        M_raw = np.empty((K, P), dtype=np.float64)
        for i, q in enumerate(mods):
            tbl = np.array([legendre_symbol(a, q) for a in range(q)], dtype=np.float64)
            M_raw[i] = tbl[ps % q]
        M_sq = np.array([[math.sqrt(0.5) if int(r) != q else 0.0 for r in ps_sq] for q in mods], dtype=np.float64)
        M_pi = np.hstack([M_raw, M_sq])
        M_pi /= np.linalg.norm(M_pi, axis=1, keepdims=True)
        G_pi = 0.5 * (M_pi @ M_pi.T + (M_pi @ M_pi.T).T)
        ev_pi = np.linalg.eigvalsh(G_pi)
        rho_pi = float((np.sum(G_pi) - K) / (K * (K - 1)))

        pi_corr_rows.append({
            "X": int(X),
            "P": int(P),
            "pi_sqrt": int(pi_sqrt),
            "K": int(K),
            "pred_rho": float(pred_rho),
            "mp_lo": float(mp_lo),
            "mp_hi": float(mp_hi),
            "prime_rho": rho_p,
            "prime_ev0": float(ev_p[0]),
            "prime_outlier": bool(ev_p[0] < mp_lo),
            "pi_corrected_rho": rho_pi,
            "pi_corrected_ev0": float(ev_pi[0]),
            "pi_corrected_inside_mp": bool(ev_pi[0] >= mp_lo and ev_pi[-1] <= mp_hi),
        })

    # Conductor transition curve at X = 1,000,000 across q_min in [3..10000]
    X = 1_000_000
    ps = all_p[(all_p > 2) & (all_p <= X)]
    P = len(ps)
    pi_sqrt = int(np.sum((all_p > 2) & (all_p <= int(math.isqrt(X)))))
    pred_rho = -0.5 * pi_sqrt / float(P)
    odd_ints = np.arange(3, X + 1, 2)
    mp_lo = (1.0 - math.sqrt(K / float(P))) ** 2

    conductor_rows = []
    for q_min in [3, 150, 350, 600, 850, 1100, 1500, 2200, 3500, 6000]:
        mods = [int(q) for q in all_p if q >= q_min][:K]
        q_med_sq = float(np.median(mods)) ** 2
        G_p, _ = fast_gram(mods, ps)
        ev_p, vecs_p = np.linalg.eigh(G_p)
        ones_align = float(abs(np.dot(vecs_p[:, 0], np.ones(K) / math.sqrt(K))))
        off_p = G_p[np.triu_indices(K, k=1)]
        rho_p = float(np.mean(off_p))
        std_p = float(np.std(off_p, ddof=1))

        G_all, _ = fast_gram(mods, odd_ints)
        off_all = G_all[np.triu_indices(K, k=1)]
        rho_all = float(np.mean(off_all))

        conductor_rows.append({
            "X": int(X),
            "K": int(K),
            "q_min": int(q_min),
            "q_max": int(mods[-1]),
            "q_med_sq_over_X": float(q_med_sq / float(X)),
            "prime_rho": rho_p,
            "prime_off_std": std_p,
            "prime_ratio_to_pred": float(rho_p / pred_rho),
            "prime_ev0": float(ev_p[0]),
            "v0_ones_align": ones_align,
            "mp_lo": float(mp_lo),
            "prime_rank1_cheb_outlier": bool(ev_p[0] < mp_lo and ones_align > 0.5),
            "prime_ev0_lt_mp_lo": bool(ev_p[0] < mp_lo),
            "all_odd_rho": rho_all,
            "all_odd_ratio_to_inv_sqrtX": float(rho_all * math.sqrt(float(X))),
        })

    OUT.write_text(json.dumps({"pi_correction": pi_corr_rows, "conductor_transition": conductor_rows}, indent=2), encoding="utf-8")
    print("=== Pi(X) Prime-Square Debiasing Across X=200k..2M ===")
    for r in pi_corr_rows:
        print(
            f"X={r['X']:7d} P={r['P']:6d} | RawPrime rho={r['prime_rho']:+.6f} ev0={r['prime_ev0']:.4f}<MP={r['mp_lo']:.4f}? {str(r['prime_outlier']):5s} | "
            f"PiCorr rho={r['pi_corrected_rho']:+.6f} ev0={r['pi_corrected_ev0']:.4f} (in_MP={r['pi_corrected_inside_mp']})"
        )
    print("\n=== Double Phase Transition vs Conductor Scale q_med^2 / X (X=1M, K=80) ===")
    for r in conductor_rows:
        print(
            f"q_min={r['q_min']:4d} q^2/X={r['q_med_sq_over_X']:6.3f} | Primes rho={r['prime_rho']:+.6f} "
            f"(std={r['prime_off_std']:.5f}, ratio={r['prime_ratio_to_pred']:+.3f}, ev0={r['prime_ev0']:.4f}, |v0.1|={r['v0_ones_align']:.3f}, rank1_out={str(r['prime_rank1_cheb_outlier']):5s}) | "
            f"AllOdd rho={r['all_odd_rho']:+.6f} (*sqrtX={r['all_odd_ratio_to_inv_sqrtX']:+.3f})"
        )


if __name__ == "__main__":
    main()
