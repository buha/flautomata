# single prediction model used by every phase, see PLAN.md section 3
import warnings
import numpy as np
from openwind import ImpedanceComputation

PASSIVE_LE_FACTOR = 0.6133


def default_grid(phase=1):
    if phase == 1:
        return np.arange(100.0, 1500.0, 0.5)
    return np.arange(50.0, 3000.0, 0.5)


def predict(instrument, fingering, T, Le, k=3, F=None):
    if F is None:
        F = default_grid(1)
    mm = 0.001
    bore_rows = instrument["bore"]
    a0 = bore_rows[0][1] / 2.0 * mm
    main_bore = []
    if Le > 0:
        main_bore.append([0.0, Le, a0, a0, "linear"])
    for i in range(1, len(bore_rows)):
        x0, d0 = bore_rows[i - 1]
        x1, d1 = bore_rows[i]
        main_bore.append([x0 * mm + Le, x1 * mm + Le, d0 / 2.0 * mm, d1 / 2.0 * mm, "linear"])
    holes = [["label", "position", "radius", "chimney"]]
    for label, x, d in instrument["holes"]:
        holes.append([label, x * mm + Le, d / 2.0 * mm, instrument["wall"] * mm])
    open_set = set(fingering)
    chart = [["label", "note"]] + [[h[0], "o" if h[0] in open_set else "x"] for h in instrument["holes"]]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        z = ImpedanceComputation(F, main_bore, holes, chart, note="note", temperature=T)
        return np.asarray(z.antiresonance_frequencies(k=k))
