# 20. Gün — Nihai Kontroller ve Proje Kapanışı

**Tarih:** 12 Aralık 2026

## 1. Amaç ve kapsam

Projenin nihai sürümünde veri kaynağı kimliğinin doğrulanması, temiz bir Python ortamında kurulum ve eğitim akışının yeniden üretilmesi, otomatik testlerin çalıştırılması ve Git geçmişinin dosya isimleri düzeyinde incelenmesi hedeflendi. Model seçimi, özellikler, veri bölümleri ve deney sonuçları değiştirilmedi. Ayrı savunma hazırlığı (19. gün) çalışma planından çıkarılmıştır.

## 2. Veri kaynağı kimliği

| Alan | Değer |
|---|---|
| Sabit kaynak commit | `958a7b0a5b50f2ded58c97a7ccf705ee25cd8f6a` |
| Yerel dosya boyutu | 13.631.061 bayt |
| Yerel SHA-256 | `cdf4c0c2bca580acaf7981f2608258cdf480ca821c88aa2eca6c2333c5c6b11a` |
| Git blob SHA-1 | `9b59ce8e814b05b7260c14be508e6d83946f5557` |

Yerel boyut ve `git hash-object --no-filters` çıktısı, kaynak commit'in GitHub tree kaydındaki boyut ve blob kimliğiyle eşleşti. İlk doğrudan indirme denemesi `getaddrinfo failed` hatasıyla sonuçlandığından kaynak SHA-256 değeri ayrıca hesaplanmadı. Doğrulama Git blob kimliği ve boyut eşleşmesine dayanır. Yerel SHA-256 değeri ilerideki kontroller için kaydedildi. Ayrıntılar [data_source.md](data_source.md) dosyasına işlendi.

## 3. Temiz ortam ve bağımlılıklar

Windows üzerinde Python 3.12 ile geçici bir sanal ortam oluşturuldu. `requirements.txt` ve `pytest` kuruldu. Kurulum mevcut paket önbelleğinden yararlandı; yeni ortamın sistemdeki kurulu Python paketlerini devralması gerekmedi.

| Doğrudan bağımlılık / test aracı | Sürüm |
|---|---|
| XGBoost | 3.4.1 |
| scikit-learn | 1.7.0 |
| Streamlit | 1.66.1 |
| pandas | 2.3.0 |
| NumPy | 2.4.3 |
| joblib | 1.5.3 |
| pytest | 9.2.0 |

Kurulum başarıyla tamamlandı. `python -m pip check` çıktısı `No broken requirements found.` oldu. Geçişli bağımlılıklar için tam bir lockfile oluşturulmadı; temiz ortam testi, kayıtlı doğrudan bağımlılıklarla bu Windows ortamında başarıyla sonuçlanan kurulumu doğrular. Önbelleksiz ağ kurulumu veya farklı işletim sistemlerindeki bütün bağımlılık kombinasyonları ayrıca sınanmadı.

## 4. Otomatik test ve eğitim doğrulaması

Temiz ortamda yürütülen komutlar ve sonuçları:

| Komut / kontrol | Sonuç |
|---|---|
| `python -m pytest -q` | 28 passed in 6.09s |
| `python -m src.train` | Başarılı |
| Eğitim örneği sayısı | 12.606 |
| Doğrulama örneği sayısı | 4.751 |
| Validation AP | 0.648334 |
| Validation Macro Recall@20% | 0.626905 |
| Validation reproduction | Başarılı |
| Model serialization parity | Başarılı |
| `python -m src.demo` | Başarılı |
| Cycle 282 inference parity | Başarılı |

Eğitim komutu, dondurulmuş `XGB-8F-D5-W5` konfigürasyonuyla kayıtlı doğrulama metriklerini yeniden üretti. Model yerelde `models/xgb_model.joblib` olarak kaydedildi. Demo komutu XGBoost, Historical Failure Rate ve Last Failure First sıralamalarını üretti; çıktı CSV dosyaları `data/processed/` altında kaydedildi. Model ve işlenmiş veri dosyaları Git dışında tutuldu.

