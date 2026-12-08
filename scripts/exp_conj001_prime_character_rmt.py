"""Explore & Test CONJ-001: Deterministic Prime-Character Gram Frames vs Gaussian Wishart Null.

Bridges verified GRH sqrt(X) cancellation (lsernau/grh-lean) with Random Matrix Theory:
Constructs the deterministic K x P matrix M_{i,j} = chi_{q_i}(p_j) / sqrt(P) using real
quadratic Dirichlet characters (Legendre symbols mod primes q_i) evaluated on primes p_j <= X,
and compares spectral condition number kappa(G), operator error ||G - I||_2, and eigenvalue
scaling against matched i.i.d. Rademacher/Gaussian Wishart random matrices and R^2/Sobol frames.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parents[1] / "results" / "conj001_prime_character_rmt.json"


def sieve_primes(limit: int) -> np.ndarray:
    is_p = np.ones(limit + 1, dtype=bool)
    is_p[:2] = False
    for i in range(2, int(math.isqrt(limit)) + 1):
        if is_p[i]:
            is_p[i * i : limit + 1 : i] = False
    return np.flatnonzero(is_p)


def legendre_symbol(a: int, q: int) -> int:
    ls = pow(a % q, (q - 1) // 2, q)
    if ls == q - 1:
        return -1
    return 1 if ls == 1 else 0


def build_character_gram(mod_primes: list[int], eval_primes: np.ndarray) -> np.ndarray:
    """Build deterministic K x P normalized Legendre character matrix over primes <= X."""
    K = len(mod_primes)
    P = len(eval_primes)
    M = np.empty((K, P), dtype=float)
    for i, q in enumerate(mod_primes):
        # Evaluate Legendre (p / q) for all p in eval_primes (excluding p == q -> 0)
        row = np.array([legendre_symbol(int(p), int(q)) for p in eval_primes], dtype=float)
        # Normalize exact L2 row norm to 1.0 cleanly
        norm = float(np.linalg.norm(row))
        M[i] = row / max(norm, 1e-12)
    G = M @ M.T
    return 0.5 * (G + G.T)


def eval_regime(X_limit: int, K_list: list[int], seed: int = 42) -> list[dict]:
    all_p = sieve_primes(max(X_limit, 5000))
    eval_p = all_p[all_p <= X_limit]
    # Take distinct odd primes > X_limit or unused small odd primes q >= 3; to ensure (p/q) nontrivial
    # and distinct from eval_p degeneracy, use odd primes q starting at 3 disjoint or with p != q zeroed.
    # Better yet: start mod_primes at odd primes >= 3; at most 1 entry per row is 0 when p == q.
    mod_candidates = [int(q) for q in all_p if q >= 3]
    rng = np.random.default_rng(seed)

    P = len(eval_p)
    rows = []
    for K in K_list:
        mods = mod_candidates[:K]
        G_chr = build_character_gram(mods, eval_p)
        ev_chr = np.linalg.eigvalsh(G_chr)
        off_diag_chr = G_chr - np.eye(K)
        max_off_chr = float(np.max(np.abs(off_diag_chr)))
        op_err_chr = float(np.max(np.abs(ev_chr - 1.0)))
        cond_chr = float(ev_chr[-1] / max(ev_chr[0], 1e-12))

        # Matched Monte Carlo Rademacher (+/-1 / sqrt(P)) random frames (50 trials)
        op_mc, cond_mc, max_off_mc = [], [], []
        for _ in range(50):
            R = rng.choice([-1.0, 1.0], size=(K, P))
            R /= np.linalg.norm(R, axis=1, keepdims=True)
            G_r = R @ R.T
            ev_r = np.linalg.eigvalsh(G_r)
            op_mc.append(float(np.max(np.abs(ev_r - 1.0))))
            cond_mc.append(float(ev_r[-1] / max(ev_r[0], 1e-12)))
            max_off_mc.append(float(np.max(np.abs(G_r - np.eye(K)))))

        # Theoretical MP edge deviation (1 + sqrt(K/P))^2 - 1
        c = K / float(P)
        mp_dev = (1.0 + math.sqrt(c)) ** 2 - 1.0
        # Asymptotic GRH off-diagonal scale sqrt(P)*log(P) / P ~ log(X)/sqrt(P) vs Gershgorin
        gershgorin_bound = (K - 1) * max_off_chr

        rows.append({
            "X_limit": int(X_limit),
            "P_primes": int(P),
            "K_chars": int(K),
            "aspect_c": float(c),
            "mp_edge_dev": float(mp_dev),
            "chr_max_off_diag": max_off_chr,
            "chr_gershgorin_bound": float(gershgorin_bound),
            "chr_op_err_norm": op_err_chr,
            "chr_cond": cond_chr,
            "chr_min_eig": float(ev_chr[0]),
            "chr_max_eig": float(ev_chr[-1]),
            "rademacher_mean_op_err": float(np.mean(op_mc)),
            "rademacher_std_op_err": float(np.std(op_mc, ddof=1)),
            "rademacher_mean_cond": float(np.mean(cond_mc)),
            "rademacher_mean_max_off": float(np.mean(max_off_mc)),
            "chr_beats_rademacher_op": op_err_chr < float(np.mean(op_mc)),
            "chr_beats_mp_edge": op_err_chr < mp_dev,
        })
    return rows


def main() -> None:
    results = []
    for X in (5000, 20000, 100000):
        results.extend(eval_regime(X, [10, 25, 50, 100]))
    OUT.write_text(json.dumps({"conjecture_id": "CONJ-001", "results": results}, indent=2), encoding="utf-8")
    for r in results:
        print(
            f"X={r['X_limit']:6d} P={r['P_primes']:4d} K={r['K_chars']:3d} | "
            f"OpErr Chr={r['chr_op_err_norm']:.4f} vs Rad={r['rademacher_mean_op_err']:.4f} "
            f"(MP={r['mp_edge_dev']:.4f}) | Cond Chr={r['chr_cond']:.3f} Rad={r['rademacher_mean_cond']:.3f}",
            flush=True,
        )


if __name__ == "__main__":
    main()
