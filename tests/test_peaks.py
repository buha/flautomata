import numpy as np
from flutelab.peaks import fit_peak

def synth(f, f0, Q):
    return 1.0 / (1.0 + 1j * Q * (f / f0 - f0 / f))

def test_three_lorentzians():
    rng = np.random.default_rng(0)
    f = np.arange(100.0, 800.0, 0.05)
    H = 0.3 + sum(synth(f, f0, 40) for f0 in (220.00, 441.50, 663.70))
    noise = rng.normal(0, np.abs(H).max() * 0.001, len(f)) + 1j * rng.normal(0, np.abs(H).max() * 0.001, len(f))
    for f0 in (220.00, 441.50, 663.70):
        got = fit_peak(f, H + noise, f0)
        assert abs(got - f0) <= 0.02
