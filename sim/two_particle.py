# sim/two_particle.py - code verification: pull ONE bond apart and check when it breaks.
# Skeleton from documented YADE API names. NOT yet run: expect to debug it. CHECK = verify in the docs.
# Run:  yade -n -x sim/two_particle.py
# Expected: the bond breaks when the pulling force reaches tensileStrength * pi * r^2.
import math
from yade import utils

r, tensile, cohesion = 0.0012, 9e6, 60e6
mat = O.materials.append(JCFpmMat(young=30e9, poisson=0.3, frictionAngle=math.radians(30), density=2650,
                                  tensileStrength=tensile, cohesion=cohesion, type=1))
a = O.bodies.append(utils.sphere((0, 0, 0), r, material=mat, fixed=True))
b = O.bodies.append(utils.sphere((2 * r, 0, 0), r, material=mat, fixed=True))   # just touching

peak = [0.0]
def record():
    f = abs(O.forces.f(a)[0])                 # force on the fixed sphere along the pull direction
    peak[0] = max(peak[0], f)
    i = O.interactions.has(a, b) and O.interactions[a, b]
    if O.iter > 10 and (not i or not i.isReal or i.phys.isBroken):   # CHECK attribute names
        expected = tensile * math.pi * r ** 2
        print(f"bond broke at iter {O.iter}: peak force {peak[0]:.3f} N, expected {expected:.3f} N, "
              f"difference {100 * (peak[0] - expected) / expected:+.1f}%")
        O.pause()

O.engines = [
    ForceResetter(),
    InsertionSortCollider([Bo1_Sphere_Aabb()]),
    InteractionLoop([Ig2_Sphere_Sphere_ScGeom()],
                    [Ip2_JCFpmMat_JCFpmMat_JCFpmPhys(cohesiveTresholdIteration=1)],
                    [Law2_ScGeom_JCFpmPhys_JointedCohesiveFrictionalPM(recordCracks=False)]),
    NewtonIntegrator(damping=0.4),
    PyRunner(command="record()", iterPeriod=1),
]
O.dt = 0.1 * utils.PWaveTimeStep()
O.step()                                      # creates the bond while the spheres are at rest
O.bodies[b].state.vel = (1e-4, 0, 0)          # a fixed body keeps the velocity you give it  # CHECK
O.run(2000000, True)
# For the shear check: set vel = (0, 1e-4, 0) and expect cohesion * pi * r^2 (no normal force, so no friction part).
