"""Yöntem tanımlarının doğruluk testleri.  Çalıştırma:  python3 tests/test_hcseg.py  (veya pytest)"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sklearn.metrics import adjusted_rand_score, roc_auc_score  # noqa: E402

from hcseg.clustering import align_labels, relabel_by_size  # noqa: E402
from hcseg.evaluation import crossfit_segment_scores, segment_risk_table, wilson_ci  # noqa: E402
from hcseg.preprocess import BlockWeighter  # noqa: E402
from hcseg.representations import MLPAutoencoder, PCARep  # noqa: E402


def test_segment_auc_equals_probabilistic_definition():
    """Segment oranı skoruyla AUC = P(s_temerrüt > s_temerrütsüz) + ½·P(eşit)  (PLAN.md §7.2)."""
    rng = np.random.default_rng(0)
    k, n = 5, 3000
    lab = rng.integers(0, k, n)
    y = (rng.random(n) < np.array([0.03, 0.06, 0.09, 0.12, 0.2])[lab]).astype(int)
    s = segment_risk_table(lab, y)["default_rate"].to_numpy()[lab]
    pos, neg = s[y == 1], s[y == 0]
    brute = (pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean()
    assert abs(brute - roc_auc_score(y, s)) < 1e-12


def test_crossfit_scores_use_only_other_folds():
    """Çapraz uyumda bir müşterinin skoru kendi TARGET'ını içermez."""
    lab = np.zeros(10, dtype=int)
    y = np.array([1, 0, 0, 0, 0, 0, 0, 0, 0, 0])
    s = crossfit_segment_scores(lab, y, folds=2, seed=0)
    # temerrütlü müşterinin skoru, kendisi hariç tutulduğu katta 0 olmalı
    assert s[0] == 0.0
    assert np.all(s[1:] >= 0)


def test_align_labels_recovers_permutation_and_ari_invariant():
    rng = np.random.default_rng(1)
    ref = rng.integers(0, 4, 500)
    perm = np.array([2, 0, 3, 1])
    other = perm[ref]
    aligned, _ = align_labels(ref, other, 4)
    assert np.array_equal(aligned, ref)
    assert adjusted_rand_score(ref, other) == 1.0          # ARI etiket adlarına duyarsız


def test_relabel_by_size_orders_descending():
    lab = np.array([2] * 50 + [0] * 10 + [1] * 30)
    new, _ = relabel_by_size(lab)
    assert np.bincount(new).tolist() == [50, 30, 10]


def test_autoencoder_manual_forward_matches_sklearn():
    """Kodlayıcıyı elle ileri yayıp kalan katmanlardan geçirince MLPRegressor.predict ile aynı sonuç çıkmalı."""
    rng = np.random.default_rng(2)
    X = rng.normal(size=(2000, 8))
    ae = MLPAutoencoder(bottleneck=3, hidden=(6,), max_iter=20, random_state=0).fit(X)
    h = ae.transform(X)
    n = ae.n_encoder_layers_
    for i, (W, b) in enumerate(zip(ae.mlp_.coefs_[n:], ae.mlp_.intercepts_[n:])):
        h = h @ W + b
        if i < len(ae.mlp_.coefs_[n:]) - 1:
            h = np.tanh(h)
    assert np.allclose(h, ae.reconstruct(X), atol=1e-10)


def test_linear_autoencoder_close_to_pca():
    """Doğrusal AE'nin en iyi çözümü PCA alt uzayıdır (Baldi & Hornik, 1989)."""
    rng = np.random.default_rng(3)
    Z = rng.normal(size=(4000, 3))
    X = Z @ rng.normal(size=(3, 10)) + 0.3 * rng.normal(size=(4000, 10))
    pca_err = PCARep(3).fit(X).reconstruction_error(X)
    lin = MLPAutoencoder(bottleneck=3, hidden=(), activation="identity", max_iter=300,
                         random_state=0).fit(X)
    assert lin.reconstruction_error(X) < pca_err * 1.05


def test_block_weighter_gives_unit_first_eigenvalue():
    rng = np.random.default_rng(4)
    X = np.column_stack([rng.normal(size=(3000, 1)) @ np.ones((1, 5)) + 0.2 * rng.normal(size=(3000, 5)),
                         rng.normal(size=(3000, 3))])
    blocks = ["a"] * 5 + ["b"] * 3
    Xw = BlockWeighter(blocks).fit_transform(X)
    for m in (slice(0, 5), slice(5, 8)):
        lam1 = np.linalg.eigvalsh(np.cov(Xw[:, m], rowvar=False))[-1]
        assert abs(lam1 - 1) < 1e-8


def test_wilson_ci_contains_rate():
    lo, hi = wilson_ci(np.array([8]), np.array([100]))
    assert lo[0] < 0.08 < hi[0]


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for t in tests:
        t()
        print(f"✓ {t.__name__}")
    print(f"{len(tests)} test geçti.")
