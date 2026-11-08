"""Ön işleme: medyan doldurma → log1p (çarpık sütunlar) → StandardScaler → [-c, c] kırpma.

Sınıflar joblib ile kaydedilebilsin diye bu modülde tanımlıdır.
"""
from __future__ import annotations

import numpy as np
from scipy.stats import skew
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


class SkewLog1p(BaseEstimator, TransformerMixin):
    """Sağa çarpık (skew > threshold) ve negatif olmayan sütunlara log1p uygular."""

    def __init__(self, threshold: float = 1.0):
        self.threshold = threshold

    def fit(self, X, y=None):
        X = np.asarray(X, dtype=float)
        sk = skew(X, axis=0, nan_policy="omit")
        sk = np.asarray(sk, dtype=float)
        self.skew_ = sk
        self.log_mask_ = (sk > self.threshold) & (np.nanmin(X, axis=0) >= 0)
        return self

    def transform(self, X):
        X = np.array(X, dtype=float, copy=True)
        m = self.log_mask_
        X[:, m] = np.log1p(np.clip(X[:, m], 0, None))
        return X


class Clipper(BaseEstimator, TransformerMixin):
    def __init__(self, value: float = 5.0):
        self.value = value

    def fit(self, X, y=None):
        self.n_features_in_ = np.asarray(X).shape[1]
        return self

    def __sklearn_is_fitted__(self):
        return True

    def transform(self, X):
        return np.clip(np.asarray(X, dtype=float), -self.value, self.value)


class BlockWeighter(BaseEstimator, TransformerMixin):
    """Çoklu Faktör Analizi (MFA) blok ağırlığı: her bloğun sütunları 1/√λ₁(blok) ile çarpılır.

    λ₁ = bloğun (standartlaştırılmış) kovaryans matrisinin en büyük özdeğeri. Böylece her bloğun ilk
    temel bileşeninin varyansı 1 olur ve hiçbir tablo, yalnızca daha çok (veya birbiriyle ilişkili)
    sütun içerdiği için uzaklıklara baskın gelmez (Escofier & Pagès; Abdi vd., 2013).
    """

    def __init__(self, blocks=None):
        self.blocks = blocks           # sütun başına blok adı (liste); None → ağırlık yok

    def fit(self, X, y=None):
        X = np.asarray(X, dtype=float)
        self.n_features_in_ = X.shape[1]
        self.weights_ = np.ones(X.shape[1])
        self.block_lambda1_ = {}
        if self.blocks is not None:
            b = np.asarray(self.blocks)
            for name in dict.fromkeys(self.blocks):
                m = b == name
                lam1 = float(np.linalg.eigvalsh(np.cov(X[:, m], rowvar=False).reshape(m.sum(), m.sum()))[-1])
                self.block_lambda1_[name] = lam1
                self.weights_[m] = 1.0 / np.sqrt(lam1)
        return self

    def transform(self, X):
        return np.asarray(X, dtype=float) * self.weights_


def build_preprocessor(skew_threshold: float = 1.0, clip_value: float = 5.0, blocks=None) -> Pipeline:
    return Pipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("log", SkewLog1p(skew_threshold)),
        ("scale", StandardScaler()),
        ("clip", Clipper(clip_value)),
        ("block", BlockWeighter(blocks)),
    ])
