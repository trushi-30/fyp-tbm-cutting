# Study notes A: the Korean LCM and simulation papers

Papers covered (text extractions in `docs/papers_txt/`):

1. Cho, Jeon, Jeong, Chang (2013), TUST 35, 37–54. LCM tests + photogrammetry + AUTODYN-3D on Hwangdeung granite. **This is your validation dataset.**
2. Cho, Jeon, Yu, Chang (2010), TUST 25, 230–244. AUTODYN-3D (FEM + erosion) simulation of two sequential cuts, 8 Korean rocks.
3. Jeong, Jeon, Cho (2013), J. Korean Tunn. Undergr. Sp. Assoc. 15(3), 345–356. Same problem with SPH particles instead of FEM elements, Hwangdeung granite.
4. Jeong, Choi, Lee (2023), Appl. Sci. 13, 2612. Database of Korean LCM tests, regressions against brittleness indices.

Page numbers below are the journal page numbers printed in the text. "Not in the text" means I could not find it in the extraction, so check the PDF before using it.

---

## 0. Start here: the shared ideas in plain English

**What a disc cutter does.** A TBM (tunnel boring machine) has a big rotating head covered in steel discs. Each disc is pushed into the rock (that push is the **normal force**, Fn) and rolled along a circular track (the force resisting the rolling is the **rolling force**, Fr). Under the disc the rock gets crushed into powder. Cracks shoot out sideways from that crushed zone. If a crack from one groove meets a crack from the neighbouring groove, a chip of rock between them pops off. That chip is "free" rock, broken by cracks instead of by crushing, so it is cheap in energy.

**Spacing s and penetration p.** p is how deep the disc sinks per pass (mm). s is the sideways distance between neighbouring grooves (mm). The ratio s/p is the main design knob.

- s/p too small: grooves overlap, you crush lots of rock into fine dust. Wasteful.
- s/p too big: cracks from the two grooves never meet. A **ridge** of uncut rock is left between grooves. Also wasteful, and ridges damage the cutter head.
- Somewhere in between is the **optimum s/p** where energy per volume is lowest.

**Specific energy (SE).** Energy spent per volume of rock removed. Formally

SE = (mean rolling force x cut length) / (volume removed) = MRF / Q

where Q is volume per unit cut length. Units: kN x mm = J, and J / cm³ = MJ/m³. So if you plug MRF in kN, l in mm and V in cm³ you get MJ/m³ straight away (Cho 2013, Eq. 1, p. 39). 1 kWh = 3.6 MJ, so MJ/m³ / 3.6 = kWh/m³ (Cho 2013 Fig. 9 uses this dual axis: 100 MJ/m³ on one side lines up with 28 kWh/m³).

Why rolling force only? The rolling force acts along the direction of motion, so force x distance is the work done. The normal force does almost no work because the disc barely moves vertically once it is at depth p.

**LCM (linear cutting machine).** A lab rig that drags a real full-size 17 inch disc in straight lines across a big block of rock. Full scale, so no scaling fudge. Expensive and slow, so few data points.

**Unrelieved vs relieved cut.** A cut far from any neighbour is "unrelieved" (acts alone). A cut next to an earlier groove is "relieved" because the earlier damage helps it.

---

## 1. Cho et al. (2013) — LCM + photogrammetry on Hwangdeung granite

### Background and aim

Plain English: earlier LCM studies worked out removed volume by assuming everything between two grooves came out (volume = s x p x length). That is fine at small spacing but wrong once ridges form. So SE looked like it kept dropping with spacing, and you could not find a real minimum. This paper measured the actual removed volume with 3D photos, found the real optimum s/p for a Korean granite, and checked that an AUTODYN-3D simulation reproduces it.

Formal: full-scale LCM tests at p = 4, 6, 8 mm over a range of s/p; volume via ShapeMetrix3D photogrammetry; SE from measured volume (SE_M) vs calculated volume (SE_C); comparison with 3D dynamic FEM (Sections 1–2, pp. 37–38).

### Set-up and method

- **Rock**: Hwangdeung Granite. Table 1 (p. 38): specific gravity 2.65, UCS (S_C) 209 MPa, BTS (S_T) 9.2 MPa, S_C/S_T 22.7, E 54.5 GPa, Poisson's ratio 0.15. Minerals: quartz 35–39 %, plagioclase 6–12 %, orthoclase 31–40 %, biotite 13–15 %, basic minerals 1–4 %, opaque 2 %. Fracture toughness K_IC is **not** in this table.
- **Machine**: KICT LCM, designed for cutter loads up to 500 kN (Section 2.2, p. 38). Two orthogonal hydraulic rams: one shifts the block sideways (sets s), one drags it (cuts).
- **Cutter**: 432 mm (17 in) constant cross-section (CCS) disc, tungsten carbide (p. 38). Tip width vs penetration in Table 2 (values not in the extraction).
- **Specimen**: 0.8 x 0.8 x 0.3 m, cast in concrete inside a steel box for confinement (p. 38).
- **Procedure**: several conditioning cuts on the fresh surface first, so the surface looks like a real damaged tunnel face. Then 3 pre-conditioning cuts, the main cut at the set s/p, then 2–3 more conditioning cuts, repeated until about 150 mm cumulative depth out of 300 mm (pp. 38–39).
- **Test matrix**: p = 4, 6, 8 mm; s/p = 5, 7.5, 10, 12.5, 15, 20 per the text (p. 38). Note: the extracted Table 4 also has rows at s/p 25 and 40 for some p, and not every p has every s/p. Check the PDF.
- **Forces**: three-axis load cell between head frame and disc (normal, rolling, side) (p. 39).
- **Volume**: ShapeMetrix3D. Two stereo photos → 3D surface → trim → ASCII coordinates → volume in Surfer 8.0 (Section 2.3, p. 41, Fig. 3). Accuracy checked against sand filling of grooves: max relative error under 5 % (p. 38).
- **Calculated volume**: V_C = s x p x l x (n − 1) (Eq. 2, p. 41).
- **SE**: Eq. 1, SE = MRF x l / V = MRF / Q, in MJ/m³ (p. 39).
- **Simulation**: AUTODYN-3D (FEM, explicit dynamic, Lagrange). All rock boundaries fixed except top. Cutter moves horizontally, tip rotates at matching angular speed. 16 force gauges in tip elements (p. 41). V-shaped cutter, 432 mm diameter, 80 mm thick, tip angle tuned so contact width matches the CCS cutter at each p (p. 43, Fig. 5). Rock elements 3 mm cubes (0.027 cm³). Material (Table 3, p. 40): linear EOS, B = E/3(1−2ν), S = E/2(1+ν); Drucker–Prager with Stassi hardening; yield 90 % of S_T in tension and 90 % of S_C in compression; principal stress failure with tensile failure stress S_T, max principal stress difference/2 = S_C/2; tensile failure strain e_T = S_T/E; crack softening on; G_f = K_I²/E; associative bulking; no stochastic failure. Removed volume via **erosion**: elements that hit tensile failure are deleted and their mass counted as debris (pp. 43–44).

