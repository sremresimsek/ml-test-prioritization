# 11. Gün — Statistical Reliability and Final Experimental Analysis

**Tarih:** 10 Aralık 2026  
**Çalışma:** `notebooks/05_final_evaluation.ipynb`

## 1. Amaç

Bağımsız test değerlendirmesinde elde edilen performans farklılıklarının istatistiksel güvenilirliğinin araştırılması, toplam erken başarısızlık tespitlerinin hesaplanması ve test önceliklendirme yöntemlerinin tahmini süre açısından karşılaştırılması.

Deneysel analiz aşamasının tamamlanması ve sonuçların yeniden kullanılabilir dosyalar halinde kaydedilmesi hedeflendi.

Yeni model eğitimi veya hiperparametre optimizasyonu gerçekleştirilmedi.

## 2. Bootstrap analiz yöntemi

Makine öğrenmesi modelleri ile baseline yöntemleri arasındaki tur bazlı Recall@20% farkları üzerinden Bootstrap analizi gerçekleştirildi.

Test dönemindeki 71 turun kronolojik yapısı korundu. Başarısızlık içermeyen 17 turun Recall değerleri tanımsız bırakıldı.

Zamansal bağımlılıkları kısmen koruyabilmek amacıyla Moving Block Bootstrap yöntemi kullanıldı.

Deney parametreleri:

| Parametre | Değer |
|---|---:|
| Toplam test turu | 71 |
| Başarısızlık içeren tur | 54 |
| Bootstrap tekrar sayısı | 5000 |
| Güven düzeyi | %95 |
| Random seed | 42 |
| Blok büyüklükleri | 1, 3, 5, 7 |
| Temel analiz blok büyüklüğü | 5 |

Dört makine öğrenmesi modeli, iki deterministik baseline ve dört blok büyüklüğü kullanılarak toplam 32 Bootstrap analizi gerçekleştirildi.

## 3. Bootstrap güven aralığı sonuçları

Beş turluk bloklar kullanılarak elde edilen temel analiz sonuçları:

| Model | Baseline | Ortalama fark (pp) | Alt sınır | Üst sınır |
|---|---|---:|---:|---:|
| Logistic Regression | Last Failure First | +7.8239 | 0.2900 | 15.4834 |
| Logistic Regression | Historical Failure Rate | +0.9898 | -9.3626 | 8.0088 |
| Random Forest | Last Failure First | +12.8738 | 4.4877 | 24.7434 |
| Random Forest | Historical Failure Rate | +6.0397 | -0.3310 | 12.1100 |
| XGBoost | Last Failure First | +4.3158 | -2.2410 | 11.7647 |
| XGBoost | Historical Failure Rate | -2.5183 | -12.2752 | 6.0313 |
| LightGBM | Last Failure First | +5.9280 | -0.4589 | 11.5944 |
| LightGBM | Historical Failure Rate | -0.9061 | -11.1940 | 5.8805 |

Random Forest ve Logistic Regression modellerinin Last Failure First karşısındaki temel analiz güven aralıkları tamamen pozitif değerlerden oluştu.

Historical Failure Rate karşılaştırmalarında ise bütün modellerin güven aralıkları sıfırı içerdi.

Bu nedenle en güçlü test baseline'ı karşısında herhangi bir makine öğrenmesi modelinin üstünlüğünü destekleyen yeterli istatistiksel kanıt elde edilemedi.

Güven aralıklarının sıfırı içermesi yöntemlerin kesin olarak eşit olduğunu göstermemektedir.

## 4. Blok büyüklüğü duyarlılık analizi

Random Forest modelinin Historical Failure Rate karşısındaki performans farkı farklı blok büyüklükleri altında incelendi.

| Blok büyüklüğü | Alt sınır (pp) | Üst sınır (pp) |
|---:|---:|---:|
| 1 | -0.4731 | 13.1432 |
| 3 | -0.4058 | 12.5410 |
| 5 | -0.3310 | 12.1100 |
| 7 | -0.4291 | 12.3571 |

Dört farklı blok büyüklüğünde de güven aralığı sıfırı içerdi.

Random Forest modelinin Historical Failure Rate karşısındaki üstünlüğünün yeterince desteklenmediği sonucu, incelenen blok büyüklüklerinde değişmedi.

Random Forest'ın Last Failure First karşısındaki güven aralıkları ise bütün blok büyüklüklerinde pozitif kaldı.

Logistic Regression ve LightGBM modellerinin Last Failure First karşısındaki güven aralığı yorumlarının blok büyüklüğüne bağlı olarak değişebildiği gözlendi.

## 5. Bootstrap analizinin sınırlamaları

