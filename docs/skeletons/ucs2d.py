# sim/ucs2d.py - pseudo-2D uniaxial compression test with JCFpm.
# SKELETON: every API name appears in the yade-dem.org docs, but this exact
# script has not been run. Lines marked CHECK are the likeliest to need fixing.
# Run:  PARAMS=params/calib_example.json yade -n -x sim/ucs2d.py
# Units: SI (m, kg, s, Pa).
import json, os
from yade import pack, plot, utils

P = json.load(open(os.environ["PARAMS"]))
W, H, key = P["ucs_W"], P["ucs_H"], P.get("key", "ucs")
intR = P["interaction_range"]

rock = O.materials.append(JCFpmMat(type=1, young=P["young"], poisson=P["poisson"],
        frictionAngle=radians(P["friction_deg"]), density=P["density"],
        tensileStrength=P["tensile"], cohesion=P["cohesion"],
        residualFrictionAngle=radians(P["res_friction_deg"])))
steel = O.materials.append(FrictMat(young=200e9, poisson=0.3, frictionAngle=0.0, density=7800))

# 1. Spheres: load the dense packing from packing2d.py, keep a W x H window   # CHECK
sp = pack.SpherePack()
sp.load(P["packing_file"])
sp.toSimulation(material=rock)
for b in list(O.bodies):
    if b.state.pos[0] > W or b.state.pos[1] > H:
        O.bodies.erase(b.id)                                                  # CHECK
spheres = [b for b in O.bodies if isinstance(b.shape, Sphere)]
for b in spheres:
    b.state.blockedDOFs = "zXY"          # move in x-y only, spin about z only
r = max(b.shape.radius for b in spheres)

# 2. Rigid platens: two triangles each, spanning the layer in z
def plate(y, x0, x1, dz):
    a, b2, c, d = (x0, y, -dz), (x1, y, -dz), (x1, y, dz), (x0, y, dz)
    return [utils.facet([a, b2, c], material=steel), utils.facet([a, c, d], material=steel)]

ybot = min(b.state.pos[1] - b.shape.radius for b in spheres)
ytop = max(b.state.pos[1] + b.shape.radius for b in spheres)
bottom = O.bodies.append(plate(ybot, -W, 2 * W, 3 * r))
top = O.bodies.append(plate(ytop, -W, 2 * W, 3 * r))

O.engines = [
    ForceResetter(),
    InsertionSortCollider([Bo1_Sphere_Aabb(aabbEnlargeFactor=intR, label="bo1"), Bo1_Facet_Aabb()]),
    InteractionLoop(
        [Ig2_Sphere_Sphere_ScGeom(interactionDetectionFactor=intR, label="ig2"), Ig2_Facet_Sphere_ScGeom()],
        [Ip2_FrictMat_FrictMat_FrictPhys(), Ip2_JCFpmMat_JCFpmMat_JCFpmPhys(cohesiveTresholdIteration=1)],
        [Law2_ScGeom_JCFpmPhys_JointedCohesiveFrictionalPM(recordCracks=True, Key=key, label="law"),
         Law2_ScGeom_FrictPhys_CundallStrack()]),
    GlobalStiffnessTimeStepper(timestepSafetyCoefficient=0.5, defaultDt=0.1 * utils.PWaveTimeStep()),
    TranslationEngine(ids=top, translationAxis=(0, -1, 0), velocity=P["platen_speed"], label="press"),
    NewtonIntegrator(damping=P["damping"]),
    PyRunner(command="record()", iterPeriod=200, initRun=True),
]

thickness = 2 * P["r_mean"]          # pseudo-2D layer thickness (state this assumption)
area = W * thickness

def record():
    F = abs(sum(O.forces.f(i)[1] for i in bottom))
    plot.addData(i=O.iter, strain=P["platen_speed"] * O.time / H, stress=F / area,
                 nT=law.nbTensCracks, nS=law.nbShearCracks)
    s = plot.data["stress"]
    if len(s) > 50 and s[-1] < 0.5 * max(s):     # well past the peak: stop
        O.pause()                                                              # CHECK

O.trackEnergy = True
O.step()                                         # bonds form at the enlarged range
bo1.aabbEnlargeFactor = -1.0                     # then back to strict contact detection
ig2.interactionDetectionFactor = -1.0
O.run(P["max_steps"], True)                      # wait=True so -x doesn't exit early

plot.saveDataTxt("results/" + key + "_ucs.txt.gz")
peak = max(plot.data["stress"])
with open("results/calib.csv", "a") as f:
    f.write(f"{key},ucs,{P['young']},{P['tensile']},{P['cohesion']},{intR},{peak:.4e}\n")
print("UCS (Pa):", peak)