### Results (exact numbers)

**Table 4 (p. 41), LCM results.** Columns: p, s/p, mean normal, peak normal, mean rolling, peak rolling (kN), V_M/V_C, SE_C, SE_M (MJ/m³).

| p (mm) | s/p | MNF | PNF | MRF | PRF | V_M/V_C | SE_C | SE_M |
|---|---|---|---|---|---|---|---|---|
| 4 | 5 | 99.2 | 253.4 | 3.7 | 15.3 | 0.97 | 48.0 | 54.7 |
| 4 | 7.5 | 119.2 | 282.9 | 5.5 | 14.1 | 1.23 | 57.3 | 51.5 |
| 4 | 10 | 122 | 262.2 | 5.8 | 15.0 | 1.13 | 43.4 | **41.7** |
| 4 | 12.5 | 127.7 | 297.9 | 6.3 | 16.9 | 0.89 | 39.4 | 49.0 |
| 4 | 20 | 147.4 | 253.5 | 5.7 | 14.7 | 0.44 | 19.6 | 49.0 |
| 4 | 25 | 167.3 | 267.7 | 5.9 | 19.5 | 0.35 | 17.8 | 56.7 |
| 4 | 40 | 160 | 223.6 | 5.5 | 21.1 | 0.26 | 13.0 | 55.2 |
| 6 | 5 | 137.2 | 377.1 | 7.5 | 26.2 | 1.03 | 53.6 | 52.1 |
| 6 | 7.5 | 159.1 | 293.6 | 10.7 | 26.6 | 0.96 | 43.4 | 45.3 |
| 6 | 10 | 184.2 | 346.0 | 10.1 | 27.2 | 0.84 | 31.4 | **37.6** |
| 6 | 15 | 172.9 | 337.3 | 10.6 | 29.9 | 0.44 | 23.6 | 53.1 |
| 6 | 20 | 196.7 | 362.1 | 12.9 | 24.4 | 0.43 | 24.0 | 55.3 |
| 6 | 40 | 205.3 | 377.1 | 13.4 | 23.1 | 0.30 | 18.7 | 61.4 |
| 8 | 5 | 167.2 | 359.8 | 13.2 | 33.2 | 0.92 | 41.4 | 44.8 |
| 8 | 7.5 | 212.5 | 507.7 | 17.2 | 47.5 | 1.02 | 35.8 | **35.0** |
| 8 | 10 | 219.3 | 424.4 | 17.3 | 36.6 | 0.50 | 24.2 | 47.9 |
| 8 | 15 | 234.6 | 507.7 | 17.6 | 47.5 | 0.31 | 22.9 | 74.0 |
| 8 | 20 | 228.7 | 401.9 | 17.2 | 32.9 | 0.25 | 17.9 | 70.8 |
| 8 | 40 | 233.9 | 424.4 | 17.6 | 31.2 | 0.18 | 13.7 | 75.9 |

Caution: this table came out of a PDF text dump column by column. The p = 4 rows labelled 20/25/40 line up with Table 6 for s/p 20, but the methods text never mentions s/p 25 or 40. Verify every row against the PDF before typing into `data/lcm.csv`.

**Optimum s/p** (Section 3.1, p. 45; Table 5, p. 43): 10 at p = 4 and 6 mm, 7.5 at p = 8 mm.

**Table 5 (p. 43), SE_M summary:**

| p (mm) | mean SE_M | SD | optimum SE_M | optimum s/p |
|---|---|---|---|---|
| 4 | 51.1 | 4.8 | 41.7 | 10 |
| 6 | 50.8 | 7.2 | 37.6 | 10 |
| 8 | 58.1 | 17.1 | 35.0 | 7.5 |

**Fits:**
- SE vs p (optimum values): SE = 29.47 + 26.71 exp(−p/5.08), R² = 0.99 (Fig. 12, p. 42).
- MNF and MRF vs spacing: power-law fits MNF = a + b s^c (Fig. 7) and MRF = a + b s^c (Fig. 8). Fig. 7 coefficients: p = 4: a 167.3, b 1209, c −0.94, R² 0.86; p = 6: a 205.3, b −3905, c −1.19, R² 0.87; p = 8: a 234.6, b −72100, c −2.52, R² 0.98. Fig. 8 (as extracted, some exponents garbled): p = 4: a 5.9, c −4.71, R² 0.89; p = 6: a 13.4, b −253.7, c −1.11, R² 0.81; p = 8: a 17.6, c −5.48, R² 0.98.
- Forces level off: forces rise until s/p ≈ 15; beyond 15–20 no interaction, cut behaves as unrelieved (Section 3.1, p. 45).
- MNF = 90.1 + 7.77 MRF, R² 0.85; PNF = 69.8 + 1.59 MNF, R² 0.80; PRF = 7.57 + 1.76 MRF, R² 0.86 (Fig. 13, p. 43).
- Cutting coefficient CC (MRF/MNF, in %) = 0.56 + 0.91 p, R² 0.90 (Fig. 14, p. 43).
- Volume: V_M/V_C ≈ 1.0 at s/p 5; > 1 at s/p 7.5 and 10 for p = 4 (undercutting); < 0.5 for s/p > 15 (ridges) (Section 3.2, p. 45).
- p > 8 mm not tested because normal force could exceed cutter and frame capacity (p. 46).

**Table 6 (p. 51), LCM vs simulation** (MRF kN; volume ratio; SE_M MJ/m³). Header says "VC/VM" but the values match V_M/V_C in Table 4.

