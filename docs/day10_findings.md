# 10. Gün — Performance Analysis and Error Analysis

**Tarih:** 9 Aralık 2026  
**Çalışma:** `notebooks/05_final_evaluation.ipynb`

## 1. Amaç

Bağımsız test değerlendirmesinde elde edilen sonuçların detaylı olarak incelenmesi, zamansal veri dağılımlarının karşılaştırılması ve modellerin farklı test bütçeleri altındaki performanslarının değerlendirilmesi.

Model ve baseline yöntemleri arasındaki performans farklılıklarının tur ve test kaydı seviyesinde araştırılması hedeflendi.

Yeni model eğitimi veya hiperparametre optimizasyonu gerçekleştirilmedi.

## 2. Temporal Distribution Analysis

Train, validation ve test dönemlerindeki hedef değişken dağılımları karşılaştırıldı.

| Veri bölümü | Toplam test | Başarılı | Başarısız | Başarısızlık oranı |
|---|---:|---:|---:|---:|
| Train | 12606 | 10848 | 1758 | %13.95 |
| Validation | 4751 | 3507 | 1244 | %26.18 |
| Test | 4903 | 4637 | 266 | %5.43 |

Tur bazlı dağılımlar:

| Veri bölümü | Toplam tur | Başarısızlık içeren | Başarısızlık içermeyen |
|---|---:|---:|---:|
| Train | 211 | 126 | 85 |
| Validation | 70 | 68 | 2 |
| Test | 71 | 54 | 17 |

Test dönemindeki başarısızlık oranının validation dönemine göre belirgin biçimde düşük olduğu gözlendi.

Bu durum hedef değişken dağılımının zaman içerisinde değiştiğini göstermektedir.

Başarısızlık oranındaki değişim, test dönemindeki Average Precision düşüşüne ve Recall@20% artışına katkıda bulunabilecek bir faktör olarak değerlendirildi.

## 3. Dönemlere göre Oracle performansı

Her veri bölümü için teorik maksimum Mean Recall@20% performansı hesaplandı.

| Veri bölümü | Oracle Recall@20% | Değerlendirilen tur |
|---|---:|---:|
| Train | 0.825882 | 126 |
| Validation | 0.780754 | 68 |
| Test | 0.966009 | 54 |

Test döneminde ulaşılabilir teorik maksimum performansın validation dönemine göre daha yüksek olduğu görüldü.

Dolayısıyla modellerin test dönemindeki Recall artışı doğrudan model kalitesindeki iyileşme olarak yorumlanmadı.

Test döneminin başarısızlık dağılımı, ilk %20'lik test diliminde daha yüksek Recall değerlerine ulaşılabilmesine olanak sağlamaktadır.

## 4. Farklı test bütçelerinde değerlendirme

Mevcut Recall@20% fonksiyonunun farklı test bütçelerini desteklemesi amacıyla `evaluate_recall_at_k()` fonksiyonu oluşturuldu.

Fonksiyon, toplam test sayısının belirtilen oranını yukarı yuvarlayarak değerlendirme dilimini belirlemektedir.

Aşağıdaki test bütçeleri kullanıldı:

- Recall@10%
- Recall@20%
- Recall@30%

Mevcut test sıralamaları değiştirilmedi.

Dört makine öğrenmesi modeli, iki deterministik baseline, beş farklı seed ile oluşturulan rastgele sıralamalar ve Oracle olmak üzere toplam 12 sıralama değerlendirildi.

Rastgele sıralama sonuçlarının ortalaması alınarak sekiz yöntem karşılaştırıldı.

## 5. Test bütçesi karşılaştırma sonuçları

| Yöntem | Recall@10% | Recall@20% | Recall@30% |
|---|---:|---:|---:|
| Oracle | 0.930843 | 0.966009 | 0.980374 |
| Random Forest | 0.794798 | 0.847762 | 0.865037 |
| Logistic Regression | 0.751717 | 0.797263 | 0.805419 |
| LightGBM | 0.755582 | 0.778304 | 0.791621 |
| XGBoost | 0.740005 | 0.762182 | 0.786537 |
| Historical Failure Rate | 0.749073 | 0.787365 | 0.836229 |
| Last Failure First | 0.655364 | 0.719024 | 0.730743 |
| Random Prioritization | 0.151908 | 0.222209 | 0.332416 |

