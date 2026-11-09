"""Rapor grafikleri (matplotlib, 200 dpi PNG).

Renk kuralları (dataviz yöntemi): kategorik renkler sabit sırayla atanır ve varlığı izler
(Segment 3 her grafikte aynı renk; yöntemler her grafikte aynı renk); büyüklük için tek tonlu
sıralı skala; işaretli fark için iki ton + gri orta nokta. Tek y ekseni; metin renkleri mürekkep
tonlarında. Ondalık ayırıcı virgüldür (Türkçe rapor).
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.ticker import FuncFormatter, MaxNLocator  # noqa: E402

from .features import label  # noqa: E402

# --- palet (references/palette.md, açık tema; baskı için beyaz zemin) ---
SURFACE = "#ffffff"
INK = "#0b0b0b"
INK2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
AXIS = "#c3c2b7"
NEUTRAL = "#f0efec"
CAT = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
METHOD_ORDER = ("raw", "pca", "ae")
METHOD_COLOR = {"raw": CAT[0], "pca": CAT[1], "ae": CAT[2]}
METHOD_NAME = {"raw": "Ham K-Means", "pca": "PCA + K-Means", "ae": "AE + K-Means"}
SEQ = LinearSegmentedColormap.from_list("seq_blue", ["#f4f8fd", "#9ec5f4", "#3987e5", "#1c5cab", "#0d366b"])
DIV = LinearSegmentedColormap.from_list(
    "div_blue_red", ["#104281", "#5598e7", NEUTRAL, "#e66767", "#a8302f"])

plt.rcParams.update({
    "font.family": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.titlecolor": INK,
    "axes.labelcolor": INK2,
    "axes.edgecolor": AXIS,
    "axes.linewidth": 0.8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.color": GRID,
    "grid.linewidth": 0.6,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "xtick.labelcolor": INK2,
    "ytick.labelcolor": INK2,
    "text.color": INK,
    "legend.frameon": False,
    "legend.fontsize": 8.5,
    "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE,
    "savefig.facecolor": SURFACE,
    "savefig.dpi": 200,
    "savefig.bbox": "tight",
    "lines.linewidth": 2.0,
    "lines.markersize": 5,
})


def seg_color(i: int) -> str:
    """0 tabanlı segment indeksinin rengi (k ≤ 8)."""
    return CAT[i % len(CAT)]


def tr(x, nd=2) -> str:
    """Türkçe sayı biçimi: ondalık virgül, binlik nokta."""
    s = f"{x:,.{nd}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def tr_pct(x, nd=1) -> str:
    return f"%{tr(100 * x, nd)}"


def compact(x) -> str:
    """Profil hücreleri için kısa biçim: 1,25 M · 147 B · 35,4 · 0,52"""
    ax = abs(x)
    if ax >= 1e6:
        return f"{tr(x / 1e6, 2)} M"
    if ax >= 1e4:
        return f"{tr(x / 1e3, 0)} B"
    if ax >= 100:
        return tr(x, 0)
    if ax >= 10:
        return tr(x, 1)
    return tr(x, 2)


def _fmt(ax, axis="y", nd=None, pct=False):
    def f(v, _):
        if pct:
            return tr_pct(v, 0 if nd is None else nd)
        if nd is None:
            return tr(v, 0) if float(v).is_integer() else tr(v, 3).rstrip("0").rstrip(",")
        return tr(v, nd)
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(FuncFormatter(f))


def save(fig, path: Path):
    path = Path(path)
    fig.savefig(path)
    return path


# --------------------------------------------------------------------------- 01 EDA
def plot_eda(F: pd.DataFrame, cols, log_cols=()):
    n = len(cols)
    ncol = 4
    nrow = int(np.ceil(n / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(11, 2.3 * nrow))
    for ax, c in zip(axes.ravel(), cols):
        v = F[c].dropna().to_numpy(float)
        if c in log_cols:
            v = np.log10(np.clip(v, 1, None))
            xl = "log10"
        else:
            xl = ""
        lo, hi = np.percentile(v, [0.5, 99.5])
        v = v[(v >= lo) & (v <= hi)]
        ax.hist(v, bins=50, color=CAT[0], edgecolor=SURFACE, linewidth=0.3)
        ax.set_title(label(c), fontsize=9)
        ax.set_xlabel(xl, fontsize=8)
        ax.grid(axis="x", visible=False)
        ax.yaxis.set_major_locator(MaxNLocator(3))
        _fmt(ax, "y")
        _fmt(ax, "x")
    for ax in axes.ravel()[n:]:
        ax.axis("off")
    fig.suptitle("Seçili aktif özelliklerin dağılımı (tutarlar log10 ölçeğinde)",
                 x=0.01, ha="left", fontweight="bold", fontsize=11)
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- 02 korelasyon
def plot_corr(corr: pd.DataFrame):
    n = len(corr)
    fig, ax = plt.subplots(figsize=(0.28 * n + 3, 0.28 * n + 1.5))
    im = ax.imshow(corr.to_numpy(), cmap=DIV, vmin=-1, vmax=1)
    labs = [label(c) for c in corr.columns]
    ax.set_xticks(range(n), labs, rotation=90, fontsize=7)
    ax.set_yticks(range(n), labs, fontsize=7)
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02)
    cb.set_label("Spearman r", color=INK2)
    cb.outline.set_visible(False)
    _fmt(cb.ax, "y", nd=1)
    ax.set_title("Seçilen özellikler arasında Spearman korelasyonu (|r| ≤ 0,90)")
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- 03 PCA varyans
def plot_pca_variance(evr, d: int, target: float):
    evr = np.asarray(evr)
    cum = np.cumsum(evr)
    x = np.arange(1, len(evr) + 1)
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.bar(x, evr, color=CAT[0], width=0.7, label="Bileşen başına", edgecolor=SURFACE, linewidth=0.5)
    ax.plot(x, cum, color=CAT[1], marker="o", markersize=4, label="Kümülatif")
    ax.axhline(target, color=MUTED, linestyle="--", linewidth=1)
    ax.axvline(d, color=MUTED, linestyle=":", linewidth=1)
    ax.annotate(f"d = {d} bileşen → {tr_pct(cum[d - 1])}", xy=(d, cum[d - 1]),
                xytext=(d + 1.5, cum[d - 1] - 0.18), color=INK2, fontsize=8.5,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    ax.text(len(evr) + 0.4, target + 0.015, tr_pct(target, 0), va="bottom", ha="right", color=INK2, fontsize=8)
    ax.set_xlabel("Temel bileşen")
    ax.set_ylabel("Açıklanan varyans")
    ax.set_ylim(0, 1.04)
    ax.set_xlim(0.3, len(evr) + 1.6)
    _fmt(ax, "y", pct=True)
    ax.grid(axis="x", visible=False)
    ax.legend(loc="center right")
    ax.set_title("PCA: açıklanan varyans ve seçilen boyut")
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- 04 AE öğrenme
def plot_ae_curves(ae):
    loss = ae.loss_curve_
    val = ae.validation_scores_
    ep = np.arange(1, len(loss) + 1)
    best = int(np.argmax(val)) + 1
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.5, 3.2))
    a1.plot(ep, loss, color=CAT[2])
    a1.set_title("Eğitim kaybı")
    a1.set_xlabel("Epok")
    a1.set_ylabel("Kayıp (MSE/2 + L2)")
    _fmt(a1, "y", nd=3)
    a2.plot(ep, val, color=CAT[2])
    a2.axvline(best, color=MUTED, linestyle=":", linewidth=1)
    a2.annotate(f"en iyi epok {best}\nR² = {tr(val[best - 1], 3)}", xy=(best, val[best - 1]),
                xytext=(0.55, 0.25), textcoords="axes fraction", color=INK2, fontsize=8.5,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    a2.set_title("Doğrulama R² (erken durdurma)")
    a2.set_xlabel("Epok")
    a2.set_ylabel("R²")
    _fmt(a2, "y", nd=2)
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- 05 boyut taraması
def plot_dim_sweep(df: pd.DataFrame, d: int):
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    series = [("pca_mse", "PCA", METHOD_COLOR["pca"], "-", "o"),
              ("ae_mse", "Autoencoder (tanh)", METHOD_COLOR["ae"], "-", "s"),
              ("linear_ae_mse", "Doğrusal AE (kontrol)", INK2, "--", "^")]
    for col, name, color, ls, mk in series:
        if col in df and df[col].notna().any():
            ax.plot(df["d"], df[col], color=color, linestyle=ls, marker=mk, label=name,
                    markersize=5 if mk != "^" else 4, linewidth=2 if ls == "-" else 1.4)
    ax.axvline(d, color=MUTED, linestyle=":", linewidth=1)
    ax.text(d, ax.get_ylim()[1], f"seçilen d = {d} ", color=INK2, fontsize=8.5, va="top", ha="right")
    ax.set_xlabel("Gizli temsil boyutu d")
    ax.set_ylabel("Test yeniden oluşturma MSE")
    ax.set_xticks(df["d"])
    _fmt(ax, "y", nd=2)
    ax.legend()
    ax.set_title("Aynı boyutta yeniden oluşturma hatası: PCA ve Autoencoder")
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- 06 k seçimi
def plot_k_selection(sweeps: dict, k: int):
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.4))
    for m in METHOD_ORDER:
        if m not in sweeps:
            continue
        d = sweeps[m]
        iner = (d["inertia"] - d["inertia"].min()) / (d["inertia"].max() - d["inertia"].min())
        kw = dict(color=METHOD_COLOR[m], marker="o", markersize=4, label=METHOD_NAME[m])
        axes[0].plot(d["k"], iner, **kw)
        axes[1].plot(d["k"], d["silhouette"], **kw)
        axes[2].plot(d["k"], d["davies_bouldin"], **kw)
    titles = ["Dirsek: küme içi kareler toplamı", "Silhouette (↑ daha iyi)", "Davies–Bouldin (↓ daha iyi)"]
    for ax, t in zip(axes, titles):
        ax.axvline(k, color=MUTED, linestyle=":", linewidth=1)
        ax.set_title(t)
        ax.set_xlabel("k")
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        _fmt(ax, "y", nd=2)
    axes[0].text(k, 1.0, f" k = {k}", color=INK2, fontsize=8.5, va="top")
    handles, labels_ = axes[1].get_legend_handles_labels()
    fig.legend(handles, labels_, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.06))
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- 07 segment temerrüt
def plot_segment_default(tabs: dict, overall: float):
    ms = [m for m in METHOD_ORDER if m in tabs]
    ymax = max(t["ci_high"].max() for t in tabs.values()) * 1.18
    fig, axes = plt.subplots(1, len(ms), figsize=(3.8 * len(ms), 3.6), sharey=True)
    for ax, m in zip(np.atleast_1d(axes), ms):
        t = tabs[m]
        x = np.arange(len(t))
        cols = [seg_color(i) for i in range(len(t))]
        ax.bar(x, t["default_rate"], color=cols, width=0.68, edgecolor=SURFACE, linewidth=1)
        ax.errorbar(x, t["default_rate"],
                    yerr=[t["default_rate"] - t["ci_low"], t["ci_high"] - t["default_rate"]],
                    fmt="none", ecolor=INK2, elinewidth=0.9, capsize=2)
        for xi, (r, s) in enumerate(zip(t["default_rate"], t["share"])):
            ax.text(xi, t["ci_high"].iloc[xi] + ymax * 0.015, tr_pct(r), ha="center",
                    va="bottom", fontsize=7.5, color=INK)
        ax.axhline(overall, color=INK2, linestyle="--", linewidth=1)
        ax.set_xticks(x, [f"S{i + 1}\n{tr_pct(s, 0)}" for i, s in enumerate(t["share"])], fontsize=8)
        ax.set_title(METHOD_NAME[m])
        ax.grid(axis="x", visible=False)
        ax.set_ylim(0, ymax)
        _fmt(ax, "y", pct=True)
    np.atleast_1d(axes)[0].set_ylabel("Temerrüt oranı (Wilson %95 GA)")
    fig.text(0.01, -0.02, f"Kesikli çizgi: genel temerrüt oranı ({tr_pct(overall)}). "
             "Eksen altındaki yüzde: segmentin portföy payı.", color=MUTED, fontsize=8)
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- 08 ROC
def plot_roc(rocs: dict, aucs: dict, ref=None):
    fig, ax = plt.subplots(figsize=(5.2, 4.8))
    ax.plot([0, 1], [0, 1], color=AXIS, linestyle=":", linewidth=1)
    for m in METHOD_ORDER:
        if m in rocs:
            fpr, tpr = rocs[m]
            ax.plot(fpr, tpr, color=METHOD_COLOR[m], marker="o", markersize=3.5,
                    label=f"{METHOD_NAME[m]} (AUC {tr(aucs[m], 3)})")
    if ref is not None:
        fpr, tpr, auc = ref
        ax.plot(fpr, tpr, color=INK2, linestyle="--", linewidth=1.3,
                label=f"Lojistik regresyon, gözetimli (AUC {tr(auc, 3)})")
    ax.set_xlabel("Yanlış pozitif oranı")
    ax.set_ylabel("Doğru pozitif oranı")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    _fmt(ax, "x", nd=1)
    _fmt(ax, "y", nd=1)
    ax.legend(loc="lower right", fontsize=8)
    ax.set_title("Segment temerrüt oranı skoru ile ROC")
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- 09 kararlılık
def plot_stability(stab: dict):
    fig, ax = plt.subplots(figsize=(6, 3.6))
    rng = np.random.default_rng(0)
    ms = [m for m in METHOD_ORDER if m in stab]
    for i, m in enumerate(ms):
        v = stab[m]["ari_halves"].to_numpy()
        ax.scatter(i + rng.uniform(-0.12, 0.12, len(v)), v, s=28, color=METHOD_COLOR[m],
                   edgecolor=SURFACE, linewidth=1, zorder=3)
        ax.hlines(v.mean(), i - 0.25, i + 0.25, color=INK, linewidth=2, zorder=4)
        ax.text(i + 0.3, v.mean(), f"ort. {tr(v.mean(), 3)}\nss {tr(v.std(ddof=1) if len(v) > 1 else 0, 3)}",
                va="center", fontsize=8, color=INK2)
    ax.set_xticks(range(len(ms)), [METHOD_NAME[m] for m in ms])
    ax.set_xlim(-0.5, len(ms) - 0.1)
    ax.set_ylabel("ARI (iki ayrık yarı, ortak E kümesi)")
    ax.grid(axis="x", visible=False)
    _fmt(ax, "y", nd=2)
    ax.set_title("Yeniden örneklemede kararlılık (1 = birebir aynı segmentler)")
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- 10 yöntem uyumu
def plot_agreement(labels: dict, k: int, ari: pd.DataFrame):
    pairs = [("pca", "ae"), ("pca", "raw")]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    for ax, (a, b) in zip(axes, pairs):
        C = np.zeros((k, k))
        np.add.at(C, (labels[a], labels[b]), 1)
        R = C / C.sum(axis=1, keepdims=True)
        im = ax.imshow(R, cmap=SEQ, vmin=0, vmax=1)
        for i in range(k):
            for j in range(k):
                ax.text(j, i, tr(100 * R[i, j], 0), ha="center", va="center", fontsize=7.5,
                        color="#ffffff" if R[i, j] > 0.55 else INK)
        ax.set_xticks(range(k), [f"S{j + 1}" for j in range(k)])
        ax.set_yticks(range(k), [f"S{i + 1}" for i in range(k)])
        ax.set_xlabel(METHOD_NAME[b])
        ax.set_ylabel(METHOD_NAME[a])
        ax.grid(False)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_title(f"{METHOD_NAME[a]} × {METHOD_NAME[b]}  (ARI {tr(ari.loc[a, b], 3)})", fontsize=9.5)
    cb = fig.colorbar(im, ax=axes, fraction=0.025, pad=0.02)
    cb.set_label("Satır yüzdesi", color=INK2)
    cb.outline.set_visible(False)
    _fmt(cb.ax, "y", pct=True)
    return fig


# --------------------------------------------------------------------------- 11 karşılaştırma
COMPARISON_PANELS = [
    ("silhouette_common", "Silhouette, ortak uzay", "↑", 3),
    ("davies_bouldin_common", "Davies–Bouldin, ortak uzay", "↓", 2),
    ("auc", "Risk AUC (çapraz uyum)", "↑", 3),
    ("ari_mean", "Kararlılık ARI", "↑", 3),
    ("recon_mse", "Yeniden oluşturma MSE (test)", "↓", 3),
    ("fidelity_accuracy", "Karar ağacı sadakati", "↑", 3),
    ("fit_seconds", "Süre (sn)", "↓", 1),
]


def plot_method_comparison(comp: pd.DataFrame):
    panels = [p for p in COMPARISON_PANELS if p[0] in comp.columns]
    ncol = 4
    nrow = int(np.ceil(len(panels) / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(12, 2.9 * nrow))
    ms = [m for m in METHOD_ORDER if m in comp.index]
    for ax, (col, title, better, nd) in zip(axes.ravel(), panels):
        v = comp.loc[ms, col].to_numpy(float)
        ax.bar(range(len(ms)), v, color=[METHOD_COLOR[m] for m in ms], width=0.62,
               edgecolor=SURFACE, linewidth=1)
        top = np.nanmax(np.abs(v)) if np.isfinite(v).any() else 1
        for i, val in enumerate(v):
            if np.isfinite(val):
                ax.text(i, val + top * 0.02, tr(val, nd), ha="center", va="bottom", fontsize=8, color=INK)
            else:
                ax.text(i, top * 0.04, "tanımsız", ha="center", va="bottom", fontsize=7.5, color=MUTED)
        ax.set_xticks(range(len(ms)), [m.upper() if m != "raw" else "Ham" for m in ms])
        ax.set_xlim(-0.6, len(ms) - 0.4)
        ax.set_ylim(0, top * 1.2 if top > 0 else 1)
        ax.set_title(f"{title}  {better}", fontsize=9.5)
        ax.grid(axis="x", visible=False)
        ax.yaxis.set_major_locator(MaxNLocator(4))
        _fmt(ax, "y")
    for ax in axes.ravel()[len(panels):]:
        ax.axis("off")
    fig.suptitle("Üç modelin karşılaştırması (aynı k; PCA ve AE aynı d)", x=0.01, ha="left",
                 fontweight="bold", fontsize=11)
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- 12 profil ısı haritası
def plot_profile_heatmap(z: pd.DataFrame, med: pd.DataFrame, risk: pd.DataFrame, method: str,
                         vmax: float = 1.5):
    cols = list(z.columns)
    Zt = z.T.to_numpy()                       # satır: özellik, sütun: segment
    Mt = med.T.to_numpy()
    k = z.shape[0]
    fig, ax = plt.subplots(figsize=(1.25 * k + 4, 0.34 * len(cols) + 1.6))
    im = ax.imshow(Zt, cmap=DIV, vmin=-vmax, vmax=vmax, aspect="auto")
    for i in range(len(cols)):
        for j in range(k):
            ax.text(j, i, compact(Mt[i, j]), ha="center", va="center", fontsize=7,
                    color="#ffffff" if abs(Zt[i, j]) > 0.9 * vmax else INK)
    heads = [f"S{j + 1}\n{tr_pct(risk['share'].iloc[j], 0)} · T {tr_pct(risk['default_rate'].iloc[j])}"
             for j in range(k)]
    ax.set_xticks(range(k), heads, fontsize=8)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(cols)), [label(c) for c in cols], fontsize=8)
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02)
    cb.set_label("Genel ortalamadan fark (standart sapma)", color=INK2)
    cb.outline.set_visible(False)
    _fmt(cb.ax, "y", nd=1)
    ax.set_title(f"Segment profilleri — {METHOD_NAME[method]}", pad=40)
    ax.text(0, 1.0, "renk: genel ortalamadan fark (ss) · hücre: orijinal birimde medyan · "
            "üst satır: portföy payı · T: temerrüt oranı", transform=ax.transAxes, fontsize=8,
            color=INK2, va="bottom", ha="left").set_position((0, 1 + 34 / (72 * fig.get_size_inches()[1])))
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- 13 segment haritası
def plot_segment_map(P2: np.ndarray, labels: np.ndarray, k: int, method: str, evr2=None, shares=None):
    """shares: segment payları (tüm müşteriler); verilmezse çizilen örneklemden hesaplanır."""
    ncol = 4 if k > 3 else k
    nrow = int(np.ceil(k / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(2.9 * ncol, 2.7 * nrow), sharex=True, sharey=True)
    lo = np.percentile(P2, 0.5, axis=0)
    hi = np.percentile(P2, 99.5, axis=0)
    for s, ax in enumerate(np.atleast_1d(axes).ravel()):
        if s >= k:
            ax.axis("off")
            continue
        m = labels == s
        ax.scatter(P2[~m, 0], P2[~m, 1], s=1.5, color=GRID, rasterized=True)
        ax.scatter(P2[m, 0], P2[m, 1], s=1.5, color=seg_color(s), rasterized=True)
        share = m.mean() if shares is None else shares[s]
        ax.set_title(f"S{s + 1}  ({tr_pct(share, 1)})", fontsize=9)
        ax.set_xlim(lo[0], hi[0])
        ax.set_ylim(lo[1], hi[1])
        ax.grid(False)
        ax.tick_params(labelsize=7)
    xl = "PC1" if evr2 is None else f"PC1 ({tr_pct(evr2[0], 0)})"
    yl = "PC2" if evr2 is None else f"PC2 ({tr_pct(evr2[1], 0)})"
    fig.supxlabel(xl, color=INK2, fontsize=9)
    fig.supylabel(yl, color=INK2, fontsize=9)
    fig.suptitle(f"PCA düzleminde segmentler — {METHOD_NAME[method]} (her panel bir segment)",
                 x=0.01, ha="left", fontweight="bold", fontsize=11)
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- 14 karar ağacı
def _tree_text(txt: str) -> str:
    """plot_tree kutu metnini sadeleştirir: koşul (Türkçe sayı), pay, baskın segment ve saflığı."""
    out = []
    purity = None
    for line in txt.split("\n"):
        if line.startswith("value"):
            vals = [float(v) for v in line.split("[")[1].rstrip("]").split(",")]
            purity = max(vals) / sum(vals)
        elif line.startswith("samples"):
            out.append("pay " + tr_pct(float(line.split("=")[1].strip().rstrip("%")) / 100))
        elif line.startswith("class"):
            seg = line.split("=")[1].strip()
            out.append(f"→ {seg}" + (f" (saflık {tr_pct(purity, 0)})" if purity is not None else ""))
        elif " <= " in line:
            name, thr = line.rsplit(" <= ", 1)
            out.append(f"{name} ≤ {compact(float(thr))}")
        else:
            out.append(line)
    return "\n".join(out)


def plot_tree(tree, feature_names, k: int, method: str):
    from sklearn.tree import plot_tree as _pt
    fig, ax = plt.subplots(figsize=(20, 8.5))
    annos = _pt(tree, feature_names=[label(c) for c in feature_names],
                class_names=[f"S{i + 1}" for i in range(k)], filled=False, impurity=False,
                proportion=True, rounded=True, fontsize=8, ax=ax, precision=2)
    for a in annos:
        raw = a.get_text().strip()
        if raw in ("True", "False"):
            a.set_text("evet" if raw == "True" else "hayır")
            a.set_color(INK2)
            continue
        a.set_text(_tree_text(a.get_text()))
        a.set_color(INK)
        bbox = a.get_bbox_patch()
        if bbox is not None:
            bbox.set_edgecolor(AXIS)
            bbox.set_facecolor(SURFACE)
    for t in ax.texts:
        if t.get_text() in ("True", "False"):
            t.set_text("evet" if t.get_text() == "True" else "hayır")
            t.set_color(INK2)
    ax.set_title(f"Segmentleri açıklayan karar ağacı (derinlik 4) — {METHOD_NAME[method]}", fontsize=12, pad=22)
    ax.text(0, 1.0, "her kutu: bölme koşulu (evet → sol) · müşteri payı · baskın segment ve saflığı "
            "(o kutuda baskın segmentin payı)", transform=ax.transAxes, fontsize=9, color=INK2,
            va="bottom")
    return fig


# --------------------------------------------------------------------------- 15 cinsiyet denetimi
def plot_gender(tab: pd.DataFrame, overall: float, method: str):
    k = len(tab)
    fig, ax = plt.subplots(figsize=(7.5, 0.42 * k + 1.4))
    y = np.arange(k)[::-1]
    f = tab["female_share"].to_numpy()
    ax.barh(y, f, color=CAT[0], height=0.62, label="Kadın", edgecolor=SURFACE, linewidth=1)
    ax.barh(y, 1 - f, left=f, color=CAT[1], height=0.62, label="Erkek", edgecolor=SURFACE, linewidth=1)
    for yi, fi in zip(y, f):
        ax.text(fi / 2, yi, tr_pct(fi, 0), ha="center", va="center", fontsize=8, color="#ffffff")
        ax.text(fi + (1 - fi) / 2, yi, tr_pct(1 - fi, 0), ha="center", va="center", fontsize=8,
                color="#ffffff")
    ax.axvline(overall, color=INK, linestyle="--", linewidth=1)
    ax.text(overall, k - 0.35, f"genel kadın payı {tr_pct(overall, 0)}", fontsize=8, color=INK2,
            ha="center", va="bottom")
    ax.set_yticks(y, [f"S{i + 1}" for i in range(k)])
    ax.set_xlim(0, 1)
    _fmt(ax, "x", pct=True)
    ax.grid(False)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.32), ncol=2)
    ax.set_title(f"Segmentlerde cinsiyet dağılımı (denetim; cinsiyet modelde yok) — {METHOD_NAME[method]}",
                 fontsize=9.5, pad=16)
    fig.tight_layout()
    return fig
