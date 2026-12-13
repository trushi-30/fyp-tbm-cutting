"""Rebuild the report figures that come straight from data. One command, from the repo root:
    python analysis/make_figures.py
F11 needs nothing. F4 needs results/calib.csv. F6 needs a force-curve file from one run.
F8, F9 and F10 are made by validate_lcm.py, fit_surrogate.py and learning_curve.py.
"""
import pathlib, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from csm import forces, specific_energy

FIG = pathlib.Path("report/figures"); FIG.mkdir(parents=True, exist_ok=True)
MEASURED = {(4, 40): (122.0, 5.8), (6, 60): (184.2, 10.1), (8, 60): (212.5, 17.2)}  # kN, Jeong et al. 2023


def f11_csm():
    fig, ax = plt.subplots(1, 2, figsize=(8, 3.2), dpi=200)
    labels = [f"p={p}, s={s}" for p, s in MEASURED]
    x = np.arange(len(labels))
    for k, (a, name) in enumerate(zip(ax, ("Normal force (kN)", "Rolling force (kN)"))):
        meas = [v[k] for v in MEASURED.values()]
        csm = [forces(s, p)[k + 1] / 1e3 for p, s in MEASURED]
        a.bar(x - 0.2, meas, 0.4, label="measured"); a.bar(x + 0.2, csm, 0.4, label="CSM formula")
        a.set_xticks(x); a.set_xticklabels(labels); a.set_ylabel(name); a.legend(frameon=False)
    fig.tight_layout(); fig.savefig(FIG / "F11_csm_vs_measured.png")
    fig, a = plt.subplots(figsize=(5, 3.2), dpi=200)
    s = np.linspace(20, 140, 100)
    for p in (4, 6, 8):
        a.plot(s / p, [specific_energy(v, p) for v in s], label=f"p = {p} mm")
    a.set_xlabel("s/p"); a.set_ylabel("CSM specific energy (MJ/m$^3$)"); a.legend(frameon=False)
    fig.tight_layout(); fig.savefig(FIG / "F11b_csm_se_no_optimum.png")


def f4_calibration(path="results/calib.csv"):
    from calib_report import report, TARGET
    t = report(path)
    best = t[t.G2].iloc[-1] if t.G2.any() else t.iloc[-1]
    names = [k for k in ("ucs", "bts", "E") if k in t and not np.isnan(best[k])]
    fig, a = plt.subplots(figsize=(4.5, 3.2), dpi=200)
    a.bar(names, [100 * best[k] / TARGET[k] for k in names])
    a.axhspan(90, 110, alpha=0.15, color="green"); a.axhline(100, color="k", lw=0.8)
    a.set_ylabel("Simulated / measured (%)"); a.set_title(f"Calibration: {best.name}", fontsize=9)
    fig.tight_layout(); fig.savefig(FIG / "F4_calibration.png")


def f6_force_curve(path):
    d = np.loadtxt(path, delimiter=",")          # columns: depth (m), force (N)
    fig, a = plt.subplots(figsize=(5, 3.2), dpi=200)
    a.plot(d[:, 0] * 1e3, d[:, 1] / 1e3)
    a.set_xlabel("Penetration (mm)"); a.set_ylabel("Force on the cutter (kN)")
    fig.tight_layout(); fig.savefig(FIG / "F6_force_curve.png")


if __name__ == "__main__":
    f11_csm(); print("F11 saved")
    if pathlib.Path("results/calib.csv").exists():
        f4_calibration(); print("F4 saved")
    if len(sys.argv) > 1:
        f6_force_curve(sys.argv[1]); print("F6 saved")
