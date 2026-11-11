"""Rapor tabloları: tüm sayılar outputs/results.json ve outputs/*.csv dosyalarından okunur.

Her fonksiyon (başlık satırı, satırlar, sütun genişlikleri [cm], hizalama) döndürür.
Sayılar Türkçe biçimdedir (ondalık virgül, binlik nokta).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
R = json.loads((OUT / "results.json").read_text(encoding="utf-8"))
M = R["methods"]
METHODS = ["raw", "pca", "ae"]
MNAME = {"raw": "Ham K-Means", "pca": "PCA + K-Means", "ae": "AE + K-Means"}
MSHORT = {"raw": "Ham", "pca": "PCA", "ae": "AE"}


# ----------------------------------------------------------------------------- biçim
def tr(x, nd=3):
    """Türkçe sayı: 12345.678 → '12.345,678'."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "–"
    s = f"{x:,.{nd}f}"
    s = s.replace(",", "_").replace(".", ",").replace("_", ".")
    return "−" + s[1:] if s.startswith("-") else s


def pct(x, nd=1):
    return "%" + tr(100 * x, nd)


def ci(lo, hi, nd=3):
    return f"[{tr(lo, nd)}; {tr(hi, nd)}]"


# ----------------------------------------------------------------------------- özellik tanımları
FEATURE_DEF = {
    "AMT_INCOME_TOTAL": "Yıllık toplam gelir",
    "AMT_CREDIT": "Başvurulan kredinin tutarı",
    "AMT_ANNUITY": "Kredinin dönemsel taksit tutarı",
    "CREDIT_INCOME_RATIO": "Kredi tutarı / yıllık gelir",
    "ANNUITY_INCOME_RATIO": "Taksit / yıllık gelir (borç yükü)",
    "CREDIT_TERM": "Kredi tutarı / taksit (yaklaşık taksit sayısı)",
    "GOODS_CREDIT_RATIO": "Mal bedeli / kredi tutarı",
    "INCOME_PER_PERSON": "Gelir / hane büyüklüğü",
    "AGE_YEARS": "Yaş (yıl)",
    "EMPLOYED_YEARS": "Mevcut işteki çalışma süresi (yıl); 365243 kodlu emekliler için 0",
    "CNT_CHILDREN": "Çocuk sayısı",
    "CNT_FAM_MEMBERS": "Hane büyüklüğü",
    "REGISTRATION_YEARS": "Kayıt değişikliğinden bu yana geçen süre (yıl)",
    "ID_PUBLISH_YEARS": "Kimlik belgesinin yenilenmesinden bu yana geçen süre (yıl)",
    "PHONE_CHANGE_YEARS": "Son telefon değişikliğinden bu yana geçen süre (yıl)",
    "REGION_POPULATION_RELATIVE": "Yaşanan bölgenin göreli nüfus yoğunluğu",
    "REGION_RATING_CLIENT_W_CITY": "Bölge puanı, şehir dikkate alınarak (1–3)",
    "EXT_SOURCE_MEAN": "Üç dış kaynak skorunun ortalaması",
    "EXT_SOURCE_MIN": "Üç dış kaynak skorunun en küçüğü",
    "AMT_REQ_CREDIT_BUREAU_YEAR": "Son bir yılda kredi bürosuna yapılan sorgu sayısı",
    "BUREAU_COUNT": "Kredi bürosundaki kredi sayısı",
    "BUREAU_ACTIVE_COUNT": "Aktif büro kredisi sayısı",
    "BUREAU_ACTIVE_RATIO": "Aktif kredilerin payı",
    "BUREAU_CREDIT_SUM": "Büro kredilerinin toplam tutarı",
    "BUREAU_DEBT_SUM": "Aktif kredilerdeki toplam borç",
    "BUREAU_DEBT_CREDIT_RATIO": "Aktif borç / aktif kredi tutarı, [0, 5] aralığına kırpılmış",
    "BUREAU_AVG_AGE_YEARS": "Büro kredilerinin ortalama yaşı (yıl)",
    "BUREAU_LAST_CREDIT_YEARS": "En son açılan büro kredisinden bu yana geçen süre (yıl)",
    "BUREAU_MAX_OVERDUE": "Kayıtlı en yüksek gecikmiş tutar",
    "BUREAU_CREDIT_TYPES": "Farklı kredi türü sayısı",
    "BUREAU_CARD_RATIO": "Büro kredileri içinde kredi kartı payı",
    "PREV_COUNT": "Home Credit'e önceki başvuru sayısı",
    "PREV_APPROVED_RATIO": "Önceki başvurularda onay oranı",
    "PREV_REFUSED_RATIO": "Önceki başvurularda ret oranı",
    "PREV_AMT_CREDIT_MEAN": "Önceki kredilerin ortalama tutarı (tutarı 0 olanlar hariç)",
    "PREV_APP_CREDIT_RATIO_MEAN": "İstenen / verilen kredi oranının ortalaması",
    "PREV_ANNUITY_MEAN": "Önceki taksitlerin ortalaması",
    "PREV_CNT_PAYMENT_MEAN": "Önceki kredilerin ortalama vadesi (ay)",
    "PREV_LAST_DECISION_YEARS": "Son başvuru kararından bu yana geçen süre (yıl)",
    "PREV_DOWN_PAYMENT_RATE_MEAN": "Ortalama peşinat oranı",
}
BLOCK_TR = {"application": "Başvuru", "bureau": "Kredi bürosu", "prev": "Önceki başvuru"}


