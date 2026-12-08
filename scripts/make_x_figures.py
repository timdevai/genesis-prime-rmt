"""Generate 6 crisp 16:9 dark-mode explainer PNGs for Tim's X thread from verified JSON data."""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from scipy.interpolate import PchipInterpolator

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

    ax.text(50, 92, "Verified Your GRH Lean Proof. Then Tested Primes vs. Coin Flips.",
            ha="center", va="center", fontsize=17, fontweight="bold", color=TEXT)
    ax.text(50, 85, "Everyone assumes fair coin flips (+/-1) are the limit for random rows. They're not...",
            ha="center", va="center", fontsize=11.8, color=AMBER, fontweight="bold")

    cards = [
        (4, 16, 28.5, 58, GREEN, "1. Checked Your Proof",
         "Compiled grh-compact\n(commit 72fead1) locally:\n\n- 9,841 / 9,841 Lean steps\n- 0 errors, standard axioms\n- Mathlib RH = rfl\n\n(statements_only still has\n1 sorry per .lean file)"),
        (35.75, 16, 28.5, 58, BLUE, "2. The Coin-Flip Test",
         "Random +/-1 coin flips\nare the gold-standard ceiling\nfor uncorrelated grids.\n\nNo pattern, no clumping,\nlowest noise...\n\nSo we matched primes\nhead-to-head against coins."),
        (67.5, 16, 28.5, 58, AMBER, "3. Coin Flips Lose",
         "In one exact window\n(sqrt(X) << q << X),\ncoin flips are WRONG.\n\nPrimes beat random coin\nconditioning by\n-4.7 to -6.8 sigma\n(10/10 disjoint blocks).\n\nData & meaning below ->"),
    ]
    for x, y, w, h, col, title, body in cards:
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=1.2", facecolor=PANEL, edgecolor=col, linewidth=2.3)
        ax.add_patch(rect)
        ax.text(x + 2, y + h - 4, title, fontsize=13, fontweight="bold", color=col, va="top")
        ax.text(x + 2, y + h - 13, body, fontsize=10.5, color=TEXT, va="top", linespacing=1.42)

    ax.text(50, 6.5, "Full code, JSON artifacts & 28 custom zero-sorry Lean 4 proofs on GitHub",
            ha="center", va="center", fontsize=10.5, color=MUTED)
    fig.savefig(FIG / "post1_verified_stack_scorecard.png", bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def make_post2_goldilocks(gold: list[dict]) -> None:
    d10 = [r for r in gold if r["T"] == 10000]
    xs = [r["log_q_over_log_X"] for r in d10]
    ys = [r["cond"] for r in d10]
    rad_m = d10[0]["rad_cond_mean"]
    rad_s = d10[0]["rad_cond_std"]

    fig, ax = plt.subplots(figsize=(12, 6.75), dpi=150)
    ax.axvspan(0.50, 0.62, color=RED, alpha=0.14, label="Zone 1: q < sqrt(X) (Bias Outlier)")
    ax.axvspan(0.62, 0.93, color=GREEN, alpha=0.15, label="Zone 2: Goldilocks sqrt(X) << q << X (-5.9s to -6.8s)")
    ax.axvspan(0.93, 1.12, color=MUTED, alpha=0.12, label="Zone 3: q > X (Ties Coin Flips)")

    ax.axhspan(rad_m - rad_s, rad_m + rad_s, color=BLUE, alpha=0.20)
    ax.axhline(rad_m, color=BLUE, linestyle="--", linewidth=2, label=f"Fair Coin Flips +/-1 ({rad_m:.4f} +/- {rad_s:.4f})")
    ax.plot(xs, ys, "-o", color="#FFFFFF", linewidth=2.6, markersize=8, markerfacecolor=AMBER, label="Prime Legendre Grid (T=10,000, K=200)")

    ax.annotate("Small primes lose\nto bias (1.9997)", xy=(xs[0], ys[0]), xytext=(0.578, 1.955),
                arrowprops=dict(arrowstyle="->", color=RED), fontsize=10, color=RED, fontweight="bold")
    ax.annotate("Primes beat coin flips: 1.6488\n(-6.8 sigma below random ceiling)", xy=(xs[1], ys[1]), xytext=(0.67, 1.592),
                arrowprops=dict(arrowstyle="->", color=GREEN), fontsize=10.5, color=GREEN, fontweight="bold")
    ax.annotate("Huge primes match\ncoin flips (1.7469)", xy=(xs[-1], ys[-1]), xytext=(0.94, 1.81),
                arrowprops=dict(arrowstyle="->", color=MUTED), fontsize=10, color=MUTED)

    ax.set_xlim(0.51, 1.11)
    ax.set_ylim(1.56, 2.04)
    ax.set_xlabel("Log Modulus Scale:  log(q) / log(X)     [0.50 = sqrt(X),  1.00 = X]", fontsize=12)
    ax.set_ylabel("Gram Condition Number  (Lower = Cleaner Spacing)", fontsize=12)
    ax.set_title("The Data: Deterministic Primes Beat Random Coin Flips in One Window", fontsize=15, fontweight="bold", pad=12)
    ax.grid(True, alpha=0.35)
    ax.legend(loc="upper right", facecolor=PANEL, edgecolor="#475569", fontsize=9.5)
    fig.savefig(FIG / "post2_goldilocks_zone.png", bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def make_post3_pi_and_collapse(dt: dict, cf: dict) -> None:
    pi_rows = dt["pi_correction"]
    col_rows = cf["exp1_math_semiprimes"]["universal_collapse"]

    fig = plt.figure(figsize=(12, 8.2), dpi=150)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.12, 0.92], hspace=0.40, wspace=0.28)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax_bot = fig.add_subplot(gs[1, :])

    # Top-Left: Raw Primes vs Pi(X) Corrected vs MP_lo
    x_labels = [f"{r['X']//1000}k" for r in pi_rows]
    x_pos = np.arange(len(x_labels))
    raw_ev = [r["prime_ev0"] for r in pi_rows]
    pi_ev = [r["pi_corrected_ev0"] for r in pi_rows]
    mp_lo = [r["mp_lo"] for r in pi_rows]

    ax1.plot(x_pos, mp_lo, "--s", color=BLUE, linewidth=2, markersize=6, label="Random Matrix Floor (MP_lo)")
    ax1.plot(x_pos, raw_ev, "-o", color=RED, linewidth=2.5, markersize=8, label="Raw Primes (Bias Outlier)")
    ax1.plot(x_pos, pi_ev, "-^", color=GREEN, linewidth=2.5, markersize=8, label="Fixed +(1/2)pi(sqrt X)")
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(x_labels)
    ax1.set_xlabel("Prime Cutoff X (K = 80, q >= 3)", fontsize=10.5)
    ax1.set_ylabel("Minimum Eigenvalue", fontsize=10.5)
    ax1.set_title("Math Part 1: Why Tiny Primes Glitch (Square Bias)", fontsize=12, fontweight="bold")
    ax1.grid(True, alpha=0.35)
    ax1.legend(loc="lower right", facecolor=PANEL, edgecolor="#475569", fontsize=8.5)

    # Top-Right: Universal Collapse across X=200k..2M
    colors = {200000: BLUE, 500000: AMBER, 1000000: PURPLE, 2000000: GREEN}
    for Xval, col in colors.items():
        sub = [r for r in col_rows if r["X"] == Xval]
        ax2.plot([r["u_qmed2_over_X"] for r in sub], [r["ratio_rho"] for r in sub],
                 "-o", color=col, linewidth=2, markersize=6, label=f"X = {Xval//1000}k")
    ax2.axvline(1.65, color=TEXT, linestyle=":", linewidth=1.8, label="Bias vanishes: q^2/X ~= 1.65")
    ax2.axhline(0.0, color=MUTED, linestyle="--", linewidth=1.2)
    ax2.set_xscale("log")
    ax2.set_xlabel("Conductor Ratio  u = q_med^2 / X  (Log Scale)", fontsize=10.5)
    ax2.set_ylabel("Bias Ratio  (rho_obs / rho_pred)", fontsize=10.5)
    ax2.set_title("Math Part 2: Where Bias Dies Across 200k-2M", fontsize=12, fontweight="bold")
    ax2.grid(True, alpha=0.35)
    ax2.legend(loc="upper right", facecolor=PANEL, edgecolor="#475569", fontsize=8.5)

    # Bottom Full-Width Plain-English Explainer right UNDER the math plots
    ax_bot.set_xlim(0, 100)
    ax_bot.set_ylim(0, 100)
    ax_bot.axis("off")

    ax_bot.text(50, 95, "DUMBED DOWN: WHAT THIS ACTUALLY MEANS",
                ha="center", va="center", fontsize=13.5, fontweight="bold", color=TEXT)

    left_box = patches.FancyBboxPatch((1.0, 4), 45.2, 81, boxstyle="round,pad=1.0", facecolor=PANEL, edgecolor=RED, linewidth=2.2)
    right_box = patches.FancyBboxPatch((53.8, 4), 45.2, 81, boxstyle="round,pad=1.0", facecolor=PANEL, edgecolor=GREEN, linewidth=2.2)
    ax_bot.add_patch(left_box)
    ax_bot.add_patch(right_box)

    ax_bot.text(3.0, 78, "WHAT COIN FLIPS USED TO DO", fontsize=12.0, fontweight="bold", color=RED, va="top")
    ax_bot.text(
        3.0, 63,
        "1. Engineers used +/-1 coin flips as the ceiling\n"
        "   for spacing signal grids / frames cleanly apart.\n\n"
        "2. Randomness stalled near 1.743 spacing,\n"
        "   needed saved seeds, and jittered every run.",
        fontsize=9.8, color=TEXT, va="top", linespacing=1.40, parse_math=False,
    )

    ax_bot.text(50.0, 44, "=>", ha="center", va="center", fontsize=17, fontweight="bold", color=AMBER)

    ax_bot.text(55.8, 78, "NOT ANYMORE SINCE...", fontsize=12.0, fontweight="bold", color=GREEN, va="top")
    ax_bot.text(
        55.8, 63,
        "1. Inside sqrt(X) << q << X, primes cancel bias\n"
        "   while keeping noise LOWER than coins (0.886x).\n\n"
        "2. Spacing drops to 1.649 (-4.7s to -6.8s) with\n"
        "   zero randomness. (Scope: KxK grids, not generic.)",
        fontsize=9.8, color=TEXT, va="top", linespacing=1.40, parse_math=False,
    )

    fig.suptitle("What Changes Under the Math: Why Coin Flips Stopped Being Best", fontsize=15.5, fontweight="bold", y=0.97)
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


