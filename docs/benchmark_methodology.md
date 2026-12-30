# Reproducing a paired charging experiment

The experimental unit is one connector under one seeded schedule. Three policy branches and one passive reference see that schedule. Only the three interventions count as policy runs. The supplied Evidence Lab cohorts are known to the team. They measure reproducibility under stated assumptions and cannot serve as a blind confirmatory test.

## Protocol

1. From the repository root after setup, run `.venv\Scripts\python.exe -m benchmarks.monte_carlo --output scratch`. This leaves the committed evidence untouched. Omit the output argument to refresh `benchmarks/results` deliberately.
2. Compare `config.json` and the configuration hash in `manifest.json` first. Check Python, NumPy, Pydantic and the working source hash. Git HEAD describes the base commit at execution time and may precede uncommitted changes. Text digests use UTF-8 with normalized LF endings. The timestamp varies.
3. Run `.venv\Scripts\python.exe -m pytest tests/test_benchmark.py`. The tests check the frozen CSV columns against the supplied files, regenerate the primary batches and compare selected trials against the authenticated live engine. Choose seed 2325 or 2700 in the explorer to inspect a pre-event stop or a missed event.

| Cohort | Seeds, inclusive | Per scenario | Conditions | Use |
|---|---|---:|---:|---|
| Core | 1000–1079 | 10 | 80 | Reproduce nominal dispersion |
| Stress | 2000–2799 | 100 | 800 | Reproduce widened dispersion |
| Development | 4000–4319 | 40 | 320 per setting | Explore sensitivity |
| Reserved | 9000–9799 | 100 | 800 planned | Unused, requires a separate preregistered run |

Within each cohort, contiguous seed blocks follow the eight scenarios in [config.json](../benchmarks/results/config.json). Each NumPy generator draws ambient temperature, resistance, ventilation, load and then 900 Gaussian errors. All branches draw on identical exogenous inputs. At time zero both plant nodes, sensor, estimate and envelope start at ambient temperature. Each subsequent 1 s step advances the two coupled plant nodes from their common previous state, updates a lagged observation and then evaluates the controllers. A stop at tick t changes current at t+1. No automatic restart occurs.

The [batch implementation](../benchmarks/experiment.py) assumes the messages are authenticated. It omits transport, persistence to SQLite and manual recovery. Its decision function sees observations, model bands and timing state. The passive trajectory never feeds a controller. The [replay path](../benchmarks/monte_carlo.py) creates a separate live session per seed and compares first stop, reason, peak and thermal exposure against the stored rows. A changed source hash or dependency version also produces a warning. Reproducing an old physical schedule after a code change may require restoring the archived source.

## Estimands

For S04–S08, the first affected sample is tick 301. A first stop after 300 counts as an operational response regardless of cause. Stops by 300 are early. No stop means missed. Latency is stop time minus 300 only for responses. These are event metrics, distinct from whether a passive trajectory physically reached the illustrative threshold.

For S01–S03, include a trial in the healthy denominator only when its passive trajectory never reaches 57 °C. Any interruption then counts as false. Average lost charging percentage across all healthy trials, including zeroes. For physical exposure count one second per connector sample at or above 57 °C in each independent branch. Peak temperature is the maximum connector sample including initial state.

[Paired differences](../benchmarks/results/paired_results.csv) subtract the second policy from the first within a seed. Exposure uses every pair. Latency differences require two responses. Binary discordance counts include one-sided responses in either direction. Stress intervals use 2,000 paired resamples with replacement inside each scenario, keeping its weight fixed. The 2.5th and 97.5th percentiles of the mean exposure difference quantify Monte Carlo variability under these inputs. They do not quantify uncertainty in real equipment or campus frequencies.
