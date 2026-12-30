"""Batched Evidence Lab dynamics, with independent state columns A, B, C and passive.

The observation-only decision step never receives the scenario, hidden parameters
or either plant temperature. Random draws stay in the original Evidence Lab order.
"""

import numpy as np

SCENARIOS = (
    "normal",
    "load_change",
    "ventilation_change",
    "overheating",
    "sensor_stuck",
    "hidden_overheating",
    "missing_sensor",
    "blind_spot",
)
SUITES = {"core": (1000, 10), "stress": (2000, 100)}
SWEEPS = {
    "residual_c": [2, 4, 8, 10],
    "margin_c": [1, 4, 6],
    "persistence": [2, 10],
    "noise_c": [0.18, 0.84],
    "resistance_span": [0.007, 0.025],
    "ventilation_span": [0.14, 0.5],
    "demand_scale": [0.85, 1.15],
    "delay_s": [1, 10],
}
CONFIG = {
    "version": "4.0.0",
    "duration_s": 900,
    "dt_s": 1,
    "onset_s": 300,
    "hot_c": 57,
    "residual_c": 6,
    "margin_c": 2,
    "persistence": 5,
    "timeout_s": 8,
    "nominal_r_ohm": 0.1,
    "nominal_g_w_k": 0.4,
    "nominal_c_j_k": 48,
    "band_r_ohm": [0.09, 0.11],
    "band_g_w_k": [0.32, 0.52],
    "band_c_j_k": [39, 60],
    "plant_c1_j_k": 18,
    "plant_c2_j_k": 48,
    "g12_w_k": 1.2,
    "g2a_w_k": 0.60,
    "fault_r_ohm": 0.48,
    "delay_s": 4,
    "ambient_c": [26, 32],
    "load_a": [7.4, 8.4],
    "demand_scale": 1,
    "core": {"noise_c": 0.18, "resistance_span": 0.007, "ventilation_span": 0.14},
    "stress": {"noise_c": 0.42, "resistance_span": 0.017, "ventilation_span": 0.38},
    "scenarios": list(SCENARIOS),
    "seeds": {name: [base, base + 8 * k - 1] for name, (base, k) in SUITES.items()},
    "development": [4000, 4319],
    "reserved_unseen": [9000, 9799],
    "sweeps": SWEEPS,
    "bootstrap": {"seed": 18129, "replicates": 2000},
}


def decide(measured, missing, nominal, lower, upper, streak, gap, cfg):
    """Compute one step of signed persistence, with common direct and gap alarms."""
    lo = nominal - cfg["residual_c"]
    hi = nominal + cfg["residual_c"]
    lo[:, 2] = lower[:, 2] - cfg["margin_c"]
    hi[:, 2] = upper[:, 2] + cfg["margin_c"]
    lo[:, 0] = lower[:, 0] - cfg["margin_c"]
    hi[:, 0] = upper[:, 0] + cfg["margin_c"]
    direction = np.where(missing, 0, (measured > hi).astype(int) - (measured < lo))
    streak = np.where(direction * streak > 0, streak + direction, direction)
    streak[:, 0] = 0
    gap = np.where(missing, gap + 1, 0)
    direct = (~missing) & (measured >= cfg["hot_c"])
    streak[direct] = 0
    alarm = direct | (gap >= cfg["timeout_s"]) | (abs(streak) >= cfg["persistence"])
    alarm[:, 3] = False
    return alarm, streak, gap, lo, hi


