# 8. Gün — Hyperparameter Optimization and Final Model Selection

**Tarih:** 5 Aralık 2026  
**Çalışma:** `notebooks/04_model_training.ipynb`

## 1. Amaç

Önceki model diagnostikleri ve özellik çıkarma deneylerinden elde edilen bulgular doğrultusunda model performanslarının iyileştirilmesi, farklı makine öğrenmesi yaklaşımlarının karşılaştırılması ve bağımsız test değerlendirmesinde kullanılacak aday model konfigürasyonunun belirlenmesi.

Başlangıçta Logistic Regression ve Random Forest modelleri üzerinde hiperparametre optimizasyonu gerçekleştirildi. Model karşılaştırmasının kapsamını genişletmek amacıyla XGBoost ve LightGBM algoritmaları da deney sürecine dahil edildi.

## 2. Deney koşulları

Bütün modeller aynı kronolojik veri bölümleri ve değerlendirme koşulları altında karşılaştırıldı.

| Veri bölümü | Cycle aralığı | Örnek sayısı |
|---|---|---:|
| Train | 1–211 | 12.606 |
| Validation | 212–281 | 4.751 |
| Test | 282–352 | 4.903 |

Nihai test veri bölümü model geliştirme, hiperparametre optimizasyonu ve aday model seçimi süreçlerinde kullanılmadı.

İki farklı özellik seti değerlendirildi:

| Özellik seti | Özellik sayısı |
|---|---:|
| All Features | 9 |
| Without Last Result | 8 |

Mean Recall@20% birincil değerlendirme metriği, Average Precision ise ikincil değerlendirme metriği olarak kullanıldı.

## 3. Deney altyapısı

Model değerlendirme sürecini yeniden kullanılabilir hale getirmek amacıyla `evaluate_model_on_dataset()` fonksiyonu geliştirildi.

Hiperparametre deneyleri `run_optimization_experiment()` fonksiyonu üzerinden gerçekleştirildi.

Her deneyde:

- `clone()` ile bağımsız bir model oluşturuldu.
- `set_params()` ile hiperparametreler tanımlandı.
- Model yalnızca eğitim verisi üzerinde eğitildi.
- Train ve validation risk skorları üretildi.
- Testler her tur içerisinde risk skorlarına göre sıralandı.
- Average Precision ve Mean Recall@20% hesaplandı.
- Eğitim-validation performans farkları kaydedildi.
- Her konfigürasyon için benzersiz deney kimliği oluşturuldu.

Bu yapı sayesinde farklı algoritmalar ortak eğitim ve değerlendirme altyapısı üzerinden karşılaştırıldı.

## 4. Logistic Regression optimizasyonu

StandardScaler ve Logistic Regression Pipeline yapısı korundu.

İlk optimizasyon aşamasında aşağıdaki C değerleri her iki özellik seti üzerinde değerlendirildi:

`0.01, 0.1, 1.0, 10.0`

Ek deneylerde sekiz özellikli model için `C=0.001` ve `C=0.003` değerleri kullanıldı.

Toplam 10 Logistic Regression konfigürasyonu değerlendirildi.

| Deney | Validation AP | Validation Recall@20% |
|---|---:|---:|
| LR-8F-C0.01 | 0.672342 | 0.623200 |
| LR-8F-C0.1 | 0.638833 | 0.617009 |
| LR-8F-C0.003 | 0.705908 | 0.615951 |
| LR-8F-C1.0 | 0.630352 | 0.614067 |
| LR-8F-C10.0 | 0.629518 | 0.614067 |
| LR-8F-C0.001 | 0.702246 | 0.612989 |
| LR-9F-C0.1 | 0.617459 | 0.606145 |
| LR-9F-C0.01 | 0.600800 | 0.602344 |
| LR-9F-C10.0 | 0.623694 | 0.596191 |
| LR-9F-C1.0 | 0.622987 | 0.596191 |

En yüksek Mean Recall@20% performansı sekiz özellikli ve C=0.01 konfigürasyonunda elde edildi.

Daha güçlü regularization uygulanan ek deneylerde Average Precision performansı artmasına rağmen birincil değerlendirme metriğinde iyileşme sağlanmadı.

## 5. Random Forest optimizasyonu

Random Forest modelinde gözlenen yüksek eğitim-validation performans farkını azaltmak amacıyla `max_depth` ve `min_samples_leaf` parametreleri değiştirildi.

