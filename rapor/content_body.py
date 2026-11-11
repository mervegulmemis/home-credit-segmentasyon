"""Raporun metin kısmı: bölümler ve ekler.

Blok türleri:
  ("h2", başlık) · ("h3", başlık) · ("p", metin) · ("bul", [maddeler]) · ("num", [maddeler])
  ("eq", latex, etiket) · ("fig", yol, etiket, açıklama[, genişlik_cm]) · ("tab", etiket, açıklama, tablo_fonk[, seçenekler])
  ("code", metin) · ("note", metin) · ("pagebreak",)
Satır içi: **kalın**, *eğik*, $latex$, [@kaynak], {fig:etiket}, {tab:etiket}, {eq:etiket}, ==sarı vurgu==
"""
import report_tables as T

# =============================================================================================== 1. GİRİŞ
CH1 = {"num": "1", "title": "Giriş", "blocks": [
    ("p", "Tüketici finansmanı kuruluşlarının müşterileri gelir, yaş, borç yükü ve kredi geçmişi bakımından "
          "birbirinden epey farklıdır. Ürün, limit, fiyatlama ve tahsilat kararlarını bütün portföy için tek tip "
          "vermek yerine benzer müşterilerden oluşan gruplar için vermek, bu çeşitliliği yönetmenin yaygın bir "
          "yoludur. Pazarlamada pazar bölümlendirmesi olarak bilinen bu yaklaşım [@smith1956; @wedel2000] kredi "
          "riskinde de kullanılır; portföyü alt gruplara ayırıp her grup için ayrı skor kartı geliştirmek sektörde "
          "bilinen bir uygulamadır [@thomas2002; @siddiqi2006]."),
    ("p", "Kredi portföyleri çoğu zaman gelir aralığı, ürün türü ya da yaş gibi önceden belirlenmiş kurallarla "
          "bölünür. Kümeleme gibi veriye dayalı yöntemler bu kuralların göremediği grupları bulabilir, ancak sonuç "
          "büyük ölçüde kümelemenin hangi temsil üzerinde yapıldığına bağlıdır. Müşteri bilgisi birden fazla "
          "tablodan gelir ve birbiriyle ilişkili çok sayıda değişken içerir. Bu durumda PCA gibi doğrusal ya da "
          "Autoencoder (otokodlayıcı) gibi doğrusal olmayan bir boyut indirgeme adımı eklemek cazip görünür; fakat bu adımın "
          "segmentleri gerçekten iyileştirip iyileştirmediği kendiliğinden belli değildir. Denetimsiz segmentlerin "
          "bir doğru cevabı da olmadığı için karşılaştırmanın önceden tanımlanmış ölçütlerle yapılması gerekir."),
    ("h2", "Amaç ve Kapsam"),
    ("p", "Bu projede Home Credit Default Risk veri setindeki [@kaggle2018] müşteriler temerrüt etiketi "
          "kullanılmadan segmentlere ayrılmış ve aynı küme sayısıyla kurulan üç model karşılaştırılmıştır: boyut "
          "indirgeme yapılmadan ön işlenmiş özellikler üzerinde K-Means (Ham K-Means), temel bileşenler üzerinde "
          "K-Means (PCA + K-Means) ve bir Autoencoder'ın darboğaz katmanındaki kod üzerinde K-Means (AE + K-Means). "
          "Danışman önerileri doğrultusunda PCA ile Autoencoder aynı boyutta (d) kurulmuş, boyut indirgemesiz taban "
          "model karşılaştırmaya eklenmiş ve kümeler için risk AUC'si ile ARI kararlılığının nasıl hesaplandığı "
          "ayrıntılı olarak tanımlanmıştır (Bölüm {sec:olcutler})."),
    ("p", "Temerrüt etiketi (TARGET) özellik seçimi, boyut, mimari ve küme sayısı kararlarının hiçbirinde "
          "kullanılmamış; yalnızca segmentler oluştuktan sonra risk ayrıştırmasını ölçmek için kullanılmıştır. "
          "Cinsiyet de modele girmemiş, yalnızca segmentlerin cinsiyet bileşimini denetlemek için kullanılmıştır. "
          "Çalışmada şu sorulara yanıt aranmıştır:"),
    ("num", ["PCA veya Autoencoder ile boyut indirgeme, Ham K-Means segmentlerini değiştirir mi; değiştiriyorsa "
             "iyileştirir mi?",
             "Aynı boyutta veriyi daha iyi yeniden oluşturan Autoencoder daha iyi segmentler verir mi?",
             "Etiket görmeden oluşturulan segmentler temerrüt riskini ne ölçüde ayırır ve veri değiştiğinde ne kadar "
             "kararlı kalır?",
             "Segmentler basit kurallarla anlatılabilir mi ve cinsiyet açısından dengeli midir?"]),
    ("p", "Hinton ve Salakhutdinov'un [@hinton2006] PCA ile Autoencoder karşılaştırması burada tablo biçimindeki "
          "kredi verisinde ve aynı boyutta tekrarlanmış, uygulamanın doğruluğu doğrusal bir Autoencoder ile kontrol "
          "edilmiştir. Segment risk AUC'si çapraz uyumla, kararlılık ise iki ayrık veri yarısı ve ortak bir "
          "değerlendirme kümesiyle ölçülmüş; iç geçerlilik ölçütleri her modelin kendi uzayında değil, ortak bir "
          "uzayda hesaplanmıştır. Farklı tablolardan gelen özelliklerin uzaklıklara orantısız katkısı ise çoklu "
          "faktör analizinin blok ağırlıklandırmasıyla dengelenmiştir."),
    ("h2", "Raporun Düzeni"),
    ("p", "Bölüm 2'de ilgili literatür, Bölüm 3'te veri seti ve ön işleme, Bölüm 4'te modeller ve değerlendirme "
          "ölçütleri anlatılmaktadır. Bulgular Bölüm 5'te verilmiş, Bölüm 6'da tartışılmış ve Bölüm 7'de "
          "sonuçlar özetlenmiştir. Özellik listesi, ek şekiller ve yazılım ayrıntıları eklerdedir."),
]}