| p | s/p | MRF LCM | MRF num | ratio LCM | ratio num | SE LCM | SE num |
|---|---|---|---|---|---|---|---|
| 4 | 5 | 3.7 | 5.3 | 0.97 | 1.11 | 54.7 | 58.1 |
| 4 | 7.5 | 5.5 | 6.3 | 1.23 | 1.20 | 51.5 | 54.2 |
| 4 | 10 | 5.8 | 7.1 | 1.13 | 1.20 | 41.7 | 43.1 |
| 4 | 12.5 | 6.3 | 7.8 | 0.89 | 0.87 | 49.0 | 53.2 |
| 4 | 15 | – | 8.2 | – | 0.73 | – | 55.7 |
| 4 | 20 | 5.7 | 8.1 | 0.44 | 0.56 | 49.0 | 53.3 |
| 6 | 5 | 7.5 | 12.2 | 1.03 | 1.21 | 52.1 | 56.0 |
| 6 | 7.5 | 10.7 | 13.3 | 0.96 | 1.12 | 45.3 | 43.7 |
| 6 | 10 | 10.1 | 13.7 | 0.84 | 0.94 | 37.6 | 40.5 |
| 6 | 15 | 10.6 | 14.3 | 0.44 | 0.54 | 53.1 | 48.7 |
| 6 | 20 | 12.9 | 14.5 | 0.43 | 0.43 | 55.3 | 47.2 |
| 8 | 5 | 13.2 | 19.4 | 0.92 | 0.93 | 44.8 | 65.1 |
| 8 | 7.5 | 17.2 | 20.3 | 1.02 | 1.12 | 35.0 | 37.8 |
| 8 | 10 | 17.3 | 21.4 | 0.50 | 0.71 | 47.9 | 46.8 |
| 8 | 12.5 | – | 23.5 | – | 0.55 | – | 49.2 |
| 8 | 15 | 17.6 | 24.6 | 0.31 | 0.44 | 74.0 | 50.8 |
| 8 | 20 | 17.2 | 26.2 | 0.25 | 0.33 | 70.8 | 61.3 |

**Table 7 (p. 53), optimum summary:** LCM optimum s/p 10 / 10 / 7.5 with SE_M 41.7 / 37.6 / 35.0 at p = 4 / 6 / 8. Simulation optimum s/p 10 / 10 / 7.5 with SE 43.1 / 40.5 / 37.8.

Simulated MRF about 20–30 % higher than LCM (Section 3.6, p. 51).

### How they interpreted it

- Optimum s/p 7.5–10, in line with Roxborough and Phillips, Snowdon et al., Chang et al. (p. 45).
- Optimum depends on p, so TBM thrust should be controlled to keep s/p near optimum (p. 45).
- Deeper p gives slightly lower SE **only at the optimum spacing**. Away from optimum, mean and spread of SE grow with p (Section 3.3, p. 45).
- SE_C can't find the optimum because it keeps falling as s/p grows. You need measured volume (Section 3.2, p. 45).
- Ridges seen in photogrammetry cross-sections (Fig. 15) and in the sim (Fig. 16) above the optimum (Sections 3.5–3.6).
- Higher simulated MRF blamed on erosion: when elements are deleted the gauge reads zero for a moment, and only non-zero values were averaged (p. 51).
- Conclusion: numerical modelling is a useful tool for cutter head design; combine with LCM (p. 53).

### Limitations

Theirs:
- V-shaped cutter in the model instead of CCS (p. 51).
- Simulated MRF 20–30 % high, force processing needs work (p. 51).
- No p > 8 mm (p. 46).
- Only one rock type in this paper.

Ones I spot:
- Only one test per condition is reported. No repeat scatter per point, so no error bars on the "truth". Your validation can't claim more precision than that.
- The SE minimum is picked from a coarse grid (step of 2.5 in s/p). The true optimum could be anywhere between neighbouring grid points.
- At p = 8 the simulation misses badly at some points (s/p 5: 65.1 vs 44.8; s/p 15: 50.8 vs 74.0) even though the optimum location agrees. "Good agreement" mostly means the minimum is in the same place.
- The model simulation reuses the 2010 setup but with the 2013 rock values, and erosion deletes mass, which also deletes energy.
- Conditioning cuts make the LCM surface pre-damaged. A fresh numerical block is not the same thing.
- The 2013 Table 3 says max principal stress difference/2 = S_C/2; the 2010 Table 2 says S_T/2. One of them is a typo.

### What it means for this project

- **This is the validation target. Do not use any of it for calibration.** Calibration uses only Table 1 (UCS 209, BTS 9.2, E 54.5, ν 0.15, SG 2.65).
- Validation points to put in `data/lcm.csv`: optimum s/p 10 (p 4), 10 (p 6), 7.5 (p 8); SE_M 41.7, 37.6, 35.0 MJ/m³; the full SE_M vs s/p curves from Table 4. Use **SE_M, not SE_C**.
- Copy their SE definition: SE = mean rolling force x length / removed volume. In your 2D model, "volume" becomes removed area x out-of-plane thickness. Keep the units honest.
- Copy the idea of measuring actual removed material (your intact-bond graph in `fragments.py`) instead of assuming s x p. If you used s x p you'd reproduce their SE_C mistake.
- Their density 2.65 converts mass to volume, same as you'll need if you count particle mass.
- Use V_M/V_C as a second validation quantity: ratio near 1 at optimum, below 0.5 above s/p 15. Cheap to compute and a good ridge check.
- Use CC = MRF/MNF as a sanity check: from Table 4 at p = 4, s/p 10, CC = 5.8/122 ≈ 4.8 %. A wildly different CC in your 2D model means the force processing is off.
- Avoid comparing raw force magnitudes too strictly. Your pseudo-2D model has no real disc curvature and no rolling, so forces per unit thickness won't match a 17 in disc. Compare trends and the optimum first.
- Mind the averaging trap: if your force trace drops to zero when bonds break, decide in advance (and write it down) whether you average all samples or non-zero only. Cho 2013 shows that choice shifts MRF by 20–30 %.
- Your fresh two-cut model will likely give higher SE than conditioned LCM. Say so up front in the threats-to-validity section.

### Key terms

- **LCM**: linear cutting machine, full-scale disc dragged in straight lines.
- **CCS disc**: constant cross-section ring, flat-ish tip that keeps its width as it wears.
- **MNF / MRF / PNF / PRF**: mean normal, mean rolling, peak normal, peak rolling force.
- **SE_C / SE_M**: SE from calculated (s x p x l) vs measured (photogrammetry) volume.
- **V_M/V_C**: measured over calculated volume. >1 undercutting, <1 ridges.
- **Undercutting**: failure surface deeper than the simple slab assumption (Snowdon et al. definition, p. 45).
- **Photogrammetry**: 3D shape from overlapping photos.
- **Erosion**: FEM trick that deletes failed elements.
- **Drucker–Prager / Stassi hardening**: pressure-dependent yield criterion; Stassi makes it weaker in tension.
- **Cutting coefficient (CC)**: MRF/MNF.
- **Conditioning cuts**: cuts made before data logging so the surface is realistically damaged.

### Likely viva questions

