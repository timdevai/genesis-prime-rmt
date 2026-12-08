"""Covariance estimation helpers: QIS_2022, standardized LW_Corr, and analytical GMVP."""
from __future__ import annotations

import numpy as np
from sklearn.covariance import LedoitWolf


def unit_diag_corr(M: np.ndarray) -> np.ndarray:
    M = 0.5 * (M + M.T)
    d = np.sqrt(np.maximum(np.diag(M), 1e-12))
    C = M / np.outer(d, d)
    C = 0.5 * (C + C.T)
    np.fill_diagonal(C, 1.0)
    return C


def lw_corr_cov(window_returns: np.ndarray) -> np.ndarray:
    sd = np.maximum(np.std(window_returns, axis=0, ddof=1), 1e-12)
    Z = (window_returns - np.mean(window_returns, axis=0)) / sd
    c_lw = LedoitWolf(assume_centered=False).fit(Z).covariance_
    D = np.diag(sd)
    return 0.5 * (D @ c_lw @ D + (D @ c_lw @ D).T)


def gmvp_weights(cov: np.ndarray) -> np.ndarray:
    n = cov.shape[0]
    cov_reg = cov + 1e-7 * np.trace(cov) / n * np.eye(n)
    w = np.linalg.solve(cov_reg, np.ones(n))
    return w / np.sum(w)


def qis_2022_corr_cov(win: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Ledoit & Wolf (2022) Quadratic-Inverse Shrinkage applied on standardized correlation."""
    N_obs, p = win.shape
    sd = np.maximum(np.std(win, axis=0, ddof=1), 1e-12)
    Z = (win - np.mean(win, axis=0, keepdims=True)) / sd
    n = max(N_obs - 1, 1)
    c = p / float(n)
    sample = (Z.T @ Z) / float(n)
    sample = 0.5 * (sample + sample.T)

    lam, u = np.linalg.eigh(sample)
    lam = np.maximum(lam.real, 1e-10)
    u = u.real
    isort = np.argsort(lam)
    lam = lam[isort]
    u = u[:, isort]

    h = (min(c ** 2, 1.0 / max(c ** 2, 1e-12)) ** 0.35) / (float(p) ** 0.35)
    start_idx = max(0, p - n)
    invlam = 1.0 / lam[start_idx:p]
    Lj = np.tile(invlam, (len(invlam), 1))
    Lj_i = Lj - Lj.T
    denom = np.maximum(Lj_i ** 2 + (h ** 2) * (Lj ** 2), 1e-18)
    theta = np.mean(Lj * Lj_i / denom, axis=1)
    htheta = np.mean(Lj * (h * Lj) / denom, axis=1)
    atheta2 = theta ** 2 + htheta ** 2

    if p <= n:
        delta = 1.0 / np.maximum(
            ((1.0 - c) ** 2) * invlam + 2.0 * c * (1.0 - c) * invlam * theta + (c ** 2) * invlam * atheta2,
            1e-12,
        )
    else:
        delta0 = 1.0 / max((c - 1.0) * float(np.mean(invlam)), 1e-12)
        delta = np.concatenate([np.full(p - n, delta0), 1.0 / np.maximum(invlam * atheta2, 1e-12)])

    delta_qis = delta * (np.sum(lam) / max(float(np.sum(delta)), 1e-12))
    C_qis = unit_diag_corr((u * delta_qis) @ u.T)
    D = np.diag(sd)
    cov_qis = 0.5 * (D @ C_qis @ D + (D @ C_qis @ D).T)
    return cov_qis, C_qis