# =============================================================================================== 2. LİTERATÜR
CH2 = {"num": "2", "title": "Literatür Taraması", "blocks": [
    ("h2", "Müşteri Segmentasyonu ve Kredi Riski"),
    ("p", "Smith [@smith1956] pazar bölümlendirmesini, pazarı farklı ihtiyaçları olan homojen alt gruplara ayırmaya "
          "dayanan ve ürün farklılaştırmasına alternatif bir strateji olarak tanımlamıştır. Wedel ve Kamakura "
          "[@wedel2000] konunun yöntemsel temellerini ele almış ve kullanışlı bir segmentin ölçülebilir, "
          "ulaşılabilir, yeterince büyük, kararlı ve eyleme dönüştürülebilir olması gerektiğini belirtmiştir. Bu "
          "projede kararlılık ve açıklanabilirliğin ayrı ölçütler olarak raporlanması bu ölçütlere dayanır. Ngai ve "
          "diğerleri [@ngai2009] müşteri ilişkileri yönetimindeki veri madenciliği çalışmalarını sınıflandırmış ve "
          "kümelemenin müşteri tanımlama aşamasında en çok kullanılan teknikler arasında olduğunu bulmuştur."),
    ("p", "Kredi riski literatürü ağırlıklı olarak gözetimli modellere odaklanır. Hand ve Henley [@hand1997] kredi "
          "skorlamasındaki istatistiksel sınıflandırma yöntemlerini derlemiş, Lessmann ve diğerleri [@lessmann2015] "
          "çok sayıda sınıflandırıcıyı aynı veri setleri üzerinde karşılaştırmıştır. Thomas, Edelman ve Crook "
          "[@thomas2002] ile Siddiqi [@siddiqi2006], risk sürücüleri gruplar arasında farklılaştığında portföyü "
          "bölüp her gruba ayrı skor kartı kurmanın tahmin gücünü ve yorumlanabilirliği artırabileceğini anlatır. "
          "Denetimsiz segmentlerin riski ne kadar ayırdığını ölçmek bu nedenle anlamlıdır. Kredi skorlamasında "
          "adillik ölçütleri ve bunların kârlılıkla ilişkisi ise Kozodoi ve diğerleri [@kozodoi2022] tarafından "
          "incelenmiştir."),
    ("p", "Banka müşterilerinin kümelenmesine dair uygulamalı çalışmalardan Berdibek ve Gürçay [@berdibek2026], "
          "8.950 kredi kartı kullanıcısının altı aylık işlem verisini K-Means ile pasif, riskli borçlu, VIP/sadık "
          "ve düşük profilli olmak üzere dört segmente ayırmıştır. Barkhordar ve diğerleri [@barkhordar2021], Berka "
          "banka verisindeki işlem zaman serilerini LSTM tabanlı bir kodlayıcı-kod çözücü, dinamik zaman bükmesi ve "
          "RFM puanlarıyla temsil edip K-Means uygulamış; ağın yeniden oluşturma hatasının yüksek olmasının "
          "kümeleme kalitesini mutlaka düşürmediğini gözlemlemiştir. Smutek ve diğerleri [@smutek2024] ise perakende "
          "müşterilerinde Autoencoder gömmelerini tek-sıcak kodlamayla karşılaştırmış ve gömmelerle daha "
          "iyi küme ölçütleri elde etmiştir."),
    ("h2", "K-Means ve Küme Sayısının Belirlenmesi"),
    ("p", "K-Means, her gözlemi en yakın merkeze atayarak küme içi kareler toplamını en küçükler [@macqueen1967; "
          "@lloyd1982]. Basit, ölçeklenebilir ve kolay yorumlanabilir olduğu için hâlâ en yaygın kümeleme "
          "yöntemidir [@jain2010]. Algoritma yerel bir çözüme takılabildiğinden birden çok başlangıçla çalıştırılır; "
          "k-means++ başlatması [@arthur2007] bu riski azaltır. Öklid uzaklığı kullandığı için özelliklerin "
          "ölçeğinden etkilenir ve kümelerin yaklaşık küresel ve benzer büyüklükte olduğunu örtük olarak varsayar."),
    ("p", "Küme sayısını seçmek için her durumda işe yarayan tek bir ölçüt yoktur; Milligan ve Cooper "
          "[@milligan1985] benzetim verisinde çok sayıda ölçütü karşılaştırarak bunu göstermiştir. Sık kullanılan "
          "yaklaşımlar dirsek yöntemi, Silhouette katsayısı [@rousseeuw1987], Davies–Bouldin [@davies1979] ve "
          "Calinski–Harabasz [@calinski1974] indeksleri ile gap istatistiğidir [@tibshirani2001]. Dirseği gözle "
          "belirlemek öznel kaldığından Satopää ve diğerlerinin [@satopaa2011] kneedle algoritması gibi otomatik "
          "yöntemler de kullanılabilir."),
    ("h2", "Boyut İndirgeme ve Temsil Öğrenme"),
    ("p", "Temel bileşenler analizi (PCA), varyansı en çok açıklayan dik doğrusal yönleri bulur [@pearson1901; "
          "@jolliffe2016]. Kümelemeden önce PCA uygulamanın başlıca gerekçeleri, yüksek boyutta uzaklıkların ayırt "
          "ediciliğini yitirmesi [@beyer1999] ve gürültünün azaltılmasıdır. Ding ve He [@ding2004], K-Means küme "
          "göstergelerinin sürekli gevşetilmiş çözümünün temel bileşenlerle verildiğini göstermiştir. Bu sonuca "
          "göre varyansın büyük kısmını koruyan bir PCA temsili K-Means bölümlemesini fazla değiştirmemelidir."),
    ("p", "Autoencoder, girdisini bir darboğaz katmanından geçirip yeniden oluşturmayı öğrenen bir sinir ağıdır "
          "[@rumelhart1986; @goodfellow2016] ve Kramer [@kramer1991] tarafından doğrusal olmayan bir PCA olarak "
          "önerilmiştir. Baldi ve Hornik [@baldi1989], doğrusal bir Autoencoder'ın kare hata kaybındaki en iyi "
          "çözümünün temel bileşenler alt uzayı olduğunu kanıtlamıştır. Hinton ve Salakhutdinov [@hinton2006] ise "
          "katman katman ön eğitimle başlatılan derin Autoencoder'ların görüntü ve belge verisinde aynı boyuttaki "
          "PCA'dan çok daha düşük yeniden oluşturma hatası verdiğini ve iki boyutlu kodlarda sınıfları daha iyi "
          "ayırdığını göstermiştir. Tablo biçimindeki veride durum farklı olabilir: Grinsztajn ve diğerleri "
          "[@grinsztajn2022], tipik tablo verilerinde derin modellerin çoğu zaman ağaç tabanlı modellerin gerisinde "
          "kaldığını bulmuştur."),
    ("p", "Birden fazla tablodan gelen değişkenler birlikte analiz edildiğinde, çok sayıda ve birbiriyle güçlü "
          "ilişkili değişken içeren bir tablo analize hâkim olabilir. Çoklu faktör analizi (MFA), her bloğun "
          "değişkenlerini o bloğun ilk özdeğerinin kareköküne bölerek bu etkiyi dengeler [@escofier1994; "
          "@abdi2013]. Bu projede aynı ağırlıklandırma kümelemeden önce uygulanmıştır."),
    ("h2", "Derin Kümeleme"),
    ("p", "Autoencoder ile boyut indirgeyip ardından K-Means uygulamak iki aşamalı bir yöntemdir: kodlayıcı "
          "yalnızca yeniden oluşturma için eğitilir ve kümeleme amacını bilmez. Xie ve diğerleri [@xie2016] bu "
          "nedenle Derin Gömülü Kümeleme (DEC) yöntemini önermiştir. DEC, Autoencoder ile başlatıldıktan sonra kod "
          "çözücüyü bırakır ve kodlayıcıyı, yumuşak küme atamaları ile bunlardan türetilen keskinleştirilmiş hedef "
          "dağılım arasındaki Kullback–Leibler uzaklığını en küçükleyecek şekilde yeniden eğitir. IDEC [@guo2017] "
          "bu sürece yeniden oluşturma kaybını geri ekler; DCN [@yang2017] ise boyut indirgeme ve K-Means kaybını "
          "birlikte en küçükler. Bu yöntemlerin ağ mimarisine ve kayıp fonksiyonuna göre bir sınıflandırması Min ve "
          "diğerlerinde [@min2018] bulunabilir."),
    ("p", "Kredi verisindeki güncel bir örnekte Alqaysi ve diğerleri [@alqaysi2026], LendingClub verisinden "
          "sızıntıya karşı korumalı bir analiz matrisi oluşturmuş; K-Means ve Gauss karışım modelini DEC, IDEC ve "
          "DCN ile karşılaştırmış ve DEC'in kendi gizli uzayında K-Means'ten çok daha yüksek bir Silhouette "
          "değerine ulaştığını bildirmiştir. Böyle karşılaştırmalarda ölçütün hangi uzayda hesaplandığı sonucu "
          "etkileyebilir; bu konuya Bölüm 6'da dönülmüştür."),
    ("h2", "Küme Doğrulama, Kararlılık ve Açıklanabilirlik"),
    ("p", "Küme doğrulama ölçütleri iç, dış ve göreli olarak gruplandırılır [@jain2010]. Silhouette, "
          "Davies–Bouldin ve Calinski–Harabasz gibi iç ölçütler yalnızca verinin geometrisine bakar; dış ölçütler "
          "ise kümeleri kümelemeye katılmamış bir değişkenle karşılaştırır. Bu projede temerrüt etiketi dış ölçüt "
          "olarak kullanılmıştır. Segmentin temerrüt oranını skor olarak kullanmak, kategorik bir değişkeni hedef "
          "ortalamasıyla kodlamaya benzer ve bu tür kodlamada hedef bilgisinin sızmasına dikkat etmek gerekir "
          "[@micci2001]. Skorun ayırt ediciliği ROC eğrisi altındaki alanla (AUC) ölçülür [@hanley1982; "
          "@fawcett2006]."),
    ("p", "İki bölümleme arasındaki uyum için şansa göre düzeltilmiş Rand indeksi (ARI) [@hubert1985] ve "
          "normalleştirilmiş karşılıklı bilgi (NMI) [@strehl2002; @vinh2010] kullanılır. Kümelemenin kararlılığı, "
          "verinin farklı alt örneklemlerinde bulunan çözümlerin ne kadar benzediğine bakılarak ölçülür "
          "[@benhur2002; @lange2004; @hennig2007]. Von Luxburg [@vonluxburg2010], kararlılığın doğru küme yapısını "
          "tek başına garanti etmediğini, ancak tekrar üretilebilirlik için gerekli olduğunu belirtir. Segmentlerin "
          "iş birimlerine anlatılabilmesi için bir karar ağacının [@breiman1984] küme etiketlerini ne kadar doğru "
          "yeniden ürettiğine (sadakat) bakılabilir [@craven1996; @molnar2022]. Adillik literatürü ise duyarlı bir "
          "değişken modele alınmasa bile başka değişkenler üzerinden dolaylı ilişkiler oluşabileceğini vurgular "
          "[@barocas2023]."),
    ("p", "İncelenen çalışmaların bir kısmı temsilleri kendi gizli uzaylarında hesaplanan iç ölçütlerle "
          "karşılaştırmaktadır. Boyut indirgemesiz bir taban model, aynı boyutta karşılaştırma, kararlılık ve "
          "sızıntısız risk ölçümü ise genellikle bir arada ele alınmamaktadır. Bu proje bu dört unsuru aynı veri ve "
          "aynı küme sayısı altında birleştirmektedir."),
]}

