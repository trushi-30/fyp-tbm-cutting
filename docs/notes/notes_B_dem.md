# Study notes B: DEM papers on disc cutting

Papers covered (text extractions in `docs/papers_txt/`):

1. Moon & Oh (2012), Rock Mech Rock Eng 45:837–849. PFC2D, two sequential indenters, optimum s/p.
2. Xu et al. (2022), Sustainability 14:12909. PFC2D vs PFC3D, flat-joint model, Colorado red granite LCM.
3. Liang et al. (2025), Appl. Sci. 15:38. PFC-style 3D DEM, cutter diameter / spacing / penetration sweep.
4. Labra, Rojek & Oñate (2017), Rock Mech Rock Eng 50:621–638. 3D coupled DEM/FEM of the LCM test.
5. Kalogeropoulos & Michalakopoulos (2021), MATEC Web Conf 342:02011. YADE drag-pick cutting, interaction range, DoE calibration.

Page numbers are the journal page numbers printed in the extraction. "Not in the text" means exactly that: the number isn't given, so don't quote one.

Project reminder: Hwangdeung granite targets (UCS 209 MPa, BTS 9.2 MPa, E 54.5 GPa) come from the project brief, not from these five papers. Calibrate on rock tests only. Cho (2013) LCM data is validation only.

---

## 0. Shared background (read this first)

**Plain English.** A TBM disc cutter is a steel ring rolled across the rock face under huge thrust. It crushes a small zone under the tip, cracks grow out sideways, and when cracks from two neighbouring cutters meet, a chip pops out. Too close together and you waste energy grinding rock into dust. Too far apart and the cracks never meet, so a ridge of rock is left standing. The sweet spot is described by s/p: spacing divided by penetration depth.

**Specific energy (SE)** is "energy spent per volume of rock removed". Lower is better. The optimum s/p is the one that minimises SE.

**Formal.** SE = W / V, with W = work done by the cutter forces and V = removed volume. Labra et al. (2017, Eq. 9–10, p. 625) give SE = Fr·L / V and, if you assume the full ridge between grooves is removed, V = p·L·s, so SE = Fr / (p·s). Xu et al. (2022, Eq. 7, p. 9) add the normal-force work: SE = (MRF·ly + MNF·p) / Vcut.

**DEM in one paragraph.** The rock is a pile of rigid round particles glued at contacts by "bonds" (springs with a breaking strength). Each timestep: compute contact forces from overlaps, apply Newton's second law, move particles. When a bond's force exceeds its strength it breaks, which is a micro-crack. Lots of broken bonds join up into macro-cracks and chips. The micro-parameters (bond stiffness, bond strength, friction) are not measurable directly, so you tune them until simulated UCS / BTS / E match the lab. That tuning is "calibration".

---

## 1. Moon & Oh (2012): A Study of Optimal Rock-Cutting Conditions for Hard Rock TBM Using DEM

### Background and aim
- Plain English: they wanted to know what rock properties set the best spacing for disc cutters, and whether a simple 2D DEM can reproduce the LCM test well enough to find it.
- Formal: run sequential multi-indentation simulations in PFC2D that mimic the LCM (constant penetration, no confining stress, sequential cuts), find the s/p at minimum SE, then derive a governing equation linking optimum s/p to rock properties and tip width, and check it against published LCM data (Sect. 1, p. 838–839; Abstract p. 837).
- Earlier numerical work used high confining stress or load-controlled indenters, which the authors say doesn't represent the LCM (p. 838–839). That's their gap.

### Set-up and method
- **Software:** PFC2D (Itasca, 1999) (p. 839).
- **Contact/bond model:** Potyondy & Cundall (2004) bonded particle model with linear stiffness model, contact-bond model, slip model. Rigid particles (Sect. 2, p. 839).
- **Rock calibrated:** Idaho basalt, not granite (p. 839).
- **Particles:** UCS sample 9,156 particles; BTS sample 3,574 particles. Mean radius 0.39 mm, range 0.3–0.49 mm, normal distribution. Packing by the expansion-elimination technique (Potyondy et al. 1996) (p. 839).
- **Calibration specimen sizes:** UCS 10.4 cm high × 5.2 cm wide; BTS disc 5.2 cm diameter (Fig. 2, p. 840).
- **Calibration procedure and targets:** same process as Moon et al. (2007), using UCS and BTS tests (Fig. 2, p. 839). Micro-properties (Table 1, p. 840): Tn 0.18 MN/m, Ts 0.32 MN/m, Kn 30 GN/m², ks/Kn 0.25, mean grain radius 0.39 mm. Result vs lab (Table 1): σc 28.4 MPa vs 35–63 MPa; σt 6.6 MPa vs 1.7–8.4 MPa; E 9.66 GPa vs 9 GPa; ν 0.21 vs 0.22; KIC 0.81 vs 0.88 MPa√m.
- **Fracture toughness check:** GIC = dUc/dAc with Uc = Ut − Us, Ac = Nc·D̃·L (Eq. 1–3, p. 840), converted to KIC via GIC = KIC²/E′ (Eq. 4).
- **Cutting specimen:** 23,513 particles, 20 cm wide × 7 cm tall (Fig. 3, Sect. 3, p. 840).
- **Boundary conditions:** fixed sides and bottom walls, no confining stress (p. 840).
- **Cutter modelling:** a 2D indenter whose velocity is derived from a rolling disc. Tangential velocity va = vt·θ / sin θ (Eq. 5) and its vertical part vay = va·sin δ (Eq. 6), so the indenter slows as penetration grows (p. 840–841). Tip width 8.4 mm, cutter diameter 12.7 cm (5-inch mini disc) (p. 841).
- **Speed:** translational velocity 0.254 m/s (p. 841).
- **Penetration:** 4 mm and 5 mm (Sect. 4, p. 843).
- **Sequence:** indenter 1 fully, then indenter 2 at spacing s (p. 842–843).
- **Damping:** not in the text.
- **Timestep / loading rate checks:** not in the text.
- **SE / volume measurement:** SE = total energy / chip area (2D, so area not volume). Units in Table 2 are Nm/m² (p. 845). Chip area was outlined on the plots (Fig. 11 "dot line implies chipping area", p. 845). How the chip area was computed (by hand or by algorithm) is not stated.

### Results (exact numbers)
Table 2 (p. 845):

