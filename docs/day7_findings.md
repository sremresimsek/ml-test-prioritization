# 7. Gün — Model Diagnostics and Feature Analysis

**Tarih:** 4 Aralık 2026  
**Çalışma:** `notebooks/04_model_training.ipynb`

## 1. Amaç

Başlangıç modellerinin genelleme performanslarının incelenmesi, eğitim ve validation dönemleri arasındaki dağılım farklılıklarının araştırılması ve kullanılan özelliklerin test önceliklendirme performansına katkılarının değerlendirilmesi.

Altıncı gün elde edilen sonuçlar temel alınarak model optimizasyonu öncesinde tanısal deneyler gerçekleştirildi.

## 2. Train ve Validation performansları

Her iki model için eğitim verisi üzerinde başarısızlık risk skorları üretildi. Validation aşamasında kullanılan değerlendirme metrikleri eğitim verisine de uygulandı.

| Model | Train AP | Validation AP | Train Recall@20% | Validation Recall@20% |
|---|---:|---:|---:|---:|
| Logistic Regression | 0.5732 | 0.6230 | 0.5304 | 0.5962 |
| Random Forest | 0.9814 | 0.5318 | 0.8016 | 0.5590 |

Eğitim ve validation performansları arasındaki farklar hesaplandı.

| Model | AP Gap | Recall Gap |
|---|---:|---:|
| Logistic Regression | -0.0498 | -0.0658 |
| Random Forest | 0.4496 | 0.2426 |

Random Forest modelinde eğitim ve validation performansları arasında belirgin bir fark gözlendi.

Average Precision değerinde 44,96, Mean Recall@20% değerinde ise 24,26 yüzde puanlık düşüş meydana geldi.

Bu sonuçlar Random Forest modelinde overfitting olasılığını güçlendirmektedir. Zamansal veri dağılımındaki değişikliklerin de performans farkına katkıda bulunabileceği değerlendirilmektedir.

Eğitim performansları modelin daha önce gördüğü veriler üzerinden hesaplandığından bağımsız genelleme performansı olarak değerlendirilmemektedir.

## 3. Temporal Distribution Analysis

Eğitim ve validation dönemlerinin hedef değişken dağılımları karşılaştırıldı.

| Veri bölümü | Toplam örnek | Başarılı | Başarısız | Başarısızlık oranı |
|---|---:|---:|---:|---:|
| Train | 12.606 | 10.848 | 1.758 | %13,95 |
| Validation | 4.751 | 3.507 | 1.244 | %26,18 |

Validation dönemindeki başarısızlık oranının eğitim dönemine göre yaklaşık 1,88 kat daha yüksek olduğu tespit edildi.

Dokuz model özelliğinin ortalama, medyan ve standart sapma değerleri karşılaştırıldı.

| Özellik | Train Mean | Validation Mean |
|---|---:|---:|
| history_count | 92.5769 | 220.1351 |
| failure_count | 12.6997 | 47.6971 |
| failure_rate | 0.1304 | 0.2154 |
| has_history | 0.9937 | 0.9992 |
| last_verdict_result | 0.1460 | 0.2652 |
| failure_rate_last_5 | 0.1432 | 0.2798 |
| failure_rate_last_10 | 0.1447 | 0.2979 |
| failure_streak | 0.5103 | 1.8051 |
| cycles_since_last_run | 1.1460 | 1.2027 |

Tur bazlı başarısızlık oranlarının zaman içerisindeki değişimini incelemek için çizgi grafik oluşturuldu.

Özellikle yakın geçmiş başarısızlık oranları ve ardışık başarısızlık sayılarında belirgin farklılıklar gözlendi.

Kümülatif geçmiş özelliklerinin zaman ilerledikçe doğal olarak büyüyebileceği dikkate alındı. Mevcut analiz dağılım farklılıklarını ortaya koymakta, ancak concept drift bulunduğunu tek başına kanıtlamamaktadır.

Pozitif sınıf oranındaki değişim, Average Precision karşılaştırmalarında dikkate alınması gereken bir faktördür.

## 4. Feature Importance Analysis

