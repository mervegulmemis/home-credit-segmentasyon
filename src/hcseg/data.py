"""Veri yükleme: yalnızca kullanılan sütunlar okunur (8 GB RAM için)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

APP_COLS = [
    "SK_ID_CURR", "TARGET", "CODE_GENDER",
    # pasif (profil) değişkenler
    "NAME_CONTRACT_TYPE", "FLAG_OWN_CAR", "FLAG_OWN_REALTY", "NAME_INCOME_TYPE",
    "NAME_EDUCATION_TYPE", "NAME_FAMILY_STATUS", "NAME_HOUSING_TYPE", "OCCUPATION_TYPE",
    # aktif değişkenlerin kaynakları
    "CNT_CHILDREN", "CNT_FAM_MEMBERS", "AMT_INCOME_TOTAL", "AMT_CREDIT", "AMT_ANNUITY",
    "AMT_GOODS_PRICE", "REGION_POPULATION_RELATIVE", "REGION_RATING_CLIENT_W_CITY",
    "DAYS_BIRTH", "DAYS_EMPLOYED", "DAYS_REGISTRATION", "DAYS_ID_PUBLISH", "DAYS_LAST_PHONE_CHANGE",
    "EXT_SOURCE_1", "EXT_SOURCE_2", "EXT_SOURCE_3", "AMT_REQ_CREDIT_BUREAU_YEAR",
]

BUREAU_COLS = [
    "SK_ID_CURR", "SK_ID_BUREAU", "CREDIT_ACTIVE", "CREDIT_TYPE", "DAYS_CREDIT",
    "CREDIT_DAY_OVERDUE", "AMT_CREDIT_MAX_OVERDUE", "CNT_CREDIT_PROLONG",
    "AMT_CREDIT_SUM", "AMT_CREDIT_SUM_DEBT", "AMT_CREDIT_SUM_OVERDUE",
]

PREV_COLS = [
    "SK_ID_CURR", "SK_ID_PREV", "NAME_CONTRACT_STATUS", "NAME_CONTRACT_TYPE", "AMT_APPLICATION",
    "AMT_CREDIT", "AMT_ANNUITY", "CNT_PAYMENT", "DAYS_DECISION", "RATE_DOWN_PAYMENT",
]


def _read(path: Path, cols: list[str]) -> pd.DataFrame:
    df = pd.read_csv(path, usecols=cols)
    # float64 → float32 bellek yarıya iner; hesaplar zaten float64'e yükseltilir
    for c in df.select_dtypes("float64").columns:
        df[c] = df[c].astype(np.float32)
    return df


def load_tables(data_dir: Path, sample: int | None = None, seed: int = 42):
    """Üç tabloyu yükler. `sample` verilirse aynı müşteri alt kümesi üç tabloda da tutulur."""
    data_dir = Path(data_dir)
    missing = [f for f in ("application_train.csv", "bureau.csv", "previous_application.csv")
               if not (data_dir / f).exists()]
    if missing:
        raise FileNotFoundError(f"{data_dir} içinde eksik dosya: {missing}")

    app = _read(data_dir / "application_train.csv", APP_COLS)
    if sample and sample < len(app):
        app = app.sample(n=sample, random_state=seed).sort_values("SK_ID_CURR").reset_index(drop=True)
    ids = set(app["SK_ID_CURR"])

    bureau = _read(data_dir / "bureau.csv", BUREAU_COLS)
    prev = _read(data_dir / "previous_application.csv", PREV_COLS)
    if sample:
        bureau = bureau[bureau["SK_ID_CURR"].isin(ids)].reset_index(drop=True)
        prev = prev[prev["SK_ID_CURR"].isin(ids)].reset_index(drop=True)
    return app, bureau, prev
