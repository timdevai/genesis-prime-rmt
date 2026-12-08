"""Unit tests for GENESIS statistical validation and anti-overfitting primitives."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from genesis.validation import (
    benjamini_hochberg_fdr,
    block_bootstrap_pvalue,
    deflated_sharpe_ratio,
    probability_of_backtest_overfitting,
)


def test_dsr_penalizes_multiple_trials():
    rng = np.random.default_rng(7)
    r = rng.normal(0.0005, 0.01, size=500)
    res_1 = deflated_sharpe_ratio(r, n_trials=1)
    res_500 = deflated_sharpe_ratio(r, n_trials=500)
    assert res_1.dsr > res_500.dsr
    assert 0.0 <= res_500.dsr <= 1.0


def test_pbo_detects_pure_noise():
    rng = np.random.default_rng(123)
    noise_matrix = rng.normal(0.0, 0.01, size=(400, 20))
    pbo, logits = probability_of_backtest_overfitting(noise_matrix, n_splits=8)
    assert 0.25 <= pbo <= 0.85
    assert logits.size == 70


def test_block_bootstrap_and_fdr():
    rng = np.random.default_rng(99)
    strong = rng.normal(0.005, 0.01, size=300)
    noise = rng.normal(0.0, 0.01, size=300)
    p_strong = block_bootstrap_pvalue(strong, block_len=5, n_boot=500, seed=1)
    p_noise = block_bootstrap_pvalue(noise, block_len=5, n_boot=500, seed=1)
    assert p_strong < 0.02
    assert p_noise > 0.05
    rej, q = benjamini_hochberg_fdr([p_strong, p_noise], alpha=0.05)
    assert bool(rej[0]) is True
    assert q[0] <= q[1]


if __name__ == "__main__":
    test_dsr_penalizes_multiple_trials()
    test_pbo_detects_pure_noise()
    test_block_bootstrap_and_fdr()
    print("ALL VALIDATION TESTS PASSED")
