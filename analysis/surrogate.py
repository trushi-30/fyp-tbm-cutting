"""Two-fidelity Gaussian-process surrogate for specific energy (SE).

log SE_dem(s, p) = prior(s, p) + delta(s/p, p/T),  delta ~ GP
prior = log SE_csm (two-fidelity), a fitted power law, or zero (baselines).
"""
import numpy as np
from scipy.stats import norm
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, WhiteKernel, ConstantKernel
from csm import specific_energy

T_TIP = 14.0


def features(s, p):
    s, p = np.asarray(s, float), np.asarray(p, float)
    return np.column_stack([s / p, p / T_TIP])


class SurrogateSE:
    def __init__(self, prior="csm", seed=0):
        self.prior_kind = prior
        kernel = (ConstantKernel(1.0) * RBF(length_scale=[5.0, 0.2],
                                            length_scale_bounds=(1e-2, 1e3))
                  + WhiteKernel(1e-2, noise_level_bounds=(1e-6, 1.0)))
        self.gp = GaussianProcessRegressor(kernel=kernel, normalize_y=True,
                                           n_restarts_optimizer=5,
                                           random_state=seed)

    def prior(self, s, p):
        s, p = np.asarray(s, float), np.asarray(p, float)
        if self.prior_kind == "csm":
            return np.log([specific_energy(a, b) for a, b in zip(s, p)])
        if self.prior_kind == "powerlaw":
            return self.a + self.b * np.log(s / p)
        return np.zeros(len(s))

    def fit(self, s, p, se):
        s, p, y = np.asarray(s, float), np.asarray(p, float), np.log(se)
        if self.prior_kind == "powerlaw":
            X = np.column_stack([np.ones(len(s)), np.log(s / p)])
            self.a, self.b = np.linalg.lstsq(X, y, rcond=None)[0]
        self.gp.fit(features(s, p), y - self.prior(s, p))
        return self

    def predict(self, s, p):
        """Return (median SE, std of log SE)."""
        mu, sd = self.gp.predict(features(s, p), return_std=True)
        return np.exp(mu + self.prior(s, p)), sd

    def optimum(self, p, sp_grid=np.linspace(4, 25, 211), n_samples=500, seed=1):
        """Optimum s/p at penetration p, with a 95% interval from posterior samples."""
        s = sp_grid * p
        pp = np.full_like(s, p)
        logse = self.gp.sample_y(features(s, pp), n_samples, random_state=seed)
        logse += self.prior(s, pp)[:, None]
        best = sp_grid[np.argmin(logse, axis=0)]
        se, _ = self.predict(s, pp)
        return sp_grid[np.argmin(se)], np.percentile(best, [2.5, 97.5])


def expected_improvement(model, s_cand, p, best_se):
    """EI for minimising log SE; pick the candidate with the largest value."""
    se, sd = model.predict(s_cand, np.full_like(s_cand, p, dtype=float))
    imp = np.log(best_se) - np.log(se)
    z = imp / np.maximum(sd, 1e-9)
    return imp * norm.cdf(z) + sd * norm.pdf(z)
