# One-factor sensitivity analysis

The development study uses the same 320 schedules at all 20 settings, including baseline. The random draws and all other factors remain fixed. Policies B and C are the comparison of interest. The reference distribution uses stress dispersion. Every setting has 200 injected events and up to 120 healthy schedules.

| Factor | Low → high | B false stops | C false stops | C median response delay |
|---|---|---|---|---|
| Same-side persistence | 2 → 10 samples | 14/120 → 7/120 | 1/120 → 1/120 | 19 → 27 s |
| Noise standard deviation | 0.18 → 0.84 °C | 9/120 → 10/120 | 1/120 → 2/120 | 21.5 → 23 s |
| Resistance half-width | 0.007 → 0.025 Ω | 5/120 → 13/120 | 0/120 → 5/120 | 21 → 25 s |
| Ventilation multiplier half-width | 0.14 → 0.50 | 0/120 → 19/118 | 0/120 → 7/118 | 21 → 25 s |
| Demand multiplier | 0.85 → 1.15 | 0/120 → 8/106 | 1/120 → 3/106 | 27.5 → 20 s |
| Sensor time constant | 1 → 10 s | 11/120 → 9/120 | 1/120 → 1/120 | 20 → 24.5 s |

Ventilation and resistance vary uniformly around 1 and 0.10 Ω respectively. Higher load can push nominally healthy scenarios above 57 °C on the passive branch, reducing eligibility. The reported conditional rates therefore need their denominators. A shorter median delay can reflect a changed responder mix. At demand multiplier 1.15 C responded in 158 of 200 events, down from 160 at 0.85.

This design isolates individual changes but leaves interactions unresolved. The finite sample gives little precision for rare stops. For tolerance changes see the [ablation study](ablation_study.md). The [full table](../benchmarks/results/report.md) includes healthy downtime. See [metrics.py](../benchmarks/metrics.py) for aggregation and [experiment.py](../benchmarks/experiment.py) for the sweep grid.