# =============================================================================================== 3. VERİ
CH3 = {"num": "3", "title": "Veri Seti ve Ön İşleme", "blocks": [
    ("h2", "Veri Kaynağı"),
    ("p", "Veri seti, Home Credit Group'un 2018'de Kaggle'da düzenlediği Home Credit Default Risk yarışmasından "
          "alınmıştır [@kaggle2018]. Kuruluş, bankacılık geçmişi sınırlı olan müşterilere tüketici kredisi "
          "vermektedir. Veri setindeki sekiz tablodan, müşteri kimliği SK_ID_CURR ile birbirine bağlanan üçü "
          "kullanılmıştır ({tab:data}). Başvuru tablosunda her satır bir müşteridir; kredi bürosu ve önceki "
          "başvuru tablolarındaki kayıtlar müşteri düzeyinde toplulaştırılmıştır."),
    ("tab", "data", "Kullanılan veri tabloları", T.t_data),
    ("p", "Etiketli başvuru tablosunda 307.511 müşteri vardır ve bunların %8,07'si temerrüde düşmüştür "
          "(TARGET = 1). Müşterilerin %85,7'sinin kredi bürosunda en az bir kaydı, %94,6'sının ise Home Credit'e "
          "en az bir önceki başvurusu bulunmaktadır. Ödeme davranışını içeren taksit, POS ve kredi kartı bakiyesi "
          "tabloları kapsam dışında bırakılmıştır."),
    ("h2", "Temizlik ve Özellik Mühendisliği"),
    ("p", "Çalışma süresini gösteren DAYS_EMPLOYED değişkeninde müşterilerin %18,0'ında 365243 gün (yaklaşık 1000 "
          "yıl) gibi gerçek dışı bir değer vardır ve bu değer neredeyse yalnızca emeklilerde görülür. Bu değeri "
          "medyanla doldurmak emeklileri ortalama süre çalışıyormuş gibi gösterecekti. Bunun yerine çalışma süresi "
          "0 yıl olarak kodlanmış ve durum EMPLOYED_ANOM bayrağıyla saklanmıştır. Cinsiyeti XNA olan dört kayıt "
          "eksik sayılmış, başvuru tarihinden geriye sayılan gün değişkenleri pozitif yıllara çevrilmiştir. Önceki "
          "başvurularda kredi tutarı 0 olan kayıtlar (iptal edilen ya da verilmeyen başvurular) tutar ve vade "
          "ortalamalarına katılmamış; peşinat oranı [0, 1], istenen/verilen kredi oranı [0, 5] aralığına "
          "sınırlanmıştır. Kredi bürosunda borç yalnızca aktif krediler için toplanmış, negatif borçlar sıfıra "
          "çekilmiş ve borç/kredi oranı [0, 5] aralığına sınırlanmıştır."),
    ("p", "Müşteri düzeyinde 45 sayısal aday özellik türetilmiştir. Başvuru tablosundan kredi/gelir, taksit/gelir, "
          "kredi/taksit (yaklaşık vade), mal bedeli/kredi ve kişi başı gelir oranları; yaş, çalışma süresi, çocuk "
          "sayısı ve hane büyüklüğü; bölge nüfus yoğunluğu, bölge puanı ve üç dış kaynak skorunun ortalaması ile en "
          "küçüğü alınmıştır. Kredi bürosundan kredi sayısı, aktif kredi sayısı ve oranı, toplam kredi tutarı, "
          "aktif borç, borç/kredi oranı, ortalama kredi yaşı, son krediden bu yana geçen süre, en yüksek gecikme "
          "tutarı, kredi türü çeşitliliği ve kredi kartı payı hesaplanmıştır. Önceki başvurulardan ise başvuru "
          "sayısı, onay ve ret oranları, ortalama kredi tutarı, taksit ve vade, istenen/verilen kredi oranı, son "
          "başvurudan bu yana geçen süre ve ortalama peşinat oranı elde edilmiştir. Seçilen özelliklerin tanımları "
          "Ek A'dadır."),
    ("p", "Kredi bürosu ya da önceki başvuru kaydı olmayan müşterilerde, kayıt yokken değeri doğal olarak sıfır "
          "olan sayı ve toplam özellikleri (ör. kredi sayısı, toplam borç) 0 ile doldurulmuştur. Oran ve süre gibi "
          "bu müşterilerde tanımsız kalan özellikler eksik bırakılmış ve ön işlemede medyanla doldurulmuştur. "
          "Kaydın olup olmadığı HAS_BUREAU ve HAS_PREV bayraklarında tutulmuştur."),
    ("h2", "Aktif ve Pasif Değişkenler"),
    ("p", "K-Means Öklid uzaklığı kullandığı için kategorik değişkenleri tek-sıcak kodlamayla eklemek, çok sayıda "
          "ikili sütun yaratarak uzaklıkları bu değişkenler lehine bozar. Bu nedenle kümelemeye yalnızca sayısal "
          "özellikler alınmıştır (aktif değişkenler). Eğitim düzeyi, gelir türü ve konut durumu gibi kategorik "
          "değişkenler ise segmentleri betimlemek için ayrıca tutulmuştur (pasif değişkenler, {tab:passive}). Bu "
          "ayrım, faktör analizindeki ek (tamamlayıcı) değişken kullanımına benzer. TARGET ve cinsiyet de pasif "
          "değişkenler arasındadır."),
    ("tab", "passive", "Pasif değişkenler ve kullanım amaçları", T.t_passive),
    ("h2", "Özellik Seçimi"),
    ("p", "Özellik seçimi TARGET kullanılmadan üç adımda yapılmıştır. İlk adımda gözlemlerin yarısından fazlasında "
          "eksik olan adaylar elenecekti; bu koşula takılan özellik çıkmamıştır. Ardından en sık değerin payı %95'i "
          "aşan, yani neredeyse sabit olan adaylar çıkarılmıştır. Bu tür değişkenler K-Means'te ya hiçbir ayrım "
          "yapmaz ya da çok küçük bir grubu yapay olarak öne çıkarır. Son adımda 50.000 kişilik bir örneklemde "
          "Spearman korelasyonları [@spearman1904] hesaplanmış ve mutlak korelasyonu 0,90'ın üzerinde olan "
          "çiftlerde, önceden belirlenen öncelik sırasında geride kalan özellik atılmıştır. Sonuçta 45 adaydan 40 "
          "aktif özellik kalmıştır. Elenen özellikler {tab:dropped}'de verilmiştir."),
    ("tab", "dropped", "Özellik seçiminde elenen adaylar", T.t_dropped),
    ("h2", "Ön İşleme"),
    ("p", "Gelir ve kredi tutarları sağa çarpık, kredi bürosu ve önceki başvuru özelliklerinin çoğu ise sıfırda "
          "yığılmalıdır. Bu nedenle ön işleme sırasıyla medyanla doldurma, çarpıklığı 1'den büyük ve negatif olmayan sütunlara logaritmik "
          "dönüşüm (log(1 + x); 40 sütunun 26'sı), standartlaştırma, ±5 standart sapmada kırpma ve blok "
          "ağırlıklandırmadan oluşur. Standartlaştırmada her sütundan ortalaması çıkarılıp sonuç standart "
          "sapmaya bölünmüştür. Kırpma hücrelerin yalnızca %0,022'sini etkilemiştir. Standartlaştırmadan sonra "
          "PCA, korelasyon matrisi üzerinde yapılmış olur. Ön işleme TARGET içermediği için tüm müşteriler "
          "üzerinde öğrenilmiştir."),
    ("p", "Aktif özelliklerin yarısı kredi bürosu (11) ve önceki başvuru (9) tablolarından gelir ve bu sütunlar "
          "kendi içlerinde güçlü biçimde ilişkilidir. 20.000 müşteriyle yapılan ağırlıksız bir ön denemede "
          "segmentleri en çok ayıran 18 özelliğin tamamı kredi geçmişi değişkeni çıkmış; gelir, yaş ve hane yapısı "
          "segment profillerinde neredeyse hiç görünmemiştir. Sonucun hangi tablodan kaç sütun türetildiğine bu "
          "kadar bağlı olmaması için MFA blok ağırlıklandırması [@escofier1994; @abdi2013] uygulanmıştır. Bu "
          "yöntemde her tablonun sütunları, o tablonun kovaryans matrisinin en büyük özdeğerinin kareköküne "
          "bölünür. Böylece her bloğun ilk temel bileşeninin varyansı 1 olur ve hiçbir tablo uzaklıklara tek "
          "başına hâkim olamaz. En çok küçültülen blok, sütunları birbiriyle en ilişkili olan kredi bürosu "
          "bloğudur ({tab:blocks}). Bu karar TARGET'a bakılarak alınmamıştır ve ağırlıksız sürüm tek bir ayarla "
          "yeniden üretilebilir (Ek C). Bu adımlardan sonra her müşteri 40 boyutlu bir vektörle temsil edilir; "
          "raporun geri kalanında bu uzay **ortak uzay** olarak anılmıştır."),
    ("tab", "blocks", "MFA blok ağırlıkları", T.t_blocks),
]}

