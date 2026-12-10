# 14. Gün — Streamlit Uygulaması, Kullanılabilirlik ve Yöntem Karşılaştırması

**Tarih:** 10 Aralık 2026

## 1. Amaç

Modüler veri hazırlama, özellik üretimi, model ve önceliklendirme altyapısının kullanıcı arayüzü üzerinden erişilebilir hale getirilmesi hedeflendi. Uygulama, bitirme projesi savunması ve teknik portföy incelemesi için tasarlandı. Kullanıcının notebook çalıştırmadan, elle özellik üretmeden ve mümkün olduğunda dosya hazırlamadan sistemi deneyebilmesi amaçlandı.

## 2. Uygulama mimarisi

| Dosya | Sorumluluk |
|---|---|
| `app.py` | Streamlit arayüzü, çalışma akışları, sonuçlar ve metodoloji |
| `src/ui_helpers.py` | CSV yardımcı işlemleri ve kayıtlı deney sonuçlarının okunması |
| `src/replay.py` | CSV okuma, ABB demo hazırlığı, geçmiş tur ayrımı ve değerlendirme |
| `src/comparison.py` | Ortak aday kümesinde yöntem karşılaştırması |
| `tests/test_ui_helpers.py` | Arayüz yardımcı fonksiyonlarının testleri |
| `tests/test_replay.py` | Replay ve veri doğrulama testleri |
| `tests/test_comparison.py` | Karşılaştırma ve çıktı tutarlılığı testleri |
| `examples/` | Özgün sentetik CSV örnekleri ve açıklamaları |
| `requirements.txt` | Önerilen çalışma ortamı bağımlılıkları |

Arayüz, önceki günlerde geliştirilen `prioritize_tests()` ve özellik üretim fonksiyonlarını kullanmaktadır. Sabit model konfigürasyonu, hedef değişken ve özellik tanımları değiştirilmedi. Yeni arayüz katmanında bağımsız bir tahmin algoritması oluşturulmadı.

## 3. Kullanım modları

| Mod | Girdi | Çıktı |
|---|---|---|
| Quick Demo | ABB Paint Control veya sentetik örnek | Test sıralaması ve geçmiş tur değerlendirmesi |
| Historical Replay | Tek geçmiş çalıştırma CSV'si ve seçilen tur | Test sıralaması ve gerçekleşmiş sonuçlarla değerlendirme |
| Custom Prediction | Tamamlanmış geçmiş CSV'si ve aday test CSV'si | Sonuçları bilinmeyen testlerin öncelik sırası |

Quick Demo, ABB verisinin yerel kopyasını kullanır; yerel dosya yoksa kaynak deponun sabitlenmiş sürümünü indirmeyi dener. XGBoost gerektiğinde yalnızca güvenilir ABB eğitim verisiyle bellekte hazırlanır. Önceden belirlenmiş validation AP ve Macro Recall@20% sonuçları yeniden üretilmediğinde model kullanımı durdurulur. Kullanıcı yüklemeleri üzerinden model eğitimi yapılmaz. Baseline yöntemleri model eğitimi gerektirmez.

İnternet bağlantısı ve model gerektirmeyen sentetik örnek, iş akışını göstermek amacıyla hazırlanmıştır; akademik deneylere dahil değildir. Sentetik örnekte yalnızca iki baseline kullanılabilir.

## 4. Geçmiş tur simülasyonu ve veri sızıntısı

Historical Replay modunda seçilen turun öncesindeki tamamlanmış çalıştırmalar özellik üretiminde kullanılır. Seçilen turun kayıtları, her testin ilk çalıştırması esas alınarak aday kimliklerine ve ayrı bir gerçek sonuç tablosuna dönüştürülür. Gerçek sonuçlar sıralama tamamlandıktan sonra birleştirilir.

Tekrarlı çalıştırmalar geçmişte korunur; değerlendirme hedefi her test-tur çiftinin ilk çalıştırmasıdır. Aday üyeliğinin geçmiş kayıtlardan çıkarılması retrospektif bir varsayımdır. Bu simülasyon gerçek bir CI entegrasyonu veya gerçek zamanlı test yürütme işlemi değildir.

Custom Prediction modunda aday dosyası Verdict içeremez. Sonuçlar bilinmediği için Recall ve ilk başarısızlık sırası hesaplanmaz.

## 5. Compare All Methods

