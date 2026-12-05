# 8. Gün — Hyperparameter Optimization and Model Selection

**Tarih:** 5 Aralık 2026  
**Çalışma:** `notebooks/04_model_training.ipynb`

## 1. Amaç

Önceki model diagnostikleri ve özellik çıkarma deneylerinden elde edilen bulgular doğrultusunda Logistic Regression ve Random Forest modellerinin hiperparametrelerinin optimize edilmesi.

Model karmaşıklığının sınırlandırılması, genelleme performansının iyileştirilmesi ve nihai değerlendirme için uygun aday model konfigürasyonunun belirlenmesi hedeflendi.

## 2. Deney konfigürasyonları

Yedinci gün gerçekleştirilen Ablation Study sonuçları doğrultusunda iki özellik seti kullanıldı.

| Özellik seti | Özellik sayısı |
|---|---:|
| All Features | 9 |
| Without Last Result | 8 |

Kronolojik eğitim ve validation bölümleri değiştirilmedi. Nihai test veri bölümü optimizasyon deneylerine dahil edilmedi.

## 3. Logistic Regression optimizasyonu

Regularization gücünün model performansına etkisini incelemek amacıyla dört farklı C değeri kullanıldı:

`0.01, 0.1, 1.0, 10.0`

StandardScaler ve Logistic Regression Pipeline yapısı korundu.

Pipeline içerisindeki model parametresi `classifier__C` üzerinden değiştirildi.

İki özellik seti ve dört hiperparametre değeri kullanılarak toplam sekiz deney gerçekleştirildi.

## 4. Random Forest optimizasyonu

Random Forest modelinde gözlenen yüksek eğitim-validation performans farkını azaltmak amacıyla karar ağaçlarının karmaşıklığı sınırlandırıldı.

Aşağıdaki parametre kombinasyonları kullanıldı:

| max_depth | min_samples_leaf |
|---|---:|
| None | 1 |
| 6 | 1 |
| 12 | 1 |
| None | 10 |
| 6 | 10 |

Karar ağacı sayısı 100 olarak sabit tutuldu. Tekrar üretilebilirlik için random_state=42 kullanıldı.

İki özellik seti ve beş hiperparametre kombinasyonu kullanılarak toplam on deney gerçekleştirildi.

## 5. Deney altyapısı

Model değerlendirme işlemlerinin yeniden kullanılabilir hale getirilmesi amacıyla `evaluate_model_on_dataset()` fonksiyonu oluşturuldu.

Fonksiyon, eğitilmiş model ve ilgili veri bölümü üzerinden Average Precision ve Mean Recall@20% değerlerini hesaplamaktadır.

Hiperparametre deneylerinin yürütülmesi için `run_optimization_experiment()` fonksiyonu geliştirildi.

Her deneyde:

- `clone()` ile bağımsız bir model oluşturuldu.
- `set_params()` ile ilgili hiperparametreler tanımlandı.
- Model yalnızca eğitim verisi üzerinde eğitildi.
- Train ve validation performansları hesaplandı.
- Generalization Gap değerleri elde edildi.
- Deney sonuçları benzersiz deney kimlikleriyle kaydedildi.

Toplam 18 model konfigürasyonu değerlendirildi.

## 6. Logistic Regression deney sonuçları

| Deney | Validation AP | Validation Recall@20% |
|---|---:|---:|
| LR-8F-C0.01 | 0.672342 | 0.623200 |
| LR-8F-C0.1 | 0.638833 | 0.617009 |
| LR-8F-C1.0 | 0.630352 | 0.614067 |
| LR-8F-C10.0 | 0.629518 | 0.614067 |
| LR-9F-C0.1 | 0.617459 | 0.606145 |
| LR-9F-C0.01 | 0.600800 | 0.602344 |
| LR-9F-C10.0 | 0.623694 | 0.596191 |
| LR-9F-C1.0 | 0.622987 | 0.596191 |

En başarılı Logistic Regression konfigürasyonu, sekiz özellik ve C=0.01 parametresi kullanılarak elde edildi.

Daha güçlü regularization uygulanması, sekiz özellikli modelin validation performansında iyileşme sağladı.

## 7. Random Forest deney sonuçları

| Deney | Validation AP | Validation Recall@20% |
|---|---:|---:|
| RF-9F-DNone-L10 | 0.623428 | 0.614107 |
| RF-9F-D6-L10 | 0.664327 | 0.605247 |
| RF-8F-DNone-L10 | 0.624217 | 0.597351 |
| RF-9F-D6-L1 | 0.655078 | 0.594443 |
| RF-8F-D6-L1 | 0.623220 | 0.593855 |
| RF-9F-D12-L1 | 0.614593 | 0.591697 |
| RF-8F-D6-L10 | 0.642926 | 0.579165 |
| RF-9F-DNone-L1 | 0.531832 | 0.559003 |
| RF-8F-D12-L1 | 0.565900 | 0.547568 |
| RF-8F-DNone-L1 | 0.512048 | 0.529270 |

Mean Recall@20% metriğine göre en başarılı Random Forest konfigürasyonu, dokuz özellik, max_depth=None ve min_samples_leaf=10 parametreleriyle elde edildi.

Average Precision metriğinde ise max_depth=6 ve min_samples_leaf=10 konfigürasyonu daha yüksek performans gösterdi.

## 8. Generalization Gap analizi

Random Forest modelinin başlangıç ve optimize edilmiş konfigürasyonları karşılaştırıldı.

| Metrik | Başlangıç modeli | En yüksek Recall değerine sahip optimize model |
|---|---:|---:|
| Train AP | 0.981414 | 0.904355 |
| Validation AP | 0.531832 | 0.623428 |
| AP Gap | 0.449582 | 0.280927 |
| Train Recall@20% | 0.801555 | 0.764123 |
| Validation Recall@20% | 0.559003 | 0.614107 |
| Recall Gap | 0.242552 | 0.150016 |

