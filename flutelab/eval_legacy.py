import csv
from pathlib import Path
import yaml
from flutelab import model, metrics, instrument

CASES = [
    ("D1", {"ppr14.3": 0.6133 * 7.15}, "tapped"),
    ("D2", {"ppr14.3": 25.0}, "blown"),
    ("D3", {"turkish-kaval-la#": 30.0}, "blown"),
    ("D3", {"turkish-kaval-la#": 50.0}, "blown"),
]


def make_tube(length, d=14.3):
    return {"bore": [[0.0, d], [length, d]], "wall": 3.05, "holes": []}


def main():
    pts = list(csv.DictReader(open("data/legacy/points.csv")))
    inst = {p.stem: instrument.load(p) for p in Path("instruments").glob("*.yaml")}
    out = []
    for ds, les, _ in CASES:
        for prefix, Le_mm in les.items():
            pred, meas = [], []
            for r in pts:
                if r["dataset"] != ds or not r["instrument"].startswith(prefix):
                    continue
                if prefix == "ppr14.3":
                    inst_obj = make_tube(float(r["instrument"].rsplit("-", 1)[1]))
                    fing = []
                else:
                    inst_obj = inst["turkish-kaval-la#"]
                    fing = inst_obj["fingerings"][r["fingering"]]
                f = model.predict(inst_obj, fing, 20.0, Le_mm / 1000.0, k=3)
                pred.append(float(f[int(r["register"]) - 1]))
                meas.append(float(r["f_meas_hz"]))
            T, rms, mx = metrics.fit_T(pred, meas)
            out.append((ds, Le_mm, round(T, 2), round(rms, 2), round(mx, 2), len(meas)))
    with open("reports/phase1_table.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["dataset", "Le_mm", "T_fit_C", "rms_cents", "max_cents", "n"])
        w.writerows(out)
    for row in out:
        print(*row)


if __name__ == "__main__":
    main()