1. *Why use SE_M and not SE_C for validation?* SE_C assumes all rock between grooves is removed, so it keeps falling with spacing and has no minimum. SE_M uses measured volume and shows the real optimum (Cho 2013, Section 3.2, Fig. 11).
2. *Why did you not tune your contact parameters to match the LCM SE?* That would make validation circular. Calibration used only UCS, BTS and E from Table 1. LCM data were held back as an independent check.
3. *The simulation in Cho 2013 matched optimum s/p but not every SE value. What counts as success for you?* Primary: optimum s/p within my pre-set tolerance of 7.5–10. Secondary: SE at the optimum and the curve shape. Absolute forces are not expected to match in pseudo-2D.

---

## 2. Cho et al. (2010) — AUTODYN-3D, eight Korean rocks

### Background and aim

Plain English: LCM tests are costly, empirical models (CSM, NTNU, QTBM) can be wrong for odd rocks, and earlier 2D simulations only capture pushing down, not rolling. They also needed high confining pressure (10–50 MPa) to get chipping, which is unrealistic. This paper builds a 3D dynamic model that rolls a disc across a block, makes a second cut beside the first, and finds the optimum spacing for eight rocks. Then compares to LCM.

Formal: 3D FEM with dynamic fracture and erosion; sequential two-cut procedure; size and speed sensitivity first; compare optimum s/p and SE with LCM data of Chang et al. (2006) (Sections 1–3, pp. 230–241).

### Set-up and method

- **Code**: AUTODYN-3D, Lagrange FEM, explicit dynamics (p. 231).
- **Cutter**: material steel-4340 (Johnson–Cook), no yield/failure defined because wear isn't studied (p. 231). Real cutter CCS 432 mm, 80 mm thick; modelled as V-shaped, edge angle 121° so contact width is 14 mm at p = 4 mm (p. 231, Fig. 1). 40 mm radius cylinder as bearing.
- **Rocks, Table 1 (p. 232)**: Hwangdeung granite UCS 183, BTS 9.8, ratio 18.7, E 42.3 GPa, ν 0.18, K_IC 0.99 MPa√m. Macheon granite 108 / 10.4 / 10.4 / 71.0 / 0.17 / 1.33. Hudong granite 91 / 12.3 / 7.4 / 47.3 / 0.26 / 1.13. Sungnam gneiss 92 / 15.2 / 6.0 / 75.3 / 0.15 / 1.50. Paldang gneiss 124 / 13.8 / 9.0 / 44.4 / 0.21 / 1.10. Yeongwol limestone 64 / 8.9 / 7.2 / 77.3 / 0.28 / 1.16. Busan granite 36 / 4.7 / 7.7 / 14.6 / 0.18 / 0.37. Busan tuff 115 / 25.2 / 4.6 / 43.9 / 0.18 / 1.47. K_IC by CCNBD method.
- **Material model, Table 2 (p. 233)**: same family as Cho 2013 Table 3 (linear EOS; Drucker–Prager with Stassi; yield at 90 % of S_T and S_C; tensile failure stress S_T; tensile failure strain S_T/E; crack softening; G_f = K_I²/E; only mode I used, since chipping is tensile, p. 232). Note this table lists max principal stress difference/2 as S_T/2.
- **Model**: cubic elements 3 mm. All rock faces fixed except top; infinite transmitting boundary on five faces to stop reflected stress waves (p. 234). Cutter fixed vertically at depth p, moves in x, rotates.
- **Speed**: tested 0–8 m/s; SE weakly dependent, compute time falls with speed. Chose 2 m/s linear, 9.3 rad/s angular (Section 3.1, p. 237, Fig. 8).
- **Size study, Table 3 (p. 236)**: SE converges when l_x and l_z reach 100 mm; l_y has little effect. Minimum single-cut block 100 x 30 x 100 mm, but l_y = 60 mm used to see vertical cracks. For two cuts: 100 x 60 x 200 mm (p. 241).
- **Two-cut procedure** (Fig. 10, p. 241): first cut, damage stored, cutter shifted by s, second cut. Sequential, not simultaneous, because real cutters on a head pass at different times.
- **p fixed at 4 mm**; s = 28, 40, 48, 60, 72, 80 mm (s/p 7, 10, 12, 15, 18, 20) (Table 4).
- **SE**: SE = MRF x l_x / (w_r/ρ_r), w_r debris mass from erosion (Eq. 1, p. 234).
- **Force processing**: numerical rolling force is spiky (zero between erosion events). LCM forces were converted to peak-only with PeakFit so both are comparable; MRF = average of non-zero data (p. 237, Fig. 7).
- **LCM side**: SE used calculated debris volume V_D = s x p x l_x (Eq. 2, p. 242).
- **Optimum**: lowest point of a second-order regression of SE vs s/p (p. 242, Fig. 15).

### Results

**Table 3 (p. 236), size effect (Hwangdeung, p = 4):** e.g. l_x 50 mm: MRF 12.5, w_r 49.5 g, SE 34.2; l_x 100: 12.5, 75.6, 44.9; l_x 200: 12.3, 147.8, 45.0; l_x 500: 12.4, 373.7, 44.8. l_z 50 mm: SE 52.6, l_z 100–500: 44.3–44.9. So about 45 MJ/m³ once big enough.

**Table 4 (p. 239), Hwangdeung granite, p = 4:**

| s (mm) | s/p | MRF LCM | MRF num | SE LCM | SE num |
|---|---|---|---|---|---|
| 28 | 7 | 5.8 | 7.3 | 56.6 | 56.2 |
| 40 | 10 | 7.5 | 8.8 | 51.5 | 46.9 |
| 48 | 12 | 9.6 | 10.7 | 54.7 | 46.2 |
| 60 | 15 | 12.3 | 12.2 | 57.0 | 55.7 |
| 72 | 18 | – | 13.9 | – | 64.4 |
| 80 | 20 | – | 14.7 | – | 69.3 |

(Table 4 also gives the other seven rocks.)

**Table 5 (p. 241), optimum s/p (LCM / num) and SE (LCM / num):** Hwangdeung 11 / 11, 52.8 / 48.6. Macheon 13 / 13, 39.7 / 36.2. Hudong 12 / 10, 48.6 / 40.7. Sungnam gneiss 13 / 10, 48.4 / 63.8. Paldang gneiss 14 / 10, 29.0 / 36.6. Yeongwol limestone 15 / 14, 30.7 / 29.9. Busan granite 16 / 10, 15.6 / 24.7. Busan tuff 17 / 15, 26.3 / 65.5.

Other findings:
- Hwangdeung: debris mass rises fast from s/p 7 to 12, dips slightly above 15; MRF rises steadily; elements between grooves removed for s/p 7–12, ridges at 15+ (pp. 241–242, Figs. 12–14).
- Optimum range 10–18 across rocks; difference under 20 % for Hwangdeung, Macheon, Hudong, Yeongwol (p. 242).
- Anisotropic gneisses and jointed/weathered Busan rocks disagree more. Busan tuff simulated SE at least twice LCM, maybe due to low S_C/S_T (p. 242).
- Plastic zone and tensile stress don't reach the 60 mm base (Fig. 17), so the boundary choice works (p. 242).