Cycle 282 için XGBoost sıralamasının ilk dört test kimliği sırasıyla 120375, 112478, 112479 ve 131226 oldu. Risk skorları sırasıyla 0.683831, 0.592195, 0.592195 ve 0.547142 olarak kaydedildi. Bu sonuçlar demo çıkarım akışının önceki deneyle uyumluluğunu destekler.

Bu aşamada bütün notebook deneyleri veya bağımsız test metrikleri yeniden hesaplanmadı. Önceki deneylerin kayıtlı sonuçları korundu; nihai kontrol, seçilmiş modelin eğitim ve çıkarım akışını yeniden üretmeye odaklandı.

## 5. Git deposu ve canlı uygulama

`git status --short` boş çıktı verdi. `git log --all --pretty=format: --name-only` ile elde edilen benzersiz dosya isimleri incelendi. Görünen listede ham veri, eğitilmiş model, akademik rapor, 16–17. günün yerel notları, `.env` veya açıkça kişisel dosya niteliği taşıyan bir dosya bulunmadı. Örnek CSV'ler ve deney sonuçlarına ait CSV'ler amaçlı olarak depoda tutulmaktadır.

Bu kontrol yerel Git referanslarının erişebildiği geçmişteki dosya isimleriyle sınırlıdır. Dosya içeriklerinde sır taraması, erişilemeyen nesnelerin incelenmesi veya kapsamlı güvenlik denetimi yapılmadı.

18. gün yayınlama kontrolleri kapsamında sekiz manuel kabul kontrolü başarılı olarak bildirildi. GitHub deposunun herkese açık olduğu, README'de canlı demo bağlantısının ve Streamlit rozetinin bulunduğu, About alanında canlı uygulama adresinin ve ilgili topic'lerin yer aldığı doğrulandı.

- GitHub: https://github.com/sremresimsek/ml-test-prioritization
- Canlı demo: https://ci-test-prioritization.streamlit.app
- Yayınlama kaydı: [day18_findings.md](day18_findings.md)

Akademik rapor yerelde tutulur; GitHub teslim paketine dahil edilmez.

## 6. Nihai deneysel değerlendirme

Proje, geçmiş test sonuçlarından elde edilen özelliklerle bir sonraki CI turundaki testleri başarısızlık riskine göre sıralayan bir araştırma prototipi ortaya koydu. Kayıtlı bağımsız test sonuçlarında Random Forest %84,78 Macro Recall@20% ile en yüksek gözlenen uygulanabilir yöntem sonucunu verdi. Historical Failure Rate %78,74, doğrulama kümesinde seçilmiş XGBoost ise %76,22 elde etti. Random Forest ile Historical Failure Rate arasındaki yaklaşık 6,04 yüzde puanlık farkın keşifsel %95 blok bootstrap aralığı −0,33 ile +12,11 yüzde puan arasında olduğundan üstünlük kesin olarak gösterilemedi. Test sonuçlarına bakılarak model seçimi değiştirilmedi.

Bu nedenle çalışma, ML yöntemlerinin basit tarihsel kurallara karşı koşulsuz üstünlüğünü değil, kronolojik ve sızıntıyı önlemeye yönelik bir değerlendirme düzeni altında karşılaştırılmasını ve sonuçların uygulamaya aktarılmasını göstermektedir. Canlı demo gerçek CI entegrasyonu, ölçülmüş zaman tasarrufu veya üretim ortamı performans garantisi sunmaz. Harici veri üzerindeki sıralama desteği, modelin o veride genelleme başarısının doğrulandığı anlamına gelmez.

## 7. Kapanış

Planlanan nihai teknik kontroller başarıyla tamamlandı. Veri kaynağı kimliği belgelendi, seçilen model temiz ortamda yeniden eğitildi, 28 otomatik test geçti ve demo çıkarım uyumluluğu doğrulandı. Son dokümantasyon güncellemesiyle teknik proje kapsamı kapanışa hazırdır. Akademik raporun üniversiteye resmi teslimi ve değerlendirilmesi bu teknik kapanıştan ayrı işlemlerdir.
