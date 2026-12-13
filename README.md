# Physics-driven DEM of TBM disc-cutter spacing in granite

**Pseudo-2D bonded-particle simulation (YADE, JCFpm) with a CSM-informed two-fidelity Gaussian-process surrogate, validated against held-out full-scale linear cutting data.**

BSc (Hons) Computer Science final-year project, London South Bank University.
Supervisor: Dr Bugra Alkan.

> **Status (December 2026):** the analysis stack, the surrogate and the validation tests are implemented and unit tested. The YADE scripts are drafted but not yet run. **No DEM results exist yet.** Every number below that is not a model constant or a published value is a target, an estimate or a pass criterion, not a finding.

---

## 1. Problem

In hard-rock TBM excavation, the spacing *s* between adjacent disc-cutter tracks controls whether lateral tensile cracks from neighbouring grooves coalesce:
- If *s* is too small, the rock is over-crushed.
- If *s* is too large, an intact ridge is left between the grooves.

The specific energy is

$$\mathrm{SE} = \frac{W}{V_{\text{removed}}}$$

where *W* is the work done by the cutter and *V*<sub>removed</sub> is the volume of rock actually removed. SE plotted against the ratio of spacing to penetration, *s/p*, is therefore non-monotonic, and the optimum is $\arg\min_{s/p} \mathrm{SE}$.

The industry reference method is full-scale linear cutting machine (LCM) testing. It is accurate but expensive, and it gives only a few points per rock. The empirical CSM force model (Rostami, 1997) is cheap, but it cannot produce an optimum. Spacing enters only through a cube-root term in the crushed-zone pressure, so nominal SE decreases monotonically, roughly as *s*<sup>−2/3</sup>.

Published numerical studies (continuum, SPH and DEM) rarely fix acceptance criteria before comparing with tests. They also rarely quantify uncertainty on the optimum, and they do not release code. This project addresses those gaps.

## 2. Research questions