| p (mm) | s (cm) | Total energy (Nm) | Chip area (m²) | SE (Nm/m²) | s/p |
|---|---|---|---|---|---|
| 4.0 | 3.0 | 1,704 | 9.17×10⁻⁵ | 1.86×10⁷ | 7.5 |
| 4.0 | 4.0 | 1,704 | 1.14×10⁻⁴ | 1.50×10⁷ | 10.0 |
| 4.0 | 5.0 | 1,988 | 1.19×10⁻⁴ | 1.66×10⁷ | 12.5 |
| 4.0 | 6.4 | 1,953 | minor isolated chipping | – | 15.9 |
| 5.0 | 4.0 | 1,736 | 7.35×10⁻⁵ | 2.36×10⁷ | 8.0 |
| 5.0 | 5.0 | 1,678 | 9.53×10⁻⁵ | 1.76×10⁷ | 10.0 |
| 5.0 | 5.5 | 1,905 | 9.72×10⁻⁵ | 1.96×10⁷ | 11.0 |
| 5.0 | 6.1 | 1,922 | minor isolated chipping | – | 12.1 |

- Optimum s/p "about 10" at p = 4 mm (s = 4 cm) (p. 843); "about 10–10.5" for both penetrations (Fig. 13, p. 844).
- Fracture sequence for indenter 1: elastic, then crush zone and median cracks up to peak load, then radial cracks after peak, then a small chip (Fig. 5–7, p. 841–842). Fig. 7 force axis goes up to 6.00×10⁵ N over 0.005 m displacement.
- Indenter 2: radial crack propagates toward the first damage zone and a big chip forms between indenters (Fig. 8–10, p. 843–844).
- Total energy rises with spacing up to an inflection, then flattens (Fig. 12, p. 843).
- Governing relation from simulations: (s/p)·GIC / (σc²·t/E) = c, fitted c = 1.17, R² = 78% (Eq. 10, Fig. 16, p. 845, 847). Parameter sets in Table 3 (p. 847).
- From 12 literature LCM rocks (Table 4, p. 848): s/p = 0.14·σc²·t / (E·GIC), R² = 68% (Eq. 12, Fig. 17). Simplified to s/p = c·B²·t, c = 0.14, B = H/KIC (Eq. 13, p. 846–847).
- Table 4 includes Korean rocks from Cho et al. (2010), e.g. Macheon granite σc 108 MPa, σt 10.4 MPa, optimum s/p 13, E 71.0 GPa; Hudong granite σc 91.0, σt 12.3, s/p 12, E 47.3 (p. 848). KIC for literature rocks was estimated from KIC = 0.1453·σt (Zhang 2002) (Eq. 11, p. 846). Tip width t* assumed 1 cm for these (Table 4 note).

### How they interpreted it
- Narrow spacing over-breaks (high SE); wide spacing leaves a groove with isolated cracks; the optimum sits near the inflection of total energy vs spacing (p. 843).
- Optimum s/p is roughly constant across penetration, matching LCM experience (p. 844).
- Optimum s/p is governed mainly by brittleness squared and tip width (Conclusions, p. 848).
- The larger simulated coefficient (1.17 vs 0.14) is blamed on the synthetic material's low σc/σt of 4.3 vs 5–10 for real rock (p. 846).

### Limitations
Theirs:
- Synthetic UCS too low (28.4 vs 35–63 MPa) and σc/σt only 4.3 (p. 839, 846).
- Anisotropy, defects and joints out of scope (p. 839).
- Calls for actual cutter shape and pre-conditioning in future work (p. 847).

Ones I spot:
- 2D indentation, not rolling. The "disc" is a vertical punch with a speed profile.
- Only 4 spacings per penetration and one run each. No seeds, so no error bars. The "optimum" is one point.
- SE is per unit area (Nm/m²), but Fig. 13's axis says N·m/m³ and the caption says "total energy" (p. 844). Units/labels are inconsistent.
- Table 2 says 6.4 cm, the text says 6.35 cm (p. 843, 845).
- Calibrated on basalt with ~9 GPa E; far softer than Hwangdeung granite.
- Equation 12 has R² = 68% and uses estimated E* and KIC from a correlation for most rocks. It's a trend, not a precise predictor.
- Peak force in Fig. 7 (~6×10⁵ N scale) is for a 2D model per unit depth; don't compare it directly with LCM kN values.
- Damping and loading rate not reported, so the run can't be fully reproduced.

### What it means for this project
- **Copy:** the two-stage protocol (indenter 1 to full depth, then indenter 2 at s on the damaged sample). This is exactly what `cut2d.py` does with a checkpoint. Good to cite as precedent.
- **Copy:** no confining stress, fixed sides and bottom. Domain about 20 cm × 7 cm at ~23.5k particles is a sensible starting size for a 2D slice.
- **Copy:** sweep s at more than one p and plot SE vs s/p, look for the minimum near where total energy stops rising (Fig. 12 logic).
- **Copy:** report SE with explicit units. In 2D it's J/m² per unit thickness unless you multiply by a slice thickness. Decide and say so.
- **Pitfall:** σc/σt ratio. Hwangdeung's target is 209/9.2 ≈ 22.7. Moon's contact-bond model only got 4.3. Plain bonded spheres struggle here (see Kalogeropoulos below). JCFpm with an interaction range above 1 is your tool for this.
- **Pitfall:** don't fit anything to the LCM data. Moon's Eq. 13 can be a cross-check, not a calibration target.
- **Use:** Eq. 10 / 13 is a candidate low-fidelity prior or sanity check alongside CSM. You'd need KIC or GIC for Hwangdeung, which is not in this paper.
- **Use:** chip area must be measured by an algorithm. Your `fragments.py` (intact-bond graph, connected components) is more defensible than outlining by eye.

### Key terms explained
- **Multi-indentation:** pushing two indenters into the rock one after another to mimic two cutter passes.
- **Median / radial / lateral cracks:** median go straight down from the tip; radial (here) spread sideways and curve up to make chips.
- **Crush zone:** the pulverised zone right under the tip.
- **GIC / KIC:** energy per unit crack area to grow a mode-I crack; fracture toughness. Linked by GIC = KIC²/E′.
- **Brittleness B = H/KIC:** hardness over toughness. High B means the rock fails by cracking rather than flowing.
- **Expansion elimination:** packing method that grows particles and removes overlaps to hit a target density.

