# 12. Gün — Modular Data and Feature Engineering Pipeline

**Çalışma:** `src/` ve `tests/`

## 1. Amaç

Notebook içerisinde geliştirilen veri hazırlama ve özellik üretme işlemlerinin bağımsız, yeniden kullanılabilir ve test edilebilir Python modüllerine taşınması.

Mevcut özellik hesaplama yöntemleri korunarak eğitim ve tahmin aşamalarında ortak bir özellik üretim altyapısı oluşturulması hedeflendi.

## 2. Modüler proje mimarisi

Aşağıdaki Python modülleri oluşturuldu:

| Dosya | Sorumluluk |
|---|---|
| `src/__init__.py` | Python paket yapısının oluşturulması |
| `src/config.py` | Merkezi konfigürasyon yönetimi |
| `src/data.py` | Veri okuma ve doğrulama |
| `src/features.py` | Zamansal özellik üretimi |
| `src/prepare_features.py` | Özellik üretimi ve eşitlik kontrolleri |
| `tests/test_features.py` | Otomatik yazılım testleri |

Veri doğrulama, özellik üretimi ve konfigürasyon yönetimi birbirinden ayrıldı.

## 3. Merkezi konfigürasyon

`config.py` içerisinde aşağıdaki bilgiler tanımlandı:

- Proje kök dizini.
- Ham veri dosyasının konumu.
- Notebook tarafından oluşturulan referans veri dosyasının konumu.
- Modüler sistem tarafından oluşturulan veri dosyasının konumu.
- Dokuz aday model özelliği.
- Seçilen XGBoost modelinin sekiz girdi özelliği.
- Hedef değişken.
- Kronolojik veri bölümlerinin sınırları.

Özellik isimlerinin ve proje sabitlerinin farklı modüllerde tekrar tanımlanması önlendi.

## 4. Veri doğrulama altyapısı

`data.py` içerisinde geçmiş test çalıştırmalarının ve yeni tur girdilerinin doğrulanması amacıyla aşağıdaki fonksiyonlar geliştirildi:

- `_integer_columns()`
- `validate_history()`
- `load_history()`
- `validate_candidates()`

Geçmiş veriler için uygulanan kontroller:

- Zorunlu sütunların bulunması.
- Sayısal değerlerin geçerliliği.
- Tam sayı gereksinimlerinin karşılanması.
- Çalıştırma, test ve tur kimliklerinin pozitif olması.
- Verdict değerlerinin 0 veya 1 olması.
- Çalıştırma kimliklerinin benzersiz olması.

Aynı testin aynı tur içerisinde birden fazla çalıştırılması geçerli kabul edildi. Bu kayıtlar geçmiş özelliklerinin oluşturulmasında kullanılmak üzere korundu.

Ham veri semicolon ayracı kullanılarak okunmaktadır.

## 5. Yeni tur girdilerinin doğrulanması

Henüz çalıştırılmamış testlerin önceliklendirilmesi için `Name` ve `Cycle` sütunlarından oluşan bir girdi yapısı oluşturuldu.

Yeni tur girdilerinde aşağıdaki koşullar aranmaktadır:

- Verdict sütununun bulunmaması.
- Yalnızca tek bir yeni turun temsil edilmesi.
- Test ve tur kimliklerinin pozitif tam sayılardan oluşması.
- Tekrarlanan test-tur çiftlerinin bulunmaması.
- Yeni turun tamamlanmış geçmiş turlardan sonra gelmesi.

Bu yapı sayesinde henüz sonucu bilinmeyen testler için özellik üretilebilmektedir.

## 6. Ortak özellik üretim altyapısı

`features.py` içerisinde üç temel fonksiyon geliştirildi.

| Fonksiyon | Görev |
|---|---|
| `history_features()` | Tamamlanmış çalıştırmalardan geçmiş özelliklerini hesaplamak |
| `build_training_features()` | Geçmiş verilerden eğitim tablosu oluşturmak |
| `build_next_cycle_features()` | Henüz çalıştırılmamış testler için özellik üretmek |

Eğitim ve tahmin aşamalarında aynı `history_features()` fonksiyonu kullanılmaktadır.

Önceki deneylerde oluşturulan dokuz özellik korundu:

- history_count
- failure_count
- failure_rate
- has_history
- last_verdict_result
- failure_rate_last_5
- failure_rate_last_10
- failure_streak
- cycles_since_last_run

Özellik tanımlarında herhangi bir değişiklik yapılmadı.

## 7. Zamansal veri sızıntısının önlenmesi

Eğitim özellikleri üretilirken her testin çalıştırmaları kronolojik olarak işlenmektedir.

Her test-tur çiftinin ilk çalıştırması tahmin hedefi olarak seçilmektedir.

Mevcut turun özellikleri oluşturulduktan sonra ilgili turun bütün çalıştırma sonuçları test geçmişine eklenmektedir.

Bu sayede:

- Mevcut turun sonuçları kendi özelliklerine dahil edilmemektedir.
- Tekrarlı çalıştırmalar sonraki turların geçmişinde korunmaktadır.
- Her testin geçmişi diğer testlerden bağımsız olarak işlenmektedir.
- Geçmişi bulunmayan testler için sıfır değerli özellikler oluşturulmaktadır.
- Yeni tur özellikleri gerçek test sonuçlarına ihtiyaç duyulmadan hesaplanmaktadır.

