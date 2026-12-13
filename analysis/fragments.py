"""Find detached fragments from the intact-bond graph (2D, pseudo-2D layer)."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components


def removed_area(radii, bonds, solid_fraction=1.0):
    """radii: (n,) particle radii in mm. bonds: (m, 2) index pairs of INTACT bonds.
    The largest connected cluster is the intact block; everything else
    (chips and crushed grains) counts as removed. Returns (area_mm2, labels)."""
    n = len(radii)
    b = np.asarray(bonds, int).reshape(-1, 2)
    A = coo_matrix((np.ones(len(b)), (b[:, 0], b[:, 1])), shape=(n, n))
    _, labels = connected_components(A, directed=False)
    area = np.bincount(labels, weights=np.pi * np.asarray(radii) ** 2)
    intact = np.argmax(area)
    return (area.sum() - area[intact]) / solid_fraction, labels


def work(force_N, depth_mm):
    """Work done by the cutter (N*mm = mJ) from a force-penetration curve."""
    return float(np.trapezoid(force_N, depth_mm))
