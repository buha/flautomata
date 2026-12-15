import pytest
from flutelab import metrics, model, instrument, legacy

def test_cents():
    assert metrics.cents(440, 220) == pytest.approx(1200.0)
    assert metrics.cents(220, 220) == 0.0

def test_predict_bare_tube():
    inst = {"bore": [[0.0, 14.3], [765.0, 14.3]], "wall": 3.05, "holes": []}
    f = model.predict(inst, [], 20.0, 0.0, k=3)
    for got, want in zip(f, [220.23, 442.39, 664.88]):
        assert got == pytest.approx(want, abs=0.05)

def test_load_rejects_extra(tmp_path):
    p = tmp_path / "x.yaml"
    p.write_text("id: x\nsource: s\nbore: [[0, 10], [10, 10]]\nwall: 1\nholes: []\nfingerings: {}\ntolerance: {length: 1, diameter: 1}\nextra: 1\n")
    with pytest.raises(ValueError):
        instrument.load(p)

def test_load_all_instruments():
    from pathlib import Path
    assert len(list(Path("instruments").glob("*.yaml"))) == 8
    for p in Path("instruments").glob("*.yaml"):
        d = instrument.load(p)
        assert d["id"] == p.stem
