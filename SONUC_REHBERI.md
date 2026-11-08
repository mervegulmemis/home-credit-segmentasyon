# Sonuç Rehberi — Sayılar ve grafikler ne anlatıyor?

Bu belge, tam çalıştırmanın (307.511 müşteri) çıktılarını **açıklar**. Rapordaki yorumlar senin
cümlelerin olmalı. Her bölümün sonunda "Raporda cevaplaman gereken sorular" var: bulgular bölümünü bu
soruları yanıtlayarak yazabilirsin. Tüm sayıların kaynağı `outputs/results.json` ve `outputs/*.csv` dosyalarıdır.

> Sayıları rapora elle kopyalarken yuvarlamayı tutarlı yap: AUC ve ARI 3 basamak, oranlar % ile 1 basamak.

---

## 1. Veri ve özellikler

| | Değer |
|---|---|
| Müşteri | 307.511 (temerrüt oranı %8,07) |
| Bureau satırı / önceki başvuru satırı | 1.716.428 / 1.670.214 |
| Bureau kaydı olan / önceki başvurusu olan | %85,7 / %94,6 |
| `DAYS_EMPLOYED = 365243` (emekli) | %18,0 |
| Aday özellik → seçilen aktif özellik | 45 → **40** |

**Elenen 5 özellik** (`outputs/feature_selection.csv`):
- *Mal bedeli*: Kredi tutarıyla Spearman r = 0,985 (ikisi neredeyse aynı bilgi).
- *Çalışma / yaş*: Çalışma süresiyle r = 0,981.
- *Güncel gecikme tutarı*, *maks. gecikme günü*, *kredi uzatma sayısı*: Müşterilerin %97–99'unda 0, yani
  neredeyse sabit. K-Means'te ya hiçbir şey ayırmazlar ya da çok küçük bir grubu yapay biçimde öne çıkarırlar.

**Blok ağırlıkları (MFA):**

| Blok | Özellik | λ₁ | Ağırlık 1/√λ₁ |
|---|---|---|---|
| Başvuru | 20 | 3,40 | 0,543 |
| Bureau | 11 | 4,65 | 0,464 |
| Önceki başvuru | 9 | 3,19 | 0,560 |

Bureau bloğunun λ₁'i en büyük; yani sütunları birbiriyle en çok ilişkili olan blok bu. Bu yüzden en çok o
küçültülüyor. Ağırlık olmasaydı bureau, 11 sütunla "11 oy" kullanırdı; ama bu sütunlar aslında az sayıda
bağımsız bilgi taşıyor.

**Raporda cevaplaman gereken sorular**
- Hangi değişkenleri neden aktif, hangilerini neden pasif yaptın? (Kategorikler neden kümelemeye girmedi?)
- Emeklilerdeki 365243 değerini neden 0 yıl olarak kodladın, medyanla doldurmak neyi bozardı?
- Blok ağırlığı olmadan ne oluyordu? (PLAN.md §5: ağırlıksız denemede en ayırt edici 18 özelliğin tamamı
  kredi geçmişindendi.)

---

## 2. PCA ve ortak boyut d — Şekil `03_pca_varyans.png`

- Varyansın %90'ını geçmek için **d = 22** bileşen gerekiyor (açıklanan varyans %91,1). 40 özellikten 22'ye
  inmek ılımlı bir indirgeme.
- **Ne anlama geliyor:** Veride birkaç baskın eksen yok; bilgi çok sayıda yöne yayılmış. Birinci bileşen
  varyansın yalnızca %11,7'sini, ikincisi %9,9'unu açıklıyor.
- **PC1** en çok önceki başvuru değişkenleriyle yükleniyor (önceki kredi ort., başvuru sayısı, onay oranı ters
  yönde, yıllık bureau sorgusu): "kredi arama yoğunluğu" ekseni. **PC2** kredi tutarı, taksit, kredi/gelir ve
  dış skorla yükleniyor: "kredinin büyüklüğü" ekseni. (`results.json → pca.pc1_top_loadings`) Kredi verisinde bu beklenen bir durum: gelir, yaş, kredi geçmişi ve
  bölge birbirinden büyük ölçüde bağımsız bilgiler.

