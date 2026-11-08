"""Değerlendirme: iç geçerlilik, segment-temelli risk AUC, ARI kararlılığı, açıklanabilirlik, adillik.

Tanımlar PLAN.md §7 ile birebir aynıdır.
"""
from __future__ import annotations

import time
from typing import Callable

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, adjusted_rand_score, calinski_harabasz_score,
                             davies_bouldin_score, f1_score, normalized_mutual_info_score,
                             roc_auc_score, roc_curve, silhouette_score)
from sklearn.model_selection import StratifiedKFold, cross_val_predict, train_test_split
from sklearn.tree import DecisionTreeClassifier, export_text

from .clustering import fit_kmeans


# --------------------------------------------------------------------------- iç geçerlilik
def internal_metrics(Z, labels, sample: int, repeats: int, seed: int) -> dict:
    """Silhouette (tekrarlı örneklem ortalaması), Davies–Bouldin, Calinski–Harabasz."""
    rng = np.random.default_rng(seed)
    sils = []
    for _ in range(repeats):
        idx = rng.choice(len(Z), size=min(sample, len(Z)), replace=False)
        sils.append(silhouette_score(Z[idx], labels[idx]))
    return {
        "silhouette": float(np.mean(sils)),
        "silhouette_sd": float(np.std(sils)),
        "davies_bouldin": float(davies_bouldin_score(Z, labels)),
        "calinski_harabasz": float(calinski_harabasz_score(Z, labels)),
    }


# --------------------------------------------------------------------------- risk
def wilson_ci(pos, n, z: float = 1.96):
    pos = np.asarray(pos, float)
    n = np.asarray(n, float)
    p = pos / n
    den = 1 + z ** 2 / n
    centre = (p + z ** 2 / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / den
    return centre - half, centre + half


def segment_risk_table(labels, y) -> pd.DataFrame:
    labels = np.asarray(labels)
    y = np.asarray(y)
    k = labels.max() + 1
    n = np.bincount(labels, minlength=k)
    pos = np.bincount(labels, weights=y, minlength=k)
    lo, hi = wilson_ci(pos, n)
    overall = y.mean()
    return pd.DataFrame({
        "segment": np.arange(k) + 1, "n": n, "share": n / n.sum(), "defaults": pos.astype(int),
        "default_rate": pos / n, "ci_low": lo, "ci_high": hi, "lift": (pos / n) / overall,
    })


def crossfit_segment_scores(labels, y, folds: int, seed: int) -> np.ndarray:
    """Her müşteriye, KENDİ katı dışındaki müşterilerden hesaplanan segment temerrüt oranı."""
    labels = np.asarray(labels)
    y = np.asarray(y, float)
    k = labels.max() + 1
    s = np.empty(len(y))
    skf = StratifiedKFold(n_splits=folds, shuffle=True, random_state=seed)
    for tr, te in skf.split(labels, y):
        n = np.bincount(labels[tr], minlength=k)
        pos = np.bincount(labels[tr], weights=y[tr], minlength=k)
        rate = np.where(n > 0, pos / np.maximum(n, 1), y[tr].mean())
        s[te] = rate[labels[te]]
    return s


def cramers_v(table: np.ndarray) -> tuple[float, float, float]:
    chi2, p, _, _ = chi2_contingency(table)
    n = table.sum()
    r, c = table.shape
    v = np.sqrt(chi2 / (n * (min(r, c) - 1)))
    return float(chi2), float(p), float(v)


def risk_summary(labels, y, folds: int, seed: int) -> tuple[dict, np.ndarray]:
    """Segment-temelli risk ayrıştırma ölçütleri + çapraz uyumlu skor vektörü."""
    labels = np.asarray(labels)
    y = np.asarray(y)
    tab = segment_risk_table(labels, y)
    s_cf = crossfit_segment_scores(labels, y, folds, seed)
    s_in = tab["default_rate"].to_numpy()[labels]
    auc_cf = roc_auc_score(y, s_cf)
    k = labels.max() + 1
    ct = np.zeros((k, 2))
    np.add.at(ct, (labels, y.astype(int)), 1)
    chi2, p, v = cramers_v(ct)
    rates = tab["default_rate"].to_numpy()
    return {
        "auc": float(auc_cf),
        "auc_in_sample": float(roc_auc_score(y, s_in)),
        "gini": float(2 * auc_cf - 1),
        "max_min_ratio": float(rates.max() / rates.min()),
        "top_lift": float(tab["lift"].max()),
        "rate_min": float(rates.min()),
        "rate_max": float(rates.max()),
        "chi2": chi2, "chi2_p": p, "cramers_v": v,
    }, s_cf


def bootstrap_auc(scores: dict[str, np.ndarray], y, n_boot: int, seed: int):
    """Her yöntemin AUC'si için %95 GA ve yöntem çiftleri için EŞLİ bootstrap fark GA'sı."""
    y = np.asarray(y)
    rng = np.random.default_rng(seed)
    names = list(scores)
    boot = {m: np.empty(n_boot) for m in names}
    for b in range(n_boot):
        idx = rng.integers(0, len(y), len(y))
        yb = y[idx]
        for m in names:
            boot[m][b] = roc_auc_score(yb, scores[m][idx])
    ci = {m: (float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))) for m, v in boot.items()}
    diffs = {}
    for i, a in enumerate(names):
        for bname in names[i + 1:]:
            d = boot[a] - boot[bname]
            diffs[f"{a}-{bname}"] = {
                "mean": float(d.mean()),
                "ci": (float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))),
                "share_positive": float((d > 0).mean()),
            }
    return ci, diffs


