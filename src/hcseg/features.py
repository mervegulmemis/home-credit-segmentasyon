"""Temizlik, özellik mühendisliği ve TARGET kullanmadan özellik seçimi."""
from __future__ import annotations

import numpy as np
import pandas as pd

YEAR = 365.25
EMPLOYED_ANOMALY = 365243

# Aktif aday özellikler — sıra, korelasyon filtresindeki ÖNCELİK sırasıdır
# (|r| > eşik olan bir çiftte listede sonra gelen atılır).
ACTIVE_CANDIDATES = [
    # tutarlar ve oranlar
    "AMT_INCOME_TOTAL", "AMT_CREDIT", "AMT_ANNUITY",
    "CREDIT_INCOME_RATIO", "ANNUITY_INCOME_RATIO", "CREDIT_TERM", "GOODS_CREDIT_RATIO",
    "INCOME_PER_PERSON", "AMT_GOODS_PRICE",
    # demografi ve stabilite
    "AGE_YEARS", "EMPLOYED_YEARS", "EMPLOYED_AGE_RATIO", "CNT_CHILDREN", "CNT_FAM_MEMBERS",
    "REGISTRATION_YEARS", "ID_PUBLISH_YEARS", "PHONE_CHANGE_YEARS",
    # bölge ve dış skor
    "REGION_POPULATION_RELATIVE", "REGION_RATING_CLIENT_W_CITY",
    "EXT_SOURCE_MEAN", "EXT_SOURCE_MIN", "AMT_REQ_CREDIT_BUREAU_YEAR",
    # bureau
    "BUREAU_COUNT", "BUREAU_ACTIVE_COUNT", "BUREAU_ACTIVE_RATIO", "BUREAU_CREDIT_SUM",
    "BUREAU_DEBT_SUM", "BUREAU_DEBT_CREDIT_RATIO", "BUREAU_AVG_AGE_YEARS",
    "BUREAU_LAST_CREDIT_YEARS", "BUREAU_MAX_OVERDUE", "BUREAU_OVERDUE_SUM",
    "BUREAU_DAY_OVERDUE_MAX", "BUREAU_PROLONG_SUM", "BUREAU_CREDIT_TYPES", "BUREAU_CARD_RATIO",
    # önceki başvurular
    "PREV_COUNT", "PREV_APPROVED_RATIO", "PREV_REFUSED_RATIO", "PREV_AMT_CREDIT_MEAN",
    "PREV_APP_CREDIT_RATIO_MEAN", "PREV_ANNUITY_MEAN", "PREV_CNT_PAYMENT_MEAN",
    "PREV_LAST_DECISION_YEARS", "PREV_DOWN_PAYMENT_RATE_MEAN",
]

# Pasif değişkenler: kümelemeye girmez, yalnızca profil/denetim için
PASSIVE = [
    "NAME_CONTRACT_TYPE", "FLAG_OWN_CAR", "FLAG_OWN_REALTY", "NAME_INCOME_TYPE",
    "NAME_EDUCATION_TYPE", "NAME_FAMILY_STATUS", "NAME_HOUSING_TYPE", "OCCUPATION_TYPE",
    "EMPLOYED_ANOM", "HAS_BUREAU", "HAS_PREV",
]

