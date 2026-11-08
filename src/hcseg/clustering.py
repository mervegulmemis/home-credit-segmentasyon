"""K-Means, k seçimi ve etiket hizalama."""
from __future__ import annotations

import time

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import KMeans
from sklearn.metrics import calinski_harabasz_score, davies_bouldin_score, silhouette_score


def fit_kmeans(Z, k: int, n_init: int, seed: int) -> KMeans:
    return KMeans(n_clusters=k, n_init=n_init, random_state=seed).fit(Z)


def k_sweep(Z, k_range, n_init: int, sil_idx: np.ndarray, seed: int) -> pd.DataFrame:
    """Her k için inertia, Silhouette (sabit örneklemde), Davies–Bouldin, CH ve en küçük segment payı."""
    rows = []
    for k in k_range:
        t = time.perf_counter()
        km = fit_kmeans(Z, k, n_init, seed)
        lab = km.labels_
        rows.append({
            "k": k,
            "inertia": float(km.inertia_),
            "silhouette": float(silhouette_score(Z[sil_idx], lab[sil_idx])),
            "davies_bouldin": float(davies_bouldin_score(Z, lab)),
            "calinski_harabasz": float(calinski_harabasz_score(Z, lab)),
            "min_share": float(np.bincount(lab, minlength=k).min() / len(lab)),
            "seconds": time.perf_counter() - t,
        })
    return pd.DataFrame(rows)


def kneedle(ks, inertia) -> int:
    """Dirsek noktası: normalize eğrinin uç noktaları birleştiren doğruya en uzak noktası."""
    x = np.asarray(ks, float)
    y = np.asarray(inertia, float)
    xn = (x - x.min()) / (x.max() - x.min())
    yn = (y - y.min()) / (y.max() - y.min())
    line = 1.0 - xn                      # azalan eğri: (0,1) → (1,0)
    return int(x[np.argmax(line - yn)])


def choose_k(sweeps: dict[str, pd.DataFrame], allowed=(3, 10), min_share=0.02,
             override: int | None = None):
    """Üç uzayda Silhouette (↑) ve DB (↓) sıralamalarının ortalaması en iyi olan k.

    Yalnızca izin verilen aralıktaki ve tüm uzaylarda en küçük segment payı ≥ min_share
    olan k'lar aday olur. Eşitlikte küçük k seçilir. TARGET kullanılmaz.
    """
    frames = []
    for m, df in sweeps.items():
        d = df.set_index("k")
        frames.append(pd.DataFrame({
            f"{m}_sil_rank": d["silhouette"].rank(ascending=False),
            f"{m}_db_rank": d["davies_bouldin"].rank(ascending=True),
            f"{m}_min_share": d["min_share"],
            f"{m}_elbow": kneedle(d.index, d["inertia"]),
        }))
    tab = pd.concat(frames, axis=1)
    rank_cols = [c for c in tab.columns if c.endswith("_rank")]
    share_cols = [c for c in tab.columns if c.endswith("_min_share")]
    tab["mean_rank"] = tab[rank_cols].mean(axis=1)
    tab["eligible"] = (tab.index >= allowed[0]) & (tab.index <= allowed[1]) & \
                      (tab[share_cols].min(axis=1) >= min_share)
    elig = tab[tab["eligible"]]
    auto_k = int(elig["mean_rank"].idxmin()) if len(elig) else int(tab["mean_rank"].idxmin())
    k = int(override) if override else auto_k
    return k, auto_k, tab.reset_index()


def relabel_by_size(labels: np.ndarray):
    """Segmentleri büyükten küçüğe 0..k-1 olarak yeniden numaralar. (yeni etiketler, eşleme)"""
    counts = np.bincount(labels)
    order = np.argsort(-counts, kind="stable")
    mapping = np.empty_like(order)
    mapping[order] = np.arange(len(order))
    return mapping[labels], mapping


def align_labels(ref: np.ndarray, other: np.ndarray, k: int):
    """Macar algoritması: `other` etiketlerini `ref` ile en çok çakışacak şekilde yeniden adlandırır."""
    C = np.zeros((k, k), dtype=np.int64)
    np.add.at(C, (ref, other), 1)
    r, c = linear_sum_assignment(-C)
    mapping = np.empty(k, dtype=int)
    mapping[c] = r
    return mapping[other], mapping


def predict_segments(bundle: dict, F: pd.DataFrame, method: str = "pca") -> np.ndarray:
    """Kaydedilmiş modelle (segmentation_model.joblib) yeni müşterileri segmentler.

    F: build_customer_table çıktısı (en az bundle["features"] sütunları). Dönen: 1..k segment numarası.
    """
    X = bundle["preprocessor"].transform(F[bundle["features"]])
    m = bundle["models"][method]
    raw = m["kmeans"].predict(m["representation"].transform(X))
    return m["mapping"][raw] + 1
