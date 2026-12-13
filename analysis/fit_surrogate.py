"""Fit the surrogate, check it, find the optimum and suggest the next runs.

Usage (from the repo root):  python analysis/fit_surrogate.py [results/results.csv]
Writes results/surrogate_summary.json and report/figures/F9_surrogate.png
"""
import json, pathlib, sys, warnings
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from collect import load_results
from surrogate import SurrogateSE, expected_improvement

warnings.filterwarnings("ignore")


def loo_rmse(kind, s, p, se):
    """Leave-one-out error of log SE: fit on all runs but one, predict the one left out."""
    err = []
    for i in range(len(s)):
        keep = np.arange(len(s)) != i
        m = SurrogateSE(kind).fit(s[keep], p[keep], se[keep])
        pred, _ = m.predict(s[[i]], p[[i]])
        err.append(np.log(pred[0]) - np.log(se[i]))
    return float(np.sqrt(np.mean(np.square(err))))


if __name__ == "__main__":
    df = load_results(sys.argv[1] if len(sys.argv) > 1 else "results/results.csv")
    s, p, se = df.s.to_numpy(), df.p.to_numpy(), df.se.to_numpy()
    out = {"n_runs": len(df), "loo_rmse_log": {}, "optimum": {}, "next_runs": {}}
    for kind in ("csm", "powerlaw", "zero"):
        out["loo_rmse_log"][kind] = round(loo_rmse(kind, s, p, se), 4)
    model = SurrogateSE("csm").fit(s, p, se)
    fig, ax = plt.subplots(figsize=(6.5, 3.6), dpi=200)
    for pp in sorted(df.p.unique()):
        best, ci = model.optimum(pp)
        out["optimum"][f"p{pp:g}"] = {"sp": round(float(best), 2), "ci95": [round(float(c), 2) for c in ci]}
        grid = np.linspace(df.sp.min(), df.sp.max(), 120)
        mu, sd = model.predict(grid * pp, np.full_like(grid, pp))
        line, = ax.plot(grid, mu, label=f"surrogate, p = {pp:g} mm")
        ax.fill_between(grid, mu * np.exp(-1.96 * sd), mu * np.exp(1.96 * sd), alpha=0.15, color=line.get_color())
        d = df[df.p == pp]
        ax.scatter(d.sp, d.se, s=14, color=line.get_color())
        ax.axvline(best, ls=":", color=line.get_color())
        # stage B: the 3 candidates with the highest expected improvement, at least 5 mm apart
        cand = np.arange(df.s.min(), df.s.max() + 1, 1.0)
        ei = expected_improvement(model, cand, pp, d.se.min())
        picks = []
        for j in np.argsort(-ei):
            if all(abs(cand[j] - q) >= 5 for q in picks):
                picks.append(float(cand[j]))
            if len(picks) == 3:
                break
        out["next_runs"][f"p{pp:g}"] = picks
    ax.set_xlabel("s/p"); ax.set_ylabel("Specific energy (MJ/m$^3$)"); ax.legend(frameon=False)
    pathlib.Path("report/figures").mkdir(parents=True, exist_ok=True)
    fig.tight_layout(); fig.savefig("report/figures/F9_surrogate.png")
    pathlib.Path("results").mkdir(exist_ok=True)
    pathlib.Path("results/surrogate_summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