Karar ağacı yapraklarındaki minimum örnek sayısının artırılması, validation performansını iyileştirirken eğitim-validation performans farkını azalttı.

Bununla birlikte en başarılı Random Forest konfigürasyonunda genelleme farkı tamamen ortadan kalkmadı.

max_depth=6 ve min_samples_leaf=10 konfigürasyonunda Recall Gap değeri 0.053343 seviyesine kadar düştü. Ancak bu konfigürasyon en yüksek Recall@20% performansını sağlamadı.

Model karmaşıklığı, validation performansı ve genelleme farkı birlikte değerlendirildi.

Eğitim ve validation dönemleri arasındaki dağılım farklılıklarının da performans farklarına katkıda bulunabileceği dikkate alındı.

## 9. Baseline karşılaştırması

| Yöntem | Mean Recall@20% | En güçlü baseline'a göre fark |
|---|---:|---:|
| Optimized Logistic Regression | 0.623200 | +3.20 pp |
| Optimized Random Forest | 0.614107 | +2.30 pp |
| Last Failure First | 0.591151 | 0.00 pp |
| Historical Failure Rate | 0.439211 | -15.19 pp |
| Random Prioritization | 0.211902 | -37.92 pp |

Her iki optimize edilmiş makine öğrenmesi modeli de üç baseline yönteminden daha yüksek Mean Recall@20% performansı gösterdi.

Logistic Regression modelinde yedinci günün en iyi konfigürasyonuna göre yaklaşık 0,91 yüzde puanlık iyileşme sağlandı.

Random Forest modelinde altıncı günün dokuz özellikli başlangıç konfigürasyonuna göre yaklaşık 5,51 yüzde puanlık iyileşme sağlandı.

## 10. Aday model seçimi

Deney sonuçları aşağıdaki öncelik sırasına göre değerlendirildi:

1. Validation Mean Recall@20%
2. Validation Average Precision
3. Özellik sayısı
4. Deney kimliği

Mevcut deneylerde en yüksek validation performansını gösteren Logistic Regression modeli aday model olarak belirlendi.

| Model bilgisi | Değer |
|---|---|
| Model | Logistic Regression |
| Deney kimliği | LR-8F-C0.01 |
| Özellik seti | Without Last Result |
| Özellik sayısı | 8 |
| C | 0.01 |
| max_iter | 1000 |
| random_state | 42 |
| Validation AP | 0.672342 |
| Validation Recall@20% | 0.623200 |

Seçilen modelde kullanılan özellikler:

- history_count
- failure_count
- failure_rate
- has_history
- failure_rate_last_5
- failure_rate_last_10
- failure_streak
- cycles_since_last_run

Seçilen model aynı konfigürasyonla yeniden eğitildi ve validation performansları yeniden üretildi.

## 11. Doğrulama

Optimizasyon sürecinde aşağıdaki kontroller gerçekleştirildi:

- Toplam 18 deneyin tamamlanması.
- Sekiz Logistic Regression ve on Random Forest deneyinin bulunması.
- Deney kimliklerinin benzersiz olması.
- Değerlendirme metriklerinin sonlu ve 0–1 aralığında bulunması.
- Dört referans konfigürasyonun önceki deney sonuçlarını yeniden üretmesi.
- Seçilen modelin yeniden eğitilmesi sonucunda aynı validation performansının elde edilmesi.
- Seçilen özellik sayısının model konfigürasyonuyla uyumlu olması.

Notebook içerisindeki doğrulama kontrolleri hata üretmeden tamamlandı.

## 12. Bulgular ve sınırlamalar

Hiperparametre optimizasyonu sonucunda her iki modelin validation performansında iyileşme gözlendi.

Logistic Regression modelinde daha güçlü regularization ve sekiz özellikli konfigürasyon en yüksek performansı sağladı.

Random Forest modelinde karar ağacı karmaşıklığının sınırlandırılması genelleme farkını azalttı, ancak en yüksek Recall@20% değerine sahip konfigürasyonda belirgin bir performans farkı devam etmektedir.

En başarılı Logistic Regression konfigürasyonunun denenen C aralığının alt sınırında bulunması, daha güçlü regularization değerlerinin sınırlı ek deneylerle değerlendirilmesine olanak sağlamaktadır.

Aynı validation bölümü üzerinde tekrarlanan deneylerin validation verisine aşırı uyum riski oluşturabileceği dikkate alınmalıdır.

Mevcut performans sonuçları nihai test performansını temsil etmemektedir.

## 13. Gün sonu değerlendirmesi

Model diagnostikleri ve özellik çıkarma deneylerinden elde edilen bulgular, kontrollü hiperparametre optimizasyonuyla model performansının iyileştirilmesinde kullanıldı.

Mevcut aday Logistic Regression modeli en güçlü baseline yöntemine göre yaklaşık 3,20 yüzde puanlık Mean Recall@20% avantajı sağladı.

Makine öğrenmesinin sağladığı katkının güvenilirliği, nihai model konfigürasyonu sabitlendikten sonra bağımsız kronolojik test bölümü üzerinde değerlendirilecektir.

## 14. Sonraki adımlar

- Sınırlı ek regularization ve Random Forest karmaşıklık deneyleri.
- Nihai aday model konfigürasyonunun sabitlenmesi.
- Bağımsız test veri bölümü üzerinde model değerlendirmesi.
- Baseline yöntemlerinin nihai test performanslarının hesaplanması.
- Model ve baseline sonuçlarının karşılaştırılması.
- Modüler makine öğrenmesi pipeline geliştirme sürecine geçilmesi.