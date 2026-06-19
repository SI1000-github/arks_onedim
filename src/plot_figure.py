from __future__ import annotations

import argparse
import ast
import json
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
CBAR_LABEL_FONTSIZE = 20
CBAR_TICK_FONTSIZE = 20
INFO_FONTSIZE = 12

WIDTH_RATIOS = [4.5, 1.8]
CMAP = "viridis"
IMSHOW_INTERPOLATION = "bicubic"

# Values below this threshold are clamped before taking log10 (avoids log(0)).
LOG_FLOOR = 1.0e-15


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


def parse_t_range(value: str) -> tuple[float, float]:
    value = value.strip()

    if value.startswith("[") or value.startswith("("):
        t0, t1 = ast.literal_eval(value)
    else:
        t0, t1 = value.split(",")

    return float(t0), float(t1)


def make_save_name(with_info: bool, t_range: tuple[float, float] | None) -> str:
    if t_range is None:
        return "spatial_temporal_log10u_with_info.png" if with_info else "spatial_temporal_log10u.png"

    t0, t1 = t_range
    suffix = f"_t_{t0:g}_{t1:g}"
    return (
        f"spatial_temporal_log10u_with_info{suffix}.png"
        if with_info
        else f"spatial_temporal_log10u{suffix}.png"
    )


def plot_spatial_temporal(
    out_dir: str | Path,
    with_info: bool = False,
    t_range: tuple[float, float] | None = None,
) -> Path:
    out_dir = Path(out_dir)
    plots_dir = out_dir / "plots"
    plots_dir.mkdir(parents=True, exist_ok=True)

    meta, arrays = load_result(out_dir)

    tlist = arrays["tlist"]
    u_plot = arrays["u_plot"]
    L = float(meta["grid"]["L"])

    if t_range is None:
        t_plot = tlist
        u_plot_sel = u_plot
    else:
        t0, t1 = t_range
        mask = (tlist >= t0) & (tlist <= t1)
        t_plot = tlist[mask]
        u_plot_sel = u_plot[mask]

    heatmap = np.log10(np.maximum(u_plot_sel.T, LOG_FLOOR))

    if with_info:
        fig = plt.figure(figsize=FIGSIZE_WITH_INFO)
        gs = fig.add_gridspec(1, 2, width_ratios=WIDTH_RATIOS)
        ax = fig.add_subplot(gs[0, 0])
        info_ax = fig.add_subplot(gs[0, 1])
    else:
        fig, ax = plt.subplots(figsize=FIGSIZE_NO_INFO)
        info_ax = None

    im = ax.imshow(
        heatmap,
        origin="lower",
        aspect="auto",
        extent=[float(t_plot[0]), float(t_plot[-1]), 0.0, L],
        interpolation="nearest",
        cmap=CMAP,
    )

    ax.set_xlabel("$t$", fontsize=LABEL_FONTSIZE)
    ax.set_ylabel("$x$", fontsize=LABEL_FONTSIZE)
    ax.set_title(r"$\log_{10} u(x, t)$", fontsize=TITLE_FONTSIZE)
    ax.tick_params(axis="both", labelsize=TICK_FONTSIZE)

    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label(r"$\log_{10} u$", fontsize=CBAR_LABEL_FONTSIZE)
    cbar.ax.tick_params(labelsize=CBAR_TICK_FONTSIZE)

    if with_info and info_ax is not None:
        info_ax.axis("off")
        info_text = make_description_text(meta)
        info_ax.text(
            0.0,
            1.0,
            info_text,
            va="top",
            ha="left",
            fontsize=INFO_FONTSIZE,
            wrap=True,
        )

    save_name = make_save_name(with_info, t_range)
    save_path = plots_dir / save_name

    fig.tight_layout()
    fig.savefig(save_path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)

    return save_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config_toml", type=str, required=True)
    parser.add_argument(
        "--with_info",
        action="store_true",
        help="show description_strings from meta.json on the right panel",
    )
    parser.add_argument(
        "--t_range",
        type=str,
        default=None,
        help='time range to display, e.g. "[10.0, 20.0]" or "10.0,20.0"',
    )
    args = parser.parse_args()

    config_toml = Path(args.config_toml)
    with config_toml.open("rb") as f:
        config = tomllib.load(f)

    exp_name = config["exp_name"]
    out_dir = Path("./experiments") / exp_name

    t_range = None if args.t_range is None else parse_t_range(args.t_range)

    save_path = plot_spatial_temporal(
        out_dir,
        with_info=args.with_info,
        t_range=t_range,
    )
    print(f"saved: {save_path}")


if __name__ == "__main__":
    main()