# 5. Gün — Temporal Split & Baseline Evaluation

**Tarih:** 2 Aralık 2026  
**Çalışma:** `notebooks/03_temporal_split_and_baselines.ipynb`

## 1. Amaç

Model eğitimi için kronolojik veri bölümlerinin oluşturulması ve geliştirilecek makine öğrenmesi modellerinin performansını karşılaştırmak amacıyla referans test önceliklendirme yöntemlerinin hazırlanması.

## 2. İşlenmiş veri seti

Feature Engineering aşamasında oluşturulan tahmin tablosu `data/processed/features.csv` dosyasına aktarıldı.

Veri hazırlama ve model geliştirme süreçleri ayrı notebook dosyalarına bölünerek her deney öncesinde özellik üretme işlemlerinin tekrarlanması önlendi.

| Veri bilgisi | Değer |
|---|---:|
| Tahmin örneği | 22.260 |
| Toplam sütun | 16 |
| Model girdisi | 9 |
| Hedef değişken | 1 |
| Benzersiz test turu | 352 |

## 3. Model girdileri ve hedef değişken

Model eğitiminde aşağıdaki dokuz geçmiş özelliğinin kullanılması belirlendi:

| Özellik | Açıklama |
|---|---|
| `history_count` | Geçmiş çalıştırma sayısı |
| `failure_count` | Geçmiş başarısızlık sayısı |
| `failure_rate` | Genel geçmiş başarısızlık oranı |
| `has_history` | Gözlenen geçmişin bulunma durumu |
| `last_verdict_result` | Son çalıştırmanın sonucu |
| `failure_rate_last_5` | Son 5 çalıştırmanın başarısızlık oranı |
| `failure_rate_last_10` | Son 10 çalıştırmanın başarısızlık oranı |
| `failure_streak` | Ardışık başarısızlık sayısı |
| `cycles_since_last_run` | Son çalıştırmadan itibaren geçen tur sayısı |

Hedef değişken olarak `Verdict` kullanıldı.

- 0: Başarılı test
- 1: Başarısız test

Kimlik, zaman ve diğer ham veri sütunları model girdilerine dahil edilmedi. Bu sütunlar sıralama, değerlendirme ve kayıt takibi amacıyla veri tablosunda korundu.

## 4. Kronolojik veri bölme

Projenin zamansal yapısı nedeniyle rastgele train-test split yerine tur bazlı kronolojik veri bölme yöntemi tercih edildi.

Benzersiz `Cycle` değerleri sıralanarak yaklaşık %60 eğitim, %20 doğrulama ve %20 test olacak şekilde üç bölüme ayrıldı.

| Veri bölümü | Tur aralığı | Tur sayısı | Oran |
|---|---|---:|---:|
| Train | 1–211 | 211 | %59,94 |
| Validation | 212–281 | 70 | %19,89 |
| Test | 282–352 | 71 | %20,17 |
| Toplam | 1–352 | 352 | %100 |

Bu yöntemle aynı tur içerisindeki testlerin farklı veri bölümlerine dağılması ve gelecekteki turların eğitim verisine dahil edilmesi önlenmektedir.

Her tur için geçmiş özellikler yalnızca önceki tamamlanmış turlardan oluşturulmaktadır. Değerlendirme sırasında daha önce tamamlanan turların sonuçlarının kullanılabilmesi, geçmişini her tur sonunda güncelleyen bir CI sistemi varsayımına dayanmaktadır.

## 5. Model eğitim altyapısı

Model girdileri ve hedef değişkenler her veri bölümü için ayrı ayrı tanımlandı.

- `X_train`, `y_train`
- `X_val`, `y_val`
- `X_test`, `y_test`

Model girdilerinin dokuz sayısal özellikten oluşması belirlendi.

Ölçeklendirme ve model eğitimi bu aşamada gerçekleştirilmedi. Gerekli ön işleme yöntemleri model eğitim aşamasında yalnızca eğitim verisi kullanılarak fit edilecektir.

## 6. Baseline yöntemleri

Makine öğrenmesi modellerinin test önceliklendirme performansını değerlendirmek için üç referans yöntem oluşturuldu.

### 6.1. Random Prioritization

Her turdaki testlere rastgele skorlar atanarak testlerin çalışma sırası belirlendi.

Rastgelelikten kaynaklanan performans değişimini gözlemlemek için beş farklı seed kullanıldı:

`42, 43, 44, 45, 46`

Her seed için Recall@20% hesaplanarak sonuçların ortalaması ve standart sapması elde edilecek şekilde deney altyapısı oluşturuldu.

### 6.2. Last Failure First

Testler, geçmişteki en son çalıştırma sonuçlarına göre sıralandı.

Son çalıştırması başarısız olan testlere öncelik verildi. Eşit önceliğe sahip testler `Name` değerine göre artan sırada düzenlendi.