### How they interpreted it

- For homogeneous isotropic rocks the 3D dynamic model gives realistic chipping and reliable SE; it "could possibly be substituted for LCM tests" (abstract, conclusions p. 243).
- Mismatch in gneiss and jointed rocks is because the model is homogeneous and isotropic, with no weakness planes, and a flat top surface instead of a pre-conditioned one (Section 4.4, p. 243).
- LCM SE stayed flat above the optimum because LCM used s x p x l volume, while the sim's SE rose. They call for better volume measurement in LCM (p. 242). That's exactly what Cho 2013 then did.
- Infinite-stiffness boundary on the cutter stops "explosive" brittle failure from frame energy release, so simulated chips are too regular (p. 243).

### Limitations

Theirs: homogeneous isotropic rock; flat surface; rigid cutter mounting; V-shaped cutter; spiky forces; only 4–5 LCM points per rock making the LCM optimum unclear (Section 4.3, p. 243).

Ones I spot:
- **Hwangdeung numbers here are a different sample from Cho 2013**: UCS 183 vs 209, BTS 9.8 vs 9.2, E 42.3 vs 54.5 GPa, ν 0.18 vs 0.15. And the LCM data come from Chang et al. (2006), not from Cho 2013. Do not mix them.
- **Internal inconsistency**: text says Hwangdeung optimum s/p is 12 (p. 242, from Figs. 14–15) but Table 5 says 11. Quote Table 5 and mention the mismatch if you use it.
- LCM SE at p = 4 s/p 10 is 51.5 MJ/m³ with MRF 7.5 kN here, vs 41.7 and 5.8 kN in Cho 2013. Same rock name, different test series.
- Peak-only processing of LCM forces changes the "truth" to fit the model. That's a fair comparison trick but makes MRF not comparable to plain-mean MRFs elsewhere.
- Optimum from a quadratic fit through 4–6 points is sensitive to which points are included.
- Erosion removes mass and energy; the debris is just "deleted elements", not real free chips.
- Load cell quoted as up to 1000 kN (p. 234) vs LCM designed for 500 kN in Cho 2013 (p. 38). Different statements; not necessarily a contradiction (sensor range vs rig rating), but don't quote one as the other.

### What it means for this project

- **Copy the two-stage sequential cut.** Your `cut2d.py` (cutter 1, checkpoint, cutter 2 at s) is the same idea. Cite Cho 2010 Fig. 10 and the reasoning on p. 241 that real cutters cut sequentially.
- **Copy the sensitivity checks before the main runs**: cutter speed (Fig. 8) and block size (Table 3, Fig. 9). Do a small version: SE vs speed and SE vs domain width/depth until SE settles within a few %. It's cheap and examiners love it.
- **Copy the boundary idea**: prevent stress-wave bounce. In YADE you can't do transmitting boundaries directly, so use damping or a big enough domain and show cracks don't reach the edges (like their Fig. 17).
- **Copy "average of non-zero forces" only if you justify it.** Better: report both mean-all and mean-non-zero in your appendix.
- **Avoid** using the 2010 Hwangdeung properties (183 MPa etc.) for calibration. Your targets are Cho 2013 Table 1 (209, 9.2, 54.5).
- K_IC = 0.99 MPa√m is only in the 2010 table for the 183 MPa sample. If you need a fracture toughness, say clearly it's from a different sample, or don't use it.
- Their homogeneous/isotropic finding is good news for you: Hwangdeung granite is the rock where continuum and lab agree best.
- Your optimum-finding: they used quadratic regression. Your GP surrogate is a smarter version of the same thing, with an uncertainty band. Good line for the viva.

### Key terms

- **AUTODYN-3D**: commercial explicit dynamics code (FEM/Lagrange, also SPH).
- **Lagrange mesh**: mesh moves with the material.
- **Transmitting boundary**: boundary that absorbs outgoing waves so they don't reflect.
- **Johnson–Cook**: metal strength model (used for the steel cutter).
- **CCNBD**: cracked chevron notched Brazilian disc, a fracture toughness test.
- **Mode I fracture toughness K_IC**: resistance to tensile (opening) crack growth.
- **Fracture energy G_f**: energy per area to make a crack; here K_I²/E.
- **PeakFit**: software used to pick peaks from the LCM force trace.
- **Anisotropy / schistosity**: rock that is weaker in some directions (layered).

### Likely viva questions

1. *Why simulate the two cuts one after the other and not together?* Real cutters on a TBM head pass at different times, so the second cut meets rock already damaged by the first (Cho 2010, p. 241).
2. *How did you know your domain was big enough?* I did a size sensitivity like Cho 2010 Table 3: increased width/depth until SE stopped changing and checked cracks didn't reach the boundaries.
3. *Cho 2010 got different LCM numbers for Hwangdeung granite than Cho 2013. Which did you use and why?* Cho 2013, because its UCS/BTS/E match my calibration targets and its SE uses measured volume. The 2010 data are a different sample (UCS 183 MPa) and used calculated volume.

---

## 3. Jeong, Jeon, Cho (2013) — SPH simulation of Hwangdeung granite

The text is mostly Korean. I've translated the key bits; check wording with the English abstract and tables.

### Background and aim

Plain English: FEM with erosion deletes elements when they break. Deleting stuff throws away mass and energy, and picking the deletion rule is fiddly. SPH (smoothed particle hydrodynamics) represents the rock as particles with no mesh, so big deformation and separation are handled without deleting anything. The paper tests whether SPH can reproduce the LCM forces and optimum spacing for Hwangdeung granite. It also says bonded-particle models (PFC3D, Lee and Choi 2013) need repeated trial runs to find micro-parameters, while SPH takes lab properties directly (Section 2.1, pp. 346–347).

Formal: AUTODYN3D, disc cutters as Lagrange parts and the rock as SPH; two cutters cutting sequentially; compare mean/peak forces and SE with LCM (Section 1–2).

### Set-up and method

