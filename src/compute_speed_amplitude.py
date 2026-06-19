"""
Compute traveling pulse speed and amplitude from xi-sweep simulations.

Loads arrays.npz produced by main.py for each xi value, tracks the peak
position in t in [T_START, T_END], fits a line to the unwrapped peak
trajectory, and records the speed and time-averaged amplitude to CSV.

Usage:
    uv run python ./src/compute_speed_amplitude.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

XI_VALUES = [0.5, 1.0, 1.5, 2.0, 2.5]
EXP_NAMES = [
    "xi_sweep_xi050",
    "xi_sweep_xi100",
    "xi_sweep_xi150",
    "xi_sweep_xi200",
    "xi_sweep_xi250",
]

T_START = 3.0
T_END = 5.0


def linear_regression(x: np.ndarray, y: np.ndarray) -> tuple[float, float, float, float]:
    """Least-squares line fit y = slope * x + intercept; returns slope, intercept, rmse, slope_stderr."""
    n = len(x)
    x_mean = np.mean(x)
    y_mean = np.mean(y)
    sxx = np.sum((x - x_mean) ** 2)
    sxy = np.sum((x - x_mean) * (y - y_mean))
    slope = sxy / sxx
    intercept = y_mean - slope * x_mean
    residuals = y - (slope * x + intercept)
    s2 = np.sum(residuals ** 2) / max(n - 2, 1)
    slope_stderr = float(np.sqrt(s2 / sxx))
    return float(slope), float(intercept), float(np.sqrt(s2)), slope_stderr


def unwrap_positions(positions: np.ndarray, L: float) -> np.ndarray:
    """Unwrap peak positions across periodic boundaries for linear tracking."""
    unwrapped = positions.copy()
    for i in range(1, len(unwrapped)):
        diff = unwrapped[i] - unwrapped[i - 1]
        if diff > L / 2.0:
            unwrapped[i:] -= L
        elif diff < -L / 2.0:
            unwrapped[i:] += L
    return unwrapped


def compute_for_case(exp_name: str) -> tuple[float, float, float, float]:
    """Return (speed, speed_stderr, amplitude_mean, amplitude_std) for one case."""
    arrays_path = Path("./experiments") / exp_name / "arrays.npz"
    arrays = np.load(arrays_path)

    tlist = arrays["tlist"]
    u_plot = arrays["u_plot"]
    XC = arrays["XC"]
    L = float(XC[-1] + (XC[1] - XC[0]) / 2.0)  # recover domain length from cell centers

    mask = (tlist >= T_START) & (tlist <= T_END)
    if np.sum(mask) < 10:
        raise ValueError(
            f"{exp_name}: fewer than 10 snapshots in T_START={T_START} -- T_END={T_END}"
        )

    t_window = tlist[mask]
    u_window = u_plot[mask]

    # u_plot has N+1 columns; the last equals column 0 due to periodicity, so use only :N
    N = len(XC)
    peak_indices = np.argmax(u_window[:, :N], axis=1)
    peak_positions = XC[peak_indices]

    peak_positions_unwrapped = unwrap_positions(peak_positions, L)

    speed, _, _, speed_stderr = linear_regression(t_window, peak_positions_unwrapped)
    speed = abs(speed)  # travel direction is arbitrary under periodic BC

    peak_heights = np.max(u_window, axis=1)
    amplitude_mean = float(np.mean(peak_heights))
    amplitude_std = float(np.std(peak_heights))

    return speed, speed_stderr, amplitude_mean, amplitude_std


def main() -> None:
    out_dir = Path("./experiments/revision_plots")
    out_dir.mkdir(parents=True, exist_ok=True)

    speeds = []
    speed_stderrs = []
    amplitudes = []
    amplitude_stds = []

    for xi, exp_name in zip(XI_VALUES, EXP_NAMES):
        print(f"xi = {xi}: processing {exp_name} ...")
        speed, speed_stderr, amp_mean, amp_std = compute_for_case(exp_name)
        speeds.append(speed)
        speed_stderrs.append(speed_stderr)
        amplitudes.append(amp_mean)
        amplitude_stds.append(amp_std)
        print(f"  c = {speed:.4f} +/- {speed_stderr:.4f}")
        print(f"  h_peak = {amp_mean:.4f} +/- {amp_std:.4f}")

    speed_csv = out_dir / "speed_vs_xi.csv"
    np.savetxt(
        speed_csv,
        np.column_stack([XI_VALUES, speeds, speed_stderrs]),
        delimiter=",",
        header="xi,c,c_stderr",
        comments="",
    )
    print(f"saved: {speed_csv}")

    amplitude_csv = out_dir / "amplitude_vs_xi.csv"
    np.savetxt(
        amplitude_csv,
        np.column_stack([XI_VALUES, amplitudes, amplitude_stds]),
        delimiter=",",
        header="xi,h_peak,h_peak_std",
        comments="",
    )
    print(f"saved: {amplitude_csv}")


if __name__ == "__main__":
    main()