Random Forest değerlendirilen üç test bütçesinde de en yüksek uygulanabilir önceliklendirme performansını gösterdi.

Historical Failure Rate yöntemi özellikle %30'luk test bütçesinde güçlü performans sağladı.

XGBoost üç test bütçesinde de Historical Failure Rate yönteminin gerisinde kaldı.

Bütün yöntemlerde test bütçesi arttıkça Recall performansının azalmadığı doğrulandı.

## 6. First Failure Rank değerlendirmesi

Yöntemlerin ilk başarısız testi ne kadar erken sıraladığını belirlemek amacıyla `evaluate_first_failure()` fonksiyonu oluşturuldu.

İki farklı ölçüm kullanıldı:

- Mean First Failure Rank
- Mean Normalized Rank

Normalized Rank, ilk başarısızlık sırasının ilgili turdaki toplam test sayısına bölünmesiyle hesaplandı.

Başarısızlık içermeyen turlar değerlendirmeye dahil edilmedi.

Her yöntem için başarısızlık içeren 54 test turu değerlendirildi.

## 7. İlk başarısızlık tespit sonuçları

| Yöntem | Ortalama ilk başarısızlık sırası | Ortalama normalize sıra (%) |
|---|---:|---:|
| Oracle | 1.0000 | 7.4284 |
| Random Forest | 2.8519 | 10.1730 |
| Historical Failure Rate | 4.0556 | 11.2770 |
| Logistic Regression | 6.5000 | 14.3178 |
| XGBoost | 7.2593 | 15.6370 |
| LightGBM | 7.4074 | 15.8520 |
| Last Failure First | 8.4815 | 17.9102 |
| Random Prioritization | 25.6593 | 38.9623 |

Random Forest, Oracle dışındaki yöntemler arasında ilk başarısızlığı en erken sıraya yerleştiren yöntem oldu.

Historical Failure Rate, diğer üç makine öğrenmesi modelinden daha başarılı ilk başarısızlık sıralaması sağladı.

Oracle yönteminin normalize sıra değerinin sıfır olmamasının nedeni sıralamanın 1'den başlaması ve tur uzunluklarının farklılık göstermesidir.

Bu değerlendirme test sırasına dayanmaktadır. Gerçek çalışma süresi üzerinden zaman tasarrufu hesaplanmamıştır.

## 8. Per-Cycle Performance Comparison

Model ve baseline yöntemlerinin aynı test turları üzerindeki Recall@20% değerleri karşılaştırıldı.

Her karşılaştırma için aşağıdaki değerler hesaplandı:

- Wins: Modelin baseline'dan daha başarılı olduğu turlar.
- Losses: Modelin baseline'dan daha düşük performans gösterdiği turlar.
- Ties: Model ve baseline performanslarının eşit olduğu turlar.
- Mean Difference: Ortalama performans farkı.
- Median Difference: Medyan performans farkı.

Dört model ve iki deterministik baseline için toplam sekiz eşleştirilmiş karşılaştırma gerçekleştirildi.

## 9. Tur bazlı karşılaştırma sonuçları

| Model | Baseline | Wins | Losses | Ties | Ortalama fark (pp) |
|---|---|---:|---:|---:|---:|
| Logistic Regression | Last Failure First | 9 | 3 | 42 | +7.8239 |
| Logistic Regression | Historical Failure Rate | 11 | 7 | 36 | +0.9898 |
| Random Forest | Last Failure First | 12 | 3 | 39 | +12.8738 |
| Random Forest | Historical Failure Rate | 9 | 4 | 41 | +6.0397 |
| XGBoost | Last Failure First | 8 | 5 | 41 | +4.3158 |
| XGBoost | Historical Failure Rate | 10 | 9 | 35 | -2.5183 |
| LightGBM | Last Failure First | 7 | 5 | 42 | +5.9280 |
| LightGBM | Historical Failure Rate | 10 | 8 | 36 | -0.9061 |