- **Rock, Table 3 (p. 349)**: Hwangdeung granite, SG 2.65, UCS 209.0 MPa, BTS 9.2 MPa, E 54.5 GPa, ν 0.15. Same as Cho 2013 Table 1.
- **Rock model**: SPH particles 3 mm; block 150 x 300 x 60 mm, about 24,000 particles (p. 349). Sides and bottom fixed. No transmitting boundary, because SPH in AUTODYN can't use it (pp. 349–350).
- **Material, Table 2 (p. 348)**: linear EOS; Drucker–Prager with Stassi; yield at 90 % of UCS and BTS; principal stress/strain failure; tensile failure at BTS; shear failure at half compressive stress; crack softening; associative flow; no stochastic failure (symbols lost in the extraction).
- **Cutter**: modelled from real drawings, closer to CCS than the 2010 V shape. Contact width matches the real cutter for p ≥ 6 mm, differs for p ≤ 4 mm (p. 347, Fig. 2). Material steel 4340, Johnson–Cook (Table 1, p. 348: density 7.83 g/cm³, K 159.0 GPa, G listed as 818.0 GPa, A 792 MPa, B 510 MPa, C 0.014, n 0.26, m 1.03). About 20,000 elements for two cutters.
- **Motion**: centre moves at 2 m/s, outer part forced to rotate at 9.1 rad/s (p. 350). Friction coefficient 0.3, assumed not measured (p. 350, p. 352).
- **Forces**: gauges at the bearing; resultant of three contact forces. Mean = average of non-zero values; peak = max (p. 352).
- **Cases**: p = 6 and 8 mm, five spacings each, s/p 5–20 (p. 351). English abstract says 10 cutting conditions; Korean abstract says 25. Table 4 has 10.
- **SE**: Eq. 2, SE = F_r x l / V; volume from mass of particles that reached the failure criterion (p. 354).
- **LCM comparison data**: from Cho (2010) thesis; the numbers match Cho 2013 Table 4.

### Results

**Table 4 (p. 353), forces (kN).** Numerical mean / peak vs LCM mean / peak; relative error on means.

| p | s | Fn num mean | Fn num peak | Fn LCM mean | Fn LCM peak | err % | Fr num mean | Fr num peak | Fr LCM mean | Fr LCM peak | err % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 6 | 45 | 153.3 | 489.0 | 159.1 | 293.6 | 3.6 | 8.3 | 14.1 | 10.7 | 26.6 | 22.3 |
| 6 | 60 | 160.1 | 451.5 | 184.2 | 346.0 | 13.1 | 9.1 | 13.6 | 10.1 | 27.2 | 10.3 |
| 6 | 75 | 169.3 | 496.6 | – | – | – | 9.3 | 18.3 | – | – | – |
| 6 | 90 | 173.9 | 388.0 | 172.9 | 337.3 | 0.6 | 9.9 | 17.1 | 10.6 | 29.9 | 5.9 |
| 6 | 120 | 182.4 | 375.3 | 196.7 | 362.1 | 7.3 | 10.3 | 16.7 | 12.9 | 24.4 | 20.2 |
| 8 | 40 | 166.7 | 437.8 | 167.2 | 359.8 | 0.3 | 14.3 | 21.9 | 13.2 | 33.2 | 8.2 |
| 8 | 60 | 190.5 | 659.9 | 212.5 | 507.7 | 10.3 | 16.2 | 23.7 | 17.2 | 47.5 | 5.4 |
| 8 | 80 | 189.8 | 548.3 | 219.30 | 424.4 | 13.5 | 17.6 | 26.6 | 17.3 | 36.6 | 1.8 |
| 8 | 120 | 194.2 | 635.0 | 234.6 | 507.7 | 17.2 | 18.4 | 22.9 | 17.6 | 47.5 | 4.3 |
| 8 | 160 | 199.3 | 603.9 | 228.7 | 424.4 | 12.9 | 18.6 | 27.5 | 17.2 | 32.9 | 8.2 |

Average error about 10 %, rolling worse than normal, max 22.3 % (p. 352). Simulated means generally a bit lower than LCM.

**Table 5 (p. 354), SE (MJ/m³), LCM vs numerical, relative error:**

| p | s | LCM | num | err % |
|---|---|---|---|---|
| 6 | 45 | 45.3 | 39.23 | 13.40 |
| 6 | 60 | 37.6 | 33.69 | 10.40 |
| 6 | 75 | – | 53.58 | – |
| 6 | 90 | 53.1 | 58.40 | 9.98 |
| 6 | 120 | 55.3 | 61.22 | 10.71 |
| 8 | 40 | 44.8 | 63.68 | 42.14 |
| 8 | 60 | 35.0 | 55.31 | 58.03 |
| 8 | 80 | 47.9 | 73.22 | 52.86 |
| 8 | 120 | 74.0 | 79.58 | 7.54 |
| 8 | 160 | 70.8 | 80.05 | 13.07 |

- Optimum spacing 60 mm for both p: s/p 10 at p = 6, 7.5 at p = 8. Same as LCM (p. 354, conclusion 3).
- Uncut zones (ridges) appear as spacing grows: at p = 6 rock fully removed at s = 45 and 60, ridges beyond; at p = 8 ridges from about 60 mm onward (p. 354, Fig. 5).
- Tensile crack reach without chipping: 20 mm down, 30 mm sideways; LCM reports 20–30 mm down (p. 352).
- SPH took about 2x the run time of the Lagrange approach (conclusion 1, p. 355).

### How they interpreted it

- SPH works for disc cutting without an erosion rule; optimum spacing matches LCM (p. 354).
- Rolling force error mostly from the assumed friction 0.3 (p. 352).
- Crack reach probably depends on particle size (3 mm chosen for run time). Suggests coupling SPH near the cutter with Lagrange elsewhere to save time and allow non-reflecting boundaries (p. 352).

### Limitations

Theirs: assumed friction; particle-size dependence; long run time; no transmitting boundary; contact width wrong at p ≤ 4 mm.

Ones I spot:
- **SE at p = 8 is off by 42–58 % at and below the optimum**, though the location of the minimum matches. The paper's headline "about 10 %" is for forces, not SE.
- Peak forces in the model are much higher than LCM peaks (e.g. 659.9 vs 507.7 kN), means are close. Spiky contact.
- Steel shear modulus 818.0 GPa (Table 1) is not physical for steel. Likely a typo in the paper. Doesn't affect rock results much but worth not copying.
- Only one rock, one seed, no repeat runs, no mesh/particle convergence study.
- Abstract says 10 vs 25 conditions. Inconsistent.
- Fixed walls with no wave absorption on a fairly small block. Reflections could affect fracture.

### What it means for this project

