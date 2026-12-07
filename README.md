# Home Credit — Denetimsiz Müşteri Segmentasyonu

Galatasaray Üniversitesi FBE Veri Bilimi YL dönem projesi.
Üç model aynı k ile karşılaştırılır: **Ham K-Means** (boyut indirgemesiz taban), **PCA + K-Means**,
**Autoencoder + K-Means** (PCA ile aynı boyut d). Yöntem ve tanımlar için bkz. [PLAN.md](PLAN.md).

## Klasör yapısı

```
Bitirme Projesi/
├── teslim/                         raporun teslim edilen son hâli (.docx / .pdf)
├── PLAN.md                         yöntem planı, AUC ve ARI tanımları, kararların gerekçeleri
├── SONUC_REHBERI.md                sonuçların açıklaması + raporda cevaplanacak sorular
├── KAYNAKLAR_YONTEM.md             koddaki her yöntemin kaynağı
├── tests/test_hcseg.py             yöntem tanımlarının doğruluk testleri (python3 tests/test_hcseg.py)
├── hc_pipeline.py                  ana akış (betik + not defteri kaynağı, # %% hücreleri)
├── build_notebook.py               hc_pipeline.py → home_credit_segmentation.ipynb
├── home_credit_segmentation.ipynb  üretilen not defteri
├── requirements.txt
├── src/hcseg/
│   ├── config.py                   ayarlar (ortam değişkenleriyle değiştirilebilir)
│   ├── data.py                     CSV okuma (yalnızca gereken sütunlar)
│   ├── features.py                 temizlik, özellik mühendisliği, özellik seçimi, Türkçe etiketler
│   ├── preprocess.py               log1p, ölçekleme, kırpma, MFA blok ağırlığı
│   ├── representations.py          Ham / PCA / Autoencoder (ortak arayüz)
│   ├── clustering.py               K-Means, k seçimi, etiket hizalama, predict_segments
│   ├── evaluation.py               iç geçerlilik, risk AUC, bootstrap, ARI kararlılığı, karar ağacı, adillik
│   ├── plots.py                    rapor grafikleri
│   └── utils.py                    önbellek, JSON
└── outputs/                        grafikler, tablolar, results.json, model, run_log.txt
```

Veri varsayılan olarak `~/Desktop/home-credit-default-risk` klasöründen okunur. Veri Kaggle'daki
[Home Credit Default Risk](https://www.kaggle.com/c/home-credit-default-risk) yarışmasından indirilir; yarışma kuralları
gereği bu depoda yer almaz. Büyük ara dosyalar (`outputs/cache/`, müşteri düzeyindeki `outputs/customer_segments.csv`,
`outputs/segmentation_model.joblib`) da depoya konmaz; `hc_pipeline.py` çalıştırılınca oluşur.

## Çalıştırma

```bash
pip install -r requirements.txt
```

Tam çalıştırma (307.511 müşteri; bu bilgisayarda ~2,5 saat, bunun ~1,5 saati AE kararlılık tekrarları):

```bash
python3 hc_pipeline.py
```

Kodu hızlı denemek için (20 bin müşteri, az tekrar; ~4 dk):

```bash
HC_SAMPLE=20000 HC_FAST=1 HC_OUT_DIR=outputs_test python3 hc_pipeline.py
```

Not defterini üretip çalıştırmak (tam çalıştırmadan sonra önbellek sayesinde birkaç dakika):

```bash
python3 build_notebook.py --run
```

Not defteri projenin **bütün kodunu** içerir (A: `hcseg` modülleri, B: analiz akışı, C: testler); `src/`
klasörüne ihtiyaç duymadan VS Code'da baştan sona çalıştırılabilir.

VS Code'da `hc_pipeline.py` dosyasındaki `# %%` hücreleri doğrudan "Run Cell" ile de çalıştırılabilir.

### Ayarlar (ortam değişkenleri)

| Değişken | Anlamı |
|---|---|
| `HC_DATA_DIR` | CSV klasörü |
| `HC_OUT_DIR` | çıktı klasörü (varsayılan `outputs/`) |
| `HC_SAMPLE` | müşteri alt örneklemi |
| `HC_FAST=1` | az tekrar, küçük taramalar |
| `HC_K` | k'yı elle sabitle (ör. hocayla farklı bir k kararlaştırılırsa) |
| `HC_BLOCK_WEIGHT=0` | MFA blok ağırlığını kapat (duyarlılık analizi) |
| `HC_CACHE=0` | önbelleği yok say |

Ağır adımlar (`outputs/cache/`) önbelleğe alınır; aynı ayarlarla ikinci çalıştırma dakikalar sürer.
Kod değiştirip sonucu etkileyen bir adımı yeniden hesaplatmak isterseniz ilgili `cache/*.joblib`
dosyasını silin (veya `HC_CACHE=0`).

## Rapor

Teslim edilen raporun son hâli: [PDF](teslim/Donem_Projesi_Raporu_MerveGulMemis.pdf) ·
[Word](teslim/Donem_Projesi_Raporu_MerveGulMemis.docx).

`rapor/` klasörü raporun ilk sürümünü Galatasaray FBE Dönem Projesi Yazım Kılavuzu'na uygun bir Word belgesi olarak
üretir (son hâlde elle yapılan düzenlemeleri içermez):

```bash
python3 rapor/build_report.py
```

Metin `rapor/content_*.py`, tablolar `rapor/report_tables.py` (sayılar `outputs/results.json`'dan), kaynakça
`rapor/content_refs.py` dosyasındadır. Word'de açılınca "alanları güncelle" sorusuna **Evet** deyin (içindekiler ve
listeler dolar).

## Kaydedilen modeli kullanmak

Model dosyası depoda yoktur; `hc_pipeline.py` tam çalıştırılınca `outputs/` içine yazılır.

```python
import sys, joblib; sys.path.insert(0, "src")
from hcseg.clustering import predict_segments
bundle = joblib.load("outputs/segmentation_model.joblib")
seg = predict_segments(bundle, F_yeni, method="pca")   # F_yeni: features.build_customer_table çıktısı
```

## Notlar

- `TARGET` kümelemeye ve hiçbir seçime girmez; `CODE_GENDER` yalnızca denetim içindir.
- Ortamda PyTorch/TensorFlow yok (Intel Mac + Python 3.14 için resmi paket yok); Autoencoder
  scikit-learn `MLPRegressor` ile kuruldu. Doğrusal AE kontrolü uygulamanın doğruluğunu sınar.
