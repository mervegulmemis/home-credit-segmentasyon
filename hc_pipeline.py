# %% [markdown]
# # Home Credit — Denetimsiz Müşteri Segmentasyonu
#
# **Üç model, aynı k:** Ham K-Means (taban) · PCA + K-Means · Autoencoder + K-Means
#
# Bu dosya hem betik (`python hc_pipeline.py`) hem not defteri kaynağıdır (`# %%` hücreleri;
# `python build_notebook.py` ile `.ipynb` üretilir). Yöntem kararlarının gerekçeleri `PLAN.md`'dedir.
#
# Kurallar:
# - `TARGET` kümelemeye ve hiçbir seçime (özellik, d, mimari, k) girmez; yalnızca dış doğrulamadır.
# - `CODE_GENDER` özellik değildir; yalnızca segmentlerdeki dağılımı denetlenir.
# - PCA ve Autoencoder **aynı boyut d** ile karşılaştırılır.
#
# Ortam değişkenleri: `HC_DATA_DIR`, `HC_OUT_DIR`, `HC_SAMPLE` (hızlı deneme için alt örneklem),
# `HC_FAST=1` (az tekrar), `HC_K` (k'yı sabitle), `HC_CACHE=0` (önbelleği kapat).

# %%
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
sys.path.insert(0, str(ROOT / "src"))

import matplotlib

IN_NOTEBOOK = "ipykernel" in sys.modules
if not IN_NOTEBOOK:
    matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import joblib

from hcseg import clustering as cl
from hcseg import data
from hcseg import evaluation as ev
from hcseg import features as fe
from hcseg import plots as pl
from hcseg import preprocess as pp
from hcseg import representations as rp
from hcseg.config import Config
from hcseg.utils import cached, timer, write_json

pd.set_option("display.width", 160)
pd.set_option("display.max_columns", 30)
T0 = time.perf_counter()


def log(msg):
    print(msg, flush=True)


cfg = Config()
OUT = cfg.out_dir
RESULTS: dict = {"config": {"sample": cfg.sample, "fast": cfg.fast, "seed": cfg.seed,
                            "data_dir": str(cfg.data_dir)}}


def show(fig, name):
    """Grafiği outputs/ altına kaydeder; not defterindeyse ekranda da gösterir."""
    pl.save(fig, OUT / name)
    if IN_NOTEBOOK:
        from IPython.display import display
        display(fig)
    plt.close(fig)


log(f"Veri: {cfg.data_dir}\nÇıktı: {OUT}\nÖrneklem: {cfg.sample or 'tümü'} · "
    f"hızlı mod: {cfg.fast} · önbellek: {cfg.use_cache}")

# %% [markdown]
# ## 1. Veri yükleme
# Üç tablo okunur; yalnızca kullanılan sütunlar belleğe alınır.

# %%
with timer("Tablolar yükleniyor", log):
    app, bureau, prev = data.load_tables(cfg.data_dir, cfg.sample, cfg.seed)
log(f"application_train: {app.shape}  bureau: {bureau.shape}  previous_application: {prev.shape}")
log(f"Temerrüt oranı (TARGET=1): {app['TARGET'].mean():.4f}")
RESULTS["data"] = {
    "n_customers": len(app), "n_bureau_rows": len(bureau), "n_prev_rows": len(prev),
    "target_rate": float(app["TARGET"].mean()),
    "employed_anomaly_share": float((app["DAYS_EMPLOYED"] == fe.EMPLOYED_ANOMALY).mean()),
    "gender_xna": int((app["CODE_GENDER"] == "XNA").sum()),
}

# %% [markdown]
# ## 2–3. Temizlik ve özellik mühendisliği
# - `DAYS_EMPLOYED = 365243` (emekliler) → çalışma süresi 0, `EMPLOYED_ANOM` bayrağı (pasif).
# - Oranlar: kredi/gelir, taksit/gelir, vade (kredi/taksit), mal/kredi, kişi başı gelir, çalışma/yaş.
# - Bureau ve önceki başvurular müşteri başına toplulaştırılır; kaydı olmayanlarda sayı/toplam = 0.

# %%
with timer("Müşteri tablosu (özellik mühendisliği)", log):
    df = cached(cfg, "customer_table", fe.build_customer_table, app, bureau, prev)