def _block(col):
    return "bureau" if col.startswith("BUREAU_") else "prev" if col.startswith("PREV_") else "application"


def _labels():
    import sys
    sys.path.insert(0, str(ROOT / "src"))
    from hcseg.features import LABELS_TR
    return LABELS_TR


# ----------------------------------------------------------------------------- tablolar
def t_data():
    d = R["data"]
    rows = [
        ["application_train", tr(d["n_customers"], 0), "Başvuru anındaki müşteri bilgileri ve TARGET (1 satır = 1 müşteri)"],
        ["bureau", tr(d["n_bureau_rows"], 0), "Müşterinin diğer kurumlardaki kredileri (kredi bürosu kayıtları)"],
        ["previous_application", tr(d["n_prev_rows"], 0), "Müşterinin Home Credit'e daha önceki başvuruları"],
    ]
    return ["Tablo", "Satır sayısı", "İçerik"], rows, [4.0, 2.6, 8.4], "lrl"


def t_data_summary():
    d = R["data"]
    rows = [
        ["Müşteri sayısı", tr(d["n_customers"], 0)],
        ["Temerrüt oranı (TARGET = 1)", pct(d["target_rate"], 2)],
        ["Kredi bürosu kaydı olan müşteri payı", pct(d["has_bureau_share"])],
        ["Önceki başvurusu olan müşteri payı", pct(d["has_prev_share"])],
        ["DAYS_EMPLOYED = 365243 (emekli) payı", pct(d["employed_anomaly_share"])],
        ["Cinsiyeti XNA olan kayıt", tr(d["gender_xna"], 0)],
        ["Aday aktif özellik → seçilen", f"{d['n_candidates']} → {R['features']['n_active']}"],
    ]
    return ["Gösterge", "Değer"], rows, [9.5, 4.0], "lr"


def t_dropped():
    L = _labels()
    rows = []
    for x in R["features"]["dropped"]:
        if x["correlated_with"]:
            reason = f"Spearman |r| = {tr(x['abs_spearman'], 3)} ({L.get(x['correlated_with'])} ile)"
        else:
            reason = x["reason"].replace("neredeyse sabit (en sık değer payı ", "Neredeyse sabit: en sık değer payı %") \
                .replace("%)", ")").replace(")", "").replace(".", ",")
        rows.append([L.get(x["feature"], x["feature"]), x["feature"].replace("_", "_\u200b"), reason])
    return ["Özellik", "Kod", "Elenme nedeni"], rows, [3.6, 4.6, 6.8], "lll"


