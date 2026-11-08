"""Kodun tamamını içeren not defterini üretir: home_credit_segmentation.ipynb

Not defterinin yapısı:
    A. Kod kütüphanesi  — src/hcseg/*.py modüllerinin tam metni (her modül bir hücre)
    B. Analiz akışı     — hc_pipeline.py (# %% hücreleri)
    C. Doğruluk testleri — tests/test_hcseg.py

A bölümündeki her hücre `%%hcmodul <ad>` ile başlar; bu, hücredeki kodu `hcseg.<ad>` modülü olarak
kaydeder. Böylece B bölümü `from hcseg import ...` satırlarıyla doğrudan not defterindeki kodu kullanır;
src/ klasörü olmadan da çalışır. Önbellekteki (outputs/cache) modeller de aynı sınıf adlarını taşıdığı
için sorunsuz yüklenir.

Kullanım:
    python build_notebook.py            # yalnızca .ipynb üretir
    python build_notebook.py --run      # üretir, tüm hücreleri çalıştırır ve çıktılarıyla kaydeder
                                        # (nbclient gerekir: pip install nbclient nbformat)

--run, outputs/cache altındaki önbelleği kullanır; tam çalıştırma bir kez yapıldıysa not defteri
birkaç dakikada dolar. Ortam değişkenleri (HC_SAMPLE, HC_FAST, …) aynen geçerlidir.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PIPELINE = ROOT / "hc_pipeline.py"
SRC_DIR = ROOT / "src" / "hcseg"
TESTS = ROOT / "tests" / "test_hcseg.py"
DST = ROOT / "home_credit_segmentation.ipynb"

CELL_RE = re.compile(r"^# %%(.*)$")

# (modül, başlık, açıklama) — sıra önemlidir: bir modül yalnızca kendisinden önce tanımlananları içe aktarır
MODULES = [
    ("config", "Ayarlar",
     "Tüm sayısal ayarlar (eşikler, taramalar, tekrar sayıları) tek yerde. Ortam değişkenleriyle değiştirilebilir."),
    ("utils", "Önbellek, zamanlama, JSON",
     "Ağır adımların sonuçlarını `outputs/cache` altına kaydeden `cached` fonksiyonu ve yardımcılar."),
    ("data", "Veri yükleme",
     "Üç CSV yalnızca kullanılan sütunlarla okunur (8 GB RAM için)."),
    ("features", "Temizlik, özellik mühendisliği ve özellik seçimi",
     "Aday özellik listesi, Türkçe etiketler, bureau ve önceki başvuru toplulaştırmaları, "
     "TARGET kullanmadan özellik seçimi."),
    ("preprocess", "Ön işleme ve MFA blok ağırlığı",
     "Medyan doldurma → log1p → standartlaştırma → ±5 kırpma → blok ağırlığı (1/√λ₁)."),
    ("representations", "Üç temsil: Ham, PCA, Autoencoder",
     "Ortak `fit` / `transform` / `reconstruction_error` arayüzü. Autoencoder, scikit-learn "
     "`MLPRegressor` ile kurulur; kodlayıcı çıktısı elle ileri geçişle hesaplanır."),
    ("clustering", "K-Means, k seçimi, etiket hizalama",
     "k taraması (dirsek/kneedle, Silhouette, Davies–Bouldin), k seçim kuralı, Macar algoritmasıyla hizalama."),
    ("evaluation", "Değerlendirme",
     "İç geçerlilik, çapraz uyumlu segment AUC'si ve bootstrap, ARI kararlılık protokolü, "
     "vekil karar ağacı, yöntem uyumu, cinsiyet denetimi, segment profilleri."),
    ("plots", "Grafikler",
     "Rapordaki tüm şekiller. Renkler varlığı izler (bir segment her grafikte aynı renk)."),
]

INTRO = """# Home Credit — Denetimsiz Müşteri Segmentasyonu (kodun tamamı)

Galatasaray Üniversitesi FBE Veri Bilimi YL dönem projesi.
**Üç model, aynı k:** Ham K-Means (taban) · PCA + K-Means · Autoencoder + K-Means (PCA ile aynı boyut d).

