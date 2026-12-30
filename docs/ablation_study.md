# Separating tolerance from model structure

Policy A removes the physical consistency checks. B adds a fixed tolerance around a single prediction. C replaces that fixed interval with a propagated band plus a measurement margin. The direct threshold and the missing-sensor timeout remain active in all three. Stress A avoids false stops while missing 300 of 500 fault trials. Removing the physical checks changes which events are observable.

## Matched development operating points

| Policy and tolerance | Responses | False isolations | Median latency | Healthy downtime |
|---|---:|---:|---:|---:|
| B ±2 °C | 115/200 | 77/120 | 20 s | 42.3732% |
| B ±6 °C | 159/200 | 10/120 | 55 s | 4.1278% |
| B ±8 °C | 160/200 | 1/120 | 49.5 s | 0.4657% |
| C +2 °C each side | 160/200 | 1/120 | 22 s | 0.5074% |
| B ±10 °C | 160/200 | 0/120 | 65 s | 0% |
| C +4 °C each side | 160/200 | 0/120 | 36.5 s | 0% |

At the same numeric allowance of 2 °C, C already includes uncertainty from model propagation. Comparing those rows alone would conflate interval width and structure. Widening B to 8 °C reproduces C's baseline false-stop count and response count on these seeds. C has lower median latency while B loses slightly less charging time. At the zero-observed-false-stop pair, C again has lower median latency. These are post hoc matches. A single false stop can shift the ordering. Zero observed events does not prove zero risk.

The experiment cannot establish that one algorithm dominates at a common population false-stop rate. Before testing reserved seeds, freeze the selected tolerances, primary endpoint, scenario weights and tie rule. Keep the original suites unchanged. [Reproduction details](benchmark_methodology.md) and [all operating points](../benchmarks/results/report.md) accompany this comparison.
