# sim/cut2d.py - two disc-cutter tips indenting a pseudo-2D granite block in sequence.
# SKELETON: built from documented YADE APIs but NOT yet run. Expect to debug it
# in Phase 3. Lines marked CHECK are the likeliest to need fixing.
#
#   Stage 1 (cutter 1, once per penetration and seed; saves a checkpoint):
#     PARAMS=runs/p6_seed1.json STAGE=1 yade -n -x sim/cut2d.py
#   Stage 2 (cutter 2, once per spacing; branches from the checkpoint):
#     PARAMS=runs/p6_s60_seed1.json STAGE=2 yade -n -x sim/cut2d.py
#   First try: PARAMS=params/cut_example.json STAGE=1 yade -n -x sim/cut2d.py
import json, os, math
import numpy as np
from yade import pack, plot, utils

P = json.load(open(os.environ["PARAMS"]))
STAGE = int(os.environ.get("STAGE", "1"))
key, intR = P["key"], P["interaction_range"]
W, H, r = P["block_W"], P["block_H"], P["r_mean"]
dz = 3 * r

def quad(p0, p1, mat):
    a, b2, c, d = (p0[0], p0[1], -dz), (p1[0], p1[1], -dz), (p1[0], p1[1], dz), (p0[0], p0[1], dz)
    return [utils.facet([a, b2, c], material=mat), utils.facet([a, c, d], material=mat)]

def tip(xc, y_bottom, mat):
    """Cutter tip as rigid facets: flat bottom of width T plus two flanks."""
    T, h, ang = P["tip_T"], P["tip_height"], math.radians(P["flank_deg"])
    w = T / 2 + h * math.tan(ang)
    pts = [(xc - w, y_bottom + h), (xc - T / 2, y_bottom), (xc + T / 2, y_bottom), (xc + w, y_bottom + h)]
    out = []
    for p0, p1 in zip(pts[:-1], pts[1:]):
        out += quad(p0, p1, mat)
    return out