Bu not defteri projenin **bütün kodunu** içerir:

| Bölüm | İçerik |
|---|---|
| **A. Kod kütüphanesi** | `hcseg` paketinin 9 modülü (ayarlar, veri, özellikler, ön işleme, temsiller, kümeleme, değerlendirme, grafikler) |
| **B. Analiz akışı** | Veriden sonuca 16 adım: yükleme → özellikler → ön işleme → PCA/AE → k seçimi → karşılaştırma → profiller → kayıt |
| **C. Doğruluk testleri** | AUC tanımı, çapraz uyum, ARI, etiket hizalama, AE ileri geçişi, doğrusal AE = PCA, blok ağırlığı, Wilson aralığı |

**Çalıştırma:** Hücreleri yukarıdan aşağıya sırayla çalıştırın (VS Code: *Run All*). Veri varsayılan olarak
`~/Desktop/home-credit-default-risk` klasöründen okunur. Ağır adımlar `outputs/cache` klasöründen yüklenir;
önbellek yoksa tam çalıştırma bu bilgisayarda yaklaşık 2,5 saat sürer. Kodu hızlı denemek için çekirdeği
`HC_SAMPLE=20000 HC_FAST=1 HC_OUT_DIR=outputs_test` ortam değişkenleriyle başlatın.

**Kurallar:** `TARGET` kümelemeye ve hiçbir seçime (özellik, d, mimari, k) girmez, yalnızca dış doğrulamadır.
`CODE_GENDER` özellik değildir, yalnızca segmentlerdeki dağılımı denetlenir.
"""

PART_A = """# A. Kod kütüphanesi (`hcseg`)

Aşağıdaki ilk hücre `%%hcmodul` adlı küçük bir yardımcı tanımlar. `%%hcmodul <ad>` ile başlayan her hücredeki
kod, `hcseg.<ad>` modülü olarak kaydedilir. Böylece B bölümündeki `from hcseg import ...` satırları doğrudan bu
hücrelerdeki kodu kullanır. Modüllerin içeriği `src/hcseg/*.py` dosyalarıyla birebir aynıdır."""

HELPER = '''import linecache
import sys
import types
from pathlib import Path

from IPython.core.magic import register_cell_magic

PROJE = Path.cwd()

# Temiz bir "hcseg" paketi: daha önce yüklenmiş bir sürüm varsa kaldırılır
for _ad in [m for m in sys.modules if m == "hcseg" or m.startswith("hcseg.")]:
    del sys.modules[_ad]
_paket = types.ModuleType("hcseg", "Home Credit müşteri segmentasyonu (not defterinde tanımlı).")
_paket.__path__ = []
sys.modules["hcseg"] = _paket


@register_cell_magic
def hcmodul(line, cell):
    """Hücredeki kodu hcseg.<ad> modülü olarak çalıştırır ve kaydeder."""
    ad = line.strip()
    tam_ad = f"hcseg.{ad}"
    dosya_adi = f"<not defteri: {tam_ad}>"
    mod = types.ModuleType(tam_ad)
    mod.__package__ = "hcseg"
    # yalnızca varsayılan klasörleri (outputs/) hesaplamak için; src/ klasörü okunmaz
    mod.__file__ = str(PROJE / "src" / "hcseg" / f"{ad}.py")
    sys.modules[tam_ad] = mod
    setattr(_paket, ad, mod)
    linecache.cache[dosya_adi] = (len(cell), None, cell.splitlines(keepends=True), dosya_adi)  # hata izleri için
    exec(compile(cell, dosya_adi, "exec", dont_inherit=True), mod.__dict__)
    n_def = sum(1 for v in vars(mod).values() if getattr(v, "__module__", None) == tam_ad)
    print(f"{tam_ad}: {n_def} fonksiyon/sınıf tanımlandı")'''

PART_B = """# B. Analiz akışı

Aşağıdaki adımlar `hc_pipeline.py` dosyasıyla aynıdır. Yöntem kararlarının gerekçeleri `PLAN.md`'de,
sonuçların açıklaması `SONUC_REHBERI.md`'dedir."""

