"""Reproduce the first check: CSM model vs measured mean forces at the three
optimum points of the Korean granite LCM tests (Jeong, Choi and Lee, 2023, Table 3)."""
from csm import forces

measured = {  # (p mm, s mm): (mean normal kN, mean rolling kN)
    (4, 40): (122.0, 5.8),
    (6, 60): (184.2, 10.1),
    (8, 60): (212.5, 17.2),
}
print(f"{'p':>3} {'s':>4} | {'Fn meas':>8} {'Fn CSM':>7} {'diff':>6} | {'Fr meas':>8} {'Fr CSM':>7} {'diff':>6}")
for (p, s), (fn, fr) in measured.items():
    _, Fn, Fr = forces(s, p)
    Fn, Fr = Fn / 1e3, Fr / 1e3
    print(f"{p:>3} {s:>4} | {fn:8.1f} {Fn:7.1f} {100*(Fn-fn)/fn:+5.1f}% | {fr:8.1f} {Fr:7.1f} {100*(Fr-fr)/fr:+5.1f}%")
