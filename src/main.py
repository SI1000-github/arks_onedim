from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
import tomllib


@dataclass
class ModelParams:
    au: float
    av: float
    aw: float
    al: float
    be: float
    ga: float
    de: float
    chi: float
    xi: float
    L: float
    u0_total_mass: float


@dataclass
class NumericalParams:
    dx: float
    dt_atleast: float
    end_time: float
    plot_time: float
    stop_error: float
    eps: float
    pert: float
    rng_seed: int


def build_plot_strings(model: ModelParams, num: NumericalParams) -> list[str]:
    ubar = model.u0_total_mass / model.L
    return [
        "Keller-Segel Model on Graph",
        r"$u_t = a_u u_{xx} - [u [\chi v_x - \xi w_x]]_x$",
        r"$v_t = a_v v_{xx} + \alpha u - \beta v$",
        r"$w_t = a_w w_{xx} + \gamma u - \delta w$",
        f"$a_u, a_v, a_w = {model.au}, {model.av}, {model.aw}$",
        f"$\\alpha, \\beta, \\gamma, \\delta = {model.al}, {model.be}, {model.ga}, {model.de}$",
        f"$\\chi, \\xi = {model.chi}, {model.xi}$",
        f"$\\int_I u_0(x)\\,dx = {model.u0_total_mass}$",
        f"$L = {model.L}$",
        f"$dx = {num.dx},\\; StopError = {num.stop_error}$",
        "$dt=$ adaptive",
        f"$\\bar u = {ubar}$",
    ]


def apply_periodic_extension_u(u: np.ndarray) -> None:
    u[-1] = u[1]
    u[0] = u[-2]


def apply_periodic_extension_vw(z: np.ndarray) -> None:
    z[0] = z[-3]
    z[-1] = z[2]


def load_config(config_toml: str | Path) -> tuple[str, ModelParams, NumericalParams, dict]:
    config_toml = Path(config_toml)
    with config_toml.open("rb") as f:
        config = tomllib.load(f)

    exp_name = config["exp_name"]
    model = ModelParams(**config["model"])
    numerical = NumericalParams(**config["numerical"])

    return exp_name, model, numerical, config