### Viva questions
1. *Why do you run cutter 2 on the damaged sample instead of a fresh one?* Because chips form when the second cutter's cracks meet the first groove's damage. Moon & Oh show the big chip only forms on the second indentation (Fig. 8, p. 843).
2. *Moon & Oh's optimum s/p was ~10. Should yours be the same?* Not necessarily. Their rock was a calibrated basalt with σc/σt 4.3 and a 5-inch cutter. Their own Eq. 13 says optimum s/p scales with brittleness squared and tip width, so a brittle granite and a 17-inch cutter could differ.
3. *Is 2D SE comparable with LCM SE?* Not directly. 2D gives energy per area per unit thickness. You need a thickness assumption or compare trends and the location of the minimum, not absolute values.

---

## 2. Xu et al. (2022): Comparison of DEM Models with Different Elemental Dimensions for TBM Disc Cutter Rock Fragmentation

### Background and aim
- Plain English: does a 2D DEM model give the same answers as a 3D one when you simulate disc cutting, and which one matches real LCM tests?
- Formal: calibrate a flat-jointed PFC model of Colorado red granite (CRG) in 2D and 3D, simulate two sequential cutters at two spacings and three penetrations, and compare normal force, rolling force and SE with CSM LCM data (Sect. 1, p. 3).

### Set-up and method
- **Software:** PFC2D and PFC3D (Itasca PFC 5.0 docs cited) (Sect. 2.2, p. 4).
- **Contact/bond model:** flat-jointed contact model (FJCM), chosen because the linear parallel bond model gives too high a tensile strength when UCS is matched, so it suits hard rock poorly (p. 4).
- **Particles:** radius 1.5–2 mm, uniform by radius, both 2D and 3D; radius multiplier 1.0; density 2650 kg/m³ (Sect. 2.2.2, p. 5).
- **3D cutting specimen:** 300 × 200 × 100 mm, 241,135 particles (p. 7).
- **2D cutting specimen:** 400 × 200 mm (Sect. 4, p. 14). Particle count not given.
- **Boundary conditions (3D):** rock fixed in all directions; cutter moves horizontally at constant velocity, held at fixed penetration, rotated at constant angular velocity (p. 7–8, Fig. 8).
- **Cutter modelling:** 17-inch (432 mm) CCS disc as walls imported from CAD in 3D; 2D simplified with 13 mm tip width "to match the available data for the LCM tests" (Sect. 2.1, p. 3). In 2D the discs are pressed in like a punch (p. 16).
- **Two cutters cutting in sequence** in 3D (p. 8).
- **Run matrix:** spacing 62.5 and 75 mm × penetration 3.2, 4.4, 6.4 mm, in both 2D and 3D (p. 8, 14).
- **Speed (3D):** real LCM is 254 mm/s and 1.18 rad/s. They tested 25.4, 12.7, 2.54, 1.27 m/s (text says five sets but lists four) at s = 62.5 mm, p = 3.2 mm. Chose 2.54 m/s and 11.8 rad/s (Sect. 3.1, p. 9, Fig. 9). So 10× the real speed.
- **Speed (2D):** penetration velocity 1, 0.5, 0.1, 0.05, 0.01 m/s tested; chose 0.1 m/s (p. 15, Fig. 19).
- **Hardware:** i7-7700K, 32 GB RAM (p. 9).
- **Damping:** not in the text.
- **Calibration targets** (Table 1, p. 6), average of 3 lab tests on CRG: UCS 178.5 MPa, BTS 8.9 MPa, E 21.8 GPa.
  - PFC3D: 179.1 / 8.8 / 21.4 (errors 0.34%, 1.12%, 1.83%).
  - PFC2D: 177.8 / 9.0 / 22.5 (errors 0.39%, 1.12%, 3.21%).
- **Calibration procedure:** trial and error ("after many trials and comparisons", p. 6). Packing steps: wall-bounded disc, random particles, radius expansion to isotropic stress, delete floaters with coordination number < 4, assign FJCM (p. 6).
- **Final micro-parameters** (Table 2, p. 6): 3D: gap 0, emod 11×10⁹, krat 1.5, nr 2, nal 4, ten 4.4×10⁶, coh 38×10⁶, fa 30. 2D: gap 0, emod 27×10⁹, krat 1.5, nr 4, ten 13×10⁶, coh 150×10⁶, fa 30. Note the 2D and 3D sets differ a lot.
- **SE:** Eq. 7 (p. 9) with MRF, MNF, cut length and penetration. **Volume:** counted from "eliminated particles": a particle with fewer than 4 contacts is treated as cut off and deleted (p. 9).
- Negative rolling force near the end of a run (inertia) must be handled when averaging (p. 12).

### Results (exact numbers)
Table 3 (p. 12), PFC3D vs LCM:

| s (mm) | p (mm) | 3D MNF (kN) | 3D MRF (kN) | 3D SE (MJ/m³) | LCM MNF | LCM MRF | LCM SE | Err MNF | Err MRF | Err SE |
|---|---|---|---|---|---|---|---|---|---|---|
| 62.5 | 3.2 | 129.14 | 6.10 | 22.93 | 128 | 7 | 37.80 | 0.89% | 12.86% | 39.34% |
| 62.5 | 4.4 | 199.69 | 7.95 | 35.92 | 139 | 11 | 39.96 | 43.66% | 27.73% | 10.11% |
| 62.5 | 6.4 | 196.08 | 13.17 | 38.43 | 155 | 18 | 45.72 | 26.50% | 26.83% | 15.94% |
| 75 | 3.2 | 130.04 | 7.48 | 27.53 | 186 | 12 | 52.56 | 30.09% | 37.67% | 47.62% |
| 75 | 4.4 | 205.61 | 8.79 | 34.48 | 144 | 12 | 37.44 | 42.78% | 26.75% | 7.91% |
| 75 | 6.4 | 196.33 | 15.84 | 42.06 | 186 | 25 | 53.28 | 5.55% | 36.64% | 21.06% |

- Calculation time falls roughly exponentially with speed, normal force changes little (Fig. 9, p. 9).
- Simulated normal force generally higher than LCM; rolling force lower (Fig. 15–16, p. 13).
- SE from PFC3D is lower than LCM but follows "the same trend" vs s/p (Fig. 17, p. 13–14).
- 2D: normal force peaks then drops (saw-tooth) at p ≥ 4.4 mm; 2D normal forces greater than LCM; 2D only qualitative (Fig. 20–21, p. 15–16).

