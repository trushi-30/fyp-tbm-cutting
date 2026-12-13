"""Validation against the published full-scale tests. READ-ONLY: nothing here may change the model.

Usage (from the repo root):  python analysis/validate_lcm.py [results/results.csv] [data/lcm.csv]
data/lcm.csv columns: p_mm,s_mm,se,chip,source   (se in the paper's own units; chip = 1 or 0)
Writes results/validation.json and report/figures/F8_validation.png
"""
import json, pathlib, sys, warnings
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from collect import load_results, summarise
from csm import specific_energy
from surrogate import SurrogateSE
from validation import check_all, normalise, optimum_in_bracket

warnings.filterwarnings("ignore")

if __name__ == "__main__":
    df = load_results(sys.argv[1] if len(sys.argv) > 1 else "results/results.csv")
    lcm = pd.read_csv(sys.argv[2] if len(sys.argv) > 2 else "data/lcm.csv", comment="#")
    sim = summarise(df)
    model = SurrogateSE("csm").fit(df.s.to_numpy(), df.p.to_numpy(), df.se.to_numpy())
    out = {}
    ps = sorted(set(lcm.p_mm) & set(sim.p))
    fig, axes = plt.subplots(1, len(ps), figsize=(4.2 * len(ps), 3.4), dpi=200, squeeze=False)
    for ax, pp in zip(axes[0], ps):
        t = lcm[lcm.p_mm == pp].sort_values("s_mm"); m = sim[sim.p == pp].sort_values("s")
        sp_t, se_t = (t.s_mm / pp).to_numpy(), t.se.to_numpy()
        sp_opt_test = sp_t[np.argmin(se_t)]
        sp_opt_model, ci = model.optimum(pp)
        ok, bracket = optimum_in_bracket(sp_opt_model, sp_t, sp_opt_test)
        csm = np.array([specific_energy(s, pp) for s in t.s_mm])
        trend = check_all(m.sp.to_numpy(), m.se_mean.to_numpy(), sp_t, se_t, csm)
        out[f"p{pp:g}"] = {"optimum_model": round(float(sp_opt_model), 2), "ci95": [round(float(c), 2) for c in ci],
                           "optimum_test": float(sp_opt_test), "bracket": bracket, "check1_in_bracket": ok,
                           "check2_trend": {k: (round(v, 3) if not isinstance(v, (bool, np.bool_)) else bool(v)) for k, v in trend.items()}}
        ax.plot(sp_t, normalise(se_t), "s--", color="k", label="full-scale tests")
        ax.errorbar(m.sp, m.se_mean / m.se_mean.min(), yerr=(m.se_sd / m.se_mean.min()).fillna(0), fmt="o-", capsize=2, label="simulation")
        ax.plot(sp_t, normalise(csm), ":", color="gray", label="CSM formula")
        ax.set_title(f"p = {pp:g} mm"); ax.set_xlabel("s/p"); ax.set_ylabel("SE / minimum SE"); ax.legend(frameon=False, fontsize=7)
    pathlib.Path("report/figures").mkdir(parents=True, exist_ok=True)
    fig.tight_layout(); fig.savefig("report/figures/F8_validation.png")
    pathlib.Path("results").mkdir(exist_ok=True)
    pathlib.Path("results/validation.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