Aynı geçmiş veri ve aynı aday test listesi üzerinde üç uygulanabilir yöntemi tek işlemde karşılaştırmak için `src/comparison.py` modülü oluşturuldu:

- XGBoost (validation üzerinden sabitlenmiş ABB modeli)
- Historical Failure Rate
- Last Failure First

İnternetsiz sentetik örnekte `Compare Both Baselines` seçeneği sunulmaktadır.

Yöntemler ortak `prioritize_tests()` fonksiyonu ile çalışır. Her yöntem aday listesinin tamamını korur ve kendi sıralamasını üretir. Karşılaştırma tablosu satır pozisyonuna göre değil, `Name` ve `Cycle` anahtarları üzerinden hizalanır. Farklı yöntemlerin risk skorları ortak bir olasılık ölçeği olarak değerlendirilmez.

Geçmiş tur değerlendirmesinde aşağıdaki metrikler gösterilir:

- Toplam test ve ilk %20 kapsamındaki test sayısı (yukarı yuvarlama).
- Gözlenen başarısızlık ve ilk %20 içerisinde tespit edilen başarısızlık sayısı.
- Recall@20% ve ilk başarısızlığın sırası.
- Oracle Recall@20%: `min(cutoff, total_failures) / total_failures` teorik üst sınırı.

Başarısızlık içermeyen turlarda Recall, ilk başarısızlık sırası ve Oracle Recall tanımsızdır (N/A). Yeni tur tahmininde yalnızca yöntemlerin sıralamaları karşılaştırılır.

Karşılaştırma metrikleri, yan yana sıralamalar, yöntem bazlı sıralamalar ve retrospektif değerlendirilmiş sonuçlar CSV olarak indirilebilir. Oracle, gerçek sonuçları gerektiren teorik referanstır; uygulanabilir bir tahmin yöntemi olarak sunulmaz.

## 6. Kayıtlı deney sonuçları ve metodoloji

`Experimental results` sekmesi daha önce oluşturulan `results/final_test_metrics.csv`, `bootstrap_results.csv` ve `temporal_distribution.csv` dosyalarını kullanır. Bu sonuçlar mevcut kullanıcı yüklemelerine ait tahminlerden ayrı gösterilir.

`Methodology` sekmesi tahmin birimini, kronolojik veri ayrımını, veri sızıntısı önlemlerini, değerlendirme metriklerini ve sınırlamaları açıklamaktadır. Validation üzerinden seçilen XGBoost modeli korunmuş; Random Forest'ın test döneminde daha iyi gözlenmesi model seçimini geriye dönük değiştirmek için kullanılmamıştır. Güçlü baseline karşısında kesin istatistiksel üstünlük veya ekonomik fayda iddia edilmemektedir.

## 7. Farklı veri seti ile uygulama kontrolü

ABB IOF/ROL veri seti kaynak depodan alınarak Historical Replay modunda denendi.

Kaynak: https://github.com/yourkevin/atcs-data/blob/master/iofrol.csv

Erişilen CSV içeriğinde 32.260 çalıştırma kaydı, 320 tur ve gerekli sütunlar bulunmaktadır. Kaynak README'sindeki çalıştırma sayısı ile erişilen CSV sayısı farklıdır; aşağıdaki değerlendirme erişilen CSV içeriğine dayanmaktadır.

282. tur için 60 çalıştırma kaydı ve 29 benzersiz test bulundu. İlk çalıştırmalar esas alındığında 15 test başarısızdır. İlk %20'lik test bütçesi `ceil(29 × 0.20) = 6` olarak hesaplanmıştır.

Kullanıcının yerel Streamlit ekran görüntülerinde üç yöntemin de 29 testi sıraladığı ve farklı öncelik sıraları oluşturduğu gözlendi. Ekran görüntülerindeki ilk altı test kimliği, kaynak CSV'deki ilk çalıştırma sonuçlarıyla ayrı olarak karşılaştırıldı:

| Sıra | XGBoost | Historical Failure Rate | Last Failure First |
|---:|---:|---:|---:|
| 1 | 100422 | 100412 | 100412 |
| 2 | 100423 | 100416 | 100416 |
| 3 | 100413 | 100417 | 100417 |
| 4 | 100398 | 100419 | 100418 |
| 5 | 100400 | 100420 | 100419 |
| 6 | 100404 | 100421 | 100420 |

