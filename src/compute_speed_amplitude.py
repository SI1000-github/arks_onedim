"""
実験 C/D: xi sweep シミュレーション結果からパルス速度と振幅を計算して CSV に保存する．
main.py で生成した arrays.npz を読み込み，
t ∈ [T_START, T_END] の区間でピーク位置を線形回帰して速度 c を，
時間平均ピーク高さを振幅 h_peak として算出する．
周期境界でのピーク位置のアンラッピングも行う．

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

# 過渡期を除外した定常域
T_START = 3.0
T_END = 5.0


def linear_regression(x: np.ndarray, y: np.ndarray) -> tuple[float, float, float, float]:
    """最小二乗直線フィット: y = slope * x + intercept．標準誤差も返す．"""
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
    """周期境界でのピーク位置を線形追跡のためにアンラップする．"""
    unwrapped = positions.copy()
    for i in range(1, len(unwrapped)):
        diff = unwrapped[i] - unwrapped[i - 1]
        if diff > L / 2.0:
            unwrapped[i:] -= L
        elif diff < -L / 2.0:
            unwrapped[i:] += L
    return unwrapped


def compute_for_case(exp_name: str) -> tuple[float, float, float, float]:
    """
    1 ケース分の速度と振幅を計算して返す．
    Returns: (speed, speed_stderr, amplitude_mean, amplitude_std)
    """
    arrays_path = Path("./experiments") / exp_name / "arrays.npz"
    arrays = np.load(arrays_path)

    tlist = arrays["tlist"]
    u_plot = arrays["u_plot"]
    XC = arrays["XC"]
    L = float(XC[-1] + (XC[1] - XC[0]) / 2.0)  # ドメイン長を XC から復元

    # t ∈ [T_START, T_END] のインデックス
    mask = (tlist >= T_START) & (tlist <= T_END)
    if np.sum(mask) < 10:
        raise ValueError(
            f"{exp_name}: T_START={T_START} -- T_END={T_END} の範囲にデータが不足しています"
        )

    t_window = tlist[mask]
    u_window = u_plot[mask]

    # ピーク位置（cell center インデックス → 実座標）
    # u_plot は N+1 列だが XC は N 列: 最後の列は u_plot[0] と等価なので除外
    N = len(XC)
    peak_indices = np.argmax(u_window[:, :N], axis=1)
    peak_positions = XC[peak_indices]

    # 周期境界のアンラッピング
    peak_positions_unwrapped = unwrap_positions(peak_positions, L)

    # 線形回帰で速度を算出: 周期境界の対称性によりパルスの進行方向は任意なので |c| を返す
    speed, _, _, speed_stderr = linear_regression(t_window, peak_positions_unwrapped)
    speed = abs(speed)

    # ピーク高さの時間平均と標準偏差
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
        print(f"xi = {xi}: {exp_name} を処理中...")
        speed, speed_stderr, amp_mean, amp_std = compute_for_case(exp_name)
        speeds.append(speed)
        speed_stderrs.append(speed_stderr)
        amplitudes.append(amp_mean)
        amplitude_stds.append(amp_std)
        print(f"  速度 c = {speed:.4f} ± {speed_stderr:.4f}")
        print(f"  振幅 h_peak = {amp_mean:.4f} ± {amp_std:.4f}")

    speed_csv = out_dir / "speed_vs_xi.csv"
    np.savetxt(
        speed_csv,
        np.column_stack([XI_VALUES, speeds, speed_stderrs]),
        delimiter=",",
        header="xi,c,c_stderr",
        comments="",
    )
    print(f"保存完了: {speed_csv}")

    amplitude_csv = out_dir / "amplitude_vs_xi.csv"
    np.savetxt(
        amplitude_csv,
        np.column_stack([XI_VALUES, amplitudes, amplitude_stds]),
        delimiter=",",
        header="xi,h_peak,h_peak_std",
        comments="",
    )
    print(f"保存完了: {amplitude_csv}")


if __name__ == "__main__":
    main()