del app, bureau, prev
RESULTS["data"].update({
    "has_bureau_share": float(df["HAS_BUREAU"].mean()),
    "has_prev_share": float(df["HAS_PREV"].mean()),
    "n_candidates": len([c for c in fe.ACTIVE_CANDIDATES if c in df.columns]),
})
log(f"Müşteri tablosu: {df.shape}  ·  bureau kaydı olan: {df['HAS_BUREAU'].mean():.1%}  ·  "
    f"önceki başvurusu olan: {df['HAS_PREV'].mean():.1%}")

# %% [markdown]
# ## 4. Özellik seçimi (TARGET kullanılmadan)
# Eksiklik > %50 → elenir · en sık değer payı > %95 → "neredeyse sabit", elenir ·
# Spearman |r| > 0,90 → öncelik sırası düşük olan atılır.

# %%
active, sel_report, corr = fe.select_features(df, cfg)
sel_report.to_csv(OUT / "feature_selection.csv", index=False)
F = df[active].copy()                      # orijinal birimli aktif özellikler
y = df["TARGET"].to_numpy().astype(int)
gender = df["CODE_GENDER"]
log(f"Aday: {len(sel_report)}  →  seçilen aktif özellik: {len(active)}")
display_cols = ["feature", "label", "missing", "dominant_share", "reason", "correlated_with", "abs_spearman"]
print(sel_report.loc[sel_report["status"] == "dropped", display_cols].to_string(index=False))
RESULTS["features"] = {
    "active": active, "n_active": len(active),
    "dropped": sel_report.loc[sel_report["status"] == "dropped",
                              ["feature", "reason", "correlated_with", "abs_spearman"]],
    "passive": fe.PASSIVE,
}
show(pl.plot_corr(corr), "02_korelasyon_matrisi.png")

# %%
eda_cols = [c for c in ["AMT_INCOME_TOTAL", "AMT_CREDIT", "CREDIT_INCOME_RATIO", "ANNUITY_INCOME_RATIO",
                        "CREDIT_TERM", "AGE_YEARS", "EMPLOYED_YEARS", "EXT_SOURCE_MEAN",
                        "BUREAU_COUNT", "BUREAU_DEBT_SUM", "PREV_COUNT", "PREV_REFUSED_RATIO"]
            if c in active]
show(pl.plot_eda(F, eda_cols, log_cols={"AMT_INCOME_TOTAL", "AMT_CREDIT", "BUREAU_DEBT_SUM"}),
     "01_eda_dagilimlar.png")

# %% [markdown]
# ## 5. Ön işleme
# `medyan doldurma → log1p (çarpıklık > 1) → StandardScaler → [-5, 5] kırpma → MFA blok ağırlığı`.
#
# **Blok ağırlığı neden?** Aktif özelliklerin yaklaşık yarısı bureau ve önceki başvuru tablolarından gelir ve
# bu sütunlar birbiriyle güçlü ilişkilidir. Ağırlıksız K-Means'te segmentler neredeyse yalnızca kredi
# geçmişiyle belirlenir; yani sonuç, hangi tablodan kaç sütun türettiğimize bağlı kalır. Çoklu Faktör Analizi
# (MFA) yaklaşımında her tablo bloğunun sütunları 1/√λ₁ ile ölçeklenir (λ₁: bloğun en büyük özdeğeri);
# böylece üç tablo uzaklıklara eşit "söz hakkıyla" girer. `HC_BLOCK_WEIGHT=0` ile kapatılabilir.
#
# Sonuç matrisi **X**, üç modelin ortak girdisi ve iç geçerlilik ölçütlerinin **ortak uzayı**dır.

