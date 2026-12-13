# Supervisor meeting prep: the IPR end to end

Each section gives what the IPR says, the reasons behind it, and the questions Bugra is likely to ask, with answers. All numbers below come from the IPR and its cited sources. Nothing new is added.

---

## 0. The whole project in 60 seconds

- **Question:** can a cheap 2D particle simulation of granite, tuned only on standard rock lab tests, find the same best disc-cutter spacing that expensive full-scale cutting tests found?
- **Rock:** Hwangdeung granite.
  - UCS 209 MPa, tensile 9.2 MPa (Jeong, Choi and Lee 2023, Table 2).
  - E 54.5 GPa (Cho et al. 2013, Table 1).
- **Truth to check against:** Cho et al. (2013) LCM tests. The best spacing was 40 mm at p = 4 mm and 60 mm at p = 6 and 8 mm, which is s/p of 10, 10 and 7.5.
- **Tools:** YADE DEM with the JCFpm bond law, pseudo-2D. Python analysis. Two-fidelity Gaussian process with the CSM formula as a prior.
- **Golden rule:** calibrate on rock tests only, and validate on LCM only. Pass criteria are fixed before looking.
- **Two RQs:**
  - RQ1: does the optimum match?
  - RQ2: how many runs does the GP need before its error stops dropping?

If you can say those five bullets cleanly, you're 80% there.

---

## 1. Introduction

### 1.1 Motivation
- Tunnels overrun badly. Across 39 megaprojects, cost overran by 27% and schedule by 34% (De Marco and Narbaev 2021).
- HS2 is the UK example, and its Chiltern TBMs took 2021 to 2024. You already admit it's chalk, not hard rock. Good, keep that honesty.
- **Hard rock cost:** cutter failure is about 1/5 of spending, and about 1/3 in very hard rock. Cutter changes take nearly 1/3 of project time. Both are secondary citations through Mohtarami et al. 2025.
- **Demand:** TBM market about USD 6bn in 2024. AI data centres are going underground (Traysar and Armada). These are company claims, and the report says so.

**Likely Q:** "Why cutter spacing, of all things?"
**A:** It's the one design variable that can be tested cleanly. SE depends strongly on it, and it has a clear optimum, so there's a measurable target. Long-term goal: faster hard-rock boring, because less energy per m³ means more advance for the same power.

**Likely Q:** "You cite Wan and Su through Mohtarami. Did you read the originals?"
**A:** No, and the report flags them as secondary ("cited in"). Be upfront about it.

### 1.2 Background terms (know these cold)
- **Disc cutter:** a 432 mm steel ring with a 14 mm tip. It rolls in a circle on the face and pushes in.
- **Penetration p and spacing s:** the depth per pass, and the gap between neighbouring tracks.
- **Chip formation:** cracks run sideways from each groove. If the cracks from the two grooves meet, a chip breaks off.
  - Too close and you over-crush the rock into dust, which wastes energy.
  - Too far apart and the cracks never meet, so a ridge is left standing.
  - So SE against s/p is U-shaped.
- **SE (specific energy):** work divided by removed volume.
  - Work is rolling force × distance.
  - Units: 1 kWh/m³ = 3.6 MJ/m³.
  - The optimum is at minimum SE.
- **Rock tests:**
  - UCS: squash a cylinder.
  - Brazilian: squeeze a disc across its diameter so it splits, which gives tensile strength.
  - E: stiffness.
  - UCS/tensile is about 209/9.2 ≈ 23. Granite fails in tension long before it crushes, which is why the side cracks drive everything.
- **CSM model:** Rostami's empirical force formula. Inputs are UCS, tensile, cutter geometry, s and p. Outputs are the normal and rolling forces. It has no fracture physics.
- **DEM:** the rock is made of bonded discs. A bond breaks when its strength is exceeded, broken bonds make cracks, and cracks that join make chips. Fracture emerges on its own instead of being assumed.
- **Calibration / verification / validation (ASME V&V 10):**
  - Verification: is the maths right?
  - Calibration: tune the bonds so virtual lab tests match the real ones.
  - Validation: predict data the model never saw.
