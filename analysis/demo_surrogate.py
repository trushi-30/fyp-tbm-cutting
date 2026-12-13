# Runs the surrogate on SYNTHETIC data to show the workflow. Not a result.
import warnings; warnings.filterwarnings("ignore")
import numpy as np
from surrogate import SurrogateSE, expected_improvement
from fragments import removed_area, work
from csm import specific_energy

# --- fragments: 6 particles; 0-1-2 bonded block, 3-4 a chip, 5 a loose grain
r = np.ones(6)
area, labels = removed_area(r, [(0, 1), (1, 2), (3, 4)])
assert np.isclose(area, 3 * np.pi), area
assert np.isclose(work([0, 10, 10], [0, 1, 2]), 15.0)

# --- surrogate on SYNTHETIC data (U-shaped SE, optimum near s/p ~ 9)
rng = np.random.default_rng(0)
def fake_dem(s, p):
    sp = s / p
    return specific_energy(s, p) * (0.6 + 0.012 * np.maximum(0, sp - 8) ** 2) * np.exp(rng.normal(0, 0.05))

pts = [(p, sp * p) for p in (6, 8) for sp in (5, 7.5, 10, 12.5, 15, 20)]
s = np.array([q[1] for q in pts], float); p = np.array([q[0] for q in pts], float)
se = np.array([fake_dem(a, b) for a, b in zip(s, p)])
for kind in ("csm", "powerlaw", "zero"):
    m = SurrogateSE(kind).fit(s, p, se)
    opt, ci = m.optimum(6)
    print(f"{kind:9s} optimum s/p at p=6: {opt:.1f}  95% interval {ci.round(1)}")
m = SurrogateSE("csm").fit(s, p, se)
cand = np.linspace(30, 120, 91)  # keep candidates inside the tested range (s/p 5-20)
ei = expected_improvement(m, cand, 6, se.min())
print("next run at s =", cand[np.argmax(ei)], "mm (p = 6)")
print("ALL OK")