# %%
blocks = [fe.feature_block(c) for c in active] if cfg.block_weighting else None
pre = pp.build_preprocessor(cfg.skew_threshold, cfg.clip_value, blocks).fit(F)
X = pre.transform(F)
log_cols = [c for c, m in zip(active, pre.named_steps["log"].log_mask_) if m]
X_std = pre[:-1].transform(F)              # blok ağırlığından önceki (standart) uzay — profiller için
clip_share = float((np.abs(X_std) >= cfg.clip_value).mean())
bw = pre.named_steps["block"]
block_info = pd.DataFrame({
    "blok": [fe.BLOCK_NAMES[b] for b in dict.fromkeys(blocks or [])],
    "özellik sayısı": [sum(1 for x in blocks if x == b) for b in dict.fromkeys(blocks or [])],
    "λ1": [bw.block_lambda1_[b] for b in dict.fromkeys(blocks or [])],
    "ağırlık 1/√λ1": [1 / np.sqrt(bw.block_lambda1_[b]) for b in dict.fromkeys(blocks or [])],
}) if blocks else pd.DataFrame()
log(f"X: {X.shape}  ·  log1p uygulanan: {len(log_cols)} sütun  ·  kırpılan hücre payı: {clip_share:.4%}")
print(block_info.round(3).to_string(index=False))
RESULTS["preprocessing"] = {"log1p_columns": log_cols, "clipped_cell_share": clip_share,
                            "block_weighting": cfg.block_weighting, "blocks": block_info}

# %% [markdown]
# ## 6. PCA ve ortak boyut d
# d = kümülatif açıklanan varyansın %90'ı geçtiği en küçük bileşen sayısı. Autoencoder darboğazı da **d**.

# %%
from sklearn.decomposition import PCA

pca_all = PCA(random_state=cfg.seed).fit(X)
evr = pca_all.explained_variance_ratio_
d = int(np.searchsorted(np.cumsum(evr), cfg.pca_variance) + 1)
log(f"d = {d} bileşen  →  açıklanan varyans {np.cumsum(evr)[d - 1]:.3f}")
RESULTS["pca"] = {"d": d, "explained_at_d": float(np.cumsum(evr)[d - 1]),
                  "explained_variance_ratio": evr,
                  "pc1_top_loadings": dict(sorted(zip(active, pca_all.components_[0]),
                                                  key=lambda t: -abs(t[1]))[:8]),
                  "pc2_top_loadings": dict(sorted(zip(active, pca_all.components_[1]),
                                                  key=lambda t: -abs(t[1]))[:8])}
show(pl.plot_pca_variance(evr, d, cfg.pca_variance), "03_pca_varyans.png")

# %% [markdown]
# ## 7. Autoencoder: mimari seçimi ve yeniden oluşturma hatası
# - Bölme: %80 eğitim / %20 **test** (yalnızca son raporlama). Eğitimin %20'si mimari seçimi için **doğrulama**.
# - Mimari yalnızca doğrulama yeniden oluşturma MSE'sine göre seçilir (kümeleme ölçütü ve TARGET kullanılmaz).
# - Hinton & Salakhutdinov (2006) karşılaştırmasının tablo verisine uyarlanması: d = 2…20 için test MSE
#   (PCA, doğrusal olmayan AE ve doğrusal AE kontrolü — doğrusal AE'nin optimumu PCA alt uzayıdır).

# %%
rng = np.random.default_rng(cfg.seed)
perm = rng.permutation(len(X))
n_te = int(0.2 * len(X))
te_idx, tr_idx = perm[:n_te], perm[n_te:]
n_val = int(0.2 * len(tr_idx))
val_idx, tr2_idx = tr_idx[:n_val], tr_idx[n_val:]


def fit_ae(Xfit, d_, hidden, activation="tanh", seed=None):
    return rp.make_representation("ae", d_, cfg, hidden=hidden, activation=activation, seed=seed).fit(Xfit)


arch_rows = []
for hidden in cfg.ae_hidden_grid:
    key = "x".join(map(str, hidden))
    with timer(f"AE mimari {hidden}, d={d}", log):
        ae_h = cached(cfg, f"ae_arch_{key}_d{d}", fit_ae, X[tr2_idx], d, hidden)
    arch_rows.append({"hidden": str(hidden), "val_mse": ae_h.reconstruction_error(X[val_idx]),
                      "epochs": len(ae_h.loss_curve_), "seconds": ae_h.fit_time_,
                      "n_params": int(sum(w.size for w in ae_h.mlp_.coefs_) +
                                      sum(b.size for b in ae_h.mlp_.intercepts_))})
