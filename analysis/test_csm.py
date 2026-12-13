import math
from csm import contact_angle, base_pressure, forces, specific_energy

# Hand calculation for p = 6 mm, s = 60 mm (done on paper first):
#   phi = arccos(210/216) = 0.2364 rad ; P0 = 260.5 MPa ; Ft = 155.1 kN

def test_matches_hand_calculation():
    assert math.isclose(contact_angle(6), 0.2364, rel_tol=0.01)
    assert math.isclose(base_pressure(60, 6), 260.5, rel_tol=0.01)
    assert math.isclose(forces(60, 6)[0] / 1e3, 155.1, rel_tol=0.01)

def test_force_split_is_consistent():
    Ft, Fn, Fr = forces(60, 6)
    assert math.isclose(Ft**2, Fn**2 + Fr**2, rel_tol=1e-9)

def test_se_keeps_falling_with_spacing():
    # the CSM model has no optimum: SE ~ s^(-2/3)
    assert specific_energy(120, 6) < specific_energy(60, 6) < specific_energy(30, 6)
