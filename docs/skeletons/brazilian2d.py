# sim/brazilian2d.py - pseudo-2D Brazilian test with JCFpm.
# SKELETON: same engines as ucs2d.py; only the specimen shape and the result change.
# Run:  PARAMS=params/calib_example.json yade -n -x sim/brazilian2d.py
import json, os, math
from yade import pack, plot, utils

P = json.load(open(os.environ["PARAMS"]))
D, key, intR = P["bts_D"], P.get("key", "bts"), P["interaction_range"]

rock = O.materials.append(JCFpmMat(type=1, young=P["young"], poisson=P["poisson"],
        frictionAngle=radians(P["friction_deg"]), density=P["density"],
        tensileStrength=P["tensile"], cohesion=P["cohesion"],
        residualFrictionAngle=radians(P["res_friction_deg"])))
steel = O.materials.append(FrictMat(young=200e9, poisson=0.3, frictionAngle=0.0, density=7800))

sp = pack.SpherePack()
sp.load(P["packing_file"])                                                    # CHECK
sp.toSimulation(material=rock)
cx = cy = D / 2
for b in list(O.bodies):                          # keep a disc of diameter D
    if (b.state.pos[0] - cx) ** 2 + (b.state.pos[1] - cy) ** 2 > (D / 2) ** 2:
        O.bodies.erase(b.id)                                                  # CHECK
spheres = [b for b in O.bodies if isinstance(b.shape, Sphere)]
for b in spheres:
    b.state.blockedDOFs = "zXY"
r = max(b.shape.radius for b in spheres)

def plate(y, x0, x1, dz):
    a, b2, c, d = (x0, y, -dz), (x1, y, -dz), (x1, y, dz), (x0, y, dz)
    return [utils.facet([a, b2, c], material=steel), utils.facet([a, c, d], material=steel)]

bottom = O.bodies.append(plate(min(b.state.pos[1] - b.shape.radius for b in spheres), -D, 2 * D, 3 * r))
top = O.bodies.append(plate(max(b.state.pos[1] + b.shape.radius for b in spheres), -D, 2 * D, 3 * r))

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

t = 2 * P["r_mean"]                               # layer thickness, same assumption as ucs2d.py

def record():
    F = abs(sum(O.forces.f(i)[1] for i in bottom))
    plot.addData(i=O.iter, F=F, nT=law.nbTensCracks, nS=law.nbShearCracks)
    f = plot.data["F"]
    if len(f) > 50 and f[-1] < 0.5 * max(f):
        O.pause()                                                              # CHECK

O.step()
bo1.aabbEnlargeFactor = -1.0
ig2.interactionDetectionFactor = -1.0
O.run(P["max_steps"], True)

plot.saveDataTxt("results/" + key + "_bts.txt.gz")
sigma_t = 2 * max(plot.data["F"]) / (math.pi * D * t)     # Brazilian tensile strength
with open("results/calib.csv", "a") as f:
    f.write(f"{key},bts,{P['young']},{P['tensile']},{P['cohesion']},{intR},{sigma_t:.4e}\n")
print("Brazilian tensile strength (Pa):", sigma_t)