arch = pd.DataFrame(arch_rows)
best_hidden = cfg.ae_hidden_grid[int(arch["val_mse"].idxmin())]
hkey = "x".join(map(str, best_hidden))
print(arch.to_string(index=False))
log(f"Seçilen mimari: {X.shape[1]} → {' → '.join(map(str, best_hidden))} → {d} → "
    f"{' → '.join(map(str, best_hidden[::-1]))} → {X.shape[1]}")
RESULTS["ae"] = {"architecture_search": arch, "selected_hidden": list(best_hidden),
                 "activation": "tanh", "max_train_rows": cfg.ae_max_train}

# %%
sweep_rows = []
for d_ in sorted(set(cfg.dim_sweep) | {d}):
    pca_d = rp.PCARep(d_, cfg.seed).fit(X[tr_idx])
    with timer(f"Boyut taraması d={d_}", log):
        ae_d = cached(cfg, f"ae_sweep_{hkey}_d{d_}", fit_ae, X[tr_idx], d_, best_hidden)
        lin_d = cached(cfg, f"ae_linear_d{d_}", fit_ae, X[tr_idx], d_, (), "identity")
    sweep_rows.append({"d": d_, "pca_mse": pca_d.reconstruction_error(X[te_idx]),
                       "ae_mse": ae_d.reconstruction_error(X[te_idx]),
                       "linear_ae_mse": lin_d.reconstruction_error(X[te_idx]),
                       "ae_epochs": len(ae_d.loss_curve_), "ae_seconds": ae_d.fit_time_})
dim_sweep = pd.DataFrame(sweep_rows)
dim_sweep["ae_vs_pca_pct"] = 100 * (dim_sweep["ae_mse"] / dim_sweep["pca_mse"] - 1)
dim_sweep.to_csv(OUT / "dimension_sweep.csv", index=False)
print(dim_sweep.round(4).to_string(index=False))
RESULTS["dimension_sweep"] = dim_sweep
show(pl.plot_dim_sweep(dim_sweep, d), "05_yeniden_olusturma_boyut.png")

# %% [markdown]
# ## 8. Üç temsil ve k seçimi
# Nihai temsiller tüm müşterilerde öğrenilir (AE en fazla 100 bin satırla eğitilir, sonra herkes kodlanır).
# k = 2…12 için her uzayda dirsek, Silhouette (sabit 15 bin örneklem) ve Davies–Bouldin hesaplanır.
# Kural: k ∈ [3, 8], tüm uzaylarda en küçük segment ≥ %2, Silhouette ve DB sıralamalarının ortalaması en iyi.

# %%
reps = {"raw": rp.Identity().fit(X), "pca": rp.PCARep(d, cfg.seed).fit(X)}
with timer("Nihai Autoencoder (tüm veri)", log):
    reps["ae"] = cached(cfg, f"ae_final_{hkey}_d{d}", fit_ae, X, d, best_hidden)
show(pl.plot_ae_curves(reps["ae"]), "04_ae_ogrenme_egrisi.png")
RESULTS["ae"].update({"final_epochs": len(reps["ae"].loss_curve_),
                      "final_fit_seconds": reps["ae"].fit_time_,
                      "final_best_val_r2": float(np.max(reps["ae"].validation_scores_))})
Z = {m: reps[m].transform(X) for m in rp.METHODS}

sil_idx = np.random.default_rng(cfg.seed + 7).choice(len(X), min(cfg.silhouette_sample, len(X)), replace=False)
sweeps = {}
for m in rp.METHODS:
    with timer(f"k taraması — {rp.METHOD_LABELS[m]}", log):
        sweeps[m] = cached(cfg, f"ksweep_{m}_d{d}_{hkey}", cl.k_sweep, Z[m], cfg.k_range,
                           cfg.kmeans_n_init_sweep, sil_idx, cfg.seed)
k, auto_k, ktab = cl.choose_k(sweeps, cfg.k_allowed, cfg.min_segment_share, cfg.k_override)
ksel = pd.concat({m: s.set_index("k") for m, s in sweeps.items()}, axis=1)
ksel.to_csv(OUT / "k_selection.csv")
print(ktab.round(3).to_string(index=False))
log(f"Otomatik kural: k = {auto_k}  ·  kullanılan k = {k}" + ("  (HC_K ile sabitlendi)" if cfg.k_override else ""))
RESULTS["k_selection"] = {"k": k, "auto_k": auto_k, "table": ktab,
                          "sweeps": {m: s for m, s in sweeps.items()}}