# =============================================================================================== 4. YÖNTEM
CH4 = {"num": "4", "title": "Yöntem", "blocks": [
    ("h2", "Genel Tasarım"),
    ("p", "Üç model aynı veri, aynı ön işleme ve aynı küme sayısıyla kurulmuş, yalnızca kümelemenin yapıldığı "
          "temsil bakımından farklılaşmıştır. Ham K-Means 40 boyutlu ortak uzayı doğrudan kullanır; PCA ve "
          "Autoencoder temsilleri ise aynı d boyutundadır. Çalışmanın akışı şöyledir:"),
    ("num", ["Ortak boyut d, PCA'nın açıkladığı varyansa göre belirlenir.",
             "Autoencoder mimarisi doğrulama kümesindeki yeniden oluşturma hatasına göre seçilir ve d boyutlu "
             "darboğazla eğitilir.",
             "Üç temsilde k = 2, …, 12 için K-Means çalıştırılır ve üç modelde kullanılacak ortak k seçilir.",
             "Seçilen k ile modeller tüm müşteriler üzerinde kurulur ve segment numaraları hizalanır.",
             "Modeller iç geçerlilik, risk ayrıştırma, kararlılık, açıklanabilirlik ve cinsiyet denetimi "
             "ölçütleriyle karşılaştırılır."]),
    ("h2", "Temsiller"),
    ("p", "Taban model ortak uzayın kendisini kullanır. Boyut indirgeme olmadığından bu modelde yeniden oluşturma "
          "hatası tanımsızdır; model, boyut indirgemenin segmentlere ne kattığını görmek için referans işlevi "
          "görür."),
    ("p", "PCA modelinde veri, ortak uzayın kovaryans matrisinin ilk d özvektörüne izdüşürülür. d, açıklanan "
          "kümülatif varyansın %90'ı geçtiği en küçük bileşen sayısı olarak seçilmiştir. Literatürde %80–95 "
          "arasındaki eşikler yaygındır [@jolliffe2016]; %90 bu aralığın ortasındadır. d yalnızca PCA'ya bakılarak "
          "seçilmiş ve Autoencoder'a da aynı değer verilmiştir."),
    ("p", "Autoencoder bir kodlayıcı ve bir kod çözücüden oluşur. Kodlayıcı 40 boyutlu girdiyi d boyutlu bir koda, "
          "kod çözücü de bu kodu yeniden 40 boyuta taşır. Mimari simetriktir (40 → h₁ → h₂ → d → h₂ → h₁ → 40). "
          "Darboğaz dahil gizli katmanlarda hiperbolik tanjant, çıkış katmanında doğrusal aktivasyon "
          "kullanılmıştır. Ağ, girdi ile yeniden oluşturulan çıktı arasındaki ortalama kare hatayı en küçükleyecek "
          "şekilde eğitilmiş, aşırı öğrenmeyi sınırlamak için ağırlıklara küçük bir L2 cezası (α = 0,0001) "
          "eklenmiştir. Optimizasyon için Adam [@kingma2015] (öğrenme oranı 0,001, küme boyu 256) kullanılmıştır. "
          "Eğitim verisinin %10'u erken durdurma [@prechelt1998] için ayrılmış; bu kümedeki skor 10 epok boyunca "
          "iyileşmediğinde ya da 200 epoka ulaşıldığında eğitim durdurulmuştur. Süreyi sınırlamak için her "
          "Autoencoder en fazla 100.000 rastgele müşteriyle eğitilmiş, kodlayıcı daha sonra tüm müşterilere "
          "uygulanmıştır. Ağ, scikit-learn kütüphanesinin "
          "MLPRegressor sınıfıyla [@pedregosa2011] girdiyi kendisine eşleyecek şekilde kurulmuş; kod, öğrenilen "
          "ağırlıklarla ilk katmanlardan geçirilerek alınmıştır."),
    ("p", "Mimari seçimi için veri %80 eğitim ve %20 test olarak ayrılmış, eğitim kısmının %20'si de doğrulama "
          "kümesi yapılmıştır. Gizli katmanları (32), (64, 32) ve (128, 64) olan üç aday yalnızca doğrulama "
          "kümesindeki yeniden oluşturma hatasıyla karşılaştırılmıştır. Seçimde kümeleme ölçütü ya da TARGET "
          "kullanılmadığı için Autoencoder lehine veya aleyhine bir seçim yanlılığı oluşmamıştır."),
    ("p", "Gizli katmanı olmayan doğrusal bir Autoencoder'ın en iyi çözümü PCA alt uzayıdır [@baldi1989]. Bu "
          "yüzden her d için doğrusal bir Autoencoder da eğitilmiştir; hatasının PCA'ya eşit çıkması uygulamanın "
          "doğru çalıştığını gösterir. PCA, doğrusal Autoencoder ve doğrusal olmayan Autoencoder d = 2, 4, 6, 8, "
          "10, 12, 16, 20 ve 22 için eğitim kümesinde öğrenilmiş ve test kümesindeki ortalama kare hatayla (MSE) "
          "karşılaştırılmıştır."),
    ("h2", "Kümeleme ve Küme Sayısının Seçimi"),
    ("p", "K-Means, her müşteriyi en yakın küme merkezine atayarak küme içi kareler toplamını en küçükler. Lloyd "
          "algoritması k-means++ başlatmasıyla 10 kez (k taramasında 4 kez) çalıştırılmış ve küme içi kareler "
          "toplamı en küçük olan çözüm alınmıştır. Her temsil için k = 2, …, 12 aralığında küme içi kareler "
          "toplamı eğrisinin dirsek noktası kneedle algoritmasıyla [@satopaa2011] otomatik olarak bulunmuş, "
          "ayrıca Silhouette ve Davies–Bouldin indeksleri hesaplanmıştır. Silhouette katsayısı [@rousseeuw1987], "
          "her müşterinin kendi kümesine ne kadar yakın, en yakın komşu kümeye ne kadar uzak olduğunu −1 ile 1 "
          "arasında ölçer; büyük olması iyidir (15.000 kişilik sabit örneklem). Davies–Bouldin indeksi "
          "[@davies1979] ise her kümenin kendisine en çok benzeyen kümeyle benzerliğini, yani küme içi yayılımın "
          "merkezler arası uzaklığa oranını ortalar; küçük olması iyidir. Karşılaştırmada ayrıca "
          "kümeler arası saçılımın küme içi saçılıma oranına dayanan Calinski–Harabasz indeksi [@calinski1974] de "
          "verilmiştir."),
    ("p", "k, yönetilebilir sayıda segment elde etmek için [3, 8] aralığında aranmış ve her segmentin "
          "müşterilerin en az %2'sini içermesi istenmiştir. Bu aralıkta üç temsildeki Silhouette ve "
          "Davies–Bouldin sıralarının ortalaması en iyi olan k seçilmiş ve dirsek noktasıyla tutarlı olup "
          "olmadığına bakılmıştır."),
    ("p", "K-Means küme numaralarını rastgele verir. Modelleri segment düzeyinde karşılaştırabilmek için PCA "
          "modelinin segmentleri büyüklüğe göre numaralandırılmış (S1 en büyük) ve diğer iki modelin etiketleri, "
          "ortak müşteri sayısını en büyükleyen eşleşme Macar algoritmasıyla [@kuhn1955] bulunarak bu numaralara "
          "hizalanmıştır. Böylece örneğin S4, üç modelde de birbiriyle en çok örtüşen grubu ifade eder."),
    ("h2", "Değerlendirme Ölçütleri", "olcutler"),
    ("h3", "Ortak Uzayda İç Geçerlilik"),
    ("p", "Silhouette ve Davies–Bouldin her modelin kendi uzayında hesaplandığında sonuçlar karşılaştırılamaz, "
          "çünkü uzaylar ve uzaklık ölçekleri farklıdır; bir Autoencoder kümelerin olduğundan daha sıkışık "
          "göründüğü bir uzay üretebilir. Bu yüzden üç modelin etiketleri aynı 40 boyutlu ortak uzayda "
          "değerlendirilmiştir (Silhouette için 20.000 kişilik üç örneklemin ortalaması). Ham K-Means doğrudan bu "
          "uzayda kurulduğu için bu karşılaştırmada avantajlıdır ve yorumlarda bu durum göz önünde tutulmuştur. "
          "Modellerin kendi uzaylarındaki değerler de ayrıca verilmiştir."),
    ("h3", "Kümeler İçin Risk AUC'si"),
    ("p", "Kümeleme bir olasılık üretmediği için her müşteriye, bulunduğu segmentin temerrüt oranı skor olarak "
          "verilmiştir. Bu oranın müşterinin kendi etiketini içermemesi için beş katlı tabakalı çapraz uyum "
          "uygulanmıştır: müşteriler beş kata ayrılmış ve her kattaki müşterinin skoru, aynı segmentte bulunan "
          "diğer dört kattaki müşterilerin temerrüt oranı olmuştur. Beş kattaki skorlar birleştirilip TARGET ile "
          "tek bir ROC AUC hesaplanmıştır. Skor en fazla k farklı değer aldığından ROC eğrisi k + 1 köşeli kırık "
          "bir çizgidir."),
    ("p", "Bu tanımla AUC, rastgele seçilen temerrüde düşmüş bir müşterinin, rastgele seçilen temerrüde düşmemiş "
          "bir müşteriden daha riskli bir segmentte bulunma olasılığıdır; iki müşteri aynı segmentteyse durum "
          "yarım sayılır [@hanley1982]. AUC = 0,5 segmentlerin riski hiç ayırmadığını, AUC = 1 ise tam ayırdığını "
          "gösterir. AUC'nin yanında Gini katsayısı (2 × AUC − 1), en riskli ve en güvenli segmentin temerrüt "
          "oranları arasındaki kat farkı ve en riskli segmentin kaldıraç (lift) değeri, yani segment temerrüt "
          "oranının genel orana bölümü de raporlanmıştır."),
    ("p", "AUC'nin %95 güven aralıkları 500 bootstrap (yerine koyarak yeniden örnekleme) örneklemiyle "
          "[@efron1993] hesaplanmıştır. Modeller arasındaki farklar eşli bootstrap ile sınanmıştır: her yeniden "
          "örneklemde iki modelin AUC farkı alınmış ve farkın güven aralığı sıfırı içermiyorsa fark anlamlı kabul "
          "edilmiştir. Segment temerrüt oranları için Wilson [@wilson1927] güven aralıkları, segment ile TARGET "
          "arasındaki ilişki için ki-kare testi ve etki büyüklüğü olarak Cramér'in V katsayısı [@cramer1946] "
          "kullanılmıştır; V, 0 (ilişki yok) ile 1 (tam ilişki) arasında değer alır."),
    ("p", "Etiket kullanan bir modelin ulaşabileceği düzeyi görmek için aynı 40 özellikle bir lojistik regresyon "
          "kurulmuş ve beş katlı çapraz doğrulama AUC'si hesaplanmıştır. Segment AUC'sinin 0,5'in üzerindeki "
          "kısmının, lojistik regresyon AUC'sinin 0,5'in üzerindeki kısmına oranı, segmentasyonun bu modeldeki "
          "risk bilgisinin ne kadarını yakaladığını gösterir. AUC hiçbir model seçiminde kullanılmamıştır."),
    ("h3", "ARI ile Kararlılık"),
    ("p", "Kararlılık, veri biraz değiştiğinde aynı segmentlerin yeniden bulunup bulunmadığını ölçer. Model her "
          "yenilendiğinde müşterilerin segmentleri değişiyorsa segmentlere bağlı politikalar da tutarlılığını "
          "yitirir. Alt örneklem yaklaşımlarından [@benhur2002; @lange2004] uyarlanan aşağıdaki protokol üç model "
          "için aynen uygulanmıştır:"),
    ("num", ["Müşterilerin %20'si (61.502 kişi) sabit bir değerlendirme kümesi E olarak ayrılır; kalan %80 havuzu "
             "oluşturur.",
             "Her tekrarda havuz rastgele iki ayrık yarıya (A ve B, her biri yaklaşık 123 bin müşteri) bölünür.",
             "Her yarıda PCA veya Autoencoder ile K-Means sıfırdan eğitilir (Ham modelde yalnızca K-Means); ön "
             "işleme sabit tutulur.",
             "A ve B'de kurulan iki model E'deki müşterileri segmentlere atar ve iki etiketleme arasındaki ARI "
             "hesaplanır.",
             "Bu işlem 10 kez tekrarlanır; ARI değerlerinin ortalaması, standart sapması ve en düşük değeri "
             "raporlanır."]),
    ("p", "ARI [@hubert1985], iki bölümlemenin müşteri çiftleri üzerindeki uyumunu ölçer: iki bölümlemede de aynı "
          "kümede (ya da ikisinde de farklı kümelerde) bulunan çiftlerin payı, şansla beklenen uyum çıkarılarak "
          "düzeltilir. ARI = 1 iki bölümlemenin aynı olduğunu, ARI ≈ 0 ise uyumun şans düzeyinde kaldığını "
          "gösterir. ARI etiket numaralarına bağlı olmadığından hizalama gerektirmez. E hiçbir yarının eğitiminde "
          "kullanılmadığı için ölçüm görülmemiş müşteriler üzerinde yapılır. Ayrıca her yarı modelinin, tüm "
          "veriyle kurulan modelle E üzerindeki uyumu da hesaplanmıştır."),
    ("h3", "Açıklanabilirlik, Model Uyumu ve Cinsiyet Denetimi"),
    ("p", "Segment etiketleri, orijinal birimdeki 40 özellikten derinliği 4 olan (en fazla 16 yaprak, yaprak başına "
          "en az 200 müşteri) bir CART karar ağacıyla [@breiman1984] tahmin edilmiştir. Müşterilerin %30'unu "
          "içeren test kısmındaki doğruluk ve makro F1, ağacın segmentleri ne kadar sadık yeniden ürettiğini "
          "gösterir [@craven1996]. Üç modelin segmentleri arasındaki uyum ARI ve NMI [@strehl2002; @vinh2010] ile "
          "ölçülmüştür. Cinsiyet modele girmese de hane yapısı ve gelir gibi değişkenler üzerinden segmentlerle "
          "dolaylı bir ilişki kurabilir [@barocas2023]. Bu nedenle her modelde segmentlerin kadın payı, genel "
          "paydan en büyük sapma, ki-kare testi ve Cramér'in V katsayısı hesaplanmıştır."),
]}

