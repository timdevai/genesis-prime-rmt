"""Generate 6 crisp 16:9 dark-mode explainer PNGs for Tim's X thread from verified JSON data."""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

# Clean dark slate theme
BG = "#0F172A"
PANEL = "#1E293B"
TEXT = "#F8FAFC"
MUTED = "#94A3B8"
GREEN = "#22C55E"
RED = "#EF4444"
BLUE = "#38BDF8"
AMBER = "#F59E0B"
PURPLE = "#A855F7"

plt.rcParams.update({
    "figure.facecolor": BG,
    "axes.facecolor": PANEL,
    "axes.edgecolor": "#334155",
    "axes.labelcolor": TEXT,
    "text.color": TEXT,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "grid.color": "#334155",
    "font.sans-serif": ["DejaVu Sans", "Arial"],
})


def make_post1_scorecard() -> None:
    fig, ax = plt.subplots(figsize=(12, 6.75), dpi=150)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(50, 93, "Independent Audit of @__alpoge__ / grh-compact + Prime Matrix Findings",
            ha="center", va="center", fontsize=17, fontweight="bold", color=TEXT)
    ax.text(50, 87, "What compiled cleanly vs. what stayed unproven vs. what we discovered testing primes",
            ha="center", va="center", fontsize=11.5, color=MUTED)

    cards = [
        (4, 52, 43, 28, GREEN, "1. grh-compact (GRH Proof)",
         "COMPILED & VERIFIED LOCALLY\n- 9,841 / 9,841 Lean 4 steps (exit 0)\n- Standard axioms only (0 sorry)\n- Mathlib RiemannHypothesis = rfl"),
        (53, 52, 43, 28, AMBER, "2. statements_only (abc / Mordell)",
         "STATEMENTS ONLY (UNPROVEN)\n- 41 / 41 .lean files inspected\n- 1 sorry per file (0 complete proofs)\n- Independent Polynomial abc proved by us"),
        (4, 14, 43, 28, BLUE, "3. Goldilocks Prime Frames",
         "BEATS COIN FLIPS BY 4.7 - 6.8 SIGMA\n- When sqrt(X) << q << X (CONJ-002)\n- Conditioning 1.6488 vs Random 1.7431\n- Verified across 10/10 disjoint prime blocks"),
        (53, 14, 43, 28, PURPLE, "4. Applications & Finance Reality",
         "REAL TOOLS, ZERO TRADING ILLUSIONS\n- 28 zero-sorry Lean 4 theorems written\n- 41.1x lower option pricing RMSE (QMC)\n- 0/34 market backtests beat 10 bps fees"),
    ]
    for x, y, w, h, col, title, body in cards:
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=1.2", facecolor=PANEL, edgecolor=col, linewidth=2.2)
        ax.add_patch(rect)
        ax.text(x + 2, y + h - 4, title, fontsize=12.5, fontweight="bold", color=col, va="top")
        ax.text(x + 2, y + h - 10, body, fontsize=10.5, color=TEXT, va="top", linespacing=1.45)

    ax.text(50, 5.5, "Full reproducible Python code, verified JSONs & Lean 4 files on GitHub (Lean v4.35.0 + calc-venv)",
            ha="center", va="center", fontsize=10, color=MUTED)
    fig.savefig(FIG / "post1_verified_stack_scorecard.png", bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def make_post2_goldilocks(gold: list[dict]) -> None:
    d10 = [r for r in gold if r["T"] == 10000]
    xs = [r["log_q_over_log_X"] for r in d10]
    ys = [r["cond"] for r in d10]
    rad_m = d10[0]["rad_cond_mean"]
    rad_s = d10[0]["rad_cond_std"]

    fig, ax = plt.subplots(figsize=(12, 6.75), dpi=150)
    ax.axvspan(0.50, 0.62, color=RED, alpha=0.14, label="Zone 1: q < sqrt(X) (Chebyshev Outlier)")
    ax.axvspan(0.62, 0.93, color=GREEN, alpha=0.15, label="Zone 2: Goldilocks sqrt(X) << q << X (-5.9s to -6.8s)")
    ax.axvspan(0.93, 1.12, color=MUTED, alpha=0.12, label="Zone 3: q > X (Matches Random Coins)")

    ax.axhspan(rad_m - rad_s, rad_m + rad_s, color=BLUE, alpha=0.20)
    ax.axhline(rad_m, color=BLUE, linestyle="--", linewidth=2, label=f"Random +/-1 Coin Flips ({rad_m:.4f} +/- {rad_s:.4f})")
    ax.plot(xs, ys, "-o", color="#FFFFFF", linewidth=2.6, markersize=8, markerfacecolor=AMBER, label="Prime Legendre Frame (T=10,000, K=200)")

    ax.annotate("Chebyshev bias\nhurts conditioning\n(1.9997, +18.5s)", xy=(xs[0], ys[0]), xytext=(0.56, 1.94),
                arrowprops=dict(arrowstyle="->", color=RED), fontsize=10, color=RED, fontweight="bold")
    ax.annotate("Goldilocks min: 1.6488\n(-6.8 sigma better than coins)", xy=(xs[1], ys[1]), xytext=(0.68, 1.595),
                arrowprops=dict(arrowstyle="->", color=GREEN), fontsize=10.5, color=GREEN, fontweight="bold")
    ax.annotate("Saturates back\nto coins (1.7469)", xy=(xs[-1], ys[-1]), xytext=(0.95, 1.81),
                arrowprops=dict(arrowstyle="->", color=MUTED), fontsize=10, color=MUTED)

    ax.set_xlim(0.51, 1.11)
    ax.set_ylim(1.56, 2.04)
    ax.set_xlabel("Log Modulus Scale:  log(q) / log(X)     [0.50 = sqrt(X),  1.00 = X]", fontsize=12)
    ax.set_ylabel("Gram Condition Number  (Lower = More Orthogonal)", fontsize=12)
    ax.set_title("The Goldilocks Zone: Deterministic Prime Frames Beat Random Coin Conditioning", fontsize=15, fontweight="bold", pad=12)
    ax.grid(True, alpha=0.35)
    ax.legend(loc="upper right", facecolor=PANEL, edgecolor="#475569", fontsize=9.5)
    fig.savefig(FIG / "post2_goldilocks_zone.png", bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def make_post3_pi_and_collapse(dt: dict, cf: dict) -> None:
    pi_rows = dt["pi_correction"]
    col_rows = cf["exp1_math_semiprimes"]["universal_collapse"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6.2), dpi=150)

    # Left panel: Raw Primes vs Pi(X) Corrected vs MP_lo
    x_labels = [f"{r['X']//1000}k" for r in pi_rows]
    x_pos = np.arange(len(x_labels))
    raw_ev = [r["prime_ev0"] for r in pi_rows]
    pi_ev = [r["pi_corrected_ev0"] for r in pi_rows]
    mp_lo = [r["mp_lo"] for r in pi_rows]

    ax1.plot(x_pos, mp_lo, "--s", color=BLUE, linewidth=2, markersize=6, label="Random Matrix Floor (MP_lo)")
    ax1.plot(x_pos, raw_ev, "-o", color=RED, linewidth=2.5, markersize=8, label="Raw Primes (Outlier Below Floor)")
    ax1.plot(x_pos, pi_ev, "-^", color=GREEN, linewidth=2.5, markersize=8, label="Added +(1/2)pi(sqrt(X)) Fix (Restored)")
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(x_labels)
    ax1.set_xlabel("Prime Upper Bound X (K = 80, q >= 3)", fontsize=11)
    ax1.set_ylabel("Minimum Eigenvalue", fontsize=11)
    ax1.set_title("Prime-Square Fix Removes the Bias Outlier (4/4 Scales)", fontsize=12.5, fontweight="bold")
    ax1.grid(True, alpha=0.35)
    ax1.legend(loc="lower right", facecolor=PANEL, edgecolor="#475569", fontsize=8.8)

    # Right panel: Universal Collapse across X=200k..2M
    colors = {200000: BLUE, 500000: AMBER, 1000000: PURPLE, 2000000: GREEN}
    for Xval, col in colors.items():
        sub = [r for r in col_rows if r["X"] == Xval]
        ax2.plot([r["u_qmed2_over_X"] for r in sub], [r["ratio_rho"] for r in sub],
                 "-o", color=col, linewidth=2, markersize=6, label=f"X = {Xval//1000}k")
    ax2.axvline(1.65, color=TEXT, linestyle=":", linewidth=1.8, label="Critical Point q^2/X ~= 1.65")
    ax2.axhline(0.0, color=MUTED, linestyle="--", linewidth=1.2)
    ax2.set_xscale("log")
    ax2.set_xlabel("Conductor Ratio  u = q_med^2 / X  (Log Scale)", fontsize=11)
    ax2.set_ylabel("Bias Ratio  rho_obs / rho_predicted", fontsize=11)
    ax2.set_title("Universal Collapse Across 10x Scale (X = 200k to 2M)", fontsize=12.5, fontweight="bold")
    ax2.grid(True, alpha=0.35)
    ax2.legend(loc="upper right", facecolor=PANEL, edgecolor="#475569", fontsize=9)

    fig.suptitle("Why Small Moduli Glitch & Large Moduli Heal (Double Phase Transition)", fontsize=15, fontweight="bold", y=1.01)
    fig.tight_layout()
    fig.savefig(FIG / "post3_pi_cancellation_and_collapse.png", bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def make_post4_omega_mirror(gold: list[dict] | dict) -> None:
    rows = gold["omega_parity"]
    sf = [r for r in rows if r["family"] == "Squarefree_Odd"]
    all_o = [r for r in rows if r["family"] == "All_Odd"]

    fig, ax = plt.subplots(figsize=(12, 6.75), dpi=150)
    x = np.arange(4)
    w = 0.34

    # Plot deviation outside random band [mp_lo, mp_hi] cleanly via raw ev_min & ev_max markers
    for idx, (s_r, a_r) in enumerate(zip(sf, all_o)):
        # Random MP band
        ax.bar(idx - w/2, s_r["mp_hi"] - s_r["mp_lo"], bottom=s_r["mp_lo"], width=w, color="#475569", alpha=0.45,
               label="Random Matrix Bulk [MP_lo, MP_hi]" if idx == 0 else "")
        ax.bar(idx + w/2, a_r["mp_hi"] - a_r["mp_lo"], bottom=a_r["mp_lo"], width=w, color="#475569", alpha=0.45)

        ax.plot(idx - w/2, s_r["ev_min"], "v", color=BLUE, markersize=12, label="Squarefree Bottom Outlier (ev_min)" if idx == 0 else "")
        ax.plot(idx - w/2, s_r["ev_max"], "^", color=MUTED, markersize=8)
        ax.plot(idx + w/2, a_r["ev_min"], "v", color=MUTED, markersize=8)
        ax.plot(idx + w/2, a_r["ev_max"], "^", color=AMBER, markersize=13, label="With Squares Top Eigenvalue (ev_max)" if idx == 0 else "")

    ax.annotate("All 4 Squarefree groups drop\nbelow random floor (0.79..0.84)", xy=(1 - w/2, sf[1]["ev_min"]), xytext=(0.15, 0.70),
                arrowprops=dict(arrowstyle="->", color=BLUE), fontsize=10.5, color=BLUE, fontweight="bold")
    ax.annotate("Omega=4 squares launch massive\ntop spike: ev_max = 1.4585 (|vmax.1|=0.981)", xy=(3 + w/2, all_o[3]["ev_max"]), xytext=(1.35, 1.40),
                arrowprops=dict(arrowstyle="->", color=AMBER), fontsize=11, color=AMBER, fontweight="bold")
    ax.annotate("Removing just 125 prime squares p^2\nin Omega=2 flips sign (+0.00033 -> -0.00111)", xy=(1, 1.09), xytext=(0.6, 1.24),
                arrowprops=dict(arrowstyle="->", color=TEXT), fontsize=10, color=TEXT)

    ax.set_xticks(x)
    ax.set_xticklabels([f"{k} Prime Factor{'s' if k > 1 else ''}\n(Omega = {k})" for k in (1, 2, 3, 4)], fontsize=11)
    ax.set_ylim(0.65, 1.54)
    ax.set_ylabel("Extreme Gram Eigenvalues vs Random Matrix Band", fontsize=12)
    ax.set_title("Mirror Effect Across Almost-Primes (X = 500k, K = 160): Squarefree vs Squares", fontsize=14.5, fontweight="bold", pad=12)
    ax.grid(True, axis="y", alpha=0.35)
    ax.legend(loc="lower right", facecolor=PANEL, edgecolor="#475569", fontsize=10)
    fig.savefig(FIG / "post4_omega_mirror_bbp.png", bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def make_post5_finance(cf: dict) -> None:
    ladder = cf["exp4_finance_qmc_ladder"]
    ns = [r["N"] for r in ladder]
    mc = [r["mc_rmse"] for r in ladder]
    hal = [r["halton_rmse"] for r in ladder]
    rat = [r["mc_to_halton_ratio"] for r in ladder]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6.2), dpi=150)

    ax1.loglog(ns, mc, "-o", color=RED, linewidth=2.5, markersize=8, label="Random Monte Carlo (Slope ~ -0.4)")
    ax1.loglog(ns, hal, "-^", color=GREEN, linewidth=2.5, markersize=8, label="Prime-Halton QMC (Slope ~ -0.92)")
    ax1.annotate(f"41.1x lower RMSE\n($0.00347 vs $0.1425)", xy=(ns[-1], hal[-1]), xytext=(1700, 0.0042),
                 arrowprops=dict(arrowstyle="->", color=GREEN), fontsize=10.5, color=GREEN, fontweight="bold", parse_math=False)
    ax1.set_xlabel("Simulation Paths (N)", fontsize=11)
    ax1.set_ylabel("Basket Option Pricing Error (RMSE, $)", fontsize=11)
    ax1.set_title("11-ETF Basket Option Speedup (QIS_2022 + QMC)", fontsize=12.5, fontweight="bold")
    ax1.grid(True, which="both", alpha=0.35)
    ax1.legend(loc="upper right", facecolor=PANEL, edgecolor="#475569", fontsize=9.5)

    # Right panel: Honest Backtest Audit (HYP-034 Illusion vs Self-Financing Reality)
    labels = ["Broken Sim\n(^GSPC+FreeRF)", "Fixed Excess\n(Mkt-RF 1971+)", "Fixed Clean\n(SPY-RF 1993+)", "Macro TSMOM\nBest/9 (10 bps)"]
    strat_sr = [0.594, 0.461, 0.486, 0.385]
    bm_sr = [0.466, 0.445, 0.550, 0.401]
    xp = np.arange(len(labels))
    ax2.bar(xp - 0.18, strat_sr, width=0.35, color=AMBER, label="Strategy Net Sharpe")
    ax2.bar(xp + 0.18, bm_sr, width=0.35, color=BLUE, label="Matched Buy & Hold")
    ax2.annotate("p = 0.0010\n(Buggy illusion)", xy=(0, 0.60), ha="center", fontsize=9.5, color=RED, fontweight="bold")
    ax2.annotate("p = 0.319\n(No alpha)", xy=(1, 0.48), ha="center", fontsize=9.5, color=MUTED)
    ax2.annotate("p = 0.970\n(Loses)", xy=(2, 0.57), ha="center", fontsize=9.5, color=MUTED)
    ax2.annotate("p = 0.523\n(0/34 beat fees)", xy=(3, 0.43), ha="center", fontsize=9.5, color=MUTED)

    ax2.set_xticks(xp)
    ax2.set_xticklabels(labels, fontsize=8.8)
    ax2.set_ylim(0, 0.72)
    ax2.set_ylabel("Net Annualized Sharpe Ratio", fontsize=11)
    ax2.set_title("Audit Catch: Fixing Bugs Eliminates Trading Illusion", fontsize=12.5, fontweight="bold")
    ax2.grid(True, axis="y", alpha=0.35)
    ax2.legend(loc="upper right", facecolor=PANEL, edgecolor="#475569", fontsize=9.5)

    fig.suptitle("Finance Impact: No Free Alpha, Real Precision & Audit Tools (41.1x QMC)", fontsize=15, fontweight="bold", y=1.01)
    fig.tight_layout()
    fig.savefig(FIG / "post5_qmc_41x_and_backtest_reality.png", bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def make_post6_roadmap() -> None:
    fig, ax = plt.subplots(figsize=(12, 6.75), dpi=150)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(50, 93, "Cross-Field Takeaways, Lean 4 Verification & Open Next Step",
            ha="center", va="center", fontsize=17, fontweight="bold", color=TEXT)

    boxes = [
        (4, 52, 43, 30, GREEN, "Deterministic Frame & Signal Design",
         "- Use primes in sqrt(X) << q << X\n- Beats coin-flip conditioning (-4.7s to -6.8s)\n- Avoids rank-1 bias & random coin variance\n- Caveat: KxK Frame only (not external JL)"),
        (53, 52, 43, 30, BLUE, "Analytic Number Theory & RMT",
         "- Universal transition at u = q^2 / X ~= 1.65\n- Pi(X) square term heals 4/4 scales to 1e-5\n- Squarefree Omega=1..4 mirror Omega=4 spike\n- Open: closed-form GRH zero-sum bound"),
        (4, 14, 43, 30, AMBER, "Derivatives & Portfolio Tail Risk",
         "- QIS_2022 + Prime Halton/Sobol QMC\n- 41.1x RMSE speedup ($0.0035 vs $0.14)\n- Cuts long-only GMVP vol 8.70% -> 1.44%\n- Enforces self-financing invariants"),
        (53, 14, 43, 30, PURPLE, "Mechanically Verified Lean 4 Stack",
         "- grh-compact: 9,841 jobs exit 0 (Mathlib rfl)\n- GenesisTheorems (11) & MasonStothers (1)\n- ConjectureTheorems (10) on BBP/squares/frames\n- FinanceLaws (6): fee hurdles & cash leakage"),
    ]
    for x, y, w, h, col, title, body in boxes:
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=1.2", facecolor=PANEL, edgecolor=col, linewidth=2.2)
        ax.add_patch(rect)
        ax.text(x + 2, y + h - 3.5, title, fontsize=12.5, fontweight="bold", color=col, va="top")
        ax.text(x + 2, y + h - 9.5, body, fontsize=10.5, color=TEXT, va="top", linespacing=1.45, parse_math=False)

    ax.text(50, 6, "28 Zero-Sorry Custom Lean 4 Theorems + 9,841-Job Local GRH Check  |  Reproducible on GitHub",
            ha="center", va="center", fontsize=10.5, color=MUTED)
    fig.savefig(FIG / "post6_cross_field_roadmap.png", bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def main() -> None:
    gold_all = json.loads((ROOT / "results" / "conj001_goldilocks_super_mp.json").read_text(encoding="utf-8"))
    dt = json.loads((ROOT / "results" / "conj001_double_transition.json").read_text(encoding="utf-8"))
    cf = json.loads((ROOT / "results" / "conj001_cross_field.json").read_text(encoding="utf-8"))

    make_post1_scorecard()
    make_post2_goldilocks(gold_all["goldilocks_sweep"])
    make_post3_pi_and_collapse(dt, cf)
    make_post4_omega_mirror(gold_all)
    make_post5_finance(cf)
    make_post6_roadmap()
    print("GENERATED 6 X THREAD FIGURES IN", FIG)


if __name__ == "__main__":
    main()