Karar ağacı sayısı 100 ve random_state değeri 42 olarak sabit tutuldu.

İlk aşamada iki özellik seti üzerinde beş farklı parametre kombinasyonu kullanılarak 10 deney gerçekleştirildi.

Ek optimizasyon aşamasında dokuz özellikli model üzerinde dört farklı konfigürasyon değerlendirildi.

| Deney | Validation AP | Validation Recall@20% |
|---|---:|---:|
| RF-9F-D6-L20 | 0.678106 | 0.615087 |
| RF-9F-DNone-L10 | 0.623428 | 0.614107 |
| RF-9F-D10-L10 | 0.637138 | 0.605943 |
| RF-9F-D6-L10 | 0.664327 | 0.605247 |
| RF-9F-DNone-L20 | 0.659384 | 0.597793 |
| RF-8F-DNone-L10 | 0.624217 | 0.597351 |
| RF-9F-DNone-L40 | 0.605915 | 0.595531 |
| RF-9F-D6-L1 | 0.655078 | 0.594443 |
| RF-8F-D6-L1 | 0.623220 | 0.593855 |
| RF-9F-D12-L1 | 0.614593 | 0.591697 |
| RF-8F-D6-L10 | 0.642926 | 0.579165 |
| RF-9F-DNone-L1 | 0.531832 | 0.559003 |
| RF-8F-D12-L1 | 0.565900 | 0.547568 |
| RF-8F-DNone-L1 | 0.512048 | 0.529270 |

Toplam 14 Random Forest konfigürasyonu değerlendirildi.

En yüksek performans dokuz özellik, max_depth=6 ve min_samples_leaf=20 konfigürasyonuyla elde edildi.

## 6. Random Forest Generalization Gap analizi

| Metrik | Başlangıç | İlk optimizasyon | Son optimizasyon |
|---|---:|---:|---:|
| Train AP | 0.981414 | 0.904355 | 0.795485 |
| Validation AP | 0.531832 | 0.623428 | 0.678106 |
| AP Gap | 0.449582 | 0.280927 | 0.117379 |
| Train Recall@20% | 0.801555 | 0.764123 | 0.658401 |
| Validation Recall@20% | 0.559003 | 0.614107 | 0.615087 |
| Recall Gap | 0.242552 | 0.150016 | 0.043314 |

Model karmaşıklığının sınırlandırılması sonucunda validation performansı artarken eğitim-validation performans farkı azaldı.

Mean Recall@20% farkı yaklaşık 24,26 yüzde puandan 4,33 yüzde puana geriledi.

Başlangıç modeline göre validation Recall@20% performansında yaklaşık 5,61 yüzde puanlık iyileşme sağlandı.

Eğitim ve validation dönemleri arasındaki dağılım farklılıkları nedeniyle performans farkının tamamı overfitting olarak yorumlanmadı.

## 7. XGBoost deneyleri

Gradient Boosting tabanlı bir öğrenme yaklaşımının test önceliklendirme performansını değerlendirmek amacıyla XGBClassifier kullanıldı.

Sabit model parametreleri:

| Parametre | Değer |
|---|---|
| objective | binary:logistic |
| n_estimators | 100 |
| learning_rate | 0.05 |
| eval_metric | logloss |
| tree_method | hist |
| random_state | 42 |
| n_jobs | -1 |

İki özellik seti üzerinde max_depth=3 ve max_depth=5 konfigürasyonları değerlendirildi. min_child_weight değeri 5 olarak sabit tutuldu.

| Deney | Validation AP | Validation Recall@20% |
|---|---:|---:|
| XGB-8F-D5-W5 | 0.648334 | 0.626905 |
| XGB-9F-D5-W5 | 0.648334 | 0.626905 |
| XGB-8F-D3-W5 | 0.670044 | 0.624348 |
| XGB-9F-D3-W5 | 0.670044 | 0.624348 |

Toplam dört XGBoost konfigürasyonu değerlendirildi.

Her iki özellik seti de aynı hiperparametreler altında raporlanan metriklerde eşit performans gösterdi. Model seçim kuralları doğrultusunda daha az özellik kullanan konfigürasyona öncelik verildi.

## 8. LightGBM deneyleri

Yaprak bazlı ağaç büyütme yaklaşımının performansını değerlendirmek amacıyla LGBMClassifier kullanıldı.

Sabit model parametreleri:

