"""Run from the repository root with python -m benchmarks.monte_carlo."""

import argparse
import csv
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import platform
import subprocess
from threading import Lock

from .experiment import CONFIG, SCENARIOS, SUITES, run
from .metrics import pairs, sensitivity, summaries
from .report import write_report

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "benchmarks/results"
LOCK = Lock()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def engine_hash():
    return digest(
        {
            str(file.relative_to(ROOT).as_posix()): file.read_text(encoding="utf-8")
            for folder in ("backend", "benchmarks")
            for file in sorted((ROOT / folder).glob("*.py"))
            if file.stem
            in {"models", "monitor", "physics", "engine", "experiment", "metrics", "monte_carlo"}
        }
    )


def revision():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL, timeout=5
        ).strip()
    except (OSError, subprocess.SubprocessError):
        return None


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def write_csv(path, data):
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=list(data[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)


def generate(folder: Path = RESULTS):
    folder.mkdir(parents=True, exist_ok=True)
    config_hash = digest(CONFIG)
    write_json(folder / "config.json", CONFIG)
    raw, paired, stats, comparisons, by_scenario = [], [], [], [], []
    for name in SUITES:
        batch = run(name)
        raw.extend(batch)
        stats.extend(summaries(batch))
        for scenario in SCENARIOS:
            for item in summaries([r for r in batch if r["scenario"] == scenario]):
                by_scenario.append(dict(item, scenario=scenario))
        differences, metrics = pairs(batch)
        paired.extend(differences)
        comparisons.extend(metrics)
    result = dict(
        config=CONFIG,
        hash=config_hash,
        summary=stats,
        paired=comparisons,
        by_scenario=by_scenario,
        sensitivity=list(sensitivity()),
    )
    write_csv(folder / "raw_results.csv", raw)
    write_csv(folder / "paired_results.csv", paired)
    write_json(folder / "summary.json", result)
    write_report(folder, result)
    files = [
        "raw_results.csv",
        "paired_results.csv",
        "summary.json",
        "config.json",
        "report.md",
        "figures/false-isolation.svg",
        "figures/exposure.svg",
    ]
    write_json(
        folder / "manifest.json",
        dict(
            timestamp=datetime.now(timezone.utc).isoformat(),
            git_head=revision(),
            engine_hash=engine_hash(),
            config_hash=config_hash,
            python=platform.python_version(),
            dependencies={name: version(name) for name in ["numpy", "pydantic"]},
            file_sha256={
                name: hashlib.sha256(
                    (folder / name).read_text(encoding="utf-8").encode()
                ).hexdigest()
                for name in files
            },
        ),
    )
    return result


def ensure_results():
    with LOCK:
        if not all(
            (RESULTS / name).is_file()
            for name in (
                "manifest.json",
                "raw_results.csv",
                "summary.json",
                "paired_results.csv",
                "config.json",
                "report.md",
            )
        ):
            generate()
    return RESULTS


def rows() -> list[dict]:
    def parse(value):
        if value == "":
            return None
        if value in ("True", "False"):
            return value == "True"
        try:
            return int(value) if "." not in value and "e" not in value else float(value)
        except ValueError:
            return value

    with (ensure_results() / "raw_results.csv").open(encoding="utf-8", newline="") as data:
        return [{k: parse(v) for k, v in row.items()} for row in csv.DictReader(data)]


def replay(seed: int):
    """Re-execute the live authenticated engine, without modifying a live session."""
    from backend.engine import Session
    from backend.models import Model, Thresholds

    original = [r for r in rows() if r["seed"] == seed]
    if len(original) != 3:
        raise ValueError("Unknown experiment seed")
    cfg = json.loads((RESULTS / "config.json").read_text(encoding="utf-8"))
    manifest = json.loads((RESULTS / "manifest.json").read_text(encoding="utf-8"))
    scenario = original[0]["scenario"]
    changed = (
        digest(cfg) != manifest["config_hash"]
        or digest(cfg) != digest(CONFIG)
        or engine_hash() != manifest["engine_hash"]
        or any(version(k) != v for k, v in manifest["dependencies"].items())
    )
    session = Session(
        seed,
        scenario,
        run_id=f"replay-{seed}",
        stress=original[0]["suite"] == "stress",
        duration=cfg["duration_s"],
        thresholds=Thresholds(
            hot_c=cfg["hot_c"],
            epsilon_c=cfg["residual_c"],
            allowance_c=cfg["margin_c"],
            persistence=cfg["persistence"],
            timeout=cfg["timeout_s"],
        ),
        model=Model(
            resistance_ohm=cfg["nominal_r_ohm"],
            conductance_w_k=cfg["nominal_g_w_k"],
            capacity_j_k=cfg["nominal_c_j_k"],
        ),
    )
    history = [session.step() for _ in range(cfg["duration_s"])]
    for record in original:
        samples = [frame["policies"][record["policy"]] for frame in history]
        stop = next((r for r in samples if r["state"] == "ISOLATED"), {})
        changed |= (
            stop.get("tick") != record["stop_s"]
            or stop.get("reason") != record["reason"]
            or sum(r["ground_truth_c"] >= cfg["hot_c"] for r in samples) != record["hot_s"]
            or round(max(r["ground_truth_c"] for r in samples), 3) != record["peak_c"]
        )
    return dict(history=history, changed=changed, scenario=scenario, seed=seed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=RESULTS)
    args = parser.parse_args()
    result = generate(args.output)
    for item in result["summary"]:
        print(item)
    print(f"Results: {args.output} (configuration {result['hash']})")


if __name__ == "__main__":
    main()