# =============================================================================================== 5. BULGULAR
CH5 = {"num": "5", "title": "Bulgular", "blocks": [
    ("h2", "Ortak Boyut ve Autoencoder Mimarisi"),
    ("p", "Açıklanan varyansın %90'ını geçmek için 22 bileşen gerekmiştir; bu bileşenler varyansın %91,1'ini "
          "açıklar. İlk bileşenin payı %11,7, ikincisininki %9,9'dur. Varyansın bu kadar çok "
          "bileşene yayılması, veride birkaç baskın eksen bulunmadığını; gelir, yaş, kredi büyüklüğü ve kredi "
          "geçmişinin büyük ölçüde ayrı bilgiler taşıdığını gösterir. Birinci bileşene en çok önceki kredi "
          "ortalaması, önceki başvuru sayısı, önceki onay oranı (ters yönde), önceki taksit ortalaması ve son bir "
          "yıldaki büro sorgusu yüklenir; bu eksen kredi arama yoğunluğu olarak okunabilir. İkinci bileşen kredi "
          "tutarı, taksit, kredi/gelir oranı ve dış skorlarla ilişkilidir ve kredinin büyüklüğünü yansıtır."),
    ("p", "Aday mimarilerin doğrulama hataları {tab:aearch}'te verilmiştir. En düşük hatayı veren (128, 64) "
          "mimarisi seçilmiştir; ağ 40 → 128 → 64 → 22 → 64 → 128 → 40 yapısındadır ve 29.886 parametre içerir. "
          "Büyük iki mimari erken durdurma devreye girmeden 200 epok sınırına ulaşmıştır, yani daha uzun bir "
          "eğitimle hata biraz daha düşebilirdi. 100.000 müşterilik örneklemle eğitilen son model yaklaşık 4,5 "
          "dakikada doğrulama kümesinde R² = 0,978 değerine ulaşmıştır. Eğitim ve doğrulama hataları "
          "birbirine yakın seyretmiş, belirgin bir aşırı öğrenme görülmemiştir."),
    ("tab", "aearch", "Autoencoder mimari seçimi (d = 22)", T.t_ae_arch),
    ("h2", "PCA ile Autoencoder'ın Aynı Boyutta Karşılaştırılması"),
    ("p", "{tab:dimsweep}, üç yöntemin farklı boyutlardaki test hatasını gösterir. Doğrusal Autoencoder her "
          "boyutta PCA ile neredeyse aynı hatayı vermiştir (d = 22'de ikisi de 0,0244). Kuramın öngördüğü bu sonuç "
          "[@baldi1989] Autoencoder uygulamasının doğru çalıştığını da gösterir. Doğrusal olmayan Autoencoder ise "
          "her boyutta PCA'dan daha düşük hata vermiş ve aradaki fark boyutla birlikte büyümüştür: d = 2'de %25 "
          "olan fark d = 22'de %76'ya çıkmıştır. Hinton ve Salakhutdinov'un [@hinton2006] doğrusal olmayan "
          "kodlayıcının aynı boyutta daha fazla bilgi koruduğu yönündeki bulgusu bu tablo verisinde de geçerlidir. "
          "Olası neden, hiperbolik tanjant katmanlarının değişkenler arasındaki eğrisel ilişkileri ve etkileşimleri "
          "de sıkıştırabilmesidir; PCA yalnızca doğrusal bileşimleri kullanabilir."),
    ("tab", "dimsweep", "Test kümesinde yeniden oluşturma hatası (MSE) ve boyut", T.t_dimsweep),
    ("h2", "Küme Sayısının Seçimi"),
    ("p", "{fig:ksel}'de üç temsil için k = 2, …, 12 aralığındaki ölçütler görülmektedir. Kneedle algoritması üç "
          "uzayda da dirsek noktasını k = 6'da bulmuştur. Silhouette üç temsilde de k = 2'de en yüksektir. Bu "
          "durum kümeleme ölçütlerinde sık görülür, fakat iki segment iş açısından yeterli bir ayrım sağlamaz. "
          "[3, 8] aralığında Silhouette ve Davies–Bouldin sıralarının ortalaması en iyi olan değer de k = 6'dır "
          "(ortalama sıra 4,50). k = 6'da en küçük segment payı Ham ve PCA modellerinde %13,8, Autoencoder "
          "modelinde %8,8'dir."),
    ("fig", "outputs/06_k_secimi.png", "ksel", "Küme sayısının seçimi: dirsek, Silhouette ve Davies–Bouldin"),
    ("h2", "İç Geçerlilik"),
    ("p", "{tab:internal}'de ortak uzayda ve her modelin kendi uzayında hesaplanan iç geçerlilik ölçütleri yer "
          "almaktadır. Ortak uzayda Ham ve PCA modelleri Silhouette (0,067), Davies–Bouldin (2,85) ve "
          "Calinski–Harabasz değerlerinde neredeyse aynıdır; Autoencoder modeli ise daha zayıftır (Silhouette "
          "0,046; Davies–Bouldin 3,68). Ölçütler modellerin kendi uzaylarında hesaplandığında sıralama tersine "
          "döner ve Autoencoder en iyi değerleri alır (Silhouette 0,136; Davies–Bouldin 2,14). Kendi uzayda "
          "hesaplanan ölçütler bu yüzden temsilleri karşılaştırmak için yanıltıcıdır. Autoencoder'ın gizli "
          "uzayında kümelerin sıkışık görünmesi, müşterilerin özellik uzayında daha iyi ayrıldığı anlamına gelmez."),
    ("tab", "internal", "İç geçerlilik ölçütleri: ortak uzay ve her modelin kendi uzayı", T.t_internal),
    ("p", "Silhouette değerlerinin genel olarak düşük olması (yaklaşık 0,07), müşterilerin keskin sınırlarla "
          "ayrılmış doğal gruplar oluşturmadığını gösterir. Bu veride segmentasyonu, birbirinden kopuk grupları "
          "bulmaktan çok sürekli bir müşteri uzayını yorumlanabilir bölgelere ayırmak olarak görmek daha doğrudur."),
    ("h2", "Risk Ayrıştırma"),
    ("p", "{fig:segdef}'de üç modelin segment temerrüt oranları görülmektedir. Ham modelde en güvenli segmentin "
          "(S5) temerrüt oranı %4,5, en riskli segmentinki (S4) %10,1'dir; aradaki oran 2,3 kattır. Wilson güven "
          "aralıkları dar olduğundan bu farklar örneklem gürültüsüyle açıklanamaz."),
    ("fig", "outputs/07_segment_temerrut.png", "segdef", "Segment temerrüt oranları ve %95 Wilson güven aralıkları"),
    ("p", "Çapraz uyumlu segment skoruyla hesaplanan AUC değerleri {tab:risk}'te verilmiştir. Üç model pratikte "
          "aynı sonucu vermiştir: Ham 0,572, PCA 0,573, Autoencoder 0,571. Eşli bootstrap'e göre PCA ile Ham "
          "arasındaki 0,0012'lik fark sıfırdan ayrılmaktadır (%95 GA [0,0002; 0,0022]), ancak bu büyüklükte bir "
          "farkın pratikte bir karşılığı yoktur. Autoencoder'ı içeren farklarda ise güven aralıkları sıfırı "
          "içermektedir (Ham − AE: [−0,0029; 0,0041]; PCA − AE: [−0,0016; 0,0053])."),
    ("tab", "risk", "Risk ayrıştırma ölçütleri (çapraz uyumlu; 500 bootstrap)", T.t_risk,
     {"size": 9, "header_size": 9,
      "note": "† Aynı 40 özellikle gözetimli lojistik regresyon (5 katlı çapraz doğrulama), yalnızca referans. "
              "‡ (AUC − 0,5) / (AUC_LR − 0,5)."}),
    ("p", "Gözetimli lojistik regresyonun AUC değeri 0,743'tür ve segmentasyon bu modelin ayırt etme gücünün "
          "(AUC − 0,5) yaklaşık %30'unu yakalamaktadır. Etiketi hiç görmeyen bir yöntem için bu oran azımsanacak "
          "gibi değildir, ancak segmentler bir skor kartının yerini tutmaz. Toplam AUC aynı olsa da Autoencoder "
          "modeli en riskli grubu daha keskin ayırmıştır: en riskli segmentinin temerrüt oranı %11,1, kaldıraç değeri "
          "1,37'dir (diğer modellerde yaklaşık 1,25). Segment ile temerrüt arasındaki ki-kare testleri büyük "
          "örneklem nedeniyle anlamlıdır, fakat Cramér'in V değerleri (0,072–0,077) ilişkinin zayıf olduğunu "
          "gösterir."),
    ("h2", "Kararlılık ve Modeller Arası Uyum"),
    ("p", "{tab:stab}'ye göre Ham ve PCA modelleri çok kararlıdır. İki ayrık veri yarısında sıfırdan kurulan "
          "modeller, görülmemiş 61.502 müşteriyi neredeyse aynı biçimde gruplamıştır (ortalama ARI 0,964 ve "
          "0,962; en düşük 0,950 ve 0,943). Autoencoder modelinde ise ortalama ARI 0,501'dir ve tekrardan tekrara "
          "0,193 ile 0,767 arasında değişmiştir. Yarı modellerin tam veriyle kurulan modelle uyumu da aynı resmi "
          "verir (Ham 0,979, PCA 0,978, Autoencoder 0,409). Benzer verilerle eğitilen iki Autoencoder, aynı "
          "müşterileri oldukça farklı segmentlere ayırabilmektedir."),
    ("tab", "stab", "Kararlılık: değerlendirme kümesinde ARI (10 tekrar)", T.t_stab),
    ("p", "Modeller birbiriyle karşılaştırıldığında da benzer bir ayrışma görülür. Ham ve PCA modelleri neredeyse "
          "aynı bölümlemeyi bulmuştur (ARI 0,960; NMI 0,941). Autoencoder segmentleri ise diğer iki modelden belirgin şekilde farklıdır (Ham ile "
          "ARI 0,310, NMI 0,375; PCA ile ARI 0,302, NMI 0,363)."),
    ("h2", "Açıklanabilirlik"),
    ("p", "Derinliği 4 olan bir karar ağacı Autoencoder segmentlerini %86,5 doğrulukla (makro F1 0,812) yeniden "
          "üretebilmiştir; Ham ve PCA segmentlerinde bu oran %69,6 ve %68,9'dur. Autoencoder'ın diğer modellerden "
          "açıkça iyi olduğu tek ölçüt budur. Bunun bir nedeni, Autoencoder segmentlerinin kaydın olup olmaması "
          "gibi keskin eşiklere daha çok dayanması olabilir; örneğin Autoencoder'ın S4 segmenti kredi bürosu kaydı "
          "olmayan müşterilerin tamamından oluşur. Ham ve PCA segmentleri ise çok sayıda sürekli değişkenin "
          "bileşimine dayandığı için kurallara daha zor sığar; bu açıklama henüz sınanmamış bir varsayımdır."),
    ("p", "Ham model için kurulan ağaçta ilk bölme kredi bürosundaki toplam "
          "kredi tutarına göre yapılır ve kredi geçmişi olmayan müşterileri (S4) ayırır. Sonraki bölmelerde hane "
          "büyüklüğü (S6), aktif kredi sayısı ve ortalama kredi yaşı (S5), kredi tutarı (S3) ve önceki onay oranı "
          "(S1/S2) kullanılır. %69,6'lık sadakat, bu kuralların segmentlerin kaba bir özeti olduğunu gösterir."),
    ("h2", "Genel Karşılaştırma"),
    ("p", "Bütün ölçütler {tab:overall}'de bir arada verilmiştir. Silhouette, Davies–Bouldin, AUC, ARI ve ağaç "
          "sadakatindeki sıraların ortalamasına göre Ham K-Means 1,4 ile birinci, PCA + K-Means 2,0 ile ikinci, Autoencoder + K-Means 2,6 ile üçüncüdür. Ham ve "
          "PCA modelleri neredeyse aynı segmentleri verdiği için ikisi de ana model olarak kullanılabilir; PCA "
          "modeli bunu daha az boyutla ve daha kısa sürede yapar. Segment profilleri aşağıda Ham model için "
          "verilmiştir."),
    ("tab", "overall", "Üç modelin genel karşılaştırması (k = 6; PCA ve AE için d = 22)", T.t_overall,
     {"size": 9.5, "header_size": 9.5, "note": "↑ büyük değer iyi, ↓ küçük değer iyi. Süreler donanıma bağlıdır ve çalıştırmadan çalıştırmaya biraz "
              "değişir."}),
    ("h2", "Segment Profilleri"),
    ("p", "{fig:heatraw}'de Ham K-Means segmentlerinin profilleri, {tab:segraw}'de temel göstergeleri verilmiştir. "
          "Isı haritasındaki renkler segment ortalamasının genel ortalamadan standart sapma cinsinden farkını, "
          "hücrelerdeki sayılar ise orijinal birimdeki medyanları gösterir."),
    ("tab", "segraw", "Ham K-Means segmentlerinin temel göstergeleri (medyanlar; tutarlar bin birim)",
     lambda: T.t_segments("raw"), {"size": 9, "header_size": 8.5}),
    ("p", "En büyük segment olan S1 (%20,4; temerrüt %9,7), çok sayıda önceki başvurusu (medyan 7) ve düşük onay "
          "oranı (0,50) olan müşterilerden oluşur. Bu müşterilerin kredi bürosunda çok sayıda kredisi ve yüksek "
          "aktif borcu vardır, son bir yılda da sık büro sorgusu yapılmıştır; gelirleri görece yüksektir. S2 "
          "(%19,0; %6,2) büyük (medyan 810 bin), uzun vadeli ve gelire oranla yüksek (kredi/gelir 5,1) kredilerle "
          "öne çıkar; bu müşterilerin önceki başvuruları azdır (medyan 2) ve tamamı onaylanmıştır. S3 (%16,9; "
          "%8,4) küçük kredili (225 bin), düşük taksitli ve düşük gelirli müşterilerdir; döner kredi kullanımı bu "
          "segmentte daha yaygındır."),
    ("fig", "outputs/12_profil_isi_haritasi_raw.png", "heatraw", "Ham K-Means segment profilleri"),
    ("p", "S4 (%14,8; %10,1) en riskli segmenttir ve müşterilerinin %95'inin kredi bürosunda kaydı yoktur. En "
          "güvenli segment S5'tir (%15,1; %4,5): aktif kredisi olmayan, son kredisini yaklaşık 2,9 yıl önce almış, "
          "dış skoru (0,63) ve yaşı (49) en yüksek, emekli payı en fazla (%27,5) olan müşterileri içerir. S6 "
          "(%13,8; %9,7) en genç (35,5 yaş) ve en kalabalık hanelerden (medyan iki çocuk, dört kişi) oluşur; kişi "
          "başı gelir en düşük (39 bin), evlilerin payı %86'dır."),
    ("p", "Pasif değişkenler segmentler arasında az farklılaşır ({tab:segrawshares}). Her segmentte çalışan, "
          "ortaöğretim mezunu, nakit kredi kullanan, evli ve ev sahibi müşteriler çoğunluktadır. Segmentleri "
          "ayıran, demografik özelliklerden çok finansal davranış ve kredi geçmişidir. Segmentlerin ilk iki temel "
          "bileşen düzlemindeki görünümü Ek B'de ({fig:segmap}) verilmiştir."),
    ("tab", "segrawshares", "Ham K-Means segmentlerinde pasif değişkenlerin dağılımı",
     lambda: T.t_segment_shares("raw")),
    ("p", "Profillerden yola çıkarak önerilen segment adları ve iş önerileri {tab:segnames}'de yer almaktadır. Bu "
          "öneriler yalnızca veride görülen profillere dayanır ve kurum politikalarına göre uyarlanmalıdır."),
    ("tab", "segnames", "Ham K-Means segmentleri için önerilen adlar ve iş önerileri", (
        ["Seg.", "Önerilen ad", "Risk", "Olası iş önerisi"],
        [["S1", "Yoğun kredi arayanlar", "Yüksek (%9,7)",
          "Yeni taleplerde toplam borç yükü ve son dönem sorgu sayısına dayalı limit kontrolü; borç birleştirme ve "
          "yapılandırma ürünleri."],
         ["S2", "Büyük ve uzun vadeli kredi kullananlar", "Düşük (%6,2)",
          "Çapraz satış (sigorta, kart); yüksek kredi/gelir oranı nedeniyle taksit yükünün erken uyarı ile "
          "izlenmesi."],
         ["S3", "Küçük kredili, düşük gelirliler", "Orta (%8,4)",
          "Düşük tutarlı, kısa vadeli ürünler; döner kredi limitlerinin dikkatli yönetimi."],
         ["S4", "Kredi geçmişi görünmeyenler", "En yüksek (%10,1)",
          "Alternatif verilerle (gelir doğrulama, fatura ödemeleri) değerlendirme; düşük başlangıç limiti ve "
          "kademeli artış; ilk ödemelerin yakından izlenmesi."],
         ["S5", "Borcunu kapatmış olgun müşteriler", "En düşük (%4,5)",
          "Ön onaylı teklifler, daha uygun fiyatlama ve sadakat programları."],
         ["S6", "Genç ve kalabalık aileler", "Yüksek (%9,7)",
          "Taksit/gelir sınırlarının hane büyüklüğüne göre ayarlanması; esnek ödeme planları."]],
        [1.0, 3.6, 2.3, 8.1], "llll"), {"size": 9.5}),
    ("p", "Autoencoder modeli farklı bir bölümleme vermiştir ({tab:segae}; ısı haritası Ek B'de, {fig:heatae}). Bu "
          "modelin S4 segmenti kredi bürosu kaydı olmayan müşterilerin tamamını içerir ve Ham modelin S4'ü ile "
          "büyük ölçüde örtüşür. En riskli segmenti S1 (%16,2; temerrüt %11,1), çok sayıda başvuru ve yüksek ret "
          "oranıyla (medyan 0,33) tanımlanır. Ham modelde ayrı görünmeyen küçük bir grup da bu modelde ayrışmıştır: "
          "S3 (%8,8; %4,4), nüfus yoğunluğu ve bölge puanı yüksek bölgelerde yaşayan, geliri yüksek (medyan 225 "
          "bin) ve ticari çalışan payı belirgin biçimde fazla olan müşterilerden oluşur. Autoencoder bu tür alt "
          "grupları yakalayabilmektedir, fakat kararlılık sonuçlarına bakıldığında bu grupların her eğitimde "
          "yeniden bulunacağı söylenemez."),
    ("tab", "segae", "Autoencoder + K-Means segmentlerinin temel göstergeleri (medyanlar; tutarlar bin birim)",
     lambda: T.t_segments("ae"), {"size": 9, "header_size": 8.5}),
    ("h2", "Cinsiyet Denetimi"),
    ("p", "Genel kadın payı %65,8'dir. Ham modelde segmentlerin kadın payı %62,4 ile %68,1 arasında değişmekte ve "
          "genelden en büyük sapma 3,5 puan olmaktadır ({tab:gender}). Ki-kare testleri 307 bin gibi büyük bir "
          "örneklemde kolayca anlamlı çıkar; etki büyüklüğü ise çok küçüktür (Cramér'in V üç modelde de 0,07'nin "
          "altında). Cinsiyet modelde olmadığı hâlde görülen bu zayıf ilişki, hane yapısı ve gelir gibi "
          "cinsiyetle bağlantılı değişkenlerden kaynaklanıyor olabilir. Autoencoder modelinde sapma biraz daha "
          "büyüktür (4,7 puan; V = 0,064)."),
    ("tab", "gender", "Cinsiyet denetimi", T.t_gender),
]}

