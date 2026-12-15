import math
import numpy as np


def cents(f_pred, f_meas):
    return 1200.0 * math.log2(f_pred / f_meas)


def rms(values):
    return float(np.sqrt(np.mean(np.square(values))))


def max_abs(values):
    return float(np.max(np.abs(values)))


def f20(f, T):
    return f * math.sqrt(293.15 / (T + 273.15))


def fit_T(pred20, meas):
    # only fitted parameter: uniform temperature offset in cents
    off = float(np.mean([cents(m, p) for p, m in zip(pred20, meas)]))
    T = 293.15 * (2 ** (off / 1200)) ** 2 - 273.15
    res = [cents(p, m) + off for p, m in zip(pred20, meas)]
    return T, rms(res), max_abs(res)
