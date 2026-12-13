# Study notes C: surrogate methods and motivation papers

Papers covered (all read in full from `docs/papers_txt/`):

1. Long et al. (2023), GP dynamic learning for TBM driving. *Front. Earth Sci.* 11:1121318.
2. Haghighat et al. (2021), PINNs for solid mechanics. The text file is the **arXiv preprint v2 (May 2020)**, so cite page and section numbers from that version.
3. De Marco and Narbaev (2021), cost and schedule factors in tunnel megaprojects. *Open Civ. Eng. J.* 15, 38–49.
4. Paraskevopoulou and Boutsis (2020), cost overruns and ground investigation. *Infrastructures* 5, 73.

Rule used throughout: every number below is quoted from the paper text with its location. If something isn't in the text, the notes say so. Anything marked **(my point)** is my own critique, not the authors'.

---

## Part 0. Toolkit: the ideas you need first

### 0.1 Gaussian process (GP)

**Plain English.** You have a few expensive points (DEM runs). You want a smooth guess of the curve between them, plus an honest "how sure am I" band. A GP gives you both. Near your data the band is thin. Far from your data it opens up.

**Formal.** A GP is a distribution over functions, f(x) ~ GP(m(x), k(x, x')). m is the mean function (your prior best guess). k is the covariance function, or **kernel**. After seeing data (X, Y) with noise variance σ_n², the prediction at new inputs X* is Gaussian with

- mean: m(X*) + k(X*, X)[k(X, X) + σ_n² I]⁻¹ (Y − m(X))
- covariance: k(X*, X*) − k(X*, X)[k(X, X) + σ_n² I]⁻¹ k(X, X*)

These are Long et al. Eqs. (6) and (7). Note the mean formula: the GP starts from m and then corrects it using the data. **In your project, m is the CSM prediction.** That is what "CSM as prior" means.

### 0.2 Kernel

**Plain English.** The kernel answers "if I know the output at point A, how much does that tell me about point B?" Close points are strongly linked. Far points are not.

**Formal.** Common kernels: squared exponential (RBF, Long calls it "exponential quadratic"), k = a² exp(−(x−x')²/2ℓ²). Here a is the amplitude (how far the function swings) and ℓ is the length scale (how far you move before the function "forgets"). Rational quadratic is a mix of RBF kernels with different length scales, good for wiggles at several scales. Periodic kernel repeats. Kernels can be added (Long et al. Eq. 8).

### 0.3 Hyperparameters and marginal likelihood

**Plain English.** a, ℓ and the noise level are tuned so the GP explains the data without overfitting.

**Formal.** Pick θ to maximise log p(Y | X, θ), the marginal likelihood. It rewards fit and penalises complexity automatically.

### 0.4 Intervals: confidence, credible, prediction

**Plain English.** A "95% interval" from a GP means: given the model and its assumptions, the true value sits in this band with 95% probability.

**Formal.** For a Gaussian, mean ± 1.96σ gives 95%. Long et al. use ±2σ (Section 3.1), which is about 95.4%. Strictly, a Bayesian GP gives a **credible** interval, not a frequentist confidence interval. Long calls it "CI" anyway. Also separate the band on the **function** (latent f) from the band on a **new noisy observation** (adds σ_n²). Your "optimum s/p with a 95% interval" is a third thing: uncertainty in the **location of the minimum**, which you get by sampling functions from the GP posterior and taking the argmin of each. Know which one you report.

### 0.5 Two-fidelity / multi-fidelity

**Plain English.** A cheap but rough model (CSM) plus an expensive but better one (DEM). The GP learns the gap between them, so you need fewer DEM runs.

**Formal.** A common form: f_high(x) = ρ f_low(x) + δ(x), with δ ~ GP. None of these four papers uses multi-fidelity. Long et al. is the closest (prior from historical data, updated with new data).

### 0.6 Expected improvement (EI)

**Plain English.** Where should the next DEM run go? EI picks the point where you expect the biggest gain over your current best, counting both "the mean looks good here" and "we're very unsure here, could be great".

**Formal.** For minimisation with best value f_best: EI(x) = E[max(f_best − f(x), 0)] = (f_best − μ)Φ(z) + σφ(z), z = (f_best − μ)/σ. **None of the four papers uses EI.** Don't cite them for it.

### 0.7 PINN

**Plain English.** A neural network that is trained to match data **and** obey the physics equations. If it breaks the physics, the loss goes up.

**Formal.** Loss = data misfit + residual of the PDE + boundary/initial condition misfit (Haghighat Eq. 4). Derivatives come from automatic differentiation.

### 0.8 ANOVA, regression and the test zoo

**Plain English.** ANOVA asks "do these groups have different averages, or is the difference just noise?" Regression asks "as X goes up, does Y go up or down, and how tightly?"

**Formal.**
- One-way ANOVA: compares group means. Assumes normal data in each group and equal variances.
- Levene test: checks equal variances (homoscedasticity).
- Kolmogorov–Smirnov: checks normality.
- Mann–Whitney (2 groups) and Kruskal–Wallis (3+ groups): rank-based versions used when assumptions fail.
- p-value: chance of seeing a difference this big if there were really no effect. Small p = evidence of an effect. It is **not** the probability the effect is real.
- R²: fraction of the variation in Y explained by the line. 0 = nothing, 1 = everything.
- Multiple comparisons: run 20 tests at p < 0.05 and you expect about 1 false positive by luck.

### 0.9 Error metrics

MAE = mean of |prediction − truth|. RMSE = square root of mean squared error, punishes big misses more. Relative error = error / truth. R² as above.

---

## Paper 1. Long et al. (2023): GP dynamic learning for TBM driving

### Background and aim
TBM performance depends heavily on operator experience. Inexperienced operators cause "severe disk wear, low construction efficiency" (Section 1). Existing ML models of TBM parameters are "static": trained once on lots of data, then applied. They can't update quickly within a boring cycle. Aim: a GP model that learns from past cycles and updates in real time from the first part of the current cycle, to predict torque and total thrust for the rest of it (Abstract, Section 1).

### Data and method (in detail)
- **Machine and site.** Double-shield TBM, tunnel in western China. Portals at 3,500 m elevation, max depth 820 m. Rock mostly **gneiss**, grade III (sub-grades III+, III−), local grade IV (Section 4.1).
- **Driving cycle.** Each cycle has an ascending stage (torque and thrust ramp up from 0) and a stable stage (they fluctuate in a band) (Section 2, Fig. 2). The ascending stage is what the operator watches to set stable-stage values.
- **Raw data.** 1,614 driving cycles, logged every 10 s (Section 4.2). Abnormal sections (jams, accidents) removed, leaving 1,120 cycles. Outliers removed with the 3σ rule, P(|x − μ| > 3δ) ≤ 0.003.
- **Window.** First 50 s of the ascending stage and first 200 s of the stable stage of each cycle (Section 4.2).
- **Database.** Table 2: III+ 166 cycles, III 610, III− 124, IV 220. Torque and thrust ranges given per grade (e.g. grade III thrust 8,000–24,000 kN).
- **GP model (GDLM).** Input is time, output is one parameter (torque or thrust) (Section 3.1). Zero mean. Kernel = smooth (RBF) + irregular (rational quadratic) + periodic (Eq. 8). Hyperparameters fitted by maximising marginal likelihood on the first N cycles (Step b). Then for cycle N+1: make a prior prediction, update with that cycle's first 50 s of ascending data, output posterior mean and 95% interval for the stable stage (Step c). Then refit including cycle N+1's actual data and repeat (Step d, Fig. 3).
- **Fitted hyperparameters (Table 3).** Smooth amplitude 104.79, smooth length scale 89.78, periodic amplitude 2.97, periodic length scale 1.62, period 0.99, periodic local length scale 104.61, irregular amplitude 0.99, irregular length scale 1.36, scale mixture 0.12, noise variance 0.05.
- **Split.** Train:predict 5:1. Grade III torque example: 508 training cycles, 102 predicted (Section 4.4).
- **Software and hardware.** Python 3.9.4, TensorFlow 2.5.0, TensorFlow Probability 0.12.2 (Table 4). i5-7300HQ CPU, GTX1050 GPU, 8 GB RAM (Section 4.2).
- **Baselines (Section 4.5).** LSTM (tanh, two dense layers, first output 1,000, final output 2) using eight TBM parameters. Random forest with k = 50 trees, m = 2, max_depth = 4, using five ascending-stage averages chosen by RF feature importance.
- **Metrics.** MAE (Eq. 9), RMSE (Eq. 10), R², time.

### Results with exact numbers and where
- Average relative error: **torque 2.7%, total thrust 1.9%** (Abstract; Section 4.4; Section 5).
- **Table 5:**

| Model | RMSE | MAE | R² | "Predicted results" (unlabelled) | Time (s) |
|---|---|---|---|---|---|
| LSTM (T) | 0.460 kN·m | 0.397 kN·m | 0.963 | 0.89 | 53.3 |
| RF (T) | 0.543 kN·m | 0.484 kN·m | 0.958 | 0.87 | 42.1 |
| GDLM (T) | 0.244 kN·m | 0.199 kN·m | 0.957 | 0.98 | 29.7 |
| GDLM (F) | 586.509 kN | 464.005 kN | 0.949 | 0.98 | 36.4 |

- Average prediction time 29.7 s for the stable stage (Abstract; Section 4.5).
- Figs. 5A–D: cycles 509 and 510, posterior closer to measured than prior. Qualitative only, no numbers.
- Table 1 (site context, K10+050 to K10+330): thrust up to >30,000 kN and machine stuck at chainages 130, 134, 146, 209, 242, 253.

### How they interpreted it
GDLM is more accurate than LSTM and RF, faster, and gives a mean plus 95% interval that fits how operators think (Section 4.5, Section 5). Works with small samples, so suits sites with costly data. They suggest it can guide inexperienced staff and handle sudden geological changes (Section 5).

### Limitations
**Theirs:** Data are proprietary (Data availability statement). Window lengths (50 s, 200 s) chosen for speed and can be changed per site (Section 4.2).

**Ones I spot (my points):**
1. **R² contradicts the "superior" claim.** GDLM torque R² = 0.957 is the *lowest* of the three (LSTM 0.963, RF 0.958, Table 5). Only RMSE/MAE favour GDLM.
2. **The "0.98 / 0.89 / 0.87" column has no definition.** Don't quote it.
3. **Units look wrong.** Torque is given in 1000 kN·m elsewhere (Table 1, Table 2 header "10,00 KN·m"). An RMSE of 0.244 "kN·m" is probably in those scaled units. Unclear.
4. **50 s at 10 s logging = about 5 points.** The "update" uses very few observations.
5. **Unfair comparison.** GDLM predicts a time series per cycle; LSTM/RF predict a stable-stage mean from multivariate inputs. Different tasks.
6. **Input is only time.** No rock or machine inputs inside the GP, so it's forecasting a curve shape, not learning physics.
7. **Interval not checked.** They never report coverage (how often the truth actually fell inside the 95% band). A 95% band is only useful if it's calibrated.
8. ±2σ is about 95.4%, not exactly 95%. Small, but know it.
9. Gneiss, not granite. Field machine data, not cutter-scale.
10. Abnormal cycles (the jams, the interesting cases) were removed before modelling.

### What it means for this project
- It's a TBM-domain example that a GP gives a mean plus a 95% band that decision makers can use. Good support for choosing a GP surrogate.
- It shows the **prior → update** logic you also use (their prior = past cycles; yours = CSM).
- It also shows the trap you must avoid: **report interval coverage**, e.g. with leave-one-out on your DEM runs. Long et al. didn't.
- Different problem: they forecast machine parameters over time. You predict specific energy over (s, p) and optimise. They don't do optimisation or EI. Don't claim they do.

### Key terms explained
- **Double-shield TBM:** TBM with front, telescopic and rear shields so it can bore and install lining segments at the same time.
- **Driving cycle:** one boring stroke, start to stop.
- **Total thrust / torque:** the push and the twist the cutterhead needs.
- **Composite kernel:** kernels added together so each catches a different pattern.
- **Posterior:** the updated prediction after seeing data.
- **LSTM:** a neural network for sequences with "memory" gates.
- **Random forest:** many decision trees averaged.

### 3 likely viva questions
1. *Why did you use a GP and not a neural network?* Few expensive DEM runs; GP works with small data and gives an uncertainty band you need for the 95% interval and EI. Long et al. (Section 3) give similar reasons in the TBM setting.
2. *Long et al. say their GP beat LSTM. Is that convincing?* Partly. RMSE and MAE are lower (Table 5), but GDLM's R² is the lowest (0.957 vs 0.963) and the tasks weren't identical. Also no interval coverage check.
3. *How do you know your 95% interval is honest?* Check coverage on held-out or leave-one-out DEM runs. That's the check Long et al. didn't report.

---

## Paper 2. Haghighat et al. (2021): PINNs for solid mechanics

### Background and aim
Normal "data-driven" networks just fit outputs to data. PINNs add the governing equations into the loss, so the network has to respect physics (Section 1). Aim: apply PINNs to solid mechanics, for both solving (forward) and finding material parameters (inverse), in linear elasticity and von Mises elastoplasticity. Also test transfer learning and use as a surrogate for sensitivity analysis (Abstract).

### Data and method (in detail)
- **Physics.** Linear elasticity: momentum balance σ_ij,j + f_i = 0, Hooke's law σ_ij = λδ_ij ε_kk + 2με_ij, strain from displacement gradient (Eq. 1). λ and μ (Lamé parameters) are what they want to find.
- **Network.** Feed-forward net with tanh (Eqs. 2–3). Inputs (x, y). Key design choice: **five separate networks**, one each for u_x, u_y, σ_xx, σ_yy, σ_xy (Eq. 8, Fig. 4), not one big net.
- **Loss (Eq. 9).** Data misfit on displacements and stresses + momentum balance residual + constitutive law residual. For inversion, λ and μ are trainable variables. For forward solving, they are constants.
- **Training (Section 2.3).** Adam optimiser. Batch size 64, up to 10,000 epochs with shuffling, patience 500. Tool: SciANN (Keras wrapper).
- **Test problem (Section 3.1).** Plane strain on a unit square with manufactured body forces (Eq. 5). Exact solution u_x = cos(2πx) sin(πy), u_y = sin(πx) Q y⁴/4 (Eqs. 6–7), with λ = 1, μ = 0.5, Q = 4.
- **Architectures (Table 1).** i: 5 layers × 20 neurons (12,336 params independent / 1,893 single). ii: 5 × 50 (72,816 / 10,713). iii: 10 × 20 (27,036 / 3,993). iv: 10 × 50 (162,066 / 23,463).
- **Data variants.** Default 100 × 100 uniform points (Section 3.3). "Stress-complete" (body forces via central finite differences) vs "force-complete" (body forces given). Grid sizes 10×10, 40×40, 160×160, 640×640 with network iii (Fig. 9).
- **FEM data (Section 3.4).** 40 × 40 mesh in COMSOL with bilinear, biquadratic, bicubic, biquartic elements, interpolated to 100 × 100.
- **IGA data (Section 3.5).** C³-continuous isogeometric analysis, 40 × 40, mapped to 100 × 100.
- **Transfer learning (Section 3.6).** Start from net iii trained on μ = 0.5, retrain on μ ∈ {2.0, 1.5, 1.0, 0.1}.
- **Surrogate test (Section 3.7).** Add μ as an input. Train with λ = 1 and μ ∈ {1/4, 2/3, 3/2, 4}. Test on μ ∈ (0, 9).
- **Plasticity (Section 4).** Plate 200 mm × 360 mm with a 100 mm hole, stretched δ = 1 mm, plane strain. True λ = 19.44 GPa, μ = 29.17 GPa, σ_Y = 243.0 MPa. Reference: COMSOL, 13,041 quartic triangles. 2,000 random training points. Nets with 4 layers × 100 neurons. KKT conditions as penalty terms (Eq. 17).

### Results with exact numbers and where
- Linear elasticity: training converged to λ = 1, μ = 0.5 for all four nets (Section 3.3, Fig. 6). Parameters converge much faster than the fields. Deeper nets gave less accurate parameters, which they put down to overfitting.
- Force-complete data gives slightly lower loss than stress-complete (Fig. 5).
- ReLU performs poorly because its derivatives are discontinuous (Fig. 8a). One single net is worse than independent nets (Fig. 8b).
- Even 10 × 10 points identified the parameters well, with more epochs but lower total cost (Fig. 9). Conclusions: "as little as 100 data points" (Section 5).
- Bilinear FEM data performs poorly (bad body-force estimates, Fig. 11). Higher-order FEM and IGA work about as well as the exact solution (Figs. 10, 12).
- Transfer learning: retraining needs "only a few hundred epochs" (Section 3.6, Fig. 13).
- Surrogate: good displacements across μ ∈ (0, 9); stresses less accurate, worst near μ ≈ 0 (near-incompressible) (Section 3.7, Fig. 14). **No error numbers are given in the text**; they're only in the figure.
- Plasticity: identified λ = 18.3 GPa, μ = 27.6 GPa, σ_Y = 243.0 MPa vs true 19.44, 29.17, 243.0 (Section 4.3). Small errors except out-of-plane plastic strain (Fig. 16).

### How they interpreted it
Physics in the loss makes PINNs work with sparse data, good for inversion, fast to retrain, and usable as a surrogate for sensitivity analysis (Abstract, Section 5).

### Limitations
**Theirs (Section 5):** struggles with discontinuous solutions and sharp local gradients. Results become "artificially diffuse where they should be sharp."

**Ones I spot (my points):**
1. All data are **synthetic** and noise-free (exact or FEM). No lab or field data.
2. Simple geometry, continuum, small strains. **No fracture**.
3. Elastic parameters off by about 6% in plasticity (19.44 → 18.3; 29.17 → 27.6; my arithmetic from Section 4.3 values).
4. Surrogate accuracy only shown as a figure, no numbers.
5. No uncertainty on predictions. A PINN gives one answer, not a band.
6. Needs the governing PDE. You have to know the physics in equation form.

### What it means for this project
- It's the main **alternative surrogate** you didn't pick. Your justification: rock cutting in DEM is **fracture-dominated and discontinuous**, which is exactly where the authors say PINNs struggle (Section 5). There's no clean PDE for chip formation between two cutters. And you need an uncertainty band for the 95% interval and EI, which a standard PINN doesn't give.
- Shared idea with your project: **physics knowledge reduces the data you need.** They put it in the loss; you put it in the GP prior mean (CSM). Good line for your lit review.
- The transfer-learning result (Section 3.6) is similar in spirit to multi-fidelity: start from something that already knows roughly the answer.

### Key terms explained
- **Lamé parameters λ, μ:** two elastic constants. μ is the shear modulus.
- **Forward problem:** know parameters, find the fields. **Inverse problem:** know (some) fields, find parameters.
- **Automatic differentiation:** exact derivatives of the network by the chain rule, done by the software.
- **Epoch / batch / patience:** one pass through the data / points per gradient step / how many epochs without improvement before stopping.
- **Transfer learning:** start training from an already trained network.
- **IGA:** FEM-like method using spline (CAD) basis functions, smoother solutions.
- **KKT conditions:** the on/off rules for plasticity (plastic strain ≥ 0, yield function ≤ 0, and their product = 0).
- **Plane strain:** no strain out of the page, used for long bodies. Relevant: your pseudo-2D DEM is a similar simplification.

### 3 likely viva questions
1. *Why not a PINN?* Fracture is discontinuous; the authors themselves report PINNs blur sharp gradients (Section 5). No closed PDE for chipping. I need calibrated uncertainty for EI and the 95% interval.
2. *What did Haghighat et al. show about surrogates?* With μ as an input and only four training values, the PINN predicted displacements well across μ ∈ (0, 9), stresses less so near μ ≈ 0 (Section 3.7, Fig. 14).
3. *Is there anything from PINNs in your method?* The idea that physics cuts the data you need. I use CSM as the GP prior mean instead of a physics loss term.

---

## Paper 3. De Marco and Narbaev (2021): cost and schedule factors in tunnel megaprojects

### Background and aim
Megaprojects often miss cost and time targets. Little research looks at tunnel megaprojects specifically (Section 1). Aim: find which project, technical and governance factors relate to cost overrun and schedule delay in tunnel transport megaprojects (Abstract).

### Data and method (in detail)
- **Scope.** Rail and road tunnel projects worldwide, completed in the last 20 years, budget > US$500 million (Section 2.1).
- **Two-stage collection.** Stage 1: secondary sources (web databases, reports, World Tunnel Congress 2017) → 54 projects. Stage 2: a 50-question survey sent by TELT (promoter of the Turin–Lyon tunnel and main sponsor) to each project's promoter (Section 2.1).
- **Response.** 42 of 54 returned (78%). **39 projects** with complete, consistent data used (Section 2.1).
- **Definitions.** Cost overrun = (final − budget)/budget. Schedule delay = (actual − planned duration)/planned (Sections 2.1, 2.2).
- **Variables.** Project (type, region, dates, budget, duration), technical (lengths, diameter, slopes, TBM details: Table 2), governance (delivery system, financing, payment, O&M).
- **Statistics (Section 2.2).** One-way ANOVA and simple linear regression. Significance threshold **p < 0.1** (< 0.01 strong, 0.01–0.05 significant, 0.05–0.1 weak). Levene test for equal variances, Kolmogorov–Smirnov for normality. If assumptions fail: Mann–Whitney or Kruskal–Wallis. SPSS.

### Results with exact numbers and where
- **Headline (Table 1):** cost overrun mean **27%** (SD 31%, min −3%, max 132%). Schedule delay mean **34%** (SD 29%, min 0%, max 100%). Average delay about **1.6 years** (Section 2.3). Scheduled duration mean 7.1 years. Approval period mean 7.83 years (max 25). Budget mean €3.37 bn (0.5–9.61). Capex per km mean €53.2 m/km.
- They note this matches Flyvbjerg et al.'s 34% average cost overrun for tunnels and bridges (Section 2.3).
- **TBM numbers (Table 2):** TBM excavation portion mean 65% (SD 35). TBM average speed mean **16.75 m/day** (8–26). Traditional excavation speed mean 4.7 m/day (3.7–6). TBM diameter mean 9.2 m.
- **Rail vs other (Table 3):** schedule delay 0.242 vs 0.432, p = 0.098 (weak). Cost not significant (p = 0.246).
- **Region (Table 4):** not significant (delay p = 0.438, cost p = 0.19).
- **Approval year vs cost overrun (Table 5):** R² = 0.2, F = 5.496, p = 0.028, slope −0.008. Newer projects overrun less.
- **Estimated duration vs cost overrun (Table 6):** R² = 0.24, p = 0.019. Longer planned projects overrun more.
- **Budget:** no significant effect, though projects > €4 bn had a higher average overrun (Section 3.1.4).
- **Technical vs cost overrun (Table 7), significant ones:** tunnel length R² 0.393, p 0.001; total tube length R² 0.376, p 0.002; cross-passages R² 0.517, p 0.002; TBM length R² 0.712, p 0.001; TBM average speed R² 0.425, p 0.016; excavated rock weight R² 0.893, p 0.000.
- **Technical vs schedule delay (Table 8):** only infrastructure length significant, R² 0.399, p 0.007, slope −0.005.
- **Governance:** financing not significant (Table 9, p 0.904 delay, 0.885 cost). Separate design (DBB) vs integrated (DB) cost overrun 0.364 vs 0.153, **p = 0.091** (weak); delay not significant (Table 10). O&M entity not significant (Table 11).

### How they interpreted it
Size and complexity drive overruns. Tunnel length, tube length, cross-passages and the delivery system matter most for cost; infrastructure length for schedule (Conclusion). Traditional DBB contracts likely cause more cost overrun than integrated DB. Governance mostly doesn't show up. They recommend design choices at feasibility stage to cut size and complexity (Section 3.1.5, Section 4).

### Limitations
**Theirs:** small sample, so not "complete statistical significance" (Section 2.2). Governance analysis is high-level across very different legal and political settings (Section 3.2.4). Only megaprojects (Section 4).

**Ones I spot (my points):**
1. **n is much smaller than 39 in most tests.** Table 3 has 26 projects for each variable; Table 10 has 21–22; Table 5 df2 = 22 means about 24 projects.
2. **Many tests at a loose p < 0.1.** About 36 regressions in Tables 7–8 alone. At p < 0.1 you'd expect about 3–4 "significant" ones by pure chance.
3. **Unexplained results.** TBM length (R² 0.712), TBM average speed (R² 0.425) and excavated rock weight (R² 0.893) are significant in Table 7 but **not discussed in the text**. A positive slope for TBM speed vs cost overrun (0.008) is odd and needs care.
4. **Text error:** Section 3.1.3 says "the high R²" for R² = 0.2, which is low.
5. Simple one-variable regressions. Length, budget and duration are correlated, so it can't separate their effects.
6. Self-reported survey data from promoters, sent via a sponsor with a stake (TELT).
7. Correlation, not cause.
8. **No result links cutter design or excavation rate to cost directly.**

### What it means for this project
- Use it for **motivation numbers**: mean cost overrun 27% and schedule delay 34% (about 1.6 years) for 39 tunnel megaprojects (Table 1, Section 2.3). TBM mean advance 16.75 m/day (Table 2).
- Be honest in the motivation section: their drivers are **size, complexity and contract type**. They don't show cutter spacing affects overruns. So your argument has to be the indirect chain: better cutter layout → lower specific energy → better advance rate and less wear → less time-related cost. That chain is reasoned, not proven by this paper.
- Don't cite the "TBM speed" regression as evidence that faster TBMs reduce overrun. The slope is positive and the authors don't interpret it.

### Key terms explained
- **Megaproject:** here, budget > US$500 m.
- **Cost overrun / schedule delay:** % above original budget / planned duration.
- **DBB vs DB:** Design-Bid-Build (design and construction contracted separately) vs Design-Build (one contract for both).
- **SPV / BOT / PPP:** special purpose company / build-operate-transfer / public-private partnership.
- **Cross-passage:** short tunnel linking two parallel tubes.
- **Homoscedasticity:** groups have similar spread.

### 3 likely viva questions
1. *Where does your "tunnels are over budget" claim come from?* De Marco and Narbaev, 39 tunnel megaprojects: mean cost overrun 27%, mean delay 34% (Table 1).
2. *Does that paper show cutter design causes overruns?* No. It finds size, complexity and contract type. My link is indirect through advance rate and wear, and I say so.
3. *How strong is their evidence?* Weak to moderate. Small n (often 21–26 per test), loose p < 0.1, many tests, single-variable regressions.

---

## Paper 4. Paraskevopoulou and Boutsis (2020): cost overruns and ground investigation

### Background and aim
Tunnels rarely hit budget, often because of poor ground investigation (GI) (Abstract). Aim: test how much GI spending affects cost overruns using two case studies, the Channel Tunnel (UK–France) and the Olmos Tunnel (Peru), using Clayton's GI vs overrun relationship (Abstract, Section 1).

### Data and method (in detail)
- **Uncertainty framing (Section 2.1).** Aleatory (natural randomness, e.g. spatial variability) vs epistemic (lack of knowledge). Three types: site characterisation, parameter, model uncertainty.
- **Context table (Table 1).** Cost overruns from Flyvbjerg [4] plus N.J. Brooks, e.g. Channel Tunnel 80%, Boston Big Dig 220%, Furka Base Tunnel 300%.
- **Channel Tunnel data (Section 3.2).** Published cost data mainly from Genus [49] (Table 4), for 1987 (tender), 1990, 1994 (completion), 1998 (4 years into operation). Three cost types: Tunnel Cost (TuC), Construction Cost (CC), Total Cost (ToC). Adjusted to 2019 prices using a Bank of England index; average inflation 1987–2019 taken as 3.3% (Section 3.2, Eqs. 5–6).
- **GI history (Section 3.1).** 116 marine and 70 land boreholes, 4,000 km of geophysics over ~100 years. Campaigns in Table 2.
- **Clayton relation (Section 3.3).** From 51 case studies [57]. Mean trend: Cost overrun = −8.69 ln(GI cost) + 27.55 (Eq. 7). Upper bound: Cost overrun = 108.4 e^(−0.29·GI cost) (Eq. 8). GI cost as % of budget.
- **Olmos (Section 4).** A 3 km section. As-built data from van der Pouw Kraan [11]. Nine geotechnical units (GUs), mostly diorite with a fault zone (Fig. 12). Parameters in Table 9 (e.g. intact UCS 50–150 MPa, GSI 15–85, k0 0.9–2). 2D numerical analysis in RS2 (generalised Hoek–Brown, plastic) and wedge analysis in Unwedge. 10 m diameter horseshoe, assumed drill and blast, no groundwater, max three joint sets in RS2. Support pressures from Hoek–Marinos type calculations for 30 mm closure (Section 4.2, Table 10). Costs from Spon's 2020 price book (e.g. excavation £177.35/m³, rock bolts £34.56/m, shotcrete £37.41/m², Section 4.3). Then compare the as-built "true" cost with two cheaper GI scenarios: Scenario I with 5 GUs (3 boreholes) and Scenario II with 7 GUs (5 boreholes), assuming about £1 m per ~1 km borehole.

### Results with exact numbers and where
**Channel Tunnel**
- Nominal overruns 1987 → final: **ToC 78%, CC 66%, TuC 77%** (Abstract, Table 4, Section 3.3).
- Table 4 values (£m): Tunnel cost 1,814 → 3,212; total construction 4,263 → 7,078; Total cost 7,029 → 12,554.
- Adjusted to 2019 prices: **ToC 13%, CC 17%, TuC 26%** (Table 7, Section 3.3). So a large part of the nominal overrun is inflation.
- Tunnel cost increase 1987 → 1994 about £1.4 bn, put down to unforeseen ground (Section 3.3).
- GI cost: 4th campaign £17 m; all campaigns estimated about £80 m (marine borehole £0.5 m, land £20,000, geophysics £20 m) (Section 3.3).
- GI share, 1987 prices: overall GI = 1.13% of CC, 1.87% of ToC, 4.4% of TuC (Fig. 10b, Section 3.3).
- Excavation: 96.5% by TBM, rest by NATM (Table 6). 150,869 m total; 8,167,243 m³ excavated. £22,052/m (1994), £43,500/m (2019). £393/m³ (1994), £776/m³ (2019). UK average CC per length about £32,000/m (Section 3.3).
- Design assumed wet, faulted ground on only 5% of the drive (Section 3.1). Worst ground at chainages 20.28–23.75 km and 27.3–28.4 km.
- Clayton: GI of about 1% or less links to overruns over 77%; optimum GI 5–6% gives overrun under 10% (Section 3.3, Fig. 11). Mean trend at 1.87% GI gives about 22% overrun.
- Table 8 (estimated CC overrun vs GI %): 1.87% → 66%; 2% → 60%; 3% → 45%; 4% → 34%; 5% → 25%; 6% → 18%; 7% → 14%; 11% → 8%.
- Table 14: GI at 2.14% → CC overrun 58.27%, saving £661 m (or £330 m without inflation; overrun without inflation 11% vs 17%). Based on TML's claim that extra GI would have cost about £15 m (1987) = £43 m (2019) (Section 5).

**Olmos Tunnel**
- As-built excavation and support cost for the 3 km section: **£105,159,915.80** (Table 11).
- Full GI (one borehole per GU) estimated ≥ £9 m, about 8.5% of excavation-plus-support and 4.28% of an assumed CC of £150 m (Section 4.3).
- Scenario I (5 GUs, 3 boreholes, GI £3 m = 2% of CC): cost £90,761,589, shortfall £14,398,326.8, i.e. **9.59% of CC** (15.86% of excavation and support).
- Scenario II (7 GUs, 5 boreholes, GI £5 m = 3.33% of CC): cost £95,167,735.4, shortfall £9,992,180.4, i.e. **6.66% of CC** (10.49%).
- With 2% inflation over 3 years: CC £107,263,114.1; overruns **18.18%** (I) and **12.7%** (II) (Section 4.3).
- Numerical results per GU, e.g. max displacements 27 mm (GU2), 55 mm (GU3), 78 mm (GU6), 13 mm (GU8) (Section 4.1.1).

### How they interpreted it
GI is one of the main factors in tunnel cost. Even the Channel Tunnel, very heavily investigated, overran, but its surprises were limited and "mainly unforeseeable" (Section 5). More GI would have cut overruns in both cases. Industry should share cost data (Section 6).

### Limitations
**Theirs:** support choices are indicative and worst-case, so costs may be overestimated (Section 4.3). RS2 limited to three joint sets (Section 4.1). Industry won't share detailed cost data (Section 6). Comparisons with UK benchmarks are limited by size differences (Section 3.3).

**Ones I spot (my points):**
1. **Inconsistent numbers.** Section 3.3 says the Channel "ToC overrun is estimated to be 66%" on Fig. 11, but 66% is the CC overrun. GI of 1.87% is called a share of ToC in Fig. 10b text but used against CC in Table 8 and Table 14.
2. **Formula errors.** Eqs. 2–4 compute (old × 100)/new, which is a ratio, not an overrun. Eq. 6 uses an exponent 0.1 for a 32-year span, which can't give an annual rate.
3. **Table 7 is garbled.** The CC and TuC rows have "5" and "6" in price columns.
4. **Conclusion mismatch.** Abstract says Olmos overruns 9.6% and 6.7% (of CC); Section 6 says "13–18% cost overrun of the ToC". Channel described as "13%" in Section 6 (that's the 2019-adjusted ToC).
5. **Saving claim doesn't add up.** Section 5 says £2 m more GI saves "around £12 million". The two scenario shortfalls differ by about £4.4 m (14.40 − 9.99). Treat the £12 m with caution.
6. **Olmos "overrun" is modelled, not real.** It's the gap between two of the authors' own cost estimates, not a recorded overrun. Olmos was mostly TBM-bored (Section 4) but costed as drill and blast.
7. Clayton's curve is a fit to 51 older cases; projecting it to the Channel Tunnel is extrapolation.
8. Only two case studies, no statistics.

### What it means for this project
- **Motivation:** tunnels overrun and a big driver is ground uncertainty. Good, citable numbers: Channel Tunnel nominal ToC overrun 78% (Table 4) but 13% after 2019 adjustment (Table 7). Use both and say which.
- **Uncertainty theme.** Their aleatory vs epistemic split maps straight onto your project:
  - aleatory = particle packing randomness in DEM → you handle with **seeds** in the run matrix;
  - parameter uncertainty = calibrated micro-parameters → your calibration on UCS/BTS/E;
  - model uncertainty = pseudo-2D DEM vs reality → your **validation** against LCM data;
  - epistemic uncertainty about the SE curve = GP band, which shrinks as you add runs (EI).
- **Granite link.** Olmos rock is diorite, UCS 50–150 MPa (Table 9). Similar hard crystalline rock family, but not granite. Don't swap their values in.
- It doesn't discuss cutters, spacing or specific energy at all. Keep the citation to motivation and uncertainty.

### Key terms explained
- **Ground investigation (GI):** boreholes, lab tests and geophysics before construction.
- **TuC / CC / ToC:** tunnel works / all construction / everything incl. finance.
- **Aleatory vs epistemic:** randomness you can't remove vs ignorance you can reduce with more data.
- **GSI:** Geological Strength Index, a rating of rock mass quality.
- **Hoek–Brown criterion:** strength rule for rock masses.
- **k0:** horizontal / vertical in-situ stress ratio.
- **NATM:** sequential excavation with sprayed concrete support.
- **Case Based Reasoning:** learning from similar past cases.

### 3 likely viva questions
1. *Isn't the Channel Tunnel 80% overrun misleading?* Partly. Nominal ToC 78%, but 13% in 2019 prices (Tables 4 and 7). Inflation explains much of it. I quote both.
2. *How does uncertainty in that paper relate to your work?* Aleatory vs epistemic. My seeds cover aleatory packing variation. The GP interval covers epistemic uncertainty in the SE curve, and EI targets runs that reduce it.
3. *Does more ground investigation remove overruns?* No. Channel Tunnel was heavily investigated and still hit unforeseen ground (Section 3.1, Section 5). Clayton's trend suggests overruns drop with more GI but don't vanish.

---

## Part 5. Pulling it together

| Paper | Use it for | Don't use it for |
|---|---|---|
| Long 2023 | GP in TBM context, prior→update, mean + 95% band | EI, optimisation, multi-fidelity, granite |
| Haghighat 2021 | Physics-informed surrogate as alternative; physics cuts data needs | Fracture/DEM; uncertainty bands |
| De Marco 2021 | Motivation: 27% cost, 34% delay, 39 tunnels | Claiming cutter design drives overruns |
| Paraskevopoulou 2020 | Motivation: ground uncertainty → overruns; aleatory vs epistemic | Anything about cutters or SE |

**Gaps you should state honestly:**
- None of the four uses expected improvement or multi-fidelity GPs. You need a separate source for those.
- None links cutter spacing directly to project cost or schedule.
- None reports interval coverage. Make it part of your validation.

**Quick check questions for yourself:**
1. In Long et al.'s Eq. (6), which term would you replace with the CSM prediction?
2. If your GP's 95% band only contains 70% of held-out DEM results, what does that tell you, and what would you change first?
