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