**Sorular:** %90 eşiğini neden seçtin (literatürde %80–95 yaygın)? d büyük çıkınca PCA'nın "sıkıştırma"
avantajı ne kadar kalıyor?

---

## 3. Autoencoder — Şekil `04_ae_ogrenme_egrisi.png`, `05_yeniden_olusturma_boyut.png`

**Mimari seçimi** (yalnızca doğrulama yeniden oluşturma hatasına göre):

| Gizli katmanlar | Doğrulama MSE | Epok | Parametre |
|---|---|---|---|
| (32) | 0,0228 | 49 | 4.094 |
| (64, 32) | 0,0085 | 200 | 10.878 |
| **(128, 64)** | **0,0057** | 200 | 29.886 |

Seçilen: **40 → 128 → 64 → 22 → 64 → 128 → 40**, tanh, Adam, erken durdurma.
Not: Büyük iki mimari 200 epok sınırına ulaştı; daha uzun eğitimle hata biraz daha düşebilirdi (sınırlılık).

**Boyut taraması (Hinton & Salakhutdinov, 2006'nın tablo verisine uyarlanmış hâli)**, test kümesinde MSE:

| d | PCA | AE | AE − PCA | Doğrusal AE |
|---|---|---|---|---|
| 2 | 0,216 | 0,161 | −%25 | 0,216 |
| 4 | 0,171 | 0,105 | −%39 | 0,171 |
| 8 | 0,116 | 0,058 | −%50 | 0,116 |
| 12 | 0,081 | 0,030 | −%63 | 0,081 |
| 16 | 0,054 | 0,017 | −%68 | 0,054 |
| 22 | 0,024 | 0,006 | **−%76** | 0,024 |

İki bulgu:
1. **Doğrusal AE = PCA (her d'de).** Kuramın öngördüğü sonuç (Baldi & Hornik, 1989): doğrusal bir AE ancak
   PCA alt uzayını öğrenebilir. Bu, AE uygulamasının doğru çalıştığının kanıtı; raporda "doğrulama" olarak
   kullanılabilir.
2. **Doğrusal olmayan AE her d'de PCA'dan iyi** ve fark d arttıkça büyüyor. Hinton & Salakhutdinov'un temel
   iddiası bu veride de geçerli: doğrusal olmayan kodlayıcı, aynı boyutta daha çok bilgi saklıyor.

**Sorular:** Doğrusal AE kontrolü neden önemli? AE'nin PCA'yı yenmesi veride doğrusal olmayan ilişkiler
olduğunu mu gösteriyor? (Arka plan: tanh katmanları değişkenler arasındaki eğrisel ilişkileri ve
etkileşimleri sıkıştırabilir; PCA yalnızca doğrusal bileşimleri görür.)

---

## 4. k seçimi — Şekil `06_k_secimi.png`, tablo `k_selection.csv`

**k = 6** seçildi:
- Dirsek (kneedle) yöntemi üç uzayda da **bağımsız olarak k = 6** buldu.
- k ∈ [3, 8] aralığında Silhouette ve DB sıralamalarının ortalaması en iyi olan k = 6.
- En küçük segment payı %8,8 ve üzerinde.

**Dikkat:** Silhouette k = 2'de en yüksek; bu, kümeleme ölçütlerinde sık görülen bir durum. Ancak 2 segment
iş açısından işe yaramaz, bu yüzden aralık 3–8 ile sınırlandı. Raporda bu gerekçeyi açıkça yaz.

**Sorular:** k'yı yalnızca istatistiğe göre mi, iş anlamına göre de mi seçtin? 3–8 sınırının gerekçesi ne?

---

## 5. Üç modelin karşılaştırması — Şekil `11_yontem_karsilastirma.png`, tablo `method_comparison.csv`

### 5.1 İç geçerlilik

| | Ham | PCA | AE |
|---|---|---|---|
| Silhouette, **ortak uzay** (↑) | 0,067 | 0,067 | 0,046 |
| Davies–Bouldin, ortak uzay (↓) | 2,85 | 2,85 | 3,68 |
| Calinski–Harabasz, ortak uzay (↑) | 16.231 | 16.211 | 12.075 |
| Silhouette, **kendi uzayı** | 0,067 | 0,073 | **0,136** |
| Davies–Bouldin, kendi uzayı | 2,85 | 2,71 | **2,15** |

**Bu tablonun en önemli dersi:** AE kendi uzayında en iyi görünüyor ama ortak uzayda en kötü. Kendi-uzay
ölçütleri karşılaştırılamaz: her temsil kendi geometrisinde ölçülüyor ve AE, kümelerin sıkışık göründüğü bir
uzay üretebiliyor. Hocanın "aynı koşullarda karşılaştır" uyarısı tam bu nedenle önemli.

Arka plan: AE'nin amacı **yeniden oluşturma**, kümelemeye uygunluk değil. Düşük yeniden oluşturma hatası,
kümelerin orijinal özellik uzayında daha iyi ayrılacağını garanti etmez. Xie vd. (2016, DEC) tam bu boşluğu
kapatmak için kodlayıcıyı doğrudan kümeleme kaybıyla eğitmeyi önerir.

Silhouette değerlerinin genel olarak düşük olması (~0,07), müşterilerin keskin ve doğal gruplar oluşturmadığını
gösterir. Bu yöntemin başarısızlığı değil, verinin yapısıdır: segmentasyon burada "doğal kümeleri keşfetmek"
değil, "sürekli bir müşteri uzayını yorumlanabilir bölgelere ayırmak" olarak düşünülmeli.

### 5.2 Temerrüt ayrıştırma — Şekil `07_segment_temerrut.png`, `08_risk_roc.png`

| | AUC [%95 GA] | Gini | En riskli / en güvenli | En riskli segmentin lift'i |
|---|---|---|---|---|
| Ham | 0,572 [0,568–0,575] | 0,144 | 2,28× | 1,26 |
| PCA | 0,573 [0,569–0,576] | 0,146 | 2,37× | 1,25 |
| AE | 0,571 [0,567–0,574] | 0,143 | **2,49×** | **1,37** |
| Lojistik regresyon (gözetimli, referans) | 0,743 | 0,486 | | |

- Eşli bootstrap: PCA − Ham = +0,001 [0,0002–0,0022] istatistiksel olarak anlamlı ama **pratikte önemsiz**.
  AE ile diğerleri arasındaki farklar anlamlı değil (güven aralıkları 0'ı içeriyor).
- Segmentasyon, gözetimli modelin ayrıştırma gücünün (AUC − 0,5) yaklaşık **%30'unu** yakalıyor. Hiç etiket
  görmeyen bir yöntem için bu anlamlı bir oran, ama segmentler bir skor kartının yerini tutmaz.
- AE'nin AUC'si diğerleriyle aynı, ama **uç segmenti daha iyi ayırıyor** (lift 1,37). Toplam sıralama
  aynıyken riskli grubu daha "saf" toplamak, iş açısından ayrı bir değer.

**Sorular:** AUC'nin kümeler için nasıl tanımlandığını (PLAN.md §7.2) kendi cümlelerinle açıkla. Çapraz uyum
neden gerekli? AUC = 0,57 iş açısından ne demek? Neden gözetimli modelle karşılaştırdın?

### 5.3 Kararlılık (ARI) — Şekil `09_kararlilik_ari.png`, tablo `stability_ari.csv`

| | Ortalama ARI | ss | En düşük | En yüksek | Tam modelle uyum (ort.) |
|---|---|---|---|---|---|
| Ham | **0,964** | 0,008 | 0,950 | 0,975 | 0,979 |
| PCA | **0,962** | 0,010 | 0,943 | 0,976 | 0,978 |
| AE | 0,501 | 0,187 | 0,193 | 0,767 | 0,409 |

- Ham ve PCA son derece kararlı: iki ayrık veri yarısında sıfırdan kurulan modeller, görülmemiş 61.502
  müşteriyi neredeyse aynı biçimde gruplandırıyor.
- AE'nin kararlılığı **orta ile zayıf arasında** ve tekrardan tekrara çok değişiyor (0,19–0,77). Yani aynı
  veriden eğitilen iki AE, müşterileri oldukça farklı segmentlere ayırabiliyor.
- **Arka plan (neden?):** PCA'nın çözümü tektir (işaret dışında); veri biraz değişse de aynı eksenleri
  bulur. AE ise dışbükey olmayan bir kaybı rastgele başlangıçtan optimize eder; her eğitim farklı ama eşit
  derecede "iyi" bir gizli uzay bulabilir. K-Means bu uzaydaki geometriye bağlı olduğundan segmentler de
  değişir. Yani düşük yeniden oluşturma hatası tekrarlanabilir segmentleri garanti etmiyor.

**Sorular:** ARI'yi nasıl ölçtüğünü (PLAN.md §7.3) kendi cümlelerinle anlat: neden iki ayrık yarı, neden
ortak bir değerlendirme kümesi E? Bir banka için segmentlerin kararlı olması neden önemli (ör. her ay model
yenilendiğinde müşterinin segmenti değişirse ne olur)?

### 5.4 Açıklanabilirlik — karar ağacı sadakati (`surrogate_tree_rules_*.txt`, Şekil `14_karar_agaci.png`)

| | Doğruluk | Makro F1 |
|---|---|---|
| Ham | 0,696 | 0,694 |
| PCA | 0,689 | 0,686 |
| AE | **0,865** | **0,812** |

Derinliği 4 olan (en fazla 16 kurallı) bir ağaç, AE segmentlerini %86,5 doğrulukla yeniden üretebiliyor;
Ham ve PCA segmentlerini ise ~%69. **AE'nin tek açık üstünlüğü burada.**

**Olası açıklama** (kesin değil, bir hipotez olarak yaz): AE segmentleri "kaydı var / yok" gibi keskin
eşiklere dayanıyor. Örneğin AE'nin S4'ü bureau kaydı **olmayan müşterilerin tamamı** (%100), ağacın ilk
bölmesi de "kredi tipi çeşitliliği ≤ 0,5". Tanh katmanları sıfır yoğun (zero-inflated) değişkenlerde
"var/yok" ayrımını keskinleştirebilir; böyle segmentler basit kurallarla daha kolay anlatılır. Ham/PCA
segmentleri ise sürekli değişkenlerin birçoğunun bileşimine dayandığından kurallara daha zor sığıyor.

### 5.5 Yöntemler arası uyum — Şekil `10_yontem_uyumu.png`

| | ARI | NMI |
|---|---|---|
| Ham – PCA | 0,960 | 0,941 |
| Ham – AE | 0,310 | 0,375 |
| PCA – AE | 0,302 | 0,363 |

- **PCA ≈ Ham:** 22 bileşen varyansın %91'ini koruduğu için K-Means neredeyse aynı bölümlemeyi buluyor.
  Raporda önemli bir yorum: bu veride PCA, segmentleri değiştirmeden boyutu 40'tan 22'ye indiriyor (daha hızlı,
  daha az gürültü), ama yeni bir yapı da ortaya çıkarmıyor.
- **AE farklı bir segmentasyon** buluyor. Örneğin Ham'da olmayan "kentli, yüksek gelirli" küçük bir segment
  (AE S3: %8,8, temerrüt %4,4) AE'de ayrı bir grup olarak çıkıyor.

### 5.6 Genel tablo

| Ölçüt | En iyi | Not |
|---|---|---|
| İç geçerlilik (ortak uzay) | Ham ≈ PCA | AE belirgin biçimde zayıf |
| Risk AUC | eşit | farklar pratikte önemsiz |
| Uç riskli segmenti ayırma (lift) | AE | 1,37 vs 1,25 |
| Kararlılık | Ham ≈ PCA | AE 0,50 |
| Yeniden oluşturma | AE | PCA'dan %76 düşük hata |
| Açıklanabilirlik (ağaç) | AE | 0,865 vs ~0,69 |
| Süre | PCA (~9 sn) | AE ~280 sn (~30 kat; süreler çalıştırmadan çalıştırmaya biraz değişir) |

Kodun "özet sıralaması" (Silhouette, DB, AUC, ARI, sadakat sıralamalarının ortalaması) **Ham K-Means'i** öne
koyuyor; bu yüzden Şekil 13–15 Ham model için çizildi. Ham ve PCA neredeyse aynı segmentleri verdiği için
raporda ana model olarak PCA + K-Means'i de seçebilirsin; gerekçesini sen yazmalısın.

**Raporun ana tartışma sorusu:** "Daha iyi temsil (düşük yeniden oluşturma hatası) daha iyi segmentasyon
demek mi?" Bu veride cevap: **hayır, otomatik olarak değil.** AE veriyi PCA'dan çok daha iyi sıkıştırıyor;
ama segmentleri daha kararsız, ortak uzayda daha az ayrık ve riski daha iyi ayırmıyor. Bu, Xie vd. (2016)'nın
DEC'i önerme gerekçesiyle örtüşür: kodlayıcı yeniden oluşturma için değil, kümeleme için eğitilmeli.

---

## 6. Segment profilleri — Şekil `12_profil_isi_haritasi_*.png`, tablo `segment_cards.csv`

Aşağıdaki **betimlemeler yalnızca verinin söylediği**dir; segment **adlarını ve iş önerilerini sen koy.**
(T: temerrüt oranı, genel %8,07. Medyanlar orijinal birimde.)

### Ham K-Means (k = 6)

| Seg. | Pay | T [%95 GA] | Belirgin özellikler (genel ortalamaya göre) |
|---|---|---|---|
| S1 | %20,4 | %9,7 [9,5–9,9] | Çok sayıda önceki başvuru (medyan 7), düşük onay oranı (0,50), ret oranı 0,21; çok bureau kredisi (6) ve yüksek aktif borç; yıllık bureau sorgusu yüksek; gelir görece yüksek |
| S2 | %19,0 | %6,2 [6,0–6,4] | Büyük kredi (810 B), kredi/gelir 5,1, uzun vade; az önceki başvuru (2), onay oranı 1,0 |
| S3 | %16,9 | %8,4 [8,2–8,7] | Küçük kredi (225 B), düşük taksit, kredi/gelir 1,8; gelir düşük (121 B); döner kredi (revolving) payı diğerlerinden yüksek (%23) |
| S4 | %14,8 | %10,1 [9,9–10,4] | Bureau kaydı **yok** (%95): kredi geçmişi görünmeyen müşteriler |
| S5 | %15,1 | **%4,5** [4,3–4,6] | Aktif kredisi yok, eski ve kapanmış krediler (son krediden beri ~2,9 yıl); en yüksek dış skor (0,63); en yaşlı (49), emekli payı %27,5 |
| S6 | %13,8 | %9,7 [9,4–9,9] | Çocuk 2, hane 4; kişi başı gelir en düşük (39 B); en genç (35,5); evli %86; emekli payı %1 |

- En riskli / en güvenli segment oranı 2,3 kat (S4 ↔ S5).
- **Pasif değişkenler** (eğitim, gelir tipi, sözleşme tipi, konut) segmentler arasında çok az farklı: her
  segmentte "Working, ortaöğretim, nakit kredi, evli, ev/daire" baskın. Yani bu segmentasyon demografik değil,
  **finansal davranış ve kredi geçmişi** temelli. Raporda bunu belirt.

### AE + K-Means'in farklı yönleri

- AE S4: bureau kaydı olmayanların **tamamı** (Ham S4 ile büyük ölçüde aynı grup).
- AE S1: en riskli segment (%11,1, lift 1,37): çok başvuru ve yüksek ret oranı (0,33).
- AE S3: kentli (bölge nüfus yoğunluğu yüksek, bölge puanı 1), yüksek gelirli (225 B) küçük grup (%8,8),
  en düşük risk (%4,4); gelir tipinde "Commercial associate" öne çıkıyor.

**Sorular:** Her segmente bir ad ver ve bir iş önerisi yaz (ör. ürün, limit, iletişim kanalı, risk
politikası). En riskli iki segment için ne önerirsin? S4 (kredi geçmişi yok) için bankanın riski nasıl
ölçmesi gerekir?

---

## 7. Karar ağacı — Şekil `14_karar_agaci.png`

Ham model için ilk bölme "Bureau toplam kredi ≤ 72": kredi geçmişi olan ve olmayan müşterileri ayırıyor
(S4). Sonraki bölmeler hane büyüklüğü (S6), aktif kredi sayısı (S5), kredi tutarı (S3) ve önceki onay oranı
(S1/S2). Ağacın %69 sadakati, bu kuralların segmentlerin "kabaca" ama tam olmayan bir özeti olduğunu gösterir.

---

## 8. Cinsiyet denetimi — Şekil `15_cinsiyet_denetimi.png`

| | Kadın payı aralığı | Genelden en büyük sapma | Cramér's V |
|---|---|---|---|
| Ham | %62,4 – %68,1 | 3,5 puan | 0,046 |
| PCA | %62,2 – %68,6 | 3,7 puan | 0,049 |
| AE | %61,2 – %68,8 | 4,7 puan | 0,064 |

(Genel kadın payı %65,8.) χ² testleri anlamlı çıkıyor, ama bunun nedeni 307 bin gibi çok büyük bir örneklem;
**etki büyüklüğü (Cramér's V < 0,1) çok küçük.** Cinsiyet modele girmediği hâlde hafif bir ilişki var, çünkü
bazı değişkenler (ör. hane yapısı, gelir) cinsiyetle dolaylı ilişkili. Raporda "istatistiksel anlamlılık ≠
pratik önem" ayrımını vurgula.

---

## 9. Sınırlılıklar (raporda yer vermen gerekenler)

1. Autoencoder scikit-learn MLP ile kuruldu (PyTorch yok): en fazla 100 bin satırla, 200 epokla eğitildi ve
   büyük mimariler bu sınıra ulaştı. Dropout, batch normalization gibi teknikler yok.
2. Silhouette değerleri düşük: veride keskin doğal kümeler yok; K-Means küresel küme varsayar.
3. Yalnızca 3 tablo kullanıldı; ödeme davranışı tabloları (installments, POS_CASH, credit_card_balance)
   dışarıda kaldı.
4. k = 6 kısmen iş tercihine dayalı (3–8 aralığı).
5. MFA blok ağırlığı bir tasarım kararı; ağırlıksız sürümle duyarlılık analizi (`HC_BLOCK_WEIGHT=0`) henüz
   yapılmadı.
6. Kararlılık protokolünde ön işleme sabit tutuldu; yalnızca PCA/AE ve K-Means yeniden eğitildi.
7. TARGET yalnızca `application_train`'de var; sonuçlar Home Credit portföyüne özgü (dış geçerlilik sınırlı).

## 10. Olası ek çalışmalar (hocaya danış)

- Blok ağırlıksız duyarlılık analizi (tek komut, ~2,5 saat).
- AE kararsızlığını azaltmak için: birden çok AE'nin ortalaması/topluluğu, ya da DEC (Xie vd., 2016) ile
  kümeleme odaklı ince ayar.
- k = 5 ve k = 7 ile sonuçların değişip değişmediği (`HC_K=5`).
