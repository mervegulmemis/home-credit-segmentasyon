# Koddaki yöntemlerin kaynakları

Her adımın dayandığı temel kaynak. Künyeler bilinen klasik yayınlardır; teslimden önce DOI/sayfa
bilgilerini yine de kontrol edin (özellikle kılavuzun istediği kaynak biçimine göre).

| Adım (kod) | Kaynak |
|---|---|
| Veri seti | Montoya, A., inversion, KirillOdintsov, & Kotek, M. (2018). *Home Credit Default Risk* [Kaggle yarışması]. https://kaggle.com/competitions/home-credit-default-risk |
| PCA (`PCARep`) | Pearson, K. (1901). On lines and planes of closest fit to systems of points in space. *Philosophical Magazine, 2*(11), 559–572. · Jolliffe, I. T., & Cadima, J. (2016). Principal component analysis: A review and recent developments. *Phil. Trans. R. Soc. A, 374*(2065), 20150202. |
| Autoencoder ve PCA–AE karşılaştırması (`MLPAutoencoder`, boyut taraması) | Hinton, G. E., & Salakhutdinov, R. R. (2006). Reducing the dimensionality of data with neural networks. *Science, 313*(5786), 504–507. |
| Doğrusal AE = PCA kontrolü | Baldi, P., & Hornik, K. (1989). Neural networks and principal component analysis: Learning from examples without local minima. *Neural Networks, 2*(1), 53–58. |
| Adam optimizasyonu (AE eğitimi) | Kingma, D. P., & Ba, J. (2015). Adam: A method for stochastic optimization. *ICLR*. |
| Derin kümeleme (literatür, isteğe bağlı uzantı) | Xie, J., Girshick, R., & Farhadi, A. (2016). Unsupervised deep embedding for clustering analysis. *ICML*, PMLR 48, 478–487. |
| MFA blok ağırlığı (`BlockWeighter`) | Escofier, B., & Pagès, J. (1994). Multiple factor analysis (AFMULT package). *Computational Statistics & Data Analysis, 18*(1), 121–140. · Abdi, H., Williams, L. J., & Valentin, D. (2013). Multiple factor analysis: Principal component analysis for multitable and multiblock data sets. *WIREs Computational Statistics, 5*(2), 149–179. |
| K-Means | MacQueen, J. (1967). Some methods for classification and analysis of multivariate observations. *Proc. 5th Berkeley Symp.*, 1, 281–297. · Lloyd, S. (1982). Least squares quantization in PCM. *IEEE Trans. Inf. Theory, 28*(2), 129–137. |
| k-means++ başlatma (scikit-learn varsayılanı) | Arthur, D., & Vassilvitskii, S. (2007). k-means++: The advantages of careful seeding. *SODA*, 1027–1035. |
| Silhouette | Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. *J. Comput. Appl. Math., 20*, 53–65. |
| Davies–Bouldin | Davies, D. L., & Bouldin, D. W. (1979). A cluster separation measure. *IEEE TPAMI, 1*(2), 224–227. |
| Calinski–Harabasz | Caliński, T., & Harabasz, J. (1974). A dendrite method for cluster analysis. *Communications in Statistics, 3*(1), 1–27. |
| Dirsek noktası (kneedle) | Satopää, V., Albrecht, J., Irwin, D., & Raghavan, B. (2011). Finding a "kneedle" in a haystack. *ICDCS Workshops*, 166–171. |
| Etiket hizalama (Macar algoritması) | Kuhn, H. W. (1955). The Hungarian method for the assignment problem. *Naval Research Logistics Quarterly, 2*(1–2), 83–97. |
| ARI | Hubert, L., & Arabie, P. (1985). Comparing partitions. *Journal of Classification, 2*(1), 193–218. |
| Alt örneklemle kararlılık | Ben-Hur, A., Elisseeff, A., & Guyon, I. (2002). A stability based method for discovering structure in clustered data. *Pacific Symp. Biocomputing, 7*, 6–17. · Lange, T., Roth, V., Braun, M. L., & Buhmann, J. M. (2004). Stability-based validation of clustering solutions. *Neural Computation, 16*(6), 1299–1323. |
| ROC / AUC ve olasılık yorumu | Hanley, J. A., & McNeil, B. J. (1982). The meaning and use of the area under a receiver operating characteristic (ROC) curve. *Radiology, 143*(1), 29–36. · Fawcett, T. (2006). An introduction to ROC analysis. *Pattern Recognition Letters, 27*(8), 861–874. |
| Segment oranını skor yapmak + kat dışı hesap (çapraz uyum) | Micci-Barreca, D. (2001). A preprocessing scheme for high-cardinality categorical attributes in classification and prediction problems. *SIGKDD Explorations, 3*(1), 27–32. (hedef kodlama ve sızıntı) |
| Bootstrap güven aralığı | Efron, B., & Tibshirani, R. J. (1993). *An Introduction to the Bootstrap*. Chapman & Hall. |
| Wilson aralığı | Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. *JASA, 22*(158), 209–212. |
| Cramér's V | Cramér, H. (1946). *Mathematical Methods of Statistics*. Princeton University Press. |
| Karar ağacı (CART) | Breiman, L., Friedman, J., Olshen, R., & Stone, C. (1984). *Classification and Regression Trees*. Wadsworth. |
| Vekil (surrogate) ağaç ve sadakat | Craven, M. W., & Shavlik, J. W. (1996). Extracting tree-structured representations of trained networks. *NIPS 8*, 24–30. |
| Yazılım | Pedregosa, F., vd. (2011). Scikit-learn: Machine learning in Python. *JMLR, 12*, 2825–2830. |

E-postada andığınız alan çalışmaları (Smutek vd., 2024; Alqaysi vd., 2026; Berdibek & Gürçay, 2026;
Barkhordar vd., 2021) önceki sohbetteki `report_refs.py` listesindeydi. O dosya bu bilgisayarda yok;
künyeleri oradan veya makalelerin kendisinden alın.