show(pl.plot_k_selection(sweeps, k), "06_k_secimi.png")

# %% [markdown]
# ## 9. Nihai kümeleme (aynı k, n_init = 10)
# PCA modelinin segmentleri büyüklüğe göre numaralanır; Ham ve AE etiketleri Macar algoritmasıyla PCA'ya
# hizalanır (en çok örtüşen segment aynı numarayı alır).

# %%
km, labels, mapping, fit_seconds = {}, {}, {}, {}
for m in ("pca", "raw", "ae"):
    t = time.perf_counter()
    km[m] = cl.fit_kmeans(Z[m], k, cfg.kmeans_n_init, cfg.seed)
    fit_seconds[m] = reps[m].fit_time_ + (time.perf_counter() - t)
    if m == "pca":
        labels[m], mapping[m] = cl.relabel_by_size(km[m].labels_)
    else:
        labels[m], mapping[m] = cl.align_labels(labels["pca"], km[m].labels_, k)
    log(f"{rp.METHOD_LABELS[m]:<15} segment büyüklükleri: {np.bincount(labels[m], minlength=k).tolist()}  "
        f"({fit_seconds[m]:.1f} sn)")
risk_tabs = {m: ev.segment_risk_table(labels[m], y) for m in rp.METHODS}

# %% [markdown]
# ## 10. İç geçerlilik — ortak uzayda
# Üç etiketleme aynı ön işlenmiş uzay **X**'te değerlendirilir (kendi uzaylarındaki değerler ayrıca verilir).
# Not: Ham K-Means doğrudan X'te optimize edildiği için bu ölçütlerde yapısal avantajlıdır.

# %%
internal = {}
for m in rp.METHODS:
    internal[m] = {
        "common": ev.internal_metrics(X, labels[m], cfg.silhouette_sample_eval, cfg.silhouette_repeats, cfg.seed),
        "own": ev.internal_metrics(Z[m], labels[m], cfg.silhouette_sample_eval, cfg.silhouette_repeats, cfg.seed),
    }
print(pd.DataFrame({m: {**{f"{kk}_ortak": v for kk, v in internal[m]["common"].items()},
                        **{f"{kk}_kendi": v for kk, v in internal[m]["own"].items()}}
                    for m in rp.METHODS}).round(3))

# %% [markdown]
# ## 11. Temerrüt ayrıştırma — kümeler için AUC
# Skor: müşterinin segmentinin temerrüt oranı, **5 katlı çapraz uyumla** (oran diğer 4 kattan hesaplanır).
# AUC = rastgele bir temerrütlü müşterinin, rastgele bir temerrütsüz müşteriden daha riskli segmentte olma
# olasılığı (eşitlikte ½). 500 bootstrap ile %95 GA; yöntem farkları için eşli bootstrap.
# Referans tavan: aynı X ile gözetimli lojistik regresyon (5 katlı CV).

# %%
risk, scores = {}, {}
for m in rp.METHODS:
    risk[m], scores[m] = ev.risk_summary(labels[m], y, cfg.cv_folds, cfg.seed)
with timer("Bootstrap AUC güven aralıkları", log):
    auc_ci, auc_diffs = ev.bootstrap_auc(scores, y, cfg.n_bootstrap, cfg.seed)
with timer("Gözetimli referans (lojistik regresyon)", log):
    lr_auc, lr_p = ev.supervised_reference_auc(X, y, cfg.cv_folds, cfg.seed)
for m in rp.METHODS:
    risk[m]["auc_ci"] = auc_ci[m]
    risk[m]["auc_share_of_supervised"] = (risk[m]["auc"] - 0.5) / (lr_auc - 0.5)
print(pd.DataFrame(risk).T[["auc", "auc_ci", "gini", "max_min_ratio", "top_lift", "cramers_v",
                            "auc_share_of_supervised"]])
print("Eşli bootstrap AUC farkları:", {kk: (round(v["mean"], 4), tuple(round(c, 4) for c in v["ci"]))
                                      for kk, v in auc_diffs.items()})
