"""Sweep ONE calibration parameter and run the UCS and Brazilian tests for each value.

Usage (from the repo root):
    python tools/calib_sweep.py --base params/calib.json --vary young 30e9 40e9 50e9 60e9
    python tools/calib_sweep.py --base params/calib.json --vary tensile 6e6 9e6 12e6 --tests bts
    python tools/calib_sweep.py --base params/calib.json --vary cohesion 40e6 60e6 80e6 --tests ucs
    python tools/calib_sweep.py --base params/calib.json --vary seed 1 2 3      (final check on 3 packings)
Each value gets its own parameter file in runs/calib/ and its own row(s) in results/calib.csv.
Then run:  python analysis/calib_report.py
"""
import argparse, json, os, pathlib, shlex, subprocess

ap = argparse.ArgumentParser()
ap.add_argument("--base", default="params/calib.json")
ap.add_argument("--vary", nargs="+", required=True, metavar=("NAME", "VALUE"))
ap.add_argument("--tests", nargs="+", default=["ucs", "bts"], choices=["ucs", "bts"])
ap.add_argument("--threads", type=int, default=4)
ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()
name, values = a.vary[0], [float(v) for v in a.vary[1:]]
script = {"ucs": "sim/ucs2d.py", "bts": "sim/brazilian2d.py"}
base = json.loads(pathlib.Path(a.base).read_text())
assert name in base, f"{name} is not a key in {a.base}"
out = pathlib.Path("runs/calib"); (out / "logs").mkdir(parents=True, exist_ok=True)
for v in values:
    key = f"cal_{name}_{v:g}"
    pfile = out / f"{key}.json"
    params = dict(base, **{name: v, "key": key})
    if name == "seed":                       # a different seed means a different packing file
        params["seed"] = int(v)
        params["packing_file"] = base["packing_file"].replace(f"seed{base['seed']}", f"seed{int(v)}")
    pfile.write_text(json.dumps(params, indent=1))
    for t in a.tests:
        cmd = f"yade -j {a.threads} -n -x {script[t]}"
        print(f"{key} {t}: PARAMS={pfile} {cmd}", flush=True)
        if not a.dry_run:
            with open(out / "logs" / f"{key}_{t}.log", "w") as log:
                subprocess.call(shlex.split(cmd), env=dict(os.environ, PARAMS=str(pfile)), stdout=log, stderr=log)