Bootstrap güven aralıkları mevcut test dönemindeki performans farklarının belirsizliğini değerlendirmek amacıyla hesaplandı.

Hesaplanan aralıklar yaklaşık ve keşifsel niteliktedir.

Tek bir endüstriyel veri setinin kullanılması, sınırlı tur sayısı, zamansal bağımlılıklar ve birden fazla karşılaştırma gerçekleştirilmesi dikkate alınmalıdır.

Çoklu karşılaştırmalar için düzeltme uygulanmadı.

Random Forest'ın test sonuçları üzerinden en başarılı model olarak gözlenmesi, bu modele ilişkin üstünlük değerlendirmelerinin keşifsel olarak yorumlanmasını gerektirmektedir.

## 6. Macro ve Micro Recall değerlendirmesi

Önceki deneylerde kullanılan Mean Recall@20% metriği, her başarısızlık içeren turun Recall değerine eşit ağırlık vermektedir.

Bu değerlendirme Macro Recall yaklaşımına karşılık gelmektedir.

Toplam erken başarısızlık tespitlerinin ölçülmesi amacıyla Micro Recall@20% metriği de hesaplandı.

`Micro Recall@20% = İlk %20'de yakalanan toplam başarısızlık / Toplam başarısızlık`

Bu yaklaşımda her başarısız test kaydı eşit ağırlığa sahiptir.

Bağımsız test döneminde toplam 266 başarısız test kaydı bulunmaktadır.

## 7. Toplam erken başarısızlık tespit sonuçları

| Yöntem | Yakalanan | İlk %20 dışında kalan | Micro Recall@20% |
|---|---:|---:|---:|
| Oracle | 178 | 88 | 0.669173 |
| Logistic Regression | 132 | 134 | 0.496241 |
| Historical Failure Rate | 130 | 136 | 0.488722 |
| Random Forest | 129 | 137 | 0.484962 |
| Last Failure First | 125 | 141 | 0.469925 |
| XGBoost | 120 | 146 | 0.451128 |
| LightGBM | 119 | 147 | 0.447368 |
| Random Prioritization | 56.8 | 209.2 | 0.213534 |

Random Prioritization sonuçları beş farklı rastgele sıralamanın ortalamasıdır.

Macro Recall metriğinde en başarılı uygulanabilir yöntem olan Random Forest, Micro Recall değerlendirmesinde aynı üstünlüğü sağlayamadı.

Toplam erken başarısızlık tespitinde en başarılı makine öğrenmesi modeli Logistic Regression oldu.

## 8. Historical Failure Rate karşısındaki tespit farkları

| Yöntem | Ek erken başarısızlık tespiti |
|---|---:|
| Oracle | +48 |
| Logistic Regression | +2 |
| Historical Failure Rate | 0 |
| Random Forest | -1 |
| Last Failure First | -5 |
| XGBoost | -10 |
| LightGBM | -11 |
| Random Prioritization | -73.2 |

Logistic Regression, Historical Failure Rate yöntemine göre iki ek başarısız test yakaladı.

Random Forest ise daha yüksek Macro Recall performansına rağmen bir başarısız test daha az yakaladı.

Bu sonuç, yöntemlerin performans değerlendirmesinde kullanılan metriklerin operasyonel hedeflerle uyumlu olması gerektiğini göstermektedir.

Yakalanan başarısız test kayıtları benzersiz yazılım hataları olarak değerlendirilmedi.

## 9. Duration veri kalitesi

Duration sütununun tahmini süre analizlerinde kullanılabilirliği incelendi.

| Kontrol | Sonuç |
|---|---:|
| Toplam kayıt | 22260 |
| Eksik veya geçersiz değer | 0 |
| Sonsuz değer | 0 |
| Sıfır değer | 0 |
| Negatif değer | 0 |
| Benzersiz süre değeri | 89 |

Genel dağılım:

| İstatistik | Değer |
|---|---:|
| Minimum | 1000 |
| Birinci çeyrek | 10485 |
| Medyan | 25736 |
| Ortalama | 25279.682794 |
| Üçüncü çeyrek | 39443 |
| Maksimum | 475631 |

Duration sütunundaki bütün değerlerin sonlu ve pozitif olduğu doğrulandı.

Bununla birlikte veri kalitesi kontrolleri, sütunun gerçekleşmiş çalışma süresini temsil ettiğini veya ölçüm biriminin doğruluğunu kanıtlamamaktadır.

Duration değerleri yaklaşık test çalışma süreleri olarak değerlendirildi.

## 10. Dönemlere göre Duration dağılımı