log(f"Lojistik regresyon (gözetimli tavan) AUC = {lr_auc:.4f}")
rocs = {m: ev.roc_points(scores[m], y) for m in rp.METHODS}
lr_roc = (*ev.roc_points(lr_p, y), lr_auc)
show(pl.plot_segment_default(risk_tabs, y.mean()), "07_segment_temerrut.png")
show(pl.plot_roc(rocs, {m: risk[m]["auc"] for m in rp.METHODS}, lr_roc), "08_risk_roc.png")

# %% [markdown]
# ## 12. Kararlılık — ARI
# %20 sabit değerlendirme kümesi E · kalan %80 her tekrarda iki ayrık yarıya bölünür · her yarıda
# temsil (PCA/AE) ve K-Means **sıfırdan** eğitilir · iki modelin E üzerindeki etiketleri ARI ile karşılaştırılır.
# AE tekrarları en uzun süren adımdır (önbelleğe alınır).

# %%
eval_idx = ev.stability_eval_indices(len(X), cfg)
stab = {}
for m in rp.METHODS:
    def make_rep(seed, _m=m):
        return rp.make_representation(_m, d, cfg, hidden=best_hidden, seed=seed)
    with timer(f"Kararlılık — {rp.METHOD_LABELS[m]} ({cfg.stability_reps} tekrar)", log):
        stab[m] = cached(cfg, f"stability_{m}_k{k}_d{d}_{hkey}", ev.stability_ari, X, make_rep, k, cfg,
                         labels[m][eval_idx], log)
stab_df = pd.concat({m: s for m, s in stab.items()}, names=["method"]).reset_index(level=0)
stab_df.to_csv(OUT / "stability_ari.csv", index=False)
print(stab_df.groupby("method")["ari_halves"].agg(["mean", "std", "min", "max"]).round(3))
show(pl.plot_stability(stab), "09_kararlilik_ari.png")

# %% [markdown]
# ## 13. Açıklanabilirlik, yöntem uyumu ve özet karşılaştırma
# Karar ağacı (derinlik 4) segmentleri **orijinal birimli** özelliklerden tahmin eder; test doğruluğu =
# sadakat (fidelity). Yeniden oluşturma MSE'si §7'deki test kümesinden alınır.

# %%
F_imp = pd.DataFrame(pre.named_steps["impute"].transform(F), columns=active)
trees, fidelity = {}, {}
for m in rp.METHODS:
    fidelity[m], trees[m], rules = ev.surrogate_tree(F_imp, labels[m], cfg.tree_depth, cfg.seed,
                                                     feature_names=[fe.label(c) for c in active])
    (OUT / f"surrogate_tree_rules_{m}.txt").write_text(rules, encoding="utf-8")
ari_mat, nmi_mat = ev.agreement(labels)
print("Yöntemler arası ARI:\n", ari_mat.round(3))
show(pl.plot_agreement(labels, k, ari_mat), "10_yontem_uyumu.png")

recon = {"raw": 0.0,
         "pca": float(dim_sweep.loc[dim_sweep["d"] == d, "pca_mse"].iloc[0]),
         "ae": float(dim_sweep.loc[dim_sweep["d"] == d, "ae_mse"].iloc[0])}
comp = pd.DataFrame({
    m: {
        "dims": Z[m].shape[1],
        "silhouette_common": internal[m]["common"]["silhouette"],
        "davies_bouldin_common": internal[m]["common"]["davies_bouldin"],
        "calinski_harabasz_common": internal[m]["common"]["calinski_harabasz"],
        "silhouette_own": internal[m]["own"]["silhouette"],
        "davies_bouldin_own": internal[m]["own"]["davies_bouldin"],
        "auc": risk[m]["auc"], "auc_ci_low": risk[m]["auc_ci"][0], "auc_ci_high": risk[m]["auc_ci"][1],
        "gini": risk[m]["gini"], "max_min_ratio": risk[m]["max_min_ratio"],
        "top_lift": risk[m]["top_lift"], "cramers_v_target": risk[m]["cramers_v"],
        "ari_mean": stab[m]["ari_halves"].mean(), "ari_sd": stab[m]["ari_halves"].std(ddof=1),
        "ari_min": stab[m]["ari_halves"].min(),
        "recon_mse": recon[m], "fit_seconds": fit_seconds[m],
        "fidelity_accuracy": fidelity[m]["fidelity_accuracy"],
        "fidelity_macro_f1": fidelity[m]["fidelity_macro_f1"],
        "min_segment_share": risk_tabs[m]["share"].min(),
    } for m in rp.METHODS}).T
