"""Kapak, önsöz, kısaltmalar, özet ve abstract.

==sarı== ile işaretli yerler doldurulması/kontrol edilmesi gereken bilgilerdir (Word'de sarı vurgulu görünür).
"""

COVER = {
    "title_tr": "KREDİ MÜŞTERİLERİNİN DENETİMSİZ SEGMENTASYONU: K‑MEANS, PCA VE AUTOENCODER KARŞILAŞTIRMASI",
    "title_en": "(UNSUPERVISED SEGMENTATION OF CREDIT CUSTOMERS: A COMPARISON OF K‑MEANS, PCA AND AUTOENCODER)",
    "title_size": 13,
    "author": "==Merve GÜLMEMİŞ==",
    "anabilim": "==[ANABİLİM DALI]==",
    "program": "VERİ BİLİMİ",
    "advisor": "==[Unvan] Serap [SOYADI]==",
    "date": "==[TESLİM AYI] [YIL]==",
}

ONSOZ = {
    "paragraphs": [
        "Bu dönem projesinde, bir tüketici finansmanı portföyündeki müşterilerin temerrüt etiketi kullanılmadan "
        "kararlı ve yorumlanabilir gruplara ayrılıp ayrılamayacağını ve PCA ile Autoencoder'ın bu işe ne "
        "kattığını inceledim.",
        "Boyut indirgemesiz taban modelin eklenmesi, iki yöntemin aynı boyutta karşılaştırılması ve "
        "değerlendirme ölçütlerinin netleştirilmesi yönündeki önerileriyle çalışmaya yön veren danışmanım "
        "==[Unvan] Serap [SOYADI]=='na teşekkür ederim.",
        "==[Varsa ailenize, arkadaşlarınıza veya katkı veren diğer kişilere teşekkür cümlesi.]==",
    ],
    "date": "==[Ay Yıl]==",
    "name": "==Merve GÜLMEMİŞ==",
}

KISALTMALAR = [
    ("AE", "Otokodlayıcı (Autoencoder)"),
    ("ARI", "Düzeltilmiş Rand indeksi (Adjusted Rand Index)"),
    ("AUC", "ROC eğrisi altındaki alan (Area Under the Curve)"),
    ("CART", "Sınıflandırma ve regresyon ağaçları (Classification and Regression Trees)"),
    ("CH", "Calinski–Harabasz indeksi"),
    ("DB", "Davies–Bouldin indeksi"),
    ("DCN", "Derin kümeleme ağı (Deep Clustering Network)"),
    ("DEC", "Derin gömülü kümeleme (Deep Embedded Clustering)"),
    ("GA", "Güven aralığı"),
    ("IDEC", "Geliştirilmiş derin gömülü kümeleme (Improved Deep Embedded Clustering)"),
    ("LR", "Lojistik regresyon"),
    ("MFA", "Çoklu faktör analizi (Multiple Factor Analysis)"),
    ("MLP", "Çok katmanlı algılayıcı (Multilayer Perceptron)"),
    ("MSE", "Ortalama kare hata (Mean Squared Error)"),
    ("NMI", "Normalleştirilmiş karşılıklı bilgi (Normalized Mutual Information)"),
    ("PCA", "Temel bileşenler analizi (Principal Component Analysis)"),
    ("ROC", "Alıcı işletim karakteristiği (Receiver Operating Characteristic)"),
    ("S1–S6", "Segment 1–6"),
]

