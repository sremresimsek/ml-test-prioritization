# 2. Gün — Veri doğrulama ve keşifsel analiz

**Tarih:** 29 Kasım 2026  
**Çalışma:** `notebooks/01_data_understanding.ipynb`

## Amaç

Geçmiş test bilgilerinin kullanılabilirliğini araştırmak, tekrarlı çalıştırmaları anlamak ve tur öncesi tahminde zamansal veri sızıntısı riskini belirlemek.

## 1. Veri tipleri ve kronoloji

`LastRun`, `pd.to_datetime()` ile `datetime64[ns]` tipine dönüştürüldü. `LastResults`, `ast.literal_eval()` ile Python listesine çevrildi; ilk elemanın tipi `list` olarak kontrol edildi. Pandas liste sütununu yine `object` olarak gösterir.

`Id`, `LastRun`, `Cycle` ve her `Name` grubunun `LastRun` değerleri için artan/azalmayan sıra kontrollerinin tamamı `True` döndü. Bu, veri setinin gözlenen sırasını doğrular; `LastRun` alanının iş anlamını tek başına kanıtlamaz.

## 2. Geçmiş sonuç doğrulaması

`groupby("Name")["Verdict"].shift(1)` ile her testin önceki gözlenen sonucu getirildi. Bu sonuç, `LastResults[0]` ile karşılaştırıldı.

| Kontrol | Sonuç |
|---|---:|
| Karşılaştırılabilir kayıt | 25.505 |
| Eşleşen | 25.505 (%100) |
| Eşleşmeyen | 0 |
| Önceki gözlenen kaydı bulunmayan ilk kayıt | 89 |

Bu kontrol yalnızca listenin ilk elemanını doğrular; tüm geçmiş dizisinin içeriğini tek başına kanıtlamaz. İlk kayıtların geçmiş listesinde veri seti öncesinden sonuçlar bulunabilir. Boş liste, tüm elemanların 0/1 olması ve tam geçmiş tutarlılığı ayrıca kontrol edilecektir.

## 3. Aynı turdaki tekrarlar

| Ölçüm | Sonuç |
|---|---:|
| Benzersiz `Name-Cycle` çifti | 22.260 |
| Birden fazla çalıştırma içeren çift | 2.010 |
| İlk çalıştırma dışındaki ek kayıt | 3.334 |
| Bir çiftteki maksimum çalıştırma | 15 |
| İlk sonuç 0, son sonuç 1 olan çift | 319 |
| İlk sonuç 1, son sonuç 0 olan çift | 214 |

Son iki değer yalnızca ilk ve son sonuçları karşılaştırır; ara geçişlerin tamamını saymaz. Ek çalıştırmaların kopya veya otomatik yeniden deneme olduğu varsayılmamıştır.

## 4. Veri sızıntısı riski

112180 numaralı testin 11. turunda `Id=287` başarısız olmuş, `Id=314` kaydının geçmişine bu sonuç eklenmiştir. Tur başlamadan tahmin yapılacağı için ikinci kaydın geçmişini doğrudan girdi olarak kullanmak aynı turdan bilgi sızdırabilir.

Üçüncü gün için yöntem: her test-tur çiftinin ilk çalıştırması tahmin hedefi olarak kullanılacak; geçmiş özellikleri yalnızca önceki tamamlanmış turlardaki gözlenen sonuçlardan üretilecek. Tekrarlar ham veride korunacak ve sonraki turların geçmişine dahil edilebilecektir. Bu yöntem ilk çalıştırmaların önceliklendirilmesini değerlendirir; tüm tekrarları kapsayan gerçek bir CI yürütme planı olduğu iddia edilmeyecektir. Henüz uygulanmadı.

## 5. Keşifsel görselleştirme

- Sınıf dağılımı: 20.638 başarılı, 4.956 başarısız çalıştırma. Sınıf dengesizliği göz önünde bulundurulmalıdır.
- Test bazında başarısızlık oranı: `groupby("Name")["Verdict"].mean()` kullanıldı. Örneğin 112180 testi 394 çalıştırmada 37 kez başarısız oldu (%9,39); 134113 testi 28 çalıştırmanın tamamında başarısız oldu. Oranlar örnek sayısıyla birlikte yorumlanmalıdır.
- Tur bazında başarısızlık sayısı: `groupby("Cycle")["Verdict"].sum()` ile 352 turun tamamı, başarısızlık içermeyenler de dahil, gösterildi.

Grafikler ham çalıştırma düzeyindedir; nihai deney sonuçları değildir. Tüm veri üzerinde keşif yapıldığı için bu özetler nihai değerlendirme bölümüne göre model veya ayar seçmek için kullanılmayacaktır.

## Sonraki adım ve kalan kontroller

İlk çalıştırmalardan bir tahmin tablosu oluşturmak; tüm ham kayıtları koruyarak geçmişi önceki turlarla sınırlamak; küçük örneklerle özellikleri doğrulamak. Model eğitimi henüz başlamadı.