LABELS_TR = {
    "AMT_INCOME_TOTAL": "Gelir", "AMT_CREDIT": "Kredi tutarı", "AMT_ANNUITY": "Taksit",
    "AMT_GOODS_PRICE": "Mal bedeli", "CREDIT_INCOME_RATIO": "Kredi / gelir",
    "ANNUITY_INCOME_RATIO": "Taksit / gelir", "CREDIT_TERM": "Vade (kredi / taksit)",
    "GOODS_CREDIT_RATIO": "Mal bedeli / kredi", "INCOME_PER_PERSON": "Kişi başı gelir",
    "CNT_CHILDREN": "Çocuk sayısı", "CNT_FAM_MEMBERS": "Hane büyüklüğü", "AGE_YEARS": "Yaş",
    "EMPLOYED_YEARS": "Çalışma süresi (yıl)", "EMPLOYED_AGE_RATIO": "Çalışma / yaş",
    "REGISTRATION_YEARS": "Kayıt değişikliğinden beri (yıl)",
    "ID_PUBLISH_YEARS": "Kimlik yenilemeden beri (yıl)",
    "PHONE_CHANGE_YEARS": "Telefon değişiminden beri (yıl)",
    "REGION_POPULATION_RELATIVE": "Bölge nüfus yoğunluğu",
    "REGION_RATING_CLIENT_W_CITY": "Bölge puanı (1–3)", "EXT_SOURCE_MEAN": "Dış skor ortalaması",
    "EXT_SOURCE_MIN": "Dış skor minimumu", "AMT_REQ_CREDIT_BUREAU_YEAR": "Yıllık büro sorgusu",
    "BUREAU_COUNT": "Büro kredi sayısı", "BUREAU_ACTIVE_COUNT": "Aktif kredi sayısı",
    "BUREAU_ACTIVE_RATIO": "Aktif kredi oranı", "BUREAU_CREDIT_SUM": "Büro toplam kredi",
    "BUREAU_DEBT_SUM": "Büro aktif borç", "BUREAU_DEBT_CREDIT_RATIO": "Borç / kredi (büro)",
    "BUREAU_AVG_AGE_YEARS": "Ort. kredi yaşı (yıl)",
    "BUREAU_LAST_CREDIT_YEARS": "Son krediden beri (yıl)",
    "BUREAU_MAX_OVERDUE": "Maks. gecikme tutarı", "BUREAU_OVERDUE_SUM": "Güncel gecikme tutarı",
    "BUREAU_DAY_OVERDUE_MAX": "Maks. gecikme günü", "BUREAU_PROLONG_SUM": "Kredi uzatma sayısı",
    "BUREAU_CREDIT_TYPES": "Kredi tipi çeşitliliği", "BUREAU_CARD_RATIO": "Kredi kartı payı",
    "PREV_COUNT": "Önceki başvuru sayısı", "PREV_APPROVED_RATIO": "Önceki onay oranı",
    "PREV_REFUSED_RATIO": "Önceki ret oranı", "PREV_AMT_CREDIT_MEAN": "Önceki kredi ort.",
    "PREV_APP_CREDIT_RATIO_MEAN": "İstenen / verilen kredi",
    "PREV_ANNUITY_MEAN": "Önceki taksit ort.", "PREV_CNT_PAYMENT_MEAN": "Önceki vade ort. (ay)",
    "PREV_LAST_DECISION_YEARS": "Son başvurudan beri (yıl)",
    "PREV_DOWN_PAYMENT_RATE_MEAN": "Peşinat oranı ort.",
}


BLOCK_NAMES = {"application": "Başvuru", "bureau": "Kredi bürosu", "prev": "Önceki başvuru"}


def feature_block(col: str) -> str:
    """Özelliğin geldiği tablo bloğu (MFA ağırlıklandırması için)."""
    if col.startswith("BUREAU_"):
        return "bureau"
    if col.startswith("PREV_"):
        return "prev"
    return "application"


def label(col: str) -> str:
    return LABELS_TR.get(col, col)


def _safe_div(a, b):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        out = a / b
    out[~np.isfinite(out)] = np.nan
    return out


# --------------------------------------------------------------------------- application
def clean_application(app: pd.DataFrame) -> pd.DataFrame:
    app = app.copy()
    app["CODE_GENDER"] = app["CODE_GENDER"].where(app["CODE_GENDER"] != "XNA")
    anom = app["DAYS_EMPLOYED"] == EMPLOYED_ANOMALY
    app["EMPLOYED_ANOM"] = anom.astype(int)
    # 365243 neredeyse tamamen emeklilerde: "şu an çalışmıyor" → 0 gün
    app.loc[anom, "DAYS_EMPLOYED"] = 0
    return app


