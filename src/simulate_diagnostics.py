"""
実験 A (質量保存誤差), B (min u), E (適応タイムステップ履歴) 用の診断シミュレーション．
main.py と同一の ARKS スキームを走らせながら，各プロット保存タイミングで
質量誤差・最小値・タイムステップを記録して CSV に出力する．

Usage:
    uv run python ./src/simulate_diagnostics.py --config_toml ./configs/traveling_slow.toml
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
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


def load_config(config_toml: str | Path) -> tuple[str, ModelParams, NumericalParams]:
    config_toml = Path(config_toml)
    with config_toml.open("rb") as f:
        config = tomllib.load(f)
    exp_name = config["exp_name"]
    model = ModelParams(**config["model"])
    numerical = NumericalParams(**config["numerical"])
    return exp_name, model, numerical


def apply_periodic_extension_u(u: np.ndarray) -> None:
    u[-1] = u[1]
    u[0] = u[-2]


def apply_periodic_extension_vw(z: np.ndarray) -> None:
    z[0] = z[-3]
    z[-1] = z[2]


def simulate_with_diagnostics(
    model: ModelParams,
    num: NumericalParams,
) -> dict:
    """
    main.py の simulate_arks_1d_periodic と同一スキームで走らせ，
    各 plot_time 間隔で診断量を記録して返す．
    """
    dx = num.dx
    L = model.L
    N = int(round(L / dx))

    ubar = model.u0_total_mass / model.L
    vbar = ubar * model.al / model.be
    wbar = ubar * model.ga / model.de

    # 基準タイムステップ（論文式 (16) の τ）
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

    # 初期質量の合計（dx なし）: 実験 A の基準値
    initial_mass_sum = float(np.sum(u[1:N + 1]))

    tlist = [0.0]
    mass_error_list = [0.0]
    min_u_list = [float(np.min(u[1:N + 1]))]
    tau_list = [tau]
    b_infty_list = [0.0]
    adaptive_bound_list = [tau]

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
        b_infty = float(np.max(np.abs(b)))

        # 論文式 (16): τ_{n+1} = min{τ, ε h² / (2 a_u + h ‖b^n‖_∞)}
        adaptive_bound = num.eps * dx * dx / (2.0 * model.au + dx * b_infty)
        dt = min(tau, adaptive_bound)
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

            mass_sum = float(np.sum(u_p[1:N + 1]))
            mass_error = abs(mass_sum - initial_mass_sum)
            min_u = float(np.min(u_p[1:N + 1]))

            tlist.append(now_time)
            mass_error_list.append(mass_error)
            min_u_list.append(min_u)
            tau_list.append(dt)
            b_infty_list.append(b_infty)
            adaptive_bound_list.append(adaptive_bound)

            max_error = max(
                np.max(np.abs(u - u_p)),
                np.max(np.abs(v - v_p)),
                np.max(np.abs(w - w_p)),
            )

            if n_plot % 1000 == 0:
                print(
                    f"  t = {now_time:.6f}, "
                    f"mass_err = {mass_error:.3e}, "
                    f"min_u = {min_u:.6f}, "
                    f"dt = {dt:.3e}"
                )

            if max_error <= num.stop_error:
                print(f"  収束: t = {now_time:.6f}, max_error = {max_error:.3e}")
                break

        u = u_p
        v = v_p
        w = w_p

    return {
        "t": np.asarray(tlist),
        "mass_error": np.asarray(mass_error_list),
        "min_u": np.asarray(min_u_list),
        "tau": np.asarray(tau_list),
        "b_infty": np.asarray(b_infty_list),
        "adaptive_bound": np.asarray(adaptive_bound_list),
    }


def save_diagnostics(diag: dict, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    t = diag["t"]

    np.savetxt(
        out_dir / "mass_error.csv",
        np.column_stack([t, diag["mass_error"]]),
        delimiter=",",
        header="t,mass_error",
        comments="",
    )

    np.savetxt(
        out_dir / "min_u.csv",
        np.column_stack([t, diag["min_u"]]),
        delimiter=",",
        header="t,min_u",
        comments="",
    )

    np.savetxt(
        out_dir / "tau_history.csv",
        np.column_stack([t, diag["tau"], diag["b_infty"], diag["adaptive_bound"]]),
        delimiter=",",
        header="t,tau,b_infty,adaptive_bound",
        comments="",
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config_toml", type=str, required=True)
    args = parser.parse_args()

    exp_name, model, numerical = load_config(args.config_toml)
    print(f"診断シミュレーション開始: {exp_name}")

    diag = simulate_with_diagnostics(model, numerical)

    out_dir = Path("./experiments") / exp_name / "diagnostics"
    save_diagnostics(diag, out_dir)
    print(f"保存完了: {out_dir}")


if __name__ == "__main__":
    main()
