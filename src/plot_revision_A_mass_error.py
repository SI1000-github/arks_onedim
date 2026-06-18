"""
実験 A: 質量保存誤差の時間履歴プロット．
simulate_diagnostics.py で生成した mass_error.csv を読み込み，
5 ケース全てを 1 枚の semilog グラフに重ね描きする．

Usage:
    uv run python ./src/plot_revision_A_mass_error.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

CASES = [
    ("traveling_slow",  "Traveling slow"),
    ("traveling_fast",  "Traveling fast"),
    ("bouncing_2pulse", "Bouncing 2-pulses"),
    ("bouncing_4pulse", "Bouncing 4-pulses"),
    ("breathing",       "Breathing"),
]

# 線種とマーカーを組み合わせてモノクロでも判別できるようにする
CASE_STYLES = [
    ("-",                  "o"),
    ("--",                 "s"),
    ("-.",                 "^"),
    (":",                  "v"),
    ((0, (3, 1, 1, 1, 1, 1)), "D"),
]

FIGSIZE = (10, 5)
DPI = 400
LABEL_FONTSIZE = 20
TITLE_FONTSIZE = 20
TICK_FONTSIZE = 20
LEGEND_FONTSIZE = 14


def main() -> None:
    out_dir = Path("./experiments/revision_plots")
    out_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=FIGSIZE)

    for (exp_name, label), (ls, marker) in zip(CASES, CASE_STYLES):
        csv_path = Path("./experiments") / exp_name / "diagnostics" / "mass_error.csv"
        data = np.loadtxt(csv_path, delimiter=",", skiprows=1)
        t = data[:, 0]
        mass_error = data[:, 1]

        # ゼロをプロット可能な最小値に置換（semilog 用）
        mass_error_plot = np.where(mass_error > 0.0, mass_error, np.nan)
        markevery = max(1, len(t) // 15)
        ax.semilogy(
            t, mass_error_plot,
            label=label, linestyle=ls, marker=marker,
            markevery=markevery, markersize=5, linewidth=1.2,
        )

    ax.set_xlabel("$t$", fontsize=LABEL_FONTSIZE)
    ax.set_ylabel(r"$|\sum_i u_i^n - \sum_i u_i^0|$", fontsize=LABEL_FONTSIZE)
    ax.set_title("Mass conservation error", fontsize=TITLE_FONTSIZE)
    ax.tick_params(axis="both", labelsize=TICK_FONTSIZE)
    ax.legend(fontsize=LEGEND_FONTSIZE)
    ax.grid(True, which="both", linestyle="--", linewidth=0.5, alpha=0.7)

    fig.tight_layout()
    save_path = out_dir / "mass_error_all_cases.png"
    fig.savefig(save_path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"保存完了: {save_path}")


if __name__ == "__main__":
    main()