### How they interpreted it
- Higher sim normal forces: the model has no pre-conditioning damage (LCM rock is conditioned by earlier passes) and possible LCM measurement scatter (p. 12–13).
- Lower sim rolling force: wall reaction vs load cell measurement differences (p. 13).
- Lower sim SE: LCM uses nominal volume s·p·L, simulation counts removed particles; these volumes differ (p. 14).
- 2D models "could only offer a qualitative assessment" and can't set optimal geometry; 3D can estimate SE (p. 16, Conclusions p. 18).

### Limitations
Theirs:
- No pre-existing cracks; full-scale LCM can't be simulated due to compute; joints not modelled (p. 18).

Ones I spot:
- Only 2 spacings × 3 penetrations; you can't locate an optimum with that. "Same trend" is a loose claim.
- Errors up to 43.66% on normal force and 47.62% on SE (Table 3). That is not "good correlation" by a strict criterion.
- Calibration E is 21.8 GPa for CRG, low for granite; worth checking against other CRG sources before reusing.
- Text says final micro-parameters are "given in Table 1" but they are in Table 2 (p. 6). Speed test says five sets but lists four (p. 9). A sentence on p. 13 ("measured mean normal forces were 191 kN and 100 kN") is garbled. These slips lower confidence in reporting.
- Volume rule "coordination < 4 = removed" is crude. Particles in a loose but still attached chip may be counted or missed depending on the moment you count.
- 2D and 3D cohesion differ by about 4× (38 vs 150 MPa) yet both match UCS. Shows calibration is non-unique.
- No damping, timestep or seed info. Single run per case.

### What it means for this project
- **Big one:** a peer-reviewed paper says 2D is qualitative only. Your project is pseudo-2D. Your report must address this head-on: you're after the **location of the SE minimum in s/p** and the trend, then checking against LCM with pre-set criteria, not claiming absolute force accuracy. Frame the 2D limitation honestly.
- **Copy:** do a loading-rate sensitivity check like Fig. 9 / Fig. 19: run 3–4 speeds, show the force metric is flat below some speed, pick the fastest flat one. That's a cheap, strong V&V item.
- **Copy:** report calibration error per target as a percent table like Table 1.
- **Copy:** discard the end-of-run tail where force goes negative or the cutter exits the rock before averaging forces.
- **Copy (with care):** volume from particles. Your connected-component approach in `fragments.py` is better than coordination < 4, but mention both and why you chose yours.
- **Pitfall:** don't compare SE from removed-particle volume directly with LCM SE computed from nominal s·p·L volume. Either compute both in your model or flag the difference. Xu found sim SE lower for this reason.
- **Pitfall:** the LCM is single-cutter sequential passes on conditioned rock; your model starts intact. Expect higher forces; don't "fix" this by tuning to LCM.

### Key terms explained
- **Flat-jointed contact model (FJCM):** each contact is a small flat interface split into elements that can break separately. Gives higher UCS/BTS ratios than parallel bonds, better for granite.
- **LPBM (linear parallel bond):** older bond model; tensile strength comes out too high when UCS is matched.
- **MNF / MRF:** mean normal force (pushes into rock) / mean rolling force (resists rolling, does most of the cutting work).
- **Conditioning:** pre-cutting a rock block in the LCM so the surface is in a steady damaged state like a real tunnel face.
- **Coordination number:** how many contacts a particle has.

### Viva questions
1. *Xu et al. say 2D DEM is only qualitative. Why use 2D?* Compute budget for a seeded run matrix and surrogate; I'm targeting the s/p location of minimum SE and its trend, and I validate against LCM with pre-set criteria and state the 2D limits.
2. *Why did their 3D SE come out lower than LCM?* Different volume definitions: LCM uses nominal s·p·L, the model counts removed particles (p. 14).
3. *How did they choose cutting speed?* Speed sweep showing normal force barely changed while run time dropped; chose 2.54 m/s, 10× real (Sect. 3.1, p. 9).

---

## 3. Liang et al. (2025): Numerical Simulation Analysis of Different Excavation Parameters for TBM 3D Disc Cutters Based on DEM

### Background and aim
- Plain English: a parametric 3D DEM study of how cutter size, spacing and penetration affect rolling force and SE in granite, to give practical settings.
- Formal: build a 3D DEM model, validate it against He (2023) test and FEM data for single-cutter rolling force and SE, then vary diameter (17/19/21 inch), spacing (30–80 mm) and penetration (2–10 mm) (Sect. 1, p. 3).

### Set-up and method
- **Software:** a 3D DEM; the paper cites PFC-type parallel bond model but doesn't clearly name the code in the method section (Sect. 2.3, p. 5). Treat it as "not clearly stated".
- **Contact/bond model:** parallel bond model (Potyondy & Cundall 2004) (p. 5).
- **Specimen:** 200 mm long × 100 mm wide × 100 mm high, 46,271 particles (p. 5).
- **Particle size** (Table 1, p. 6): minimum radius 0.004 m, max/min ratio 1.5.
- **Micro-parameters** (Table 1): friction 0.577; contact modulus 8.7 GPa; normal/shear stiffness ratio 2.5; normal bond strength 31.7 MPa; shear bond strength 31.7 MPa; bond friction angle 60°.
- **Calibration targets** (Table 2, p. 6): density 2548 vs 2550 kg/m³; cohesion 8.9 vs 9.0 MPa; internal friction angle 66° vs 64°; E 12.5 vs 12.4 GPa. Errors 0.8%, 2.2%, 3.0%, 0.8%. Note: **no UCS or BTS** in the calibration table.
- **Calibration procedure:** trial and error in three steps (bond strengths to match shear strength; then modulus, stiffness ratio, bond friction angle to match curve shape; then fine-tune) (p. 5).
- **Cutter:** 17-inch, 43.2 cm diameter, blade width about 8 mm (p. 5). For spacing study, a double-disc set-up (Fig. 11, p. 11).
- **Speed:** rotation "2 r/min, corresponding to an angular velocity of 3.7 rad/s" (p. 6). Linear speed not given.
- **Boundary conditions, damping, timestep:** not in the text.
- **Validation penetrations:** 2, 2.5, 3, 3.5, 4 mm (p. 6).
- **SE:** A = W / V, W = work by rolling force, V = volume of rock fragments (Eq. 4, p. 7). How V is counted is not stated.

