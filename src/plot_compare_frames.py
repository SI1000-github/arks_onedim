from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import tomllib


# =========================
# Plot settings
# =========================
FIGSIZE_NO_INFO = (10, 4)
FIGSIZE_WITH_INFO = (14, 4)
DPI = 400

TITLE_FONTSIZE = 20
LABEL_FONTSIZE = 20
TICK_FONTSIZE = 20
LEGEND_FONTSIZE = 16
INFO_FONTSIZE = 16

LINEWIDTH_FRAME1 = 3.0
LINEWIDTH_FRAME2 = 2.0

ALPHA_FRAME1 = 1.0
ALPHA_FRAME2 = 1.0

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


def build_info_text(
    meta: dict,
    t1_actual: float,
    t2_actual: float,
    u1: np.ndarray,
    v1: np.ndarray,
    w1: np.ndarray,
    u2: np.ndarray,
    v2: np.ndarray,
    w2: np.ndarray,
) -> str:
    dx = float(meta["grid"]["dx"])
    desc = make_description_text(meta)

    int_u1, int_v1, int_w1 = compute_integrals(u1, v1, w1, dx)
    int_u2, int_v2, int_w2 = compute_integrals(u2, v2, w2, dx)

    compare_text = (
        f"frame1 actual time = {t1_actual:.6f}\n"
        f"frame2 actual time = {t2_actual:.6f}\n\n"
        "Numerical Integral at frame1\n"
        f"∫ u(x,t) dx = {int_u1:.4f}\n"
        f"∫ v(x,t) dx = {int_v1:.4f}\n"
        f"∫ w(x,t) dx = {int_w1:.4f}\n\n"
        "Numerical Integral at frame2\n"
        f"∫ u(x,t) dx = {int_u2:.4f}\n"
        f"∫ v(x,t) dx = {int_v2:.4f}\n"
        f"∫ w(x,t) dx = {int_w2:.4f}"
    )

    if desc:
        return desc + "\n\n" + compare_text
    return compare_text


def first_index_exceeding_time(tlist: np.ndarray, threshold: float) -> int:
    return int(np.searchsorted(tlist, threshold, side="left"))


def save_overlaid_two_frames(
    out_dir: str | Path,
    frame1: float,
    frame2: float,
    with_info: bool = False,
) -> Path:
    out_dir = Path(out_dir)
    save_dir = out_dir / "plots" / "compare_frames"

    if save_dir.exists():
        shutil.rmtree(save_dir)
    save_dir.mkdir(parents=True, exist_ok=True)

    meta, arrays = load_result(out_dir)

    X = arrays["X"]
    tlist = arrays["tlist"]
    u_plot = arrays["u_plot"]
    v_plot = arrays["v_plot"]
    w_plot = arrays["w_plot"]

    idx1 = first_index_exceeding_time(tlist, frame1)
    idx2 = first_index_exceeding_time(tlist, frame2)

    t1_actual = float(tlist[idx1])
    t2_actual = float(tlist[idx2])

    u1 = u_plot[idx1]
    v1 = v_plot[idx1]
    w1 = w_plot[idx1]

    u2 = u_plot[idx2]
    v2 = v_plot[idx2]
    w2 = w_plot[idx2]

    L = float(meta["grid"]["L"])
    y_max = float(max(np.max(u1), np.max(v1), np.max(w1), np.max(u2), np.max(v2), np.max(w2)))
    y_top = y_max * 1.05 if y_max > 0 else 1.0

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
        X, u1,
        color=U_COLOR,
        linestyle=LINESTYLE_U,
        linewidth=LINEWIDTH_FRAME1,
        alpha=ALPHA_FRAME1,
        label=f"u @ t={t1_actual:.4f}",
    )
    ax.plot(
        X, u2,
        color=U_COLOR,
        linestyle=LINESTYLE_V,
        linewidth=LINEWIDTH_FRAME2,
        alpha=ALPHA_FRAME2,
        label=f"u @ t={t2_actual:.4f}",
    )

    ax.set_xlim(0.0, L)
    ax.set_ylim(YLIM_BOTTOM, y_top)
    ax.set_xlabel("x", fontsize=LABEL_FONTSIZE)
    ax.set_ylabel("density", fontsize=LABEL_FONTSIZE)
    # ax.set_title(
    #     f"Compare profiles",
    #     fontsize=TITLE_FONTSIZE,
    # )
    ax.tick_params(axis="both", labelsize=TICK_FONTSIZE)
    ax.legend(fontsize=LEGEND_FONTSIZE, loc="upper right")

    if with_info and info_ax is not None:
        info_text = build_info_text(
            meta=meta,
            t1_actual=t1_actual,
            t2_actual=t2_actual,
            u1=u1,
            v1=v1,
            w1=w1,
            u2=u2,
            v2=v2,
            w2=w2,
        )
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
        f"overlay_frame1_{frame1:g}_frame2_{frame2:g}_with_info.png"
        if with_info
        else f"overlay_frame1_{frame1:g}_frame2_{frame2:g}.png"
    )
    save_path = save_dir / save_name

    fig.savefig(save_path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)

    print(f"frame1 requested = {frame1}")
    print(f"frame1 actual    = {t1_actual:.6f} (index={idx1})")
    print(f"frame2 requested = {frame2}")
    print(f"frame2 actual    = {t2_actual:.6f} (index={idx2})")
    print(f"saved: {save_path}")

    return save_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config_toml", type=str, required=True)
    parser.add_argument("--frame1", type=float, required=True)
    parser.add_argument("--frame2", type=float, required=True)
    parser.add_argument("--with_info", action="store_true")
    args = parser.parse_args()

    config_toml = Path(args.config_toml)
    with config_toml.open("rb") as f:
        config = tomllib.load(f)

    exp_name = config["exp_name"]
    out_dir = Path("./experiments") / exp_name

    save_overlaid_two_frames(
        out_dir=out_dir,
        frame1=args.frame1,
        frame2=args.frame2,
        with_info=args.with_info,
    )


if __name__ == "__main__":
    main()