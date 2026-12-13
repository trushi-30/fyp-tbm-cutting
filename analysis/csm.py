"""CSM (Colorado School of Mines) disc-cutter force model.

Units: lengths in mm, stresses in MPa, so forces come out in N
(MPa x mm^2 = N) and specific energy in MJ/m^3 (N/mm^2 = MJ/m^3).
"""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Cutter:
    R: float = 216.0   # cutter radius, mm (17-inch disc)
    T: float = 14.0    # tip width, mm
    psi: float = 0.2   # pressure-distribution coefficient (sharp CCS ring)
    C: float = 2.12    # dimensionless constant


@dataclass(frozen=True)
class Rock:
    ucs: float = 209.0  # uniaxial compressive strength, MPa
    bts: float = 9.2    # Brazilian tensile strength, MPa


def contact_angle(p, cutter=Cutter()):
    """phi = arccos((R - p) / R), radians."""
    return math.acos((cutter.R - p) / cutter.R)


def base_pressure(s, p, cutter=Cutter(), rock=Rock()):
    """P0 = C * cbrt(s * ucs^2 * bts / (phi * sqrt(R * T))), MPa."""
    phi = contact_angle(p, cutter)
    return cutter.C * ((s * rock.ucs**2 * rock.bts)
                       / (phi * math.sqrt(cutter.R * cutter.T))) ** (1 / 3)


def forces(s, p, cutter=Cutter(), rock=Rock()):
    """Return (Ft, Fn, Fr) in newtons for spacing s and penetration p (mm)."""
    phi = contact_angle(p, cutter)
    P0 = base_pressure(s, p, cutter, rock)
    Ft = P0 * phi * cutter.R * cutter.T / (1 + cutter.psi)
    beta = phi / (2 + cutter.psi)          # angle of the resultant
    return Ft, Ft * math.cos(beta), Ft * math.sin(beta)


def specific_energy(s, p, cutter=Cutter(), rock=Rock()):
    """Nominal SE = Fr / (s * p), MJ/m^3."""
    _, _, Fr = forces(s, p, cutter, rock)
    return Fr / (s * p)
