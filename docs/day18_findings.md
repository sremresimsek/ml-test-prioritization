# 18. Gün — Canlı Uygulama Yayınlama

**Tarih:** 12 Aralık 2026

## 1. Amaç

Yerel Streamlit uygulamasının internet üzerinden erişilebilir bir araştırma ve portföy demosu olarak yayınlanması hedeflendi. Model seçimi, veri bölümleri, özellik mühendisliği ve kayıtlı deney sonuçları değiştirilmedi.

## 2. Yayın ortamı

| Bileşen                | Değer                                          |
|------------------------|------------------------------------------------|
| Platform               | Streamlit Community Cloud                      |
| GitHub deposu          | `sremresimsek/ml-test-prioritization`          |
| Depo görünürlüğü       | Public                                         |
| Branch                 | `main`                                         |
| Uygulama giriş dosyası | `app.py`                                       |
| Hedef Python sürümü    | 3.12                                           |
| Canlı uygulama         | <https://ci-test-prioritization.streamlit.app> |

Uygulamanın başlangıç ekranı canlı adreste açıldı. ABB verisi için mevcut sabit kaynak revizyonundan veri edinme ve ihtiyaç halinde dondurulmuş XGBoost modelini hazırlama akışı korundu. Ham veri ve eğitilmiş model dosyalarının Git dışında tutulması yaklaşımı değiştirilmedi. API anahtarı veya GPU gerektiren bir bileşen eklenmedi.

## 3. Bağımlılıklar ve yerel kontroller

Yerelde kullanılan doğrudan çalışma zamanı bağımlılıkları `requirements.txt` içinde kesin sürümlere sabitlendi:

``` text
xgboost==3.4.1
scikit-learn==1.7.0
streamlit==1.66.1
pandas==2.3.0
numpy==2.4.3
joblib==1.5.3
```

`python -m pip check` çıktısında bağımlılık çakışması bulunmadı. `python -m pytest -q` çıktısında 28 testin tamamı başarıyla çalıştı. AnyIO pytest eklentisinden kaynaklanan `PytestRemovedIn10Warning` görüldü; test başarısızlığına yol açmadı. Bu kontroller mevcut yerel ortamda yapıldı. Geçişli bağımlılıklar için tam bir lockfile oluşturulmadı ve temiz ortamın tüm terminal kayıtları bu aşamada alınmadı.

## 4. Canlı ortam kabul kontrolleri

Canlı uygulama üzerinde gerçekleştirilen manuel kontroller:

| Kontrol                                                | Sonuç    |
|--------------------------------------------------------|----------|
| Gizli sekmede giriş yapmadan erişim                    | Başarılı |
| ABB Paint Control — Compare All Methods                | Başarılı |
| Offline synthetic example                              | Başarılı |
| Historical Replay                                      | Başarılı |
| Custom Prediction — örnek geçmiş ve aday CSV dosyaları | Başarılı |
| CSV çıktılarının indirilmesi                           | Başarılı |
| Experimental Results sekmesi                           | Başarılı |
| Methodology sekmesi                                    | Başarılı |

Sekiz kontrolün tamamı uygulama sahibi tarafından başarılı olarak bildirildi. Bunlar manuel işlevsel kabul kontrolleridir; otomatik tarayıcı testleri veya bağımsız sunucu performans ölçümleri değildir. Canlı ortamın ayrıntılı paket listesi ve eğitim logları bu kayda eklenmedi.

Custom Prediction akışında geçmiş sonuçları içeren `example_history.csv` ile henüz yürütülmemiş testleri içeren `example_candidates.csv` kullanıldı. Gerçek sonuçlar bilinmediğinden bu akışın amacı başarı metriği hesaplamak değil, aday testleri önceliklendirmektir.

## 5. Dokümantasyon ve depo düzeni

README için canlı demo bağlantısı, Streamlit rozeti ve herkese açık demo kullanım notları hazırlandı. Deponun private olduğu döneme ait erişim uyarısı kaldırıldı. `.gitignore` dosyasına akademik rapor ve 16–17. gün notlarının yerelde tutulması için kurallar eklendi. Akademik rapor yayın paketine dahil edilmedi.

## 6. Sınırlamalar ve sonraki aşama

Canlı uygulama bir araştırma ve portföy prototipidir. Gerçek bir CI sistemine entegrasyon, yük testi, hizmet seviyesi garantisi veya üretim ortamında ölçülmüş zaman tasarrufu bu yayınla doğrulanmış değildir. Ücretsiz barındırma ortamında ilk açılış ve model hazırlama süresi değişebilir. Gizli veya kurumsal test günlükleri herkese açık demoya yüklenmemelidir.

18. günün teknik yayınlama ve manuel kabul çalışmaları tamamlandı. Sonraki aşama 20. günün nihai kontrolleridir: veri dosyasının kimliği, temiz kurulum ve yeniden üretilebilirlik kayıtları, depo içeriği ve geçmişinin son incelemesi, canlı demo bağlantısı ve teslim hazırlığı. 19. günün ayrı savunma hazırlığı çalışma planından çıkarıldı.