### Results (exact numbers)
- Validation data from He (2023), Table 3 (p. 9): rolling force test / FEM (kN): p 2: 28.02/30.13; 2.5: 27.35/32.58; 3: 34.00/36.03; 3.5: 34.67/39.58; 4: 36.94/43.98. SE test / FEM (J/cm³): 2: 260.758/298.19; 2.5: 200.572/188.92; 3: 161.927/180.64; 3.5: 151.039/157.31; 4: 124.835/154.23.
- Summary (p. 8): rolling force test min 27.3, max 36.9, mean 32.2; FEM 30.1/43.9/36.4; DEM 27.8/37.8/32.9 (kN). SE test 124.8/260.7/179.8; DEM 178/250.8/213.8; FEM 154.2/298.2/195.8 (J/cm³).
- Diameter (Sect. 4.1, Fig. 9–10, p. 9–10): rolling force rises slightly with diameter; 19-inch has the lowest SE.
- Spacing (Sect. 4.2, Fig. 12–14, p. 10–12): 30–40 mm cracks merge (smaller volume), 50–60 mm cracks interconnect (larger volume), 70–80 mm cutters act independently and ridges remain. Rolling force peaks at 60 mm; SE minimum at 60 mm. Quadratic fits: optimum spacing averaged 61.68 mm for max rolling force and 61.22 mm for min SE across p = 2, 4, 6 mm. Recommend 60 mm for granite (p. 12).
- Penetration (Sect. 4.3, Fig. 16–17, p. 13–14): rolling force rises, SE falls over 2–10 mm, for spacings 50, 60, 70 mm.

### How they interpreted it
- DEM sits between test and FEM so it's "reliable" (p. 9).
- DEM SE higher than test because DEM bond breakage produces fewer fragments (p. 9).
- One optimum spacing (60 mm) for granite regardless of penetration (p. 12).

### Limitations
Theirs: very little stated beyond the DEM vs FEM fragment explanation.

Ones I spot:
- **Abstract contradicts body:** abstract says SE "initially rises and then declines" with diameter (p. 1); Sect. 4.1 says it "initially decreased and then increased" (p. 9). Quote the body with care, or don't quote it.
- **Units check:** 2 r/min is not 3.7 rad/s (2 rev/min is about 0.21 rad/s). Something is off in the reported speed (p. 6).
- **Resolution:** minimum particle radius 4 mm means particle diameter ≥ 8 mm, about the same as the 8 mm blade. Penetrations of 2–4 mm are smaller than one particle. This is a big red flag for resolving the crush zone and chips.
- Calibrated on cohesion, friction angle and E, not UCS/BTS. Their E of 12.5 GPa is very low for granite.
- They report a single optimum spacing (≈60 mm) across p = 2, 4, 6 mm. Physically and in Moon & Oh, optimum spacing should grow with p (constant s/p). A spacing that doesn't move with p is suspicious, and may reflect the coarse particles.
- Validation is against a master's thesis (He 2023) with a mean SE error of about 19% (213.8 vs 179.8 J/cm³).
- No seeds or repeats; no boundary conditions or damping stated; volume method unstated.

### What it means for this project
- **Use as a cautionary example** of under-resolved DEM. For your model, check that penetration p is several particle diameters. If your mean radius is r, aim for p well above 2r at the smallest p you test. Put this in your mesh/resolution justification.
- **Copy:** the qualitative crack picture (merge / interconnect / independent ridge) as the three regimes you should see in your snapshots as s rises. Good for a figure.
- **Copy:** fitting a smooth curve (they used quadratic) through SE vs s to get an optimum. Your GP surrogate does the same job more properly, with uncertainty. You can cite Liang as a simpler precedent.
- **Pitfall:** don't calibrate on cohesion/friction angle only. Your rule (UCS, BTS, E) is stronger. Say so.
- **Pitfall:** don't quote their abstract finding on diameter.

### Key terms explained
- **Parallel bond model (PBM):** bond acts like a small glued patch that carries force and moment; breaks in tension or shear.
- **Rolling force:** the force along the cutting direction that resists the disc rolling. Work = rolling force × distance.
- **Cohesion / internal friction angle:** Mohr–Coulomb strength parameters: strength at zero normal stress and how strength grows with confinement.
- **Quadratic regression:** fitting y = a + b·x + c·x²; the vertex gives the optimum.

### Viva questions
1. *Liang et al. found an optimum spacing of 60 mm. Why don't you report optimum spacing instead of s/p?* Because the optimum spacing should change with penetration; s/p normalises that. Moon & Oh found s/p roughly constant at about 10 across two penetrations.
2. *What's your particle size relative to penetration, and why does it matter?* State your numbers. If p is under a particle diameter you can't resolve the crush zone or chip boundary; Liang's 4 mm minimum radius vs 2–4 mm penetration is an example to avoid.
3. *Why not calibrate on cohesion and friction angle like Liang?* My plan uses UCS, BTS and E, which are the properties that control indentation and tensile chipping and are measured for Hwangdeung granite.

---

## 4. Labra, Rojek & Oñate (2017): Discrete/Finite Element Modelling of Rock Cutting with a TBM Disc Cutter

### Background and aim
- Plain English: DEM is expensive, so only use particles where the rock breaks (near the cutter) and treat the rest as an elastic finite-element block. Then simulate the LCM test in 3D with a real rolling disc.
- Formal: develop a 3D coupled DEM/FEM model, calibrate DEM micro-parameters with dimensionless scaling relations, simulate unrelieved and relieved LCM cutting, compare with field thrust data and the CSM model (Abstract, p. 621; Sect. 1, p. 622–623).