def roc_points(score, y):
    fpr, tpr, _ = roc_curve(y, score)
    return fpr, tpr


def supervised_reference_auc(X, y, folds: int, seed: int) -> tuple[float, np.ndarray]:
    """Gözetimli tavan: aynı özelliklerle lojistik regresyon, k-katlı CV olasılıkları."""
    lr = LogisticRegression(max_iter=2000)
    skf = StratifiedKFold(n_splits=folds, shuffle=True, random_state=seed)
    p = cross_val_predict(lr, X, y, cv=skf, method="predict_proba")[:, 1]
    return float(roc_auc_score(y, p)), p


# --------------------------------------------------------------------------- kararlılık
def stability_ari(X, make_rep: Callable[[int], object], k: int, cfg,
                  ref_labels_eval: np.ndarray | None = None, log=print) -> pd.DataFrame:
    """PLAN.md §7.3: sabit değerlendirme kümesi E; havuz iki ayrık yarıya bölünür,
    her yarıda temsil + K-Means sıfırdan eğitilir, E üzerindeki iki etiketleme ARI ile karşılaştırılır.

    make_rep(seed) her çağrıda eğitilmemiş yeni bir temsil nesnesi döndürmelidir.
    Dönen tablo: tekrar başına ARI(A,B) ve (verilirse) ARI(A, ana model), ARI(B, ana model).
    """
    rng = np.random.default_rng(cfg.seed + 1000)
    n = len(X)
    perm = rng.permutation(n)
    n_eval = int(round(cfg.stability_eval_share * n))
    eval_idx, pool = perm[:n_eval], perm[n_eval:]
    X_eval = X[eval_idx]

    rows = []
    for b in range(cfg.stability_reps):
        t = time.perf_counter()
        p = rng.permutation(pool)
        halves = (p[: len(p) // 2], p[len(p) // 2:])
        labs = []
        for h, idx in enumerate(halves):
            seed = cfg.seed + 10 * b + h
            rep = make_rep(seed).fit(X[idx])
            km = fit_kmeans(rep.transform(X[idx]), k, cfg.kmeans_n_init, seed)
            labs.append(km.predict(rep.transform(X_eval)))
        row = {"rep": b + 1, "ari_halves": adjusted_rand_score(labs[0], labs[1]),
               "seconds": time.perf_counter() - t}
        if ref_labels_eval is not None:
            row["ari_A_vs_full"] = adjusted_rand_score(ref_labels_eval, labs[0])
            row["ari_B_vs_full"] = adjusted_rand_score(ref_labels_eval, labs[1])
        rows.append(row)
        log(f"    tekrar {b + 1}/{cfg.stability_reps}: ARI={row['ari_halves']:.3f} "
            f"({row['seconds']:.0f} sn)")
    return pd.DataFrame(rows)


def stability_eval_indices(n: int, cfg) -> np.ndarray:
    """stability_ari ile aynı E kümesini üretir (ana modelin E etiketlerini almak için)."""
    rng = np.random.default_rng(cfg.seed + 1000)
    perm = rng.permutation(n)
    return perm[: int(round(cfg.stability_eval_share * n))]


# --------------------------------------------------------------------------- açıklanabilirlik
def surrogate_tree(F: pd.DataFrame, labels, depth: int, seed: int, feature_names=None):
    """Segmentleri orijinal birimli özelliklerden tahmin eden sığ karar ağacı (sadakat ölçümü)."""
    Xtr, Xte, ytr, yte = train_test_split(F.to_numpy(float), labels, test_size=0.3,
                                          random_state=seed, stratify=labels)
    tree = DecisionTreeClassifier(max_depth=depth, min_samples_leaf=200, random_state=seed)
    tree.fit(Xtr, ytr)
    pred = tree.predict(Xte)
    names = feature_names or list(F.columns)
    k = int(np.max(labels)) + 1
    rules = export_text(tree, feature_names=names, class_names=[f"S{i + 1}" for i in range(k)],
                        decimals=2, show_weights=False)
    return {
        "fidelity_accuracy": float(accuracy_score(yte, pred)),
        "fidelity_macro_f1": float(f1_score(yte, pred, average="macro")),
    }, tree, rules


def agreement(labels: dict[str, np.ndarray]) -> tuple[pd.DataFrame, pd.DataFrame]:
    names = list(labels)
    ari = pd.DataFrame(np.eye(len(names)), index=names, columns=names)
    nmi = ari.copy()
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            ari.loc[a, b] = ari.loc[b, a] = adjusted_rand_score(labels[a], labels[b])
            nmi.loc[a, b] = nmi.loc[b, a] = normalized_mutual_info_score(labels[a], labels[b])
    return ari, nmi


# --------------------------------------------------------------------------- adillik
def gender_audit(labels, gender: pd.Series) -> tuple[pd.DataFrame, dict]:
    g = pd.Series(gender).reset_index(drop=True)
    ok = g.isin(["F", "M"]).to_numpy()
    lab = np.asarray(labels)[ok]
    female = (g[ok] == "F").to_numpy()
    k = np.asarray(labels).max() + 1
    n = np.bincount(lab, minlength=k)
    f = np.bincount(lab, weights=female, minlength=k)
    tab = pd.DataFrame({"segment": np.arange(k) + 1, "n": n, "female_share": f / n})
    ct = np.column_stack([f, n - f])
    chi2, p, v = cramers_v(ct)
    overall = female.mean()
    return tab, {"overall_female_share": float(overall), "chi2": chi2, "chi2_p": p,
                 "cramers_v": v,
                 "max_abs_deviation": float(np.max(np.abs(tab["female_share"] - overall)))}


# --------------------------------------------------------------------------- profiller
def segment_profiles(F: pd.DataFrame, Xs: np.ndarray, labels, cols) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(z-farkı tablosu, medyan tablosu). z-farkı: ölçeklenmiş uzayda segment ortalaması − genel ortalama
    (StandardScaler sonrası birimi standart sapmadır)."""
    labels = np.asarray(labels)
    k = labels.max() + 1
    Xs = pd.DataFrame(Xs, columns=cols)
    z = Xs.groupby(labels).mean() - Xs.mean()
    med = F[cols].groupby(labels).median()
    z.index = med.index = np.arange(k) + 1
    return z, med


def passive_profile(df: pd.DataFrame, labels, cols) -> pd.DataFrame:
    """Pasif kategorik değişkenlerde her segmentin en sık kategorisi ve payı."""
    out = []
    lab = np.asarray(labels)
    for c in cols:
        for s in range(lab.max() + 1):
            vc = df.loc[lab == s, c].value_counts(normalize=True, dropna=False)
            out.append({"segment": s + 1, "variable": c, "top_category": str(vc.index[0]),
                        "top_share": float(vc.iloc[0])})
    return pd.DataFrame(out)