# =============================================================================================== 6. TARTIŞMA
CH6 = {"num": "6", "title": "Tartışma", "blocks": [
    ("h2", "Yeniden Oluşturma Başarısı ve Segment Kalitesi"),
    ("p", "Projenin ana bulgusu, veriyi daha iyi yeniden oluşturan temsilin kendiliğinden daha iyi segmentler "
          "vermemesidir: Autoencoder'ın hatası aynı boyutta PCA'nınkinden %76 düşük olduğu hâlde segmentleri "
          "daha az ayrışmış, çok daha kararsızdır ve riski daha iyi ayırmamaktadır. Autoencoder yeniden oluşturma için eğitilir ve bu kayıp, gizli uzaydaki uzaklıkların "
          "müşteri benzerliğini doğru yansıtmasını gerektirmez. Barkhordar ve diğerleri [@barkhordar2021] de "
          "yeniden oluşturma hatasıyla kümeleme kalitesinin birlikte hareket etmediğini gözlemlemiştir."),
    ("p", "Kararsızlığın kaynağı da eğitim sürecindedir. PCA'nın çözümü işaret farkı dışında tektir ve veri biraz "
          "değiştiğinde aynı eksenler bulunur. Autoencoder ise dışbükey olmayan bir kaybı rastgele başlangıçtan "
          "optimize eder ve her eğitimde farklı ama yeniden oluşturma açısından eşit derecede iyi bir gizli uzay "
          "bulabilir. Gizli uzay döndürmeler ve yeniden parametrelemeler karşısında belirsiz olduğundan, bu "
          "uzayın geometrisine bağlı olan K-Means segmentleri de değişir. Birden çok Autoencoder'ın topluluğu, daha uzun eğitim ya da DEC ve "
          "IDEC gibi kümeleme odaklı ince ayar [@xie2016; @guo2017] bu sorunu azaltabilir."),
    ("h2", "PCA'nın Rolü"),
    ("p", "PCA + K-Means ile Ham K-Means'in neredeyse aynı segmentleri bulması (ARI 0,960) beklenen bir sonuçtur. "
          "22 bileşen varyansın %91'ini koruduğu için uzaklıklar az değişir; Ding ve He'nin [@ding2004] gösterdiği "
          "gibi K-Means'in sürekli çözümü de zaten baskın bileşenlerle ilişkilidir. Bu veride PCA segmentleri "
          "değiştirmeden boyutu 40'tan 22'ye indirmiş ve süreyi biraz kısaltmış, ancak yeni bir yapı ortaya "
          "çıkarmamıştır."),
    ("h2", "Ölçüm Uzayının ve Protokolün Etkisi"),
    ("p", "Autoencoder kendi gizli uzayında en iyi Silhouette değerini (0,136), ortak uzayda ise en kötüsünü "
          "(0,046) almıştır. Alqaysi ve diğerleri [@alqaysi2026] ile Smutek ve diğerleri [@smutek2024] de derin "
          "temsillerle daha yüksek küme ölçütleri bildirmiştir; bu tür sonuçlar yorumlanırken ölçütün hangi "
          "uzayda hesaplandığına ve kararlılığa da bakmak gerekir. Ham K-Means'in ortak uzayda doğal bir avantajı "
          "olsa da PCA modelinin aynı değerleri alması ve Autoencoder'ın uzaydan bağımsız kararlılıkta da geride "
          "kalması, farkın yalnızca bu avantajdan kaynaklanmadığını gösterir."),
    ("p", "Çapraz uyum kullanılmadan hesaplanan AUC değerleri biraz daha yüksektir (Ham 0,574; PCA 0,575; "
          "Autoencoder 0,573). Fark bu veride küçüktür, ancak segmentler küçüldükçe büyüyeceği için adil bir "
          "karşılaştırmada çapraz uyum gereklidir [@micci2001]."),
    ("h2", "İş Açısından Değerlendirme"),
    ("p", "En riskli segmentin kredi geçmişi görünmeyen müşterilerden oluşması, bu grup "
          "için alternatif verilere dayanan ayrı bir değerlendirme sürecini gündeme getirir. Segmentler bir skor kartının yerini tutmaz, ama segment "
          "bazında ayrı skor kartları kurmak ve politika ile iletişimi farklılaştırmak için kullanılabilir "
          "[@siddiqi2006]. Segmentleri düzenli yeniden hesaplayan bir kurum için kararlılık belirleyici olduğundan "
          "Ham veya PCA tabanlı segmentasyon Autoencoder'a göre daha uygundur."),
    ("h2", "Sınırlılıklar"),
    ("p", "Autoencoder genel amaçlı bir kütüphaneyle "
          "(scikit-learn MLP) kurulmuş ve en fazla 100.000 satır ve 200 epokla eğitilmiştir; büyük mimariler bu "
          "sınıra ulaşmış, dropout veya toplu normalleştirme kullanılmamıştır. Silhouette değerlerinin düşük "
          "olması veride keskin doğal kümeler olmadığını gösterir ve K-Means'in küresel küme varsayımı bu veriye "
          "tam uymayabilir. Sekiz tablonun yalnızca üçü kullanılmış, ödeme davranışını içeren tablolar kapsam "
          "dışında kalmıştır. k = 6 kısmen iş tercihine (3–8 aralığı), MFA blok ağırlığı "
          "da bir tasarım kararına dayanır; ikisi için de duyarlılık analizi henüz yapılmamıştır. Kararlılık protokolünde ön "
          "işleme sabit tutulmuştur ve sonuçlar tek bir kuruluşun portföyüne aittir."),
]}

