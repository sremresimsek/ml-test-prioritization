# 9. Gün — Independent Test Evaluation and Oracle Prioritization

**Tarih:** 6 Aralık 2026  
**Çalışma:** `notebooks/05_final_evaluation.ipynb`

## 1. Amaç

Model geliştirme ve hiperparametre optimizasyonu aşamalarında belirlenen konfigürasyonların bağımsız kronolojik test verisi üzerinde değerlendirilmesi.

Makine öğrenmesi modellerinin baseline yöntemleriyle karşılaştırılması, zamansal genelleme performanslarının incelenmesi ve teorik olarak ulaşılabilir maksimum test önceliklendirme performansının hesaplanması hedeflendi.

## 2. Veri bölümleri

Önceki günlerde belirlenen kronolojik veri ayrımı korundu.

| Veri bölümü | Cycle aralığı | Örnek sayısı |
|---|---|---:|
| Train | 1–211 | 12.606 |
| Validation | 212–281 | 4.751 |
| Test | 282–352 | 4.903 |
| Toplam | 1–352 | 22.260 |

Model konfigürasyonları bağımsız test değerlendirmesi öncesinde sabitlendi.

Modeller yalnızca eğitim verisi üzerinde yeniden eğitildi. Validation ve test verileri model eğitimine dahil edilmedi.

## 3. Model konfigürasyonları

Sekizinci gün gerçekleştirilen 32 optimizasyon deneyinden elde edilen en başarılı konfigürasyonlar kullanıldı.

| Model | Deney kimliği | Özellik sayısı |
|---|---|---:|
| Logistic Regression | LR-8F-C0.01 | 8 |
| Random Forest | RF-9F-D6-L20 | 9 |
| XGBoost | XGB-8F-D5-W5 | 8 |
| LightGBM | LGBM-8F-D3-L7 | 8 |

Validation Mean Recall@20% metriğine göre belirlenen XGBoost, nihai aday model olarak korundu.

## 4. Kullanılan kütüphane sürümleri

| Kütüphane | Sürüm |
|---|---|
| Scikit-learn | 1.7.0 |
| XGBoost | 3.4.1 |
| LightGBM | 4.7.0 |

Kütüphane sürümleri deneylerin yeniden üretilebilirliği amacıyla kayıt altına alındı.

## 5. Değerlendirme altyapısı

Bağımsız değerlendirme işlemleri için `05_final_evaluation.ipynb` notebook'u oluşturuldu.

Önceki deneylerde kullanılan Mean Recall@20% ve Average Precision metrikleri korundu.

Test sıralama işlemlerinin ortak bir yapı üzerinden gerçekleştirilmesi amacıyla `rank_tests()` fonksiyonu geliştirildi.

Fonksiyon aşağıdaki işlemleri gerçekleştirmektedir:

- Risk skorlarının ilgili test kayıtlarına atanması.
- Testlerin her tur içerisinde azalan risk skoruna göre sıralanması.
- Eşit risk skorlarında test kimliğinin sıralama kriteri olarak kullanılması.
- Her test için priority_rank değerinin oluşturulması.

Mean Recall@20% metriğinde ilk %20'lik test dilimi yukarı yuvarlanarak hesaplandı. Başarısızlık içermeyen turlar ortalama hesabına dahil edilmedi.

## 6. Yeniden üretilebilirlik kontrolü

Dört model sabitlenen konfigürasyonlarla yeniden eğitildi ve önceki validation sonuçları yeniden üretildi.

| Model | Validation AP | Validation Recall@20% |
|---|---:|---:|
| Logistic Regression | 0.672342 | 0.623200 |
| Random Forest | 0.678106 | 0.615087 |
| XGBoost | 0.648334 | 0.626905 |
| LightGBM | 0.671918 | 0.624897 |

Önceki deney sonuçlarıyla tutarlılık kontrolleri başarılı oldu.

## 7. Bağımsız test değerlendirmesi

Dört modelin bağımsız test bölümü üzerindeki performansları hesaplandı.

| Model | Test AP | Test Recall@20% |
|---|---:|---:|
| Random Forest | 0.383951 | 0.847762 |
| Logistic Regression | 0.427413 | 0.797263 |
| LightGBM | 0.409644 | 0.778304 |
| XGBoost | 0.314246 | 0.762182 |

Bağımsız test bölümünde en yüksek Mean Recall@20% performansı Random Forest modeliyle elde edildi.

Average Precision metriğinde ise Logistic Regression en yüksek performansı gösterdi.

Validation aşamasında en başarılı model olan XGBoost, test aşamasında dört makine öğrenmesi modeli arasında en düşük Mean Recall@20% değerini elde etti.

## 8. Baseline değerlendirmesi

Üç baseline yöntemi aynı bağımsız test bölümü üzerinde değerlendirildi.

| Yöntem | Test Recall@20% |
|---|---:|
| Historical Failure Rate | 0.787365 |
| Last Failure First | 0.719024 |
| Random Prioritization | 0.222209 |