def application_features(app: pd.DataFrame) -> pd.DataFrame:
    inc = app["AMT_INCOME_TOTAL"].to_numpy(float)
    cred = app["AMT_CREDIT"].to_numpy(float)
    ann = app["AMT_ANNUITY"].to_numpy(float)
    goods = app["AMT_GOODS_PRICE"].to_numpy(float)
    age = -app["DAYS_BIRTH"].to_numpy(float) / YEAR
    emp = -app["DAYS_EMPLOYED"].to_numpy(float) / YEAR
    ext = app[["EXT_SOURCE_1", "EXT_SOURCE_2", "EXT_SOURCE_3"]].astype(float)

    f = pd.DataFrame({"SK_ID_CURR": app["SK_ID_CURR"].to_numpy()})
    f["AMT_INCOME_TOTAL"] = inc
    f["AMT_CREDIT"] = cred
    f["AMT_ANNUITY"] = ann
    f["AMT_GOODS_PRICE"] = goods
    f["CREDIT_INCOME_RATIO"] = _safe_div(cred, inc)
    f["ANNUITY_INCOME_RATIO"] = _safe_div(ann, inc)
    f["CREDIT_TERM"] = _safe_div(cred, ann)             # ≈ taksit sayısı (ay)
    f["GOODS_CREDIT_RATIO"] = _safe_div(goods, cred)
    f["INCOME_PER_PERSON"] = _safe_div(inc, app["CNT_FAM_MEMBERS"])
    f["AGE_YEARS"] = age
    f["EMPLOYED_YEARS"] = emp
    f["EMPLOYED_AGE_RATIO"] = _safe_div(emp, age)
    f["CNT_CHILDREN"] = app["CNT_CHILDREN"].to_numpy(float)
    f["CNT_FAM_MEMBERS"] = app["CNT_FAM_MEMBERS"].to_numpy(float)
    f["REGISTRATION_YEARS"] = -app["DAYS_REGISTRATION"].to_numpy(float) / YEAR
    f["ID_PUBLISH_YEARS"] = -app["DAYS_ID_PUBLISH"].to_numpy(float) / YEAR
    f["PHONE_CHANGE_YEARS"] = -app["DAYS_LAST_PHONE_CHANGE"].to_numpy(float) / YEAR
    f["REGION_POPULATION_RELATIVE"] = app["REGION_POPULATION_RELATIVE"].to_numpy(float)
    f["REGION_RATING_CLIENT_W_CITY"] = app["REGION_RATING_CLIENT_W_CITY"].to_numpy(float)
    f["EXT_SOURCE_MEAN"] = ext.mean(axis=1).to_numpy()
    f["EXT_SOURCE_MIN"] = ext.min(axis=1).to_numpy()
    f["AMT_REQ_CREDIT_BUREAU_YEAR"] = app["AMT_REQ_CREDIT_BUREAU_YEAR"].to_numpy(float)
    return f


