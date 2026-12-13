"""Load results/results.csv, clean it and summarise each (p, s) case.

Usage (from the repo root):  python analysis/collect.py [results/results.csv] [runs/stageA.csv]
Units after loading: p and s in mm, se in MJ/m^3, work in J, area in mm^2, fmax in kN.
"""
import sys
import pandas as pd

COLS = ["key", "p", "s", "seed", "work", "area", "se", "fmax"]


def load_results(path="results/results.csv"):
    df = pd.read_csv(path, names=COLS)
    df = df.drop_duplicates("key", keep="last")          # a rerun replaces the older row
    df["p"] *= 1000; df["s"] *= 1000                     # m -> mm
    df["se"] /= 1e6; df["area"] *= 1e6; df["fmax"] /= 1e3
    df["sp"] = df.s / df.p
    return df[(df.se > 0) & (df.area > 0)].reset_index(drop=True)


def summarise(df):
    g = df.groupby(["p", "s"]).agg(sp=("sp", "first"), n=("se", "size"), se_mean=("se", "mean"),
                                   se_sd=("se", "std"), fmax_mean=("fmax", "mean")).reset_index()
    g["cv_pct"] = 100 * g.se_sd / g.se_mean              # seed-to-seed scatter
    return g


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "results/results.csv"
    df = load_results(path)
    table = summarise(df)
    print(table.round(2).to_string(index=False))
    noisy = table[table.cv_pct > 15]
    if len(noisy):
        print(f"\n{len(noisy)} case(s) have seed scatter above 15%: look at their force curves before trusting them")
    if len(sys.argv) > 2:                                # compare with the run matrix
        want = pd.read_csv(sys.argv[2]); want = set(want[want.stage == 2].key)
        missing = sorted(want - set(df.key))
        print(f"\n{len(want) - len(missing)} of {len(want)} planned runs finished" + (f"; missing: {missing}" if missing else ""))
