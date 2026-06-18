"""
Plot the minimum cell value of u over time for all five cases.

Three panels grouped by end time (t<=10, t<=50, t<=500).
Reads diagnostics/min_u.csv produced by simulate_diagnostics.py.

Usage:
    uv run python ./src/plot_revision_B_min_u.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

# (exp_name, label, linestyle, marker) grouped by end time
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
        ax.tick_params(axis="both", labelsize=TICK_FONTSIZE)
        ax.legend(fontsize=LEGEND_FONTSIZE)
        ax.grid(True, linestyle="--", linewidth=0.5, alpha=0.7)

    axes[0].set_ylabel(r"$\min_i\, u_i^n$", fontsize=LABEL_FONTSIZE)
    fig.suptitle("Non-negativity of $u$", fontsize=TITLE_FONTSIZE)

    fig.tight_layout()
    save_path = out_dir / "min_u_all_cases.png"
    fig.savefig(save_path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"saved: {save_path}")


if __name__ == "__main__":
    main()
