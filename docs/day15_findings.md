# 15. Gün — Dokümantasyon ve Yeniden Üretilebilirlik

**Tarih:** 12 Aralık 2026

## 1. Amaç

Projenin deneysel sonuçlarının, yazılım mimarisinin ve kullanım akışlarının teknik incelemeye uygun biçimde belgelenmesi; uygulama kurulumu ile araştırma ortamının ayrılması ve yeniden üretilebilirlik kontrollerinin tanımlanması hedeflendi. Model konfigürasyonu, veri bölümleri, özellik tanımları ve uygulama kodu değiştirilmedi.

## 2. Dokümantasyon güncellemeleri

| Dosya                   | Değişiklik                                                                                         |
|-------------------------|----------------------------------------------------------------------------------------------------|
| `README.md`             | İngilizce proje tanıtımı, kurulum, kullanım, veri şeması, mimari, deney sonuçları ve sınırlamalar  |
| `requirements-dev.txt`  | Uygulama bağımlılıklarına ek olarak araştırma ve test araçları                                     |
| `docs/day5_findings.md` | Kayıtlı notebook çıktılarıyla validation baseline sonuçlarının ve doğrulama bölümünün tamamlanması |

README içerisinde Quick Demo, Historical Replay ve Custom Prediction modları; yöntem karşılaştırması, CSV çıktıları, komut satırı kullanımı ve notebook çalıştırma sırası açıklandı. Veri kaynağı ve ilgili akademik çalışma referans gösterildi. Ham veri ve üretilen model dosyalarının Git dışında tutulması yaklaşımı korundu.

## 3. Deney sonuçlarının sunumu

Bağımsız test dönemine ait kayıtlı sonuçlar README içerisinde Macro Recall@20%, Micro Recall@20%, erken yakalanan başarısızlık sayısı ve ortalama ilk başarısızlık sırası üzerinden sunuldu.

| Yöntem                  | Macro Recall@20% | Micro Recall@20% | Erken tespit |
|-------------------------|-----------------:|-----------------:|-------------:|
| Random Forest           |           %84,78 |           %48,50 |          129 |
| Logistic Regression     |           %79,73 |           %49,62 |          132 |
| Historical Failure Rate |           %78,74 |           %48,87 |          130 |
| LightGBM                |           %77,83 |           %44,74 |          119 |
| XGBoost                 |           %76,22 |           %45,11 |          120 |

Random Forest'ın Historical Failure Rate karşısındaki gözlenen Macro Recall farkı +6,04 yüzde puanıdır. Beş turluk bloklarla hesaplanan keşifsel %95 bootstrap güven aralığı −0,33 ile +12,11 yüzde puanı arasındadır. Bu nedenle en güçlü geçmiş tabanlı yöntem karşısında güvenilir bir üstünlük ortaya konulamamıştır. Validation üzerinden seçilen XGBoost konfigürasyonu korunmuştur. Test sonuçları üzerinden yeni model seçimi yapılmamıştır.

## 4. Önceki deney kayıtlarının tamamlanması

`notebooks/03_temporal_split_and_baselines.ipynb` dosyasının kayıtlı çıktıları kullanılarak 5. gün bulgularındaki eksik sonuçlar tamamlandı.

| Validation yöntemi                        | Macro Recall@20% |
|-------------------------------------------|-----------------:|
| Last Failure First                        |         0.591151 |
| Historical Failure Rate                   |         0.439211 |
| Random Prioritization (5 seed ortalaması) |         0.211902 |

Random baseline standart sapması 0.021373 olarak kaydedildi. Validation dönemindeki 70 turun 68'i metrik hesabına dahil edildi; başarısızlık içermeyen iki tur dışarıda bırakıldı. Notebook yeniden çalıştırılmadı; mevcut çıktılar ve doğrulama hücreleri esas alındı.

## 5. Bağımlılık yönetimi

`requirements.txt` uygulama ortamı için korunurken `requirements-dev.txt` dosyası bu bağımlılıkları referans alacak şekilde oluşturuldu. LightGBM, Matplotlib, Seaborn, Pytest ve JupyterLab geliştirme ortamına ayrıldı.

Kayıtlı deneylerde scikit-learn 1.7.0, XGBoost 3.4.1 ve LightGBM 4.7.0 kullanılmıştır. Diğer bağımlılıkların kesin sürümleri ve geçişli bağımlılıklar henüz kalıcı bir ortam kaydına aktarılmamıştır. Dolayısıyla mevcut bağımlılık dosyaları tam bir lockfile değildir.

## 6. Yeniden üretilebilirlik ve kabul kontrolleri

Mevcut ortamdan bağımsız geçici bir Python sanal ortamında kurulum, bağımlılık kontrolü, otomatik testler, sabit model eğitimi, demo ve Streamlit çalıştırma adımları tanımlandı. Ham veri dosyasının boyut ve SHA-256 değerlerinin kaydedilmesi de kontrol listesine dahil edildi.

| Kontrol                          | Referans / beklenen sonuç                                                 |
|----------------------------------|---------------------------------------------------------------------------|
| `python -m pip check`            | Bağımlılık çakışması bulunmaması                                          |
| `python -m pytest -q`            | 28 testin geçmesi                                                         |
| `python -m src.train`            | Validation AP: 0.648334; Macro Recall@20%: 0.626905; serialization parity |
| `python -m src.demo`             | Cycle 282 inference parity                                                |
| `python -m streamlit run app.py` | Quick Demo ve yöntem karşılaştırmasının çalışması                         |
| Ham veri kimliği                 | Dosya boyutu ve SHA-256                                                   |

Yerel çalışma kontrol listesi tamamlandı olarak işaretlendi. Ancak bu dokümana temiz ortamın terminal çıktıları, kesin paket sürümleri ve ham veri SHA-256 değeri aktarılmadığından bunlar bağımsız olarak doğrulanmış yeni sonuçlar şeklinde raporlanmadı. Tablodaki sayılar önceki deneylerin referans değerleridir. Kesin ortam ve veri kimliği kayıtları yayın öncesi tamamlanmalıdır.

## 7. Sonuç ve sonraki aşama

Projenin ana tanıtım ve kullanım dokümantasyonu oluşturuldu, geliştirme bağımlılıkları ayrıldı ve önceki deney kayıtlarındaki eksiklikler giderildi. Yeni model eğitimi veya hiperparametre araştırması deney kapsamına eklenmedi. Canlı dağıtım henüz gerçekleştirilmedi.

Sonraki aşamada akademik rapor, literatür, araştırma yöntemi, deneysel bulgular ve sınırlamalar mevcut sonuçlar üzerinden hazırlanacaktır. Yayınlama ve son kabul kontrolleri planlanan sonraki günlerde tamamlanacaktır.