Bütün karşılaştırmalarda medyan performans farkı sıfır olarak hesaplandı.

Random Forest ve Historical Failure Rate karşılaştırmasında 54 turun 41'inde eşit performans elde edildi.

Random Forest dokuz turda daha başarılı, dört turda ise daha düşük performans gösterdi.

XGBoost, Historical Failure Rate yöntemine karşı daha fazla tur kazanmasına rağmen ortalama performansta geride kaldı. Bu durum kaybedilen turlardaki performans farklarının büyüklüğünün de önemli olduğunu göstermektedir.

Ortalama performans avantajlarının istatistiksel güvenilirliği henüz değerlendirilmedi.

## 10. XGBoost hata analizi

XGBoost'un Historical Failure Rate yöntemine göre en düşük performans gösterdiği beş tur belirlendi.

| Cycle | Toplam test | Başarısız test | XGBoost | Historical Failure Rate | Fark |
|---:|---:|---:|---:|---:|---:|
| 309 | 81 | 1 | 0.000000 | 1.000000 | -1.000000 |
| 308 | 79 | 1 | 0.000000 | 1.000000 | -1.000000 |
| 351 | 82 | 1 | 0.000000 | 1.000000 | -1.000000 |
| 348 | 82 | 3 | 0.000000 | 0.666667 | -0.666667 |
| 328 | 56 | 14 | 0.000000 | 0.571429 | -0.571429 |

XGBoost bu beş turda ilk %20'lik test diliminde hiçbir başarısızlığı yakalayamadı.

Özellikle yalnızca bir başarısızlık içeren turlarda ilgili testin kaçırılması, Recall değerinin sıfıra düşmesine neden oldu.

## 11. Test kaydı seviyesinde hata analizi

309. turdaki başarısız test kaydı detaylı olarak incelendi.

| Özellik | Değer |
|---|---:|
| Cycle | 309 |
| Test Name | 120375 |
| Toplam test sayısı | 81 |
| Geçmiş başarısızlık oranı | 0.702381 |
| Son 5 çalıştırmadaki başarısızlık oranı | 0.200000 |
| Ardışık başarısızlık sayısı | 0 |
| XGBoost risk skoru | 0.046749 |
| XGBoost sıralaması | 77 |
| Historical Failure Rate sıralaması | 1 |

İlgili test uzun vadede yüksek başarısızlık oranına sahip olmasına rağmen yakın dönem performansında daha düşük başarısızlık oranı göstermektedir.

XGBoost ilgili testi düşük riskli olarak değerlendirirken Historical Failure Rate yöntemi geçmiş başarısızlık oranından dolayı ilk sıraya yerleştirdi.

Yakın dönem ve uzun dönem test geçmişleri arasındaki farklılığın model davranışına katkıda bulunmuş olabileceği değerlendirildi.

Ancak özellik değerleri üzerinden model kararının kesin nedeni belirlenmedi.

## 12. Random Forest avantaj analizi

Random Forest'ın Historical Failure Rate yöntemine göre en yüksek performans avantajı sağladığı beş tur incelendi.

| Cycle | Toplam test | Başarısız test | Random Forest | Historical Failure Rate | Fark |
|---:|---:|---:|---:|---:|---:|
| 311 | 81 | 1 | 1.000000 | 0.000000 | +1.000000 |
| 343 | 81 | 2 | 1.000000 | 0.000000 | +1.000000 |
| 352 | 85 | 2 | 1.000000 | 0.500000 | +0.500000 |
| 296 | 81 | 2 | 1.000000 | 0.500000 | +0.500000 |
| 325 | 81 | 15 | 1.000000 | 0.600000 | +0.400000 |

Random Forest bu beş turda bütün başarısız testleri ilk %20'lik dilimde yakaladı.

Özellikle 311 ve 343. turlarda Historical Failure Rate hiçbir başarısızlığı yakalayamazken Random Forest tam Recall performansı sağladı.