PART_C = """# C. Doğruluk testleri

Yöntem tanımlarının kodda doğru uygulandığını sınar (ör. hesaplanan AUC'nin olasılık tanımına eşit olması,
doğrusal Autoencoder'ın PCA ile aynı hatayı vermesi). Tümü birkaç saniyede çalışır."""


def parse_cells(text: str):
    cells, kind, buf = [], None, []

    def flush():
        if kind is None:
            return
        body = "\n".join(buf).strip("\n")
        if not body:
            return
        if kind == "markdown":
            lines = [re.sub(r"^# ?", "", ln) for ln in body.splitlines()]
            cells.append(("markdown", "\n".join(lines)))
        else:
            cells.append(("code", body))

    for line in text.splitlines():
        m = CELL_RE.match(line)
        if m:
            flush()
            kind = "markdown" if "[markdown]" in m.group(1) else "code"
            buf = []
        else:
            buf.append(line)
    flush()
    return cells


def library_cells():
    cells = [("markdown", PART_A), ("code", HELPER)]
    for i, (name, title, desc) in enumerate(MODULES, 1):
        src = (SRC_DIR / f"{name}.py").read_text(encoding="utf-8").strip("\n")
        cells.append(("markdown", f"## A.{i} `hcseg.{name}` — {title}\n{desc}"))
        cells.append(("code", f"%%hcmodul {name}\n{src}"))
    return cells


def pipeline_cells():
    cells = parse_cells(PIPELINE.read_text(encoding="utf-8"))
    out = []
    for kind, src in cells:
        if kind == "markdown" and src.lstrip().startswith("# Home Credit"):
            continue                                  # başlık INTRO'da
        if kind == "code" and 'sys.path.insert(0, str(ROOT / "src"))' in src:
            src = src.replace('sys.path.insert(0, str(ROOT / "src"))',
                              "# hcseg modülleri A bölümünde tanımlandı (src/ klasörü kullanılmaz)")
        if kind == "markdown":                        # "## 1. ..." başlıklarını bir alt düzeye indir
            src = re.sub(r"^## ", "### ", src, flags=re.M)
            src = re.sub(r"^# (?!#)", "## ", src, flags=re.M)
        out.append((kind, src))
    return [("markdown", PART_B)] + out


def test_cells():
    src = TESTS.read_text(encoding="utf-8")
    src = re.sub(r'^sys\.path\.insert\(0, .*\n', "", src, flags=re.M)
    src = src.replace('if __name__ == "__main__":\n', 'if True:  # not defterinde doğrudan çalışır\n')
    return [("markdown", PART_C), ("code", src.strip("\n"))]


def to_ipynb(cells) -> dict:
    nb_cells = []
    for i, (kind, src) in enumerate(cells):
        lines = src.splitlines(keepends=True)
        cell = {"cell_type": kind, "id": f"c{i:03d}", "metadata": {}, "source": lines}
        if kind == "code":
            cell.update({"execution_count": None, "outputs": []})
        nb_cells.append(cell)
    return {
        "cells": nb_cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="store_true", help="hücreleri çalıştır ve çıktılarla kaydet")
    ap.add_argument("--timeout", type=int, default=-1, help="hücre başına zaman aşımı (sn), -1 = yok")
    args = ap.parse_args()

    cells = [("markdown", INTRO)] + library_cells() + pipeline_cells() + test_cells()
    nb = to_ipynb(cells)
    DST.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    n_code = sum(1 for k, _ in cells if k == "code")
    print(f"{DST.name}: {len(cells)} hücre ({n_code} kod) yazıldı.")

    if args.run:
        try:
            import nbformat
            from nbclient import NotebookClient
        except ImportError:
            raise SystemExit("--run için: pip install nbclient nbformat")
        nbo = nbformat.read(DST, as_version=4)
        client = NotebookClient(nbo, timeout=None if args.timeout < 0 else args.timeout,
                                kernel_name="python3", resources={"metadata": {"path": str(ROOT)}})
        client.execute()
        nbformat.write(nbo, DST)
        print(f"{DST.name}: çalıştırıldı ve çıktılarıyla kaydedildi.")


if __name__ == "__main__":
    main()
