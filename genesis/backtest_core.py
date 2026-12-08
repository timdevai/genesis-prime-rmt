"""Canonical Self-Financing Backtest, Clean Return Alignment, and QMC Risk Engine.

Eliminates the structural simulation failure modes identified in PROJECT GENESIS:
  1. Cash-leverage / unfinanced RF phantom yield (enforces self-financing excess returns:
     r_port_excess = sum_i w_i * (r_i - r_f) - fee - borrow_cost, proved in FinanceLaws.lean).
  2. Omitted-dividend distortion when comparing price-only equity indices to T-bill yields.
  3. Holiday NaN cascades & negative-price crashes from naive log(px).diff().dropna().
  4. High-variance pseudo-random Monte Carlo simulation (provides scrambled prime-base Halton QMC).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.stats import norm, qmc


@dataclass(frozen=True)
class BacktestResult:
    net_excess_returns: np.ndarray
    gross_excess_returns: np.ndarray
    dates: pd.DatetimeIndex
    gross_sharpe: float
    net_sharpe: float
    fee_hurdle_sharpe: float
    ann_turnover: float
    ann_vol: float
    max_drawdown: float
    mean_gross_leverage: float


def compute_clean_simple_returns(
    prices: pd.DataFrame,
    max_ffill: int = 0,
    drop_negative_prev: bool = True,
) -> pd.DataFrame:
    """Compute per-asset simple returns strictly between observed bars (never injects fake weekend zeros).

    - Default `max_ffill=0` computes `(P_t / P_{prev_obs}) - 1` across each column's own observed
      non-null timestamps, preventing weekend/holiday crypto rows (e.g. BTC-USD Sat/Sun) from
      inserting artificial `0.0` return bars into equity series.
    - Masks ratio returns when `prev_close <= 0` (e.g. Apr 2020 `CL=F = -37.63`) on that asset alone.
    """
    out = pd.DataFrame(index=prices.index, columns=prices.columns, dtype=float)
    for col in prices.columns:
        s = prices[col].ffill(limit=max_ffill) if max_ffill > 0 else prices[col]
        obs = s.dropna()
        if obs.empty:
            continue
        prev = obs.shift(1)
        if drop_negative_prev:
            valid = prev > 0.0
            r = pd.Series(np.nan, index=obs.index, dtype=float)
            r.loc[valid] = (obs.loc[valid] / prev.loc[valid]) - 1.0
        else:
            r = obs.diff() / prev.abs().replace(0.0, np.nan)
        out.loc[r.index, col] = r
    return out


def compute_excess_returns(
    total_returns: pd.DataFrame,
    rf_daily: pd.Series | float = 0.0,
    price_only_cols: set[str] | None = None,
    allow_price_only: bool = False,
) -> pd.DataFrame:
    """Convert total returns to strict excess returns `r_asset - r_f`.

    Refuses to compute excess returns against a risk-free series on price-only indices unless
    explicitly overridden (`allow_price_only=True`), preventing omitted-dividend cash bias.
    """
    if price_only_cols and not allow_price_only:
        raise ValueError(
            f"Refusing to compare price-only series {sorted(price_only_cols)} against cash/RF "
            "without total-return dividend adjustment (set allow_price_only=True only for ablation)."
        )
    if isinstance(rf_daily, (int, float)):
        return total_returns.sub(float(rf_daily))
    rf_aligned = rf_daily.reindex(total_returns.index).ffill().fillna(0.0)
    return total_returns.sub(rf_aligned, axis=0)


def run_self_financing_backtest(
    excess_returns: pd.DataFrame,
    risky_weights: pd.DataFrame,
    target_vol: float | None = None,
    max_leverage: float = 2.0,
    min_leverage: float = 0.2,
    vol_lookback: int = 63,
    cost_bps: float = 10.0,
    borrow_spread_bps: float = 0.0,
    periods_per_year: float = 252.0,
) -> BacktestResult:
    """Strictly causal, self-financing backtest obeying GenesisFinanceLaws theorems.

    - Cash weight `1 - sum(w_i)` earns exact zero excess return (`w_cash * (rf - rf) = 0`),
      preventing unfinanced `lev * rf` cash-interest fabrication.
    - Never drops active dates for asset `A` merely because unheld asset `B` (`w_B == 0`) has `NaN`
      on a holiday or masked negative-price day.
    """
    # Only drop rows where ALL assets are NaN; for unheld weights (w == 0) NaN contributes 0.
    non_empty = excess_returns.dropna(how="all")
    w_raw_lag = risky_weights.reindex(non_empty.index).shift(1).fillna(0.0)
    w_raw_lag = w_raw_lag.reindex(columns=non_empty.columns, fill_value=0.0)

    # Active-bar filter: keep dates where every non-zero position has an observed return
    active_ok = (~((w_raw_lag.abs() > 1e-12) & non_empty.isna())).all(axis=1)
    aligned_rets = non_empty.loc[active_ok].fillna(0.0)
    w_lag = w_raw_lag.loc[aligned_rets.index]

    if target_vol is not None:
        raw_port = (w_lag * aligned_rets).sum(axis=1)
        est_vol = raw_port.rolling(vol_lookback).std(ddof=1) * math.sqrt(periods_per_year)
        lev = np.clip(
            target_vol / np.maximum(est_vol.shift(1), 1e-4),
            min_leverage,
            max_leverage,
        ).fillna(1.0)
        w_eff = w_lag.multiply(lev, axis=0)
    else:
        w_eff = w_lag

    gross_lev = w_eff.abs().sum(axis=1)
    to_daily = w_eff.diff().abs().sum(axis=1).fillna(0.0)

    fee_rate = cost_bps / 10000.0
    borrow_daily = np.maximum(gross_lev - 1.0, 0.0) * (borrow_spread_bps / 10000.0) / periods_per_year

    gross_r = (w_eff * aligned_rets).sum(axis=1)
    net_r = gross_r - to_daily * fee_rate - borrow_daily

    # Trim initial rolling vol warmup if vol-targeted
    start_idx = vol_lookback + 1 if target_vol is not None else 1
    g_arr = gross_r.iloc[start_idx:].values
    n_arr = net_r.iloc[start_idx:].values
    idx = aligned_rets.index[start_idx:]

    def _sr(a: np.ndarray) -> float:
        sd = float(np.std(a, ddof=1)) if len(a) > 1 else 0.0
        return float((np.mean(a) / sd) * math.sqrt(periods_per_year)) if sd > 0.0 else 0.0

    gross_vol = float(np.std(g_arr, ddof=1) * math.sqrt(periods_per_year)) if len(g_arr) > 1 else 0.0
    ann_vol = float(np.std(n_arr, ddof=1) * math.sqrt(periods_per_year)) if len(n_arr) > 1 else 0.0
    ann_to = float(to_daily.iloc[start_idx:].mean() * periods_per_year)
    fee_hurdle = float((fee_rate * ann_to) / max(gross_vol, 1e-9))

    wealth = np.cumprod(1.0 + np.clip(n_arr, -0.9999, None))
    mdd = float(np.min(wealth / np.maximum.accumulate(wealth) - 1.0)) if len(wealth) else 0.0

    return BacktestResult(
        net_excess_returns=n_arr,
        gross_excess_returns=g_arr,
        dates=idx,
        gross_sharpe=_sr(g_arr),
        net_sharpe=_sr(n_arr),
        fee_hurdle_sharpe=fee_hurdle,
        ann_turnover=ann_to,
        ann_vol=ann_vol,
        max_drawdown=mdd,
        mean_gross_leverage=float(gross_lev.iloc[start_idx:].mean()),
    )


def qmc_halton_correlated_draws(
    n_samples: int,
    cov_matrix: np.ndarray,
    seed: int = 42,
) -> np.ndarray:
    """Generate scrambled prime-base Halton QMC correlated Gaussian scenarios (`N x d`).

    Uses coprime prime bases for low-discrepancy O((log N)^d / N) integration (HYP-029).
    """
    cov = np.asarray(cov_matrix, dtype=float)
    cov = 0.5 * (cov + cov.T)
    d = cov.shape[0]
    sampler = qmc.Halton(d=d, scramble=True, seed=seed)
    u = np.clip(sampler.random(n=n_samples), 1e-12, 1.0 - 1e-12)
    z = norm.ppf(u)
    chol = np.linalg.cholesky(cov + 1e-12 * np.eye(d))
    return z @ chol.T