### Set-up and method
- **Software:** DEMpack (CIMNE), explicit dynamics (p. 625).
- **Contact/bond model:** spherical rigid particles, elastic-perfectly brittle bonds; linear normal and tangential springs (Eq. 20–21); bond breaks instantly when Fn ≥ Rn or |Ft| ≥ Rt (Eq. 25–26); after breakage Coulomb friction (Eq. 27). No contact moments. Uniform (not size-dependent) micro-parameters, which the authors note gives more brittle behaviour (Sect. 4.3, p. 626–627).
- **Coupling:** DEM and FEM overlap in a transition zone with penalty constraints, to reduce wave reflections at the interface (Sect. 4.4, p. 627).
- **Damping:** non-viscous (PFC-style local) damping, Eq. 17–18, factors αt, αr (p. 626). **Values not in the text.**
- **Calibration:** dimensionless relations between micro and macro properties (Huang 1999), Eq. 35–38, scaling functions from many UCS/BTS sims (Fig. 6–7, p. 628–629). Friction effect neglected; curves built with μ = 0.5 (p. 628).
- **Rock:** granitic gneiss (Table 2, p. 629): UCS 147.3 MPa, BTS 10.2 MPa, E 40.0 GPa, ν 0.23, density 2650 kg/m³.
- **Unrelieved assembly** (Table 1, p. 629): 35,604 particles, characteristic radius 2.7971 mm, coordination number 11.449, porosity 24.912%. Radius range 1.4–3.9 mm (p. 628).
- **Unrelieved DEM params** (Table 3, p. 629): kn 160.79 MN/m, kt 16.325 MN/m, Rn 0.8482 kN, Rt 4.1759 kN, density 3085 kg/m³ (raised to keep mass given porosity).
- **Specimen:** full LCM block 1.0 × 0.7 × 0.7 m; model 0.4 × 0.15 × 0.4 m, DEM zone 0.15 × 0.05 × 0.4 m, 0.01 m overlap, 4752 tetrahedral FEs (p. 628).
- **Boundary conditions:** bottom fully fixed, lateral faces have out-of-plane displacement restricted (p. 628).
- **Cutter:** 19-inch CCS disc (Herrenknecht profile), 8880 triangles, rigid, prescribed translation, free to rotate under rolling force with real moment of inertia (p. 628).
- **Speed and penetration** (Table 4, p. 630): p = 3.9 mm/rev, v = 2.37 m/s, both from a real TBM drive. So the cutting speed is the real cutter linear speed, not sped up.
- **Averaging window:** forces averaged over 0.1–0.25 m of travel to exclude boundary effects (p. 630).
- **Relieved model:** p = 4 and 8 mm; 51,668 and 50,714 particles; characteristic radius 3.0039 / 2.9992 mm; coordination 9.0635 / 9.1028; porosity 22.647 / 22.821% (Table 7, p. 635). Rn 0.4642 / 0.4640 kN, Rt 4.1779 / 4.1761 kN, kn and kt as before (Table 8). Spacing up to 0.13 m (p. 634).
- **SE:** Eq. 10, SE = Fr/(p·s), i.e. nominal volume, not counted fragments (p. 625, 635).

### Results (exact numbers)
- Unrelieved (Table 5, p. 631): Fn 191.1 kN sim vs 231.8 kN estimated from TBM thrust ÷ number of cutters; Fr 19.6 kN; Fs 0.9 kN; CC 0.102.
- β and CC vs CSM (Table 6, p. 632): β 5.158° CSM vs 5.859° sim; CC 0.09027 vs 0.10262.
- Contact pressure is non-uniform: low at the attack point, peak inside, very low at the rear, contrary to CSM's uniform assumption but consistent with Rostami (2013) measurements (Fig. 11–13, p. 631–632).
- Forces rise roughly linearly with UCS; CC also rises linearly with UCS, unlike CSM which makes CC purely geometric (Fig. 14–15, p. 631–633).
- Forces rise with penetration (Fig. 16–17, p. 633–634).
- Relieved: sim normal and rolling forces slightly higher than CSM (Fig. 20, p. 634–636). CC independent of spacing in sim, as CSM says; CSM CC higher than sim, more so at low p (Fig. 21).
- Table 9 (p. 636), s = 80 mm: β CSM 5.224° (4 mm), 7.397° (8 mm); sim 5.240°, 6.826°. CC CSM 0.0914, 0.1298; sim 0.0917, 0.1197.
- SE vs s/p (Fig. 23, p. 637): "good correlation" with CSM. Exact SE values are not given in text; axis is 0–70 kWh/m³ over s/p 0–25.
- Field comparison (p. 635): Bilgin et al. (2014) report 7–18 kWh/m³ for 50 MPa rock (Kadikoy–Kartal) and 5–27 kWh/m³ for 100 MPa rock (Beykoz). Sim values "slightly" above, explained by higher UCS (147.3 MPa).

### How they interpreted it
- Coupled DEM/FEM reproduces forces, CC and SE well and gives insight that labs can't (stress and contact pressure) (Conclusions, p. 635–636).
- CSM's uniform pressure is a simplification (p. 632).

### Limitations
Theirs: CSM and DEM are different in nature (empirical vs micromechanical) so differences have different sources (p. 634).

Ones I spot:
- The "experimental" normal force is a TBM thrust divided by the number of cutters, not an LCM measurement, and the TBM case is relieved-ish while the model is unrelieved (p. 630–631). Weak validation.
- SE is computed from **nominal volume** p·s·L, so it can't show the "too wide spacing leaves a ridge" penalty from actual chips. The SE curve's minimum is driven by Fr vs s/p only.
- Damping values, timestep and seeds not reported.
- Particle radius 1.4–3.9 mm vs penetration 3.9–8 mm: penetration is only about 1–3 particle diameters.
- Main comparison is against the CSM model, which is itself empirical. Agreement with CSM isn't the same as agreement with rock.
- Bond strengths changed between unrelieved and relieved specimens (Rn 0.8482 vs 0.4642 kN) with the same macro rock. The text doesn't explain why beyond new assemblies.

### What it means for this project
- **Copy:** average forces over a steady window and drop the entry/exit (they use 0.1–0.25 m of travel). In 2D indentation, define "steady" as the loading portion you integrate for work, and say how.
- **Copy:** compute SE **two ways**: from nominal volume (Fr/(p·s), comparable with LCM and CSM) and from actual removed area via `fragments.py`. Report both. This directly answers the Xu volume problem.
- **Copy:** use CSM as a reference curve (you already use it as the GP prior). Labra gives a precedent that DEM SE vs s/p tracks CSM. Equations 1–8 (p. 624–625) are a clean statement of CSM: P0 = C·∛(σc²·σt·s / (φ·√(R·T))), C = 2.12, ψ from −0.2 to 0.2, φ = acos((R−p)/R), FT = T·R·P0·φ/(1+ψ). Check `csm.py` against these.
- **Copy:** non-viscous local damping is the same family as YADE's `NewtonIntegrator(damping=...)`. They don't give a value, so pick yours from a sensitivity test, not from this paper.
- **Copy:** dimensionless calibration idea (Eq. 35–38). Even if you sweep parameters with `calib_sweep.py`, plotting E·r̃/(Kn·nc·(1−e)) vs Kt/Kn is a smart way to show your calibration isn't luck.
- **Pitfall:** don't validate against something that isn't an LCM measurement. Cho (2013) LCM is your validation; keep CSM as prior only.
- **Pitfall:** CC depends on UCS in their DEM (Fig. 15). If your 2D CC differs from CSM, that's not automatically wrong.