def t_blocks():
    rows = []
    for b in R["preprocessing"]["blocks"]:
        name = "Kredi bürosu" if b["blok"] == "Bureau" else b["blok"]
        rows.append([name, str(b["özellik sayısı"]), tr(b["λ1"], 2), tr(b["ağırlık 1/√λ1"], 3)])
    return ["Blok", "Özellik sayısı", "En büyük özdeğer", "Ağırlık"], rows, [4.0, 3.0, 3.5, 3.0], "lccc"


def t_ae_arch():
    rows = []
    sel = tuple(R["ae"]["selected_hidden"])
    for a in R["ae"]["architecture_search"]:
        h = eval(a["hidden"])
        arch = "40 → " + " → ".join(map(str, h)) + f" → {R['d']} → " + " → ".join(map(str, reversed(h))) + " → 40"
        mark = " (seçilen)" if h == sel else ""
        rows.append([arch + mark, tr(a["val_mse"], 4), str(a["epochs"]), tr(a["n_params"], 0), tr(a["seconds"], 0)])
    return ["Mimari", "Doğrulama MSE", "Epok", "Parametre", "Süre (sn)"], rows, [6.4, 2.4, 1.4, 2.2, 2.0], "lcccc"


def t_dimsweep():
    rows = []
    for s in R["dimension_sweep"]:
        rows.append([str(s["d"]), tr(s["pca_mse"], 4), tr(s["linear_ae_mse"], 4), tr(s["ae_mse"], 4),
                     "−%" + tr(-s["ae_vs_pca_pct"], 1)])
    return ["d", "PCA", "Doğrusal AE", "Doğrusal olmayan AE", "AE − PCA"], rows, [1.4, 2.6, 2.8, 3.8, 2.6], "ccccc"


def t_ksel():
    ks = pd.read_csv(OUT / "k_selection.csv", header=[0, 1], index_col=0)
    tab = {r["k"]: r for r in R["k_selection"]["table"]}
    rows = []
    for k in ks.index:
        k = int(k)
        r = tab[k]
        rows.append([str(k)] + [tr(ks.loc[k, (m, "silhouette")], 3) for m in METHODS]
                    + [tr(ks.loc[k, (m, "davies_bouldin")], 2) for m in METHODS]
                    + [pct(min(r[f"{m}_min_share"] for m in METHODS)), tr(r["mean_rank"], 2),
                       "evet" if r["eligible"] else "hayır"])
    hdr = ["k", "Sil. Ham", "Sil. PCA", "Sil. AE", "DB Ham", "DB PCA", "DB AE", "En küçük pay",
           "Ort. sıra", "Aralıkta"]
    return hdr, rows, [0.8, 1.35, 1.35, 1.35, 1.35, 1.35, 1.35, 1.8, 1.5, 1.5], "cccccccccc"


def t_internal():
    rows = []
    for m in METHODS:
        c, o = M[m]["internal_common"], M[m]["internal_own"]
        rows.append([MNAME[m], tr(c["silhouette"], 3), tr(c["davies_bouldin"], 2), tr(c["calinski_harabasz"], 0),
                     tr(o["silhouette"], 3), tr(o["davies_bouldin"], 2)])
    hdr = ["Model", "Silhouette (ortak) ↑", "DB (ortak) ↓", "CH (ortak) ↑", "Silhouette (kendi)", "DB (kendi)"]
    return hdr, rows, [3.2, 2.5, 2.1, 2.3, 2.5, 2.0], "lccccc"


def t_risk():
    rows = []
    for m in METHODS:
        r = M[m]["risk"]
        c = next(x for x in R["comparison_table"] if x["method"] == m)
        rows.append([MNAME[m], tr(r["auc"], 3), ci(c["auc_ci_low"], c["auc_ci_high"]), tr(r["gini"], 3),
                     tr(r["max_min_ratio"], 2) + "×", tr(r["top_lift"], 2), tr(r["cramers_v"], 3),
                     pct(r["auc_share_of_supervised"], 1)])
    rows.append(["Lojistik regresyon†", tr(R["supervised_reference_auc"], 3), "–",
                 tr(2 * R["supervised_reference_auc"] - 1, 3), "–", "–", "–", "%100"])
    hdr = ["Model", "AUC", "%95 GA", "Gini", "En riskli / en güvenli", "Kaldıraç (en riskli)", "Cramér V",
           "Gözetimli AUC'ye oran‡"]
    return hdr, rows, [2.9, 1.2, 2.5, 1.2, 1.9, 1.6, 1.5, 2.2], "lccccccc"