comp.loc["raw", "recon_mse"] = np.nan          # boyut indirgeme yok → tanımsız
comp.index.name = "method"
comp.to_csv(OUT / "method_comparison.csv")
print(comp.T.round(4))
show(pl.plot_method_comparison(comp), "11_yontem_karsilastirma.png")

# Özet sıralama (yalnızca hangi modelin profilinin önce gösterileceği için; nihai yorum Merve'nin)
rank_spec = {"silhouette_common": False, "davies_bouldin_common": True, "auc": False,
             "ari_mean": False, "fidelity_accuracy": False}
ranks = pd.DataFrame({c: comp[c].rank(ascending=asc) for c, asc in rank_spec.items()})
ranks["mean_rank"] = ranks.mean(axis=1)
PRIMARY = str(ranks["mean_rank"].idxmin())
log(f"Özet sıralamada önde olan model: {rp.METHOD_LABELS[PRIMARY]}")
print(ranks)

# %% [markdown]
# ## 14. Segment profilleri ve kartlar
# Isı haritası: renk = segment ortalamasının genel ortalamadan farkı (ölçeklenmiş uzayda, std birimi);
# hücre = orijinal birimde medyan. Segment **adlarını ve iş önerilerini** rapor yazarı belirler; kod yalnızca
# tanımlayıcı özet üretir.

# %%
KEY_MEDIANS = [c for c in ["AMT_INCOME_TOTAL", "AMT_CREDIT", "ANNUITY_INCOME_RATIO", "CREDIT_INCOME_RATIO",
                           "AGE_YEARS", "EMPLOYED_YEARS", "EXT_SOURCE_MEAN", "BUREAU_COUNT",
                           "BUREAU_DEBT_SUM", "PREV_COUNT", "PREV_REFUSED_RATIO"] if c in active]
PASSIVE_SHOW = ["NAME_INCOME_TYPE", "NAME_EDUCATION_TYPE", "NAME_CONTRACT_TYPE", "NAME_FAMILY_STATUS",
                "NAME_HOUSING_TYPE"]
cards_all, profiles_all, gender_all = [], [], {}
for m in rp.METHODS:
    z, med = ev.segment_profiles(F_imp, X_std, labels[m], active)
    top = z.abs().max().sort_values(ascending=False).index[:18]
    top = [c for c in active if c in set(top)]
    show(pl.plot_profile_heatmap(z[top], med[top], risk_tabs[m], m),
         f"12_profil_isi_haritasi_{m}.png")
    g_tab, g_stats = ev.gender_audit(labels[m], gender)
    gender_all[m] = {"table": g_tab, **g_stats}
    pas = ev.passive_profile(df, labels[m], PASSIVE_SHOW)
    flags = df[["FLAG_OWN_CAR", "FLAG_OWN_REALTY"]].eq("Y").groupby(labels[m]).mean()
    pens = df["EMPLOYED_ANOM"].groupby(labels[m]).mean()
    nob = (1 - df["HAS_BUREAU"]).groupby(labels[m]).mean()
    for s in range(k):
        zs = z.loc[s + 1].sort_values()
        rt = risk_tabs[m].iloc[s]
        card = {"method": m, "segment": s + 1, "n": int(rt["n"]), "share": rt["share"],
                "default_rate": rt["default_rate"], "ci_low": rt["ci_low"], "ci_high": rt["ci_high"],
                "lift": rt["lift"], "female_share": g_tab["female_share"].iloc[s],
                "own_car_share": flags["FLAG_OWN_CAR"].iloc[s], "own_realty_share": flags["FLAG_OWN_REALTY"].iloc[s],
                "pensioner_share": pens.iloc[s], "no_bureau_share": nob.iloc[s],
                "highest": "; ".join(f"{fe.label(c)} (+{v:.2f})" for c, v in zs[::-1][:3].items() if v > 0),
                "lowest": "; ".join(f"{fe.label(c)} ({v:.2f})" for c, v in zs[:3].items() if v < 0)}
        card.update({f"median_{c}": med.loc[s + 1, c] for c in KEY_MEDIANS})
        for _, r in pas[pas["segment"] == s + 1].iterrows():
            card[f"top_{r['variable']}"] = f"{r['top_category']} ({r['top_share']:.0%})"
        cards_all.append(card)
    zz = z.copy()
    zz.insert(0, "method", m)
    profiles_all.append(zz.reset_index(names="segment"))