def simulate_arks_1d_periodic(
    model: ModelParams,
    num: NumericalParams,
) -> dict:
    dx = num.dx
    L = model.L
    N = int(round(L / dx))

    X = np.linspace(0.0, L, N + 1)
    XP = np.linspace(-dx, L + dx, N + 3)
    XC = X[:-1] + dx / 2.0

    ubar = model.u0_total_mass / model.L
    vbar = ubar * model.al / model.be
    wbar = ubar * model.ga / model.de

    tau = num.eps * min(dx * dx / (2.0 * model.av), dx * dx / (2.0 * model.aw))
    tau = min(tau, num.dt_atleast)

    rng = np.random.default_rng(num.rng_seed)

    u = ubar + num.pert * (rng.random(N + 2) - 0.5)
    v = vbar + num.pert * (rng.random(N + 3) - 0.5)
    w = wbar + num.pert * (rng.random(N + 3) - 0.5)

    apply_periodic_extension_u(u)
    apply_periodic_extension_vw(v)
    apply_periodic_extension_vw(w)

    mass = np.sum(u[1:N + 1]) * dx / L
    u = u / mass * ubar
    apply_periodic_extension_u(u)

    tlist = [0.0]
    u_plot = [(u[:-1] + u[1:]) / 2.0]
    v_plot = [v[1:-1].copy()]
    w_plot = [w[1:-1].copy()]

    now_time = 0.0
    n_plot = 1

    while now_time <= num.end_time:
        u_p = np.zeros_like(u)
        v_p = np.zeros_like(v)
        w_p = np.zeros_like(w)

        b = np.zeros(N + 2)
        b[1:N + 1] = (
            (model.chi * v[2:N + 2] - model.xi * w[2:N + 2])
            - (model.chi * v[1:N + 1] - model.xi * w[1:N + 1])
        ) / dx
        b[0] = b[N]
        b[N + 1] = b[1]

        b_plus = np.maximum(0.0, b)
        b_minus = np.maximum(0.0, -b)
        b_infty = np.max(np.abs(b))

        dt = min(tau, num.eps * dx * dx / (2.0 * model.au + dx * b_infty))
        lam = dt / (dx * dx)

        u_p[1:N + 1] = (
            lam * (model.au + dx * b_plus[0:N]) * u[0:N]
            + (1.0 - lam * (2.0 * model.au + dx * (b_plus[1:N + 1] + b_minus[1:N + 1]))) * u[1:N + 1]
            + lam * (model.au + dx * b_minus[2:N + 2]) * u[2:N + 2]
        )

        v_p[1:N + 2] = (
            v[1:N + 2]
            + (model.av * dt / (dx * dx)) * (v[2:N + 3] - 2.0 * v[1:N + 2] + v[0:N + 1])
            + dt * model.al * (u[0:N + 1] + u[1:N + 2]) / 2.0
            - dt * model.be * v[1:N + 2]
        )

        w_p[1:N + 2] = (
            w[1:N + 2]
            + (model.aw * dt / (dx * dx)) * (w[2:N + 3] - 2.0 * w[1:N + 2] + w[0:N + 1])
            + dt * model.ga * (u[0:N + 1] + u[1:N + 2]) / 2.0
            - dt * model.de * w[1:N + 2]
        )

        apply_periodic_extension_u(u_p)
        apply_periodic_extension_vw(v_p)
        apply_periodic_extension_vw(w_p)

        now_time += dt

        if now_time >= n_plot * num.plot_time:
            n_plot += 1
            tlist.append(now_time)

            u_plot.append((u[:-1] + u[1:]) / 2.0)
            v_plot.append(v[1:-1].copy())
            w_plot.append(w[1:-1].copy())

            max_error = max(
                np.max(np.abs(u - u_p)),
                np.max(np.abs(v - v_p)),
                np.max(np.abs(w - w_p)),
            )

            if n_plot % 100 == 0:
                print(f"t = {now_time:.8f}, max_error = {max_error:.3e}")

            if max_error <= num.stop_error:
                break

        u = u_p
        v = v_p
        w = w_p

    result = {
        "grid": {
            "X": X,
            "XP": XP,
            "XC": XC,
            "N": N,
            "dx": dx,
            "L": L,
        },
        "time": {
            "tlist": np.asarray(tlist),
        },
        "solution": {
            "u_plot": np.stack(u_plot, axis=0),
            "v_plot": np.stack(v_plot, axis=0),
            "w_plot": np.stack(w_plot, axis=0),
        },
        "steady_state": {
            "ubar": ubar,
            "vbar": vbar,
            "wbar": wbar,
        },
        "params": {
            "model": asdict(model),
            "numerical": asdict(num),
        },
        "plot_info": {
            "description_strings": build_plot_strings(model, num),
        },
    }

    return result


def save_result(
    result: dict,
    out_dir: str | Path,
    raw_config: dict,
) -> None:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    arrays_path = out_dir / "arrays.npz"
    np.savez_compressed(
        arrays_path,
        X=result["grid"]["X"],
        XP=result["grid"]["XP"],
        XC=result["grid"]["XC"],
        tlist=result["time"]["tlist"],
        u_plot=result["solution"]["u_plot"],
        v_plot=result["solution"]["v_plot"],
        w_plot=result["solution"]["w_plot"],
    )

    metadata = {
        "grid": {
            "N": int(result["grid"]["N"]),
            "dx": float(result["grid"]["dx"]),
            "L": float(result["grid"]["L"]),
        },
        "steady_state": {
            "ubar": float(result["steady_state"]["ubar"]),
            "vbar": float(result["steady_state"]["vbar"]),
            "wbar": float(result["steady_state"]["wbar"]),
        },
        "params": result["params"],
        "plot_info": result["plot_info"],
        "files": {
            "arrays": "arrays.npz",
        },
        "raw_config": raw_config,
    }

    with (out_dir / "meta.json").open("w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config_toml", type=str, required=True)
    args = parser.parse_args()

    exp_name, model, numerical, raw_config = load_config(args.config_toml)

    result = simulate_arks_1d_periodic(model, numerical)

    out_dir = Path("./experiments") / exp_name
    save_result(result, out_dir, raw_config)

    print(f"saved: {out_dir}")


if __name__ == "__main__":
    main()