"""
実験 C/D: xi に対するパルス速度 c および振幅 h_peak のプロット．
compute_speed_amplitude.py で生成した CSV を読み込み，
速度と振幅を左右 2 軸で 1 枚に重ね描きする．

Usage:
    uv run python ./src/plot_revision_CD_speed_amplitude.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

FIGSIZE = (8, 5)
DPI = 400
LABEL_FONTSIZE = 20
TITLE_FONTSIZE = 20
TICK_FONTSIZE = 20
LEGEND_FONTSIZE = 14


def main() -> None:
    out_dir = Path("./experiments/revision_plots")
    out_dir.mkdir(parents=True, exist_ok=True)

    speed_data = np.loadtxt(out_dir / "speed_vs_xi.csv", delimiter=",", skiprows=1)
    amp_data = np.loadtxt(out_dir / "amplitude_vs_xi.csv", delimiter=",", skiprows=1)

    xi = speed_data[:, 0]
    c = speed_data[:, 1]
    c_err = speed_data[:, 2]

    h_peak = amp_data[:, 1]
    h_peak_std = amp_data[:, 2]

    fig, ax1 = plt.subplots(figsize=FIGSIZE)
    ax2 = ax1.twinx()

    color_speed = "tab:blue"
    color_amp = "tab:orange"

    ax1.errorbar(
        xi, c, yerr=c_err,
        color=color_speed,
        marker="o", markersize=7,
        linewidth=1.5,
        linestyle="-",
        capsize=4,
        label="Speed $c$",
    )
    ax2.errorbar(
        xi, h_peak, yerr=h_peak_std,
        color=color_amp,
        marker="s", markersize=7,
        linewidth=1.5,
        linestyle="--",
        capsize=4,
        label=r"Amplitude $h_\mathrm{peak}$",
    )

    ax1.set_xlabel(r"$\xi$", fontsize=LABEL_FONTSIZE)
    ax1.set_ylabel("Speed $c$", fontsize=LABEL_FONTSIZE, color=color_speed)
    ax2.set_ylabel(r"Amplitude $h_\mathrm{peak}$", fontsize=LABEL_FONTSIZE, color=color_amp)
    ax1.set_title(r"Traveling pulse speed and amplitude vs. $\xi$", fontsize=TITLE_FONTSIZE)

    ax1.tick_params(axis="both", labelsize=TICK_FONTSIZE)
    ax1.tick_params(axis="y", labelcolor=color_speed)
    ax2.tick_params(axis="y", labelsize=TICK_FONTSIZE, labelcolor=color_amp)
    ax1.grid(True, linestyle="--", linewidth=0.5, alpha=0.7)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, fontsize=LEGEND_FONTSIZE, loc="upper left")

    fig.tight_layout()
    save_path = out_dir / "speed_amplitude_vs_xi.png"
    fig.savefig(save_path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"保存完了: {save_path}")


if __name__ == "__main__":
    main()
