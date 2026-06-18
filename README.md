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

## Revision experiments (Major Revision, 2026)

The following experiments were added in response to the Major Revision of the TMBMC submission
(Reviewer 2 Major comments 5, 6, 7 and Reviewer 3 (2)).
All outputs are saved under `experiments/`.

### Running all revision experiments

```bash
make -jN revision_all
```

where `N` is the number of CPU cores (`nproc` to check).
Simulations within each batch (diagnostic runs and xi-sweep runs) are
independent and run in parallel; the plot steps run after all simulations
in each batch complete.

This runs in order:
1. Diagnostic simulations for all 5 original cases (experiments A, B, E)
2. xi-sweep simulations (experiments C, D)
3. All plots

### Running individual revision experiments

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

### Figure captions (draft)

**Figure (Exp A).** Mass conservation error
$|\sum_i u_i^n - \sum_i u_i^0|$ as a function of time for all five cases
(semi-log scale).
The error remains at machine-precision level ($\sim 10^{-13}$--$10^{-15}$),
confirming that the conservative scheme preserves the discrete mass to
floating-point accuracy throughout the entire simulation.

**Figure (Exp B).** Time history of $\min_i u_i^n$ for all five cases.
The discrete solution remains strictly non-negative under the adaptive
time-step condition (16), as expected from the theoretical analysis.

**Figure (Exp C/D).** Traveling pulse speed $c$ (left axis, circles) and
time-averaged peak amplitude $h_\mathrm{peak}$ (right axis, squares) as
functions of the repulsion coefficient $\xi$.
Each speed value is obtained by linear regression of the peak position in
$t \in [3.0, 5.0]$ with error bars indicating the standard error of the slope.
Parameters: $\chi = 4.0$, $d_w = 0.01$, $L = 1.0$, $U = 50.0$; other
parameters as in Table 1.
Speed increases monotonically with $\xi$, while amplitude decreases.

**Figure (Exp E).** Time history of the adaptive time step $\tau_{n+1}$
(semi-log scale) for all five cases.
The dashed horizontal line marks the base step $\tau = 10^{-5}$.
During the initial quiescent phase $\tau_{n+1} \approx \tau$; once the
pulse sharpens and $\|b^n\|_\infty$ grows, the adaptive bound in (16)
becomes active and $\tau_{n+1}$ falls below the base value,
demonstrating the effectiveness of the adaptive control.

## Citation

If you use this code in your research, please cite the following paper:

**TBA**  
(The full bibliographic information will be added after acceptance.)