- **RQ1:** can a pseudo-2D bonded-particle model, calibrated **only** on standard rock tests (UCS, Brazilian tensile strength, Young's modulus), recover the optimum *s/p* measured in full-scale LCM tests on the same granite?
- **RQ2:** how does the surrogate's predictive error decay with the number of DEM evaluations, and does a physics-based (CSM) low-fidelity prior reduce the number of runs needed?

## 3. Reference material and data

| Quantity | Value | Source |
|---|---|---|
| Rock | Hwangdeung granite (Korea) | Cho et al. (2013) |
| UCS | 209 MPa | Cho et al. (2013), Table 1; Jeong, Choi and Lee (2023), Table 2 |
| BTS | 9.2 MPa (UCS/BTS ≈ 22.7) | as above |
| *E*, ν | 54.5 GPa, 0.15 | Cho et al. (2013), Table 1 |
| Cutter | 432 mm (17 in) CCS disc, 14 mm tip | Cho et al. (2013); Jeong, Choi and Lee (2023), Section 2 |
| Measured optimum | *s* = 40 mm at *p* = 4 mm; *s* = 60 mm at *p* = 6 and 8 mm (*s/p* = 10, 10, 7.5) | Cho et al. (2013), Tables 4 and 5 |
| SE at the optimum (measured volume) | 41.7, 37.6, 35.0 MJ/m³ | Cho et al. (2013), Table 4 |

**Data-integrity note.** Jeong, Choi and Lee (2023, Table 3) list the SE values for this granite as 4.17, 3.76 and 3.50 kWh/m³. These are exactly one tenth of Cho et al.'s MJ/m³ values. A correct conversion gives 11.6, 10.4 and 9.7 kWh/m³. The tabulated mean rolling forces in the same table imply nominal SE of about 8 to 10 kWh/m³. Only the primary-source values (Cho et al., 2013) are used here.

## 4. Verification, calibration and validation protocol

The protocol follows ASME V&V 10, which separates three activities:
- **Calibration** uses rock-property tests only.
- **Validation** uses LCM data that is never used for fitting. `analysis/validation.py` is read-only by design.
- **Pass criteria** were fixed in the project proposal before any cutting simulation.

| Stage | Check | Pass criterion |
|---|---|---|
| Verification | Single-bond test, hand calculations, energy balance | Relative error ≤ 15 % |
| Convergence | Finer particles (recalibrated), half cutter speed, larger block, three packings | Change in output ≤ 10 % |
| Calibration | UCS, BTS, *E* against the targets above | Each within ±10 % |
| Validation (optimum) | Model optimum *s/p* | Inside the bracket formed by the tested *s/p* values either side of the measured optimum |
| Validation (trend) | Mean absolute difference of normalised SE (SE/SE<sub>min</sub>), interpolated in log(*s/p*) | < 0.20, **and** both null models fail the same test |
| Validation (regime) | Chip / no-chip classification | Agreement ≥ 0.80 |

**Null models.** Agreeing with the test trend counts only if the model also beats two baselines:
- a flat SE(*s/p*), the no-information null
- the nominal CSM SE trend, the physics-baseline null

These are implemented in `validation.check_all`.

## 5. Numerical model

### 5.1 Discrete element model
- **Engine:** YADE (open source, GPL v2).
- **Contact law:** JCFpm (Scholtès and Donzé, 2013). It is a cohesive-frictional bonded-particle law with tensile and shear (Mohr–Coulomb with cohesion) bond failure and residual friction after breakage.
- **Interaction range** (`interaction_range` > 1) bonds near neighbours, not only particles in contact. This emulates grain interlocking, which is the mechanism used to raise the UCS/BTS ratio towards hard-rock values. Bonded-sphere models typically under-predict this ratio: Moon and Oh (2012) reached 4.3. Kalogeropoulos and Michalakopoulos (2021) raised it from 8.3 to 15.3 in YADE by increasing the range from 1.10 to 1.25. Reaching about 23 is the main technical risk.
- **Dimension:** pseudo-2D, a single particle layer with out-of-plane motion constrained. The simulated plane is the transverse cross-section normal to the rolling direction.
- **Packing:** one dense packing per seed, generated once (`packing2d.py`) and reused by every test.

### 5.2 Boundary conditions (cutting)
| Boundary | Condition | Rationale |
|---|---|---|
| Base | Fixed | Far-field rock mass |
| Lateral | Frictionless rigid walls (rollers) | Confinement without spurious shear strengthening |
| Top | Traction-free | Tunnel face |
| Cutter | Rigid, displacement-controlled at constant low velocity | Steel much stiffer than granite. Quasi-static loading, checked by halving the velocity |
| Tip profile | From a CAD model of a 432 mm CCS disc | Matches the LCM cutter |
| Between passes | Detached debris removed | Represents mucking by the cutterhead |

Calibration specimens are loaded between a fixed platen and a moving platen with unconfined sides.

### 5.3 Sequential two-cutter loading
In the transverse plane, each pass is a displacement-controlled indentation to depth *p* followed by withdrawal:
1. **Stage 1.** Cutter 1 runs once per (*p*, seed) and the state is checkpointed.
2. **Stage 2.** Cutter 2 is placed at lateral offset *s* from the checkpoint and indents to the same *p* relative to the original surface. It meets a surface already modified by groove 1.

Branching every spacing from a single stage-1 state removes repeated computation of the first pass. It also isolates the effect of *s*.

### 5.4 Observables
- **Removed area** comes from the intact-bond graph. Particles are nodes and intact bonds are edges. Connected components are found with `scipy.sparse.csgraph`. The largest component (by area) is the parent block, and every other component counts as removed material. This follows Cho et al. (2013), who showed that nominal volume *s*·*p*·*l* masks the optimum, so it is not used.
- **Work** is the trapezoidal integral of cutter force over penetration.
- **SE** is work divided by removed area per unit out-of-plane thickness. Thickness cancels, so only normalised SE trends are interpreted. Absolute forces from a pseudo-2D model are not expected to match 3D tests (Xu et al., 2022).

## 6. Low-fidelity model: CSM
Implemented in `analysis/csm.py`. Units are mm and MPa, which gives N and MJ/m³ directly.

$$\varphi = \arccos\!\left(\frac{R-p}{R}\right),\qquad
P_0 = C\left(\frac{s\,\sigma_c^2\,\sigma_t}{\varphi\sqrt{R\,T}}\right)^{1/3},\qquad
F_t = \frac{P_0\,\varphi\,R\,T}{1+\psi}$$

$$\beta = \frac{\varphi}{2+\psi},\qquad F_n = F_t\cos\beta,\qquad F_r = F_t\sin\beta,\qquad \mathrm{SE}_{\text{CSM}} = \frac{F_r}{s\,p}$$

The parameters are *R* = 216 mm, *T* = 14 mm, ψ = 0.2 and *C* = 2.12 (Rostami, 1997, p. 213).

The model was compared with the measured mean forces at the three LCM optima (`analysis/first_check.py`):
- normal force is under-predicted by 3 to 20 %
- rolling force is over-predicted by 23 to 79 %

The model is therefore used only as a trend prior, never as a target.

## 7. Surrogate: two-fidelity Gaussian process
Implemented in `analysis/surrogate.py`. The surrogate uses an additive discrepancy formulation in log space, in the spirit of Kennedy and O'Hagan (2000), with the scale factor fixed at 1:

$$\log \mathrm{SE}_{\text{DEM}}(s,p) = m(s,p) + \delta(\mathbf{x}),\qquad \delta \sim \mathcal{GP}\big(0,\,k(\mathbf{x},\mathbf{x}')\big),\qquad \mathbf{x} = \left(\tfrac{s}{p},\ \tfrac{p}{T}\right)$$

$$k = \sigma_f^2\,\exp\!\Big(-\tfrac12\sum_j \tfrac{(x_j-x_j')^2}{\ell_j^2}\Big) + \sigma_n^2\,\mathbb{1}[\mathbf{x}=\mathbf{x}']$$

- **ARD RBF kernel plus a white-noise term.** σ<sub>n</sub><sup>2</sup> absorbs replicate scatter from packing seeds, which is aleatory variability. Hyperparameters are found by maximum marginal likelihood with 5 optimiser restarts, and *y* is normalised.
- **Prior mean.** Three options are compared:
  - *m* = log SE<sub>CSM</sub>, the two-fidelity model
  - a fitted power law in *s/p*
  - *m* = 0, a plain GP
- **Optimum and uncertainty.** 500 joint posterior sample paths are drawn on an *s/p* grid (4 to 25, 211 points) at fixed *p*. The arg-min of each path is taken. The reported point estimate is the arg-min of the posterior median, and the 95 % interval is the 2.5–97.5 percentiles of the sampled arg-min distribution.
- **Sequential design.** Expected improvement on log SE (minimisation) proposes the next DEM runs after an initial grid.
- **RQ2.** `learning_curve.py` reports leave-one-out error and optimum stability against the number of runs for each prior.

## 8. Design of experiments
- **Calibration:** Latin hypercube sweeps of the JCFpm parameters, scored by `calib_report.py`.
- **Cutting:** a factorial grid over *s* × *p* × seed, about 42 runs (an estimate to be confirmed by the pilot timing), then EI-selected infill.
  - Each run has its own JSON parameter file and unique key, for traceability.
  - `tools/run_matrix.py` is idempotent: it skips completed keys and is safe to restart.

## 9. Repository layout
```
analysis/         Tested Python: CSM, surrogate, fragments, validation, reports (7 unit tests)
sim/              YADE scripts promoted from skeletons once verified
docs/skeletons/   YADE skeletons (packing, UCS, Brazilian, two-particle, cut2d); lines marked CHECK are unverified
tools/            Run-matrix builder, restartable batch runner, calibration sweep, synthetic-data generator
params/           Example parameter files (starting guesses, NOT calibrated values)
data/             LCM data template (validation only, every row carries a source reference)
docs/             Initial progress report, figures (draw.io sources included), study notes
```

## 10. Reproducing
**Analysis side** (any OS, Python 3.10 or later):
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q analysis            # 7 tests
python analysis/first_check.py          # CSM vs measured LCM forces
```

**Pipeline rehearsal on synthetic data.** Use this to exercise the code path only. **Never report these numbers.**
```bash
python tools/fake_results.py --out results/fake_results.csv
python analysis/collect.py results/fake_results.csv
python analysis/fit_surrogate.py results/fake_results.csv
python analysis/learning_curve.py results/fake_results.csv
```

**DEM** (YADE under Linux/WSL, parameters passed via environment variable):
```bash
PARAMS=params/pack_example.json yade -n -x sim/packing2d.py
python tools/make_runs.py --p 4 6 8 --s <spacings> --seeds 1 2 3
python tools/run_matrix.py --dry-run && python tools/run_matrix.py
```

## 11. Progress against gates
| Gate | Content | Status |
|---|---|---|
| G1 | YADE installed; CSM verified; pilot shows strength-ratio response | Partial. Pilot outstanding |
| G2 | Calibration within ±10 % | Not started |
| G3 | Convergence and timed full cut | Not started |
| G4 | Validation against LCM | Not started |
| Core | Optimum with 95 % interval; RQ2 learning curve | Code complete, synthetic tests only |

## 12. Known limitations
- **Pseudo-2D transverse slice.** Rolling kinematics, out-of-plane fracture and 3D chip geometry are not represented. Absolute forces are not interpreted.
- **One rock and two cutters.** Validation rests on three penetrations from one LCM campaign.
- **UCS/BTS ratio.** Bonded-sphere models may not reach about 23. If they cannot, BTS and *E* are prioritised (they govern chipping) and the UCS shortfall is reported.
- **Fixed scale factor.** The surrogate's discrepancy model fixes the low-to-high fidelity scale factor at 1, so a strongly mis-shaped prior can bias the fit. That is why it is benchmarked against the flat and zero priors.

## References
- ASME (2019, reaffirmed 2025) *V&V 10-2019: Standard for verification and validation in computational solid mechanics*.
- Cho, J.W. et al. (2013) *Tunnelling and Underground Space Technology*, 35, 37–54. https://doi.org/10.1016/j.tust.2012.08.006
- Jeong, H., Choi, S. and Lee, Y.K. (2023) *Applied Sciences*, 13(4), 2612. https://doi.org/10.3390/app13042612
- Kalogeropoulos, A. and Michalakopoulos, T. (2021) *MATEC Web of Conferences*, 342, 02011. https://doi.org/10.1051/matecconf/202134202011
- Kennedy, M.C. and O'Hagan, A. (2000) *Biometrika*, 87(1), 1–13. https://doi.org/10.1093/biomet/87.1.1
- Moon, T. and Oh, J. (2012) *Rock Mechanics and Rock Engineering*, 45(5), 837–849. https://doi.org/10.1007/s00603-011-0180-3
- Rostami, J. (1997) PhD thesis, Colorado School of Mines.
- Scholtès, L. and Donzé, F.V. (2013) *Journal of the Mechanics and Physics of Solids*, 61(2), 352–369. https://doi.org/10.1016/j.jmps.2012.10.005
- Xu, C. et al. (2022) *Sustainability*, 14(19), 12909. https://doi.org/10.3390/su141912909