# --------------------------------------------------------------------------- bureau
def bureau_features(bureau: pd.DataFrame) -> pd.DataFrame:
    b = bureau.copy()
    active = (b["CREDIT_ACTIVE"] == "Active")
    b["IS_ACTIVE"] = active.astype(float)
    b["IS_CARD"] = (b["CREDIT_TYPE"] == "Credit card").astype(float)
    b["ACTIVE_DEBT"] = b["AMT_CREDIT_SUM_DEBT"].astype(float).clip(lower=0).where(active, 0.0)
    b["ACTIVE_CREDIT"] = b["AMT_CREDIT_SUM"].astype(float).where(active, 0.0)
    b["CREDIT_AGE_YEARS"] = -b["DAYS_CREDIT"].astype(float) / YEAR

    g = b.groupby("SK_ID_CURR")
    agg = pd.DataFrame({
        "BUREAU_COUNT": g.size().astype(float),
        "BUREAU_ACTIVE_COUNT": g["IS_ACTIVE"].sum(),
        "BUREAU_ACTIVE_RATIO": g["IS_ACTIVE"].mean(),
        "BUREAU_CREDIT_SUM": g["AMT_CREDIT_SUM"].sum().astype(float),
        "BUREAU_DEBT_SUM": g["ACTIVE_DEBT"].sum(),
        "_ACTIVE_CREDIT": g["ACTIVE_CREDIT"].sum(),
        "BUREAU_AVG_AGE_YEARS": g["CREDIT_AGE_YEARS"].mean(),
        "BUREAU_LAST_CREDIT_YEARS": g["CREDIT_AGE_YEARS"].min(),
        "BUREAU_MAX_OVERDUE": g["AMT_CREDIT_MAX_OVERDUE"].max().astype(float),
        "BUREAU_OVERDUE_SUM": g["AMT_CREDIT_SUM_OVERDUE"].sum().astype(float),
        "BUREAU_DAY_OVERDUE_MAX": g["CREDIT_DAY_OVERDUE"].max().astype(float),
        "BUREAU_PROLONG_SUM": g["CNT_CREDIT_PROLONG"].sum().astype(float),
        "BUREAU_CREDIT_TYPES": g["CREDIT_TYPE"].nunique().astype(float),
        "BUREAU_CARD_RATIO": g["IS_CARD"].mean(),
    })
    ratio = _safe_div(agg["BUREAU_DEBT_SUM"], agg["_ACTIVE_CREDIT"])
    ratio[agg["_ACTIVE_CREDIT"].to_numpy() <= 0] = 0.0      # aktif kredi yok → borç yok
    agg["BUREAU_DEBT_CREDIT_RATIO"] = np.clip(ratio, 0, 5)
    agg["BUREAU_MAX_OVERDUE"] = agg["BUREAU_MAX_OVERDUE"].fillna(0.0)  # kayıtlı gecikme yok
    return agg.drop(columns="_ACTIVE_CREDIT").reset_index()


# --------------------------------------------------------------------------- previous_application
def previous_features(prev: pd.DataFrame) -> pd.DataFrame:
    p = prev.copy()
    status = p["NAME_CONTRACT_STATUS"]
    p["APPROVED"] = (status == "Approved").astype(float)
    p["REFUSED"] = (status == "Refused").astype(float)
    credit = p["AMT_CREDIT"].astype(float).where(p["AMT_CREDIT"] > 0)   # 0 = iptal/verilmedi
    p["CREDIT_POS"] = credit
    p["APP_CREDIT_RATIO"] = np.clip(_safe_div(p["AMT_APPLICATION"], credit), 0, 5)
    p["CNT_PAYMENT_POS"] = p["CNT_PAYMENT"].astype(float).where(credit.notna())
    p["DECISION_YEARS"] = -p["DAYS_DECISION"].astype(float) / YEAR
    p["RATE_DOWN_PAYMENT"] = p["RATE_DOWN_PAYMENT"].astype(float).clip(0, 1)

    g = p.groupby("SK_ID_CURR")
    agg = pd.DataFrame({
        "PREV_COUNT": g.size().astype(float),
        "PREV_APPROVED_RATIO": g["APPROVED"].mean(),
        "PREV_REFUSED_RATIO": g["REFUSED"].mean(),
        "PREV_AMT_CREDIT_MEAN": g["CREDIT_POS"].mean(),
        "PREV_APP_CREDIT_RATIO_MEAN": g["APP_CREDIT_RATIO"].mean(),
        "PREV_ANNUITY_MEAN": g["AMT_ANNUITY"].mean().astype(float),
        "PREV_CNT_PAYMENT_MEAN": g["CNT_PAYMENT_POS"].mean(),
        "PREV_LAST_DECISION_YEARS": g["DECISION_YEARS"].min(),
        "PREV_DOWN_PAYMENT_RATE_MEAN": g["RATE_DOWN_PAYMENT"].mean(),
    })
    return agg.reset_index()


