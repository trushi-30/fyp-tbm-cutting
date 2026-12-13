"""Write SYNTHETIC results so you can test the whole analysis pipeline before YADE works.

Usage:  python tools/fake_results.py --out results/fake_results.csv
NEVER mix these rows with real results and never report them: they are made-up numbers
with a U-shaped specific-energy curve whose minimum sits near s/p = 9.
"""
import argparse, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "analysis"))
from csm import specific_energy

ap = argparse.ArgumentParser()
ap.add_argument("--out", default="results/fake_results.csv")
a = ap.parse_args()
rng = np.random.default_rng(0)
lines = []
for seed in (1, 2, 3):
    for p in (6, 8):
        for sp in (5, 7.5, 10, 12.5, 15, 20):
            s = sp * p
            se = specific_energy(s, p) * (0.6 + 0.012 * max(0, sp - 8) ** 2) * np.exp(rng.normal(0, 0.06))  # MJ/m^3
            area = s * p * 1e-6 * 0.8                      # m^2, pretend 80% of s x p is removed
            work = se * 1e6 * area * 0.0024                # J, thickness 2r = 2.4 mm
            lines.append(f"p{p:g}_s{s:g}_seed{seed},{p/1000},{s/1000},{seed},{work:.5e},{area:.5e},{se*1e6:.5e},{2e5:.5e}")
pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
pathlib.Path(a.out).write_text("\n".join(lines) + "\n")
print(f"wrote {len(lines)} synthetic rows to {a.out}")