def components():
    """Union-find over intact cohesive bonds -> list of sets of sphere ids."""
    ids = [b.id for b in O.bodies if b and isinstance(b.shape, Sphere)]
    par = {i: i for i in ids}
    def root(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for i in O.interactions:
        if isinstance(i.phys, JCFpmPhys) and i.phys.isCohesive and i.id1 in par and i.id2 in par:
            par[root(i.id1)] = root(i.id2)
    groups = {}
    for i in ids:
        groups.setdefault(root(i), set()).add(i)
    return sorted(groups.values(), key=len, reverse=True)

def removed_area(groups):
    return sum(math.pi * O.bodies[i].shape.radius ** 2 for g in groups[1:] for i in g)

def record():
    F = abs(sum(O.forces.f(i)[1] for i in cutter))
    depth = y_start - O.bodies[cutter[0]].state.pos[1]
    plot.addData(i=O.iter, depth=depth, F=F, nT=law.nbTensCracks, nS=law.nbShearCracks)
    if press.translationAxis[1] < 0 and depth >= P["p"]:      # reached p: withdraw
        press.translationAxis = (0, 1, 0)
    elif press.translationAxis[1] > 0 and depth <= -2 * r:    # clear of the surface: stop
        O.pause()                                                              # CHECK

if STAGE == 1:
    rock = O.materials.append(JCFpmMat(type=1, young=P["young"], poisson=P["poisson"],
            frictionAngle=radians(P["friction_deg"]), density=P["density"],
            tensileStrength=P["tensile"], cohesion=P["cohesion"],
            residualFrictionAngle=radians(P["res_friction_deg"])))
    smooth = O.materials.append(FrictMat(young=200e9, poisson=0.3, frictionAngle=0.0, density=7800))
    sp = pack.SpherePack(); sp.load(P["packing_file"]); sp.toSimulation(material=rock)  # CHECK
    for b in list(O.bodies):
        if b.state.pos[0] > W or b.state.pos[1] > H:
            O.bodies.erase(b.id)                                                # CHECK
    for b in O.bodies:
        b.state.blockedDOFs = "zXY"
    surface = max(b.state.pos[1] + b.shape.radius for b in O.bodies)
    O.bodies.append(quad((-r, 0), (W + r, 0), smooth))            # fixed base
    O.bodies.append(quad((0, -r), (0, 1.5 * H), smooth))          # roller side (frictionless)
    O.bodies.append(quad((W, -r), (W, 1.5 * H), smooth))          # roller side (frictionless)
    cutter = O.bodies.append(tip(P["x1"], surface + r, smooth))
    O.engines = [
        ForceResetter(),
        InsertionSortCollider([Bo1_Sphere_Aabb(aabbEnlargeFactor=intR, label="bo1"), Bo1_Facet_Aabb()]),
        InteractionLoop(
            [Ig2_Sphere_Sphere_ScGeom(interactionDetectionFactor=intR, label="ig2"), Ig2_Facet_Sphere_ScGeom()],
            [Ip2_FrictMat_FrictMat_FrictPhys(), Ip2_JCFpmMat_JCFpmMat_JCFpmPhys(cohesiveTresholdIteration=1)],
            [Law2_ScGeom_JCFpmPhys_JointedCohesiveFrictionalPM(recordCracks=True, Key=key, label="law"),
             Law2_ScGeom_FrictPhys_CundallStrack()]),
        GlobalStiffnessTimeStepper(timestepSafetyCoefficient=0.5, defaultDt=0.1 * utils.PWaveTimeStep()),
        TranslationEngine(ids=cutter, translationAxis=(0, -1, 0), velocity=P["cutter_speed"], label="press"),
        NewtonIntegrator(damping=P["damping"]),
        PyRunner(command="record()", iterPeriod=200, initRun=True),
    ]
    O.trackEnergy = True
    y_start = O.bodies[cutter[0]].state.pos[1] - r                 # tip starts just above the surface
    O.step()
    bo1.aabbEnlargeFactor = -1.0
    ig2.interactionDetectionFactor = -1.0
    O.run(P["max_steps"], True)
    plot.saveDataTxt("results/" + key + "_cutter1.txt.gz")
    groups = components()
    for g in groups[1:]:                       # clear cutter 1's debris, like the cutterhead does
        for i in g:
            O.bodies.erase(i)                                                   # CHECK
    O.save(P["checkpoint"])                    # every spacing branches from this state
    print("cutter 1 done; checkpoint saved")

else:
    O.load(P["checkpoint"])                                                     # CHECK labels restored
    smooth = [m for m in O.materials if isinstance(m, FrictMat) and not isinstance(m, JCFpmMat)][0]
    surface = max(b.state.pos[1] + b.shape.radius for b in O.bodies if isinstance(b.shape, Sphere))
    cutter = O.bodies.append(tip(P["x1"] + P["s"], surface + r, smooth))
    press.ids = cutter                                                          # CHECK
    press.translationAxis = (0, -1, 0)
    plot.reset()                                                                # CHECK
    y_start = O.bodies[cutter[0]].state.pos[1] - r
    n0 = len(components()[0])
    O.run(P["max_steps"], True)
    plot.saveDataTxt("results/" + key + "_cutter2.txt.gz")
    d, F = np.array(plot.data["depth"]), np.array(plot.data["F"])
    down = np.arange(len(d)) <= np.argmax(d)                     # loading branch only
    trap = getattr(np, "trapezoid", None) or np.trapz           # numpy 1.x or 2.x
    work = float(trap(F[down], d[down]))                         # J, for this layer
    area = removed_area(components())                            # m^2 removed by cutter 2
    thickness = 2 * r
    se = work / (area * thickness) if area > 0 else float("nan")  # J/m^3 = Pa
    with open("results/results.csv", "a") as f:
        f.write(f"{key},{P['p']},{P['s']},{P['seed']},{work:.5e},{area:.5e},{se:.5e},{F.max():.5e}\n")
    print("SE (MJ/m^3):", se / 1e6)
