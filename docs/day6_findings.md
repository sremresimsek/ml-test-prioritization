# 6. Gün — Model Training and Validation

**Tarih:** 3 Aralık 2026  
**Çalışma:** `notebooks/04_model_training.ipynb`

## 1. Amaç

Testlerin geçmiş davranışlarından başarısızlık risklerini tahmin eden makine öğrenmesi modellerinin geliştirilmesi ve bu modellerin mevcut baseline yöntemlerine kıyasla test önceliklendirme performanslarının ölçülmesi.

İlk deneylerde Logistic Regression ve Random Forest algoritmaları kullanıldı. Hiperparametre optimizasyonu yapılmadan başlangıç model performanslarının belirlenmesi hedeflendi.

## 2. Veri hazırlığı

Feature Engineering aşamasında oluşturulan `features.csv` veri seti kullanıldı.

Beşinci gün belirlenen kronolojik veri bölme yaklaşımı ve model girdileri korundu.

| Veri bölümü | Cycle aralığı | Örnek sayısı | Özellik sayısı |
|---|---|---:|---:|
| Train | 1–211 | 12.606 | 9 |
| Validation | 212–281 | 4.751 | 9 |
| Test | 282–352 | 4.903 | 9 |

Model eğitimi yalnızca train veri bölümü üzerinde gerçekleştirildi. Model performanslarının ölçülmesinde validation veri bölümü kullanıldı.

Nihai test veri bölümü deneylere dahil edilmedi.

## 3. Logistic Regression

Özelliklerin farklı sayısal ölçeklere sahip olması nedeniyle StandardScaler ile Logistic Regression, Scikit-learn Pipeline içerisinde birleştirildi.

Pipeline yapısı:

`StandardScaler → LogisticRegression`

Model parametreleri:

| Parametre | Değer |
|---|---:|
| max_iter | 1000 |
| random_state | 42 |

StandardScaler ve Logistic Regression yalnızca eğitim verisi üzerinde fit edildi. Validation verisinin dönüştürülmesinde eğitim verisinden öğrenilen ölçeklendirme parametreleri kullanıldı.

Eğitim sonrasında `predict_proba()` yöntemi ile pozitif sınıfa ait 4.751 risk skoru üretildi.

## 4. Random Forest

Özellikler arasındaki doğrusal olmayan ilişkileri ve etkileşimleri değerlendirmek amacıyla Random Forest Classifier modeli kullanıldı.

Model parametreleri:

| Parametre | Değer |
|---|---:|
| n_estimators | 100 |
| random_state | 42 |
| n_jobs | -1 |

Karar ağacı tabanlı model yapısı nedeniyle özellik ölçeklendirmesi uygulanmadı.

Model yalnızca eğitim verisi üzerinde eğitildi. Validation veri bölümündeki 4.751 test örneği için başarısızlık risk skorları üretildi.

Her iki modelde de başlangıç parametreleri kullanıldı. Hiperparametre optimizasyonu ve sınıf ağırlıklandırması uygulanmadı.

## 5. ML tabanlı test önceliklendirme

Modellerin ürettiği pozitif sınıf skorları `risk_score` sütununa aktarıldı.

Her CI turundaki testler aşağıdaki öncelik kurallarına göre sıralandı:

1. Cycle: Artan sıra
2. Risk score: Azalan sıra
3. Name: Artan sıra

Bu yaklaşımla yüksek başarısızlık riskine sahip testlerin daha erken çalıştırılması hedeflendi.

Eşit risk skoruna sahip testlerde deterministik sıralama sağlamak amacıyla test kimliği kullanıldı.

Sıralama işlemlerinde mevcut turun gerçek `Verdict` değerleri kullanılmadı.

Model skorları testlerin göreceli başarısızlık risklerini temsil etmektedir. Skorların kalibre edilmiş gerçek başarısızlık olasılıkları olduğu varsayılmamaktadır.

## 6. Değerlendirme metrikleri

Model performansları iki farklı metrik üzerinden değerlendirildi.

### 6.1. Average Precision

Başarısız testlerin başarılı testlerden ayrılabilme performansını ölçmek amacıyla Average Precision kullanıldı.

Bu metrik validation veri bölümündeki bütün tahmin örnekleri üzerinden hesaplandı.

### 6.2. Mean Recall@20%

Test önceliklendirme performansını değerlendirmek için beşinci gün geliştirilen `evaluate_recall_at_20()` fonksiyonu kullanıldı.

Her turda ilk %20'lik test diliminde tespit edilen başarısızlıkların toplam başarısızlıklara oranı hesaplandı.

Başarısızlık içermeyen turlar değerlendirme dışında bırakıldı.

Genel performans, başarısızlık içeren turların Recall@20% değerlerinin aritmetik ortalaması üzerinden hesaplandı.

Mean Recall@20%, projenin birincil test önceliklendirme metriği olarak korundu.

## 7. Model performansları

| Model | Average Precision | Mean Recall@20% |
|---|---:|---:|
| Logistic Regression | 0.622987 | 0.596191 |
| Random Forest | 0.531832 | 0.559003 |

