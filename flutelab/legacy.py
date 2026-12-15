import configparser
import csv
from ast import literal_eval
from pathlib import Path
import yaml

LEGACY = Path("legacy")
OUT_INSTR = Path("instruments")
OUT_POINTS = Path("data/legacy/points.csv")


def _points_from_csv(path, cols):
    rows = list(csv.reader(open(path)))
    head = rows[0]
    idx = [head.index(c) for c in cols]
    return [(r[0].strip(), [r[i].strip() for i in idx]) for r in rows[1:] if any(r[i].strip() for i in idx)]


def convert_points():
    rows = []
    base = LEGACY / "measurements"
    for d, name, cols in (("D1", "ppr14.3", ["fr1", "fr2", "fr3"]), ("D2", "ppr14.3", ["fb1", "fb2", "fb3"])):
        for length, vals in _points_from_csv(base / "embouchure-correction/ppr-d14.3.csv", cols):
            for n, v in enumerate(vals, 1):
                if v:
                    rows.append([d, f"{name}-{int(float(length))}", "p0", n, float(v)])
    kvals = _points_from_csv(base / "scales/turkish-kaval-la#.csv", ["H1", "H2", "H3"])
    for k, (_, vals) in enumerate(kvals):
        for n, v in enumerate(vals, 1):
            rows.append(["D3", "turkish-kaval-la#", f"p{k}", n, float(v)])
    for d, fname in (("D4a", "triple-layer-ppr-d14.3mm.csv"), ("D4b", "triple-layer-ppr-d17.6mm.csv")):
        rd = list(csv.reader(open(base / "harmonics" / fname)))
        for r in rd[1:]:
            length = int(float(r[1]))
            for n in range(1, 11):
                if n < len(r) and r[n + 1].strip():
                    rows.append([d, f"ppr{r[14]}-{length}", "p0", n, float(r[n + 1])])
    OUT_POINTS.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_POINTS, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["dataset", "instrument", "fingering", "register", "f_meas_hz"])
        w.writerows(rows)
    return rows


def make_instruments():
    OUT_INSTR.mkdir(exist_ok=True)
    made = []
    for conf in sorted((LEGACY / "analyzer").glob("*.conf")):
        cp = configparser.ConfigParser()
        cp.read(conf)
        lt = cp.getfloat("tube", "lt")
        dt = cp.getfloat("tube", "dt")
        gt = cp.getfloat("tube", "gt")
        holes = sorted([literal_eval(v) for _, v in cp.items("holes")], key=lambda t: -t[0])
        iid = conf.name.replace(".analyze.conf", "").replace(".conf", "")
        names = [f"h{i + 1}" for i in range(len(holes))]
        data = {
            "id": iid,
            "source": str(conf),
            "bore": [[0.0, dt], [lt, dt]],
            "wall": gt,
            "holes": [[n, p, d] for n, (p, d) in zip(names, holes)],
            "fingerings": {f"p{k}": names[:k] for k in range(len(names) + 1)},
            "tolerance": {"length": 1.0, "diameter": 0.5},
        }
        path = OUT_INSTR / f"{iid}.yaml"
        path.write_text(yaml.safe_dump(data, sort_keys=False))
        made.append(path)
    return made
