"""
実験 E: 適応タイムステップ τ_{n+1} の時間履歴プロット．
simulate_diagnostics.py で生成した tau_history.csv を読み込み，
5 ケース全てを 1 枚の semilog グラフに重ね描きする．
基準タイムステップ τ = dt_atleast = 1e-5 の水平線も描く．

Usage:
    uv run python ./src/plot_revision_E_tau_history.py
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

# 論文パラメータから: dt_atleast = 1e-5
BASE_TAU = 1.0e-5

# bouncing/breathing ケースは end_time = 500 だが，
# 初期挙動が見やすいよう表示範囲を制限する（traveling ケース最大の 10 に合わせる）
TMAX_DISPLAY = 10.0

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
        csv_path = Path("./experiments") / exp_name / "diagnostics" / "tau_history.csv"
        data = np.loadtxt(csv_path, delimiter=",", skiprows=1)
        t = data[:, 0]
        tau = data[:, 1]

        mask = t <= TMAX_DISPLAY
        t_disp = t[mask]
        tau_disp = tau[mask]
        markevery = max(1, len(t_disp) // 15)
        ax.semilogy(
            t_disp, tau_disp,
            label=label, linestyle=ls, marker=marker,
            markevery=markevery, markersize=5, linewidth=1.2,
        )

    ax.axhline(BASE_TAU, color="black", linestyle="--", linewidth=1.0, alpha=0.7, label=r"Base $\tau$")

    ax.set_xlabel("$t$", fontsize=LABEL_FONTSIZE)
    ax.set_ylabel(r"$\tau_{n+1}$", fontsize=LABEL_FONTSIZE)
    ax.set_title("Adaptive time step history", fontsize=TITLE_FONTSIZE)
    ax.tick_params(axis="both", labelsize=TICK_FONTSIZE)
    ax.legend(fontsize=LEGEND_FONTSIZE)
    ax.grid(True, which="both", linestyle="--", linewidth=0.5, alpha=0.7)

    fig.tight_layout()
    save_path = out_dir / "tau_history_all_cases.png"
    fig.savefig(save_path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"保存完了: {save_path}")


if __name__ == "__main__":
    main()
