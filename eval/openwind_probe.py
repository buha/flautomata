# Probe: OpenWInD vs repo measurements, to calibrate PLAN.md thresholds.
import csv, math, warnings, numpy as np
warnings.filterwarnings('ignore')
from openwind import ImpedanceComputation
F = np.arange(100, 1500, 0.5)
def cents(p, m): return 1200 * math.log2(p / m)
def fit_T(pred20, meas):
    # f scales with c ~ sqrt(T_K); closed-form least-squares offset in cents
    off = np.mean([cents(m, p) for p, m in zip(pred20, meas)])
    T = 293.15 * (2 ** (off / 1200)) ** 2 - 273.15
    res = [cents(p, m) + off for p, m in zip(pred20, meas)]
    return T, float(np.sqrt(np.mean(np.square(res)))), float(np.max(np.abs(res)))
# D1/D2: bare tube d=14.3
rows = list(csv.reader(open('legacy/measurements/embouchure-correction/ppr-d14.3.csv')))[1:]
a = 0.00715
for name, cols, Les in (('D1 tapped', (1, 2, 3), [0.6133 * a]), ('D2 blown', (9, 10, 11), [x / 1000 for x in range(20, 61, 5)])):
    for Le in Les:
        pred, meas = [], []
        for r in rows:
            L = float(r[0]) / 1000
            z = ImpedanceComputation(F, [[0, L + Le, a, a, 'linear']], temperature=20)
            pred += list(z.antiresonance_frequencies(k=3)); meas += [float(r[c]) for c in cols]
        print(name, 'Le=%.1fmm' % (Le * 1000), 'T=%.1f rms=%.1f max=%.1f' % fit_T(pred, meas))
# D3: Turkish kaval la#
hp = [(712, 8.5), (664, 8.5), (580.5, 8.5), (547.5, 8.5), (517.5, 8.5), (483, 8.5), (451, 8.5), (420, 8.5), (387, 5.8), (342.5, 8.5)]
meas = [[float(x) for x in r[1:4]] for r in list(csv.reader(open('legacy/measurements/scales/turkish-kaval-la#.csv')))[1:]]
chart = [['label'] + ['p%d' % k for k in range(11)]] + [['h%d' % (i + 1)] + ['o' if k > i else 'x' for k in range(11)] for i in range(10)]
for Le in range(20, 71, 10):
    holes = [['label', 'position', 'radius', 'chimney']] + [['h%d' % (i + 1), (p + Le) / 1000, d / 2000, 0.003] for i, (p, d) in enumerate(hp)]
    pred, m = [], []
    for k in range(11):
        z = ImpedanceComputation(F, [[0, (770 + Le) / 1000, 0.008, 0.008, 'linear']], holes, chart, note='p%d' % k, temperature=20)
        pred += list(z.antiresonance_frequencies(k=3)); m += meas[k]
    print('D3 kaval Le=%dmm' % Le, 'T=%.1f rms=%.1f max=%.1f' % fit_T(pred, m))
