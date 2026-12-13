"""Build a run matrix: one JSON per run plus runs/stageA.csv (or --name stageB).

Usage (from the repo root):
    python tools/make_runs.py --p 6 8 --s 30 45 60 75 90 105 --seeds 1 2 3
    python tools/make_runs.py --name stageB --p 6 --s 55 65 --seeds 1 2 3
Replace the --s list with the spacings tested in the LCM papers (in mm).
Reads the frozen calibration from params/granite.json, so run it only after G2.
"""
import argparse, csv, json, pathlib

ap = argparse.ArgumentParser()
ap.add_argument("--granite", default="params/granite.json")
ap.add_argument("--p", type=float, nargs="+", required=True, help="penetrations, mm")
ap.add_argument("--s", type=float, nargs="+", required=True, help="spacings, mm")
ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3])
ap.add_argument("--out", default="runs")
ap.add_argument("--name", default="stageA", help="name of the matrix file, e.g. stageB")
a = ap.parse_args()

base = json.loads(pathlib.Path(a.granite).read_text())
out = pathlib.Path(a.out); out.mkdir(exist_ok=True)
rows = []
for seed in a.seeds:
    for p in a.p:
        k1 = f"p{p:g}_seed{seed}"
        common = dict(base, p=p / 1000, seed=seed,
                      packing_file=f"params/pack_block_r1.2mm_seed{seed}.spheres",
                      checkpoint=f"{a.out}/state_{k1}.yade.gz")
        # stage 1: cutter 1 only (the spacing value is not used yet)
        (out / f"{k1}.json").write_text(json.dumps(dict(common, key=k1, s=a.s[0] / 1000), indent=1))
        rows.append((k1, p, "", seed, 1))
        for s in a.s:
            k2 = f"p{p:g}_s{s:g}_seed{seed}"
            (out / f"{k2}.json").write_text(json.dumps(dict(common, key=k2, s=s / 1000), indent=1))
            rows.append((k2, p, s, seed, 2))
with open(out / f"{a.name}.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["key", "p_mm", "s_mm", "seed", "stage"]); w.writerows(rows)
n1 = sum(r[4] == 1 for r in rows)
print(f"wrote {len(rows)} runs to {out}/{a.name}.csv ({n1} cutter-1 runs, {len(rows) - n1} cutter-2 runs)")
