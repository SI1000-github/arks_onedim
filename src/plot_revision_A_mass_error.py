"""
Plot mass conservation error over time for all five cases (semi-log scale).

Three panels grouped by end time (t<=10, t<=50, t<=500).
Reads diagnostics/mass_error.csv produced by simulate_diagnostics.py.

Usage:
    uv run python ./src/plot_revision_A_mass_error.py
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
            csv_path = Path("./experiments") / exp_name / "diagnostics" / "mass_error.csv"
            data = np.loadtxt(csv_path, delimiter=",", skiprows=1)
            t = data[:, 0]
            mass_error = data[:, 1]

            me_plot = np.where(mass_error > 0.0, mass_error, np.nan)
            markevery = max(1, len(t) // 15)
            ax.semilogy(
                t, me_plot,
                label=label, linestyle=ls, marker=marker,
                markevery=markevery, markersize=5, linewidth=1.2,
            )

        ax.set_xlabel("$t$", fontsize=LABEL_FONTSIZE)
        ax.tick_params(axis="both", labelsize=TICK_FONTSIZE)
        ax.legend(fontsize=LEGEND_FONTSIZE)
        ax.grid(True, which="both", linestyle="--", linewidth=0.5, alpha=0.7)

    axes[0].set_ylabel(r"$|\sum_i u_i^n - \sum_i u_i^0|$", fontsize=LABEL_FONTSIZE)
    fig.suptitle("Mass conservation error", fontsize=TITLE_FONTSIZE)

    fig.tight_layout()
    save_path = out_dir / "mass_error_all_cases.png"
    fig.savefig(save_path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"saved: {save_path}")


if __name__ == "__main__":
    main()
