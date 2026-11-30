# 3. Gün — Temel Feature Engineering

**Tarih:** 30 Kasım 2026  
**Çalışma:** `notebooks/02_feature_engineering.ipynb`

## Amaç

Geçmiş test çalıştırmalarından, mevcut turun sonuçlarını kullanmadan makine öğrenmesi modellerine uygun sayısal özellikler üretmek ve bu özelliklerin doğruluğunu kontrol etmek.

## 1. Veri hazırlama

Ham veri seti yeniden okunarak `LastRun` sütunu datetime, `LastResults` sütunu Python listesi formatına dönüştürüldü.

Veriler `Id` sütununa göre sıralandı. Her `Name-Cycle` çiftinin ilk çalıştırması seçilerek `prediction_df` isimli tahmin tablosu oluşturuldu.

| Veri | Satır sayısı |
|---|---:|
| Ham çalıştırma tablosu | 25.594 |
| Tahmin tablosu | 22.260 |
| Tahmin hedefinden çıkarılan ek çalıştırmalar | 3.334 |
| Başarılı ilk çalıştırmalar | 18.992 |
| Başarısız ilk çalıştırmalar | 3.268 |

Ek çalıştırmalar ham veri içerisinde korundu. Önceki tamamlanmış turlardaki bütün çalıştırmalar, sonraki turların geçmiş özelliklerinin hesaplanmasında kullanıldı.

## 2. Üretilen özellikler

| Özellik | Açıklama |
|---|---|
| `history_count` | Mevcut turdan önceki toplam çalıştırma sayısı |
| `failure_count` | Mevcut turdan önceki toplam başarısızlık sayısı |
| `failure_rate` | Geçmiş başarısızlıkların geçmiş çalıştırmalara oranı |
| `has_history` | Gözlenen geçmiş çalıştırmanın bulunup bulunmadığı |
| `last_verdict_result` | Önceki turlardaki en son çalıştırmanın sonucu |

### Historical Execution Count

Test ve tur bazında çalıştırma sayıları hesaplandı. `cumsum()` ile birikimli toplam oluşturuldu ve `shift(1)` kullanılarak mevcut turun çalıştırmaları hesaplamadan çıkarıldı.

### Historical Failure Count

Her testin tur bazındaki `Verdict` değerleri toplandı. Birikimli toplam ve kaydırma işlemleri uygulanarak önceki turlardaki toplam başarısızlık sayısı hesaplandı.

### Historical Failure Rate

`failure_count / history_count` işlemiyle geçmiş başarısızlık oranı hesaplandı. Gözlenen geçmişi bulunmayan kayıtlarda varsayılan değer olarak 0 kullanıldı.

### History Availability

Gözlenen geçmiş çalıştırması bulunan testlere 1, bulunmayanlara 0 değeri verildi. Böylece geçmişi olmayan testler ile geçmişinde hiç başarısız olmamış testlerin ayırt edilebilmesi sağlandı.

### Last Execution Result

Her testin her turdaki son çalıştırma sonucu belirlendi. `shift(1)` ile bu sonuç bir sonraki gözlenen tura aktarıldı. Gözlenen geçmişi bulunmayan kayıtlar için 0 varsayılan değeri kullanıldı.

Üretilen özellikler `Name` ve `Cycle` anahtarları üzerinden `left merge` ve `validate="one_to_one"` kullanılarak tahmin tablosuna eklendi.

## 3. Veri sızıntısını önleme

Özellik üretiminde yalnızca mevcut turdan önceki turlarda gözlenen sonuçlar kullanıldı.

- Birikimli hesaplamalardan önce kronolojik sıralama yapıldı.
- Mevcut turun bilgileri `shift(1)` kullanılarak geçmiş hesaplamalarından çıkarıldı.
- Her testin yalnızca kendi geçmiş bilgileri kullanıldı.
- `LastResults` sütunundan doğrudan özellik üretilmedi.
- Veri setinin başlangıcından önceki gözlenemeyen geçmiş hesaplamalara dahil edilmedi.
- Mevcut turdan bilgi taşıyan ara hesaplama sütunları tahmin tablosuna eklenmedi.

`Verdict` hedef değişken olarak korundu. Ham sütunlar tahmin tablosunda bulunsa da model eğitiminde yalnızca belirlenen güvenli özellikler kullanılacaktır.

## 4. Otomatik doğrulama

| Kontrol | Sonuç |
|---|---:|
| Ham veri satır sayısı | 25.594 |
| Tahmin tablosu satır sayısı | 22.260 |
| Tahmin tablosu sütun sayısı | 12 |
| Tekrarlanan test-tur çifti | 0 |
| Eksik değer | 0 |
| Negatif geçmiş çalıştırma sayısı | 0 |
| Negatif geçmiş başarısızlık sayısı | 0 |
| Başarısızlık sayısının çalıştırma sayısını aştığı kayıt | 0 |
| Minimum başarısızlık oranı | 0.0 |
| Maksimum başarısızlık oranı | 1.0 |
| Gözlenen geçmişi bulunan kayıt | 22.171 |
| Gözlenen geçmişi bulunmayan kayıt | 89 |

`assert` kullanılarak otomatik doğrulama kontrolleri oluşturuldu. Bütün kontroller başarıyla tamamlandı.

Notebook çıktısı: `All validation checks passed.`

## 5. Manuel doğrulama

112180 numaralı testin 11. turundaki özellikleri, önceki turlarda gözlenen ham kayıtlarla karşılaştırıldı.

| Özellik | Beklenen | Hesaplanan |
|---|---:|---:|
| history_count | 12 | 12 |
| failure_count | 0 | 0 |
| failure_rate | 0.0 | 0.0 |
| has_history | 1 | 1 |
| last_verdict_result | 0 | 0 |
| Verdict | 1 | 1 |

Hesaplanan değerlerin tamamı beklenen değerlerle eşleşti.

Testin veri setinde gözlenen önceki 12 çalıştırması başarılı olmasına rağmen 11. turun ilk çalıştırması başarısız olmuştur. Bu örnek, geçmiş başarısızlık oranının tek başına bütün başarısızlıkları açıklayamayacağını göstermektedir.

## 6. Kazanımlar

- Test-tur bazlı veri gruplandırma
- Geçmiş bilgilerden sayısal özellik üretme
- Birikimli toplam hesaplama
- Zamansal veri kaydırma
- Birden fazla anahtar üzerinden DataFrame birleştirme
- Birleştirme ilişkilerinin doğrulanması
- Otomatik ve manuel veri doğrulama
- Zamansal veri sızıntısını önleme

## 7. Gün sonu değerlendirmesi

Beş temel geçmiş özelliği başarıyla oluşturuldu. Tahmin tablosunun satır bütünlüğü korundu ve gerçekleştirilen doğrulama kontrollerinde herhangi bir hata bulunmadı.

Notebook, bölüm başlıklarıyla düzenlenerek GitHub üzerinde sürüm kontrolüne alındı.

Henüz model eğitimi gerçekleştirilmedi. Üretilen özelliklerin tahmin performansına katkısı sonraki deneylerde değerlendirilecektir.

## 8. Sonraki adımlar

- Son 5 çalıştırmanın başarısızlık oranı
- Son 10 çalıştırmanın başarısızlık oranı
- Ardışık başarısızlık sayısı
- Son çalıştırmadan itibaren geçen tur sayısı
- Yeni özelliklerin veri sızıntısı açısından doğrulanması