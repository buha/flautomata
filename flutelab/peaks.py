# Rig A peak extraction, see PLAN.md T2.2
import numpy as np
from scipy.optimize import least_squares


def _model(p, f):
    # one complex Lorentzian plus complex constant
    f0, Q, a, b, c, d, e, h = p
    return (a + 1j * b) / (1 + 1j * Q * (f / f0 - f0 / f)) + (c + 1j * d) + (e + 1j * h) * (f - f0)


def fit_peak(f, H, f_guess):
    i0 = int(np.argmin(np.abs(f - f_guess)))
    w = np.abs(f - f[i0]) <= 0.015 * f[i0]
    fw, Hw = f[w], H[w]
    g0 = 40.0
    p0 = [f[i0], g0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0]
    def resid(p):
        e = _model(p, fw) - Hw
        return np.concatenate([e.real, e.imag])
    lo = [fw.min(), 1e-9] + [-np.inf] * 6
    hi = [fw.max(), np.inf] * 1 + [np.inf] * 6
    res = least_squares(resid, p0, bounds=(lo, hi))
    return float(res.x[0])
