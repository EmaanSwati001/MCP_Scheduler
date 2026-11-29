"""Parallel runner to collect verified overall benchmark numbers for E1, E2, E3, and E6
so the project results PDF contains complete, 100% real simulator data
alongside the existing full-trace E4, E5, and E7 JSON outputs.
"""
from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, Tuple

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from mcgsched.evaluation.fairness import fairness_metrics
from mcgsched.models import ClusterState
from mcgsched.schedulers import get_scheduler
from mcgsched.simulation import simulate
from mcgsched.workloads import compress_arrivals, load_jobs_csv, make_burst, synthetic_jobs

RESULTS_DIR = ROOT / "results"


def _worker(task: Tuple[str, str, str, float, int, bool, str, dict]) -> Tuple[str, str, Dict[str, Any]]:
    section, key, trace_name, eta, n_jobs, burst, topo_name, spec = task
    if trace_name == "synthetic":
        jobs = synthetic_jobs(n_jobs, seed=0)
    else:
        jobs = load_jobs_csv(str(ROOT / f"data/clean/{trace_name}.csv"))
        if n_jobs > 0:
            jobs = jobs[:n_jobs]
    if eta != 1.0:
        jobs = compress_arrivals(jobs, eta)
    if burst:
        jobs = make_burst(jobs)

    state = ClusterState.from_json(str(ROOT / f"configs/{topo_name}.json"))
    durs = [j.duration for j in jobs]
    w_ref = (sum(durs) / len(durs)) if durs else 1.0

    sched_name = spec["sched"]
    kwargs = spec.get("kwargs", {})
    res = simulate(jobs, state, get_scheduler(sched_name, **kwargs))
    s = dict(res.summary)
    s.update(fairness_metrics(res.finished, w_ref=w_ref))

    metrics = {
        "avg_wait": round(float(s["avg_wait"]), 1),
        "p95_wait": round(float(s["p95_wait"]), 1),
        "p99_wait": round(float(s["p99_wait"]), 1),
        "max_wait": round(float(s["max_wait"]), 1),
        "gpu_utilization": round(float(s["gpu_utilization"]), 4),
        "avg_lb_index": round(float(s["avg_lb_index"]), 5),
        "unalloc_ratio": round(float(s["avg_unallocated_ratio_during_allocation"]), 4),
        "starved_3x": int(s["starved_3x"]),
        "avg_wait_8gpu": round(float(s["avg_wait_8gpu"]), 1),
        "jobs_completed": int(s["jobs_completed"]),
        "n_jobs_total": len(jobs),
        "clusters": len(state.clusters),
        "gpus": state.total_capacity,
    }
    return section, key, metrics


def main() -> None:
    t0 = time.time()
    tasks = []

    # E1: Philly eta=3 and eta=4 (full 5043 jobs) + Venus random
    for eta in (3, 4):
        for sname in ["fcfs", "random", "consolidate", "fgd", "mast", "mcg"]:
            kw = {"seed": 0} if sname == "random" else {}
            tasks.append(("e1", f"philly_eta{eta}.{sname}", "philly", float(eta), 0, False, "paper_8x16", {"sched": sname, "kwargs": kw}))

    for eta in (10, 15):
        tasks.append(("e1", f"venus_eta{eta}.random", "venus", float(eta), 0, False, "venus15", {"sched": "random", "kwargs": {"seed": 0}}))

    # E2: 800-job burst on homogeneous vs mixed
    for topo_tag, topo_name in [("homo", "venus15"), ("mixed", "venus15_mixed")]:
        for sname in ["fcfs", "consolidate", "fgd", "mcg", "mcg_fc"]:
            tasks.append(("e2", f"{topo_tag}.{sname}", "synthetic", 1.0, 800, True, topo_name, {"sched": sname}))

    # E3: Ablations on Venus eta=10 and Philly eta=4
    for sname in ["mcg", "mcg_nowindow", "mcg_noqueue", "mcg_plain"]:
        tasks.append(("e3", f"venus_eta10.{sname}", "venus", 10.0, 0, False, "venus15", {"sched": sname}))
        tasks.append(("e3", f"philly_eta4.{sname}", "philly", 4.0, 0, False, "paper_8x16", {"sched": sname}))

    # E6 (N3): Earth, Saturn, Uranus (first 2500 jobs at eta=15)
    for cname in ["earth", "saturn", "uranus"]:
        for sname in ["fcfs", "consolidate", "fgd", "mcg", "mcg_noqueue"]:
            tasks.append(("e6", f"{cname}.{sname}", cname, 15.0, 2500, False, cname, {"sched": sname}))

    print(f"Dispatching {len(tasks)} parallel benchmark runs...", flush=True)
    results: Dict[str, Any] = {"e1": {}, "e2": {}, "e3": {}, "e6": {}}

    workers = min(os.cpu_count() or 4, 8)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futs = {pool.submit(_worker, t): t for t in tasks}
        done_cnt = 0
        for fut in as_completed(futs):
            section, key, metrics = fut.result()
            sub, leaf = key.split(".", 1)
            results[section].setdefault(sub, {})[leaf] = metrics
            done_cnt += 1
            print(f"  [{done_cnt:2d}/{len(tasks)}] {section}.{key}: avg_wait={metrics['avg_wait']}s", flush=True)

    out_path = RESULTS_DIR / "overall_benchmarks.json"
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2)
    print(f"Saved {out_path} in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