- **GP:** a regression that gives a mean and an uncertainty band.
  - Two-fidelity (Kennedy and O'Hagan 2000): DEM(x) ≈ ρ·CSM(x) + δ(x). The GP only learns the discrepancy δ, so it needs fewer expensive runs.
- **Digital model** (Kritzinger et al. 2018): no live data link.
  - Kritzinger's three levels: a digital model has no automatic data flow, a digital shadow has a one-way flow, and a digital twin has a two-way flow.
  - That's why it isn't called a "twin". Bugra suggested the framing, so be ready to say this.

### 1.3–1.5 Problem, aim, objectives
| Obj | What | Pass |
|---|---|---|
| 1 | Build the 2D YADE model and verify it | Agrees with hand calculations within 15% |
| 2 | Calibrate on rock tests only | UCS, tensile and E each within 10% |
| 3 | Two-cutter sweep, validate | Optimum inside the measured range, SE trend within 20%, beats both null models |
| 4 | Two-fidelity GP | Optimum s/p with a 95% interval, plus an error vs runs curve |

**Likely Q:** "Why 15%, 10%, 20%? Where do these numbers come from?"
**A:** They're engineering judgement, fixed in the proposal before any data.
- 10% for calibration: published DEM calibrations hit about 3% (Xu 2022, Table 1), so 10% is achievable but not loose.
- 20% for the SE trend: Cho 2010 got within 20% for uniform rocks with 3D continuum.
- The point is they were fixed in advance, not that they're magic.

### 1.6 RQs
- **RQ1** is the science question.
- **RQ2** is the computing question: the sample-efficiency of the surrogate.

**Likely Q:** "How will you measure RQ2 exactly?"
**A:** A learning curve. Fit the GP on n = 5, 10, 15… runs, then measure the leave-one-out error and the error of the predicted optimum. Repeat with three priors (none, flat, CSM). If the CSM prior helps, its curve drops faster. "Enough runs" is the point where adding runs stops shifting the optimum interval meaningfully.

### 1.7 Scope
- **In:** one granite, two cutters, a 2D slice, s and p only.
- **Out:** the full cutterhead, 3D rolling, wear, confining stress, live data.
- **Key line:** the model is for *ranking spacings*, not absolute forces.

### 1.8–1.9 Commercial and LSEPI
- **Commercial:** fewer LCM tests are needed, and the tools are free. It's framed as "possible, not shown".
- **Legal:** YADE is under GPL v2, published data is cited, and there's no personal data.
- **Ethical:** criteria are fixed in advance and there's no tuning on validation data. That's research integrity.
- **Professional:** BCS Code and ASME V&V 10.

---

## 2. Literature review

### 2.2 LCM tests
- **Jeong, Choi and Lee 2023:** 15 rocks, 27 conditions. Optimum s/p ranges from 7.5 to 18, but one granite sits at 25 in their own Table 3.
  - The SE regressions are weak, with R² of 0.43–0.47.
  - **You found an error.** They list this granite at 4.17 kWh/m³, but the original Cho 2013 gives 41.7 MJ/m³, which is 11.6 kWh/m³. So only Cho values are used. This is a great thing to mention, because it shows you traced numbers back to source.
- **Cho et al. 2013:** the real source.
  - Full 432 mm cutter at p = 4, 6 and 8 mm.
  - Volume measured by 3D photogrammetry, checked against sand filling to within 5%.
  - **Key insight (p. 45):** if you use nominal volume s × p × length, SE just keeps falling with spacing and never shows an optimum. You need the *real* chip volume.
  - That's why `fragments.py` measures removed area from the bond graph instead of assuming s × p.

**Likely Q:** "Why not use more rocks from Jeong 2023 for validation?"
**A:** Each extra rock needs its own calibration (UCS, BTS, E), and the scope is one granite. Also, their summarised numbers have errors, so you'd want original sources.

### 2.3 CSM
- Rostami 1997: regression on an LCM database. UCS 28–280 MPa, s 25–150 mm, R² about 0.8.
- **The critical flaw:** spacing enters as a small power term, so force rises then plateaus with s. It never predicts an optimum, and chip formation is *assumed*.
- **Your Table 13 check:** normal force 3–20% low, rolling force 23–79% high.

**Likely Q:** "If CSM is that wrong on rolling force, why use it as a prior?"
**A:**
- The GP learns the difference δ(x) and a scale ρ, so a biased but smooth prior still helps if it has the right *shape*.
- If it hurts, the comparison shows it. Three priors are tested (none, flat, CSM), so a bad prior gets caught rather than assumed good.
- CSM gives forces, but the prior on SE needs a volume. The prior is CSM rolling force × length / nominal volume. Know that this has no optimum, so it acts as a trend prior, not an optimum prior.

### 2.4 Numerical studies (the core of the review)
| Study | Method | Key result | Key weakness |
|---|---|---|---|
| Cho 2010 | AUTODYN-3D, 8 rocks | SE within 20% for uniform rocks | Poor for jointed and layered rock; only 4–5 LCM points per rock |
| Jeong, Jeon, Cho 2013 | SPH 3D, same granite | Optimum 60 mm, matches LCM | SE errors 42–58% at p = 8; optimum right even though energy was wrong |
| Moon and Oh 2012 | PFC2D, about 23,500 particles, basalt | s/p ≈ 10 | UCS 28.4 below the lab range of 35–63; UCS/T only 4.3; no LCM of the same rock |
| Xu 2022 | PFC2D and 3D, Colorado red granite | Calibration within 3% | 3D SE up to about 48% off; 2D was static indentation; says 2D for the optimum "would be problematic" |
| Liang 2025 | 3D DEM, 46,271 particles | Optimum 60 mm, rolling force 32.9 vs 32.2 kN | SE 19% high; calibrated on cohesion and friction, not UCS or BTS; optimum barely moves with p |
| Labra 2017 | DEM + FEM 3D, gneiss | SE vs s/p plot | Never states an optimum; checked against field data and CSM, not LCM |
| Kalogeropoulos 2021 | YADE, drag pick, sandstone | Only YADE cutting paper | Tuned on cutting force, which breaks the V&V rule |

**The big takeaway** comes from Jeong, Jeon and Cho 2013: the optimum location is robust even when SE magnitudes are off. So you validate the *location* and the *normalised trend*, not raw numbers.

**Hardest likely Q:** "Xu et al. say 2D is problematic for the optimum. Why are you doing 2D?"
**A:**
1. Xu's 2D was a static punch. Yours has two sequential *moving* passes, so the inter-groove chip can actually form. That's the mechanism that sets the optimum.
2. Moon and Oh's 2D did get an optimum near the LCM range for basalt.
3. A laptop can't do a 3D sweep. Xu's 3D needed 241,135 particles.
4. It's a falsifiable claim with criteria fixed in advance. If 2D fails, that's a valid result for RQ1.

**Likely Q:** "Liang's optimum barely moves with p. Why does that matter?"
**A:** If s/p were the governing ratio, a fixed optimum s means the optimum s/p changes with p. Cho's LCM shows 40 → 60 → 60 mm, so it does move a bit. Liang's flat result hints their model may not capture the p-dependence. Your model should be checked on that.

### 2.5 Calibration and surrogates
- **UCS/T ratio problem:**
  - Bonded spheres give low ratios (Moon and Oh only reached 4.3).
  - JCFpm's *interaction range* bonds near-neighbours too, which mimics grain interlocking (Scholtès and Donzé 2013).
  - Kalogeropoulos took it from 8.3 to 15.3 in YADE.
  - Granite needs 23, so this is your biggest technical risk (R3).
- **Calibration methods:**
  - Quist 2016 used DoE on Brazilian tests and found an accuracy vs cost trade-off.
  - Rackl 2016 used LHS + Kriging. Kriging is a GP, so it's the same family as your method.
- **Surrogates in tunnelling:**
  - Mahdevari 2014 used SVR with no uncertainty.
  - Long 2023 used a GP with 95% intervals but never checked the intervals' coverage.

**Likely Q:** "What's an interaction range, physically?"
**A:** Particles bond to neighbours within γ × (r1 + r2), not just to the ones touching. A larger γ gives more bonds per particle, so the rock is harder to crush but similar in tension. That lifts UCS/T. The values tested (1.10 to 1.25) come from Kalogeropoulos.

**Likely Q:** "What happens if you can't reach 23?"
**A:** The gate G2 fallback kicks in:
- Prioritise matching tensile strength and E, because tension drives chipping.
- Record the UCS gap.
- Report it.
- A thin 3D slab is the further fallback.

### 2.6–2.8 Comparison table, gaps, contribution
**Four gaps:**
1. No pass criteria in advance or null models.
2. No uncertainty on the optimum.
3. Finding the optimum is expensive.
4. Nothing open or repeatable, and no YADE disc-spacing study.

**Contribution:** no reviewed study does all four together.
**Limits you state:** pseudo-2D, one granite, two cutters, and only three LCM penetrations.

**Likely Q:** "Is 'nobody did all four' really a contribution?"
**A:** Each piece exists separately. The novelty is the *combination*: a pre-registered validation against a held-out LCM, with a quantified uncertainty on the optimum, a physics-informed surrogate, and an open pipeline. For a BSc CS project, the CS contribution is the reproducible pipeline + surrogate + V&V framework, more than new rock physics.

---

## 3. Technical review

The method is criteria-based. Required criteria are pass/fail, and Desired ones decide between what's left. This is the same style as the ICD technical review.

### DEM engine
- **Rocky and COMSOL:** no breakable bonds, so they're out.
- **PFC and EDEM:** they have bonds, but they're paid, and PFC's academic licence is size-capped.
- **YADE vs LAMMPS:** both are free.
  - YADE has JCFpm, built for rock, and one cutting paper.
  - LAMMPS was built for molecules, with no rock-cutting work found.
- **Choice:** YADE, with LAMMPS as the backup.
- **Caveat:** the Rocky 32k cap and the PFC cap came from docs and an old EULA page and aren't fully verified. If asked, say so.

### Contact model
- JCFpm is the only option in YADE, and its interaction range addresses UCS/T.

### 2D vs 3D
- Only pseudo-2D runs a sweep on a laptop.
- **"Pseudo-2D":** one layer of spheres constrained to move in a plane. YADE is 3D natively, so you lock one direction.

**Likely Q:** "How do you convert 2D results to SE?"
**A:**
- Work is the force per unit thickness × distance.
- Volume becomes the removed *area* × unit thickness.
- The thickness cancels in SE, which is energy per volume.
- That's why only the normalised trend is compared, never raw forces.

### Surrogate
- Polynomials, random forests and NNs fail on either data volume or uncertainty.
- PINNs suit continuum problems, not fracture.
- Only GPs pass both Required criteria.
- The two-fidelity GP adds physics.

### Run selection
- **Calibration:** Latin hypercube, because you need to cover the space.
- **Cutting:** a small grid first, then expected improvement (EI).
- **EI** picks the next point where improving on the best SE so far is most likely. It balances exploring uncertain areas against exploiting good ones.

### Language
- Python.
- scikit-learn has no two-fidelity GP, so you build it, which is real CS work.

---

## 4. Methodology

### Pipeline: pack → calibrate → cut → collect → surrogate → validate
1. **Pack:** one dense layer, reused by every test. Using the same packing removes one source of variation.
2. **Calibrate:** sweep bond parameters over virtual UCS and Brazilian tests, then compare with targets in `calib_report.py`.
3. **Cut:** cutter 1, then a checkpoint, then cutter 2 at spacing s.
   - Every spacing branches from the same cutter-1 state, which roughly halves the compute.
   - This mimics the real sequence, where the groove already exists when the next disc arrives.
4. **Collect:**
   - Build a graph of intact bonds. Connected components = fragments, and anything detached from the main block = removed rock.
   - Work = ∫ F dx from the force curve.
   - SE = work / removed area.
5. **Surrogate:** two-fidelity GP, giving the optimum + 95% interval + EI suggestions.
6. **Validate:** fixed criteria + null models.

### Boundary conditions (Table 9). Expect "why" questions here.
- **Base fixed:** stands in for the rock mass below.
- **Sides on frictionless rollers:** confine the block without adding fake friction strength.
- **Top free:** that's the tunnel face.
- **Cutter rigid at constant slow speed:**
  - Steel E is about 200 GPa against granite at about 54.5, so treating it as rigid is fine.
  - Slow speed is quasi-static, so inertia doesn't inflate the forces.
  - Displacement control sets p exactly.
- **Debris removed between cutters:** a real cutterhead clears muck.

**Likely Q:** "How do you know the speed is slow enough?"
**A:** The convergence check. Halve the cutter speed, and if the results change by less than 10%, it's quasi-static enough.

**Likely Q:** "Damping and time step?"
**A:**
- The time step comes from YADE's critical step (P-wave based) with a safety factor.
- Numerical damping removes artificial oscillation.
- Both are in the convergence checks. Don't claim specific values, because they aren't set yet.

### Pass criteria (Table 10)
| Stage | Pass |
|---|---|
| Verification: single bond, hand calculations, energy balance | Within 15% |
| Convergence: finer particles (recalibrated), half speed, bigger block, 3 packings | Change below 10% |
| Calibration | UCS, T and E each within 10% |
| Validation: optimum | Inside the measured range |
| Validation: SE trend | Within 20%, **and** the flat-line and CSM-trend null models both fail |
| Validation: chip / no chip | Correct at 80% of points |

**Why null models?** A flat line can sometimes be "within 20%" by luck if the SE curve is shallow. If the null passes too, your pass means nothing. The model has to do better than trivial.

**Likely Q:** "Measured range for the optimum: with only spacings tested at certain steps, what is the 'range'?"
**A:** It's the bracket between the neighbouring tested spacings around the measured best. Be ready to say that you define it from Cho's tested spacings at each p.

### Design of experiments
- About 42 runs over s × p × seed. Seeds are repeat packings, which give the run-to-run scatter. **No reviewed paper used repeat seeds**, so this is a strength.
- Each run has its own parameter file and unique key, so results are traceable.
- The runner is restartable.

### Risks
The top risks score 6:
- R1: laptop too slow.
- R3: UCS/T too low.
- R4: 2D forces off.
- R8: time.
- R9: data loss.

Compute: 8-core Ultra 7, 16 GB, about 6–7k particles. The real unknown is time per cut, and the pilot measures it.

---

## 5. Plan and progress

- **Done:**
  - Proposal and ethics.
  - WSL + YADE install.
  - CSM coded + unit tested.
  - Analysis pipeline rehearsed on fake data.
  - Lit review.
- **Not done:** the 2D pilot. **G1 is only partly passed.** Own it. Setup and the lit review took longer than planned.
- **Table 13** is the only real result: CSM against measured forces.

**New timeline (the Gantt):**
- Build phases 1–6 from 7 Dec to 31 Jan:
  - P1 verify, 7–14 Dec.
  - P2 calibrate, 14–21 Dec → G2.
  - P3 converge + first cut, 21–28 Dec → G3.
  - P4 run matrix over the break, 28 Dec–11 Jan.
  - P5 validate, 11–18 Jan → G4.
  - P6 surrogate, 18–31 Jan.
- Final report drafted in Feb–mid March, edited until 2 April, **deadline 4 April**.

**Likely Q:** "P1 to P3 in three weeks, including the bit that's already slipped, is that realistic?"
**A:**
- The analysis side is already done, so only the DEM work remains.
- The scripts exist as skeletons.
- The fallbacks are defined: LAMMPS, coarser particles, dropping extra runs.
- The reduced core plan is the minimum viable result.
- Also, the final report has about two months of buffer, so a slip of a couple of weeks is absorbable.

---

## 6. Conclusion
- **Obj 1:** started.
- **Obj 2 and 3:** not started, but the scripts are ready.
- **Obj 4:** code tested on fake data.
- **Lesson:** the risk sits in calibration and runtime, not code.

---

## Rapid-fire questions to rehearse

1. **What's the difference between verification and validation?**
   Verification: solving the equations right. Validation: solving the right equations, checked against reality.
2. **Why can't you calibrate on LCM data?**
   Then validation is circular, and passing proves nothing.
3. **What is SE and why is the minimum the optimum?**
   Energy per removed volume. The minimum means the least energy wasted on crushing.
4. **Why measure the real volume, not s × p?**
   With s × p, SE falls forever and there's no optimum (Cho 2013, p. 45).
5. **What does a GP give that a polynomial doesn't?**
   Calibrated uncertainty, which gives the 95% interval on the optimum.
6. **What's ρ and δ in two-fidelity?**
   DEM ≈ ρ·CSM + δ. ρ is a scale and δ is a GP-learned discrepancy.
7. **What are seeds for?**
   Different random packings. They show how much of the result is packing noise, which no reviewed study measured.
8. **What does "pseudo-2D" lose?**
   Out-of-plane cracking and the 3D rolling contact. That's why absolute forces aren't trusted.
9. **How is a chip detected?**
   Connected components of the intact-bond graph. A component detached from the main block is a chip.
10. **What if validation fails?**
    It gets reported as a fail, with no re-tuning. It's still a valid answer to RQ1.
11. **Why YADE over PFC when most papers use PFC?**
    PFC is paid and size-capped. YADE is free and open, which matches gap 4.
12. **Weakest part of the project?**
    Reaching UCS/T ≈ 23 in 2D, and the 2D-vs-3D question that Xu raises. Saying this yourself looks good.