### 4.1. Logistic Regression

StandardScaler sonrasında eğitilen Logistic Regression modelinin katsayıları Pipeline içerisindeki classifier bileşeninden alındı.

Mutlak katsayı büyüklüğüne göre ilk beş özellik:

| Özellik | Katsayı |
|---|---:|
| last_verdict_result | 1.235526 |
| failure_streak | 0.838858 |
| failure_rate_last_10 | -0.529524 |
| history_count | 0.226700 |
| cycles_since_last_run | 0.190255 |

Son çalıştırma sonucu ve ardışık başarısızlık sayısı en yüksek pozitif katsayılara sahip özellikler olarak belirlendi.

Özellikler arasındaki ilişkiler nedeniyle katsayılar bağımsız veya nedensel etki ölçümleri olarak değerlendirilmedi.

### 4.2. Random Forest

Random Forest modelinde impurity tabanlı `feature_importances_` değerleri incelendi.

| Özellik | Importance |
|---|---:|
| failure_streak | 0.224513 |
| history_count | 0.192721 |
| last_verdict_result | 0.163288 |
| failure_rate | 0.151697 |
| failure_count | 0.103907 |
| failure_rate_last_10 | 0.070282 |
| failure_rate_last_5 | 0.051011 |
| cycles_since_last_run | 0.041761 |
| has_history | 0.000821 |

Her iki model için özellik analizlerini gösteren yatay çubuk grafikler oluşturuldu.

Impurity tabanlı önem değerlerinin validation performansına yapılan katkıyı doğrudan ölçmediği dikkate alındı.

## 5. Feature Ablation Study

Özelliklerin model performansına katkısını araştırmak amacıyla üç farklı özellik konfigürasyonu oluşturuldu.

| Deney | Özellik sayısı | Açıklama |
|---|---:|---|
| All Features | 9 | Mevcut özellik seti |
| Last Result Only | 1 | Yalnızca last_verdict_result |
| Without Last Result | 8 | last_verdict_result hariç bütün özellikler |

Her konfigürasyon Logistic Regression ve Random Forest modelleri üzerinde ayrı ayrı değerlendirildi.

Toplam altı deney gerçekleştirildi.

Deneylerde aynı eğitim ve validation bölümleri, model hiperparametreleri, sıralama kuralları ve değerlendirme metrikleri kullanıldı.

Scikit-learn `clone()` fonksiyonu kullanılarak her deney için öğrenilmiş parametreleri içermeyen bağımsız model örnekleri oluşturuldu.

Tekrarlanan eğitim, tahmin, sıralama ve değerlendirme işlemleri `run_feature_experiment()` fonksiyonu içerisinde birleştirildi.

## 6. Ablation Study sonuçları

| Model | Deney | Özellik sayısı | Average Precision | Mean Recall@20% |
|---|---|---:|---:|---:|
| Logistic Regression | Without Last Result | 8 | 0.630352 | 0.614067 |
| Logistic Regression | All Features | 9 | 0.622987 | 0.596191 |
| Logistic Regression | Last Result Only | 1 | 0.527495 | 0.591151 |
| Random Forest | Last Result Only | 1 | 0.527495 | 0.591151 |
| Random Forest | All Features | 9 | 0.531832 | 0.559003 |
| Random Forest | Without Last Result | 8 | 0.512048 | 0.529270 |

Dokuz özellikli modellerin altıncı gün elde edilen Mean Recall@20% sonuçları yeniden üretildi.

En yüksek validation performansı, `last_verdict_result` özelliğinin çıkarıldığı sekiz özellikli Logistic Regression konfigürasyonunda elde edildi.

| Karşılaştırma | Recall@20% |
|---|---:|
| Last Failure First | 0.591151 |
| Logistic Regression — 9 özellik | 0.596191 |
| Logistic Regression — 8 özellik | 0.614067 |

Sekiz özellikli Logistic Regression modeli:

- Dokuz özellikli modele göre yaklaşık 1,79 yüzde puanlık iyileşme sağladı.
- En güçlü baseline yöntemine göre yaklaşık 2,29 yüzde puanlık iyileşme sağladı.
- Average Precision metriğinde de başlangıç modelini geçti.

