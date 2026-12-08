"""Unit tests for QIS_2022 + Low-Discrepancy QMC Portfolio Risk & Basket Option Engine."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from genesis.risk_qmc_engine import (
    compute_portfolio_tail_risk,
    generate_qmc_normal_scenarios,
    price_basket_call_qmc,
    run_live_snapshot_demo,
)


def test_qis_condition_number_beats_sample_on_short_window():
    """With T=35 observations across d=10 assets, sample cov is ill-conditioned; QIS cuts kappa cleanly."""
    rng = np.random.default_rng(101)
    idx = pd.date_range("2025-01-01", periods=40, freq="B")
    mkt = rng.normal(0.0, 0.01, size=(40, 1))
    rets = pd.DataFrame(0.6 * mkt + rng.normal(0.0, 0.008, size=(40, 10)), index=idx, columns=[f"A{i}" for i in range(10)])
    rep = compute_portfolio_tail_risk(rets, lookback=40, horizon_days=21, n_samples=4096, method="sobol")
    assert rep.cond_qis < rep.cond_sample
    assert rep.cvar_99 >= rep.var_99 >= rep.cvar_95 >= rep.var_95 > 0.0


def test_halton_and_sobol_qmc_beat_mc_rmse():
    """Verify QMC option pricer achieves multi-fold RMSE reduction vs Pseudo-MC on a 4-asset basket."""
    spots = np.array([100.0, 120.0, 80.0, 150.0])
    w = np.full(4, 0.25)
    cov = np.array([
        [0.04, 0.015, 0.01, 0.005],
        [0.015, 0.05, 0.012, 0.008],
        [0.01, 0.012, 0.03, 0.006],
        [0.005, 0.008, 0.006, 0.06],
    ])
    strike = float(spots @ w)
    rep = price_basket_call_qmc(spots, w, cov, strike=strike, maturity_years=0.5, rate=0.04, n_samples=2048, n_mc_seeds=12)
    # Halton QMC error must be strictly well below Pseudo-MC RMSE
    assert rep.halton_rmse_vs_sobol_ref < rep.mc_rmse_vs_sobol_ref / 3.0
    # Finite-difference deltas for long call on positive basket weights sum cleanly near discounted delta (~0.1-0.3 per weight)
    for val in rep.sobol_deltas.values():
        assert 0.0 < val < 0.30


def test_live_etf11_snapshot_runs_cleanly():
    snap = run_live_snapshot_demo()
    opt = snap["basket_option_3m_atm"]
    assert opt["mc_to_halton_rmse_ratio"] > 5.0
    assert snap["ew_risk"]["cond_qis"] <= snap["ew_risk"]["cond_sample"] + 1e-6
    # True long-only QIS GMVP must materially cut annual vol below equal-weight (~0.087 -> ~0.015)
    assert snap["qis_gmvp_risk"]["ann_vol_qis"] < snap["ew_risk"]["ann_vol_qis"] * 0.5


def test_weights_preserved_and_exact_bs_1d():
    """Verify partial-cash & long/short weights are never blown up and 1D BS matches closed form."""
    from scipy.stats import norm
    idx = pd.date_range("2025-01-01", periods=100, freq="B")
    rng = np.random.default_rng(7)
    rets = pd.DataFrame(rng.normal(0.0, 0.01, size=(100, 4)), index=idx, columns=["A", "B", "C", "D"])
    rep_half = compute_portfolio_tail_risk(rets, weights=np.array([0.5, 0.0, 0.0, 0.0]), lookback=100, horizon_days=21, n_samples=4096)
    rep_ls = compute_portfolio_tail_risk(rets, weights=np.array([0.6, -0.5, 0.0, 0.0]), lookback=100, horizon_days=21, n_samples=4096)
    rep_gmvp = compute_portfolio_tail_risk(rets, weights=None, lookback=100, horizon_days=21, n_samples=4096)
    assert np.allclose(rep_half.weights, [0.5, 0.0, 0.0, 0.0])
    assert np.allclose(rep_ls.weights, [0.6, -0.5, 0.0, 0.0])
    assert np.all(rep_gmvp.weights >= -1e-9) and math.isclose(np.sum(rep_gmvp.weights), 1.0, rel_tol=1e-6)

    # Exact 1D Black-Scholes match (S=100, K=100, T=0.25, r=0.04, vol=0.20)
    S, K, T, r, sig = 100.0, 100.0, 0.25, 0.04, 0.20
    d1 = (math.log(S / K) + (r + 0.5 * sig * sig) * T) / (sig * math.sqrt(T))
    d2 = d1 - sig * math.sqrt(T)
    bs_price = S * norm.cdf(d1) - K * math.exp(-r * T) * norm.cdf(d2)
    bs_delta = float(norm.cdf(d1))
    qmc_1d = price_basket_call_qmc(np.array([S]), np.array([1.0]), np.array([[sig * sig]]), strike=K, maturity_years=T, rate=r, n_samples=16384, n_mc_seeds=8)
    assert abs(qmc_1d.sobol_price - bs_price) < 1e-3
    assert abs(qmc_1d.sobol_deltas["A0"] - bs_delta) < 1e-4


if __name__ == "__main__":
    test_qis_condition_number_beats_sample_on_short_window()
    test_halton_and_sobol_qmc_beat_mc_rmse()
    test_weights_preserved_and_exact_bs_1d()
    test_live_etf11_snapshot_runs_cleanly()
    print("ALL RISK QMC ENGINE TESTS PASSED")
