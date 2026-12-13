import numpy as np
from validation import optimum_in_bracket, mean_abs_diff, regime_agreement, check_all

def test_bracket():
    ok, (lo, hi) = optimum_in_bracket(9.1, [5, 7.5, 10, 12.5, 15, 20], 10)
    assert ok and (lo, hi) == (7.5, 12.5)
    assert not optimum_in_bracket(14.0, [5, 7.5, 10, 12.5, 15, 20], 10)[0]

def test_identical_curves_have_zero_difference():
    sp = np.array([5, 7.5, 10, 12.5, 15, 20.0]); se = np.array([1.5, 1.1, 1.0, 1.05, 1.3, 2.1])
    assert mean_abs_diff(sp, se, sp, se) == 0.0

def test_nulls_fail_on_a_u_shaped_curve():
    sp = np.array([5, 7.5, 10, 12.5, 15, 20.0]); se = np.array([1.6, 1.1, 1.0, 1.05, 1.35, 2.2])
    csm = 2.0 * sp ** (-2 / 3)          # monotonic, like the CSM model
    r = check_all(sp, se * 1.02, sp, se, csm)
    assert r["pass"] and r["flat_null"] >= 0.2 and r["csm_null"] >= 0.2

def test_regime():
    assert regime_agreement([1, 1, 1, 0], [1, 1, 0, 0]) == 0.75