## 8. Notebook Parity Testing

Modüler özellik üretim sisteminin önceki notebook uygulamasıyla aynı sonuçları verdiğini doğrulamak amacıyla eşitlik kontrolü gerçekleştirildi.

Referans veri:

`data/processed/features.csv`

Yeni sistem çıktısı:

`data/processed/features_modular.csv`

Karşılaştırmada aşağıdaki bilgiler kullanıldı:

- Çalıştırma kimliği.
- Test kimliği.
- Tur kimliği.
- Hedef değişken.
- Dokuz geçmiş özelliği.

Pandas `assert_frame_equal()` fonksiyonu kullanılarak kayıtlar ve özellik değerleri karşılaştırıldı.

Küçük kayan nokta farklılıkları için sayısal tolerans uygulandı.

| Kontrol | Sonuç |
|---|---|
| Toplam tahmin kaydı | 22260 |
| Toplam sütun | 16 |
| Karşılaştırılan özellik sayısı | 9 |
| Notebook parity | Başarılı |

Terminal çıktısı:

`Notebook parity passed: (22260, 16)`

Bu doğrulama ile özellik üretim kodlarının modülerleştirilmesi sırasında mevcut deneylerin hesaplama mantığının korunmuş olduğu gösterildi.

## 9. Offline/Online Parity Testing

Eğitim sırasında oluşturulan özelliklerle yeni bir tur için oluşturulan özelliklerin tutarlılığı kontrol edildi.

282. tur, henüz çalıştırılmamış bir tur olarak simüle edildi.

Yalnızca 282. turdan önce tamamlanan çalıştırmalar geçmiş veri olarak kullanıldı.

282. turun test kimlikleri ve tur bilgileri üzerinden yeni özellikler oluşturuldu.

Oluşturulan özellikler, aynı turun eğitim amaçlı özellik tablosundaki değerleriyle karşılaştırıldı.

Terminal çıktısı:

`Offline/online parity passed for cycle 282.`

Karşılaştırma başarıyla tamamlandı.

## 10. Otomatik yazılım testleri

Pytest kullanılarak altı otomatik test geliştirildi.

| Test | Kontrol edilen davranış | Sonuç |
|---|---|---|
| Previous cycles and repeated executions | Önceki turların ve tekrarlı çalıştırmaların doğru kullanılması | Başarılı |
| Temporal leakage | Mevcut ve gelecek sonuçların geçmiş özelliklerini değiştirmemesi | Başarılı |
| Offline/online parity | Eğitim ve tahmin özelliklerinin tutarlılığı | Başarılı |
| Input order | Girdi sırasının özellikleri değiştirmemesi | Başarılı |
| Invalid history | Geçersiz geçmiş kayıtlarının reddedilmesi | Başarılı |
| Invalid candidates | Geçersiz yeni tur girdilerinin reddedilmesi | Başarılı |

Test komutu:

`python -m pytest -q`

Test sonucu:

`6 passed, 1 warning in 0.96s`

Tüm otomatik testler başarıyla tamamlandı.

AnyIO kütüphanesinin Pytest eklentisinden kaynaklanan bir kullanımdan kaldırma uyarısı gözlendi. Uyarı testlerin başarısını etkilemedi.

## 11. İşlenmiş verinin oluşturulması

Modüler veri hazırlama süreci proje kök dizininden aşağıdaki komutla çalıştırıldı:

`python -m src.prepare_features`

Notebook ve offline/online eşitlik kontrollerinin tamamlanmasının ardından yeni özellik tablosu aşağıdaki konuma kaydedildi:

`data/processed/features_modular.csv`

Ham veri ve işlenmiş veri dosyaları Git sürüm kontrolü dışında tutulmaya devam edildi.

## 12. Sınırlamalar

Zamansal veri sızıntısı kontrolleri sentetik test senaryoları üzerinden gerçekleştirildi.

Gerçek veri üzerinde offline/online özellik eşitliği 282. tur için doğrulandı.

Gerçek bir CI ortamındaki eksik geçmiş kayıtları, gecikmeli test sonuçları, paralel çalıştırma ve veri toplama sorunları henüz değerlendirilmedi.

Model eğitim ve tahmin modülleri bu aşamada oluşturulmadı.

## 13. Sonuç

Veri okuma, giriş doğrulama ve zamansal özellik üretimi işlemleri notebook bağımlılığından çıkarılarak bağımsız Python modüllerine taşındı.

Modüler özellik üretiminin önceki notebook sonuçlarıyla uyumlu olduğu 22260 tahmin kaydı üzerinden doğrulandı.

Eğitim ve yeni tur özelliklerinin ortak hesaplama altyapısını kullanması sağlandı.

Altı otomatik yazılım testi başarıyla tamamlandı.

## 14. Sonraki adımlar

- Sabitlenen XGBoost konfigürasyonunun eğitim modülüne taşınması.
- Eğitilen modelin ve model bilgilerinin kaydedilmesi.
- Kayıtlı modelin yüklenmesi.
- Yeni tur için risk skorlarının üretilmesi.
- Historical Failure Rate ve Last Failure First sıralama yöntemlerinin modülerleştirilmesi.
- Test önceliklendirme çıktılarının oluşturulması.
- Model ve tahmin modüllerinin otomatik testlerinin hazırlanması.
- Streamlit kullanıcı arayüzünün geliştirilmesi.