OZET = {
    "paragraphs": [
        "Bu çalışmada Home Credit Default Risk veri setindeki 307.511 tüketici kredisi başvurusu, temerrüt etiketi "
        "kullanılmadan segmentlere ayrılmıştır. Başvuru, kredi bürosu ve önceki başvuru tablolarından müşteri "
        "düzeyinde 45 aday özellik türetilmiş, etiket kullanmayan bir seçim sürecinin ardından 40 sayısal özellik "
        "kümelemeye alınmıştır. Tabloların uzaklığa eşit katkı vermesi için çoklu faktör analizi blok ağırlığı "
        "uygulanmıştır.",
        "Üç model aynı küme sayısıyla (k = 6) karşılaştırılmıştır: boyut indirgemesiz K-Means, PCA + K-Means ve "
        "Autoencoder + K-Means. PCA ve Autoencoder aynı boyutta (d = 22) kurulmuştur. Modeller ortak uzayda iç "
        "geçerlilik, çapraz uyumlu segment temelli risk AUC'si, iki ayrık veri yarısı ve ortak bir değerlendirme "
        "kümesiyle ölçülen ARI kararlılığı, karar ağacı sadakati ve cinsiyet denetimiyle değerlendirilmiştir.",
        "Autoencoder veriyi PCA'ya göre çok daha iyi sıkıştırmış, test kümesindeki yeniden oluşturma hatası "
        "%76 daha düşük çıkmıştır. Buna karşın Autoencoder segmentleri ortak uzayda daha az ayrışmış ve belirgin "
        "biçimde daha kararsız bulunmuştur (ARI 0,50; Ham ve PCA için 0,96). Üç modelin risk AUC değerleri "
        "pratikte aynıdır (yaklaşık 0,57). Segmentler en güvenli ve en riskli grup arasında temerrüt oranını "
        "yaklaşık 2,3 kat ayırmakta ve demografiden çok finansal davranışı ve kredi geçmişini yansıtmaktadır. "
        "Sonuçlar, daha iyi bir yeniden oluşturma temsilinin kendiliğinden daha iyi bir segmentasyon "
        "sağlamadığını göstermektedir.",
    ],
    "keywords": "müşteri segmentasyonu, K-Means, temel bileşenler analizi, autoencoder, kümeleme kararlılığı, "
                "kredi riski",
}

