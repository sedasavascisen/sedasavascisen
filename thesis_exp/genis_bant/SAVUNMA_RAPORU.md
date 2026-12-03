# Geniş bant OFDM: savunma raporu

3 Aralık 2026. Kaynak: ön kayıtlı deney `thesis_exp/genis_bant/` (ön kayıt `ON_KAYIT.md`, 16 Kasım 2026; teknik rapor `REPORT.md`, bağımsız denetimden geçti). Bu rapordaki her sayı ham çıktılardan (`raw/results.json`, `raw/sens200.json`, `raw/g4.json`, `raw/timing.json`) 3 Aralık'ta yeniden hesaplanarak doğrulandı. Yeni ölçüm yapılmadı.

**Terimler.** *K_opt*: optimizasyona alınan alt taşıyıcı sayısı (1 = dar bant). *L*: Adam adım sayısı. *L\**: etkin hızı en yüksek yapan adım sayısı. *Etkin hız*: fazın, kolun kendi hesaplama gecikmesi sonunda eskimiş kanalda, 64 alt taşıyıcı üzerinden ölçülen min-kullanıcı hızı (b/s/Hz). *GA*: eşli bootstrapla %95 güven aralığı (2000 yeniden örnekleme). *Hücre*: bir (bant genişliği, hız, K_opt) bileşimi.

## Savunmada söylenecek ana cümle

> **Geniş bantta hesaplama gecikmesi yalnızca kaç adım atılacağını değil, kaç alt taşıyıcı üzerinden optimize edileceğini de belirliyor.**

Bu cümle tezin savunu cümlesini (gecikme, yöntem sıralamasını belirleyen birinci sınıf bir kısıttır) geniş banda taşır ve ön kayıtlı G2 hipotezine dayanır. Hemen ardından sınır söylenir: dar banttaki içsel optimum bulgusu geniş banda her koşulda taşınmıyor (G1).

## 1. Kurgu

- Tek RIS faz vektörü 64 OFDM alt taşıyıcısının hepsine hizmet eder; optimizasyon K_opt ∈ {1, 4, 16, 64} alt taşıyıcı üzerinden yapılır.
- Bant genişliği 20, 50, 100 MHz; kullanıcı hızı 1,5 m/s ve 10 km/s; 400 senaryo. Ayar seçimi tohum 12'de, raporlama tohum 11'de.
- Her alt taşıyıcıda taze ZF ön kodlayıcı; kusursuz kanal bilgisi; pilot yok.
- Gecikme boş makinede, tek iş parçacığıyla ölçüldü (yük 0,03).

**Adım başına süre** (L = 1, 4, 16 ölçümlerine doğrusal uydurma):

| K_opt | Adım başına (ms) | Sabit (ms) | L = 48 gecikmesi (ms) |
|---|---|---|---|
| 1 | 1,016 | 0,98 | 50,1 |
| 4 | 2,426 | 1,73 | 118,5 |
| 16 | 9,122 | 0,64 | 438,8 |
| 64 | 37,550 | −7,93 | 1794,8 |

K_opt = 16'da bir adım dar banda göre 8,98 kat uzun.

## 2. Sonuçlar

### G2 (ön kayıtlı) TUTTU — ana olumlu bulgu

Doğrulamada seçilen kol ve en iyi dar bant koluna göre farkı (b/s/Hz, %95 GA):

| Bant | Hız | Seçilen | Seçilen − en iyi dar bant |
|---|---|---|---|
| 20 MHz | 1,5 m/s | K4-L4 | +0,013 [−0,025; +0,050] (anlamlı değil) |
| 20 MHz | 10 km/s | K1-L4 | 0 (aynı kol) |
| 50 MHz | 1,5 m/s | K4-L4 | +0,078 [+0,039; +0,115] |
| 50 MHz | 10 km/s | K4-L32 | +0,176 [+0,116; +0,236] |
| 100 MHz | 1,5 m/s | K16-L32 | +0,281 [+0,220; +0,342] |
| 100 MHz | 10 km/s | K16-L32 | +0,294 [+0,229; +0,362] |

- 20 MHz'de dar banttan fazlası anlamlı kazanç getirmiyor; 100 MHz'de K_opt = 16 seçiliyor ve dar bandı anlamlı olarak geçiyor.
- **Ön kayıt dışı duyarlılık** (gecikme ≤ 200 ms ile sınırlı seçim, `sens200.py`): 100 MHz'de K16-L20 (183,4 ms) seçiliyor; dar banda göre +0,239 (1,5 m/s) ve +0,277 (10 km/s). Hüküm değişmiyor.

### G1 (ön kayıtlı) TUTMADI — aleyhte bulgu

- Ölçüt: her (B, K_opt) için L = 48, L\*'tan anlamlı olarak kötü.
- 24 hücrenin yalnızca **7'sinde** sağlandı. İki hücre sınırda (GA üst sınırı +0,001 ve +0,003).
- 6 hücrede L\* = 48, yani taranan aralığın ucunda.
- Dar bant hücrelerinde (K_opt = 1) optimum 3/6 hücrede korunuyor: 20 MHz'de iki hızda ve 50 MHz'de 1,5 m/s'de.
- **Sonuç:** Makale 2'deki içsel optimum iddiası dar bant ve bu kanal modeliyle sınırlı yazılmalı.

