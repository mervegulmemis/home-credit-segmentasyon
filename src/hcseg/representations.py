"""Üç temsil: Ham (boyut indirgemesiz), PCA ve Autoencoder — ortak arayüz.

Her temsil `fit(X)`, `transform(X)` ve `reconstruction_error(X)` sağlar; böylece kararlılık
ve karşılaştırma kodu üç model için birebir aynı çalışır.
"""
from __future__ import annotations

import time
import warnings

import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.decomposition import PCA
from sklearn.exceptions import ConvergenceWarning
from sklearn.neural_network import MLPRegressor

METHODS = ("raw", "pca", "ae")
METHOD_LABELS = {"raw": "Ham K-Means", "pca": "PCA + K-Means", "ae": "AE + K-Means"}
METHOD_SHORT = {"raw": "Ham", "pca": "PCA", "ae": "AE"}


class Identity(BaseEstimator, TransformerMixin):
    """M0: boyut indirgeme yok; K-Means doğrudan ön işlenmiş özelliklerde çalışır."""

    def fit(self, X, y=None):
        t = time.perf_counter()
        self.n_components_ = np.asarray(X).shape[1]
        self.fit_time_ = time.perf_counter() - t
        return self

    def transform(self, X):
        return np.asarray(X, dtype=float)

    def reconstruct(self, X):
        return np.asarray(X, dtype=float)

    def reconstruction_error(self, X):
        return 0.0


class PCARep(BaseEstimator, TransformerMixin):
    """M1: ilk d temel bileşen."""

    def __init__(self, n_components: int = 10, random_state: int = 42):
        self.n_components = n_components
        self.random_state = random_state

    def fit(self, X, y=None):
        t = time.perf_counter()
        self.pca_ = PCA(n_components=self.n_components, random_state=self.random_state)
        self.pca_.fit(np.asarray(X, dtype=float))
        self.fit_time_ = time.perf_counter() - t
        return self

    def transform(self, X):
        return self.pca_.transform(np.asarray(X, dtype=float))

    def reconstruct(self, X):
        return self.pca_.inverse_transform(self.transform(X))

    def reconstruction_error(self, X):
        X = np.asarray(X, dtype=float)
        return float(np.mean((X - self.reconstruct(X)) ** 2))


_ACT = {
    "tanh": np.tanh,
    "identity": lambda z: z,
    "relu": lambda z: np.maximum(z, 0),
    "logistic": lambda z: 1.0 / (1.0 + np.exp(-z)),
}


class MLPAutoencoder(BaseEstimator, TransformerMixin):
    """M2: simetrik autoencoder  p → h… → d → …h → p  (scikit-learn MLPRegressor, X → X).

    Kodlayıcı (encoder) çıktısı, eğitilmiş ağırlıklarla ilk len(hidden)+1 katmanda elle
    ileri yayılım yapılarak alınır. Erken durdurmada scikit-learn en iyi doğrulama
    skorundaki ağırlıkları geri yükler.
    """

    def __init__(self, bottleneck: int = 10, hidden=(64, 32), activation: str = "tanh",
                 alpha: float = 1e-4, learning_rate_init: float = 1e-3, batch_size: int = 256,
                 max_iter: int = 200, n_iter_no_change: int = 10, tol: float = 1e-5,
                 max_train: int = 100_000, random_state: int = 42):
        self.bottleneck = bottleneck
        self.hidden = hidden
        self.activation = activation
        self.alpha = alpha
        self.learning_rate_init = learning_rate_init
        self.batch_size = batch_size
        self.max_iter = max_iter
        self.n_iter_no_change = n_iter_no_change
        self.tol = tol
        self.max_train = max_train
        self.random_state = random_state

    def fit(self, X, y=None):
        t = time.perf_counter()
        X = np.asarray(X, dtype=float)
        if self.max_train and len(X) > self.max_train:
            rng = np.random.default_rng(self.random_state)
            X = X[rng.choice(len(X), self.max_train, replace=False)]
        hidden = tuple(self.hidden)
        layers = hidden + (int(self.bottleneck),) + tuple(reversed(hidden))
        self.mlp_ = MLPRegressor(
            hidden_layer_sizes=layers, activation=self.activation, solver="adam",
            alpha=self.alpha, batch_size=self.batch_size,
            learning_rate_init=self.learning_rate_init, max_iter=self.max_iter,
            early_stopping=True, validation_fraction=0.1,
            n_iter_no_change=self.n_iter_no_change, tol=self.tol,
            random_state=self.random_state)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", category=ConvergenceWarning)
            self.mlp_.fit(X, X)
        self.n_encoder_layers_ = len(hidden) + 1
        self.n_train_ = len(X)
        self.fit_time_ = time.perf_counter() - t
        return self

    def transform(self, X):
        h = np.asarray(X, dtype=float)
        act = _ACT[self.activation]
        n = self.n_encoder_layers_
        for W, b in zip(self.mlp_.coefs_[:n], self.mlp_.intercepts_[:n]):
            h = act(h @ W + b)
        return h

    def reconstruct(self, X):
        return self.mlp_.predict(np.asarray(X, dtype=float))

    def reconstruction_error(self, X):
        X = np.asarray(X, dtype=float)
        return float(np.mean((X - self.reconstruct(X)) ** 2))

    @property
    def loss_curve_(self):
        return np.asarray(self.mlp_.loss_curve_)

    @property
    def validation_scores_(self):
        return np.asarray(self.mlp_.validation_scores_)


def make_representation(method: str, d: int, cfg, hidden=(64, 32), activation="tanh",
                        seed: int | None = None):
    seed = cfg.seed if seed is None else seed
    if method == "raw":
        return Identity()
    if method == "pca":
        return PCARep(n_components=d, random_state=seed)
    if method == "ae":
        return MLPAutoencoder(bottleneck=d, hidden=hidden, activation=activation,
                              max_iter=cfg.ae_max_iter, max_train=cfg.ae_max_train,
                              random_state=seed)
    raise ValueError(method)