def run(suite: str, *, k: int | None = None, **overrides) -> list[dict]:
    """Run equal numbers of seeds per scenario. Sweep only on development seeds."""
    if overrides and (suite != "development" or not overrides.keys() <= SWEEPS.keys()):
        raise ValueError("Only declared development factors may be changed")
    base, count = (4000, 40) if suite == "development" else SUITES[suite]
    k = count if k is None else k
    if not 1 <= k <= count:
        raise ValueError("Invalid sample size")
    cfg = CONFIG | CONFIG["core" if suite == "core" else "stress"] | overrides
    seeds = range(base, base + 8 * k)
    scene = np.repeat(np.arange(8), k)[:, None]
    rngs = [np.random.default_rng(x) for x in seeds]

    def uniform(a, b):
        return np.array([r.uniform(a, b) for r in rngs])[:, None]

    ta = uniform(*cfg["ambient_c"])
    span = cfg["resistance_span"]
    r0 = uniform(round(0.1 - span, 6), round(0.1 + span, 6))
    span = cfg["ventilation_span"]
    cooling = uniform(round(1 - span, 6), round(1 + span, 6))
    load = uniform(*cfg["load_a"])
    steps = cfg["duration_s"]
    noise = np.array([r.normal(0, cfg["noise_c"], steps) for r in rngs])
    plant = np.repeat(ta, 4, axis=1)
    shell, sense, nominal, low, high, peak = (plant.copy() for _ in range(6))
    stop, streak, gap, hot, lost = (np.zeros(plant.shape, int) for _ in range(5))
    evidence = {}
    onset = cfg["onset_s"]
    c1, c2 = cfg["plant_c1_j_k"], cfg["plant_c2_j_k"]
    a, b = cfg["g12_w_k"] / c1, cfg["g12_w_k"] / c2
    c = cfg["g2a_w_k"] * (1 + span) / c2
    fastest = (a + b + c + np.sqrt((a + b + c) ** 2 - 4 * a * c)) / 2
    if cfg["dt_s"] != 1 or fastest > 0.1 or cfg["delay_s"] < 1:
        raise ValueError("Unsupported Euler step or thermal time constant")
    before = np.where(scene == 1, 2.0, np.where((scene == 4) | (scene == 5), 0.0, load))
    fault = np.isin(scene, [3, 5, 7])
    stuck = (scene == 4) | (scene == 5)
    for t in range(steps):
        active = t >= onset
        demand = np.where(scene == 7, 6.0, load if active else before) * cfg["demand_scale"]
        current = np.where(stop, 0.0, demand)
        lost += (stop > 0) & (demand > 0)
        r = np.where(fault & active, cfg["fault_r_ohm"], r0)
        g = cfg["g2a_w_k"] * cooling * np.where((scene == 2) & active & (t < onset + 60), 0.5, 1.0)
        flow = cfg["g12_w_k"] * (plant - shell)
        plant, shell = (
            plant + (current**2 * r - flow) / c1,
            shell + (flow - g * (shell - ta)) / c2,
        )
        sense += (plant - sense) / cfg["delay_s"]
        measured = sense + noise[:, t, None]
        if active:
            measured = np.where(stuck, ta, measured)
            measured = np.where(scene == 7, ta + 9.0, measured)
        missing = (scene == 6) & active
        hot += plant >= cfg["hot_c"]
        peak = np.maximum(peak, plant)
        nominal += (
            current**2 * cfg["nominal_r_ohm"] - cfg["nominal_g_w_k"] * (nominal - ta)
        ) / cfg["nominal_c_j_k"]
        qlo = current**2 * cfg["band_r_ohm"][0] - cfg["band_g_w_k"][1] * (low - ta)
        qhi = current**2 * cfg["band_r_ohm"][1] - cfg["band_g_w_k"][0] * (high - ta)
        cmin, cmax = cfg["band_c_j_k"]
        low += qlo / np.where(qlo >= 0, cmax, cmin)
        high += qhi / np.where(qhi >= 0, cmin, cmax)
        if not np.all((low <= nominal + 1e-8) & (nominal <= high + 1e-8)):
            raise ArithmeticError("Nominal estimator escaped its parameter bounds")
        alarm, streak, gap, lo, hi = decide(measured, missing, nominal, low, high, streak, gap, cfg)
        first = (stop == 0) & alarm
        stop[first] = t + 1
        for j, i in zip(*np.nonzero(first), strict=True):
            reading = None if missing[j, 0] else float(measured[j, i])
            reason = (
                "TIMEOUT"
                if reading is None
                else "OVERHEAT"
                if reading >= cfg["hot_c"]
                else "SENSOR_SUSPECT"
                if streak[j, i] < 0
                else "UNEXPECTED_HEATING"
            )
            evidence[j, i] = dict(
                reason=reason,
                sensor_c=reading,
                predicted_c=float(nominal[j, i]),
                lower_bound_c=float(lo[j, i]),
                upper_bound_c=float(hi[j, i]),
                streak=abs(int(streak[j, i])),
            )
    rows = []
    for j, seed in enumerate(seeds):
        s = int(scene[j, 0])
        healthy = s < 3 and not hot[j, 3]
        for i, policy in enumerate("ABC"):
            event = int(stop[j, i])
            detected = event > onset if s >= 3 else None
            early = 0 < event <= onset if s >= 3 else None
            rows.append(
                dict(
                    suite=suite,
                    scenario=SCENARIOS[s],
                    seed=seed,
                    policy=policy,
                    reference_peak_c=round(float(peak[j, 3]), 3),
                    reference_hot_s=int(hot[j, 3]),
                    peak_c=round(float(peak[j, i]), 3),
                    hot_s=int(hot[j, i]),
                    stop_s=event or None,
                    detected=detected,
                    early=early,
                    missed=event == 0 if s >= 3 else None,
                    latency_s=event - onset if detected else None,
                    healthy=healthy,
                    false_isolation=event > 0 if healthy else None,
                    downtime_pct=round(100 * float(lost[j, i]) / steps, 3) if healthy else None,
                    **evidence.get(
                        (j, i),
                        dict(
                            reason=None,
                            sensor_c=None,
                            predicted_c=None,
                            lower_bound_c=None,
                            upper_bound_c=None,
                            streak=None,
                        ),
                    ),
                )
            )
    return rows
