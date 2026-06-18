"""
実験 E: 適応タイムステップ τ_{n+1} の時間履歴プロット．
終了時間ごとに 3 パネルに分けて描画する:
  パネル 1 (t ≤ 10)  : Traveling slow / fast
  パネル 2 (t ≤ 50)  : Breathing
  パネル 3 (t ≤ 500) : Bouncing 2-pulses / 4-pulses
各パネルに基準タイムステップ τ = 1e-5 の水平線を描く．

Usage:
    uv run python ./src/plot_revision_E_tau_history.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

# ケースを終了時間ごとにグループ化
# (exp_name, label, linestyle, marker)
CASE_GROUPS = [
    [
        ("traveling_slow", "Traveling slow",  "-",  "o"),
        ("traveling_fast", "Traveling fast",  "--", "s"),
    ],
    [
        ("breathing", "Breathing", "-", "o"),
    ],
    [
        ("bouncing_2pulse", "Bouncing 2-pulses", "-",  "o"),
        ("bouncing_4pulse", "Bouncing 4-pulses", "--", "s"),
    ],
]

# 論文パラメータ: dt_atleast = 1e-5
BASE_TAU = 1.0e-5

FIGSIZE = (15, 5)
DPI = 400
LABEL_FONTSIZE = 18
TITLE_FONTSIZE = 16
TICK_FONTSIZE = 16
LEGEND_FONTSIZE = 13


def main() -> None:
    out_dir = Path("./experiments/revision_plots")
    out_dir.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 3, figsize=FIGSIZE, sharey=True)

    for ax, group in zip(axes, CASE_GROUPS):
        for exp_name, label, ls, marker in group:
            csv_path = Path("./experiments") / exp_name / "diagnostics" / "tau_history.csv"
            data = np.loadtxt(csv_path, delimiter=",", skiprows=1)
            t = data[:, 0]
            tau = data[:, 1]
            markevery = max(1, len(t) // 15)
            ax.semilogy(
                t, tau,
                label=label, linestyle=ls, marker=marker,
                markevery=markevery, markersize=5, linewidth=1.2,
            )

        ax.axhline(BASE_TAU, color="black", linestyle=":", linewidth=1.2, alpha=0.8,
                   label=r"Base $\tau$")
        ax.set_xlabel("$t$", fontsize=LABEL_FONTSIZE)
        ax.tick_params(axis="both", labelsize=TICK_FONTSIZE)
        ax.legend(fontsize=LEGEND_FONTSIZE)
        ax.grid(True, which="both", linestyle="--", linewidth=0.5, alpha=0.7)

    axes[0].set_ylabel(r"$\tau_{n+1}$", fontsize=LABEL_FONTSIZE)
    fig.suptitle("Adaptive time step history", fontsize=TITLE_FONTSIZE)

    fig.tight_layout()
    save_path = out_dir / "tau_history_all_cases.png"
    fig.savefig(save_path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"保存完了: {save_path}")


if __name__ == "__main__":
    main()