# =============================================================================================== 7. SONUÇ
CH7 = {"num": "7", "title": "Sonuç", "blocks": [
    ("p", "Bu projede 307.511 kredi müşterisi temerrüt etiketi kullanılmadan segmentlere ayrılmış ve üç model "
          "aynı küme sayısı (k = 6) ve aynı boyutla (d = 22) karşılaştırılmıştır."),
    ("p", "Giriş'teki ilk soruya bakıldığında, PCA segmentleri neredeyse hiç değiştirmemiş (Ham ile ARI 0,960); "
          "Autoencoder ise farklı ama ortak uzayda daha zayıf bir segmentasyon üretmiştir. İkinci sorunun yanıtı "
          "olumsuzdur: Autoencoder aynı boyutta PCA'dan %76 daha düşük hata vermesine rağmen kararlılığı (ARI "
          "0,50) Ham ve PCA modellerinin (0,96) çok gerisinde kalmış, risk AUC'si de artmamıştır. Segmentler "
          "riski orta düzeyde ayırmakta (AUC yaklaşık 0,57; en riskli ile en güvenli segment arasında 2,3 kat) ve "
          "gözetimli modelin ayırt etme gücünün yaklaşık %30'unu yakalamaktadır. Ham segmentler derinliği 4 olan "
          "bir ağaçla yaklaşık %70 sadakatle anlatılabilmekte ve cinsiyetle ilişkileri ihmal edilebilir düzeyde "
          "kalmaktadır (Cramér'in V < 0,07)."),
    ("p", "Bu sonuçlara göre önerilen model altı segmentli Ham K-Means'tir; aynı segmentleri daha az boyutla veren "
          "PCA + K-Means de eşdeğer bir seçenektir. Yöntem açısından, temsil öğrenme yöntemlerini segmentasyon için değerlendirirken "
          "yeniden oluşturma hatasına ve kendi uzayda hesaplanan küme ölçütlerine bakmak yeterli olmamıştır. "
          "Ortak bir uzay, dış bir doğrulama ölçütü ve tanımlı bir kararlılık protokolü birlikte kullanılmalıdır."),
    ("h2", "Gelecek Çalışmalar"),
    ("p", "Çalışmanın doğal devamı, MFA blok ağırlığı olmadan ve k = 5 ile k = 7 için yapılacak duyarlılık "
          "analizleridir. Autoencoder kararsızlığının birden çok modelin topluluğuyla ya da DEC ve IDEC gibi "
          "kümeleme odaklı derin modellerle azaltılıp azaltılamayacağı aynı protokolle sınanabilir. %80 gibi daha "
          "düşük PCA boyutlarında segmentlerin nasıl değiştiği, taksit, POS ve kredi kartı tablolarındaki ödeme "
          "davranışının eklenmesi ve segment bazında kurulan skor kartlarının tek bir skor kartıyla "
          "karşılaştırılması da incelenmeye değer konulardır."),
]}