def make_post4_normie_impact() -> None:
    fig, ax = plt.subplots(figsize=(12, 6.75), dpi=150)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(50, 92, "Why Any of This Actually Matters",
            ha="center", va="center", fontsize=17.5, fontweight="bold", color=TEXT)
    ax.text(50, 85, "What changes when prime numbers keep patterns further apart than coin flips",
            ha="center", va="center", fontsize=11.8, color=MUTED)

    cards = [
        (4, 16, 28.5, 58, GREEN, "1. Cleaner Signals",
         "Phone signals, Wi-Fi, and radar\nall have to keep messages from\ntalking over each other.\n\nIn this prime window, primes\nstay cleaner than pure coin\nflips (1.649 vs 1.743,\n-4.7 to -6.8 sigma)."),
        (35.75, 16, 28.5, 58, BLUE, "2. Zero Random Chance",
         "Coin flips change a little\nevery time you roll them and\nalways rely on luck.\n\nPrimes give the exact same\ncleaner spacing on every\nmachine, with zero\nrandomness at all."),
        (67.5, 16, 28.5, 58, AMBER, "3. Honest Limits",
         "Where it stops:\n- Self-contained prime\n  grids only\n- Does NOT beat coins on messy\n  real-world outside data\n\nAll math code & 28 Lean proofs\nare open on GitHub."),
    ]
    for x, y, w, h, col, title, body in cards:
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=1.2", facecolor=PANEL, edgecolor=col, linewidth=2.3)
        ax.add_patch(rect)
        ax.text(x + 1.8, y + h - 4, title, fontsize=12.5, fontweight="bold", color=col, va="top")
        ax.text(x + 1.8, y + h - 13, body, fontsize=10.2, color=TEXT, va="top", linespacing=1.42, parse_math=False)

    ax.text(50, 6.5, "github.com/timdevai/genesis-prime-rmt",
            ha="center", va="center", fontsize=10.8, color=MUTED)
    fig.savefig(FIG / "post4_normie_what_changes.png", bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def make_article_cover(gold: list[dict]) -> None:
    """Create a publication-grade 2400x1200 (2:1) X Article cover banner."""
    d10 = [r for r in gold if r["T"] == 10000]
    xs = np.array([r["log_q_over_log_X"] for r in d10], dtype=float)
    ys = np.array([r["cond"] for r in d10], dtype=float)
    rad_m = float(d10[0]["rad_cond_mean"])
    rad_s = float(d10[0]["rad_cond_std"])

    bg_deep = "#050914"
    emerald = "#34D399"
    cyan = "#38BDF8"
    gold_hi = "#FBBF24"
    glass = "#0B1324"

    fig = plt.figure(figsize=(16, 8), dpi=150, facecolor=bg_deep)
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], facecolor=bg_deep)
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    # 1. Atmospheric radial glow backdrop
    gx = np.linspace(0.0, 1.0, 480)
    gy = np.linspace(0.0, 1.0, 240)
    XX, YY = np.meshgrid(gx, gy)
    glow_g = np.exp(-(((XX - 0.72) / 0.24) ** 2 + ((YY - 0.36) / 0.34) ** 2))
    glow_b = np.exp(-(((XX - 0.16) / 0.28) ** 2 + ((YY - 0.78) / 0.36) ** 2))
    canvas = np.zeros((240, 480, 4), dtype=float)
    # Soft emerald glow right-bottom
    canvas[..., 0] += glow_g * (16 / 255.0)
    canvas[..., 1] += glow_g * (185 / 255.0)
    canvas[..., 2] += glow_g * (129 / 255.0)
    canvas[..., 3] += glow_g * 0.22
    # Soft cyan glow top-left
    canvas[..., 0] += glow_b * (56 / 255.0)
    canvas[..., 1] += glow_b * (189 / 255.0)
    canvas[..., 2] += glow_b * (248 / 255.0)
    canvas[..., 3] += glow_b * 0.11
    canvas[..., 3] = np.clip(canvas[..., 3], 0.0, 1.0)
    ax.imshow(canvas, extent=[0.0, 1.0, 0.0, 1.0], origin="lower", aspect="auto", zorder=1)

    # 2. Crisp architectural Legendre (p | q) grid tiles with radial fade
    def _small_primes(n: int) -> list[int]:
        out = []
        c = 3
        while len(out) < n:
            if all(c % d != 0 for d in range(2, int(c ** 0.5) + 1)):
                out.append(c)
            c += 2
        return out

    q_list = _small_primes(22)
    p_list = _small_primes(54)[10:]
    n_rows, n_cols = len(q_list), len(p_list)
    dx = 1.0 / n_cols
    dy = 1.0 / n_rows
    for r_i, q in enumerate(q_list):
        yc = (r_i + 0.5) * dy
        for c_j, p in enumerate(p_list):
            xc = (c_j + 0.5) * dx
            ls = pow(p % q, (q - 1) // 2, q)
            if ls == 0:
                continue
            w = float(np.exp(-(((xc - 0.56) / 0.36) ** 2 + ((yc - 0.52) / 0.42) ** 2)))
            a = w * 0.085
            if a < 0.008:
                continue
            col_t = emerald if ls == 1 else cyan
            tile = patches.FancyBboxPatch(
                (c_j * dx + dx * 0.14, r_i * dy + dy * 0.14),
                dx * 0.72, dy * 0.72,
                boxstyle="round,pad=0.0,rounding_size=0.0025",
                facecolor=col_t, edgecolor="none", alpha=a, zorder=2,
            )
            ax.add_patch(tile)

    # Top editorial hairline rule
    ax.plot([0.055, 0.945], [0.915, 0.915], color="#1E293B", linewidth=1.0, zorder=3)
    ax.text(0.055, 0.942, "GENESIS  ·  PRIME MATRIX & LEAN 4 VERIFICATION", fontsize=9.8, fontweight="bold",
            color="#64748B", family="DejaVu Sans", zorder=4)
    ax.text(0.945, 0.942, "github.com/timdevai/genesis-prime-rmt", fontsize=9.8,
            color="#64748B", ha="right", family="DejaVu Sans", zorder=4)

    # 3. Left Editorial Typography Column
    badge = patches.FancyBboxPatch((0.055, 0.775), 0.258, 0.050, boxstyle="round,pad=0.004,rounding_size=0.015",
                                   facecolor="#0D192B", edgecolor="#1E3A5F", linewidth=1.2, zorder=4)
    ax.add_patch(badge)
    ax.plot(0.072, 0.800, "o", color=emerald, markersize=6, zorder=5)
    ax.text(0.085, 0.799, "9,841 LEAN STEPS VERIFIED  ·  0 ERRORS", fontsize=9.3, fontweight="bold",
            color=cyan, va="center", zorder=5)

    ax.text(0.055, 0.695, "Coin Flips Lost", fontsize=42, fontweight="bold",
            color="#F8FAFC", va="top", zorder=5)
    ax.text(0.055, 0.592, "to Prime Numbers.", fontsize=42, fontweight="bold",
            color=emerald, va="top", zorder=5)

    ax.text(
        0.055, 0.452,
        "Verified the GRH proof locally in Lean 4, then pitted\n"
        "simple prime remainders against fair +/-1 coin flips.\n"
        "In one middle window, random chance stopped being best.",
        fontsize=14.0, color="#CBD5E1", va="top", linespacing=1.50, zorder=5,
    )

    # Minimal bottom stats row with hairlines (no heavy cards)
    ax.plot([0.055, 0.455], [0.245, 0.245], color="#1E293B", linewidth=1.1, zorder=4)
    stats = [
        (0.055, "1.649", "Prime Grid Spacing", emerald),
        (0.195, "1.743", "Coin-Flip Benchmark", cyan),
        (0.340, "-6.8\u03c3", "10 / 10 Prime Blocks", gold_hi),
    ]
    for sx, big, lbl, col in stats:
        ax.text(sx, 0.195, big, fontsize=23, fontweight="bold", color=col, va="center", zorder=5)
        ax.text(sx, 0.130, lbl, fontsize=10.2, color="#94A3B8", va="center", zorder=5)
    ax.plot([0.172, 0.172], [0.115, 0.215], color="#1E293B", linewidth=1.1, zorder=4)
    ax.plot([0.315, 0.315], [0.115, 0.215], color="#1E293B", linewidth=1.1, zorder=4)

    # 4. Right Glass Hero Visualization Card + top specular edge accent
    panel_outer = patches.FancyBboxPatch((0.505, 0.11), 0.440, 0.745,
                                         boxstyle="round,pad=0.008,rounding_size=0.025",
                                         facecolor=glass, edgecolor="#22324A", linewidth=1.6, alpha=0.94, zorder=4)
    ax.add_patch(panel_outer)
    ax.plot([0.535, 0.915], [0.863, 0.863], color=emerald, linewidth=1.5, alpha=0.35, zorder=5)

    ax.text(0.530, 0.822, "THE SWEET SPOT  (\u221aX << q << X)", fontsize=12.5, fontweight="bold",
            color="#F8FAFC", va="top", zorder=5)
    ax.text(0.530, 0.784, "Spacing quality across prime scales  (lower = cleaner separation)",
            fontsize=10.0, color="#94A3B8", va="top", zorder=5)

    # Inset hero chart
    cax = fig.add_axes([0.535, 0.195, 0.390, 0.545], facecolor="none", zorder=6)
    cax.axvspan(0.62, 0.93, color=emerald, alpha=0.11, zorder=1)
    cax.axvline(0.62, color=emerald, linestyle=":", linewidth=1.1, alpha=0.45, zorder=2)
    cax.axvline(0.93, color=emerald, linestyle=":", linewidth=1.1, alpha=0.45, zorder=2)

    # Coin flip horizon
    cax.axhspan(rad_m - rad_s, rad_m + rad_s, color=cyan, alpha=0.14, zorder=2)
    cax.axhline(rad_m, color=cyan, linestyle="--", linewidth=1.8, alpha=0.95, zorder=3)
    cax.text(1.092, rad_m + 0.017, "Fair Coin Flips (1.743)", fontsize=9.8, fontweight="bold",
             color=cyan, ha="right", va="bottom", zorder=7)

    # Smooth spline with glow layers
    pchip = PchipInterpolator(xs, ys)
    x_s = np.linspace(xs.min(), xs.max(), 260)
    y_s = pchip(x_s)
    cax.plot(x_s, y_s, color=emerald, linewidth=12, alpha=0.08, zorder=3)
    cax.plot(x_s, y_s, color=emerald, linewidth=5.5, alpha=0.18, zorder=4)
    cax.plot(x_s, y_s, color="#F8FAFC", linewidth=2.7, alpha=1.0, zorder=5)

    # Data markers
    cax.scatter(xs, ys, s=55, color=gold_hi, edgecolor="#060A13", linewidth=1.4, zorder=6)
    cax.scatter([xs[0]], [ys[0]], s=80, color="#EF4444", edgecolor="#F8FAFC", linewidth=1.2, zorder=7)
    cax.scatter([xs[1]], [ys[1]], s=280, color=emerald, alpha=0.30, zorder=6)
    cax.scatter([xs[1]], [ys[1]], s=95, color=emerald, edgecolor="#FFFFFF", linewidth=1.6, zorder=8)

    cax.annotate("Too small  (2.00)", xy=(xs[0], ys[0]), xytext=(0.59, 1.965),
                 arrowprops=dict(arrowstyle="->", color="#EF4444", lw=1.3),
                 fontsize=9.8, fontweight="bold", color="#FCA5A5", zorder=8)
    cax.annotate("Primes beat coin flips\n1.649  (-6.8\u03c3)", xy=(xs[1], ys[1]), xytext=(0.685, 1.578),
                 arrowprops=dict(arrowstyle="->", color=emerald, lw=1.5),
                 fontsize=10.5, fontweight="bold", color=emerald, zorder=8)
    cax.annotate("Ties coins (1.747)", xy=(xs[-1], ys[-1]), xytext=(0.955, 1.660),
                 arrowprops=dict(arrowstyle="->", color="#94A3B8", lw=1.2),
                 fontsize=9.4, color="#94A3B8", zorder=7)

    cax.set_xlim(0.515, 1.105)
    cax.set_ylim(1.555, 2.045)
    cax.set_xticks([0.55, 0.70, 0.85, 1.00])
    cax.set_xticklabels(["0.55", "0.70", "0.85", "1.00"], fontsize=9, color="#64748B")
    cax.set_yticks([1.60, 1.74, 1.90, 2.00])
    cax.set_yticklabels(["1.60", "1.74", "1.90", "2.00"], fontsize=9, color="#64748B")
    cax.tick_params(colors="#64748B", length=0)
    for spine in ("top", "right"):
        cax.spines[spine].set_visible(False)
    for spine in ("bottom", "left"):
        cax.spines[spine].set_color("#1E293B")
        cax.spines[spine].set_linewidth(1.0)
    cax.grid(True, color="#1E293B", alpha=0.55, linewidth=0.7)

    ax.text(0.530, 0.138, "Scale: log(q) / log(X)   [0.50 = \u221aX,  1.00 = X]  ·  Real T = 10,000 prime frame",
            fontsize=9.4, color="#64748B", va="center", zorder=6)

    fig.savefig(FIG / "article_cover.png", dpi=150, facecolor=bg_deep, pad_inches=0)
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
    make_post4_normie_impact()
    make_article_cover(gold_all["goldilocks_sweep"])
    print("GENERATED 8 X ARTICLE & THREAD FIGURES IN", FIG)


if __name__ == "__main__":
    main()
