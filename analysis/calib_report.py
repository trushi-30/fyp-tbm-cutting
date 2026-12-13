"""Compare the calibration runs in results/calib.csv with the granite's measured properties.

Usage (from the repo root):  python analysis/calib_report.py [results/calib.csv]
Each line of calib.csv: key,test,young,tensile,cohesion,interaction_range,value[,modulus]
(test is ucs or bts; value is the peak strength in Pa; modulus in Pa is optional, UCS rows only)
"""
import sys
import pandas as pd

TARGET = {"ucs": 209e6, "bts": 9.2e6, "E": 54.5e9, "ratio": 209 / 9.2}
TOL = {"ucs": 10, "bts": 10, "E": 10, "ratio": 15}   # % allowed at gate G2


def report(path="results/calib.csv"):
    cols = ["key", "test", "young", "tensile", "cohesion", "intR", "value", "modulus"]
    df = pd.read_csv(path, names=cols).drop_duplicates(["key", "test"], keep="last")
    wide = df.pivot(index="key", columns="test", values="value")
    par = df.drop_duplicates("key").set_index("key")[["young", "tensile", "cohesion", "intR"]]
    out = par.join(wide)
    if "ucs" in out and "bts" in out:
        out["ratio"] = out.ucs / out.bts
    E = df[df.test == "ucs"].set_index("key").modulus
    if E.notna().any():
        out["E"] = E
    for k in ("ucs", "bts", "E", "ratio"):
        if k in out:
            out[k + "_err%"] = 100 * (out[k] - TARGET[k]) / TARGET[k]
    errs = [c for c in out if c.endswith("err%")]
    out["G2"] = out[errs].apply(lambda r: all(abs(r[c]) <= TOL[c[:-5]] for c in errs if pd.notna(r[c])) and r[errs].notna().sum() >= 3, axis=1)
    return out


if __name__ == "__main__":
    t = report(sys.argv[1] if len(sys.argv) > 1 else "results/calib.csv")
    pd.set_option("display.width", 200)
    show = t.copy()
    for c, d in (("ucs", 1e6), ("bts", 1e6), ("E", 1e9), ("young", 1e9), ("tensile", 1e6), ("cohesion", 1e6)):
        if c in show: show[c] = show[c] / d
    print(show.round(2).to_string())
    print("\nunits: ucs, bts, tensile, cohesion in MPa; E and young in GPa.  G2 = all targets inside their tolerance")