Yalnızca son çalıştırma sonucunu kullanan iki model, Last Failure First yöntemiyle aynı Recall@20% değerini elde etti.

Bu deneyde `failure_streak` özelliği son çalıştırma sonucuna ilişkin bilgiyi taşımaya devam etmektedir. Dolayısıyla `last_verdict_result` sütununun çıkarılması, son çalıştırmaya ait bütün bilgilerin modelden kaldırıldığı anlamına gelmemektedir.

Özellikler arasındaki bilgi tekrarının model performansını etkileyebileceği değerlendirilmektedir. Performans artışının kesin nedeni henüz belirlenmemiştir.

## 7. Per-Cycle Performance Comparison

Dokuz özellikli Logistic Regression modeli ve Last Failure First yönteminin tur bazlı Recall@20% değerleri karşılaştırıldı.

Sonuçlar `Cycle` anahtarı üzerinden bire bir eşleştirildi.

| Karşılaştırma sonucu | Tur sayısı | Oran |
|---|---:|---:|
| Logistic Regression daha başarılı | 14 | %20,59 |
| Last Failure First daha başarılı | 11 | %16,18 |
| Eşit performans | 43 | %63,24 |
| Toplam | 68 | %100 |

Ortalama performans farkı: 0.0050398

Medyan performans farkı: 0.0

Tur bazlı performans farklılıklarını göstermek amacıyla çubuk grafik oluşturuldu.

Ortalama performans avantajının sınırlı olduğu ve turların büyük bölümünde iki yöntemin aynı sonucu verdiği gözlendi.

Bu karşılaştırma dokuz özellikli başlangıç modeline aittir. Sekiz özellikli yeni konfigürasyon için tur bazlı karşılaştırma henüz gerçekleştirilmedi.

## 8. Doğrulama

Deney sürecinde aşağıdaki kontroller gerçekleştirildi:

- Özellik analizlerinin dokuz model girdisini kapsaması.
- Logistic Regression katsayılarının sonlu değerlerden oluşması.
- Random Forest önem değerlerinin toplamının 1 olması.
- Altı farklı özellik deneyinin tamamlanması.
- Değerlendirme metriklerinin 0–1 aralığında bulunması.
- Dokuz özellikli deneylerin önceki Mean Recall@20% sonuçlarını yeniden üretmesi.
- Tur bazlı karşılaştırmanın 68 değerlendirme turunu kapsaması.
- Tur bazlı ortalama farkın genel performans farkıyla uyumlu olması.

Notebook içerisindeki doğrulama kontrolleri hata üretmeden tamamlandı.

## 9. Bulgular ve mevcut sınırlamalar

Random Forest modelinin yüksek eğitim performansına rağmen validation döneminde önemli ölçüde performans kaybettiği gözlendi.

Eğitim ve validation dönemleri arasında hedef değişken ve özellik dağılımlarında farklılıklar tespit edildi.

Özellik çıkarma deneyleri, daha fazla özellik kullanılmasının her zaman daha yüksek performans sağlamadığını gösterdi.

Sekiz özellikli Logistic Regression konfigürasyonu mevcut deneyler içerisinde en yüksek validation performansına ulaştı.

Bununla birlikte en güçlü baseline karşısındaki performans avantajı hâlen sınırlıdır. Nihai test değerlendirmesi gerçekleştirilmeden genelleme performansı hakkında kesin bir sonuca varılmayacaktır.

## 10. Sonraki adımlar

- Random Forest modelinin karmaşıklığını sınırlandıran kontrollü hiperparametre deneyleri.
- Logistic Regression regularization parametresinin değerlendirilmesi.
- Sekiz ve dokuz özellikli model konfigürasyonlarının karşılaştırılması.
- Eğitim ve validation performans farklarının yeniden incelenmesi.
- En güçlü baseline karşısındaki performans katkısının ölçülmesi.
- Nihai değerlendirme için model konfigürasyonunun belirlenmesi.

Nihai test veri bölümü bu aşamada kullanılmadı.