| Parametre | Değer |
|---|---|
| objective | binary |
| boosting_type | gbdt |
| n_estimators | 100 |
| learning_rate | 0.05 |
| random_state | 42 |
| n_jobs | -1 |
| verbosity | -1 |

Ağaç karmaşıklığını kontrol etmek amacıyla aşağıdaki konfigürasyonlar kullanıldı.

| max_depth | num_leaves | min_child_samples |
|---:|---:|---:|
| 3 | 7 | 20 |
| 5 | 15 | 20 |

İki özellik seti üzerinde toplam dört deney gerçekleştirildi.

| Deney | Validation AP | Validation Recall@20% |
|---|---:|---:|
| LGBM-8F-D3-L7 | 0.671918 | 0.624897 |
| LGBM-9F-D3-L7 | 0.671918 | 0.624897 |
| LGBM-8F-D5-L15 | 0.619966 | 0.612431 |
| LGBM-9F-D5-L15 | 0.619966 | 0.612431 |

Daha düşük ağaç karmaşıklığına sahip LightGBM konfigürasyonu her iki değerlendirme metriğinde de daha yüksek validation performansı gösterdi.

## 9. Toplam deney kapsamı

| Algoritma | Deney sayısı |
|---|---:|
| Logistic Regression | 10 |
| Random Forest | 14 |
| XGBoost | 4 |
| LightGBM | 4 |
| Toplam | 32 |

Bu sayı sekizinci gün gerçekleştirilen model optimizasyonu konfigürasyonlarını kapsamaktadır. Önceki baseline ve ablation deneyleri bu sayıya dahil edilmemiştir.

## 10. Algoritmaların en iyi konfigürasyonları

Her algoritma için en yüksek validation Mean Recall@20% değerine sahip konfigürasyon belirlendi.

| Model | Deney kimliği | Özellik sayısı | Validation AP | Validation Recall@20% |
|---|---|---:|---:|---:|
| XGBoost | XGB-8F-D5-W5 | 8 | 0.648334 | 0.626905 |
| LightGBM | LGBM-8F-D3-L7 | 8 | 0.671918 | 0.624897 |
| Logistic Regression | LR-8F-C0.01 | 8 | 0.672342 | 0.623200 |
| Random Forest | RF-9F-D6-L20 | 9 | 0.678106 | 0.615087 |

XGBoost birincil değerlendirme metriğinde en yüksek performansı sağladı.

Bununla birlikte en yüksek Recall@20% değerine sahip konfigürasyonların Average Precision performansları farklı sıralamalar oluşturdu.

Tüm optimizasyon deneyleri içerisinde en yüksek Average Precision değeri 0.705908 ile LR-8F-C0.003 konfigürasyonunda elde edildi.

## 11. Baseline karşılaştırması

| Yöntem | Mean Recall@20% | En güçlü baseline'a göre fark |
|---|---:|---:|
| XGBoost | 0.626905 | +3.58 pp |
| LightGBM | 0.624897 | +3.37 pp |
| Logistic Regression | 0.623200 | +3.20 pp |
| Random Forest | 0.615087 | +2.39 pp |
| Last Failure First | 0.591151 | 0.00 pp |
| Historical Failure Rate | 0.439211 | -15.19 pp |
| Random Prioritization | 0.211902 | -37.92 pp |

Karşılaştırmalar validation bölümündeki başarısızlık içeren 68 tur üzerinden gerçekleştirildi.

Dört makine öğrenmesi algoritmasının en iyi konfigürasyonları üç baseline yönteminden daha yüksek performans gösterdi.

Bununla birlikte Last Failure First karşısındaki performans avantajı sınırlı kaldı.

XGBoost, optimize edilmiş Logistic Regression modeline göre yaklaşık 0,37 yüzde puanlık iyileşme sağladı.

## 12. Nihai aday model seçimi

Model seçiminde aşağıdaki öncelik sırası kullanıldı:

1. Validation Mean Recall@20%
2. Validation Average Precision
3. Daha az özellik kullanımı
4. Deney kimliği

Bu kriterler doğrultusunda XGB-8F-D5-W5 konfigürasyonu bağımsız test değerlendirmesinde kullanılacak aday model olarak belirlendi.

