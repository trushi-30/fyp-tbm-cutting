"""Validation checks against full-scale LCM data (read-only: never fit anything here)."""
import numpy as np


def normalise(se):
    se = np.asarray(se, float)
    return se / se.min()


def optimum_in_bracket(sp_opt_model, sp_tested, sp_opt_measured):
    """Pass if the model optimum lies between the tested s/p values either side
    of the measured optimum (inclusive)."""
    sp = np.sort(np.asarray(sp_tested, float))
    i = int(np.argmin(np.abs(sp - sp_opt_measured)))
    lo, hi = sp[max(i - 1, 0)], sp[min(i + 1, len(sp) - 1)]
    return bool(lo <= sp_opt_model <= hi), (float(lo), float(hi))


def mean_abs_diff(sp_model, se_model, sp_test, se_test):
    """Mean |model - test| / test of SE/SE_min at the tested s/p values.
    The model curve is interpolated in log(s/p)."""
    order = np.argsort(sp_model)
    m = np.interp(np.log(sp_test), np.log(np.asarray(sp_model)[order]),
                  normalise(np.asarray(se_model)[order]))
    t = normalise(se_test)
    return float(np.mean(np.abs(m - t) / t))


def regime_agreement(model_chip, test_chip):
    """Fraction of tested spacings where chip/no-chip agrees (booleans)."""
    a, b = np.asarray(model_chip, bool), np.asarray(test_chip, bool)
    return float(np.mean(a == b))


def check_all(sp_model, se_model, sp_test, se_test, csm_se_test, mad_limit=0.20):
    """Run the SE-trend check for the model and both null models.
    A pass only counts if the model passes AND both nulls fail."""
    model = mean_abs_diff(sp_model, se_model, sp_test, se_test)
    flat = mean_abs_diff(sp_test, np.ones(len(sp_test)), sp_test, se_test)
    csm = mean_abs_diff(sp_test, csm_se_test, sp_test, se_test)
    passed = model < mad_limit and flat >= mad_limit and csm >= mad_limit
    return {"model": model, "flat_null": flat, "csm_null": csm, "pass": passed}