| Yöntem | Erken tespit | Recall@20% | İlk başarısızlık sırası |
|---|---:|---:|---:|
| XGBoost | 3/15 | 0.20 | 1 |
| Historical Failure Rate | 6/15 | 0.40 | 1 |
| Last Failure First | 6/15 | 0.40 | 1 |
| Oracle (teorik üst sınır) | 6/15 | 0.40 | — |

Her iki baseline bu turda teorik maksimum erken başarısızlık tespitine ulaştı. XGBoost ise ilk altı testte üç başarısızlık tespit etti. Bu, tek bir dış veri turuna ait keşifsel bir transfer denemesidir; genelleme performansı, istatistiksel üstünlük veya üretim uygunluğu kanıtı değildir. IOF/ROL ile model eğitimi, model seçimi veya optimizasyon yapılmadı. Sonuçlar ABB Paint Control bağımsız test sonuçlarından ayrı tutuldu.

Bu karşılaştırma yeni toplu karşılaştırma arayüzü için referans kabul testi olarak kullanılacaktır. Yukarıdaki sayılar önceki tekil arayüz ekranlarından ve kaynak CSV'den doğrulanmıştır; yeni toplu arayüzün tarayıcı testi henüz yapılmamıştır.

## 8. Otomatik testler

12. ve 13. günlerin 12 testi korundu. 14. günde dört arayüz yardımcı testi, altı replay testi ve altı yöntem karşılaştırma testi eklendi.

Yeni karşılaştırma testleri:

| Test | Kontrol |
|---|---|
| Method selection | Tekil ve toplu yöntem seçiminin doğruluğu |
| Replay comparison | Adayların korunması, anahtarla hizalanması, metrikler ve Oracle sınırı |
| Custom comparison | Sonucu bilinmeyen adaylar için performans metriği üretilmemesi |
| No-failure and label independence | Gerçek sonuçlar değiştirilince sıralamanın değişmemesi, tanımsız Recall |
| Three-method integration | Sentetik model ile üç yöntemin birlikte çalışması |
| Invalid comparisons | Tekrarlanan yöntemler ve uyuşmayan sonuçların reddedilmesi |

Geliştirme ortamında `python -m compileall -q app.py src tests` komutu başarılı oldu. `python -m pytest -q` ile 28 otomatik testin tamamı başarıyla çalıştırıldı (1,26 saniye). Testler sentetik örnekleri ve küçük bir test modelini kullanmaktadır; gerçek ABB modelinin yeni arayüzde uçtan uca yeniden çalıştırıldığı anlamına gelmez.

## 9. Kalan kabul ve yayın kontrolleri

- IOF/ROL Cycle 282 için Compare All Methods çıktısını yukarıdaki referans metriklerle karşılaştırmak.
- Quick Demo ve offline örnekte toplu sıralama ve CSV indirme davranışını doğrulamak.
- Custom Prediction modunda gerçek sonuç metriklerinin bulunmadığını kontrol etmek.
- Başarısızlıksız bir geçmiş turda N/A gösterimini kontrol etmek.
- Kurulum ortamındaki bağımlılık sürümlerini kesinleştirmek; temiz ortam ve bulut çalıştırma kontrollerini yapmak.
- README ve akademik raporu hazırlamak, veri kaynağı atıflarını ve kullanım sınırlamalarını tamamlamak.

Yeni toplu karşılaştırma ekranının tarayıcı testi ve bulut dağıtımı bu dokümanın hazırlanması sırasında henüz tamamlanmamıştır. Ham veri ve model dosyaları Git dışında tutulmaya devam edilmektedir; sentetik örnekler kaynak kod ile birlikte dağıtılabilir. Canlı demo için henüz bir yayın adresi oluşturulmamıştır.

## 10. Sonuç

Uygulamanın üç temel kullanım modu, kayıtlı deney sonuçları ve metodoloji ekranı geliştirilmiştir. Tek CSV ile dış veri üzerinde üç yöntemin ayrı ayrı çalışması yerel ekran görüntüleri üzerinden gözlenmiştir. Yöntemleri tek işlemde karşılaştıran modül ve arayüz kodu hazırlanmış, otomatik testleri tamamlanmıştır.

Projenin araştırma kapsamı değiştirilmeden kullanılabilirlik ve sunulabilirlik artırılmıştır. Yeni karşılaştırma ekranının yerel kabul kontrolü başarılı olduğunda 14. günün geliştirme aşaması kapatılacaktır. Sonraki aşama kurulumun yeniden üretilebilirliği, dokümantasyon, akademik rapor ve yayın hazırlığıdır.