Random Prioritization yöntemi 42, 43, 44, 45 ve 46 seed değerleriyle beş kez çalıştırıldı.

- Ortalama Recall@20%: 0.222209
- Standart sapma: 0.026297

Validation döneminde en güçlü baseline olan Last Failure First yönteminin yerini test döneminde Historical Failure Rate aldı.

Bu sonuç, basit önceliklendirme yöntemlerinin performanslarının da zaman içerisinde değişebildiğini göstermektedir.

## 9. Oracle Prioritization

Teorik olarak ulaşılabilir maksimum Recall@20% performansını belirlemek amacıyla Oracle Prioritization yöntemi oluşturuldu.

Oracle yöntemi gerçekleşmiş test sonuçlarını kullanarak bütün başarısız testleri öncelikli sıralara yerleştirmektedir.

Her tur için teorik maksimum performans aşağıdaki formülle hesaplandı:

`Recall_max = min(ceil(0.20 × N), F) / F`

Burada:

- N: Tur içerisindeki toplam test sayısı.
- F: Tur içerisindeki başarısız test sayısı.

Oracle sıralamasıyla elde edilen sonuçların matematiksel üst sınırla uyumlu olduğu doğrulandı.

| Ölçüm | Sonuç |
|---|---:|
| Oracle Mean Recall@20% | 0.966009 |
| Toplam test turu | 71 |
| Değerlendirilen tur | 54 |
| Başarısızlık içermeyen tur | 17 |

Oracle yalnızca teorik karşılaştırma amacıyla kullanıldı. Gerçek sistemde uygulanabilecek bir tahmin yöntemi olarak değerlendirilmedi.

## 10. Genel performans karşılaştırması

| Yöntem | Mean Recall@20% | Oracle Attainment |
|---|---:|---:|
| Oracle | 0.966009 | %100.00 |
| Random Forest | 0.847762 | %87.76 |
| Logistic Regression | 0.797263 | %82.53 |
| Historical Failure Rate | 0.787365 | %81.51 |
| LightGBM | 0.778304 | %80.57 |
| XGBoost | 0.762182 | %78.90 |
| Last Failure First | 0.719024 | %74.43 |
| Random Prioritization | 0.222209 | %23.00 |

Oracle Attainment değeri, yöntemin ortalama Recall@20% performansının teorik maksimum ortalama performansa oranı olarak hesaplandı.

Random Forest, ulaşılabilir teorik maksimum ortalama performansın yaklaşık %87,76'sına ulaştı.

## 11. En güçlü baseline ile karşılaştırma

Bağımsız test bölümünde en yüksek performansı gösteren baseline, Historical Failure Rate yöntemi oldu.

| Model | Recall@20% | Historical Failure Rate'e göre fark |
|---|---:|---:|
| Random Forest | 0.847762 | +6.04 pp |
| Logistic Regression | 0.797263 | +0.99 pp |
| LightGBM | 0.778304 | -0.91 pp |
| XGBoost | 0.762182 | -2.52 pp |

Random Forest ve Logistic Regression, test dönemindeki en güçlü baseline yöntemini geçti.

LightGBM ve XGBoost ise bu baseline yönteminin gerisinde kaldı.

Notebook içerisindeki Last Failure First referanslı karşılaştırma da korundu. XGBoost bu yönteme göre 4,32 yüzde puanlık avantaj sağladı.

## 12. Validation ve test performanslarının karşılaştırılması

| Model | Validation Recall@20% | Test Recall@20% | Fark |
|---|---:|---:|---:|
| Logistic Regression | 0.623200 | 0.797263 | +17.41 pp |
| Random Forest | 0.615087 | 0.847762 | +23.27 pp |
| XGBoost | 0.626905 | 0.762182 | +13.53 pp |
| LightGBM | 0.624897 | 0.778304 | +15.34 pp |

Bütün modellerin Mean Recall@20% performansı test döneminde yükseldi.

Ancak modeller yeniden optimize edilmediğinden bu artış doğrudan model iyileştirmesi olarak değerlendirilmedi. Veri dönemleri arasındaki farklılıkların performansa etkisinin araştırılması gerekmektedir.

Average Precision sonuçlarında ise ters yönde bir değişim gözlendi.

| Model | Validation AP | Test AP | Fark |
|---|---:|---:|---:|
| Logistic Regression | 0.672342 | 0.427413 | -24.49 pp |
| Random Forest | 0.678106 | 0.383951 | -29.42 pp |
| XGBoost | 0.648334 | 0.314246 | -33.41 pp |
| LightGBM | 0.671918 | 0.409644 | -26.23 pp |

Average Precision genel risk sıralamasını, Mean Recall@20% ise tur bazlı erken başarısızlık tespit performansını ölçmektedir.

İki metriğin farklı yönde değişmesi, hedef değişken dağılımı ve tur bazlı model davranışlarının daha detaylı incelenmesini gerektirmektedir.

## 13. Seçilen aday modelin değerlendirilmesi