# Kayıt yoksa 0 anlamlı olan sütunlar (sayılar, toplamlar); diğerleri eksik kalır → medyan
ZERO_IF_NO_RECORD = [
    "BUREAU_COUNT", "BUREAU_ACTIVE_COUNT", "BUREAU_CREDIT_SUM", "BUREAU_DEBT_SUM",
    "BUREAU_DEBT_CREDIT_RATIO", "BUREAU_MAX_OVERDUE", "BUREAU_OVERDUE_SUM",
    "BUREAU_DAY_OVERDUE_MAX", "BUREAU_PROLONG_SUM", "BUREAU_CREDIT_TYPES", "PREV_COUNT",
]


def build_customer_table(app: pd.DataFrame, bureau: pd.DataFrame, prev: pd.DataFrame) -> pd.DataFrame:
    """Müşteri düzeyinde tek tablo: kimlik + TARGET + cinsiyet + pasif + aktif adaylar."""
    app = clean_application(app)
    f = application_features(app)
    bf = bureau_features(bureau)
    pf = previous_features(prev)

    df = f.merge(bf, on="SK_ID_CURR", how="left").merge(pf, on="SK_ID_CURR", how="left")
    df["HAS_BUREAU"] = df["SK_ID_CURR"].isin(bf["SK_ID_CURR"]).astype(int)
    df["HAS_PREV"] = df["SK_ID_CURR"].isin(pf["SK_ID_CURR"]).astype(int)
    for c in ZERO_IF_NO_RECORD:
        df[c] = df[c].fillna(0.0)

    meta = app[["SK_ID_CURR", "TARGET", "CODE_GENDER"] +
               [c for c in PASSIVE if c in app.columns]]
    df = meta.merge(df, on="SK_ID_CURR", how="left", validate="one_to_one")
    assert len(df) == len(app)
    return df


# --------------------------------------------------------------------------- seçim
def select_features(df: pd.DataFrame, cfg, corr_sample: int = 50_000):
    """Eksiklik → neredeyse sabit → Spearman korelasyon filtresi. TARGET kullanılmaz.

    Döndürür: (seçilen sütunlar, rapor tablosu, Spearman korelasyon matrisi [seçilenler])
    """
    rows = []
    kept: list[str] = []
    cand = [c for c in ACTIVE_CANDIDATES if c in df.columns]

    stage1 = []
    for c in cand:
        s = df[c]
        miss = float(s.isna().mean())
        vc = s.value_counts(normalize=True, dropna=True)
        dom = float(vc.iloc[0]) if len(vc) else 1.0
        row = {"feature": c, "label": label(c), "missing": miss, "dominant_share": dom,
               "status": "kept", "reason": "", "correlated_with": "", "abs_spearman": np.nan}
        if miss > cfg.max_missing:
            row.update(status="dropped", reason=f"eksik > %{cfg.max_missing * 100:.0f}")
        elif dom > cfg.max_dominant_share:
            row.update(status="dropped", reason=f"neredeyse sabit (en sık değer payı {dom:.1%})")
        else:
            stage1.append(c)
        rows.append(row)
    report = pd.DataFrame(rows).set_index("feature")

    samp = df[stage1].sample(n=min(corr_sample, len(df)), random_state=cfg.seed)
    corr = samp.corr(method="spearman").abs()
    for c in stage1:                 # öncelik sırasıyla açgözlü filtre
        hits = [(k, corr.loc[c, k]) for k in kept if corr.loc[c, k] > cfg.corr_threshold]
        if hits:
            k, r = max(hits, key=lambda t: t[1])
            report.loc[c, ["status", "reason", "correlated_with", "abs_spearman"]] = [
                "dropped", f"Spearman |r| > {cfg.corr_threshold}", k, r]
        else:
            kept.append(c)
    signed = samp[kept].corr(method="spearman")
    return kept, report.reset_index(), signed