Bu sonuçlar makine öğrenmesi modelinin bazı turlarda basit geçmiş tabanlı yöntemlere göre önemli avantaj sağlayabildiğini göstermektedir.

## 13. Görselleştirme

Analiz sürecinde aşağıdaki grafikler oluşturuldu:

- Train, validation ve test başarısızlık oranları.
- Farklı test bütçelerindeki Recall performansları.
- XGBoost ve Historical Failure Rate tur bazlı performans farkları.
- Random Forest ve Historical Failure Rate tur bazlı performans farkları.

Tur bazlı performans grafiklerinde pozitif farklar model avantajını, negatif farklar ise baseline avantajını temsil etmektedir.

## 14. Doğrulama kontrolleri

Analiz sürecinde aşağıdaki kontroller gerçekleştirildi:

- Esnek Recall fonksiyonunun önceki Recall@20% sonucunu yeniden üretmesi.
- Recall@100% değerinin 1 olması.
- Sekiz yöntem ve üç test bütçesinin karşılaştırılması.
- Test bütçesi arttığında Recall performansının azalmaması.
- Hiçbir yöntemin ilgili Oracle ortalamasını geçmemesi.
- İlk başarısızlık değerlendirmelerinde aynı 54 turun kullanılması.
- Oracle ilk başarısızlık sırasının 1 olması.
- Normalize sıra değerlerinin geçerli aralıkta bulunması.
- Tur bazlı performans tablosunda eksik değer bulunmaması.
- Wins, Losses ve Ties toplamının değerlendirilen tur sayısına eşit olması.

Notebook içerisindeki doğrulama kontrolleri hata üretmeden tamamlandı.

## 15. Bulgular ve sınırlamalar

Test döneminde hedef değişken dağılımının önemli ölçüde değiştiği görüldü.

Başarısızlık oranının azalması ve teorik maksimum Recall performansının yükselmesi, modellerin test dönemindeki Recall artışını açıklayabilecek faktörlerdir.

Random Forest, incelenen üç test bütçesinde ve ilk başarısızlık sırası değerlendirmesinde en başarılı uygulanabilir yöntem oldu.

Bununla birlikte Random Forest ve Historical Failure Rate yöntemlerinin çoğu turda eşit performans göstermesi, ortalama performans farkının tur bazlı güvenilirliğinin araştırılmasını gerekli kılmaktadır.

Validation üzerinden seçilen XGBoost modelinin bazı turlarda yüksek geçmiş başarısızlık oranına sahip testleri düşük öncelikli sıralara yerleştirdiği gözlendi.

Yapılan hata analizleri model davranışlarına ilişkin açıklayıcı bulgular sağlamaktadır. Ancak nedensel ilişkiler kesin olarak doğrulanmamıştır.

Bağımsız test sonuçları kullanılarak yeniden model seçimi veya hiperparametre optimizasyonu yapılmadı.

## 16. Sonraki adımlar

- Eşleştirilmiş tur bazlı performans farklarının istatistiksel güvenilirliğinin değerlendirilmesi.
- Performans farkları için güven aralıklarının hesaplanması.
- Test süresi bilgilerinin güvenilirliğinin incelenmesi.
- Uygun olması halinde zaman bazlı erken başarısızlık tespiti analizi.
- Makine öğrenmesi kullanımının mühendislik açısından değerlendirilmesi.
- Deneysel analiz aşamasının tamamlanması.
- Modüler yazılım sistemi geliştirme aşamasına geçilmesi.

## 17. Sonuç

Farklı test bütçeleri, ilk başarısızlık sırası ve tur bazlı performans karşılaştırmaları üzerinden bağımsız test sonuçları detaylandırıldı.

Random Forest modelinin farklı değerlendirme koşullarında güçlü performans gösterdiği, ancak basit geçmiş tabanlı yöntemlerin de rekabetçi sonuçlar sağlayabildiği belirlendi.

Model performanslarının zamansal veri dağılımlarından ve kullanılan değerlendirme metriklerinden etkilenebildiği gözlendi.

Sonraki aşamada mevcut performans avantajlarının istatistiksel güvenilirliği ve operasyonel anlamı değerlendirilecektir.