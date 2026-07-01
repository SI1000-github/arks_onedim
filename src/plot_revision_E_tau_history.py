"""
Plot the adaptive time step history for all five cases (semi-log scale).

Three panels grouped by end time (t<=10, t<=50, t<=500).
A horizontal reference line marks the base time step dt_atleast.
Reads diagnostics/tau_history.csv produced by simulate_diagnostics.py.

Usage:
    uv run python ./src/plot_revision_E_tau_history.py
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

BASE_TAU = 1.0e-5  # dt_atleast used in all configs

FIGSIZE = (15, 6)
DPI = 400
LABEL_FONTSIZE = 25
TITLE_FONTSIZE = 25
TICK_FONTSIZE = 25
LEGEND_FONTSIZE = 21


def main() -> None:
    out_dir = Path("./experiments/revision_plots")
    out_dir.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 3, figsize=FIGSIZE, sharey=True)

    legend_locs = ["upper right", "upper right", "upper right"]
    for ax, group, loc in zip(axes, CASE_GROUPS, legend_locs):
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
        ax.legend(fontsize=LEGEND_FONTSIZE, loc=loc)
        ax.grid(True, which="both", linestyle="--", linewidth=0.5, alpha=0.7)

    axes[0].set_ylabel(r"$\tau_{n+1}$", fontsize=LABEL_FONTSIZE)
    axes[0].set_ylim([7e-7, 1.5e-5])
    fig.suptitle("Adaptive time step history", fontsize=TITLE_FONTSIZE)

    fig.tight_layout()
    save_path = out_dir / "tau_history_all_cases.png"
    fig.savefig(save_path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"saved: {save_path}")


if __name__ == "__main__":
    main()
