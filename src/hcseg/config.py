"""Proje ayarları.

Tüm ayarlar ortam değişkenleriyle değiştirilebilir; böylece aynı kod hem hızlı deneme
(alt örneklem) hem tam çalıştırma için kullanılır.

    HC_DATA_DIR   Kaggle CSV klasörü           (varsayılan: ~/Desktop/home-credit-default-risk)
    HC_OUT_DIR    Çıktı klasörü                (varsayılan: <proje>/outputs)
    HC_SAMPLE     Müşteri alt örneklemi (int)  (varsayılan: yok → 307.511 müşterinin tamamı)
    HC_FAST       1 → az tekrar, küçük taramalar (kodu hızlı denemek için)
    HC_K          k'yı elle sabitle (varsayılan: otomatik kural)
    HC_CACHE      0 → önbelleği kullanma
    HC_SEED       rastgelelik tohumu (varsayılan: 42)
    HC_BLOCK_WEIGHT  0 → MFA blok ağırlıklandırmasını kapat (varsayılan: açık)
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _env_int(name: str, default: int | None) -> int | None:
    v = os.environ.get(name, "").strip()
    return int(v) if v else default


@dataclass
class Config:
    data_dir: Path = field(default_factory=lambda: Path(
        os.environ.get("HC_DATA_DIR", Path.home() / "Desktop" / "home-credit-default-risk")).expanduser())
    out_dir: Path = field(default_factory=lambda: Path(
        os.environ.get("HC_OUT_DIR", PROJECT_ROOT / "outputs")).expanduser())
    sample: int | None = field(default_factory=lambda: _env_int("HC_SAMPLE", None))
    fast: bool = field(default_factory=lambda: os.environ.get("HC_FAST", "0") == "1")
    k_override: int | None = field(default_factory=lambda: _env_int("HC_K", None))
    use_cache: bool = field(default_factory=lambda: os.environ.get("HC_CACHE", "1") != "0")
    seed: int = field(default_factory=lambda: _env_int("HC_SEED", 42))
    block_weighting: bool = field(default_factory=lambda: os.environ.get("HC_BLOCK_WEIGHT", "1") != "0")

    # --- Özellik seçimi ---
    max_missing: float = 0.50          # bu oranın üstünde eksik olan aday elenir
    max_dominant_share: float = 0.95   # en sık değerin payı bunu aşarsa "neredeyse sabit"
    corr_threshold: float = 0.90       # Spearman |r| eşiği
    skew_threshold: float = 1.0        # log1p uygulanacak çarpıklık eşiği
    clip_value: float = 5.0            # ölçekleme sonrası kırpma

    # --- Boyut indirgeme ---
    pca_variance: float = 0.90         # d = bu varyansı açıklayan en küçük bileşen sayısı
    ae_hidden_grid: tuple = ((32,), (64, 32), (128, 64))
    ae_max_train: int = 100_000        # AE en fazla bu kadar satırla eğitilir (CPU süresi)
    ae_max_iter: int = 200
    dim_sweep: tuple = (2, 4, 6, 8, 10, 12, 16, 20)

    # --- Kümeleme ---
    k_range: tuple = tuple(range(2, 13))
    k_allowed: tuple = (3, 8)          # otomatik seçimde izin verilen aralık (yönetilebilir segment sayısı)
    min_segment_share: float = 0.02
    kmeans_n_init: int = 10
    kmeans_n_init_sweep: int = 4
    silhouette_sample: int = 15_000
    silhouette_sample_eval: int = 20_000
    silhouette_repeats: int = 3

    # --- Doğrulama ---
    cv_folds: int = 5
    n_bootstrap: int = 500
    stability_reps: int = 10
    stability_eval_share: float = 0.20
    tree_depth: int = 4

    def __post_init__(self):
        if self.fast:
            self.ae_hidden_grid = ((64, 32),)
            self.ae_max_iter = 60
            self.dim_sweep = (2, 4, 8, 12)
            self.k_range = tuple(range(2, 9))
            self.n_bootstrap = 100
            self.stability_reps = 3
            self.silhouette_repeats = 1
        self.out_dir.mkdir(parents=True, exist_ok=True)
        (self.out_dir / "cache").mkdir(exist_ok=True)

    @property
    def cache_dir(self) -> Path:
        return self.out_dir / "cache"

    def tag(self) -> str:
        """Önbellek anahtarlarında kullanılan kısa kimlik (örneklem + mod + tohum)."""
        return (f"n{self.sample or 'all'}_{'fast' if self.fast else 'full'}_s{self.seed}"
                f"_bw{int(self.block_weighting)}")
