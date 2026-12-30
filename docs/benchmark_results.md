# Where the thermal envelope helps and where it fails

Across 880 schedules, the batch engine produced 2,640 policy runs. The original output columns match the supplied [core](../experiments/evidence_lab/core.csv) and [stress](../experiments/evidence_lab/stress.csv) files. These are reproductions. The separate [development sweep](sensitivity_analysis.md) explores different parameters.

| Cohort | Policy | Post-onset stops | Early on fault trials | No stop on fault trials | False stops | Mean healthy downtime | Total hot seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| Core | A | 20/50 | 0 | 30 | 0/30 | 0% | 11,006 |
| Core | B | 40/50 | 0 | 10 | 0/30 | 0% | 5,712 |
| Core | C | 40/50 | 0 | 10 | 0/30 | 0% | 5,336 |
| Stress | A | 200/500 | 0 | 300 | 0/299 | 0% | 109,607 |
| Stress | B | 398/500 | 2 | 100 | 22/299 | 3.2854% | 56,476 |
| Stress | C | 400/500 | 0 | 100 | 6/299 | 1.0516% | 52,751 |

## Three checks before drawing a conclusion

**Read the denominators.** Seed 2055 is labeled normal, but its passive connector reaches the threshold. This excludes it from 300 potentially healthy stress trials. B stopped before or at 300 s on four stress schedules. Seeds 2055 and 2059 are normal schedules. Only 2325 and 2685 have an injected event in S04–S08, which explains the two early stops in the table.

**Look inside the average.** In stress, B minus C exposure averages 4.656 seconds per paired schedule (95% stratified bootstrap interval 4.479 to 4.845). The median and both quartiles are zero. In S04 alone B accumulates 103 hot seconds and C accumulates 209. Policy C's aggregate advantage does not extend to every scenario.

![Exposure in the overheating subset](../benchmarks/results/figures/exposure.svg)

**Keep a negative control.** In S08 the connector heats while the instrument reports a plausible near-steady value. No policy stops on any of those 110 schedules. Replay seed 2700, toggle evaluation truth and compare the observed and simulated connector temperatures. An independent measurement could distinguish a hidden resistance change from ordinary operation. No field performance follows from this simulation.

See the [generated report](../benchmarks/results/report.md) for latency, directional disagreements and intervals, and the [protocol](benchmark_methodology.md) for definitions.