### Key terms explained
- **Unrelieved vs relieved cutting:** unrelieved = cutting a fresh surface with no neighbouring groove; relieved = cutting next to a previous groove at spacing s. Only relieved has an s/p optimum.
- **Cutting coefficient (CC):** Fr/Fn = tan β. Typical hard rock ~0.1.
- **β:** angle of the resultant force on the disc from vertical.
- **Coupled DEM/FEM:** particles near the tool, continuum elsewhere, glued with penalty constraints.
- **Coordination number nc, porosity e:** contacts per particle and void fraction; both enter the scaling laws.
- **Non-viscous (local) damping:** force opposite to velocity, proportional to the unbalanced force, to kill oscillations without adding viscosity.

### Viva questions
1. *Why compute SE from both nominal and actual volume?* Nominal (Fr/(p·s)) is what LCM and CSM use, so it's comparable. Actual removed volume reflects chips and ridges. Xu found the two differ (p. 14 of Xu), and Labra used nominal only.
2. *Labra's CSM comparison looks good. Is that validation?* No. CSM is empirical, not a measurement. Their only measured force was TBM thrust per cutter. My validation is LCM data with pre-set criteria.
3. *What does a non-uniform contact pressure mean for your CSM prior?* CSM assumes near-uniform pressure; DEM and measurements show a peak inside the contact. CSM is a prior, and the GP corrects it with DEM data.

---

## 5. Kalogeropoulos & Michalakopoulos (2021): Numerical simulation of rock cutting using YADE