- **Closest relative to your DEM**: particle method, same rock, same LCM data, same two-cutter sequential set-up. Cite it as the nearest prior particle-based study.
- **Its argument against bonded particles** (micro-parameters need trial-and-error calibration) is exactly what your calibration sweep answers. Turn it around in the viva: you calibrate systematically on UCS/BTS/E and document it, then validate blind.
- **Main lesson: optimum location is easier to get right than SE magnitude.** Set your pass criteria accordingly: tight on optimum s/p, looser on SE values. This paper is evidence that a model can nail the optimum but be 40–58 % off on SE.
- **Friction** between cutter and rock: they assumed 0.3 and blame it for force error. In YADE you set this too. Don't tune it against LCM. Pick from a non-LCM source or justify, then do a small sensitivity.
- **Particle size**: their crack reach depends on 3 mm particles. Your result will depend on particle radius too. Plan a resolution check (two radii) on at least one case.
- Validation points it confirms: Cho 2013's p = 6 and 8 LCM numbers (same values in Table 4/5 here).

### Key terms

- **SPH**: meshless method; each particle carries properties smoothed over neighbours by a kernel.
- **Lagrange solver**: mesh-based solver, here used for the cutter.
- **Erosion**: deleting failed elements (not needed in SPH).
- **Friction coefficient**: ratio of tangential to normal contact force at sliding.
- **Lagrange–SPH coupling**: SPH where things break, cheap mesh elsewhere.
- **Bonded particle model (PFC3D)**: rock as bonded grains, needs micro-parameter calibration (like your JCFpm in YADE).

### Likely viva questions

1. *SPH matched forces within ~10 %. Why should I trust a 2D DEM?* I don't claim force magnitudes. I claim the optimum s/p and SE trend. Jeong et al. show even a full 3D model can miss SE by up to 58 % at p = 8, so the optimum is the robust quantity.
2. *They said bonded-particle micro-parameters need trial and error. How did you handle that?* Systematic sweep against UCS, BTS and E only, with a report showing fit to targets, done before any cutting run.
3. *How did you pick cutter–rock friction?* Not from LCM data. Fixed in advance with a justification, plus a sensitivity check showing how much the optimum moves.

---

## 4. Jeong, Choi, Lee (2023) — Korean LCM database vs brittleness

### Background and aim

Plain English: "brittleness" is how readily a rock breaks without bending first. People define it from UCS and BTS in several ways. This paper gathers past Korean LCM tests and Cerchar abrasivity tests, then checks which brittleness index best predicts cutter forces, optimum SE, optimum s/p and abrasivity.

Formal: regression of MNF, SE_opt, (s/p)_opt and CAI against B1–B4, UCS, BTS, p, s for 15 LCM rocks and 30 CAI rocks (Sections 1–2, pp. 1–5).

### Set-up and method

- **Brittleness indices, Table 1 (p. 2)**: B1 = σc/σt; B2 = (σc − σt)/(σc + σt); B3 = (σc + σt)/2; B4 = (σc x σt)/2; B5 = sqrt((σc x σt)/2). They dropped B5 saying it "shares the same mathematical expression" as B4 (p. 3). It's actually the square root of B4, so it's monotonic with B4. Fine for ranking, but the wording is loose.
- **LCM**: Korean rig, 200 t capacity, three-direction servo loading (p. 3, Fig. 1). All tests with 17 in (432 mm) CCS disc, 14 mm tip width (p. 4). Data from refs [4, 30, 31] (Jeong et al. 2016; Jeong et al. 2011; Cho et al. 2010).
- **Database, Table 2 (p. 4)**: 15 rocks (8 igneous, 5 metamorphic, 2 sedimentary), UCS 36.5–241.0 MPa, BTS 4.7–25.2 MPa. **Granite #1: UCS 209.0, BTS 9.2, B1 22.71, B2 0.915, B3 109.1, B4 961.4** (same strengths as Hwangdeung in Cho 2013, but not named as such).
- **Results at optimum, Table 3 (p. 4)**: e.g. Granite #1, p 4: S_opt 40 mm, MNF 122.0, MRF 5.8, SE_opt 4.17 kWh/m³, BI 30.50 kN/mm; p 6: 60, 184.2, 10.1, 3.76, 30.70; p 8: 60, 212.5, 17.2, 3.50, 26.56.
- **Boreability index** BI = MNF / p (kN/mm), also called FPI (p. 4, p. 7).
- **CAI**: West-type Cerchar device, 90° pin, 10 mm diameter, HRC 55, saw-cut surface, ASTM D7625-10 (p. 5). 30 rocks, UCS 34.9–235.3, BTS 1.6–18.2 (Table 4).
- **Instantaneous cutting rate**: ICR = k P / SE, k typically 0.7–0.8 (Eq. 1, p. 2).

### Results

- MNF vs UCS R² 0.43; vs BTS 0.003 (Fig. 3). MRF vs UCS 0.15; vs BTS 0.01 (Fig. 4) (pp. 6–7).
- MNF vs BI R² 0.52; MRF vs BI 0.05 (Fig. 5, p. 7).
- CC (MRF/MNF) averages 8 %; CC vs BTS R² 0.01 (Fig. 6, pp. 7–8).
- MNF vs B1, B2, B3, B4: R² 0.50, 0.37, 0.41, 0.18 (Fig. 7, p. 8).
- MNF models, Table 5 (p. 8): best is MNF = p^0.55 x S^0.23 x UCS^0.77 x BTS^−0.46, R² 0.70; B1 model R² 0.66; B2 0.63 (with coefficient 61.25); B3 0.65; B4 0.55.
- SE_opt vs B1, B2, B3, B4: R² 0.1, 0.1, 0.39, 0.37 (Fig. 8, p. 10). SE_opt vs UCS R² 0.38 (Fig. 9).
- SE models, Table 6 (p. 11): e.g. SE = 1.07 x p^0.15 x S^−0.37 x UCS^0.456 (R² 0.43); SE = 0.75 x p^0.16 x S^−0.35 x UCS^0.37 x BTS^0.27 (R² 0.47); B4 version R² 0.47; B3 version R² 0.44. No useful model for B1 or B2.
- Optimum s/p ranges 7.5 to 18 in the database (Section 3.3, p. 11). vs B1, B2, B3, B4: R² 0.19, 0.16, 0.34, 0.25 (Fig. 10).
- CAI: weak link to brittleness; strong link to equivalent quartz content (EQC). CAI models R² 0.59–0.61 (Table 7, p. 13).

### How they interpreted it

- B1 is best for normal force; B3/B4 and UCS best for SE; tensile strength matters because chipping is driven by tensile cracks (p. 8).
- SE regressions are weak because SE vs s/p is a curve with a minimum, which a product of power laws can't capture; database too small (p. 11).
- Optimum s/p roughly bounded by brittleness bands, useful for early design (p. 11).
- Abrasivity depends on mineral content, not strength (pp. 11–12).

### Limitations

Theirs: small, Korea-only database; SE models low R²; only isotropic rocks for CAI; mixed penetrations and spacings in the force plots.