| Model bilgisi | Sonuç |
|---|---|
| Model | XGBoost |
| Deney kimliği | XGB-8F-D5-W5 |
| Validation Recall@20% | 0.626905 |
| Test Recall@20% | 0.762182 |
| Test AP | 0.314246 |
| Last Failure First'e göre fark | +4.32 pp |
| Historical Failure Rate'e göre fark | -2.52 pp |
| Oracle Attainment | %78.90 |

XGBoost bağımsız test döneminde Last Failure First yöntemini geçmesine rağmen Historical Failure Rate yönteminin gerisinde kaldı.

Random Forest daha yüksek test performansı göstermiş olsa da bağımsız test verisi üzerinden yeniden model seçimi yapılmadı.

XGBoost, validation sonuçları üzerinden önceden belirlenen aday model olarak korundu.

## 14. Doğrulama kontrolleri

Değerlendirme sürecinde aşağıdaki kontroller gerçekleştirildi:

- Kronolojik veri bölümlerinin tutarlılığı.
- Eğitim, validation ve test örnek sayılarının doğruluğu.
- Test kayıtlarının benzersizliği.
- Model girdilerinin sonlu değerlerden oluşması.
- Önceki validation sonuçlarının yeniden üretilmesi.
- Recall hesaplama fonksiyonunun örnek veri üzerinde doğrulanması.
- Bütün yöntemlerin aynı başarısızlık içeren turlar üzerinde değerlendirilmesi.
- Model ve baseline sıralamalarının kayıt bütünlüğü.
- Risk skorlarının doğru sıralanması.
- Oracle sonuçlarının matematiksel üst sınırla uyumlu olması.
- Hiçbir yöntemin tur bazlı Oracle performansını aşmaması.
- Metriklerin geçerli aralıklarda bulunması.

Notebook içerisindeki doğrulama kontrolleri hata üretmeden tamamlandı.

## 15. Genel bulgular

Bağımsız test değerlendirmesi sonucunda aşağıdaki bulgular elde edildi:

- Validation aşamasındaki model başarı sıralaması test döneminde değişti.
- Random Forest en yüksek test önceliklendirme performansını sağladı.
- Historical Failure Rate güçlü ve düşük karmaşıklığa sahip bir alternatif olarak öne çıktı.
- Bütün makine öğrenmesi modelleri rastgele önceliklendirme yönteminden daha başarılı oldu.
- Bütün makine öğrenmesi modelleri en güçlü test baseline'ını geçemedi.
- Ortalama Recall@20% ile Average Precision metrikleri farklı yönlerde değişti.
- Model karmaşıklığının artması her zaman daha yüksek performans sağlamadı.

## 16. Sınırlamalar ve mühendislik değerlendirmesi

Random Forest modelinin en güçlü test baseline'ına göre yaklaşık 6,04 yüzde puanlık performans avantajı sağladığı gözlendi. Ancak bu farkın istatistiksel güvenilirliği henüz değerlendirilmedi.

Validation sonuçları üzerinden seçilen XGBoost modelinin en güçlü test baseline'ından daha düşük performans göstermesi, makine öğrenmesi kullanımının her veri döneminde avantaj sağlamayabileceğini ortaya koydu.

Model geliştirme, özellik üretimi, bakım ve izleme maliyetleri dikkate alındığında makine öğrenmesinin ticari kullanım açısından yeterli ekonomik faydayı sağladığı henüz kanıtlanmamıştır.

Mevcut değerlendirme testlerin erken sıralanmasına dayanmaktadır. Toplam test süresinde azalma veya gerçek işletme maliyetlerinde tasarruf sağlandığı sonucuna varılmamıştır.

Test sonuçlarına göre yeni hiperparametre optimizasyonu veya model seçimi yapılmayacaktır.

## 17. Sonraki adımlar

- Train, validation ve test dönemlerindeki başarısızlık dağılımlarının karşılaştırılması.
- Tur bazlı performans farklılıklarının incelenmesi.
- Recall@10% ve Recall@30% değerlendirmeleri.
- İlk başarısız testin tespit sırasının ölçülmesi.
- Model ve baseline performans farklarının güvenilirlik analizi.
- Süre bilgisinin uygunluğunun değerlendirilmesi.
- Model başarısızlıklarının hata analizi.
- Modüler makine öğrenmesi sistemi geliştirme aşamasına geçilmesi.

## 18. Sonuç

Dört makine öğrenmesi modeli, üç baseline yöntemi ve bir teorik üst sınır referansı bağımsız test verisi üzerinde karşılaştırıldı.

En yüksek test Mean Recall@20% performansı 0.847762 ile Random Forest modelinde elde edildi. Teorik maksimum ortalama performans ise 0.966009 olarak hesaplandı.

Makine öğrenmesi yöntemlerinin test önceliklendirme probleminde potansiyel fayda sağlayabileceği gözlendi. Bununla birlikte güçlü geçmiş tabanlı sıralama yöntemleri karşısındaki avantajın tutarlılığı ve operasyonel değeri henüz kesinleştirilmedi.

Bağımsız test değerlendirmesi tamamlandı. Sonraki aşamada mevcut sonuçların detaylı analizi gerçekleştirilecektir.