"""Tests for canonical self-financing backtest core matching GenesisFinanceLaws axioms."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from genesis.backtest_core import (
    compute_clean_simple_returns,
    compute_excess_returns,
    qmc_halton_correlated_draws,
    run_self_financing_backtest,
)


def test_self_financing_zero_risky_zero_excess_despite_leverage():
    """Directly mirrors FinanceLaws.unfinanced_leverage_rf_artifact: cash leverage yields ZERO excess return."""
    dates = pd.date_range("2020-01-01", periods=300, freq="B")
    rng = np.random.default_rng(11)
    tot_rets = pd.DataFrame(
        {"SPX": rng.normal(0.0004, 0.01, len(dates)) + 0.0003},
        index=dates,
    )
    rf = pd.Series(0.0003, index=dates)  # 7.5% annualized cash rate
    ex_rets = compute_excess_returns(tot_rets, rf_daily=rf)

    # Hold 0% equity (100% cash) with vol targeting active -> must have 0 excess return, never 2x * rf
    w_zero = pd.DataFrame({"SPX": np.zeros(len(dates))}, index=dates)
    res = run_self_financing_backtest(ex_rets, w_zero, target_vol=0.12, cost_bps=10.0)
    assert np.allclose(res.net_excess_returns, 0.0, atol=1e-15)
    assert res.net_sharpe == 0.0


def test_price_only_guardrail_blocks_unadjusted_cash_comparison():
    dates = pd.date_range("2020-01-01", periods=10, freq="B")
    r = pd.DataFrame({"^GSPC": np.zeros(10)}, index=dates)
    try:
        compute_excess_returns(r, rf_daily=0.0002, price_only_cols={"^GSPC"})
        raise AssertionError("Expected ValueError for price-only series")
    except ValueError as exc:
        assert "price-only series" in str(exc)


def test_negative_oil_and_holiday_nan_isolation():
    """Verify per-asset returns never inject fake weekend zeros and unheld NaN columns never drop SPY bars."""
    # Include a Sat/Sun crypto pair of NaN rows for SPY
    dates = pd.DatetimeIndex([
        "2020-04-15", "2020-04-16", "2020-04-17",
        "2020-04-18", "2020-04-19",  # Sat/Sun crypto-only rows
        "2020-04-20", "2020-04-21", "2020-04-22",
    ])
    px = pd.DataFrame({
        "SPY": [280.0, 282.0, 281.0, np.nan, np.nan, 283.0, 285.0, 288.0],
        "FOREIGN": [100.0, np.nan, np.nan, np.nan, np.nan, 102.0, 103.0, 104.0],
        "OIL": [20.0, 18.0, 15.0, np.nan, np.nan, -37.63, 10.0, 12.0],
    }, index=dates)
    rets = compute_clean_simple_returns(px, max_ffill=0)
    # SPY must keep strictly its 5 real consecutive trading returns (NEVER 0.0 on Sat/Sun!)
    assert rets["SPY"].notna().sum() == 5
    assert math.isclose(rets["SPY"].loc["2020-04-20"], 283.0 / 281.0 - 1.0, rel_tol=1e-12)
    assert math.isclose(rets["SPY"].iloc[-1], 288.0 / 285.0 - 1.0, rel_tol=1e-12)
    assert pd.isna(rets["SPY"].loc["2020-04-18"])
    # Negative prev close on OIL masks 2020-04-21 ratio cleanly without dropping SPY in 100% SPY portfolio
    assert pd.isna(rets["OIL"].loc["2020-04-21"])
    w_spy_only = pd.DataFrame({"SPY": 1.0, "FOREIGN": 0.0, "OIL": 0.0}, index=dates)
    res = run_self_financing_backtest(rets, w_spy_only, target_vol=None, cost_bps=0.0)
    # First return bar 2020-04-16 is kept + 2020-04-17, 20, 21, 22 = 4 active bars after shift(1) & start_idx=1
    assert "2020-04-20" in res.dates.strftime("%Y-%m-%d")
    assert "2020-04-21" in res.dates.strftime("%Y-%m-%d")
    assert len(res.net_excess_returns) == 4


def test_turnover_fee_hurdle_identity():
    """Verifies exact excess mean identity: (mean(gross) - mean(net)) / gross_vol == fee_hurdle_sharpe."""
    dates = pd.date_range("2021-01-01", periods=400, freq="B")
    rng = np.random.default_rng(77)
    ex = pd.DataFrame({"A": rng.normal(0.0005, 0.01, len(dates)), "B": rng.normal(0.0004, 0.012, len(dates))}, index=dates)
    w = pd.DataFrame({"A": np.where(np.arange(len(dates)) % 5 == 0, 0.8, 0.2), "B": 0.3}, index=dates)
    res = run_self_financing_backtest(ex, w, target_vol=None, cost_bps=10.0)
    gross_vol = float(np.std(res.gross_excess_returns, ddof=1) * math.sqrt(252.0))
    exact_drag = float(((np.mean(res.gross_excess_returns) - np.mean(res.net_excess_returns)) * 252.0) / gross_vol)
    assert math.isclose(exact_drag, res.fee_hurdle_sharpe, rel_tol=1e-12)
    assert res.net_sharpe < res.gross_sharpe


def test_qmc_halton_matches_covariance():
    cov = np.array([[0.04, 0.015], [0.015, 0.09]])
    draws = qmc_halton_correlated_draws(4096, cov, seed=123)
    assert draws.shape == (4096, 2)
    emp_cov = np.cov(draws, rowvar=False)
    assert np.allclose(emp_cov, cov, atol=2e-3)


if __name__ == "__main__":
    test_self_financing_zero_risky_zero_excess_despite_leverage()
    test_price_only_guardrail_blocks_unadjusted_cash_comparison()
    test_negative_oil_and_holiday_nan_isolation()
    test_turnover_fee_hurdle_identity()
    test_qmc_halton_matches_covariance()
    print("ALL BACKTEST CORE TESTS PASSED")