def t_auc_diff():
    lab = {"raw-pca": "Ham − PCA", "raw-ae": "Ham − AE", "pca-ae": "PCA − AE"}
    rows = []
    for k, v in R["auc_paired_bootstrap"].items():
        sig = "evet" if (v["ci"][0] > 0 or v["ci"][1] < 0) else "hayır"
        rows.append([lab[k], tr(v["mean"], 4), ci(v["ci"][0], v["ci"][1], 4), sig])
    return ["Fark", "Ortalama fark", "%95 GA", "0'dan farklı mı?"], rows, [3.5, 3.0, 4.5, 3.5], "lccc"


def t_stab():
    rows = []
    for m in METHODS:
        s = M[m]["stability"]
        v = np.array(s["values"])
        rows.append([MNAME[m], tr(s["mean"], 3), tr(s["sd"], 3), tr(v.min(), 3), tr(v.max(), 3),
                     tr(s["mean_vs_full_model"], 3)])
    hdr = ["Model", "Ortalama ARI", "Std. sapma", "En düşük", "En yüksek", "Tam modelle ARI"]
    return hdr, rows, [3.4, 2.4, 2.1, 2.1, 2.1, 2.9], "lccccc"


def t_agree():
    ari = pd.DataFrame(R["agreement"]["ari"], index=["pca", "raw", "ae"])
    nmi = pd.DataFrame(R["agreement"]["nmi"], index=["pca", "raw", "ae"])
    pairs = [("raw", "pca"), ("raw", "ae"), ("pca", "ae")]
    rows = [[f"{MSHORT[a]} – {MSHORT[b]}", tr(ari.loc[a, b], 3), tr(nmi.loc[a, b], 3)] for a, b in pairs]
    return ["Model çifti", "ARI", "NMI"], rows, [4.5, 3.0, 3.0], "lcc"


def t_overall():
    C = {x["method"]: x for x in R["comparison_table"]}
    def row(label, key, nd, fmt=None):
        vals = []
        for m in METHODS:
            v = C[m][key]
            vals.append("–" if v is None else (fmt(v) if fmt else tr(v, nd)))
        return [label] + vals
    rows = [
        row("Boyut", "dims", 0),
        row("Silhouette, ortak uzay ↑", "silhouette_common", 3),
        row("Davies–Bouldin, ortak uzay ↓", "davies_bouldin_common", 2),
        row("Calinski–Harabasz, ortak uzay ↑", "calinski_harabasz_common", 0),
        row("Risk AUC ↑", "auc", 3),
        row("En riskli / en güvenli segment ↑", "max_min_ratio", 2, lambda v: tr(v, 2) + "×"),
        row("En riskli segmentin kaldıracı ↑", "top_lift", 2),
        row("Kararlılık, ortalama ARI ↑", "ari_mean", 3),
        row("Kararlılık, en düşük ARI ↑", "ari_min", 3),
        row("Yeniden oluşturma MSE (test) ↓", "recon_mse", 4),
        row("Karar ağacı sadakati ↑", "fidelity_accuracy", 3),
        row("En küçük segment payı", "min_segment_share", 1, lambda v: pct(v)),
        row("Eğitim süresi (sn) ↓", "fit_seconds", 1),
    ]
    return ["Ölçüt", "Ham K-Means", "PCA + K-Means", "AE + K-Means"], rows, [6.6, 2.8, 2.8, 2.8], "lccc"


