from pathlib import Path
import yaml

KEYS = {"id", "source", "bore", "wall", "holes", "fingerings", "tolerance"}


def load(path):
    data = yaml.safe_load(Path(path).read_text())
    if not isinstance(data, dict) or set(data) != KEYS:
        raise ValueError(f"{path}: keys must be exactly {sorted(KEYS)}")
    if len(data["bore"]) < 2:
        raise ValueError(f"{path}: bore needs at least 2 rows")
    return data
