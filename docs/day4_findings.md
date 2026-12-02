# 4. Gün — Gelişmiş Feature Engineering

**Tarih:** 2 Aralık 2026  
**Çalışma:** `notebooks/02_feature_engineering.ipynb`

## 1. Amaç

Testlerin genel geçmiş davranışlarına ek olarak yakın geçmişteki başarısızlık eğilimlerini, ardışık başarısızlıklarını ve çalıştırılma sıklıklarını temsil eden yeni özellikler oluşturmak.

Üçüncü gün oluşturulan beş temel özelliğe dört yeni özellik eklenerek Feature Engineering aşamasının tamamlanması hedeflendi.

## 2. Üretilen yeni özellikler

| Özellik | Açıklama |
|---|---|
| `failure_rate_last_5` | Önceki turlardaki son 5 çalıştırmanın başarısızlık oranı |
| `failure_rate_last_10` | Önceki turlardaki son 10 çalıştırmanın başarısızlık oranı |
| `failure_streak` | En son çalıştırmadan geriye doğru ardışık başarısızlık sayısı |
| `cycles_since_last_run` | Testin son çalıştırıldığı tur ile mevcut tur arasındaki fark |

### Rolling Failure Rates

Ham çalıştırma verileri test, tur ve çalıştırma kimliğine göre sıralandı.

`groupby()`, `transform()` ve `rolling()` kullanılarak her testin son 5 ve 10 çalıştırmasındaki başarısızlık oranları hesaplandı.

Her testin her turdaki son rolling değerleri alındı ve `shift(1)` kullanılarak sonraki gözlenen tura aktarıldı.

Pencere boyutundan daha az geçmiş kaydı bulunan testlerde mevcut geçmişin ortalaması kullanıldı. Gözlenen geçmişi bulunmayan testlerde varsayılan değer 0 olarak belirlendi.

### Consecutive Failure Streak

Ardışık başarısızlıkların hesaplanması için `calculate_streak()` isimli yardımcı Python fonksiyonu oluşturuldu.

Fonksiyon, her başarısız çalıştırmada sayacı artırmakta ve başarılı bir çalıştırma gerçekleştiğinde sayacı sıfırlamaktadır.

`groupby()` ve `transform()` kullanılarak her testin ardışık başarısızlık değerleri ayrı ayrı hesaplandı.

Her turun son sayaç değeri alınarak `shift(1)` ile sonraki gözlenen tura aktarıldı.

### Cycles Since Last Execution

Her testin önceki gözlenen turu `groupby()` ve `shift(1)` kullanılarak belirlendi.

Mevcut tur ile önceki çalıştırmanın gerçekleştiği tur arasındaki fark hesaplandı.

İlk gözlenen çalıştırmalar için varsayılan değer 0 olarak belirlendi. Bu durumun ayırt edilmesinde `has_history` özelliği kullanıldı.

## 3. Veri sızıntısını önleme

Üçüncü gün belirlenen zamansal özellik üretme yaklaşımı korundu.

- Rolling ve streak hesaplamalarında ham çalıştırmaların tamamı kullanıldı.
- Her testin geçmişi diğer testlerden bağımsız olarak hesaplandı.
- Mevcut turun sonuçları model özelliklerine dahil edilmedi.
- Her turun son hesaplanan değerleri sonraki gözlenen tura aktarıldı.
- Veri setinin başlangıcından önceki gözlenemeyen geçmiş kullanılmadı.
- Yeni özellikler `Name` ve `Cycle` anahtarları üzerinden tahmin tablosuna eklendi.
- Birleştirmelerde `validate="one_to_one"` kullanıldı.

Kapsamlı zamansal veri sızıntısı testi, özellik üretme kodlarının modüler fonksiyonlara dönüştürülmesi aşamasında gerçekleştirilecektir.

## 4. Güncel özellik seti

| Özellik | Oluşturulduğu gün |
|---|---:|
| `history_count` | 3 |
| `failure_count` | 3 |
| `failure_rate` | 3 |
| `has_history` | 3 |
| `last_verdict_result` | 3 |
| `failure_rate_last_5` | 4 |
| `failure_rate_last_10` | 4 |
| `failure_streak` | 4 |
| `cycles_since_last_run` | 4 |

Model eğitimi için toplam dokuz aday sayısal özellik oluşturuldu.

## 5. Otomatik doğrulama

Yeni özellikler için `assert` tabanlı doğrulama kontrolleri hazırlandı.

| Kontrol | Beklenen sonuç |
|---|---:|
| Ham veri satır sayısı | 25.594 |
| Tahmin tablosu satır sayısı | 22.260 |
| Tahmin tablosu sütun sayısı | 16 |
| Üretilen toplam özellik | 9 |
| Tekrarlanan test-tur çifti | 0 |
| Eksik değer | 0 |
| Rolling başarısızlık oranları | 0–1 |
| Negatif failure_streak | 0 |
| Negatif cycles_since_last_run | 0 |
| failure_streak > failure_count | 0 |
| Geçmişi olmayan kayıtlardaki yeni özellikler | 0 |

## 6. Manuel doğrulama

112180 numaralı testin 11. turu için üçüncü gün doğrulanan geçmiş sonuçlar referans alındı.

| Özellik | Beklenen değer |
|---|---:|
| failure_rate_last_5 | 0.0 |
| failure_rate_last_10 | 0.0 |
| failure_streak | 0 |
| cycles_since_last_run | 1 |

Ek olarak, geçmişinde en az üç ardışık başarısızlık bulunan bir test seçilerek ham geçmiş kayıtları ile hesaplanan özelliklerin karşılaştırılması için doğrulama kodu hazırlandı.

## 7. Kazanımlar

- Hareketli pencere hesaplamaları
- Rolling istatistiklerin oluşturulması
- `groupby()` ve `transform()` fonksiyonlarının birlikte kullanılması
- Özel Python fonksiyonlarının DataFrame gruplarına uygulanması
- Ardışık olayların sayısal olarak temsil edilmesi
- Zamansal özellik üretimi
- Geçmiş davranışların model girdilerine dönüştürülmesi
- Veri bütünlüğü ve özellik doğrulama

## 8. Gün sonu değerlendirmesi

Dört yeni geçmiş özelliğinin üretim kodları hazırlandı. Üçüncü gün oluşturulan temel özelliklerle birlikte toplam dokuz aday model girdisine ulaşıldı.

Feature Engineering aşamasının kapanışı, notebook'un yeniden çalıştırılması ve doğrulama çıktılarının incelenmesiyle kesinleştirilecektir.

Henüz model eğitimi gerçekleştirilmedi. Üretilen özelliklerin tahmin performansına katkısı karşılaştırmalı deneylerle değerlendirilecektir.

## 9. Sonraki adımlar

- Model girdilerinin ve hedef değişkenin belirlenmesi
- Kronolojik train-validation-test ayrımı
- Veri bölümlerinin bütünlüğünün doğrulanması
- Random prioritization baseline
- Last failure first baseline
- Historical failure rate baseline
- Model eğitimi için veri altyapısının hazırlanması