CHAPTERS = [CH1, CH2, CH3, CH4, CH5, CH6, CH7]

# =============================================================================================== EKLER
EK_A = {"num": "A", "title": "Aktif Özelliklerin Listesi", "blocks": [
    ("p", "Kümelemeye giren 40 aktif özellik, ait oldukları blok ve tanımlarıyla aşağıda verilmiştir. Son sütun "
          "ön işlemede logaritmik dönüşüm uygulanan özellikleri gösterir."),
    ("tab", "features", "Aktif özellikler", T.t_features, {"size": 8.5, "header_size": 9}),
]}

EK_B = {"num": "B", "title": "Ek Şekiller", "blocks": [
    ("fig", "outputs/12_profil_isi_haritasi_ae.png", "heatae", "Autoencoder + K-Means segment profilleri"),
    ("fig", "outputs/13_segment_haritasi_pca2d.png", "segmap", "Ham K-Means segmentleri ilk iki temel bileşen "
            "düzleminde", 14.0),
]}

EK_C = {"num": "C", "title": "Yazılım ve Tekrar Üretilebilirlik", "blocks": [
    ("p", "Analizler Python 3.14, scikit-learn 1.8 [@pedregosa2011], pandas 3.0 ve NumPy 2.4 ile 8 GB belleğe "
          "sahip bir dizüstü bilgisayarda yapılmış; tam çalıştırma yaklaşık 2,5 saat sürmüştür. Bütün kod, analizi "
          "yeniden üreten tek bir Jupyter not defterindedir (home_credit_segmentation.ipynb) ve yöntem tanımları "
          "sekiz birim testle sınanmıştır. Kullanılan ayarlar {tab:config}'da verilmiştir."),
    ("tab", "config", "Analizde kullanılan ayarlar", T.t_config, {"size": 9, "header_size": 9}),
]}

APPENDICES = [EK_A, EK_B, EK_C]
