"""Kaynakça (kılavuz biçimi). Metinde [@anahtar] ile atıf yapılır; numaralar ilk geçiş sırasına göre verilir,
atıf yapılmayan kaynaklar listeye alınmaz.

Biçim (kılavuz örnekleri):
  Makale : Soyad, A., Soyad, B., "Başlık", Dergi, Cilt (Sayı), Sayfa, (Yıl).
  Kitap  : Soyad, A., Kitap Adı, Yayınevi, Şehir, (Yıl).
  Web    : Soyad, A., "Başlık", adres, (Yıl).

Son dört saha çalışmasının (Smutek, Alqaysi, Berdibek, Barkhordar) künyeleri 8 Kasım 2026'da yayımcı
sayfalarından doğrulandı. Klasik kaynakların cilt/sayfa bilgileri teslimden önce bir kez daha kontrol edilmelidir.
"""

REFS = {
    # --- veri
    "kaggle2018": 'Montoya, A., Inversion, Odintsov, K., Kotek, M., "Home Credit Default Risk" [Kaggle yarışması], '
                  'https://www.kaggle.com/competitions/home-credit-default-risk, (2018).',

    # --- segmentasyon ve kredi riski
    "smith1956": 'Smith, W.R., "Product Differentiation and Market Segmentation as Alternative Marketing Strategies", '
                 'Journal of Marketing, 21 (1), 3-8, (1956).',
    "wedel2000": 'Wedel, M., Kamakura, W.A., Market Segmentation: Conceptual and Methodological Foundations, '
                 '2. baskı, Kluwer Academic Publishers, Boston, (2000).',
    "ngai2009": 'Ngai, E.W.T., Xiu, L., Chau, D.C.K., "Application of Data Mining Techniques in Customer Relationship '
                'Management: A Literature Review and Classification", Expert Systems with Applications, 36 (2), '
                '2592-2602, (2009).',
    "thomas2002": 'Thomas, L.C., Edelman, D.B., Crook, J.N., Credit Scoring and Its Applications, SIAM, '
                  'Philadelphia, (2002).',
    "siddiqi2006": 'Siddiqi, N., Credit Risk Scorecards: Developing and Implementing Intelligent Credit Scoring, '
                   'John Wiley & Sons, Hoboken, (2006).',
    "hand1997": 'Hand, D.J., Henley, W.E., "Statistical Classification Methods in Consumer Credit Scoring: A Review", '
                'Journal of the Royal Statistical Society: Series A, 160 (3), 523-541, (1997).',
    "lessmann2015": 'Lessmann, S., Baesens, B., Seow, H.-V., Thomas, L.C., "Benchmarking State-of-the-Art '
                    'Classification Algorithms for Credit Scoring: An Update of Research", European Journal of '
                    'Operational Research, 247 (1), 124-136, (2015).',
    "berdibek2026": 'Berdibek, U., Gürçay, H.R., "Kredi Kartı Müşterilerinin Kmeans Algoritması ile Segmentasyonu: '
                    'Bir Veri Madenciliği Uygulaması", Finans Ekonomi ve Sosyal Araştırmalar Dergisi, 11 (2), '
                    'doi:10.29106/fesa.1879511, (2026).',
    "barkhordar2021": 'Barkhordar, E., Shirali-Shahreza, M.H., Sadeghi, H.R., "Clustering of Bank Customers Using '
                      'LSTM-Based Encoder-Decoder and Dynamic Time Warping", arXiv:2110.11769, (2021).',
    "smutek2024": 'Smutek, T., Sikora, J., Bogacki, S., Rutkowski, M., Woźniak, D., "Use of Autoencoder and One-Hot '
                  'Encoding for Customer Segmentation", European Research Studies Journal, 27 (Special Issue 2), '
                  '72-82, (2024).',
    "alqaysi2026": 'Alqaysi, M.E., Abdalkafor, A.S., Hamad, M.M., "Leakage-Safe Borrower Segmentation Using Deep '
                   'Clustering and Machine Learning in Large-Scale Lending Data", Journal of Al-Farabi for '
                   'Engineering Sciences, 5 (1), doi:10.59746/z76aad94, (2026).',
    "kozodoi2022": 'Kozodoi, N., Jacob, J., Lessmann, S., "Fairness in Credit Scoring: Assessment, Implementation and '
                   'Profit Implications", European Journal of Operational Research, 297 (3), 1083-1094, (2022).',

    # --- K-Means ve k seçimi
    "macqueen1967": 'MacQueen, J., "Some Methods for Classification and Analysis of Multivariate Observations", '
                    'Proceedings of the Fifth Berkeley Symposium on Mathematical Statistics and Probability, 1, '
                    '281-297, (1967).',
    "lloyd1982": 'Lloyd, S.P., "Least Squares Quantization in PCM", IEEE Transactions on Information Theory, 28 (2), '
                 '129-137, (1982).',
    "arthur2007": 'Arthur, D., Vassilvitskii, S., "k-means++: The Advantages of Careful Seeding", Proceedings of the '
                  '18th Annual ACM-SIAM Symposium on Discrete Algorithms, 1027-1035, (2007).',
    "jain2010": 'Jain, A.K., "Data Clustering: 50 Years beyond K-Means", Pattern Recognition Letters, 31 (8), '
                '651-666, (2010).',
    "steinley2006": 'Steinley, D., "K-Means Clustering: A Half-Century Synthesis", British Journal of Mathematical '
                    'and Statistical Psychology, 59 (1), 1-34, (2006).',
    "milligan1985": 'Milligan, G.W., Cooper, M.C., "An Examination of Procedures for Determining the Number of '
                    'Clusters in a Data Set", Psychometrika, 50 (2), 159-179, (1985).',
    "rousseeuw1987": 'Rousseeuw, P.J., "Silhouettes: A Graphical Aid to the Interpretation and Validation of Cluster '
                     'Analysis", Journal of Computational and Applied Mathematics, 20, 53-65, (1987).',
    "davies1979": 'Davies, D.L., Bouldin, D.W., "A Cluster Separation Measure", IEEE Transactions on Pattern Analysis '
                  'and Machine Intelligence, 1 (2), 224-227, (1979).',
    "calinski1974": 'Caliński, T., Harabasz, J., "A Dendrite Method for Cluster Analysis", Communications in '
                    'Statistics, 3 (1), 1-27, (1974).',
    "satopaa2011": 'Satopää, V., Albrecht, J., Irwin, D., Raghavan, B., "Finding a \'Kneedle\' in a Haystack: '
                   'Detecting Knee Points in System Behavior", 31st International Conference on Distributed Computing '
                   'Systems Workshops, 166-171, (2011).',
    "tibshirani2001": 'Tibshirani, R., Walther, G., Hastie, T., "Estimating the Number of Clusters in a Data Set via '
                      'the Gap Statistic", Journal of the Royal Statistical Society: Series B, 63 (2), 411-423, (2001).',
    "kuhn1955": 'Kuhn, H.W., "The Hungarian Method for the Assignment Problem", Naval Research Logistics Quarterly, '
                '2 (1-2), 83-97, (1955).',

    # --- boyut indirgeme ve temsil öğrenme
    "pearson1901": 'Pearson, K., "On Lines and Planes of Closest Fit to Systems of Points in Space", Philosophical '
                   'Magazine, 2 (11), 559-572, (1901).',
    "jolliffe2016": 'Jolliffe, I.T., Cadima, J., "Principal Component Analysis: A Review and Recent Developments", '
                    'Philosophical Transactions of the Royal Society A, 374 (2065), 20150202, (2016).',
    "beyer1999": 'Beyer, K., Goldstein, J., Ramakrishnan, R., Shaft, U., "When Is \'Nearest Neighbor\' Meaningful?", '
                 'Database Theory - ICDT\'99, Lecture Notes in Computer Science, 1540, 217-235, (1999).',
    "ding2004": 'Ding, C., He, X., "K-Means Clustering via Principal Component Analysis", Proceedings of the 21st '
                'International Conference on Machine Learning, 225-232, (2004).',
    "rumelhart1986": 'Rumelhart, D.E., Hinton, G.E., Williams, R.J., "Learning Representations by Back-Propagating '
                     'Errors", Nature, 323 (6088), 533-536, (1986).',
    "kramer1991": 'Kramer, M.A., "Nonlinear Principal Component Analysis Using Autoassociative Neural Networks", '
                  'AIChE Journal, 37 (2), 233-243, (1991).',
    "baldi1989": 'Baldi, P., Hornik, K., "Neural Networks and Principal Component Analysis: Learning from Examples '
                 'without Local Minima", Neural Networks, 2 (1), 53-58, (1989).',
    "hinton2006": 'Hinton, G.E., Salakhutdinov, R.R., "Reducing the Dimensionality of Data with Neural Networks", '
                  'Science, 313 (5786), 504-507, (2006).',
    "bengio2013": 'Bengio, Y., Courville, A., Vincent, P., "Representation Learning: A Review and New Perspectives", '
                  'IEEE Transactions on Pattern Analysis and Machine Intelligence, 35 (8), 1798-1828, (2013).',
    "goodfellow2016": 'Goodfellow, I., Bengio, Y., Courville, A., Deep Learning, MIT Press, Cambridge, (2016).',
    "kingma2015": 'Kingma, D.P., Ba, J., "Adam: A Method for Stochastic Optimization", 3rd International Conference '
                  'on Learning Representations (ICLR), (2015).',
    "prechelt1998": 'Prechelt, L., "Early Stopping - But When?", Neural Networks: Tricks of the Trade, Lecture Notes '
                    'in Computer Science, 1524, 55-69, (1998).',
    "grinsztajn2022": 'Grinsztajn, L., Oyallon, E., Varoquaux, G., "Why Do Tree-Based Models Still Outperform Deep '
                      'Learning on Typical Tabular Data?", Advances in Neural Information Processing Systems 35, '
                      'Datasets and Benchmarks Track, 507-520, (2022).',
    "escofier1994": 'Escofier, B., Pagès, J., "Multiple Factor Analysis (AFMULT Package)", Computational Statistics & '
                    'Data Analysis, 18 (1), 121-140, (1994).',
    "abdi2013": 'Abdi, H., Williams, L.J., Valentin, D., "Multiple Factor Analysis: Principal Component Analysis for '
                'Multitable and Multiblock Data Sets", WIREs Computational Statistics, 5 (2), 149-179, (2013).',

    # --- derin kümeleme
    "xie2016": 'Xie, J., Girshick, R., Farhadi, A., "Unsupervised Deep Embedding for Clustering Analysis", '
               'Proceedings of the 33rd International Conference on Machine Learning, PMLR 48, 478-487, (2016).',
    "guo2017": 'Guo, X., Gao, L., Liu, X., Yin, J., "Improved Deep Embedded Clustering with Local Structure '
               'Preservation", Proceedings of the 26th International Joint Conference on Artificial Intelligence, '
               '1753-1759, (2017).',
    "yang2017": 'Yang, B., Fu, X., Sidiropoulos, N.D., Hong, M., "Towards K-Means-Friendly Spaces: Simultaneous Deep '
                'Learning and Clustering", Proceedings of the 34th International Conference on Machine Learning, '
                'PMLR 70, 3861-3870, (2017).',
    "min2018": 'Min, E., Guo, X., Liu, Q., Zhang, G., Cui, J., Long, J., "A Survey of Clustering with Deep Learning: '
               'From the Perspective of Network Architecture", IEEE Access, 6, 39501-39514, (2018).',
    "aljalbout2018": 'Aljalbout, E., Golkov, V., Siddiqui, Y., Strobel, M., Cremers, D., "Clustering with Deep '
                     'Learning: Taxonomy and New Methods", arXiv:1801.07648, (2018).',

    # --- doğrulama, kararlılık, açıklanabilirlik
    "hubert1985": 'Hubert, L., Arabie, P., "Comparing Partitions", Journal of Classification, 2 (1), 193-218, (1985).',
    "strehl2002": 'Strehl, A., Ghosh, J., "Cluster Ensembles - A Knowledge Reuse Framework for Combining Multiple '
                  'Partitions", Journal of Machine Learning Research, 3, 583-617, (2002).',
    "vinh2010": 'Vinh, N.X., Epps, J., Bailey, J., "Information Theoretic Measures for Clusterings Comparison: '
                'Variants, Properties, Normalization and Correction for Chance", Journal of Machine Learning Research, '
                '11, 2837-2854, (2010).',
    "benhur2002": 'Ben-Hur, A., Elisseeff, A., Guyon, I., "A Stability Based Method for Discovering Structure in '
                  'Clustered Data", Pacific Symposium on Biocomputing, 7, 6-17, (2002).',
    "lange2004": 'Lange, T., Roth, V., Braun, M.L., Buhmann, J.M., "Stability-Based Validation of Clustering '
                 'Solutions", Neural Computation, 16 (6), 1299-1323, (2004).',
    "vonluxburg2010": 'von Luxburg, U., "Clustering Stability: An Overview", Foundations and Trends in Machine '
                      'Learning, 2 (3), 235-274, (2010).',
    "hennig2007": 'Hennig, C., "Cluster-Wise Assessment of Cluster Stability", Computational Statistics & Data '
                  'Analysis, 52 (1), 258-271, (2007).',
    "hanley1982": 'Hanley, J.A., McNeil, B.J., "The Meaning and Use of the Area under a Receiver Operating '
                  'Characteristic (ROC) Curve", Radiology, 143 (1), 29-36, (1982).',
    "fawcett2006": 'Fawcett, T., "An Introduction to ROC Analysis", Pattern Recognition Letters, 27 (8), 861-874, '
                   '(2006).',
    "micci2001": 'Micci-Barreca, D., "A Preprocessing Scheme for High-Cardinality Categorical Attributes in '
                 'Classification and Prediction Problems", ACM SIGKDD Explorations Newsletter, 3 (1), 27-32, (2001).',
    "efron1993": 'Efron, B., Tibshirani, R.J., An Introduction to the Bootstrap, Chapman & Hall, New York, (1993).',
    "wilson1927": 'Wilson, E.B., "Probable Inference, the Law of Succession, and Statistical Inference", Journal of '
                  'the American Statistical Association, 22 (158), 209-212, (1927).',
    "cramer1946": 'Cramér, H., Mathematical Methods of Statistics, Princeton University Press, Princeton, (1946).',
    "spearman1904": 'Spearman, C., "The Proof and Measurement of Association between Two Things", The American '
                    'Journal of Psychology, 15 (1), 72-101, (1904).',
    "breiman1984": 'Breiman, L., Friedman, J.H., Olshen, R.A., Stone, C.J., Classification and Regression Trees, '
                   'Wadsworth, Belmont, (1984).',
    "craven1996": 'Craven, M.W., Shavlik, J.W., "Extracting Tree-Structured Representations of Trained Networks", '
                  'Advances in Neural Information Processing Systems 8, 24-30, (1996).',
    "molnar2022": 'Molnar, C., Interpretable Machine Learning: A Guide for Making Black Box Models Explainable, '
                  '2. baskı, https://christophm.github.io/interpretable-ml-book/, (2022).',
    "barocas2023": 'Barocas, S., Hardt, M., Narayanan, A., Fairness and Machine Learning: Limitations and '
                   'Opportunities, MIT Press, Cambridge, (2023).',
    "hastie2009": 'Hastie, T., Tibshirani, R., Friedman, J., The Elements of Statistical Learning: Data Mining, '
                  'Inference, and Prediction, 2. baskı, Springer, New York, (2009).',
    "pedregosa2011": 'Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O. vd., '
                     '"Scikit-learn: Machine Learning in Python", Journal of Machine Learning Research, 12, '
                     '2825-2830, (2011).',
}