Ones I spot:
- **Suspected unit error in Table 3.** Granite #1 SE_opt = 4.17, 3.76, 3.50 "kWh/m³". Cho 2013 gives 41.7, 37.6, 35.0 MJ/m³ for the same tests. 41.7 MJ/m³ / 3.6 = 11.6 kWh/m³, not 4.17. The 2023 values look like MJ/m³ divided by 10. So every SE regression in this paper may be in the wrong unit. **Don't use the 2023 SE numbers; use Cho 2013.**
- **Stated s/p range doesn't cover Table 3.** Granite #6 at p 3, S_opt 75 gives s/p = 25, outside "7.5 to 18".
- Section 3.3 text says "the specific energy tended to decrease as the index decreased" in a paragraph about s/p (p. 11), which reads like a typo for s/p. Conclusion says s/p has *negative* relationships with brittleness and UCS (p. 14). Check the figures yourself.
- Several Table 5 models show no leading coefficient in the extraction (models 1, 3, 4, 5). Check the PDF before using them.
- Granite #1 MRF at p 6 is 10.1 with S 60 (s/p 10), matching Cho 2013. Good. But mixing optimum points across p into one regression treats repeated rocks as independent.
- Some CAI rows look duplicated (e.g. Granite #10 and Limestone both 34.9 / 1.6 / 61.7 / 2.599; Granite #8 and Amphibole identical). Not your problem but a data-quality flag.

### What it means for this project

- **Copy**: B1 for Hwangdeung is 22.7 (Cho 2013 Table 1 also gives 22.7). That's a high UCS/BTS ratio, so expect a brittle, tensile-chip dominated failure. Your JCFpm calibration has to hit **both** UCS and BTS, because the ratio drives cutting behaviour. If your calibrated ratio drifts (DEM often struggles to get UCS/BTS above ~10 without tricks), say it and test the effect.
- **Copy** CC as a sanity check: ~8 % average across rocks; Hwangdeung at optimum: 5.8/122 ≈ 4.8 %, 10.1/184.2 ≈ 5.5 %, 17.2/212.5 ≈ 8.1 % (computed from Table 3).
- **Context for the low-fidelity prior**: the SE models in Table 6 (shape p^+ S^−) are a different kind of empirical prior from CSM. Could be a third prior to compare in `fit_surrogate.py`, **but** the suspected unit error and low R² (0.43–0.47) make it a weak choice. If you use it, only use the shape, not the magnitude.
- **Use** the database range (optimum s/p 7.5 to 18, mostly) as a broad plausibility band. If your model says optimum s/p = 3 or 30, something's wrong.
- **Avoid** using it as a source of Hwangdeung SE values.
- ICR = kP/SE (k 0.7–0.8) is a nice one-liner for the "why SE matters" bit of the intro.

### Key terms

- **Brittleness index (B1–B5)**: numbers from UCS and BTS describing how brittle a rock is.
- **Boreability index (BI) / FPI**: normal force per mm penetration.
- **Cerchar abrasivity index (CAI)**: wear on a steel pin scratched 10 mm across rock, in 0.1 mm units of pin flat.
- **EQC**: equivalent quartz content, abrasive minerals weighted by hardness.
- **Instantaneous cutting rate (ICR)**: volume excavated per hour.
- **R²**: share of variance explained by a regression; 1 is perfect, 0 is nothing.
- **Prediction band (95 %)**: range where a new data point should fall 95 % of the time.

### Likely viva questions

1. *Why does UCS/BTS matter for your model?* High UCS/BTS (22.7 for Hwangdeung) means tensile cracking dominates chipping, which sets the optimum spacing. B1 was the best brittleness predictor of normal force in Jeong et al. 2023 (R² 0.50).
2. *Could you use Jeong 2023's SE equations as your GP prior?* Possibly as a shape, but R² is only 0.43–0.47, and their Hwangdeung SE values look like a unit slip (4.17 kWh/m³ vs 41.7 MJ/m³ in Cho 2013), so I used CSM.
3. *How general is an optimum s/p of 10?* Not very. Across Korean rocks it ranges about 7.5–18 (Jeong 2023) and 10–18 (Cho 2010). It depends on rock and p. My result applies to Hwangdeung granite.

---

## 5. Cross-paper checklist for the project

**Calibration targets (rock tests only).** Cho 2013 Table 1: UCS 209 MPa, BTS 9.2 MPa, E 54.5 GPa, ν 0.15, SG 2.65 (same in Jeong, Jeon, Cho 2013 Table 3 and Jeong 2023 Table 2 Granite #1). Do **not** use the Cho 2010 Hwangdeung values (183 / 9.8 / 42.3 / 0.18); different sample.

**Validation targets (never for tuning).** Cho 2013 Tables 4, 5, 7: optimum s/p 10 / 10 / 7.5 at p 4 / 6 / 8 mm; SE_M at optimum 41.7 / 37.6 / 35.0 MJ/m³; full SE_M curves; V_M/V_C ratios.

**Datasets not to mix:**
- Cho 2010 LCM (Chang et al. 2006 series, calculated volume, peak-processed MRF) ≠ Cho 2013 LCM.
- Jeong 2023 SE values: suspected unit error.

**Methods to copy:**
- Sequential two-cut set-up (Cho 2010 Fig. 10; Jeong 2013).
- Size and speed sensitivity before main runs (Cho 2010 Table 3, Fig. 8).
- Measured, not calculated, removed volume (Cho 2013 Section 3.2).
- SE = mean rolling force x length / removed volume (all papers).
- V_M/V_C and CC as extra checks.

**Known traps (from the papers):**
- Averaging spiky forces (non-zero only vs all) shifts MRF 20–30 % (Cho 2013 p. 51; Cho 2010 p. 237).
- Optimum location agrees more easily than SE magnitude (Jeong 2013 Table 5: up to 58 % SE error at p 8).
- Flat fresh surface vs conditioned LCM surface (Cho 2010 Section 4.4).
- Assumed friction affects rolling force (Jeong 2013 p. 352).
- Resolution: particle/element size affects crack reach (Jeong 2013 p. 352).
- Coarse s/p grid in LCM (steps of 2.5) limits how precisely "the" optimum is known. Your pass criterion should be framed against that grid, not as a single exact number.

**Things to verify in the PDFs before quoting:**
- Cho 2013 Table 4 rows at s/p 25 and 40, and which s/p were tested at each p.
- Cho 2013 Fig. 8 coefficients (garbled).
- Cho 2010 Hwangdeung optimum: 11 (Table 5) vs 12 (text).
- Jeong 2023 Table 3 SE unit and Table 5 coefficients.
- Jeong, Jeon, Cho 2013 number of cases (10 vs 25).
