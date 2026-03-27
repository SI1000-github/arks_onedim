from __future__ import annotations

import argparse
import ast
import json
import shutil
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import tomllib

# =========================
# Plot settings
# =========================
FIGSIZE_NO_INFO = (10, 3)
FIGSIZE_WITH_INFO = (14, 3)
DPI = 200

TITLE_FONTSIZE = 20
LABEL_FONTSIZE = 20
TICK_FONTSIZE = 20
LEGEND_FONTSIZE = 20
INFO_FONTSIZE = 20

LINEWIDTH_U = 2.0
LINEWIDTH_V = 2.0
LINEWIDTH_W = 2.0

LINESTYLE_U = "-"
LINESTYLE_V = "--"
LINESTYLE_W = "-."

YLIM_BOTTOM = -0.5

U_COLOR = "b"
V_COLOR = "r"
W_COLOR = "g"


def load_result(out_dir: str | Path) -> tuple[dict, dict]:
    out_dir = Path(out_dir)

    meta_path = out_dir / "meta.json"
    arrays_path = out_dir / "arrays.npz"

    with meta_path.open("r", encoding="utf-8") as f:
        meta = json.load(f)

    arrays = np.load(arrays_path)
    return meta, arrays


def make_description_text(meta: dict) -> str:
    desc = meta.get("plot_info", {}).get("description_strings", [])
    return "\n".join(desc) if desc else ""


def compute_integrals(
    u_row: np.ndarray,
    v_row: np.ndarray,
    w_row: np.ndarray,
    dx: float,
) -> tuple[float, float, float]:
    u_temp = 0.5 * (u_row[:-1] + u_row[1:])
    v_temp = 0.5 * (v_row[:-1] + v_row[1:])
    w_temp = 0.5 * (w_row[:-1] + w_row[1:])
    return float(np.sum(u_temp) * dx), float(np.sum(v_temp) * dx), float(np.sum(w_temp) * dx)


def parse_plot_time_range(value: str) -> tuple[float, float]:
    """
    例:
      "[10.0, 20.0]"
      "(10.0, 20.0)"
      "10.0,20.0"
    """
    value = value.strip()

    if value.startswith("[") or value.startswith("("):
        parsed = ast.literal_eval(value)
        if not isinstance(parsed, (list, tuple)) or len(parsed) != 2:
            raise ValueError(f"Invalid --plot_time_range: {value}")
        t0, t1 = float(parsed[0]), float(parsed[1])
    else:
        parts = [x.strip() for x in value.split(",")]
        if len(parts) != 2:
            raise ValueError(f"Invalid --plot_time_range: {value}")
        t0, t1 = float(parts[0]), float(parts[1])

    if t0 > t1:
        raise ValueError(f"plot_time_range must satisfy t0 <= t1, but got ({t0}, {t1})")

    return t0, t1


def build_info_text(meta: dict, u_row: np.ndarray, v_row: np.ndarray, w_row: np.ndarray) -> str:
    dx = float(meta["grid"]["dx"])
    desc = make_description_text(meta)

    int_u, int_v, int_w = compute_integrals(u_row, v_row, w_row, dx)
    integral_text = (
        "Numerical Integral\n"
        f"∫ u(x,t) dx = {int_u:.4f}\n"
        f"∫ v(x,t) dx = {int_v:.4f}\n"
        f"∫ w(x,t) dx = {int_w:.4f}"
    )

    if desc:
        return desc + "\n\n" + integral_text
    return integral_text


def build_frame_indices_in_time_range(
    tlist: np.ndarray,
    plot_time_range: tuple[float, float],
    plot_dt: float,
) -> np.ndarray:
    """
    まず t0 <= t <= t1 の範囲に制限し、
    その中で
      t >= t0 + n * plot_dt   (n = 0,1,2,...)
    を初めて満たすフレームだけを採用する。

    plot_dt <= 0 のときは、範囲内の全フレームを採用する。
    """
    t0, t1 = plot_time_range
    n_frames = len(tlist)

    if n_frames == 0:
        return np.array([], dtype=int)

    start_idx = int(np.searchsorted(tlist, t0, side="left"))
    end_idx_exclusive = int(np.searchsorted(tlist, t1, side="right"))

    if start_idx >= end_idx_exclusive:
        return np.array([], dtype=int)

    if plot_dt <= 0:
        return np.arange(start_idx, end_idx_exclusive, dtype=int)

    indices: list[int] = []
    target = t0
    i = start_idx

    while i < end_idx_exclusive:
        while i < end_idx_exclusive and tlist[i] < target:
            i += 1
        if i >= end_idx_exclusive:
            break
        indices.append(i)
        target += plot_dt

    if not indices:
        indices.append(start_idx)

    last_valid_idx = end_idx_exclusive - 1
    if indices[-1] != last_valid_idx:
        indices.append(last_valid_idx)

    return np.array(indices, dtype=int)