### Background and aim
- Plain English: use YADE (the same code you're using) to simulate a lab drag-pick cutting test on sandstone, get a realistic UCS/UTS ratio by changing the interaction range, then tune micro-parameters with design of experiments to match the measured cutting force.
- Formal: interaction range coefficient to fix σc/σt; Plackett–Burman screening and Central Composite Design response surface on mean cutting force (MCF); SLSQP optimisation to match lab MCF (Sect. 1, p. 2).

### Set-up and method
- **Software:** YADE (p. 2).
- **Contact/bond model:** contact bond model (tensile and shear bond strengths; no bending resistance) with an interaction range coefficient that increases bond density (Sect. 3, p. 4). The micro-parameters are E, KN/KS, friction phi, normal bond t, shear bond c, radius bounds (p. 4). The paper doesn't name the exact YADE law (e.g. JCFpm vs CohFrictMat).
- **Particles:** "more than 10000 discrete elements" recommended as the best compromise (citing Scholtès & Donzé 2013) (p. 4). Exact count and radius range not given.
- **Tool:** drag pick (not a disc), rigid body made of facets, moved at fixed speed along z (p. 5).
- **Speed:** 2.0 m/s, "for computational efficiency and a good dynamic profile" (p. 5).
- **Damping:** local damping 0.8, "provided good results in uniaxial tension and compression tests" (p. 5).
- **Boundary conditions:** specimen confined by walls; only the top wall deleted (p. 5).
- **Rock** (Table 1, p. 3): sandstone, density 2675 kg/m³, E 44.1 GPa, ν 0.24, UCS 135.7 MPa, BTS 12.3 MPa, φ 43.94°. UTS estimated as 8.6 MPa from BTS via Perras & Diederichs (2014), so σc/σt = 15.8 (p. 4).
- **Lab cutting data** (Table 2, p. 3): mean cutting force cut 1 2.073 kN, cut 2 1.872, cut 3 2.197, cut 4 2.322.
- **Interaction range study** (Table 3, p. 4): γint 1.10 → N 6.6, Eeq 70.0 GPa, t 20 MPa; γint 1.25 → N 8.7, Eeq 42.0 GPa, t 11 MPa; γint 1.50 → N 12.8, Eeq 21.5 GPa, t 6 MPa. All with KN/KS 2.5, c = 10t, φ 43.94°.
- **Results of that study** (Table 4, p. 5): σt / σc / ratio: 1.10 → 8.7 / 72 / 8.27; 1.25 → 8.9 / 136 / 15.28; 1.50 → 8.7 / 184 / 21.15. They chose γint = 1.25.
- **DoE calibration** (Sect. 4, p. 5–8): PB levels (Table 6): E 20/60/100 GPa; KNKS 2.0/2.5/3.0; t 5/10/15 MPa; c 55/110/165 MPa; phi 0.17/0.47/0.77. PB matrix MCF range 0.94–3.76 kN (Table 7). Linear fit Eq. 1, R² 95.02%; significance: t p = 0.06, phi p = 0.042 (Table 8). Relative strength: phi 46.82%, t 38.91%, KNKS 4.92%, c 4.86%, E 4.54% (Table 9). CCD on t and phi gives Eq. 2, R² 99.72% (Table 11).
- **Optimisation:** SLSQP minimising |MCF₂ − lab| with the linear fit as a constraint, coded values in [−1, 1] (Eq. 3–5, p. 9).
- **SE / fragments:** not measured. Output is mean cutting force only.

### Results (exact numbers)
Table 12 (p. 9):

| | Cut 1 | Cut 2 | Cut 3 | Cut 4 |
|---|---|---|---|---|
| Measured (kN) | 2.073 | 1.872 | 2.197 | 2.322 |
| Linear fit | 1.937 | 1.731 | 2.048 | 2.175 |
| Quadratic fit | 2.531 | 2.514 | 2.540 | 2.550 |
| Simulated | 2.038 | 1.712 | 2.059 | 2.287 |

Coded optimum micro-parameters differ per cut, e.g. KNKS +0.8127 for cut 1 but −0.887 to −0.93 for cuts 2–4 (Table 12).

### How they interpreted it
- Interaction range gives a realistic strength ratio; the DoE + optimisation pipeline gives YADE models that "realistically simulated" lab cutting (Conclusions, p. 10).

### Limitations
Theirs: none stated explicitly.

Ones I spot:
- **They calibrated against the cutting test itself.** Then they "validate" against the same four cuts. That's circular. Your project rules forbid exactly this.
- The optimum micro-parameters differ per cut (Table 12), so there isn't one material model; it's four tuned models. Non-unique.
- The quadratic fit predicts 2.51–2.55 kN for all cuts, not close to the measured values, yet the simulated values are close. So the response surface wasn't what got them there; that's unexplained.
- Eq. 4 is labelled "inequality constraints" but written as "= 1" (p. 9). Notation unclear.
- Table 3 uses t = 20, 11, 6 MPa, but PB levels are 5–15 MPa (Table 6). Not explained how this links to the γint = 1.25 set.
- Drag pick on sandstone, not a disc cutter on granite. No SE, no spacing.
- Particle count, radius range, timestep, seeds not given. Figure 5 is missing from the numbering (jumps 4 to 6).

### What it means for this project
- **Copy:** the interaction range trick. Their table shows σc/σt went from 8.27 to 15.28 to 21.15 as γint went 1.10 → 1.25 → 1.50 (Table 4). Your Hwangdeung target ratio is about 22.7 (209/9.2), so expect to need a γint at the upper end of that range or beyond. In YADE, JCFpm is normally used with an interaction radius (`aabbEnlargeFactor` / `interactionDetectionFactor`) set above 1 at packing so that near-neighbours get bonded; check the exact names in your YADE version's docs and in `docs/skeletons/`. Treat this as one of your main calibration knobs.
- **Copy:** local damping 0.8 as a starting value for quasi-static UCS/BTS. For cutting, damping affects energy, so test sensitivity (e.g. two or three values) before fixing it. Their 0.8 was justified on UCS/UTS sims only.
- **Copy:** 2.0 m/s tool speed as a starting point to test, plus a speed sensitivity check (see Xu).
- **Copy:** DoE thinking. A Plackett–Burman screen over your JCFpm parameters against UCS, BTS and E (not cutting force) is a neat, defensible calibration. Their range table (Table 6) shows how to set coded levels.
- **Copy:** >10,000 elements as a sanity floor for calibration specimens.
- **Pitfall (the big one):** don't do what they did with the cutting data. You calibrate on UCS/BTS/E, then validate on LCM. Use this paper in your report as an example of why you separate calibration from validation.
- **Pitfall:** BTS is not direct tensile strength. They converted BTS 12.3 to UTS 8.6 via a correlation. Decide whether your BTS target is matched by a simulated Brazilian test (like-for-like, recommended since you have `brazilian2d.py`) or by direct tension, and say so.

### Key terms explained
- **Interaction range coefficient (γint):** multiplier on particle radii during contact detection at set-up. Above 1, particles that aren't quite touching still get bonded. More bonds per particle (higher N) makes the material resist compression more relative to tension, raising σc/σt.
- **Coordination number N:** average bonds per particle (6.6, 8.7, 12.8 in Table 3).
- **Plackett–Burman design:** a cheap screening experiment that varies all factors at high/low levels in few runs to find which ones matter.
- **Central Composite Design:** factorial plus centre and star points (±√2 here) to fit a quadratic response surface.
- **SLSQP:** a constrained optimiser (sequential least squares programming), in SciPy as `method='SLSQP'`.
- **Local damping:** YADE's non-viscous damping on unbalanced force; 0 = none, near 1 = heavy.

### Viva questions
1. *Kalogeropoulos tuned on cutting force. Why don't you tune on LCM forces?* That makes validation circular. They tuned and checked on the same four cuts. I calibrate on UCS, BTS, E only and keep LCM for independent validation.
2. *How will you get a granite-like UCS/BTS ratio in YADE?* Raise the interaction range at packing so bond density increases. Their Table 4 shows the ratio going from 8.27 to 21.15 as γint rises from 1.10 to 1.50.
3. *Why local damping 0.8, and is that OK for cutting?* It's a common choice for quasi-static calibration and Kalogeropoulos used it. For cutting it removes energy, so I test SE sensitivity to damping and report it.

---

## 6. Cross-paper summary for the YADE model

| Setting | Moon & Oh 2012 | Xu 2022 | Liang 2025 | Labra 2017 | Kalogeropoulos 2021 |
|---|---|---|---|---|---|
| Code / dim | PFC2D | PFC2D + PFC3D | 3D DEM (code unclear) | DEMpack 3D DEM/FEM | YADE 3D |
| Bond model | contact bond | flat joint | parallel bond | elastic-brittle, uniform | contact bond + interaction range |
| Rock | Idaho basalt | Colorado red granite | granite | granitic gneiss | sandstone |
| Calib targets | UCS, BTS (+KIC check) | UCS, BTS, E | cohesion, friction angle, E, density | UCS, BTS, E, ν | σt, σc ratio, then cutting force |
| Particles (cut model) | 23,513 | 241,135 (3D) | 46,271 | 35,604 / ~51k (DEM part) | "more than 10000" recommended |
| Radius | 0.3–0.49 mm | 1.5–2 mm | min 4 mm, ratio 1.5 | 1.4–3.9 mm | not given |
| Tool speed | 0.254 m/s | 2.54 m/s (3D); 0.1 m/s (2D) | "2 r/min = 3.7 rad/s" (inconsistent) | 2.37 m/s | 2.0 m/s |
| Damping | not given | not given | not given | local, value not given | local 0.8 |
| SE volume | chip area (2D) | particles with < 4 contacts | fragment volume, method not given | nominal p·s·L | n/a |
| Optimum | s/p ≈ 10–10.5 | trend only | s ≈ 60 mm | SE vs s/p tracks CSM | n/a |

**Checklist to carry into `sim/`:**
1. Two-stage cut with checkpoint (Moon & Oh). Already in the plan.
2. Interaction range > 1 to push σc/σt toward ~22.7 (Kalogeropoulos Table 4).
3. Speed sweep to show the force metric is rate-insensitive at your chosen speed (Xu Sect. 3.1, Sect. 4).
4. Damping sensitivity on SE (no paper gives a cutting-specific value; Kalogeropoulos's 0.8 is from UCS/UTS).
5. Penetration should span several particle diameters (Liang's coarse particles are the warning).
6. SE two ways: nominal Fr/(p·s) and removed area from `fragments.py` (Labra vs Xu).
7. Average forces over a steady window, drop end effects and negative tails (Labra p. 630; Xu p. 12).
8. Seeds and repeats. None of these five papers report repeat runs. Doing it is a genuine improvement you can claim.
9. Keep calibration on UCS/BTS/E. Never tune to LCM (the opposite of Kalogeropoulos's approach).

**Things you still need from other sources:** Hwangdeung KIC or GIC (for Moon & Oh's Eq. 13), any YADE JCFpm parameter values, and Cho (2013) LCM numbers. None are in these five papers.