Logistic Regression, iki değerlendirme metriğinde de Random Forest modelinden daha yüksek performans gösterdi.

## 8. Baseline karşılaştırması

Karşılaştırmanın aynı veri ve değerlendirme koşulları altında gerçekleştirilmesi için üç baseline yöntemi yeniden çalıştırıldı.

Random Prioritization yönteminde 42, 43, 44, 45 ve 46 seed değerleri kullanıldı.

| Sıra | Yöntem | Mean Recall@20% |
|---:|---|---:|
| 1 | Logistic Regression | 0.596191 |
| 2 | Last Failure First | 0.591151 |
| 3 | Random Forest | 0.559003 |
| 4 | Historical Failure Rate | 0.439211 |
| 5 | Random Prioritization | 0.211902 |

Değerlendirme kapsamı:

| Bilgi | Değer |
|---|---:|
| Validation örnek sayısı | 4.751 |
| Toplam validation turu | 70 |
| Değerlendirilen tur | 68 |
| Başarısızlık içermeyen tur | 2 |
| Karşılaştırılan ML modeli | 2 |
| Karşılaştırılan baseline | 3 |

Beş yöntemin tamamı aynı başarısızlık içeren turlar üzerinden değerlendirildi.

Sonuçların karşılaştırılması için yatay çubuk grafik oluşturuldu. Last Failure First performansı referans çizgisi olarak grafiğe eklendi.

## 9. Deney sonuçlarının değerlendirilmesi

Logistic Regression, başlangıç deneylerinde en yüksek Mean Recall@20% değerini elde etti.

En güçlü baseline olan Last Failure First yöntemine kıyasla yaklaşık 0,50 yüzde puanlık iyileşme sağladı.

Random Forest ise Last Failure First yönteminin yaklaşık 3,21 yüzde puan gerisinde kaldı.

Her iki makine öğrenmesi modeli de Historical Failure Rate ve Random Prioritization yöntemlerinden daha yüksek performans gösterdi.

Last Failure First yönteminin yalnızca bir geçmiş özelliği kullanmasına rağmen makine öğrenmesi modelleriyle rekabet edebilmesi, son çalıştırma sonucunun güçlü bir önceliklendirme sinyali olduğunu düşündürmektedir.

Mevcut deneyler, makine öğrenmesi kullanımının en güçlü baseline karşısında belirgin bir performans avantajı sağladığını göstermek için yeterli değildir.

Model karmaşıklığı, bakım maliyeti ve sağlanan performans katkısı sonraki deneylerde birlikte değerlendirilecektir.

## 10. Doğrulama

Model eğitimi ve test önceliklendirme süreçlerinde aşağıdaki kontroller gerçekleştirildi:

- Model sınıflarının 0 ve 1 değerlerinden oluşması.
- Her modelin 4.751 risk skoru üretmesi.
- Risk skorlarının sonlu ve 0–1 aralığında olması.
- Sıralama sonrasında bütün test kayıtlarının korunması.
- Kayıt kimliklerinin benzersizliğinin korunması.
- Her tur içerisinde risk skorlarının azalan sırada bulunması.
- Mean Recall@20% sonuçlarının 0–1 aralığında olması.
- Karşılaştırılan yöntemlerin aynı 68 tur üzerinden değerlendirilmesi.

Notebook içerisindeki doğrulama kontrolleri hata üretmeden tamamlandı.

## 11. Mevcut sınırlamalar

- Model hiperparametreleri henüz optimize edilmedi.
- Eğitim ve validation performansları arasındaki fark detaylı olarak incelenmedi.
- Özelliklerin tahmin performansına katkıları ayrı ayrı değerlendirilmedi.
- Model skorlarının kalibrasyonu gerçekleştirilmedi.
- Baseline yöntemleri için Average Precision karşılaştırması yapılmadı.
- Nihai test performansı henüz ölçülmedi.
- Önceliklendirme yöntemlerinin toplam çalışma süresine etkisi değerlendirilmedi.

## 12. Gün sonu değerlendirmesi

İki makine öğrenmesi modeli geliştirilerek başarısızlık risk skorları üretildi ve bu skorlar CI testlerinin önceliklendirilmesinde kullanıldı.

Başlangıç deneylerinde Logistic Regression en yüksek performansı gösterse de Last Failure First yöntemine karşı elde edilen iyileşme sınırlı kaldı.

Bu bulgu, makine öğrenmesi tabanlı yaklaşımların basit ve düşük maliyetli yöntemlerle karşılaştırılmasının önemini ortaya koymaktadır.

Nihai yöntem seçimi yalnızca başlangıç validation sonuçlarına göre gerçekleştirilmeyecektir. Kontrollü model geliştirme deneyleri tamamlandıktan sonra nihai test veri bölümü üzerinde değerlendirme yapılacaktır.

## 13. Sonraki adımlar

- Eğitim ve validation performanslarının karşılaştırılması
- Olası overfitting durumlarının incelenmesi
- Model özelliklerinin katkılarının değerlendirilmesi
- Kontrollü hiperparametre deneyleri
- En güçlü baseline ile model performanslarının yeniden karşılaştırılması
- Model seçimi için deney sonuçlarının kaydedilmesi
