# 1. Gün — Veri setini tanıma

**Tarih:** 28 Kasım 2026  
**Çalışma:** `notebooks/01_data_understanding.ipynb`

## Amaç

Geçmiş yazılım testi kayıtlarının yapısını öğrenmek, hedef değişkeni belirlemek ve modelleme öncesi temel veri kalite kontrollerini yapmak.

## Yapılan işlemler ve sonuçlar

CSV Pandas ile `sep=";"` kullanılarak okundu. İlk kayıtlar, boyut, sütunlar, tipler, eksik değerler, tekrarlar ve sınıf dağılımı incelendi.

| Kontrol | Sonuç |
|---|---:|
| Çalıştırma sayısı | 25.594 |
| Ham sütun sayısı | 7 |
| Benzersiz `Id` | 25.594 |
| Benzersiz `Name` | 89 |
| Benzersiz `Cycle` | 352 |
| Eksik değer (Pandas `isna`) | 0 |
| Birebir tekrar | 0 |
| Başarılı (`Verdict=0`) | 20.638 (%80,64) |
| Başarısız (`Verdict=1`) | 4.956 (%19,36) |
| Aynı test-tur çiftinin ilk kaydı dışındaki çalıştırmalar | 3.334 |

## Önemli bulgular

- `Id` her çalıştırmanın benzersiz kimliğidir. `Name` ise testin turlar arasında izlenmesini sağlar. Örneğin 112180 numaralı testin birinci turda `Id=1,2,4` kayıtları vardır.
- `LastRun` ve `LastResults` ham veride `object` tipindedir. Tarih ve liste işlemlerinden önce dönüştürülmeleri gerekir.
- `Verdict` hedef değişkendir. Sınıflar eşit dağılmadığı için yalnızca accuracy ile değerlendirme yapmak yeterli değildir.
- Aynı testin aynı turda tekrar çalıştırılması geçerli bir kayıt olabilir; bunlar birebir kopya değildir. Aynı turda sonradan elde edilen bilgilerin tur öncesi tahmine sızması riski vardır.

## Sonraki adım

Kronolojik sırayı, geçmiş sonuç alanını ve test-tur tekrarlarını doğrulamak. Ham veride satır silme veya model eğitimi yapılmadı.
