# sim/packing2d.py - make a dense single-layer packing and save it for every test to reuse.
# SKELETON: makeCloud gives a LOOSE cloud, so this compacts it with frictionless walls
# before saving. Lines marked CHECK are the likeliest to need fixing.
# Run:  PARAMS=params/pack_example.json yade -n -x sim/packing2d.py
#       (and params/pack_block_example.json for the bigger cutting block)
import json, os
from yade import pack, utils

P = json.load(open(os.environ["PARAMS"]))
W, H, r = P["W"], P["H"], P["r_mean"]

grain = O.materials.append(FrictMat(young=1e9, poisson=0.3, frictionAngle=0.0, density=2650))
sp = pack.SpherePack()
sp.makeCloud((0, 0, 0), (W, 2.0 * H, 0), rMean=r, rRelFuzz=P["r_fuzz"], seed=P["seed"])  # z-min = z-max: one layer
sp.toSimulation(material=grain)
for b in O.bodies:
    b.state.blockedDOFs = "zXY"

def quad(p0, p1, dz):
    """Two facets forming a strip from p0 to p1 (x, y), extruded +-dz in z."""
    a, b2, c, d = (p0[0], p0[1], -dz), (p1[0], p1[1], -dz), (p1[0], p1[1], dz), (p0[0], p0[1], dz)
    return [utils.facet([a, b2, c], material=grain), utils.facet([a, c, d], material=grain)]

dz = 3 * r
O.bodies.append(quad((0, -r), (0, 2.2 * H), dz))            # left wall
O.bodies.append(quad((W, -r), (W, 2.2 * H), dz))            # right wall
O.bodies.append(quad((-r, 0), (W + r, 0), dz))              # base
top = O.bodies.append(quad((-r, 2.05 * H), (W + r, 2.05 * H), dz))

O.engines = [
    ForceResetter(),
    InsertionSortCollider([Bo1_Sphere_Aabb(), Bo1_Facet_Aabb()]),
    InteractionLoop([Ig2_Sphere_Sphere_ScGeom(), Ig2_Facet_Sphere_ScGeom()],
                    [Ip2_FrictMat_FrictMat_FrictPhys()],
                    [Law2_ScGeom_FrictPhys_CundallStrack()]),
    TranslationEngine(ids=top, translationAxis=(0, -1, 0), velocity=P["compact_speed"], label="press"),
    NewtonIntegrator(damping=0.6),
    PyRunner(command="check()", iterPeriod=500),
]
O.dt = 0.5 * utils.PWaveTimeStep()
area = W * 2 * r

def check():
    p = abs(sum(O.forces.f(i)[1] for i in top)) / area
    if p > P["target_pressure"]:          # dense enough: stop pushing, let it settle
        press.velocity = 0.0
        if utils.unbalancedForce() < 0.01:                                     # CHECK
            O.pause()

O.run(P["max_steps"], True)
out = pack.SpherePack()
out.fromSimulation()                                                           # CHECK
out.save(P["out"])
print("saved", len(out), "spheres to", P["out"])
