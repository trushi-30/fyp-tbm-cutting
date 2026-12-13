# Initial Progress Report

**Physics-driven simulation of TBM disc-cutter spacing in granite**

Trushi Patel, BSc (Hons) Computer Science, London South Bank University
Supervisor: Dr Bugra Alkan
Module: CSI-6-CSP Honours Computer Science Project

> Page 1: signed project proposal form.

---

## Contents

1. Introduction
2. Literature Review
3. Technical Review
4. Research Approach and Methodology
5. Plan and Progress
6. Conclusion and Self-Reflection
References
Appendix A: Glossary
Appendix B: Originality and Use of AI declaration
Appendix C: Ethics form (signed first page)
Appendix D: Requirements

---

## 1. Introduction

### 1.1 Research motivation

Tunnelling is still way too slow and way too expensive. Across 39 tunnel megaprojects, costs overran by 27 percent on average and schedules slipped by 34 percent (De Marco and Narbaev, 2021), with ground conditions one of the main reasons (Paraskevopoulou and Boutsis, 2020).

HS2 is the clearest UK example. It was first priced at £37.5bn in 2009 prices for a much bigger network (Institute for Government, n.d.), but by May 2026 just London to Birmingham was estimated at £87.7bn to £102.7bn, with opening slipping to 2036 to 2039 (National Audit Office, 2026). Its Chiltern TBMs took from 2021 to early 2024 (New Civil Engineer, 2024). That ground is chalk though, and HS2 overran for many reasons.

In hard rock, a lot of that cost sits at the cutting face. Cutter failure takes around a fifth of project spending, about a third in very hard rock (Wan et al., 2002, cited in Mohtarami et al., 2025), and swapping cutters can eat nearly a third of project time (Su et al., 2010, cited in Mohtarami et al., 2025). So small gains in how cutters break rock add up fast.

Demand is growing too. The TBM market was worth about USD 6 billion in 2024 (IMARC Group, n.d.), and AI is pushing data centre electricity use to more than double by 2030 (IEA, 2025). Traysar and Armada plan to put AI data centres underground using Traysar's truck-mounted boring platform, Terminus (Traysar, 2026; DatacenterDynamics, 2026), and another firm is aiming for over a mile a week (The Boring Company, n.d.). These are company claims, but they show demand.

The long-term goal is a much faster hard-rock excavation machine. That starts with one thing that can actually be tested, the spacing between disc cutters. If rock breaks with less energy, the machine can move faster for the same power. Right now the best spacing comes from expensive full-scale tests, so this is treated as a computing question: how far can a checked simulation, plus a model that learns from a few runs, stand in for those tests?

### 1.2 Background

The main terms are explained here. The full glossary is in Appendix A.

**TBM and disc cutters** - A tunnel boring machine (TBM) has a big spinning wheel on the front, the cutterhead, with dozens of steel discs bolted on, called disc cutters. Each disc rolls in its own circle and presses into the rock, a bit like a pizza cutter pushed really hard. The cutters in the tests used here are 432 mm across with a 14 mm tip (Jeong, Choi and Lee, 2023, Section 2).

**Penetration, spacing and chips** - The depth each disc pushes in per turn is the penetration, p, and the gap between neighbouring discs is the spacing, s. Cracks run sideways from under each disc, and when cracks from two discs meet, a piece breaks off, called a chip. Too small a gap and the rock just turns to dust, too big and the cracks don't meet. So one gap works best, and cuts are compared using s/p.

**Specific energy (SE)** - SE is the energy needed to break out one cubic metre of rock, the work done by the cutters divided by the volume removed. It is given in MJ/m³ or kWh/m³ (1 kWh/m³ is 3.6 MJ/m³). Low SE means lots of rock for little energy, so the optimum spacing is the one with the lowest SE.

**Rock strength** - Three lab values describe the rock. UCS, uniaxial compressive strength, is how much pressure a cylinder takes before it crushes. Tensile strength is how hard it is to pull apart, measured with the Brazilian test, where a disc is squeezed across its edge until it splits. Young's modulus, E, is stiffness. For this granite UCS is 209 MPa and tensile strength 9.2 MPa (Jeong, Choi and Lee, 2023, Table 2), and E is 54.5 GPa (Cho et al., 2013, Table 1). The rock is over twenty times weaker in tension than in compression, which is why the side cracks matter so much.

**CSM model** - The Colorado School of Mines (CSM) model is a well-known formula for cutter forces from rock strength and cutter shape (Rostami, 2013). It is quick but cannot show cracks or chips.

**DEM** - The discrete element method (DEM) builds rock from thousands of tiny particles glued together with bonds, like marbles glued together. When a bond is pushed or pulled too hard it breaks, broken bonds make cracks and joined cracks make chips. The free software YADE is used, with its JCFpm bond model made for hard rock (Scholtès and Donzé, 2013).

**Calibration, verification and validation** - Calibration tunes the bond strengths until virtual UCS and Brazilian tests match the real granite. Verification checks the code does the maths right, for example a two-particle test against a hand calculation. Validation checks the model predicts real cutting results it was never tuned on, since passing on tuning data would mean nothing (ASME, 2019).

