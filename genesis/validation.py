"""Statistical anti-overfitting and validation primitives for PROJECT GENESIS.

Implements:
- Deflated Sharpe Ratio (DSR, Bailey & Lopez de Prado 2014)
- Probability of Backtest Overfitting (PBO via Combinatorial Symmetric CV, Bailey et al. 2016)
- Circular block-bootstrap p-value for time-series returns
- Benjamini-Hochberg FDR multiple-testing adjustment
"""
from __future__ import annotations

import itertools
import math
from dataclasses import dataclass
from typing import Iterable, Sequence

import numpy as np
from scipy import stats


@dataclass(frozen=True)
class DSRResult:
    sharpe_annual: float
    sharpe_raw: float
    sr_benchmark: float
    dsr: float
    skewness: float
    kurtosis: float
    n_obs: int
    n_trials: int


def annualized_sharpe(returns: np.ndarray, periods_per_year: float = 252.0) -> float:
    r = np.asarray(returns, dtype=float)
    r = r[np.isfinite(r)]
    if r.size < 2:
        return 0.0
    sd = np.std(r, ddof=1)
    if sd <= 0.0:
        return 0.0
    return float((np.mean(r) / sd) * math.sqrt(periods_per_year))


def deflated_sharpe_ratio(
    returns: Sequence[float] | np.ndarray,
    n_trials: int = 1,
    var_trials_sr: float | None = None,
    periods_per_year: float = 252.0,
) -> DSRResult:
    """Compute non-annualized and annualized Sharpe plus Deflated Sharpe Ratio (DSR).

    If var_trials_sr is not supplied, estimates expected maximum Sharpe under
    n_trials independent standard-normal trials using the Euler-Mascheroni Gumbel approx.
    """
    r = np.asarray(returns, dtype=float)
    r = r[np.isfinite(r)]
    n = r.size
    if n < 10 or np.std(r, ddof=1) == 0.0:
        return DSRResult(0.0, 0.0, 0.0, 0.0, 0.0, 3.0, n, max(1, n_trials))

    sr = float(np.mean(r) / np.std(r, ddof=1))
    sr_ann = float(sr * math.sqrt(periods_per_year))
    skew = float(stats.skew(r, bias=False))
    kurt = float(stats.kurtosis(r, fisher=False, bias=False))

    if n_trials <= 1:
        sr0 = 0.0
    else:
        euler_gamma = 0.5772156649015329
        z1 = stats.norm.ppf(1.0 - 1.0 / n_trials)
        z2 = stats.norm.ppf(1.0 - 1.0 / (n_trials * math.e))
        std_sr = math.sqrt(var_trials_sr) if var_trials_sr is not None else (1.0 / math.sqrt(n - 1))
        sr0 = std_sr * ((1.0 - euler_gamma) * z1 + euler_gamma * z2)

    denom_sq = 1.0 - skew * sr + ((kurt - 1.0) / 4.0) * (sr ** 2)
    if denom_sq <= 0.0:
        return DSRResult(sr_ann, sr, sr0, 0.0, skew, kurt, n, n_trials)

    z_stat = ((sr - sr0) * math.sqrt(n - 1)) / math.sqrt(denom_sq)
    dsr_val = float(stats.norm.cdf(z_stat))
    return DSRResult(sr_ann, sr, float(sr0), dsr_val, skew, kurt, n, max(1, n_trials))


def probability_of_backtest_overfitting(
    perf_matrix: np.ndarray,
    n_splits: int = 8,
) -> tuple[float, np.ndarray]:
    """Estimate PBO via Combinatorially Symmetric Cross-Validation (CSCV).

    perf_matrix: shape (T, M) of per-period returns across T bars and M strategy configs.
    n_splits: even integer S (e.g., 8 -> C(8,4)=70 combinations).
    Returns (pbo, logits_array).
    """
    X = np.asarray(perf_matrix, dtype=float)
    if X.ndim != 2 or n_splits < 4 or n_splits % 2 != 0:
        raise ValueError("perf_matrix must be 2D and n_splits must be an even integer >= 4.")
    T, M = X.shape
    if M < 2 or T < n_splits * 2:
        raise ValueError("Insufficient observations or strategies for CSCV.")

    chunks = np.array_split(X, n_splits, axis=0)
    half = n_splits // 2
    logits = []

    for is_idx in itertools.combinations(range(n_splits), half):
        oos_idx = [i for i in range(n_splits) if i not in is_idx]
        is_data = np.vstack([chunks[i] for i in is_idx])
        oos_data = np.vstack([chunks[i] for i in oos_idx])

        is_sd = np.std(is_data, axis=0, ddof=1)
        oos_sd = np.std(oos_data, axis=0, ddof=1)
        is_sr = np.where(is_sd > 0, np.mean(is_data, axis=0) / is_sd, -np.inf)
        oos_sr = np.where(oos_sd > 0, np.mean(oos_data, axis=0) / oos_sd, -np.inf)

        best_cfg = int(np.argmax(is_sr))
        rank = float(stats.rankdata(oos_sr, method="average")[best_cfg])
        w = rank / (M + 1.0)
        w = min(max(w, 1e-6), 1.0 - 1e-6)
        logits.append(math.log(w / (1.0 - w)))

    logits_arr = np.asarray(logits, dtype=float)
    pbo = float(np.mean(logits_arr <= 0.0))
    return pbo, logits_arr


def block_bootstrap_pvalue(
    returns: Sequence[float] | np.ndarray,
    block_len: int = 5,
    n_boot: int = 2000,
    seed: int = 42,
) -> float:
    """One-sided circular block-bootstrap p-value testing H0: mean <= 0."""
    r = np.asarray(returns, dtype=float)
    r = r[np.isfinite(r)]
    n = r.size
    if n < block_len or block_len < 1:
        return 1.0
    obs_mean = float(np.mean(r))
    centered = r - obs_mean
    rng = np.random.default_rng(seed)
    n_blocks = int(math.ceil(n / block_len))
    starts = rng.integers(0, n, size=(n_boot, n_blocks))

    boot_means = np.empty(n_boot, dtype=float)
    idx_offsets = np.arange(block_len)
    for b in range(n_boot):
        idxs = (starts[b][:, None] + idx_offsets[None, :]).ravel()[:n] % n
        boot_means[b] = np.mean(centered[idxs])

    return float((np.sum(boot_means >= obs_mean) + 1.0) / (n_boot + 1.0))


def benjamini_hochberg_fdr(p_values: Iterable[float], alpha: float = 0.05) -> tuple[np.ndarray, np.ndarray]:
    """Return (rejected_mask, adjusted_q_values) via Benjamini-Hochberg step-up."""
    p = np.asarray(list(p_values), dtype=float)
    m = p.size
    if m == 0:
        return np.array([], dtype=bool), np.array([], dtype=float)
    order = np.argsort(p)
    ranked_p = p[order]
    q_ranked = ranked_p * m / np.arange(1, m + 1)
    q_ranked = np.minimum.accumulate(q_ranked[::-1])[::-1]
    q_ranked = np.clip(q_ranked, 0.0, 1.0)

    q_vals = np.empty(m, dtype=float)
    q_vals[order] = q_ranked
    return q_vals <= alpha, q_vals