def t_ranks():
    lab = {"silhouette_common": "Silhouette", "davies_bouldin_common": "Davies–Bouldin", "auc": "AUC",
           "ari_mean": "ARI", "fidelity_accuracy": "Sadakat", "mean_rank": "Ortalama sıra"}
    rk = {x["method"]: x for x in R["summary_ranks"]}
    rows = [[lab[c]] + [tr(rk[m][c], 0 if c != "mean_rank" else 1) for m in METHODS] for c in lab]
    return ["Ölçüt", "Ham", "PCA", "AE"], rows, [5.0, 2.5, 2.5, 2.5], "lccc"


def _cards(method):
    c = pd.read_csv(OUT / "segment_cards.csv")
    return c[c["method"] == method].reset_index(drop=True)


def t_segments(method):
    c = _cards(method)
    rows = []
    for _, r in c.iterrows():
        rows.append([f"S{int(r['segment'])}", pct(r["share"]), pct(r["default_rate"]),
                     "[" + tr(100 * r["ci_low"], 1) + "; " + tr(100 * r["ci_high"], 1) + "]",
                     tr(r["lift"], 2), tr(r["median_AMT_INCOME_TOTAL"] / 1000, 0), tr(r["median_AMT_CREDIT"] / 1000, 0),
                     tr(r["median_AGE_YEARS"], 1), tr(r["median_EXT_SOURCE_MEAN"], 2),
                     tr(r["median_BUREAU_COUNT"], 0), tr(r["median_PREV_COUNT"], 0)])
    hdr = ["Seg.", "Pay", "Temerrüt", "%95 GA (%)", "Kaldıraç", "Gelir (bin)", "Kredi (bin)", "Yaş", "Dış skor",
           "Büro kredi", "Önceki başv."]
    return hdr, rows, [1.0, 1.3, 1.6, 2.0, 1.1, 1.5, 1.5, 1.1, 1.4, 1.5, 1.6], "ccccccccccc"


def t_segment_shares(method):
    c = _cards(method)
    rows = []
    for _, r in c.iterrows():
        rows.append([f"S{int(r['segment'])}", pct(r["female_share"]), pct(r["pensioner_share"]),
                     pct(r["no_bureau_share"]), pct(r["own_car_share"]), pct(r["own_realty_share"]),
                     re.sub(r"\((\d+)%\)", r"(%\1)", r["top_NAME_INCOME_TYPE"].replace("Working", "Çalışan")
                            .replace("Commercial associate", "Ticari çalışan"))])
    hdr = ["Seg.", "Kadın", "Emekli", "Büro kaydı yok", "Araç sahibi", "Konut sahibi", "En sık gelir tipi"]
    return hdr, rows, [1.2, 1.7, 1.7, 2.3, 2.0, 2.2, 3.9], "cccccc" + "l"


def t_gender():
    rows = []
    for m in METHODS:
        g = M[m]["gender_audit"]
        sh = pd.DataFrame(g["table"])
        col = [c for c in sh.columns if "female" in c.lower() or "kadın" in c.lower()]
        if col:
            lo, hi = sh[col[0]].min(), sh[col[0]].max()
            rng = pct(lo) + " – " + pct(hi)
        else:
            rng = "–"
        rows.append([MNAME[m], rng, tr(100 * g["max_abs_deviation"], 1) + " puan", tr(g["chi2"], 0),
                     "< 0,001" if g["chi2_p"] < 0.001 else tr(g["chi2_p"], 3), tr(g["cramers_v"], 3)])
    hdr = ["Model", "Kadın payı aralığı", "Genelden en büyük sapma", "χ²", "p", "Cramér V"]
    return hdr, rows, [3.2, 3.2, 3.0, 1.8, 1.6, 1.8], "lccccc"


def t_features():
    L = _labels()
    log_cols = set(R["preprocessing"]["log1p_columns"])
    rows = []
    for i, f in enumerate(R["features"]["active"], 1):
        rows.append([str(i), L.get(f, f), f.replace("_", "_\u200b"), BLOCK_TR[_block(f)], FEATURE_DEF.get(f, ""),
                     "✓" if f in log_cols else ""])
    hdr = ["No", "Ad", "Kod", "Blok", "Tanım", "Log"]
    return hdr, rows, [0.7, 2.9, 4.4, 1.8, 4.1, 1.1], "cllllc"