**Surrogates** - DEM runs are slow, so a surrogate, a quick maths model, learns from a few runs and fills in the gaps. A Gaussian process (GP) is used because it also says how unsure it is. A two-fidelity GP starts from a cheap model, here CSM, and only learns the difference from DEM, so it needs fewer runs (Kennedy and O'Hagan, 2000).

**Digital model** - A computer version of a real system with no live data link, built from physics and lab data (Kritzinger et al., 2018). That is what this project builds.

### 1.3 Problem statement

The best spacing is mostly found with full-scale linear cutting machine (LCM) tests, where a real cutter is pushed through a big block of rock. These are slow, expensive and cover one rock each. CSM is cheap but cannot predict a best spacing. Cutting simulations exist, but as Section 2 shows, they rarely set pass criteria in advance, rarely give confidence on the optimum and do not share code.

### 1.4 Aim

The aim is to find out whether a granite simulation tuned only on standard rock tests can predict the best disc-cutter spacing, checked against full-scale tests it never saw.

### 1.5 Objectives

1. **Build the simulation and check it works** - A 2D bonded-particle granite model in YADE, checked against hand calculations.<br>Success: within 15 percent.
2. **Tune it to real granite** - Using rock lab tests only (UCS, Brazilian and E), never cutting data.<br>Success: UCS, tensile strength and E each within 10 percent.
3. **Simulate two cutters and compare with real tests** - Find the spacing with the lowest SE.<br>Success: the optimum falls inside the measured range, the SE pattern matches closely, and the model beats a flat line and the CSM formula.
4. **Build a fast prediction model** - A GP trained on the simulation results, starting from CSM.<br>Success: the best s/p with a 95 percent confidence range, and how its error drops with more runs.

### 1.6 Research questions

**RQ1** - Can a 2D simulation, tuned only on rock lab tests, find the same best spacing that full-scale tests found for the same granite? (Objectives 1 to 3.)

**RQ2** - How quickly does the prediction model's error drop as runs are added, and how many are enough? (Objective 4.)

### 1.7 Scope

**In scope:** one granite, two neighbouring cutters, a 2D slice, spacing and penetration, and public data only. The model ranks spacings, it does not predict absolute forces.

**Out of scope:** full cutterhead layout, 3D rolling cuts, cutter wear, confining stress and live machine data. Cutter count roughly follows from spacing (cutterhead radius divided by spacing), so it is covered as a design implication only.

### 1.8 Commercial and economic context

A validated simulation could narrow the spacing range before a lab campaign, so fewer full-scale tests are needed, and lower SE could mean less power per metre. This is treated as possible, not shown. All the core tools are free, so smaller firms and universities could reuse the workflow.

### 1.9 Legal, social, ethical and professional issues

**Legal** - All main software is free, including YADE under the GNU GPL v2. Published data are cited without copying whole tables, and no personal data is used, so GDPR does not apply.

**Social** - Cheaper tunnelling could help rail, water and power projects, but using the predicted spacing on a real machine without further checks could lead to a poor design, so the limits (2D, one granite) are stated clearly.

**Ethical** - Pass criteria were set before any cutting runs and cutting data are kept for validation only, so results cannot be tuned to fit. The ethics form is in Appendix C and AI use is declared in Appendix B.

**Professional** - The project follows the BCS Code of Conduct and ASME V&V 10 (ASME, 2019), all code and results are kept in Git, and the work is fully separate from the student's employer.

## 2. Literature Review

### 2.1 Approach

Google Scholar and the LSBU library were searched with terms such as "TBM disc cutter spacing", "linear cutting machine granite" and "DEM rock cutting", and reference lists of the strongest papers were followed, using peer-reviewed journals wherever possible. The review covers cutting tests, force models, simulations and surrogates, each ending with what it means for this project.

### 2.2 Full-scale cutting tests

Jeong, Choi and Lee (2023) pulled together LCM results for 15 rocks (Table 2) and 27 test conditions (Table 3). The optimum s/p ranged from 7.5 to 18 (Section 3.3), though one granite in their Table 3 sits at 25, so even that range is loose. Their SE values look off too, this granite is listed at 4.17 kWh/m³ (Table 3), but the original test gives 41.7 MJ/m³ (Cho et al., 2013, Table 5), about 11.6 kWh/m³, so only Cho et al. (2013) values are used. Their fits of SE against rock properties were weak, R² of 0.43 to 0.47 (Table 6), and they admit the data are "not enough to accurately predict specific energy" (Section 3.2).

The measured optimum for this granite is 40 mm at 4 mm penetration and 60 mm at 6 and 8 mm. These come from Cho et al. (2013), who cut Hwangdeung granite with a full-size 432 mm cutter, measured removed rock with 3D photogrammetry, checked against sand filling to within 5 percent, and found the best s/p at 10, 10 and 7.5 (Table 5). They also showed that working volume out from s × p makes SE keep falling with spacing, so it never shows an optimum (p. 45).

**What this means for this project** - LCM data are trusted but sparse, so they suit validation, not tuning.

### 2.3 Cutter force models

The CSM model was built by Rostami (1997) as a regression on LCM tests covering UCS from 28 to 280 MPa and spacings from 25 to 150 mm (pp. 205 to 206). It gives normal force from rock strength, cutter geometry, spacing and penetration with an R² of about 0.8 (p. 213), and rolling force follows from it (pp. 215 to 216). The first check here (Section 5.1, Table 13) shows it gets the force scale right but misses the detail. The bigger problem is that spacing only enters as a small power term, so force just rises and levels off (p. 217), and chip formation is assumed rather than modelled (p. 198). So it cannot produce an optimum, even though LCM tests report one for every rock (Jeong, Choi and Lee, 2023, Table 3).

**What this means for this project** - CSM can't answer the spacing question alone, but it is a handy cheap first guess, so it becomes the surrogate's prior.

### 2.4 Numerical studies of disc cutting

Cho et al. (2010) used AUTODYN-3D on eight Korean rocks, with two cutters at s/p 7 to 20 (pp. 241 to 242). For the uniform granites and limestone, SE at the optimum was within 20 percent of LCM, but it was poor for layered and jointed rocks, one tuff more than double (Table 5), with only four or five LCM points per rock (p. 243). Jeong, Jeon and Cho (2013) modelled this same granite with SPH at 6 and 8 mm and found the optimum at 60 mm for both, matching LCM (Table 5). Force errors were 0.3 to 22.3 percent (Table 4), but SE errors hit 42 to 58 percent at 8 mm (Table 5). So the optimum came out right even with the energy off, which is why this project validates the optimum and SE pattern, not raw values. They used no repeat runs and set no pass criteria.

DEM lets cracks and chips form on their own. Moon and Oh (2012) is the closest match, a PFC2D model of about 23,500 particles with two cutters, giving the best s/p at about 10 for a basalt (pp. 843 to 844). But their UCS came out at 28.4 MPa, below the lab range of 35 to 63 MPa, and they never compared with an LCM test of that rock (Table 1; pp. 846 to 848).

Xu et al. (2022) and Liang et al. (2025) don't agree on much. Xu et al. (2022) calibrated PFC models of Colorado red granite to UCS, tensile strength and stiffness within about 3 percent (Table 1), while Liang et al. (2025) calibrated 46,271 particles to density, cohesion, friction and stiffness (Table 2). In Xu et al. (2022), 3D SE came out up to about 48 percent low and normal force up to 44 percent off (Section 3.3, Table 3). Their 2D model was a static indentation, and they say finding the optimum in 2D "would be problematic" (Section 4). Liang et al. (2025) got rolling force close (32.9 against 32.2 kN) but SE about 19 percent high (Section 3). Their single 60 mm optimum came from quadratic fits averaged over three penetrations with no interval (Section 4.2), and weirdly it barely moves with penetration. Xu et al. (2022) only give a range (Section 3.3).

Labra, Rojek and Oñate (2017) coupled DEM with finite elements in 3D and plotted SE against s/p (Fig. 23) but never stated an optimum, checking only against field data and CSM (Table 5). Kalogeropoulos and Michalakopoulos (2021) is the only YADE rock-cutting paper found, a drag pick in sandstone, and its bonds were tuned until simulated cutting force matched the lab (Sections 4 and 5), exactly what this project's V&V rule forbids.

**What this means for this project** - DEM is the only approach here that shows when chips stop forming, but absolute forces are unreliable, badly so in 2D (Xu et al., 2022). So the optimum's location and the normalised SE trend are validated. To be fair, Xu et al. (2022) warn against 2D, but their 2D model was a static punch, while here the cutter moves through the rock in two passes so chips can form between grooves. That still has to be shown, which is why the criteria are fixed first.

### 2.5 Calibration and surrogate models

Bonded spheres struggle to reach hard rock's high UCS to tensile ratio, about 23 here. Moon and Oh (2012) only reached 4.3 (p. 846). Bonding near neighbours pushes it up (Scholtès and Donzé, 2013), and in YADE raising the interaction range from 1.10 to 1.25 took the ratio from 8.3 to 15.3 (Kalogeropoulos and Michalakopoulos, 2021, Table 4). That is why JCFpm is used, though 23 is a bigger ask.

Calibration is usually trial and error (Xu et al., 2022, Section 2.2.2; Liang et al., 2025, Section 2.3). Quist, Johansson and Evertsson (2016) used design of experiments and found an accuracy versus cost trade-off, and Rackl et al. (2016) used Latin hypercube sampling with Kriging, which is a GP. Kennedy and O'Hagan (2000) showed a GP can combine a cheap code with an expensive one, and Fransen, Langelaar and Schott (2021) found DEM metamodel quality depends a lot on sample count. In tunnelling, Mahdevari et al. (2014) used support vector regression with no uncertainty, and Long et al. (2023) gave GP intervals (Sections 3.1 and 4.4) but never checked them. Neither starts from physics.

**What this means for this project** - A GP gives the uncertainty none of the cutting studies provide, and with CSM as the prior it starts from known physics. This has not been found for cutter spacing.

### 2.6 Comparison of the main studies

**Table 1: Main numerical and experimental studies compared**

| Study | Method | Calibrated on | Optimum given | Uncertainty on optimum | Validated against LCM | Criteria set in advance | Open code or data |
|---|---|---|---|---|---|---|---|
| Jeong, Choi and Lee (2023) | LCM data and regression | n/a | Yes, per rock (Table 3) | Prediction bands on fits only | n/a, no hold-out | No | Data in paper |
| Xu et al. (2022) | PFC2D and PFC3D | UCS, tensile, stiffness (Table 1) | Range only (Section 3.3) | No | Yes, 3D errors up to about 48 percent | No | No |
| Liang et al. (2025) | 3D DEM, software not named | Density, cohesion, friction, stiffness (Table 2) | 60 mm | No | Yes, one dataset (Table 3) | No | Data on request |
| Jeong, Jeon and Cho (2013) | SPH, AUTODYN-3D | Lab rock properties (Table 3) | 60 mm (Table 5) | No | Yes, forces 0.3 to 22.3 percent, SE up to 58 percent | No | No |
| Labra, Rojek and Oñate (2017) | 3D DEM coupled with FEM | UCS, tensile (Section 4.5) | No, SE plot only (Fig. 23) | No | No, field data and CSM only | No | No (paper open access) |
| Moon and Oh (2012) | PFC2D | UCS, tensile, E, but UCS below lab range (Table 1) | s/p about 10 | No | No, only a fitted equation against published rocks | No | No |
| Cho et al. (2010) | AUTODYN-3D | Lab rock properties (Table 1) | Yes, per rock (Table 5) | No | Yes, SE within 20 percent for uniform rocks | No | No |
| This project | YADE pseudo-2D, JCFpm | UCS, tensile, stiffness only | Yes | 95 percent interval | Yes, held out | Yes, plus two null models | Yes |

### 2.7 Gap analysis

Four gaps keep coming up.

1. **No pass criteria set in advance (scientific)** - No numerical study decided what counts as a pass before comparing, or checked against a simple baseline (Xu et al., 2022; Liang et al., 2025).
2. **No uncertainty on the optimum (scientific)** - It's one number or a rough range (Liang et al., 2025; Xu et al., 2022).
3. **Finding the optimum is expensive (industrial)** - LCM tests are costly and there isn't enough data to predict SE (Jeong, Choi and Lee, 2023), and DEM sweeps aren't cheap either.
4. **Nothing open or repeatable (scientific and industrial)** - No reviewed study shares code, and no YADE disc-spacing study turned up in a web search. This will be repeated in Scopus for the final report.

### 2.8 How this project fills the gaps, and its limits

- **Gap 1** - Criteria are fixed before any LCM data is looked at, and the model must beat a flat line and the CSM trend. A fail is reported as a fail.
- **Gap 2** - The GP gives the optimum as a range with a confidence level.
- **Gap 3** - CSM is the starting guess and Bayesian optimisation picks the next run, and RQ2 measures how many are needed.
- **Gap 4** - Everything is free (YADE and Python) and shared, so it can be rerun.

No reviewed study does all four together, and that's the main contribution. The limits are clear though: pseudo-2D means absolute forces won't match, one granite and two cutters can't be stretched further, and three LCM penetrations make validation thin.

## 3. Technical Review

### 3.1 Evaluation criteria

The criteria come from the proposal, the review and the V&V rule. Required ones are pass or fail, and Desired ones decide between what's left.

**Table 2: Evaluation criteria**

| Criterion | Importance | Where it comes from |
|---|---|---|
| Models granite as bonded particles that can break | Required | Chips have to form on their own (Section 2.4) |
| Free, with no particle cap that blocks a cutting model | Required | No budget, student project |
| Scriptable in Python for batch runs | Required | Hundreds of runs over spacing, penetration and seed (Section 4) |
| Runs on a laptop in a few hours per run | Required | Only a laptop is available |
| Used in published rock-cutting papers | Desired | Easier to check results against |
| Good documentation and community help | Desired | The tools are new to the student |

### 3.2 DEM engine

**Table 3: DEM software against the criteria (YADE Project, n.d.; LAMMPS Developers, n.d.; Itasca, n.d.a; n.d.b; ANSYS Inc., 2025a; 2025b; Altair, n.d.; COMSOL, n.d.)**

| Importance | Criterion | YADE | LAMMPS | Itasca PFC | Ansys Rocky | EDEM | COMSOL |
|---|---|---|---|---|---|---|---|
| Required | Breakable bonded rock | Yes, JCFpm, built for rock | Yes, BPM bonds that snap | Yes, parallel bond and flat joint | No, only breakage models that split single particles | Yes, Bonding V2, made for rock and concrete | No, its DEM module has no breakable bonds |
| Required | Free, no blocking cap | Free, no cap | Free, no cap | Paid, academic versions are size-capped | Free student version, capped at 32,000 particles | Paid, student edition limits unclear | Paid add-on module |
| Required | Python batch runs | Yes, scripts are Python | Yes, Python module | Yes, built-in Python | Yes, scripting API | Yes, EDEMpy and command line | No official Python API |
| Desired | Rock-cutting papers | One, a drag pick (Kalogeropoulos and Michalakopoulos, 2021) | None found | Most disc-cutter papers (Moon and Oh, 2012; Xu et al., 2022) | None found | None found | None found |
| Desired | Docs and community | Online book, active Q&A forum | Full manual, forum | Manual, paid support | Manual, forum | Manual, forum | Manual, forum |

Rocky and COMSOL drop out straight away, as they can't break bonds, so chips can't form. PFC and EDEM can, but cost money, and PFC's academic licence caps model size. LAMMPS is free with native 2D, but it was built for molecules and has no rock-cutting work. YADE has a hard-rock bond law and one cutting paper. **Choice** - YADE, with LAMMPS as backup. The catch is that paper used a drag pick, so the disc set-up has to be built and checked from scratch.

### 3.3 Contact model

**Table 4: Bond laws (Scholtès and Donzé, 2013; Xu et al., 2022; Liang et al., 2025)**

| Importance | Criterion | Parallel bond | Flat joint | JCFpm |
|---|---|---|---|---|
| Required | Available in YADE | No, PFC only | No, PFC only | Yes |
| Desired | Reaches granite's high UCS to tensile strength ratio | Struggles, Moon and Oh (2012) only got 4.3 | Better, used for granite by Xu et al. (2022) | Better, interaction range pushes it up |

JCFpm bonds near neighbours, not just touching ones, which lifts the UCS to tensile ratio (Scholtès and Donzé, 2013). **Choice** - JCFpm. If 23 can't be reached, calibration fails at the gate and that gets reported.

### 3.4 2D versus 3D

**Table 5: Model dimension**

| Importance | Criterion | Full 3D | Thin 3D slab | Pseudo-2D layer |
|---|---|---|---|---|
| Required | Runs on a laptop in hours | No, Xu et al. (2022) used 241,135 particles | Borderline | Yes |
| Desired | Realistic forces | Closest, still up to 44 percent off (Xu et al., 2022) | Middle | Qualitative only (Xu et al., 2022) |
| Desired | Shows where chips stop forming | Yes | Yes | Yes, two rolling passes |

**Choice** - Pseudo-2D, judged on the optimum's location and SE trend, not raw forces.

### 3.5 Surrogate method

**Table 6: Surrogate options (Kennedy and O'Hagan, 2000; Haghighat et al., 2021; Long et al., 2023)**

| Importance | Criterion | Polynomial | Random forest | Neural network or PINN | Gaussian process | Two-fidelity GP |
|---|---|---|---|---|---|---|
| Required | Works with a few dozen runs | Yes | Poor | No, needs lots of data | Yes | Yes |
| Required | Gives an uncertainty on the optimum | No | Weak | No | Yes | Yes |
| Desired | Uses known physics | No | No | PINNs do, but only for continuum, not fracture | No | Yes, CSM as the starting guess |

Only the GP options pass both Required criteria, and the two-fidelity version starts from CSM (Kennedy and O'Hagan, 2000). **Choice** - Two-fidelity GP. A bad prior could drag the fit off, so three priors are compared (none, flat and CSM).

### 3.6 Run selection

**Table 7: How runs are picked (Rackl et al., 2016; Fransen, Langelaar and Schott, 2021)**

| Importance | Criterion | Full grid | Latin hypercube | Bayesian optimisation |
|---|---|---|---|---|
| Required | Fits the run budget | No, grows fast | Yes | Yes |
| Desired | Puts runs where they matter | No | No, spreads them evenly | Yes, near the likely optimum |

**Choice** - Latin hypercube for calibration, to cover the whole space. For cutting, a small grid then expected improvement. With few points the GP may be overconfident, and RQ2 tests that.

### 3.7 Language and tools

**Table 8: Language options**

| Importance | Criterion | Python | MATLAB | C++ |
|---|---|---|---|---|
| Required | Free | Yes | No, licence needed | Yes |
| Required | Works with YADE | Yes, YADE is scripted in it | No, separate code | Only inside YADE's core |
| Desired | Has the analysis libraries | NumPy, SciPy, pandas, scikit-learn | Toolboxes cost extra | Few |

**Choice** - Python, with FreeCAD, ParaView and Git, all free. scikit-learn has no two-fidelity GP, so that part is built and tested here.

### 3.8 Summary

YADE with JCFpm, pseudo-2D, a two-fidelity GP with a CSM prior and Python is the only mix passing every Required criterion, and it's all free.

## 4. Research Approach and Methodology

### 4.1 Overall approach

This is a computational project with no lab work. Development is iterative and gated, each stage is built, tested against a criterion set in advance, then frozen, and a failed gate triggers the fallback in Section 5.2. Verification, calibration and validation are kept apart (ASME, 2019), calibration uses rock tests only and validation uses LCM tests the model never saw.

The pipeline has six stages:

1. **Pack** - One dense single layer of particles, reused by every test.
2. **Calibrate** - Sweep bond properties in virtual UCS and Brazilian tests.
3. **Cut** - Run cutter 1, save a checkpoint, then run cutter 2 at spacing s.
4. **Collect** - Removed rock from the intact-bond graph, work from force curves, then SE.
5. **Surrogate** - Fit the GP, give the optimum with a 95 percent interval, suggest next runs.
6. **Validate** - Compare with LCM using the fixed criteria and null models.

![Figure 1: The six-stage pipeline, made in draw.io. Rock tests feed calibration only, LCM tests are held back for validation](fig_pipeline.png)

### 4.2 Model set-up and boundary conditions

**Table 9: Boundary conditions**

| Boundary | Set-up | Why |
|---|---|---|
| Base | Fixed | Stands in for the rock mass below, which does not move |
| Sides | Frictionless rollers | Stops the block spreading sideways, without gripping it and adding false strength |
| Top | Free | This is the tunnel face, so nothing pushes on it |
| Cutter tip | Rigid, pushed down at a constant slow speed | Steel is far stiffer than rock, and a slow speed keeps the test close to quasi-static. Controlling speed sets the penetration directly |
| Tip profile | From a CAD model of a standard 432 mm disc | Matches the cutter used in the full-scale tests (Jeong, Choi and Lee, 2023) |
| Between cutters | Cutter 1's loose debris removed before cutter 2 | The cutterhead clears debris in a real machine |

Cutter 1 runs once per penetration and seed, and every spacing branches off that saved state. For calibration, plates load the sample from top and bottom with no side support, same as the lab.

### 4.3 Verification, calibration and validation criteria

These were set in the proposal and shared with the supervisor before any cutting runs.

**Table 10: Pass criteria**

| Stage | Check | Pass if |
|---|---|---|
| Verification | Single bond test, hand calculations, energy balance | Within 15 percent |
| Convergence | Finer particles (recalibrated), half the cutter speed, bigger block, three packings | Results change by less than 10 percent |
| Calibration | UCS 209 MPa, tensile strength 9.2 MPa, stiffness from the original test report | Each within 10 percent |
| Validation | Optimum s/p | Inside the measured range |
| Validation | SE trend | Within 20 percent, and both null models (flat line and CSM trend) fail the same test |
| Validation | Chip or no chip | Correct at 80 percent of points (to be coded in Phase 3) |

The SE trend check and both null models are already coded and unit tested, and the calibration report checks the 10 percent targets automatically.

### 4.4 Design of experiments

About 42 runs cover spacing, penetration and packing seed. A small grid comes first, then expected improvement adds runs near the likely optimum. Each run has its own parameter file and key, and the batch runner skips finished runs, so it restarts after a crash.

### 4.5 Use cases

- **TBM designer:** a starting spacing for a new hard rock before paying for full-scale tests.
- **Designer or contractor:** a rough cutter count from the spacing (Section 1.7).
- **Fast-boring developer:** an early spacing check for compact machines (Section 1.1).
- **Researcher:** cheap what-if studies, or rerunning the pipeline for another rock.

### 4.6 Requirements

Functional (F) and non-functional (N) requirements are in Appendix D.

### 4.7 Risk register

Likelihood (L) and impact (I) are scored 1 to 3, and Score = L × I.

**Table 11: Risk register**

| ID | Risk | L | I | Score | Mitigation | Early warning |
|---|---|---|---|---|---|---|
| R1 | Laptop too slow for the full run matrix | 2 | 3 | 6 | Time a pilot cut first; coarsen particles; run overnight; branch spacings from cutter 1's checkpoint, which roughly halves the cost; ask about university computing | Pilot cut does not finish overnight |
| R2 | Long runs killed by sleep, overheating or updates | 2 | 2 | 4 | Restartable run matrix; sleep disabled; fewer runs at once | Runs stop part way |
| R3 | 2D model cannot reach granite's strength ratio (about 23) | 3 | 2 | 6 | Prioritise tensile strength and stiffness, which drive chipping; report the gap; thin 3D slab as fallback (Scholtès and Donzé, 2013) | Ratio stays well below 23 in calibration |
| R4 | 2D forces do not match 3D tests | 3 | 2 | 6 | Validate the optimum and normalised trend, not raw forces (Xu et al., 2022) | Large absolute force errors |
| R5 | New to YADE | 2 | 2 | 4 | Start from YADE examples; small tests first; LAMMPS as fallback | Basic scripts still failing at calibration |
| R6 | Published numbers cannot be traced to the original source | 2 | 2 | 4 | Trace every number through the library before use | Missing table or page reference |
| R7 | Model fails validation | 2 | 2 | 4 | Report the gap honestly; no re-tuning on validation data | Optimum outside the measured range |
| R8 | Running out of time | 2 | 3 | 6 | Gates with fallbacks; writing in every phase; a reduced core plan | A gate slips by more than a week |
| R9 | Data loss or mixed-up project copies | 2 | 3 | 6 | One main project folder; Git with an online backup | Changes found in the wrong folder |

**Compute evidence for R1** - The laptop has an 8-core Intel Core Ultra 7 and 16 GB of RAM, about 8 GB for WSL. The cutting block is roughly six to seven thousand particles, which fits easily, but run time per cut is still open and the pilot will measure it against N1.

---

## 5. Plan and Progress

### 5.1 Looking back

The first weeks went on turning a broad idea into a focused proposal with the supervisor. It was submitted, and the ethics form was signed and countersigned with no issues raised (Appendix C). Tools were set up in WSL, the CSM model was coded with unit tests and the analysis side was built. After supervisor feedback the work is framed as a physics-driven digital model, and the boundary conditions, test plan and pass criteria were locked in.

**Table 12: Gate G1 status**

| Planned for G1 | Status |
|---|---|
| YADE installed and working | Done. Installed on Linux (WSL) and checked with a test script |
| CSM code matches hand calculations | Done. Coded and unit tested |
| 2D pilot shows the strength ratio responds as expected | Not done. Slipped |
| Literature notes and first gap analysis | Done (not a gate task) |
| Analysis pipeline written | Done. Rehearsed end to end on made-up data |

So G1 is only partly passed. Honestly, tool setup and the literature review took longer than planned. Packing and single bond scripts come next, then the pilot. The made-up data only tests the code and is not reported.

**Early results** - The one real result so far is the CSM check against measured forces.

**Table 13: CSM model against measured mean forces at the three optimum points**

| p (mm) | s (mm) | Normal force measured (kN) | Normal force CSM (kN) | Difference | Rolling force measured (kN) | Rolling force CSM (kN) | Difference |
|---|---|---|---|---|---|---|---|
| 4 | 40 | 122.0 | 117.9 | -3.4% | 5.8 | 10.4 | +78.5% |
| 6 | 60 | 184.2 | 154.2 | -16.3% | 10.1 | 16.6 | +64.6% |
| 8 | 60 | 212.5 | 169.5 | -20.2% | 17.2 | 21.1 | +22.9% |

Measured values: Jeong, Choi and Lee (2023, Table 3). CSM values: project code.

CSM runs 3 to 20 percent low on normal force and 23 to 79 percent high on rolling force. That's fine for a prior, since the GP only learns the difference, and it confirms CSM alone has no optimum.

### 5.2 Plan for the rest of the project

![Figure 2: Gantt chart for the whole project, made in draw.io, with build work done by end of January and the final report finished by mid-March, ahead of the 4 April deadline](fig_gantt.png)

**Table 14: Phases, gates and fallbacks**

| Phase | Main tasks | Writing task | Gate | Pass condition | If it slips |
|---|---|---|---|---|---|
| 1. Verify | Packing, single bond test, pilot run | Method notes on set-up and verification | G1 (finish) | Bond breaks at the expected load; packing is dense; strength ratio responds | Switch to LAMMPS |
| 2. Calibrate | UCS and Brazilian sweeps | Calibration section and figures | G2 | UCS, tensile strength and stiffness each within 10 percent | Prioritise tensile strength and stiffness; record the gap |
| 3. Converge and cut | Convergence checks; first full cut; timed run | Convergence results | G3 | Convergence passes; one cut runs overnight | Coarser particles, fewer extra runs |
| 4. Run matrix | Full spacing, penetration and seed matrix | Draft results chapter | | All planned runs complete | Drop the extra runs |
| 5. Validate | Compare with published tests | Validation section | G4 | Each check reported against the criteria | Report the gap honestly; no re-tuning |
| 6. Surrogate | Fit GP; find optimum; answer RQ2 | Surrogate section and discussion | Core | Optimum with 95 percent interval | Read the optimum straight off the runs |
| 7. Write up | Final report, figures, viva | Full draft, edit, submit | | Report submitted | Earlier phase notes already form most of the draft |

G1 slipped, so later gates are under more pressure, but the reduced core plan still applies and extra runs get dropped first. Long batch runs go unattended over the winter break, each phase ends with a short write-up note, and progress is reviewed with the supervisor at each gate.

---

## 6. Conclusion and Self-Reflection

### 6.1 Status of each objective

**Objective 1** - Started, not met. YADE runs and skeleton scripts exist, but packing, the bond test and the pilot are still to come.

**Objective 2** - Not started, scripts ready.

**Objective 3** - Not started. The cutting script is drafted, and the SE check and null models are tested.

**Objective 4** - Code written and run on made-up data, and the CSM prior is checked (Table 13).

The plan and criteria are fixed and the analysis side is ready, but the DEM work is behind, so Phase 1 is the priority.

### 6.2 Self-reflection

The best call was building the physics baseline and analysis code before any DEM work, so what a good result looks like is already known, and fixing criteria early stops the goalposts moving.

Setup took way longer than expected. Getting YADE running in WSL, sorting Python environments and ending up with several project copies all ate time, and several key papers were paywalled.

The main lesson is that most of the risk sits in calibration and run time, not code. So one Git folder will be kept, small tests run before big ones, a pilot cut timed early, and reading booked in the same week as the matching build step.

---

## References

ANSYS Inc. (2025a) *Rocky DEM User's Guide 2025 R2: Program limitations*. Available at: https://ansyshelp.ansys.com (Accessed: 8 December 2026).

ANSYS Inc. (2025b) *Rocky DEM Technical Manual 2025 R1: Breakage models*. Available at: https://ansyshelp.ansys.com/public/Views/Secured/corp/v251/en/dem_tec/bm.html (Accessed: 8 December 2026).

ASME (2019, reaffirmed 2025) *V&V 10-2019: Standard for verification and validation in computational solid mechanics*. New York: ASME. Available at: https://www.asme.org/codes-standards/find-codes-standards/standard-for-verification-and-validation-in-computational-solid-mechanics

Cho, J.W., Jeon, S., Jeong, H.Y. and Chang, S.H. (2013) 'Evaluation of cutting efficiency during TBM disc cutter excavation within a Korean granitic rock using linear-cutting-machine testing and photogrammetric measurement', *Tunnelling and Underground Space Technology*, 35, pp. 37-54. Available at: https://doi.org/10.1016/j.tust.2012.08.006

Cho, J.W., Jeon, S., Yu, S.H. and Chang, S.H. (2010) 'Optimum spacing of TBM disc cutters: a numerical simulation using the three-dimensional dynamic fracturing method', *Tunnelling and Underground Space Technology*, 25(3), pp. 230-244. Available at: https://doi.org/10.1016/j.tust.2009.11.007

COMSOL (n.d.) *Granular Flow Module: introduction*. Available at: https://doc.comsol.com/6.4/doc/com.comsol.help.granular/granular_introduction.2.1.html (Accessed: 8 December 2026).

DatacenterDynamics (2026) 'Traysar and Armada team up for underground AI infrastructure'. Available at: https://www.datacenterdynamics.com/en/news/traysar-and-armada-team-up-for-underground-ai-infrastructure/ (Accessed: 8 December 2026).

De Marco, A. and Narbaev, T. (2021) 'Factors of schedule and cost performance of tunnel construction megaprojects', *The Open Civil Engineering Journal*, 15(1), pp. 38-49. Available at: https://doi.org/10.2174/1874149502115010038

Fransen, M.P., Langelaar, M. and Schott, D.L. (2021) 'Application of DEM-based metamodels in bulk handling equipment design', *Powder Technology*, 393, pp. 205-218. Available at: https://doi.org/10.1016/j.powtec.2021.07.048

Haghighat, E., Raissi, M., Moure, A., Gomez, H. and Juanes, R. (2021) 'A physics-informed deep learning framework for inversion and surrogate modeling in solid mechanics', *Computer Methods in Applied Mechanics and Engineering*, 379, 113741. Available at: https://doi.org/10.1016/j.cma.2021.113741

IEA (2025) *Energy and AI*. Paris: International Energy Agency. Available at: https://www.iea.org/reports/energy-and-ai (Accessed: 8 December 2026).

IMARC Group (n.d.) *Tunnel boring machine market*. Available at: https://www.imarcgroup.com/tunnel-boring-machine-market. (Accessed: 8 December 2026).

Institute for Government (n.d.) *HS2: costs and controversies*. Available at: https://www.instituteforgovernment.org.uk/explainer/hs2-costs (Accessed: 8 December 2026).

Itasca (n.d.a) *PFC*. Available at: https://www.itascacg.com/software/pfc. (Accessed: 8 December 2026).

Itasca (n.d.b) *End User Licence Agreement*. Available at: https://www.itascasoftware.com/eula/. (Accessed: 8 December 2026).

Jeong, H., Choi, S. and Lee, Y.K. (2023) 'Evaluation of cutting performance of a TBM disc cutter and Cerchar abrasivity index based on the brittleness and properties of rock', *Applied Sciences*, 13(4), 2612. Available at: https://doi.org/10.3390/app13042612

Jeong, H.Y., Jeon, S.W. and Cho, J.W. (2013) 'A numerical study on rock cutting by a TBM disc cutter using SPH code', *Journal of Korean Tunnelling and Underground Space Association*, 15(3), pp. 345-356. Available at: https://doi.org/10.9711/KTAJ.2013.15.3.345

Kalogeropoulos, A. and Michalakopoulos, T. (2021) 'Numerical simulation of rock cutting using YADE', *MATEC Web of Conferences*, 342, 02011. Available at: https://doi.org/10.1051/matecconf/202134202011

Kennedy, M.C. and O'Hagan, A. (2000) 'Predicting the output from a complex computer code when fast approximations are available', *Biometrika*, 87(1), pp. 1-13. Available at: https://doi.org/10.1093/biomet/87.1.1

Kritzinger, W., Karner, M., Traar, G., Henjes, J. and Sihn, W. (2018) 'Digital twin in manufacturing: a categorical literature review and classification', *IFAC-PapersOnLine*, 51(11), pp. 1016-1022. Available at: https://doi.org/10.1016/j.ifacol.2018.08.474

Labra, C., Rojek, J. and Oñate, E. (2017) 'Discrete/finite element modelling of rock cutting with a TBM disc cutter', *Rock Mechanics and Rock Engineering*, 50(3), pp. 621-638. Available at: https://doi.org/10.1007/s00603-016-1133-7

LAMMPS Developers (n.d.) *Bonded particle models*. Available at: https://docs.lammps.org/Howto_bpm.html. (Accessed: 8 December 2026).

Liang, F., Pei, C., Luo, W., You, M. and Tan, F. (2025) 'Numerical simulation analysis of different excavation parameters for TBM 3D disc cutters based on the discrete element method', *Applied Sciences*, 15(1), 38. Available at: https://doi.org/10.3390/app15010038

Long, H., Lu, X., Ma, C., Li, T., Yan, W., Zhang, H. and Dai, K. (2023) 'A dynamic learning method based on the Gaussian process for tunnel boring machine intelligent driving', *Frontiers in Earth Science*, 11, 1121318. Available at: https://doi.org/10.3389/feart.2023.1121318

Mahdevari, S., Shahriar, K., Yagiz, S. and Akbarpour Shirazi, M. (2014) 'A support vector regression model for predicting tunnel boring machine penetration rates', *International Journal of Rock Mechanics and Mining Sciences*, 72, pp. 214-229. Available at: https://doi.org/10.1016/j.ijrmms.2014.09.012

Mohtarami, E., Hekmatnejad, A., Erharter, G.H. and Pena, A. (2025) 'From lab forces to field lifespans: How rock and operating parameters govern TBM disc cutter wear', *Rock Mechanics Bulletin*, 100278. Available at: https://doi.org/10.1016/j.rockmb.2025.100278

Moon, T. and Oh, J. (2012) 'A study of optimal rock-cutting conditions for hard rock TBM using the discrete element method', *Rock Mechanics and Rock Engineering*, 45(5), pp. 837-849. Available at: https://doi.org/10.1007/s00603-011-0180-3

National Audit Office (2026) *High Speed Two reset*. London: NAO. Available at: https://www.nao.org.uk/wp-content/uploads/2026/06/high-speed-two-reset.pdf (Accessed: 8 December 2026).

New Civil Engineer (2024) 'HS2's 16km Chilterns tunnelling completed with second TBM breakthrough'. Available at: https://www.newcivilengineer.com/latest/hs2s-16km-chilterns-tunnelling-completed-with-second-tbm-breakthrough-22-03-2024/ (Accessed: 8 December 2026).

Paraskevopoulou, C. and Boutsis, G. (2020) 'Cost overruns in tunnelling projects: investigating the impact of geological and geotechnical uncertainty using case studies', *Infrastructures*, 5(9), 73. Available at: https://doi.org/10.3390/infrastructures5090073

Quist, J., Johansson, M. and Evertsson, C.M. (2016) 'Bonded particle model calibration using design of experiments and multi-objective optimization', *Comminution '16*, Cape Town. Available at: https://research.chalmers.se/en/publication/246105

Rackl, M., Görnig, C.D., Hanley, K.J. and Günthner, W.A. (2016) 'Efficient calibration of discrete element material model parameters using Latin hypercube sampling and Kriging', *Proceedings of the ECCOMAS Congress 2016*, Crete, pp. 4061-4072. Available at: https://doi.org/10.7712/100016.2092.5915

Rostami, J. (1997) *Development of a force estimation model for rock fragmentation with disc cutters through theoretical modeling and physical measurement of crushed zone pressure*. PhD thesis. Colorado School of Mines. Available at: https://repository.mines.edu/entities/publication/139ea21b-d9e0-4c87-ab35-7f312216fde9 (Accessed: 8 December 2026).

Rostami, J. (2013) 'Study of pressure distribution within the crushed zone in the contact area between rock and disc cutters', *International Journal of Rock Mechanics and Mining Sciences*, 57, pp. 172-186. Available at: https://doi.org/10.1016/j.ijrmms.2012.07.031

Scholtès, L. and Donzé, F.V. (2013) 'A DEM model for soft and hard rocks: role of grain interlocking on strength', *Journal of the Mechanics and Physics of Solids*, 61(2), pp. 352-369. Available at: https://doi.org/10.1016/j.jmps.2012.10.005

Altair (n.d.) *EDEM: the Bonding V2 model*. Available at: https://help.altair.com/EDEM/topics/creator_tree_physics/the_bonding_v2_model_r.htm (Accessed: 8 December 2026).

Siemens (n.d.) *Simcenter EDEM*. Available at: https://www.siemens.com/en-us/products/simcenter/fluids-thermal-simulation/edem/. (Accessed: 8 December 2026).

The Boring Company (n.d.) *Prufrock*. Available at: https://boringcompany.com/prufrock. (Accessed: 8 December 2026).

Traysar (2026) 'Traysar launches Terminus; partners with Armada to bring sovereign AI infrastructure underground'. Available at: https://www.traysar.com/news/traysar-launches-terminus-armada (Accessed: 8 December 2026).

Xu, C. et al. (2022) 'Comparison of DEM models with different elemental dimensions for TBM disc cutter rock fragmentation', *Sustainability*, 14(19), 12909. Available at: https://doi.org/10.3390/su141912909

YADE Project (n.d.) *Yade documentation*. Available at: https://yade-dem.org/doc/. (Accessed: 8 December 2026).

---

## Appendix A: Glossary

| Term | Meaning |
|---|---|
| TBM | Tunnel boring machine. Digs a full tunnel face in one pass |
| Cutterhead | The rotating front face of the TBM that holds the cutters |
| Disc cutter | A steel ring that rolls on the rock and breaks it |
| Thrust | The total force pushing the cutterhead into the rock |
| Normal force | Force pushing one disc into the rock |
| Rolling force | Force needed to roll one disc along the rock |
| Penetration (p) | Depth the disc goes into the rock per pass |
| Spacing (s) | Distance between neighbouring cutter tracks |
| s/p | Spacing divided by penetration. The main ratio for comparing cuts |
| Chip | A piece of rock that breaks out between two grooves |
| Crushed zone | Powdered rock right under the disc tip |
| Ridge | Rock left standing when cracks from two grooves do not meet |
| Specific energy (SE) | Energy used per volume of rock removed. Lower is better |
| UCS | Uniaxial compressive strength. Stress at which rock fails when squeezed |
| Tensile strength | Stress at which rock fails when pulled, measured by the Brazilian test |
| Brazilian test | A disc of rock is squeezed across its diameter until it splits |
| Young's modulus (E) | Stiffness. How much rock deforms under load |
| LCM | Linear cutting machine. A full-scale rig that drags a real disc over a rock block |
| CSM model | Colorado School of Mines formula for cutter forces |
| DEM | Discrete element method. Models material as many small particles |
| Contact law | The rule for the force between two touching particles |
| Bonded-particle model | DEM where particles are glued; broken bonds act as cracks |
| JCFpm | The bonded rock contact law in YADE |
| Time step | The tiny step in time between each update of the simulation |
| Damping | Removes artificial bouncing from the simulation |
| Pseudo-2D | One layer of particles that can only move in a plane |
| Boundary conditions | Rules at the edges of the model, such as a fixed base |
| Quasi-static | Loading slowly enough that speed does not change the result |
| Verification | Checking the code solves its equations correctly |
| Calibration | Tuning model inputs until virtual lab tests match the real rock |
| Validation | Checking the model predicts real results it was not tuned on |
| Convergence | Results stay about the same when particles get finer or loading slower |
| Null model | A simple baseline the model must beat for a pass to count |
| Surrogate | A fast model fitted to a few slow simulation runs |
| Gaussian process (GP) | A surrogate that also gives its own uncertainty |
| Two-fidelity GP | A GP that combines a cheap model with an expensive one |
| Bayesian optimisation | Uses the GP to choose the next most useful run |
| Expected improvement | The rule Bayesian optimisation uses to pick that run |
| Leave-one-out error | Error found by hiding each run in turn and predicting it |
| Digital model | A computer version of a real system, built from physics and lab data, that runs on its own |

## Appendix B: Originality and Use of AI declaration

Generative AI (Claude, Anthropic) was used in this report: to search for and summarise sources, to check the plan against the coursework brief, and to help draft and edit text. The supervisor and the module leader both agreed to this use for the initial progress report. All decisions about the project's aims, scope and method were made by the student, and every section was checked and edited by the student. All numbers come from the cited sources or the project code, and the student takes full responsibility for the content.

The completed LSBU Originality and Use of Generative AI form follows this statement.

## Appendix C: Ethics form

Signed first page attached.

## Appendix D: Requirements

| ID | Requirement | How it is checked |
|---|---|---|
| F1 | Compute CSM forces and specific energy | Unit tests against a hand calculation |
| F2 | Generate and save a dense particle packing | Packing file exists, density checked |
| F3 | Run virtual UCS and Brazilian tests | Results recorded in the calibration file |
| F4 | Simulate two cutters in sequence | Force curve and crack log produced |
| F5 | Detect chips and compute specific energy | Unit test on a hand-made bond graph |
| F6 | Run the full matrix unattended, skipping finished runs | Restart test |
| F7 | Fit the GP surrogate and report the optimum with a 95 percent interval | Leave-one-out error, synthetic data test |
| F8 | Suggest next runs by expected improvement | Synthetic data test |
| F9 | Compare with published results using fixed criteria and null models | Unit tests of the checks |
| N1 | One cut finishes overnight on a laptop | Timed pilot run |
| N2 | Every number traces to a commit, parameter file and log | Run keys and Git tags |
| N3 | Analysis reproduces from a clean copy | Clean-clone test |