def save_frames(
    out_dir: str | Path,
    plot_time_range: tuple[float, float],
    plot_dt: float = 0.0,
    with_info: bool = False,
) -> list[Path]:
    out_dir = Path(out_dir)
    frames_dir = out_dir / "plots" / "frames"

    # 既存 frames ディレクトリを一度削除
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    frames_dir.mkdir(parents=True, exist_ok=True)

    meta, arrays = load_result(out_dir)

    X = arrays["X"]
    tlist = arrays["tlist"]
    u_plot = arrays["u_plot"]
    v_plot = arrays["v_plot"]
    w_plot = arrays["w_plot"]

    selected_indices = build_frame_indices_in_time_range(
        tlist=tlist,
        plot_time_range=plot_time_range,
        plot_dt=plot_dt,
    )

    if len(selected_indices) == 0:
        raise ValueError(
            f"No frames found in time range [{plot_time_range[0]}, {plot_time_range[1]}]. "
            f"Available time range is [{tlist[0]}, {tlist[-1]}]."
        )

    L = float(meta["grid"]["L"])
    y_max = float(max(np.max(u_plot), np.max(v_plot), np.max(w_plot)))
    y_top = y_max * 1.05 if y_max > 0 else 1.0

    saved_paths: list[Path] = []

    print(f"selected frames: {len(selected_indices)}")
    print(f"time range: [{plot_time_range[0]}, {plot_time_range[1]}]")
    print(f"plot_dt: {plot_dt}")

    for frame_idx in selected_indices:
        t = float(tlist[frame_idx])
        u_row = u_plot[frame_idx]
        v_row = v_plot[frame_idx]
        w_row = w_plot[frame_idx]

        if with_info:
            fig = plt.figure(figsize=FIGSIZE_WITH_INFO)
            ax = fig.add_axes([0.08, 0.14, 0.58, 0.76])
            info_ax = fig.add_axes([0.72, 0.12, 0.24, 0.78])
            info_ax.axis("off")
        else:
            fig, ax = plt.subplots(figsize=FIGSIZE_NO_INFO)
            fig.subplots_adjust(left=0.10, right=0.96, bottom=0.14, top=0.88)
            info_ax = None

        ax.plot(
            X,
            u_row,
            color=U_COLOR,
            linestyle=LINESTYLE_U,
            linewidth=LINEWIDTH_U,
            label="u",
        )
        ax.plot(
            X,
            v_row,
            color=V_COLOR,
            linestyle=LINESTYLE_V,
            linewidth=LINEWIDTH_V,
            label="v",
        )
        ax.plot(
            X,
            w_row,
            color=W_COLOR,
            linestyle=LINESTYLE_W,
            linewidth=LINEWIDTH_W,
            label="w",
        )

        ax.set_xlim(0.0, L)
        ax.set_ylim(YLIM_BOTTOM, y_top)
        ax.set_xlabel("x", fontsize=LABEL_FONTSIZE)
        ax.set_ylabel("density", fontsize=LABEL_FONTSIZE)
        ax.set_title(f"t = {t:.4f}", fontsize=TITLE_FONTSIZE)
        ax.tick_params(axis="both", labelsize=TICK_FONTSIZE)
        ax.legend(fontsize=LEGEND_FONTSIZE, loc="upper right")

        if with_info and info_ax is not None:
            info_text = build_info_text(meta, u_row, v_row, w_row)
            info_ax.text(
                0.0,
                1.0,
                info_text,
                va="top",
                ha="left",
                fontsize=INFO_FONTSIZE,
                wrap=True,
            )

        save_name = (
            f"frame_{frame_idx:06d}_t_{t:.6f}_with_info.png"
            if with_info
            else f"frame_{frame_idx:06d}_t_{t:.6f}.png"
        )
        save_path = frames_dir / save_name
        fig.savefig(save_path, dpi=DPI, bbox_inches="tight")
        plt.close(fig)

        saved_paths.append(save_path)
        print(f"saved: {save_path}")

    return saved_paths


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config_toml", type=str, required=True)
    parser.add_argument(
        "--with_info",
        action="store_true",
        help="description_strings in right",
    )
    parser.add_argument(
        "--plot_time_range",
        type=str,
        required=True,
        help='例: "[10.0, 20.0]" or "10.0,20.0"',
    )
    parser.add_argument(
        "--plot_dt",
        type=float,
        default=0.0,
    )
    args = parser.parse_args()

    config_toml = Path(args.config_toml)
    with config_toml.open("rb") as f:
        config = tomllib.load(f)

    exp_name = config["exp_name"]
    out_dir = Path("./experiments") / exp_name

    plot_time_range = parse_plot_time_range(args.plot_time_range)

    save_frames(
        out_dir=out_dir,
        plot_time_range=plot_time_range,
        plot_dt=args.plot_dt,
        with_info=args.with_info,
    )


if __name__ == "__main__":
    main()