ABSTRACT = {
    "blocks": [
        ("h", "Introduction and aim"),
        ("p", "Consumer finance institutions serve large and heterogeneous customer populations. Grouping customers "
              "into a small number of segments that are internally similar and clearly different from each other "
              "helps lenders design products, set credit policies, organize collection strategies and communicate "
              "with customers in a targeted way. In credit portfolios segmentation is usually carried out with "
              "simple business rules such as income bands or product types. Data-driven segmentation can find groups "
              "that such rules miss, but its outcome depends heavily on the representation used for clustering. "
              "Customer data are high dimensional and come from several related tables, and it is not obvious "
              "whether a linear or nonlinear dimensionality reduction step improves the segments or merely changes "
              "them. Since unsupervised segments have no ground truth, the comparison also has to rely on criteria "
              "that are defined in advance and can be reproduced."),
        ("p", "This term project addresses these questions on the Home Credit Default Risk data set. Its aim is to "
              "divide customers into groups without using the default label and to interpret the profile and risk "
              "level of each group. The central comparison is between three models that use the same number of "
              "clusters: K-Means on the preprocessed features without any dimensionality reduction (the baseline), "
              "K-Means on principal components (PCA + K-Means), and K-Means on the latent code of an autoencoder "
              "(AE + K-Means). Following the recommendation of the advisor, PCA and the autoencoder are compared at "
              "exactly the same dimension, a baseline without dimensionality reduction is added, and the way risk "
              "separation (AUC) and stability (ARI) are measured for clusters is defined explicitly. The study asks "
              "whether a representation that reconstructs the data better also yields better customer segments."),
        ("h", "Data and features"),
        ("p", "Three tables of the data set are used and linked by the customer identifier: the application table "
              "with 307,511 loan applications, the credit bureau table with 1,716,428 credits that the applicants "
              "hold at other institutions, and the previous application table with 1,670,214 earlier applications "
              "to Home Credit. The default rate in the application table is 8.07 percent. The default label is never "
              "used for clustering, feature selection, choosing the dimension, choosing the network architecture or "
              "choosing the number of clusters; it is used only to validate the finished segments. Gender is not a "
              "feature either; it is used only to audit the gender composition of the segments."),
        ("p", "After cleaning, for example recoding the employment duration anomaly that marks pensioners (18.0 "
              "percent of applicants), 45 numeric candidate features were engineered. They include ratios such as "
              "credit to income, annuity to income, loan term and income per household member; age, employment "
              "duration and household structure; regional indicators and external credit scores; and customer-level "
              "aggregates of the bureau and previous application tables, for example the number of active credits, "
              "total active debt, share of credit cards, the approval and refusal rates of earlier applications and "
              "the time since the last credit. Categorical variables such as education, income type and housing "
              "were kept as passive variables that describe the segments but do not shape them. Features were "
              "selected without the label: candidates with more than 50 percent missing values or with a single "
              "value covering more than 95 percent of customers were removed, and among pairs with an absolute "
              "Spearman correlation above 0.90 the lower-priority feature was dropped. Forty active features "
              "remained."),
        ("p", "Preprocessing consisted of median imputation, a log transformation of strongly skewed non-negative "
              "features, standardization and clipping at plus or minus five standard deviations. Because about half "
              "of the features come from the two history tables and are strongly correlated within each table, an "
              "unweighted analysis let the credit history dominate the distances. Block weighting from multiple "
              "factor analysis was therefore applied: the features of each table are divided by the square root of "
              "the largest eigenvalue of that table, so that each table contributes equally to the distance between "
              "customers."),
        ("h", "Methods"),
        ("p", "The common dimension was chosen as the smallest number of principal components that explain at least "
              "90 percent of the variance, which gave d = 22 components and 91.1 percent explained variance. The "
              "autoencoder was built with the same bottleneck dimension. Its symmetric architecture was selected "
              "only by validation reconstruction error among three candidates, and the chosen network maps 40 inputs "
              "through layers of 128 and 64 units to a 22-dimensional code and back, with hyperbolic tangent "
              "activations, the Adam optimizer and early stopping. A linear autoencoder was trained as a control; "
              "theory states that its optimum is the principal subspace, so matching the PCA error verifies the "
              "implementation. To repeat the classic comparison of PCA and autoencoders on tabular credit data, "
              "test reconstruction errors were also computed for dimensions between 2 and 22."),
        ("p", "The number of clusters was chosen jointly for the three representations by sweeping k from 2 to 12 "
              "and examining the elbow of the within-cluster sum of squares (detected automatically), the "
              "silhouette coefficient and the Davies–Bouldin index. The search was restricted to between three and "
              "eight segments, which is a manageable number for business use, and every segment had to contain at "
              "least two percent of customers. The elbow method selected k = 6 independently in all three spaces, "
              "and the same value had the best average rank of the internal criteria in the allowed range. Segment "
              "numbers of the three models were aligned to each other with the Hungarian algorithm so that a "
              "segment number refers to the most overlapping group in every model."),
        ("p", "The models were evaluated with criteria that put them on equal footing. Internal validity was "
              "measured in the common preprocessed space, because silhouette values computed in each model's own "
              "space are not comparable. Risk separation was measured with a segment-based AUC: each customer "
              "receives the default rate of his or her segment as a score, and the AUC equals the probability that "
              "a randomly chosen defaulter belongs to a riskier segment than a randomly chosen non-defaulter, with "
              "ties counted as one half. To avoid leakage, segment rates were computed with five-fold cross-fitting, "
              "so that a customer's score never uses that customer's own label. Confidence intervals and pairwise "
              "differences were obtained with 500 paired bootstrap samples, and a supervised logistic regression on "
              "the same features served as a reference ceiling. Stability was measured with the adjusted Rand index: "
              "20 percent of customers were held out as a fixed evaluation set, the remaining customers were split "
              "ten times into two disjoint halves, the whole pipeline (representation and K-Means) was refitted on "
              "each half, and the agreement of the two resulting labelings on the unseen evaluation set was "
              "recorded. Additional criteria were the test reconstruction error, the fidelity of a depth-four "
              "decision tree that explains the segments with original features, the agreement between the models "
              "and a gender audit based on the chi-square test and Cramér's V."),
        ("h", "Results"),
        ("p", "The nonlinear autoencoder reconstructed the data better than PCA at every dimension, and the "
              "advantage grew with the dimension, from 25 percent lower error at two dimensions to 76 percent lower "
              "error at 22 dimensions. The linear autoencoder matched PCA at every dimension, which confirms both "
              "the implementation and the theoretical result, and the main claim that nonlinear encoders preserve "
              "more information at the same dimension was reproduced on this data set."),
        ("p", "Better reconstruction, however, did not produce better segments. In the common space the baseline "
              "and PCA segmentations had the same silhouette (0.067) and Davies–Bouldin index (2.85), while the "
              "autoencoder segmentation was clearly weaker (0.046 and 3.68). In its own latent space, however, the "
              "autoencoder appeared best (silhouette 0.136), so criteria computed in each model's own space would "
              "have pointed to the opposite conclusion. The risk AUC was practically identical for the three models: 0.572 for the "
              "baseline, 0.573 for PCA and 0.571 for the autoencoder. The difference between PCA and the baseline "
              "was statistically detectable but negligible in size, and the differences involving the autoencoder "
              "were not significant. The segments captured about 30 percent of the discriminatory power of the "
              "supervised reference model (AUC 0.743). For a method that never sees the label this is a reasonable "
              "share, although the segments cannot replace a scorecard. The autoencoder isolated the riskiest group "
              "somewhat more sharply (lift 1.37 against about 1.25)."),
        ("p", "The models differed most in stability. The baseline and PCA models were highly stable, with "
              "mean ARI values of 0.964 and 0.962 between models trained on disjoint halves, whereas the autoencoder "
              "model reached only 0.501 on average and varied between 0.19 and 0.77 across repetitions. Two "
              "autoencoders trained on similar data can therefore divide the same customers quite differently. The "
              "baseline and PCA segmentations were almost identical to each other (ARI 0.96), because 22 components "
              "retain 91 percent of the variance and K-Means distances are hardly changed, while the autoencoder "
              "produced a different partition (ARI about 0.30 with the other two). The autoencoder segments were, "
              "on the other hand, easier to describe with simple rules: a depth-four decision tree reproduced them "
              "with 86.5 percent accuracy against about 69 percent for the other models."),
        ("p", "The six baseline segments separate default risk by a factor of 2.3, from 4.5 percent in the safest "
              "segment to 10.1 percent in the riskiest. The riskiest group consists of customers without any credit "
              "bureau record, the safest of older customers who have closed their earlier credits and have the "
              "highest external scores. Other segments describe intensive credit seekers with many applications and "
              "low approval rates, customers with large and long loans and a clean history, customers with small "
              "loans and low income, and young, large families with low income per person. The passive categorical "
              "variables differ little between segments, so the segmentation reflects financial behavior and credit "
              "history rather than demographics. The share of women ranged from 62 to 69 percent across segments; "
              "the chi-square tests were significant because of the very large sample, but Cramér's V stayed below "
              "0.07 for all models, which indicates a negligible association."),
        ("h", "Discussion and conclusion"),
        ("p", "The study shows that, on this credit data set, a representation that compresses the data better does "
              "not automatically give better customer segments. The autoencoder is trained to reconstruct its input, "
              "not to make clusters compact or reproducible. Its non-convex training from a random start can lead to "
              "different but equally good latent spaces, and K-Means inherits this variability. This observation is "
              "in line with the motivation of deep embedded clustering, which fine-tunes the encoder with a "
              "clustering objective instead of a reconstruction objective. PCA, in contrast, has a unique solution "
              "and at 22 components leaves the segments of the baseline practically unchanged; its benefit here is "
              "computational rather than substantive. For a lender who refits segments regularly, stability is a "
              "decisive property, because customers should not change segments only because the model was "
              "retrained."),
        ("p", "The recommended model is therefore the baseline K-Means, or equivalently PCA + K-Means, with six "
              "segments. The main limitations are that silhouette values are low, which indicates a continuous "
              "customer space rather than sharply separated natural groups; that the autoencoder was trained with a "
              "general-purpose library on at most 100,000 rows and 200 epochs; that only three of the available "
              "tables were used; that the number of clusters partly reflects a business choice; and that the block "
              "weighting is a design decision whose sensitivity has not yet been analyzed. Future work can examine "
              "the unweighted variant, other numbers of clusters, ensembles of autoencoders and clustering-oriented "
              "deep models, and the payment behavior tables of the data set."),
    ],
    "keywords": "customer segmentation, K-Means, principal component analysis, autoencoder, cluster stability, "
                "credit risk",
}