| Model bilgisi | Değer |
|---|---|
| Model | XGBoost |
| Deney kimliği | XGB-8F-D5-W5 |
| Özellik seti | Without Last Result |
| Özellik sayısı | 8 |
| max_depth | 5 |
| min_child_weight | 5 |
| n_estimators | 100 |
| learning_rate | 0.05 |
| random_state | 42 |
| Validation AP | 0.648334 |
| Validation Recall@20% | 0.626905 |

Model girdileri:

- history_count
- failure_count
- failure_rate
- has_history
- failure_rate_last_5
- failure_rate_last_10
- failure_streak
- cycles_since_last_run

Seçilen model aynı konfigürasyonla yeniden eğitildi. Validation performans değerleri yeniden üretildi.

## 13. Doğrulama

Optimizasyon sürecinde aşağıdaki kontroller gerçekleştirildi:

- 32 benzersiz model konfigürasyonunun bulunması.
- Algoritma bazında deney sayılarının doğrulanması.
- Değerlendirme metriklerinin sonlu değerlerden oluşması.
- Performans metriklerinin 0–1 aralığında bulunması.
- Önceki referans konfigürasyonların deney sonuçlarının yeniden üretilmesi.
- Dört algoritmanın en iyi konfigürasyonlarının belirlenmesi.
- Nihai aday modelin yeniden eğitilmesi.
- Model sınıflarının 0 ve 1 değerlerinden oluşması.
- Seçilen özellik sayısının konfigürasyonla uyumlu olması.
- Nihai aday modelin validation sonuçlarının yeniden üretilmesi.

Notebook içerisindeki doğrulama kontrolleri hata üretmeden tamamlandı.

## 14. Bulgular ve sınırlamalar

Dört farklı makine öğrenmesi algoritması ve 32 optimizasyon konfigürasyonu değerlendirilmesine rağmen en iyi modellerin validation Mean Recall@20% değerleri birbirine yakın sonuçlar gösterdi.

Gradient Boosting tabanlı modeller, Logistic Regression ve Random Forest modellerine kıyasla sınırlı performans artışı sağladı.

Mevcut geçmiş tabanlı özelliklerin tahmin kapasitesinin sınırlı olabileceği değerlendirilmektedir. Ancak elde edilen sonuçlar teorik olarak ulaşılabilecek maksimum model performansını temsil etmemektedir.

XGBoost ve LightGBM deneylerinde last_verdict_result özelliğinin çıkarılması raporlanan metrikleri değiştirmedi. Bu bulgu özellikler arasındaki bilgi örtüşmesiyle uyumludur.

Makine öğrenmesi modellerinin en güçlü baseline karşısındaki performans artışının geliştirme ve bakım maliyetlerini karşılayıp karşılamadığı henüz belirlenmemiştir.

Aynı validation bölümünde tekrarlanan deneyler, model seçiminin bu veri bölümüne aşırı uyum sağlama riski taşımaktadır.

Hesaplanan performans değerleri nihai test sonuçları olarak değerlendirilmemektedir.

## 15. Gün sonu değerlendirmesi

Model geliştirme aşamasında doğrusal sınıflandırma, Bagging ve Gradient Boosting tabanlı öğrenme yaklaşımları ortak deney koşulları altında değerlendirildi.

Random Forest modelindeki genelleme farkı azaltıldı. Logistic Regression modelinde özellik seçimi ve regularization yoluyla performans iyileştirildi. XGBoost ve LightGBM modelleri karşılaştırmaya dahil edildi.

En yüksek validation Mean Recall@20% değeri 0.626905 olarak elde edildi.

Seçilen XGBoost modeli Last Failure First yöntemine göre yaklaşık 3,58 yüzde puanlık avantaj sağladı.

Model geliştirme ve hiperparametre optimizasyonu aşaması tamamlandı. Aday model konfigürasyonu bağımsız test değerlendirmesi öncesinde sabitlendi.

## 16. Sonraki adımlar

- Bağımsız kronolojik test bölümünde nihai model değerlendirmesi.
- Baseline yöntemlerinin test performanslarının hesaplanması.
- Oracle Prioritization ile ulaşılabilir teorik maksimum performansın belirlenmesi.
- Tur bazlı performans farklılıklarının incelenmesi.
- İlk başarısız testin tespit sırasının değerlendirilmesi.
- Süre bilgisinin uygunluğu doğrulanabilirse zaman bazlı değerlendirme.
- Makine öğrenmesi kullanımının sağladığı katkının değerlendirilmesi.
- Modüler yazılım mimarisi ve kullanıcı arayüzünün geliştirilmesi.