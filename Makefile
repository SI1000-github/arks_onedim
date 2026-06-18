install:
	uv python pin 3.11
	uv venv
	uv pip sync requirements.txt

run_all:
	make run_traveling_slow
	make run_traveling_fast
	make run_bouncing_2pulse
	make run_bouncing_4pulse
	make run_breathing

run_traveling_slow:
	uv run python ./src/main.py --config_toml ./configs/traveling_slow.toml
	uv run python ./src/plot_figure.py --config_toml ./configs/traveling_slow.toml
	uv run python ./src/plot_frames.py --config_toml ./configs/traveling_slow.toml --plot_dt 0.01 --plot_time_range "[8.0, 10.0]"

run_traveling_fast:
	uv run python ./src/main.py --config_toml ./configs/traveling_fast.toml
	uv run python ./src/plot_figure.py --config_toml ./configs/traveling_fast.toml
	uv run python ./src/plot_frames.py --config_toml ./configs/traveling_fast.toml --plot_dt 0.01 --plot_time_range "[8.0, 10.0]"

run_bouncing_2pulse:
	uv run python ./src/main.py --config_toml ./configs/bouncing_2pulse.toml
	uv run python ./src/plot_figure.py --config_toml ./configs/bouncing_2pulse.toml --t_range "[490.0, 500.0]"
	uv run python ./src/plot_frames.py --config_toml ./configs/bouncing_2pulse.toml --plot_dt 0.01 --plot_time_range "[498.0, 500.0]"

run_bouncing_4pulse:
	uv run python ./src/main.py --config_toml ./configs/bouncing_4pulse.toml
	uv run python ./src/plot_figure.py --config_toml ./configs/bouncing_4pulse.toml --t_range "[490.0, 500.0]"
	uv run python ./src/plot_frames.py --config_toml ./configs/bouncing_4pulse.toml --plot_dt 0.01 --plot_time_range "[498.0, 500.0]"

run_breathing:
	uv run python ./src/main.py --config_toml ./configs/breathing.toml
	uv run python ./src/plot_figure.py --config_toml ./configs/breathing.toml --t_range "[490.0, 500.0]"
	uv run python ./src/plot_frames.py --config_toml ./configs/breathing.toml --plot_dt 0.01 --plot_time_range "[498.0, 500.0]"

# compare:
# 	uv run python ./src/plot_compare_frames.py --config_toml $(CONFIG) --frame1 3.7 --frame2 3.75

# ============================================================
# Revision experiments (Major Revision 対応, 2026)
# ============================================================
# 実験 A/B/E: 5 ケース全てで診断シミュレーションを実行（質量誤差・非負性・適応 dt）
# 実験 C/D: xi sweep シミュレーション実行 + 速度・振幅計算

revision_diagnostics_traveling_slow:
	uv run python ./src/simulate_diagnostics.py --config_toml ./configs/traveling_slow.toml

revision_diagnostics_traveling_fast:
	uv run python ./src/simulate_diagnostics.py --config_toml ./configs/traveling_fast.toml

revision_diagnostics_bouncing_2pulse:
	uv run python ./src/simulate_diagnostics.py --config_toml ./configs/bouncing_2pulse.toml

revision_diagnostics_bouncing_4pulse:
	uv run python ./src/simulate_diagnostics.py --config_toml ./configs/bouncing_4pulse.toml

revision_diagnostics_breathing:
	uv run python ./src/simulate_diagnostics.py --config_toml ./configs/breathing.toml

revision_diagnostics:
	make revision_diagnostics_traveling_slow
	make revision_diagnostics_traveling_fast
	make revision_diagnostics_bouncing_2pulse
	make revision_diagnostics_bouncing_4pulse
	make revision_diagnostics_breathing

revision_exp_A:
	make revision_diagnostics
	uv run python ./src/plot_revision_A_mass_error.py

revision_exp_B:
	make revision_diagnostics
	uv run python ./src/plot_revision_B_min_u.py

revision_exp_E:
	make revision_diagnostics
	uv run python ./src/plot_revision_E_tau_history.py

revision_xi_sweep_xi050:
	uv run python ./src/main.py --config_toml ./configs/xi_sweep_xi050.toml

revision_xi_sweep_xi100:
	uv run python ./src/main.py --config_toml ./configs/xi_sweep_xi100.toml

revision_xi_sweep_xi150:
	uv run python ./src/main.py --config_toml ./configs/xi_sweep_xi150.toml

revision_xi_sweep_xi200:
	uv run python ./src/main.py --config_toml ./configs/xi_sweep_xi200.toml

revision_xi_sweep_xi250:
	uv run python ./src/main.py --config_toml ./configs/xi_sweep_xi250.toml

revision_xi_sims:
	make revision_xi_sweep_xi050
	make revision_xi_sweep_xi100
	make revision_xi_sweep_xi150
	make revision_xi_sweep_xi200
	make revision_xi_sweep_xi250

revision_exp_C_D:
	make revision_xi_sims
	uv run python ./src/compute_speed_amplitude.py
	uv run python ./src/plot_revision_CD_speed_amplitude.py

revision_all:
	make revision_diagnostics
	uv run python ./src/plot_revision_A_mass_error.py
	uv run python ./src/plot_revision_B_min_u.py
	uv run python ./src/plot_revision_E_tau_history.py
	make revision_exp_C_D
