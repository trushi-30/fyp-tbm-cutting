"""Run every case in a run-matrix CSV, safely restartable.

Usage (from the repo root):
    python tools/run_matrix.py                 # runs/stageA.csv, 2 jobs at once
    python tools/run_matrix.py --dry-run       # only print what would run
    nohup python tools/run_matrix.py > runs/logs/matrix.log 2>&1 &    # overnight

Stage-1 runs (cutter 1) go first because stage-2 runs load their checkpoints.
A run is skipped if it is already finished: stage 1 when its checkpoint exists,
stage 2 when its key is in results/results.csv. So you can stop and restart freely.
"""
import argparse, csv, json, os, pathlib, shlex, subprocess, time
from concurrent.futures import ThreadPoolExecutor

ap = argparse.ArgumentParser()
ap.add_argument("--matrix", default="runs/stageA.csv")
ap.add_argument("--jobs", type=int, default=2, help="runs at the same time")
ap.add_argument("--threads", type=int, default=2, help="YADE threads per run (-j)")
ap.add_argument("--cmd", default="yade -j {threads} -n -x sim/cut2d.py")
ap.add_argument("--results", default="results/results.csv")
ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()

rows = list(csv.DictReader(open(a.matrix)))
run_dir = pathlib.Path(a.matrix).parent
logs = run_dir / "logs"; logs.mkdir(parents=True, exist_ok=True)

def finished(row):
    if row["stage"] == "1":
        return pathlib.Path(json.loads((run_dir / f"{row['key']}.json").read_text())["checkpoint"]).exists()
    res = pathlib.Path(a.results)
    return res.exists() and any(line.split(",")[0] == row["key"] for line in res.read_text().splitlines())

def run(row):
    key = row["key"]
    if finished(row):
        return key, "skipped (already done)"
    if a.dry_run:
        return key, "would run"
    env = dict(os.environ, PARAMS=str(run_dir / f"{key}.json"), STAGE=row["stage"])
    t0 = time.time()
    with open(logs / f"{key}.log", "w") as log:
        code = subprocess.call(shlex.split(a.cmd.format(threads=a.threads)), env=env, stdout=log, stderr=log)
    status = "ok" if code == 0 and finished(row) else f"FAILED (exit {code}), see {logs}/{key}.log"
    return key, f"{status} in {(time.time() - t0) / 60:.1f} min"

for stage in ("1", "2"):
    todo = [r for r in rows if r["stage"] == stage]
    print(f"--- stage {stage}: {len(todo)} runs, {a.jobs} at a time", flush=True)
    with ThreadPoolExecutor(a.jobs) as pool:
        for key, status in pool.map(run, todo):
            print(f"{key:24s} {status}", flush=True)