Kullanılan özellik: `last_verdict_result`

### 6.3. Historical Failure Rate

Testler, geçmiş başarısızlık oranlarına göre azalan sırada düzenlendi.

Geçmişte daha sık başarısız olan testlere yüksek öncelik verildi. Eşit başarısızlık oranlarında test kimliği üzerinden deterministik sıralama uygulandı.

Kullanılan özellik: `failure_rate`

Bütün baseline yöntemlerinde tur sınırları ve test kapsamı korundu. Mevcut turun gerçek `Verdict` değerleri sıralama amacıyla kullanılmadı.

## 7. Değerlendirme metriği

Test önceliklendirme performansının ölçülmesi için Recall@20% metriği kullanıldı.

Bu metrik, bir turdaki testlerin ilk %20'si çalıştırıldığında toplam başarısız testlerin ne kadarının tespit edildiğini göstermektedir.

Recall@20% = İlk %20'de tespit edilen başarısız test sayısı / Tur içerisindeki toplam başarısız test sayısı

Değerlendirilecek test sayısı `math.ceil()` kullanılarak yukarı yuvarlandı.

`evaluate_recall_at_20()` isimli yeniden kullanılabilir değerlendirme fonksiyonu oluşturuldu.

Fonksiyon her tur için aşağıdaki bilgileri hesaplamaktadır:

| Sütun | Açıklama |
|---|---|
| `Cycle` | Test turu |
| `total_tests` | Turdaki toplam test sayısı |
| `total_failures` | Turdaki toplam başarısızlık sayısı |
| `cutoff` | İlk %20'lik bölümdeki test sayısı |
| `detected_failures` | İlk %20'de tespit edilen başarısızlık sayısı |
| `recall_at_20` | Başarısızlık yakalama oranı |

Başarısızlık içermeyen turlar, metrik tanımsız olduğu için ortalama hesaplamasına dahil edilmedi. Bu turların sayısı ayrı olarak raporlanacak şekilde değerlendirme süreci düzenlendi.

Genel performans, başarısızlık içeren turların Recall@20% değerlerinin aritmetik ortalaması üzerinden hesaplanmaktadır.

## 8. Baseline karşılaştırması

Üç baseline yöntemi için validation veri bölümü üzerinde ortak değerlendirme yaklaşımı belirlendi.

| Yöntem | Değerlendirme metriği |
|---|---|
| Random Prioritization | Beş seed üzerinden ortalama Recall@20% |
| Last Failure First | Ortalama Recall@20% |
| Historical Failure Rate | Ortalama Recall@20% |

Baseline sonuçlarının karşılaştırılması için bir performans tablosu ve yatay çubuk grafik hazırlandı.

Kesin deney sonuçları notebook çıktılarının doğrulanmasının ardından bu bölüme eklenecektir.

Nihai test veri bölümü baseline geliştirme ve yöntem seçimi amacıyla kullanılmadı.

## 9. Doğrulama

Veri bölme ve baseline değerlendirme süreçleri için aşağıdaki doğrulama kriterleri belirlendi:

- Veri bölümleri arasında ortak test turu bulunmaması.
- Toplam 22.260 tahmin örneğinin korunması.
- Her model girdisinin dokuz özellik içermesi.
- Baseline yöntemlerinde testlerin kaybolmaması veya çoğaltılmaması.
- Bütün Recall@20% değerlerinin 0 ile 1 arasında bulunması.
- Baseline yöntemlerinin aynı başarısızlık içeren turlar üzerinden değerlendirilmesi.
- Random baseline için beş farklı seed kullanılması.

Gerçekleşen doğrulama sonuçları notebook çıktıları üzerinden kesinleştirilecektir.

## 10. Gün sonu değerlendirmesi

Kronolojik model eğitim altyapısı ve üç referans test önceliklendirme yöntemi hazırlandı.

Geliştirilecek makine öğrenmesi modellerinin yalnızca sınıflandırma performansına göre değil, başarısız testleri erken tespit etme yeteneğine göre de değerlendirilebilmesi için ortak bir deney altyapısı oluşturuldu.

Baseline yöntemleri, makine öğrenmesi kullanımının mevcut basit önceliklendirme yaklaşımlarına kıyasla sağladığı katkının ölçülmesinde kullanılacaktır.

## 11. Sonraki adımlar

- Logistic Regression modelinin geliştirilmesi
- StandardScaler ve model pipeline yapısının oluşturulması
- Random Forest modelinin geliştirilmesi
- Başarısızlık risk skorlarının üretilmesi
- Risk skorlarına göre test önceliklendirme
- Validation veri bölümü üzerinde model performanslarının ölçülmesi
- Makine öğrenmesi modellerinin baseline yöntemleriyle karşılaştırılması
