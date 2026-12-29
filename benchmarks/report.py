"""Portable Markdown and dependency-free SVG reports for the synthetic cohorts."""


def bars(folder, title, name, values):
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 620 204" width="620" height="204">',
        '<rect width="620" height="204" fill="#f5f9fc"/>',
        '<g font-family="Segoe UI, sans-serif" fill="#172a3b" font-size="16">',
        f'<text x="20" y="32" font-weight="bold">{title}</text>',
    ]
    for i, (label, value, color) in enumerate(
        zip("ABC", values, ["#52647b", "#976028", "#00756f"], strict=True)
    ):
        y = 56 + 46 * i
        width = 450 * value / max(1, max(values))
        svg.extend(
            [
                f'<text x="20" y="{y + 19}">{label}</text>',
                f'<rect x="48" y="{y}" width="{width}" height="25" fill="{color}"/>',
                f'<text x="{58 + width}" y="{y + 19}">{value}</text>',
            ]
        )
    (folder / name).write_text("\n".join(svg + ["</g></svg>"]) + "\n", encoding="utf-8")


def write_report(folder, result):
    figures = folder / "figures"
    figures.mkdir(exist_ok=True)
    stress = [r for r in result["summary"] if r["suite"] == "stress"]
    overheating = [
        r
        for r in result["by_scenario"]
        if r["suite"] == "stress" and r["scenario"] == "overheating"
    ]
    bars(
        figures,
        f"Stress · false isolations among {stress[0]['healthy']} healthy runs",
        "false-isolation.svg",
        [r["false_isolation"] for r in stress],
    )
    bars(
        figures,
        "Stress · seconds at or above 57 °C across 100 overheating runs",
        "exposure.svg",
        [r["total_hot_s"] for r in overheating],
    )
    text = [
        "# ThermoGuard-ZT paired evaluation",
        "",
        f"Configuration `{result['hash']}` · synthetic connector · Euler step 1 s · duration 900 s.",
        "",
        "## Response to injected events",
        "",
        "A response is an isolation after 300 s in S04–S08. This measures timing, not diagnosis. "
        "Misses had no stop. Early stops (≤300 s) on these trials are separate. Only responders "
        "enter median latency, so different case mixes can reverse apparent speed rankings. "
        "Healthy trials are S01–S03 with zero passive seconds at or above 57 °C. "
        "Their mean lost charging time is measured as a percentage of 900 s. The last column "
        "counts any isolation when the passive branch reached 57 °C, even if late.",
        "",
        "| Suite | Policy | Responses | Misses | Early | Median latency (s) | False stops | Lost (%) | Peak (°C) | Stops on hot references |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in result["summary"]:
        text.append(
            "| {suite} | {policy} | {detected}/{eligible} | {missed} | {early} | {latency_s} | {false_isolation}/{healthy} | {downtime_pct} | {peak_c} | {hazard_stops}/{hazardous} |".format(
                **r
            )
        )
    text.extend(
        [
            "",
            "## Paired exposure differences",
            "",
            "Exposure counts all samples with connector temperature ≥57 °C. Differences are "
            "first minus second, using every paired trajectory, including zeroes. Response "
            "disagreements count only S04–S08. Intervals are percentiles of 2,000 bootstrap "
            "means, resampling paired seeds within each scenario at fixed weights. Core has "
            "only ten seeds per scenario and is descriptive. Uncertainty excludes model error.",
            "",
            "| Suite | Pair | n | First only | Second only | Median [Q1, Q3] (s) | Mean (s) | 95% interval (s) |",
            "|---|---|---:|---:|---:|---:|---:|---|",
        ]
    )
    for r in result["paired"]:
        text.append(
            "| {suite} | {pair} | {n} | {first_only} | {second_only} | {median_s} [{q1_s}, {q3_s}] | {mean_s} | {ci} |".format(
                **r, ci=r["ci95_s"] or "—"
            )
        )
    text.extend(
        [
            "",
            "## What the aggregate conceals",
            "",
            "![Healthy interruptions](figures/false-isolation.svg)",
            "",
            "![Overheat exposure](figures/exposure.svg)",
            "",
            "C reduced false stops relative to B, yet accumulated more exposure in the "
            "overheating scenario. In the blind spot, the reported value is plausible under "
            "the nominal model despite a higher hidden resistance. All policies miss that event. "
            "An additional independent observation would be needed to distinguish these states.",
            "",
            "## Development sweep",
            "",
            "Each row changes one factor on seeds 4000–4319 with stress dispersion. "
            "Resistance and ventilation spans are uniform half-widths about 0.10 Ω and "
            "1.0 respectively. Delay is a first-order sensor time constant. The baseline "
            "uses the frozen Evidence Lab settings. Equal numeric margins do not imply equal "
            "effective bands. Compare B at ±8 °C with baseline C at a 2 °C margin. The same "
            "number of false stops on these development seeds does not establish equivalence "
            "or guarantee generalization. Confirmatory seeds 9000–9799 remain unused.",
            "",
            "| Factor | Value | Policy | Responses | Median latency (s) | False stops | Lost (%) |",
            "|---|---:|---|---:|---:|---:|---:|",
        ]
    )
    for r in result["sensitivity"]:
        text.append(
            "| {factor} | {value} | {policy} | {detected}/{eligible} | {latency_s} | {false_isolation}/{healthy} | {downtime_pct} |".format(
                **r
            )
        )
    text.extend(
        [
            "",
            "## Reproduction and scope",
            "",
            "The vectorized batch implementation follows the supplied Evidence Lab schedules, "
            "with independent branches and no manual reset. It captures first-stop evidence "
            "and a passive reference. It assumes valid telemetry envelopes and omits transport "
            "authentication. Replay uses the live engine including authentication and checks "
            "first decision, exposure and peak against the stored trial. Neither suite is a "
            "new holdout. All thresholds and plant constants are illustrative. No field safety claims.",
            "",
            "Run `python -m benchmarks.monte_carlo --output scratch` from the repository root. "
            "Check config.json for seeds and parameters. The manifest records the working source hash "
            "separately from Git HEAD and hashes text with LF line endings.",
            "",
        ]
    )
    (folder / "report.md").write_text("\n".join(text), encoding="utf-8")
