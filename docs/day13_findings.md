# 13. Gün — Model Training, Serialization and Inference

## 1. Amaç

Notebook içerisinde geliştirilen model eğitimi, risk skoru üretimi ve test önceliklendirme işlemlerinin bağımsız Python modüllerine taşınması.

Eğitilen modelin kaydedilmesi, yeniden yüklenmesi ve henüz çalıştırılmamış testlerin önceliklendirilmesi için gerekli altyapının oluşturulması hedeflendi.

## 2. Oluşturulan modüller

| Dosya | Sorumluluk |
|---|---|
| src/model.py | Model konfigürasyonu, tahmin ve model saklama |
| src/train.py | Eğitim ve validation değerlendirmesi |
| src/ranking.py | Deterministik test sıralaması |
| src/predict.py | Yeni tur tahmini ve CLI |
| src/demo.py | Geçmiş veri üzerinden kullanım simülasyonu |
| tests/test_inference.py | Otomatik model ve inference testleri |

12. gün oluşturulan veri doğrulama ve ortak özellik üretim altyapısı korundu.

## 3. Sabit model konfigürasyonu

Validation aşamasında seçilen XGB-8F-D5-W5 modeli kullanıldı.

| Parametre | Değer |
|---|---|
| objective | binary:logistic |
| n_estimators | 100 |
| learning_rate | 0.05 |
| max_depth | 5 |
| min_child_weight | 5 |
| eval_metric | logloss |
| tree_method | hist |
| random_state | 42 |
| n_jobs | -1 |

Model sekiz geçmiş özelliğini kullanmaktadır.

Bağımsız test sonuçlarına dayanarak model veya hiperparametre değişikliği yapılmadı.

## 4. Model eğitim altyapısı

`src/train.py` modülü ham CSV üzerinden özellik üretimini, kronolojik veri ayrımını ve model eğitimini gerçekleştirmektedir.

| Veri bölümü | Cycle | Beklenen kayıt sayısı |
|---|---|---:|
| Train | 1–211 | 12606 |
| Validation | 212–281 | 4751 |

Model yalnızca eğitim dönemindeki kayıtlarla fit edilmektedir.

Test dönemindeki kayıtlar eğitim ve validation işlemlerine dahil edilmemektedir.

Önceki notebook deneyinin yeniden üretilebilirliğini doğrulamak amacıyla aşağıdaki referans değerler kullanıldı:

| Metrik | Referans değer |
|---|---:|
| Validation AP | 0.648334 |
| Validation Macro Recall@20% | 0.626905 |

Referans sonuçlarla eşleşmeyen modellerin kaydedilmesini engelleyen kontrol oluşturuldu.

## 5. Model Serialization

Eğitilmiş modelin Joblib formatında saklanabilmesi için `save_model_bundle()` ve `load_model_bundle()` fonksiyonları oluşturuldu.

Model dosyasının hedef konumu:

`models/xgb_model.joblib`

Model ile birlikte aşağıdaki metadata bilgileri saklanmaktadır:

- Deney kimliği.
- Model girdileri ve sıraları.
- Eğitim dönemi sınırı.
- Eğitim örneği sayısı.
- Model hiperparametreleri.
- Validation metrikleri.
- XGBoost ve Scikit-learn sürümleri.

Model yükleme aşamasında konfigürasyon, özellik sırası, kütüphane sürümleri ve model sınıfları doğrulanmaktadır.

Güvenlik nedeniyle yalnızca proje tarafından yerel olarak oluşturulan güvenilir model dosyalarının kullanılması benimsenmiştir.

## 6. Inference altyapısı

`prioritize_tests()` fonksiyonu geçmiş test çalıştırmalarını, yeni tur test listesini ve önceliklendirme yöntemini parametre olarak almaktadır.

Yeni tur özellikleri 12. gün geliştirilen `build_next_cycle_features()` fonksiyonu üzerinden hesaplanmaktadır.

Desteklenen yöntemler:

| Yöntem | Sıralama skoru |
|---|---|
| XGBoost | Model tarafından üretilen risk skoru |
| Historical Failure Rate | Geçmiş başarısızlık oranı |
| Last Failure First | Son gözlenen çalıştırma sonucu |

Baseline yöntemleri eğitilmiş bir model dosyası gerektirmemektedir.

XGBoost tahminleri eğitim döneminden sonraki turlarla sınırlandırılmıştır.

