# ThermoGuard-ZT paired evaluation

Configuration `848cd8fcf59b6b500b5cab6923e9145871eb7cf4662803e038e01d5655012a14` · synthetic connector · Euler step 1 s · duration 900 s.

## Response to injected events

A response is an isolation after 300 s in S04–S08. This measures timing, not diagnosis. Misses had no stop. Early stops (≤300 s) on these trials are separate. Only responders enter median latency, so different case mixes can reverse apparent speed rankings. Healthy trials are S01–S03 with zero passive seconds at or above 57 °C. Their mean lost charging time is measured as a percentage of 900 s. The last column counts any isolation when the passive branch reached 57 °C, even if late.

| Suite | Policy | Responses | Misses | Early | Median latency (s) | False stops | Lost (%) | Peak (°C) | Stops on hot references |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| core | A | 20/50 | 30 | 0 | 9.5 | 0/30 | 0.0 | 111.938 | 10/30 |
| core | B | 40/50 | 10 | 0 | 34.5 | 0/30 | 0.0 | 77.751 | 20/30 |
| core | C | 40/50 | 10 | 0 | 20.5 | 0/30 | 0.0 | 77.751 | 20/30 |
| stress | A | 200/500 | 300 | 0 | 8.0 | 0/299 | 0.0 | 142.596 | 102/302 |
| stress | B | 398/500 | 100 | 2 | 54.0 | 22/299 | 3.2854 | 89.31 | 202/302 |
| stress | C | 400/500 | 100 | 0 | 22.5 | 6/299 | 1.0516 | 89.31 | 202/302 |

## Paired exposure differences

Exposure counts all samples with connector temperature ≥57 °C. Differences are first minus second, using every paired trajectory, including zeroes. Response disagreements count only S04–S08. Intervals are percentiles of 2,000 bootstrap means, resampling paired seeds within each scenario at fixed weights. Core has only ten seeds per scenario and is descriptive. Uncertainty excludes model error.

| Suite | Pair | n | First only | Second only | Median [Q1, Q3] (s) | Mean (s) | 95% interval (s) |
|---|---|---:|---:|---:|---:|---:|---|
| core | A-B | 80 | 0 | 20 | 0.0 [0.0, 0.0] | 66.175 | — |
| core | A-C | 80 | 0 | 20 | 0.0 [0.0, 0.0] | 70.875 | — |
| core | B-C | 80 | 0 | 0 | 0.0 [0.0, 0.0] | 4.7 | — |
| stress | A-B | 800 | 2 | 200 | 0.0 [0.0, 0.0] | 66.4137 | [66.2537, 66.5637] |
| stress | A-C | 800 | 0 | 200 | 0.0 [0.0, 0.0] | 71.07 | [70.9074, 71.2325] |
| stress | B-C | 800 | 0 | 2 | 0.0 [0.0, 0.0] | 4.6562 | [4.4788, 4.845] |

## What the aggregate conceals

![Healthy interruptions](figures/false-isolation.svg)

![Overheat exposure](figures/exposure.svg)

C reduced false stops relative to B, yet accumulated more exposure in the overheating scenario. In the blind spot, the reported value is plausible under the nominal model despite a higher hidden resistance. All policies miss that event. An additional independent observation would be needed to distinguish these states.

## Development sweep

Each row changes one factor on seeds 4000–4319 with stress dispersion. Resistance and ventilation spans are uniform half-widths about 0.10 Ω and 1.0 respectively. Delay is a first-order sensor time constant. The baseline uses the frozen Evidence Lab settings. Equal numeric margins do not imply equal effective bands. Compare B at ±8 °C with baseline C at a 2 °C margin. The same number of false stops on these development seeds does not establish equivalence or guarantee generalization. Confirmatory seeds 9000–9799 remain unused.

