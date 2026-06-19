## Environment setup

To set up the computational environment, first install `uv`, and then run:

```bash
make install
```

## Running the experiments

To reproduce all experiments reported in the paper, run:

```bash
make -jN run_all
```

where `N` is the number of CPU cores available (`nproc` to check).
The five cases are independent and run in parallel; using `N=5` on a
machine with at least 5 cores gives the best wall-clock time.

To run individual cases separately:

```bash
make run_traveling_slow
make run_traveling_fast
make run_bouncing_2pulse
make run_bouncing_4pulse
make run_breathing
```

## Additional experiments

The following experiments provide quantitative analysis supplementing the paper.
All outputs are saved under `experiments/`.

### Running all additional experiments

```bash
make -jN revision_all
```

where `N` is the number of CPU cores (`nproc` to check).
Simulations within each batch run in parallel; plots follow after each batch completes.

### Running individual experiments

**Experiment A — Mass conservation error:**

```bash
make revision_exp_A
```

Output: `experiments/<case>/diagnostics/mass_error.csv` (per case),
`experiments/revision_plots/mass_error_all_cases.png`

**Experiment B — Non-negativity of u:**

```bash
make revision_exp_B
```

Output: `experiments/<case>/diagnostics/min_u.csv` (per case),
`experiments/revision_plots/min_u_all_cases.png`

**Experiments C & D — Traveling pulse speed and amplitude vs. xi:**

```bash
make revision_exp_C_D
```

Output: `experiments/revision_plots/speed_vs_xi.csv`,
`experiments/revision_plots/amplitude_vs_xi.csv`,
`experiments/revision_plots/speed_amplitude_vs_xi.png`

**Experiment E — Adaptive time step history:**

```bash
make revision_exp_E
```

Output: `experiments/<case>/diagnostics/tau_history.csv` (per case),
`experiments/revision_plots/tau_history_all_cases.png`

## Citation

If you use this code in your research, please cite the following paper:

**TBA**  
(The full bibliographic information will be added after acceptance.)