Model risk skorları kalibre edilmiş kesin başarısızlık olasılıkları olarak yorumlanmamaktadır.

## 7. Deterministik test önceliklendirme

Bütün yöntemler ortak `rank_tests()` fonksiyonunu kullanmaktadır.

Sıralama kriterleri:

1. Cycle — artan.
2. Risk score — azalan.
3. Name — artan.

Her tur için 1'den başlayan `priority_rank` değeri oluşturulmaktadır.

Tekrarlanan test-tur çiftleri ve geçersiz skorlar reddedilmektedir.

Çıktı şeması:

| Sütun | Açıklama |
|---|---|
| Name | Test kimliği |
| Cycle | Test turu |
| risk_score | Önceliklendirme skoru |
| priority_rank | Önerilen çalıştırma sırası |
| method | Kullanılan yöntem |

Yeni tur çıktılarında Verdict bilgisi bulunmamaktadır.

## 8. Demo senaryosu

282. turun henüz çalıştırılmadığı bir senaryo için demo modülü oluşturuldu.

- Geçmiş: Cycle 1–281.
- Yeni tur: Cycle 282.
- Aday test sayısı: 80.
- Aday girdileri: Name ve Cycle.

Aday test üyeliği tarihsel kayıtlardan elde edilmekte, mevcut turun sonuçları tahmin girdisine dahil edilmemektedir.

Önceki notebook çalışmasına göre XGBoost sıralamasının ilk dört test kimliği:

`120375, 112478, 112479, 131226`

Modüler inference çıktısının offline özellik üretiminden elde edilen sıralama ve risk skorlarıyla karşılaştırılması için kontrol oluşturuldu.

Demo modülü geçmiş CSV, aday CSV ve üç yönteme ait sıralama dosyalarını `data/processed/` altında üretmektedir.

## 9. Otomatik yazılım testleri

Önceki altı özellik testine ek olarak altı yeni test geliştirildi.

| Test | Kontrol edilen davranış |
|---|---|
| Ranking | Sıralama, eşit skorlar ve tur sınırları |
| Baseline inference | Model dosyası olmadan önceliklendirme |
| Invalid candidates | Geçersiz girdilerin reddedilmesi |
| Serialization and inference | Model kaydetme ve yükleme tutarlılığı |
| Training boundary | Gelecek turların eğitimden çıkarılması |
| Recall metric | Macro Recall@20% hesabının doğruluğu |

Geliştirme ortamında toplam 12 sentetik test başarıyla çalıştırıldı.

Gerçek ABB verisi üzerindeki eğitim ve demo çalıştırma çıktılarının ayrıca kayıt altına alınması gerekmektedir.

## 10. Çalıştırma komutları

Proje kök dizininden:

- `python -m pytest -q`
- `python -m src.train`
- `python -m src.demo`

`src.predict` modülü ayrıca terminal üzerinden geçmiş ve aday CSV dosyaları kullanılarak bağımsız şekilde çalıştırılabilmektedir.

## 11. Veri ve model yönetimi

Ham veri, işlenmiş veri ve Joblib model dosyaları Git sürüm kontrolü dışında tutulmaktadır.

Model dosyası yerel eğitim komutuyla yeniden oluşturulabilmektedir.

Python kaynak kodları ve otomatik testler GitHub üzerinde sürüm kontrolüne alındı.

## 12. Sınırlamalar

Model yükleme işlemi eğitim ortamıyla uyumlu kütüphane sürümlerini gerektirmektedir.

Demo, gerçek bir CI entegrasyonu değil, geçmiş veriler üzerinden oluşturulan retrospektif bir kullanım simülasyonudur.

Model performansı açısından önceki deneysel sınırlamalar geçerliliğini korumaktadır. Historical Failure Rate karşısında kesin bir ML üstünlüğü gösterilememiştir.

Bu nedenle baseline yöntemleri uygulamanın alternatif önceliklendirme seçenekleri olarak korunmuştur.

## 13. Sonuç

Model eğitimi, model saklama, inference ve test önceliklendirme işlemleri bağımsız Python modüllerine taşındı.

Notebook bağımlılığı olmayan bir eğitim ve tahmin altyapısı oluşturuldu.

Mevcut deneysel model seçimi ve zamansal veri sızıntısı önleme yaklaşımı korundu.

Bir sonraki aşamada geliştirilen modüller Streamlit kullanıcı arayüzü üzerinden erişilebilir hale getirilecektir.