def t_passive():
    desc = {
        "NAME_CONTRACT_TYPE": "Sözleşme tipi (nakit kredi / döner kredi)",
        "FLAG_OWN_CAR": "Araç sahipliği", "FLAG_OWN_REALTY": "Konut sahipliği",
        "NAME_INCOME_TYPE": "Gelir tipi (çalışan, emekli, ticari çalışan, kamu …)",
        "NAME_EDUCATION_TYPE": "Eğitim düzeyi", "NAME_FAMILY_STATUS": "Medeni durum",
        "NAME_HOUSING_TYPE": "Konut tipi", "OCCUPATION_TYPE": "Meslek grubu",
        "EMPLOYED_ANOM": "DAYS_EMPLOYED = 365243 bayrağı", "HAS_BUREAU": "Kredi bürosu kaydı var mı",
        "HAS_PREV": "Önceki başvuru var mı",
    }
    rows = [[p, desc[p]] for p in R["features"]["passive"]]
    rows += [["CODE_GENDER", "Cinsiyet: yalnızca segment denetiminde kullanılır"],
             ["TARGET", "Temerrüt etiketi: yalnızca dış doğrulamada kullanılır"]]
    return ["Değişken", "Açıklama ve kullanım"], rows, [5.0, 10.0], "ll"


def t_config():
    rows = [
        ["Eksiklik eşiği", "%50", "Özellik seçimi"],
        ["Neredeyse sabit eşiği (en sık değer payı)", "%95", "Özellik seçimi"],
        ["Spearman korelasyon eşiği", "0,90", "Özellik seçimi"],
        ["Çarpıklık eşiği (log(1+x) dönüşümü)", "1,0", "Ön işleme"],
        ["Kırpma sınırı", "±5", "Ön işleme"],
        ["PCA açıklanan varyans eşiği", "%90 → d = 22", "Boyut"],
        ["AE gizli katman adayları", "(32), (64, 32), (128, 64)", "Mimari seçimi"],
        ["AE aktivasyon / optimizasyon", "tanh / Adam (öğrenme oranı 0,001)", "AE eğitimi"],
        ["AE L2 cezası (α) / küme boyu", "0,0001 / 256", "AE eğitimi"],
        ["AE erken durdurma", "%10 doğrulama, 10 epok sabır, en fazla 200 epok", "AE eğitimi"],
        ["AE eğitim satırı üst sınırı", "100.000", "AE eğitimi"],
        ["k aralığı / izin verilen aralık", "2–12 / 3–8", "k seçimi"],
        ["En küçük segment payı", "%2", "k seçimi"],
        ["K-Means başlatma sayısı", "10 (taramada 4)", "Kümeleme"],
        ["Silhouette örneklemi", "15.000 (k seçimi), 3 × 20.000 (karşılaştırma)", "İç geçerlilik"],
        ["Çapraz uyum kat sayısı", "5", "Risk AUC"],
        ["Bootstrap tekrar sayısı", "500", "AUC güven aralığı"],
        ["Kararlılık tekrar sayısı / değerlendirme kümesi", "10 / %20", "ARI"],
        ["Karar ağacı derinliği / en küçük yaprak", "4 / 200", "Açıklanabilirlik"],
        ["Rastgelelik tohumu", "42", "Tümü"],
    ]
    return ["Ayar", "Değer", "Kullanıldığı adım"], rows, [5.6, 6.2, 3.2], "lll"


def tree_rules(method="raw"):
    """Karar ağacı kuralları; sklearn çıktısındaki 'class' ve ondalık noktalar Türkçeleştirilir."""
    txt = (OUT / f"surrogate_tree_rules_{method}.txt").read_text(encoding="utf-8").rstrip()
    txt = txt.replace("class:", "segment:").replace("<=", "≤")
    txt = re.sub(r"(?<![\w.])(\d+\.\d+)(?![\w.])", lambda m: tr(float(m.group(1)), 2), txt)
    return txt