| Factor | Value | Policy | Responses | Median latency (s) | False stops | Lost (%) |
|---|---:|---|---:|---:|---:|---:|
| baseline | 0 | B | 159/200 | 55 | 10/120 | 4.1278 |
| baseline | 0 | C | 160/200 | 22.0 | 1/120 | 0.5074 |
| residual_c | 2 | B | 115/200 | 20 | 77/120 | 42.3732 |
| residual_c | 2 | C | 160/200 | 22.0 | 1/120 | 0.5074 |
| residual_c | 4 | B | 154/200 | 36.0 | 24/120 | 11.4592 |
| residual_c | 4 | C | 160/200 | 22.0 | 1/120 | 0.5074 |
| residual_c | 8 | B | 160/200 | 49.5 | 1/120 | 0.4657 |
| residual_c | 8 | C | 160/200 | 22.0 | 1/120 | 0.5074 |
| residual_c | 10 | B | 160/200 | 65.0 | 0/120 | 0.0 |
| residual_c | 10 | C | 160/200 | 22.0 | 1/120 | 0.5074 |
| margin_c | 1 | B | 159/200 | 55 | 10/120 | 4.1278 |
| margin_c | 1 | C | 151/200 | 15 | 7/120 | 3.8787 |
| margin_c | 4 | B | 159/200 | 55 | 10/120 | 4.1278 |
| margin_c | 4 | C | 160/200 | 36.5 | 0/120 | 0.0 |
| margin_c | 6 | B | 159/200 | 55 | 10/120 | 4.1278 |
| margin_c | 6 | C | 160/200 | 54.5 | 0/120 | 0.0 |
| persistence | 2 | B | 159/200 | 52 | 14/120 | 5.7704 |
| persistence | 2 | C | 160/200 | 19.0 | 1/120 | 0.5194 |
| persistence | 10 | B | 159/200 | 60 | 7/120 | 2.8991 |
| persistence | 10 | C | 160/200 | 27.0 | 1/120 | 0.4732 |
| noise_c | 0.18 | B | 159/200 | 55 | 9/120 | 3.6861 |
| noise_c | 0.18 | C | 160/200 | 21.5 | 1/120 | 0.5074 |
| noise_c | 0.84 | B | 159/200 | 55 | 10/120 | 3.9981 |
| noise_c | 0.84 | C | 160/200 | 23.0 | 2/120 | 0.6676 |
| resistance_span | 0.007 | B | 160/200 | 35.5 | 5/120 | 2.2843 |
| resistance_span | 0.007 | C | 160/200 | 21.0 | 0/120 | 0.0 |
| resistance_span | 0.025 | B | 159/200 | 55 | 13/120 | 5.8139 |
| resistance_span | 0.025 | C | 159/200 | 25 | 5/120 | 2.2028 |
| ventilation_span | 0.14 | B | 160/200 | 35.5 | 0/120 | 0.0 |
| ventilation_span | 0.14 | C | 160/200 | 21.0 | 0/120 | 0.0 |
| ventilation_span | 0.5 | B | 159/200 | 55 | 19/118 | 8.2608 |
| ventilation_span | 0.5 | C | 159/200 | 25 | 7/118 | 1.9708 |
| demand_scale | 0.85 | B | 160/200 | 51.5 | 0/120 | 0.0 |
| demand_scale | 0.85 | C | 160/200 | 27.5 | 1/120 | 0.4657 |
| demand_scale | 1.15 | B | 156/200 | 41.0 | 8/106 | 3.5734 |
| demand_scale | 1.15 | C | 158/200 | 20.0 | 3/106 | 0.8795 |
| delay_s | 1 | B | 159/200 | 55 | 11/120 | 4.613 |
| delay_s | 1 | C | 160/200 | 20.0 | 1/120 | 0.5074 |
| delay_s | 10 | B | 159/200 | 55 | 9/120 | 3.587 |
| delay_s | 10 | C | 160/200 | 24.5 | 1/120 | 0.4954 |

## Reproduction and scope

The vectorized batch implementation follows the supplied Evidence Lab schedules, with independent branches and no manual reset. It captures first-stop evidence and a passive reference. It assumes valid telemetry envelopes and omits transport authentication. Replay uses the live engine including authentication and checks first decision, exposure and peak against the stored trial. Neither suite is a new holdout. All thresholds and plant constants are illustrative. No field safety claims.

Run `python -m benchmarks.monte_carlo --output scratch` from the repository root. Check config.json for seeds and parameters. The manifest records the working source hash separately from Git HEAD and hashes text with LF line endings.
