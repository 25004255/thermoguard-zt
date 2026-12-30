# Monitoring model and simulation assumptions

Only the simulated plant generates temperatures. All numbers are illustrative.
The 57 °C trigger, 40 °C recovery gate and timers have no field calibration.

## Timing and separation

A `Session` simulates one connector. Instantiate one session per charger, with
a common run ID and distinct charger IDs. A, B and C start at the same ambient
temperature with the same external random draws. Their plants, currents,
estimators, intervention snapshots and controllers are independent. For the
same seed, the four uniform draws select ambient, baseline resistance, cooling
scale and load in Evidence Lab order. Sensor noise is sampled up front. Ticks
1–300 complete before the scenario change. A decision after tick t affects
the applied current in interval t+1. No intervention rewrites an earlier sample.

The independent plant uses conductances 1.2 and 0.60 times the cooling scale
for the connector-to-housing and housing-to-air links respectively (the scale
applies only to the second link). A ventilation dip halves the second link for
60 seconds. Given previous connector and housing temperatures, compute the
inter-node flow once and subtract/add it in the respective heat balances.
Capacities are 18 and 48 J/K. Optional `vary_capacity=True` varies each
independently by up to 3% using a separate random stream. Benchmark defaults
retain fixed capacities for reproducibility. The sensor approaches the updated
connector temperature with a 4 s time constant before adding noise or applying
the scenario's observation override.

For a = G12/C1, b = G12/C2 and c = G2a/C2, the fastest plant time constant is
2 / (a+b+c+√((a+b+c)²−4ac)). The largest loss rate occurs at the smallest
capacities and largest conductances by the generalized Rayleigh quotient.
The session checks that the 1 s step does not exceed this minimum time
constant. This nonoscillation check does not guarantee accurate integration
for arbitrary parameters. The estimator convergence test compares Euler
solutions at successively smaller steps against constant-input exponential
relaxation toward Ta + I²R/G, with time constant C/G.

## Detection

Only serialized telemetry enters the monitoring path. Simulated per-charger
keys are generated in memory and discarded with the session. Successful HMAC
verification authenticates bytes, not the truth of a physical measurement.
The detector has no input for scenario identity or hidden temperature. The
simulation joins ground truth to the output *after* the decision.

- A trips on measured temperature ≥ 57 °C. Its displayed nominal interval is
  informational. A does not use the interval for detection.
- B also tests the signed sensor-minus-model residual against ±6 °C.
- C instead uses the nominal uncertainty interval plus a 2 °C observation
  allowance on each side. Neither this allowance nor the interval is a
  statistical confidence interval.
- B and C require five consecutive violations in the same direction.
  Overtemperature bypasses persistence for every policy.
- The nominal model integrates (I²R − G(T − Ta))/C. Default parameters are
  R=0.10 Ω, G=0.40 W/K and C=48 J/K. The enclosure uses R in [0.09, 0.11],
  G in [0.32, 0.52] and C in [39, 60]. At fixed measured inputs and
  dt ≤ 39/0.52 seconds, the Euler map is nondecreasing in initial temperature.
  For each endpoint select G based on whether that endpoint exceeds ambient,
  then C according to net heat flow. This encloses discrete single-node
  trajectories initialized inside the interval under these parameter bounds.
  It gives no such guarantee for the two-node plant, changing sensor bias,
  delays, noisy inputs or unobserved local heating.

## Incomplete data and recovery

The independent simulation clock calls `Monitor.observe` once every second,
including when there is no complete packet. Invalid or absent packets never
advance accepted ordering or the thermal estimate. They interrupt persistence.
After a packet gap, the next authenticated complete measurement anchors both
the estimate and the interval. A biased reading can therefore bias resync.
With only the temperature missing, valid current and ambient still update the
estimate. Eight successive seconds without complete observations cause a
timeout regardless of invalid reports.

Isolation keeps applied current at zero. Five consecutive authenticated,
in-band, zero-current observations below 40 °C for both measured and estimated
temperature permit RECOVERY. Losing those conditions blocks recovery again.
Only explicit simulated maintenance confirmation releases the latch and
removes the scenario fault for that branch. Continuous sensor loss prevents
confirmation. This behavior teaches a manual interlock, not a procedure for
servicing electrical installations. A plausible reported temperature can
conceal dangerous simulated heating, especially in the blind-spot scenario.