### G3 (ön kayıtlı) TUTTU — zayıf

Koordinat inişi her hücrede seçilen kolun 0,227–0,473 b/s/Hz gerisinde. Ancak koordinat inişi ayarlanmadı (varsayılan 8 tarama, 702,97 ms). Hüküm yalnızca "varsayılan koordinat inişi geride" diye okunmalı.

### G4 (keşifsel) — tasarım kuralı geniş bantta

Dar bantta 1,5 m/s'de kalibre edilen kural, kolların tohum 12'deki t = 0 hızları ve ölçülmüş gecikmeleriyle uygulandı:
- 24 hücre: kayıp medyanı %0,81, ortalama %1,68, en kötü %7,97 (100 MHz, 1,5 m/s, K_opt = 16).
- L\*'ı 200 ms içinde olan 12 hücre: medyan %0,91, en kötü %4,95.
- Kural K_opt = 16'da tuhaf seçimler yapıyor (1,5 m/s'de L = 1). Geniş bant için yeniden kalibrasyon gerekir.

## 3. Sınırlar (savunmada kendin söyle)

1. Koordinat inişi ve Adam adım boyu (0,5) ayarlanmadı.
2. 200 ms'yi aşan gecikmeler kanal modelinin korelasyon tabanına düşüyor; bu hücrelerin hızları fiziksel olarak güvenilir değil.
3. L > 16 için gecikme ölçülmedi; üç noktalı doğrusal uydurmadan dışa değerlendirildi.
4. K_opt = 64 değerlendirme ızgarasının kendisi; yalnızca üst referans.
5. Pilot, kestirim hatası ve ön kodlayıcı eskimesi yok; tek kanal modeli.
6. Zamanlama Python'da; mutlak süreler donanımla değişir.
7. Adam kolları yaklaşık 0,3 ms geç değerlendirildi (SU-average süresi iki kez sayıldı); etkisi ihmal edilebilir.

## 4. Jürinin sorabileceği sorular ve cevaplar

| Soru | Cevap |
|---|---|
| Koordinat inişini ayarlamadınız; karşılaştırma adil mi? | Haklı; raporda yazılı. G3'ü yalnızca "varsayılan koordinat inişi geride" diye okuyorum. Ana sonuç G2, Adam'ın kendi kolları arasındaki karşılaştırmaya dayanıyor. |
| Neden tek faz vektörü? Gecikmesi ayarlanabilir RIS ile beam squint çözülmez mi? | Pasif, düşük maliyetli RIS'te eleman başına tek faz var; frekansa bağlı gecikme ayrı donanım ister. Bu çalışma mevcut donanımla ne yapılabileceğini inceliyor; gecikmesi ayarlanabilir RIS gelecek çalışma. |
| Python'da ölçülen süreler gerçek donanımda değişmez mi? | Mutlak değerler değişir. Karar adım süresinin Doppler frekansına oranına bağlı (Makale 2'deki ölçekleme). Donanım hızlanırsa seçilen K_opt ve L kayar; ödünleşim ortadan kalkmaz. |
| K_opt = 64 en iyisi değil mi? | Değerlendirme ızgarasının kendisiyle optimize ediyor; üst referans. Ayrıca adım başına 37,6 ms ile hızla güven ufkunun dışına çıkıyor. |
| 200 ms üstü sonuçlara güvenilir mi? | Hayır; bu yüzden 200 ms ile sınırlı duyarlılık analizi yaptım. Ön kayıt dışı, sonuçlardan sonra yapıldı; G2 değişmiyor. |
| Pilot ve kusurlu kanal bilgisi? | Geniş bantta yok. Dar bantta ayrıca incelendi (Makale 2, §VI-H). Geniş bantta birleştirilmesi gelecek çalışma. |
| L > 16 gecikmeleri ölçüldü mü? | Hayır; doğrusal uydurmadan dışa değerlendirildi. Uydurma ölçülen üç noktada iyi tutuyor ama L = 48 bir dış tahmin. |
| G1 neden tutmadı? | Sınanmamış bir açıklama: alt taşıyıcılar üzerinden ortalama eskimenin etkisini yumuşatıyor; 10 km/s'de kanal birkaç on ms'de modelin korelasyon tabanına iniyor, sonrasında ek bekleme az kaybettiriyor. Bu taban modelin bir özelliği; fiziksel sonuç olarak okunmamalı. |

## 5. Kullanılmaması gereken ifadeler

- "Geniş bantta da içsel optimum var." (G1 tutmadı.)
- "Koordinat inişini yendik." (Ayarlanmadı.)
- "Tasarım kuralı geniş bantta çalışıyor." (En kötü kayıp %7,97.)
- Her sayıyı koşuluyla birlikte ver: bant genişliği, hız, 400 senaryo, eşli bootstrap.

## 6. Kaynak dosyalar

| Ne | Betik | Ham çıktı |
|---|---|---|
| Gecikme ölçümü | `run.py --part timing` | `raw/timing.json` |
| Etkin hız eğrileri, G1–G3 | `run.py --part curves` | `raw/results.json`, `raw/curves.json` |
| G4 | `g4.py` | `raw/g4.json` |
| 200 ms duyarlılık (ön kayıt dışı) | `sens200.py` | `raw/sens200.json` |
