"""Önbellek, zamanlama ve JSON yardımcıları."""
from __future__ import annotations

import json
import time
from contextlib import contextmanager
from pathlib import Path

import joblib
import numpy as np
import pandas as pd


def cached(cfg, name: str, fn, *args, **kwargs):
    """`fn(*args)` sonucunu outputs/cache altında saklar; tekrar çalıştırmada diskten okur.

    Anahtar = ad + örneklem/mod/tohum etiketi. Hesaplamayı etkileyen bir parametre (k, d, mimari)
    değişirse `name` içine eklenmelidir.
    """
    path = Path(cfg.cache_dir) / f"{name}_{cfg.tag()}.joblib"
    if cfg.use_cache and path.exists():
        return joblib.load(path)
    out = fn(*args, **kwargs)
    joblib.dump(out, path, compress=3)
    return out


@contextmanager
def timer(msg: str, log=print):
    t = time.perf_counter()
    log(f"▶ {msg} …")
    yield
    log(f"  ✓ {msg} ({time.perf_counter() - t:.1f} sn)")


def to_jsonable(o):
    if isinstance(o, dict):
        return {str(k): to_jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [to_jsonable(v) for v in o]
    if isinstance(o, pd.DataFrame):
        return to_jsonable(o.to_dict(orient="records"))
    if isinstance(o, pd.Series):
        return to_jsonable(o.to_dict())
    if isinstance(o, np.ndarray):
        return to_jsonable(o.tolist())
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, float):
        return None if not np.isfinite(o) else o
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, Path):
        return str(o)
    return o


def write_json(obj, path: Path):
    Path(path).write_text(json.dumps(to_jsonable(obj), ensure_ascii=False, indent=2), encoding="utf-8")
