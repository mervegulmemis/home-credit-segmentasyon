# Proje Planı — Home Credit Müşteri Segmentasyonu

**Soru:** Etiket kullanmadan (denetimsiz) müşterileri anlamlı segmentlere ayırabilir miyiz? Boyut indirgeme
(PCA ve Autoencoder) bu segmentasyonu iyileştiriyor mu?

**Karşılaştırılan üç model** (hepsi aynı veri, aynı ön işleme, **aynı k**):

| Kod | Model | Kümelemenin yapıldığı uzay |
|---|---|---|
| M0 | Ham K-Means (taban model, boyut indirgemesiz) | Ön işlenmiş p özellik |
| M1 | PCA + K-Means | İlk d temel bileşen |
| M2 | Autoencoder + K-Means | d boyutlu darboğaz (gizli temsil) |

> Serap Hoca'nın geri bildirimi → planda karşılığı
> 1. *Boyut indirgemesiz K-Means ekle* → **M0** taban modeli.
> 2. *İki yöntem için aynı boyut* → PCA ve AE **aynı d** ile; ayrıca d = 2…20 için yeniden oluşturma hatası taraması
>    (Hinton & Salakhutdinov, 2006'daki PCA–AE karşılaştırmasının tablo verisine uyarlanmışı).
> 3. *AUC ve ARI'yi netleştir* → aşağıda §7.2 ve §7.3'te formül ve protokol olarak tanımlandı.
> 4. *Hinton (2006), Xie (2016)* → literatür; Xie vd. (DEC) isteğe bağlı uzantı olarak §10'da.

---

## 1. Veri

- `application_train` (307.511 × 122), `bureau` (1,72 M satır), `previous_application` (1,67 M satır).
- Anahtar: `SK_ID_CURR`. Bureau ve önceki başvurular müşteri başına toplulaştırılır (groupby), sonra
  application tablosuna sol birleştirme yapılır.
- Temerrüt oranı: %8,07. Bureau kaydı olan müşteri: %85,7; önceki başvurusu olan: %94,6.

## 2. Temizlik ve rol ayrımı

- **TARGET** kümelemeye ve hiçbir model seçimine girmez; yalnızca son aşamada dış doğrulama.
- **CODE_GENDER** özellik değildir; yalnızca segmentlerdeki cinsiyet dağılımı denetlenir (4 adet `XNA` → eksik).
- `DAYS_EMPLOYED = 365243` (%18, neredeyse tamamı emekli): çalışma süresi **0 yıl** kabul edilir,
  ayrıca `EMPLOYED_ANOM` bayrağı profil değişkeni olarak tutulur. (Medyanla doldurmak emeklilere ~6 yıl
  çalışma süresi atardı; bu yanıltıcı olurdu.)
- Gün cinsinden negatif değişkenler yıla çevrilir (`-DAYS_BIRTH/365.25` → yaş).
- Bureau'daki negatif borçlar 0'a kırpılır.

**Aktif ve pasif değişken ayrımı** (segmentasyon literatüründe yaygın): K-Means'e yalnızca sayısal **aktif**
değişkenler girer. Kategorik değişkenler (eğitim, gelir tipi, sözleşme tipi, ev/araba sahipliği, meslek) **pasif**
tutulur: kümelemeye girmez, segment profillerini yorumlamakta kullanılır. Böylece Öklid uzaklığı one-hot
sütunlarla bozulmaz.

## 3. Özellik mühendisliği (aktif aday özellikler)

| Grup | Özellikler |
|---|---|
| Tutarlar | gelir, kredi, taksit, mal bedeli |
| Oranlar | kredi/gelir, taksit/gelir, vade (kredi/taksit ≈ ay), mal/kredi, kişi başı gelir |
| Demografi | yaş, çalışma yılı, çalışma/yaş, çocuk ve hane sayısı |
| Stabilite | kayıt, kimlik ve telefon değişikliği üzerinden geçen yıl |
| Bölge | bölge nüfus yoğunluğu, bölge puanı |
| Dış skor | EXT_SOURCE ortalaması ve minimumu |
| Bureau | kredi sayısı, aktif kredi sayısı/oranı, toplam kredi, toplam borç, borç/kredi, ort. kredi yaşı, son krediden bu yana geçen yıl, maks. gecikme tutarı, kredi tipi çeşitliliği, kredi kartı payı |
| Önceki başvuru | başvuru sayısı, onay oranı, ret oranı, ort. kredi, istenen/verilen oranı, ort. taksit, ort. vade, son karardan bu yana geçen yıl, ort. peşinat oranı |

Bureau/önceki başvuru kaydı olmayanlarda **sayılar ve toplamlar 0**, oranlar ve ortalamalar eksik (sonra medyan).

## 4. Özellik seçimi (TARGET kullanılmadan)

1. Eksiklik > %50 olan aday elenir.
2. **Neredeyse sabit** özellik elenir (en sık değerin payı > %95) → profil değişkenine taşınır.
3. **Korelasyon filtresi**: Spearman |r| > 0,90 olan çiftlerde öncelik sırası düşük olan atılır (açgözlü).
   Spearman seçildi çünkü sıralamaya dayalıdır, log dönüşümünden etkilenmez.

## 5. Ön işleme

`medyan doldurma → log1p (çarpıklık > 1 ve negatif olmayan sütunlar) → StandardScaler → [-5, 5] kırpma → MFA blok ağırlığı`

- **Blok ağırlığı (Çoklu Faktör Analizi, MFA):** Aktif özelliklerin ~yarısı bureau ve önceki başvuru
  tablolarından gelir ve bu sütunlar kendi aralarında güçlü ilişkilidir. Ağırlıksız denemede (20 bin müşteri)
  en ayırt edici 18 özelliğin **tamamı** kredi geçmişi değişkeniydi; gelir, yaş, hane yapısı segmentlerde hiç
  görünmüyordu. Yani sonuç, hangi tablodan kaç sütun türettiğimize bağlıydı. MFA'da her tablo bloğunun
  sütunları 1/√λ₁ ile çarpılır (λ₁: o bloğun en büyük özdeğeri). Böylece her bloğun ilk temel bileşeni varyans 1
  alır ve üç tablo uzaklığa eşit katkı verir (Escofier & Pagès, 1994; Abdi, Williams & Valentin, 2013).
  Bu karar TARGET'a bakılarak değil, bu ilke gereği alındı; `HC_BLOCK_WEIGHT=0` ile ağırlıksız sürüm
  yeniden üretilebilir (duyarlılık analizi olarak raporda anılabilir).

- Not: Önceki taslakta RobustScaler vardı. Değiştirildi çünkü çoğunluğu 0 olan sütunlarda IQR = 0 olunca
  RobustScaler ölçekleme yapamıyor ve bu sütunlar uzaklığa orantısız ağırlıkla giriyordu. StandardScaler her özelliğe
  eşit varyans verir (PCA'yı korelasyon matrisi üzerinde yapmakla eşdeğer); log1p + kırpma aykırı değer etkisini sınırlar.
- Ön işleme tüm müşterilerde öğrenilir (hedef bilgisi içermez). Pipeline `joblib` ile kaydedilir.

## 6. Temsiller ve k seçimi

**Boyut d:** PCA'da kümülatif açıklanan varyansın **%90'ı geçtiği** en küçük bileşen sayısı. AE darboğazı **aynı d**.

**Autoencoder:** scikit-learn `MLPRegressor` girdiyi kendisine eşleyecek biçimde (X → X) eğitilir;
simetrik mimari `p → h₁ → h₂ → d → h₂ → h₁ → p`, tanh aktivasyon, Adam, erken durdurma. Kodlayıcı (encoder)
çıktısı ağırlıklardan elle ileri yayılımla alınır. Mimari ({(32), (64,32), (128,64)}) **yalnızca doğrulama
kümesindeki yeniden oluşturma hatasına** göre seçilir — kümeleme ölçütü ya da TARGET kullanılmaz, böylece AE
lehine/aleyhine seçim yanlılığı oluşmaz. (Ortamda PyTorch/TensorFlow yok: Intel Mac + Python 3.14 için resmi
paket yayımlanmıyor. MLPRegressor bu ölçekte yeterli.)

**Doğrusal AE kontrolü:** Aktivasyonu doğrusal (identity) olan bir AE'nin en iyi çözümü PCA alt uzayıdır
(Baldi & Hornik, 1989). Doğrusal AE'nin hatası PCA'ya yakın çıkarsa uygulama doğru demektir; doğrusal olmayan AE'nin
PCA'dan düşük hata vermesi ise Hinton & Salakhutdinov'un temel bulgusunun bu veride tekrarı olur.

**k seçimi** (k = 2…12, üç uzayın her birinde): dirsek (inertia; "kneedle" ile otomatik), Silhouette
(15.000 kişilik sabit örneklem) ve Davies–Bouldin. Kural: k ∈ [3, 8] aralığında (yönetilebilir segment
sayısı; ayrıca grafiklerde renk kimliği 8 segmente kadar korunabiliyor) üç uzaydaki Silhouette (↑) ve
DB (↓) sıralamalarının ortalaması en iyi olan k; en küçük segment payı ≥ %2 olmalı. Seçilen **tek k üç modelde de**
kullanılır. TARGET k seçiminde kullanılmaz. Sonuç tablosu ekte; hocayla gerekirse k elle sabitlenebilir (`HC_K`).

**Kümeleme:** K-Means (Lloyd, n_init = 10, random_state = 42), 307 bin müşterinin tamamında.
Segment numaraları M1'de büyüklüğe göre sıralanır; M0 ve M2 etiketleri Macar algoritmasıyla (en büyük çakışma)
M1'e hizalanır — böylece "Segment 3" üç modelde de en çok örtüşen grubu gösterir.

## 7. Karşılaştırma ölçütleri

### 7.1 İç geçerlilik (ortak uzayda)

Silhouette ve DB **her modelin kendi uzayında** hesaplanırsa karşılaştırılamaz (uzaylar farklı). Bu yüzden üç
modelin etiketleri **ortak ön işlenmiş (blok ağırlıklı) p-boyutlu uzayda** değerlendirilir: Silhouette (3 × 20.000 örneklem
ortalaması), Davies–Bouldin, Calinski–Harabasz. Not: M0 doğrudan bu uzayda optimize ettiği için burada doğal
avantajlıdır; bu yanlılık raporda belirtilmelidir. Kendi-uzay değerleri de ek tabloda verilir.

### 7.2 Temerrüt ayrıştırma — kümeler için AUC'nin tanımı

Kümeleme bir olasılık üretmez; bu yüzden her müşteriye **segmentinin temerrüt oranı** skor olarak atanır:

  s(i) = P̂(TARGET = 1 | segment = c(i))

ve ROC AUC, TARGET ile bu skor arasında hesaplanır. k segment olduğu için skor k farklı değer alır, ROC eğrisi
k+1 köşeli basamaklı bir eğridir. Olasılık yorumu:

  AUC = P(s_temerrüt > s_temerrütsüz) + ½ · P(s_temerrüt = s_temerrütsüz)

yani rastgele seçilen temerrüde düşmüş bir müşterinin, rastgele seçilen düşmemiş bir müşteriden **daha riskli bir
segmentte** olma olasılığı (aynı segmentteyseler ½ sayılır). AUC = 0,5 → segmentler riski ayırmıyor.

- **Sızıntıyı önleme (çapraz uyum):** Segmentler TARGET'sız oluşturulur; ama segment oranı TARGET'tan
  hesaplandığı için 5 katlı tabakalı bölme yapılır: oranlar 4 katta hesaplanır, 5. kattaki müşterilere skor
  olarak verilir; tüm katlar birleştirilip tek AUC hesaplanır.
- **Belirsizlik:** 500 bootstrap ile %95 güven aralığı; modeller arası fark için **eşli bootstrap** (aynı
  yeniden örneklemde iki AUC'nin farkı) → farkın güven aralığı 0'ı içermiyorsa fark anlamlı.
- **Ek ölçütler:** Gini = 2·AUC − 1; en riskli/en güvenli segment oran çarpanı (max/min); en riskli segmentin
  lift'i (oran / genel oran); segment × TARGET bağımsızlık χ² testi ve Cramér's V; segment oranları için Wilson
  %95 güven aralıkları.
- **Referans tavan:** Aynı özelliklerle gözetimli lojistik regresyon (5 katlı CV AUC). Segment AUC'sinin buna
  oranı, "etiket görmeyen segmentasyonun risk bilgisinin ne kadarını koruduğu" yorumunu verir.
- AUC **hiçbir seçimde kullanılmaz** (k, mimari, d); yalnızca raporlanır.

### 7.3 Kararlılık — ARI ile nasıl ölçülür

**Soru:** Veriyi biraz değiştirsek aynı segmentleri bulur muyuz? (Ben-Hur vd., 2002; Lange vd., 2004)

Protokol (her model için aynı):
1. Müşterilerin %20'si sabit bir **değerlendirme kümesi E** olarak ayrılır; kalan %80 havuzdur.
2. b = 1…B (B = 10) tekrarında havuz rastgele **iki ayrık yarıya** (A_b, B_b; her biri ≈ 123 bin) bölünür.
3. Her yarıda **tüm hat sıfırdan** eğitilir: PCA/AE yeniden öğrenilir, K-Means yeniden kurulur (M0'da yalnız
   K-Means). Ön işleme sabit tutulur.
4. İki model de E'deki müşterileri segmentlere atar (`predict`); iki etiketleme arasında
   **Adjusted Rand Index** hesaplanır: ARI_b = ARI(etiket_A(E), etiket_B(E)).
5. Ortalama ± standart sapma ve en kötü değer raporlanır.

ARI, iki bölümlemenin müşteri çiftleri üzerindeki uyumunu şansa göre düzeltir (Hubert & Arabie, 1985):
1 = birebir aynı, ≈ 0 = rastgele düzeyde uyum. Etiket numaralarına duyarsızdır, hizalama gerekmez.
E iki modelin eğitiminde de yer almadığı için ölçüm "görülmemiş müşteriler" üzerindedir.

### 7.4 Yeniden oluşturma hatası

%80/%20 eğitim/test bölmesi; PCA ve AE eğitimde öğrenilir, **test kümesinde** ön işlenmiş uzaydaki ortalama
kare hata (MSE). M0'da boyut indirgeme olmadığı için tanımsızdır (0).

### 7.5 Diğer

- **Süre:** temsil öğrenme + K-Means süresi (saniye, tüm veri).
- **Açıklanabilirlik:** derinliği 4 olan karar ağacının segment etiketlerini orijinal birimli özelliklerden
  tahmin doğruluğu (%30 test; "sadakat/fidelity"). Yüksekse segmentler basit kurallarla anlatılabilir.
- **Modeller arası uyum:** ARI ve NMI matrisi, çapraz tablo ısı haritası.
- **Adillik denetimi:** segmentlerde kadın oranı, χ² ve Cramér's V (cinsiyet modelde yok ama vekil değişkenlerle
  dolaylı ilişki olabilir).

## 8. Yorumlama çıktıları

Profil ısı haritası (popülasyon ortalamasından standart sapma cinsinden fark, hücrelerde orijinal birimde medyan),
segment kartları (büyüklük, temerrüt oranı ± GA, temel medyanlar, en ayırt edici özellikler, pasif değişken
dağılımları), karar ağacı kuralları, PCA düzleminde segment haritası (her segment ayrı panel).
**İş önerilerini ve segment adlarını Merve yazar**; kod yalnızca tanımlayıcı özet üretir.

## 9. Çıktılar (`outputs/`)

| Dosya | İçerik |
|---|---|
| `01`…`15_*.png` | Rapor grafikleri (200 dpi) |
| `results.json` | Rapordaki tüm sayılar |
| `method_comparison.csv` | Üç modelin ölçüt tablosu |
| `k_selection.csv`, `dimension_sweep.csv`, `stability_ari.csv` | Ara sonuç tabloları |
| `segment_cards.csv`, `segment_profiles.csv` | Segment profilleri |
| `customer_segments.csv` | SK_ID_CURR → üç modelin segmenti |
| `surrogate_tree_rules.txt` | Karar ağacı kuralları |
| `segmentation_model.joblib` | Ön işleme + 3 model (yeni müşteriyi segmentlemek için) |

## 10. Kapsam dışı / isteğe bağlı

- **DEC (Xie vd., 2016):** AE kodlayıcısını kümeleme KL kaybıyla ince ayarlar. PyTorch olmadan NumPy ile
  yazılabilir ama ek iş yükü getirir; temel karşılaştırma bittikten sonra hocayla konuşulup eklenebilir.
- Diğer 4 tablo (installments, POS_CASH, credit_card_balance, bureau_balance): hocaya bildirilen kapsam 3 tablo;
  "gelecek çalışma" olarak anılabilir.

## 11. Açık sorular (hocaya/Merve'ye)

- Kılavuzdaki "Abstract 5–10 sayfa" ifadesi (muhtemelen baskı hatası).
- Kılavuz PDF'i ve rapor üretim betikleri (`build_report.py` vb.) bu bilgisayarda yok; rapor aşamasında gerekli.
- k'nın nihai değeri: otomatik kural + iş yorumu birlikte değerlendirilecek.
