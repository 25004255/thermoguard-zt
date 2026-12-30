"""Statistical summaries. Never impute an unobserved response time."""

from itertools import combinations
from statistics import mean, median

import numpy as np

from .experiment import CONFIG, SCENARIOS, SWEEPS, run


def describe(group):
    policy = group[0]["policy"]
    events = [r for r in group if r["detected"] is not None]
    healthy = [r for r in group if r["healthy"]]
    hot = [r for r in group if r["reference_hot_s"] > 0]
    latencies = [r["latency_s"] for r in events if r["detected"]]
    return dict(
        suite=group[0]["suite"],
        policy=policy,
        n=len(group),
        eligible=len(events),
        detected=len(latencies),
        missed=sum(r["missed"] for r in events),
        early=sum(r["early"] for r in events),
        healthy=len(healthy),
        false_isolation=sum(r["false_isolation"] for r in healthy),
        hazardous=len(hot),
        hazard_stops=sum(r["stop_s"] is not None for r in hot),
        hot_s=median(r["hot_s"] for r in group),
        total_hot_s=sum(r["hot_s"] for r in group),
        latency_s=median(latencies) if latencies else None,
        downtime_pct=round(mean(r["downtime_pct"] for r in healthy), 4) if healthy else None,
        peak_c=max(r["peak_c"] for r in group),
    )


def summaries(data):
    return [describe([r for r in data if r["policy"] == policy]) for policy in "ABC"]


def sensitivity():
    for factor, values in {"baseline": [0], **SWEEPS}.items():
        for value in values:
            settings = {} if factor == "baseline" else {factor: value}
            for item in summaries(run("development", **settings))[1:]:
                yield dict(item, factor=factor, value=value)


def bootstrap(delta):
    """Percentile interval for the mean paired hot-time reduction.

    Each row is a scenario, each column a paired seed. Hold the scenario mix
    fixed and resample seeds independently within each scenario.
    """
    cfg = CONFIG["bootstrap"]
    rng = np.random.default_rng(cfg["seed"])
    n = delta.shape[1]
    sample = np.zeros(cfg["replicates"])
    for stratum in delta:
        sample += stratum[rng.integers(n, size=(len(sample), n))].mean(axis=1) / len(delta)
    return [round(float(x), 4) for x in np.percentile(sample, [2.5, 97.5])]


def pairs(data):
    groups = {p: {r["seed"]: r for r in data if r["policy"] == p} for p in "ABC"}
    if (
        len(data) != 3 * len(groups["A"])
        or not groups["A"].keys() == groups["B"].keys() == groups["C"].keys()
    ):
        raise ValueError("Missing or duplicate paired observations")
    rows, stats = [], []
    for a, b in combinations("ABC", 2):
        subset = []
        for seed, first in groups[a].items():
            second = groups[b][seed]
            if (
                first["scenario"] != second["scenario"]
                or first["reference_hot_s"] != second["reference_hot_s"]
            ):
                raise ValueError("Mismatched trajectories")
            subset.append(
                dict(
                    suite=first["suite"],
                    pair=f"{a}-{b}",
                    seed=seed,
                    scenario=first["scenario"],
                    first_detected=first["detected"],
                    second_detected=second["detected"],
                    first_false=first["false_isolation"],
                    second_false=second["false_isolation"],
                    delta_hot_s=first["hot_s"] - second["hot_s"],
                    delta_latency_s=first["latency_s"] - second["latency_s"]
                    if first["detected"] and second["detected"]
                    else None,
                )
            )
        rows.extend(subset)
        delta = np.array(
            [[r["delta_hot_s"] for r in subset if r["scenario"] == s] for s in SCENARIOS]
        )
        q1, md, q3 = np.percentile(delta, [25, 50, 75]).tolist()
        stats.append(
            dict(
                suite=subset[0]["suite"],
                pair=f"{a}-{b}",
                n=len(subset),
                eligible=sum(r["first_detected"] is not None for r in subset),
                first_only=sum(
                    r["first_detected"] is True and not r["second_detected"] for r in subset
                ),
                second_only=sum(
                    r["second_detected"] is True and not r["first_detected"] for r in subset
                ),
                false_first_only=sum(
                    r["first_false"] is True and not r["second_false"] for r in subset
                ),
                false_second_only=sum(
                    r["second_false"] is True and not r["first_false"] for r in subset
                ),
                median_s=md,
                q1_s=q1,
                q3_s=q3,
                mean_s=round(float(delta.mean()), 4),
                ci95_s=bootstrap(delta) if delta.shape[1] >= 30 else None,
            )
        )
    return rows, stats
