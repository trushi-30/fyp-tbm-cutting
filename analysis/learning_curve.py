"""RQ2: does starting from the physics (CSM prior) find the optimum with fewer runs?

Usage (from the repo root):  python analysis/learning_curve.py [results/results.csv]
For n = 8, 12, 16, ... runs picked at random, fit each prior and measure how far its optimum
s/p is from the optimum found with ALL runs. Repeat over many shuffles and average.
Writes results/learning_curve.csv and report/figures/F10_learning_curve.png
"""
import pathlib, sys, warnings
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from collect import load_results
from surrogate import SurrogateSE

warnings.filterwarnings("ignore")
P_REF, SHUFFLES = 6.0, 20

if __name__ == "__main__":
    df = load_results(sys.argv[1] if len(sys.argv) > 1 else "results/results.csv")
    s, p, se = df.s.to_numpy(), df.p.to_numpy(), df.se.to_numpy()
    truth, _ = SurrogateSE("csm").fit(s, p, se).optimum(P_REF)
    rows = []
    for n in range(8, len(df) + 1, 4):
        for kind in ("csm", "powerlaw", "zero"):
            errs = []
            for k in range(SHUFFLES):
                idx = np.random.default_rng(k).permutation(len(df))[:n]
                opt, _ = SurrogateSE(kind).fit(s[idx], p[idx], se[idx]).optimum(P_REF, n_samples=50)
                errs.append(abs(opt - truth))
            rows.append({"n": n, "prior": kind, "mean_abs_err": np.mean(errs), "sd": np.std(errs)})
            print(rows[-1], flush=True)
    out = pd.DataFrame(rows)
    pathlib.Path("results").mkdir(exist_ok=True); out.to_csv("results/learning_curve.csv", index=False)
    fig, ax = plt.subplots(figsize=(6, 3.4), dpi=200)
    for kind, d in out.groupby("prior"):
        ax.errorbar(d.n, d.mean_abs_err, yerr=d.sd / np.sqrt(SHUFFLES), marker="o", capsize=2, label=f"{kind} prior")
    ax.set_xlabel("Number of simulation runs used"); ax.set_ylabel("Error in optimum s/p"); ax.legend(frameon=False)
    pathlib.Path("report/figures").mkdir(parents=True, exist_ok=True)
    fig.tight_layout(); fig.savefig("report/figures/F10_learning_curve.png")