cards = pd.DataFrame(cards_all)
cards.to_csv(OUT / "segment_cards.csv", index=False)
pd.concat(profiles_all).to_csv(OUT / "segment_profiles.csv", index=False)
print(cards[cards["method"] == PRIMARY][["segment", "share", "default_rate", "lift", "highest", "lowest"]]
      .to_string(index=False))

# %% [markdown]
# ## 15. PCA düzleminde segmentler, karar ağacı ve cinsiyet denetimi (özet sıralamada önde olan model)

# %%
samp = np.random.default_rng(cfg.seed).choice(len(X), min(30_000, len(X)), replace=False)
P2 = pca_all.transform(X[samp])[:, :2]
show(pl.plot_segment_map(P2, labels[PRIMARY][samp], k, PRIMARY, evr[:2],
                         shares=np.bincount(labels[PRIMARY], minlength=k) / len(labels[PRIMARY])),
     "13_segment_haritasi_pca2d.png")
show(pl.plot_tree(trees[PRIMARY], active, k, PRIMARY), "14_karar_agaci.png")
show(pl.plot_gender(gender_all[PRIMARY]["table"], gender_all[PRIMARY]["overall_female_share"], PRIMARY),
     "15_cinsiyet_denetimi.png")
print(pd.DataFrame({m: {kk: v for kk, v in g.items() if kk != "table"} for m, g in gender_all.items()}).round(4))

# %% [markdown]
# ## 16. Kayıt: segmentler, model, results.json

# %%
seg_out = pd.DataFrame({"SK_ID_CURR": df["SK_ID_CURR"], "TARGET": y,
                        **{f"segment_{m}": labels[m] + 1 for m in rp.METHODS}})
seg_out.to_csv(OUT / "customer_segments.csv", index=False)
bundle = {
    "features": active, "preprocessor": pre, "d": d, "k": k, "primary": PRIMARY,
    "models": {m: {"representation": reps[m], "kmeans": km[m], "mapping": mapping[m]} for m in rp.METHODS},
    "note": "hcseg.clustering.predict_segments(bundle, F, method) ile kullanın.",
}
joblib.dump(bundle, OUT / "segmentation_model.joblib", compress=3)

RESULTS.update({
    "k": k, "d": d, "primary_method": PRIMARY,
    "methods": {m: {"internal_common": internal[m]["common"], "internal_own": internal[m]["own"],
                    "risk": risk[m], "risk_table": risk_tabs[m],
                    "stability": {"mean": stab[m]["ari_halves"].mean(),
                                  "sd": stab[m]["ari_halves"].std(ddof=1),
                                  "min": stab[m]["ari_halves"].min(), "values": stab[m]["ari_halves"].tolist(),
                                  "mean_vs_full_model": stab[m][["ari_A_vs_full", "ari_B_vs_full"]].mean().mean()},
                    "recon_mse_test": recon[m] if m != "raw" else None,
                    "fit_seconds": fit_seconds[m], "fidelity": fidelity[m],
                    "gender_audit": gender_all[m], "segment_sizes": np.bincount(labels[m], minlength=k)}
                for m in rp.METHODS},
    "auc_paired_bootstrap": auc_diffs,
    "supervised_reference_auc": lr_auc,
    "agreement": {"ari": ari_mat, "nmi": nmi_mat},
    "summary_ranks": ranks.reset_index(names="method"),
    "comparison_table": comp.reset_index(),
    "runtime_seconds": time.perf_counter() - T0,
})
write_json(RESULTS, OUT / "results.json")
log(f"\nBitti: {time.perf_counter() - T0:.0f} sn  ·  çıktılar: {OUT}")