| Veri bölümü | Kayıt | Minimum | Medyan | Ortalama | Maksimum |
|---|---:|---:|---:|---:|---:|
| Train | 12606 | 1000 | 25736 | 25262.0916 | 475631 |
| Validation | 4751 | 1000 | 24265 | 24794.6468 | 475631 |
| Test | 4903 | 1000 | 25736 | 25794.9103 | 126187 |

Test bölümündeki Duration değerleri tahmini süre simülasyonu için belirlenen sayısal geçerlilik koşullarını sağladı.

## 11. Estimated Time to First Failure

Testlerin ilk başarısızlık sonucuna ulaşılana kadar tükettiği tahmini çalışma süresini değerlendirmek amacıyla `evaluate_estimated_first_failure()` fonksiyonu oluşturuldu.

Her tur için ilk başarısız testin tamamlanmasına kadar olan Duration değerlerinin toplamı, turun toplam Duration değerine bölündü.

Başarısızlık içeren 54 turun ortalaması hesaplandı.

Simülasyonda aşağıdaki varsayımlar kullanıldı:

- Testler sıralı olarak çalıştırılmaktadır.
- Test sonuçları çalıştırma tamamlandığında öğrenilmektedir.
- Paralel test çalıştırma ve ek bekleme süreleri bulunmamaktadır.
- Duration değerleri yaklaşık çalışma sürelerini temsil etmektedir.

Mevcut Oracle sıralaması süre açısından optimal olmayı garanti etmediğinden bu karşılaştırmaya dahil edilmedi.

## 12. Tahmini süre karşılaştırması

| Yöntem | İlk başarısızlığa kadar geçen tahmini süre oranı (%) |
|---|---:|
| Random Forest | 10.6329 |
| Historical Failure Rate | 13.2039 |
| Logistic Regression | 15.7776 |
| XGBoost | 15.9326 |
| LightGBM | 16.8981 |
| Last Failure First | 18.3354 |
| Random Prioritization | 39.3372 |

Random Forest en düşük ortalama tahmini süre oranını sağladı.

Historical Failure Rate karşısında yaklaşık 2,57 yüzde puanlık, göreli olarak %19,47'lik azalma elde edildi.

Bu sonuç tahmini ve normalize edilmiş süre oranına dayanmaktadır.

Gerçek çalışma süresi, toplam CI süresi veya ekonomik maliyet tasarrufu olarak yorumlanmadı.

## 13. Birleşik deney sonuçları

| Yöntem | Macro Recall@20% | Micro Recall@20% | İlk başarısızlık sırası | Erken tespit |
|---|---:|---:|---:|---:|
| Oracle | 0.966009 | 0.669173 | 1.0000 | 178 |
| Random Forest | 0.847762 | 0.484962 | 2.8519 | 129 |
| Logistic Regression | 0.797263 | 0.496241 | 6.5000 | 132 |
| Historical Failure Rate | 0.787365 | 0.488722 | 4.0556 | 130 |
| LightGBM | 0.778304 | 0.447368 | 7.4074 | 119 |
| XGBoost | 0.762182 | 0.451128 | 7.2593 | 120 |
| Last Failure First | 0.719024 | 0.469925 | 8.4815 | 125 |
| Random Prioritization | 0.222209 | 0.213534 | 25.6593 | 56.8 |

Random Forest tur bazlı Recall, ilk başarısızlık sırası ve tahmini süre değerlendirmelerinde en başarılı uygulanabilir yöntem oldu.

Logistic Regression toplam erken başarısızlık tespitinde en yüksek makine öğrenmesi performansını gösterdi.

Historical Failure Rate yöntemi farklı değerlendirme metriklerinde rekabetçi performans sağladı.

## 14. Deney sonuçlarının dışa aktarılması

Notebook içerisinde elde edilen deney sonuçları `results/` klasörüne CSV formatında kaydedildi.

| Dosya | İçerik |
|---|---|
| final_test_metrics.csv | Birleşik nihai performans sonuçları |
| bootstrap_results.csv | 32 Bootstrap analizi ve güven aralıkları |
| paired_comparisons.csv | Sekiz tur bazlı model-baseline karşılaştırması |
| temporal_distribution.csv | Train, validation ve test dağılımları |

Sonuç dosyaları akademik raporlama ve geliştirilecek kullanıcı arayüzünde kullanılmak üzere oluşturuldu.

Ham ve işlenmiş eğitim verileri sonuç dosyalarından ayrı tutuldu.

## 15. Doğrulama kontrolleri

Analiz sürecinde aşağıdaki kontroller gerçekleştirildi:

- Bootstrap fonksiyonunun sabit değerli örnek veri üzerinde doğrulanması.
- Toplam 32 Bootstrap analizinin tamamlanması.
- Her analiz için 5000 geçerli örneklemin oluşturulması.
- Güven aralığı sınırlarının tutarlılığı.
- Bootstrap ortalama farklarının önceki tur bazlı sonuçlarla uyumu.
- Toplam başarısızlık sayısının bütün yöntemlerde 266 olması.
- Micro Recall değerlerinin geçerli aralıkta bulunması.
- Erken yakalanan ve ilk dilim dışında kalan başarısızlıkların toplamının doğrulanması.
- Hiçbir yöntemin Oracle tespit sayısını aşmaması.
- Tahmini süre fonksiyonunun örnek veri üzerinde doğrulanması.
- Süre değerlendirmelerinde aynı 54 turun kullanılması.
- Tahmini süre oranlarının geçerli aralıklarda bulunması.

Notebook içerisindeki doğrulama kontrolleri hata üretmeden tamamlandı.

## 16. Mühendislik değerlendirmesi

Makine öğrenmesi modellerinin rastgele önceliklendirmeye göre belirgin avantaj sağladığı gözlendi.

Bununla birlikte güçlü geçmiş tabanlı baseline yöntemleri karşısındaki avantaj kullanılan metriğe ve veri dönemine bağlı olarak değişmektedir.

Random Forest modelinin Macro Recall performansı yüksek olmasına rağmen Historical Failure Rate karşısındaki güven aralığı sıfırı içermektedir.

Micro Recall değerlendirmesinde makine öğrenmesi modellerinin toplam erken başarısızlık tespitlerine sağladığı katkı sınırlı kalmıştır.

Validation üzerinden seçilen XGBoost modeli, bağımsız test döneminde Historical Failure Rate yöntemini geçememiştir.

Mevcut bulgular makine öğrenmesi tabanlı önceliklendirme yöntemlerinin araştırılmaya değer olduğunu, ancak üretim ortamında kullanılmalarının ekonomik ve operasyonel açıdan henüz yeterince gerekçelendirilmediğini göstermektedir.

Düşük karmaşıklıklı geçmiş tabanlı yöntemler, mevcut deney sonuçları doğrultusunda güçlü bir başlangıç alternatifi olarak değerlendirilmektedir.

## 17. Model seçim kararının korunması

Bağımsız test verisi kullanılmadan önce seçilen XGB-8F-D5-W5 konfigürasyonu deneysel aday model olarak korundu.

Random Forest'ın bağımsız test döneminde daha başarılı olması nedeniyle geriye dönük model seçimi veya hiperparametre optimizasyonu gerçekleştirilmedi.

Bu yaklaşım bağımsız test değerlendirmesinin metodolojik bütünlüğünü korumak amacıyla uygulandı.

Random Forest'ın potansiyel üstünlüğünün yeni bağımsız veri dönemlerinde araştırılması gelecekteki çalışmalara bırakıldı.

## 18. Sonraki adımlar

- Notebook içerisindeki işlemlerin yeniden kullanılabilir Python modüllerine taşınması.
- Veri okuma ve giriş şeması doğrulama altyapısının oluşturulması.
- Zamansal Feature Engineering pipeline geliştirilmesi.
- Sabitlenen model konfigürasyonuyla eğitim ve model kaydetme altyapısının oluşturulması.
- Risk skoru üretimi ve test önceliklendirme modüllerinin geliştirilmesi.
- Veri sızıntısı ve fonksiyon doğruluğu için otomatik testlerin hazırlanması.
- Streamlit kullanıcı arayüzünün geliştirilmesi.
- Deney sonuçlarının akademik rapor ve proje dokümantasyonuna aktarılması.

## 19. Sonuç

Makine öğrenmesi tabanlı test önceliklendirme yöntemleri; teorik maksimum performans, farklı test bütçeleri, toplam erken başarısızlık tespiti, ilk başarısızlık sırası, istatistiksel güvenilirlik ve tahmini süre açısından değerlendirildi.

Random Forest bazı değerlendirme metriklerinde güçlü performans sağladı. Ancak makine öğrenmesi modellerinin en güçlü geçmiş tabanlı baseline karşısındaki üstünlüğü yeterli istatistiksel ve operasyonel kanıtla desteklenemedi.

Deney sonuçları kayıt altına alındı ve deneysel analiz aşaması tamamlandı.

Projenin sonraki aşamasında geliştirilen yöntemlerin yeniden kullanılabilir, test edilebilir ve kullanıcı tarafından çalıştırılabilir bir yazılım sistemine dönüştürülmesi hedeflenmektedir.