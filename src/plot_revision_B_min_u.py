"""
実験 B: u の最小値の時間履歴プロット．
simulate_diagnostics.py で生成した min_u.csv を読み込み，
5 ケース全てを 1 枚のグラフに重ね描きする．

Usage:
    uv run python ./src/plot_revision_B_min_u.py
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
        csv_path = Path("./experiments") / exp_name / "diagnostics" / "min_u.csv"
        data = np.loadtxt(csv_path, delimiter=",", skiprows=1)
        t = data[:, 0]
        min_u = data[:, 1]
        markevery = max(1, len(t) // 15)
        ax.plot(
            t, min_u,
            label=label, linestyle=ls, marker=marker,
            markevery=markevery, markersize=5, linewidth=1.2,
        )

    ax.axhline(0.0, color="black", linestyle="--", linewidth=0.8, alpha=0.6)
    ax.set_xlabel("$t$", fontsize=LABEL_FONTSIZE)
    ax.set_ylabel(r"$\min_i\, u_i^n$", fontsize=LABEL_FONTSIZE)
    ax.set_title("Non-negativity of $u$", fontsize=TITLE_FONTSIZE)
    ax.tick_params(axis="both", labelsize=TICK_FONTSIZE)
    ax.legend(fontsize=LEGEND_FONTSIZE)
    ax.grid(True, linestyle="--", linewidth=0.5, alpha=0.7)

    fig.tight_layout()
    save_path = out_dir / "min_u_all_cases.png"
    fig.savefig(save_path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"保存完了: {save_path}")


if __name__ == "__main__":
    main()
