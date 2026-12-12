# Veri kaynağı — ABB Paint Control

## Kaynak ve edinme

- Veri seti: ABB Paint Control (Adaptive Test Case Selection / ATCS)
- Veri sağlayıcısı: ABB Robotics Norway (depo açıklamasına göre)
- Erişilen kopya: https://github.com/yourkevin/atcs-data
- Sabit kaynak commit: `958a7b0a5b50f2ded58c97a7ccf705ee25cd8f6a`
- CSV: https://github.com/yourkevin/atcs-data/blob/958a7b0a5b50f2ded58c97a7ccf705ee25cd8f6a/paintcontrol.csv
- Kaynak lisansı: Depoda MIT lisansı belirtilmektedir ([LICENSE](https://github.com/yourkevin/atcs-data/blob/master/LICENSE)). Veriyi yeniden dağıtmadan önce kapsamı kontrol edilmelidir.
- Yerel dosya: `data/raw/paintcontrol.csv`
- İndirme / ilk inceleme günü: 28 Kasım 2026 (proje çalışma kaydına göre)
- Ayırıcı: `;`
- Dosya boyutu: 13.631.061 bayt
- Yerel SHA-256: `cdf4c0c2bca580acaf7981f2608258cdf480ca821c88aa2eca6c2333c5c6b11a`
- Git blob SHA-1: `9b59ce8e814b05b7260c14be508e6d83946f5557`

## Dosya kimliği doğrulaması

12 Aralık 2026 tarihinde yerel dosya boyutu ve Git blob SHA-1 değeri, sabit kaynak commit'in GitHub tree kaydındaki değerlerle karşılaştırıldı. Her iki değer de eşleşti. Yerel SHA-256 ayrıca kaydedildi. Doğrudan HTTP indirme denemesi DNS/ad çözümleme hatası nedeniyle tamamlanamadığından kaynak dosyanın SHA-256 değeri bağımsız olarak hesaplanmadı. Eşleşme, boyut ve Git blob kimliği üzerinden doğrulandı.

Ham CSV değiştirilmeden saklanır. Dönüştürülen veriler ayrı üretilir. Yerel dosya kimliğini yeniden kontrol etmek için proje kökünde PowerShell ile:

```powershell
(Get-Item .\data\raw\paintcontrol.csv).Length
Get-FileHash .\data\raw\paintcontrol.csv -Algorithm SHA256
git hash-object --no-filters data/raw/paintcontrol.csv
```

Git blob SHA-1, dosyanın Git nesne başlığıyla birlikte hesaplanan kimliğidir; ham dosyanın SHA-1 veya SHA-256 özetiyle aynı kavram değildir.

## Veri sözlüğü

Bir satır, bir testin belirli bir turdaki çalıştırma kaydını temsil eder.

| Alan | Ham veri tipi | Anlamı ve kullanım kararı |
|---|---|---|
| `Id` | int64 | Benzersiz çalıştırma kaydı kimliği; sıralama ve izlenebilirlik, model girdisi değil. |
| `Name` | int64 | Aynı testi farklı çalıştırmalarda tanımlayan kimlik (notebook bulgusu); gruplandırma, sayısal risk özelliği değil. |
| `Duration` | int64 | Kaynağa göre yaklaşık test çalışma süresi; birimi ve tahmin öncesi kullanılabilirliği kesinleştirilmeden risk modeline alınmaz. |
| `LastRun` | object | Kaynakta önceki çalıştırmaya ilişkin zaman olarak açıklanır; kesin anlamı henüz ayrıca doğrulanmadı. Datetime'a dönüştürüldü. |
| `LastResults` | object | Önceki sonuçların en yeniden en eskiye listesi. Metinden Python listesine dönüştürüldü. İlk eleman doğrulandı; tüm geçmiş henüz doğrulanmadı. |
| `Verdict` | int64 | Çalıştırma sonucu; 0 = başarılı, 1 = başarısız. Hedef değişken; mevcut sonuç modele girdi olmaz. |
| `Cycle` | int64 | CI test turu; kronolojik bölümleme ve gruplandırma için kullanılır. |

## Yerel inceleme özeti

Notebook (`notebooks/01_data_understanding.ipynb`) kayıtlı çıktıları: 25.594 çalıştırma, 7 ham sütun, 89 test ve 352 tur. Başarılı 20.638, başarısız 4.956 kayıt. Bu sayılar çalıştırma düzeyindedir, benzersiz test-tur düzeyinde değildir. Ham CSV'de Pandas tarafından tespit edilen eksik değer veya birebir tekrar yoktur.

## Referans

Spieker et al., *Reinforcement Learning for Automatic Test Case Prioritization and Selection in Continuous Integration*, ISSTA 2017. https://arxiv.org/abs/1811.04122

Kaynak bilgileri depo README'si, yerel notebook'un kayıtlı çıktıları, sabit kaynak revizyonunun GitHub tree kaydı ve 20. gün yerel dosya kimliği kontrollerinden derlenmiştir. Bu güncellemede tüm EDA notebook'u yeniden çalıştırılmamıştır.
