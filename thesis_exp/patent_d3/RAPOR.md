# Buluş (Makale 1 CNN–LSTM) ile D3 aynı koşulda — teknik rapor

2 Aralık 2026. Ön kayıt: ON_KAYIT.md (commit 1b035ee, sonuçlardan önce). Betikler: run.py, run_all.sh,
select_fcn.py, analyze.py, latency.py. Ham çıktılar: raw/. Amaç: Destek Patent'in 183668 sayılı ön araştırma
raporundaki "Uyarılar" maddesi (D1, D2 ve özellikle D3'e göre aynı test koşullarında doğruluk ve hesaplama süresi).

**Terimler.** *Tekrar*: aynı veri ve ayarlarla yapılan bağımsız eğitim; yalnızca rastgele başlangıç değerleri farklıdır
(dosyalarda s0, s1, s2 = tekrar 1, 2, 3). *x*: kanal kestirim hatası düzeyi (0 = hatasız). *RMSE*: faz hatasının
karesel ortalamasının karekökü (derece). *GA*: %95 güven aralığı. *Doğrudan hesaplama*: D3'te açıklanan, eğitim
gerektirmeyen formül (Denklem 10). *D3 birebir*: D3'teki ağ (200 nöron, 1 gizli katman); *D3 seçilen*: 8 D3 tipi ayar
arasından doğrulama kümesinde en iyi olan.

## EN ÜSTTE: buluşun aleyhine olan bulgu

**D3'te açıklanan doğrudan hesaplama yöntemi (D3, Denklem 10: θ̂ = −∠F̂ − ∠Ĝ; "kapalı form"), buluşu her kanal hatası düzeyinde
geçiyor ve ~40 kat daha hızlı.** Kanal hatası yokken doğrudan hesaplama tanım gereği 0° hata veriyor; buluş 2,77–3,90°.
Hatalı kanalda fark küçük (0,21–0,62°) ama her tekrarda ve her düzeyde istatistiksel olarak anlamlı, buluşun aleyhine.
Tek örnek gecikmesi: buluş 0,75 ms, doğrudan hesaplama 0,019 ms (CPU, tek iş parçacığı).
Bu nedenle "buluş, D3'te açıklanan yöntemlere göre beklenmedik bir teknik etki sağlar" iddiası bu verilerle
**desteklenmez**: D3'te açıklanan en basit yöntem buluştan hem doğru hem hızlıdır.

Ayrıca: patent raporundaki 0,08 ms'yi raporlayan betik (aisy_paket/orijinal/theta_NN_multioutput.m, satır 101–103), tüm
test kümesinin tek seferde (toplu) tahmin süresini örnek sayısına bölüyor; eğitim GPU'da yapılandırılmış (satır 91).
Bu koşunun kayıtlı çıktısı yok. Burada aynı ağın tek örnek gecikmesi CPU'da 0,75 ms ölçüldü (toplu iş hacmi 0,21 ms/örnek).

## Ön kayıtlı birincil sonuç (D3'ün sinir ağına karşı)

Ön kayıttaki karar kuralı sağlandı: buluşun RMSE'si, doğrulamada seçilen D3 ağından her x'te ve üç tekrarın
üçünde de (tekrar i ile tekrar i eşlenerek) düşük (GA sıfırı dışlıyor). **Ancak D3 ağı bu veride hiç öğrenemedi**: 8 ayarın
hepsinde test RMSE'si ~104°, yani rastgele faz düzeyi (tekdüze hatanın RMSE'si π/√3 = 103,9°). Farkın büyük kısmı, D3 ağının bu
reçeteyle öğrenememesinden geliyor; büyüklüğü buluşun üstünlüğü olarak sunulmamalı (bkz. ek kontrol).

| x | Buluş RMSE (°), tekrar 1/2/3 | D3 seçilen | D3 birebir | Doğrudan hesaplama | Buluş güç (dB, etikete göre) | Doğrudan hesaplama güç (dB) |
|---|---|---|---|---|---|---|
| 0 | 3,18 / 2,77 / 3,90 | 103,91 / 103,93 / 103,95 | aynı (seçilen = birebir) | 0,00 | −0,007 / −0,006 / −0,008 | 0,000 |
| 0,05 | 13,39 / 13,32 / 13,62 | 103,95 / 103,97 / 103,97 | aynı | 13,00 | −0,205 / −0,203 / −0,206 | −0,198 |
| 0,2 | 27,90 / 27,86 / 27,98 | 103,98 / 104,00 / 104,04 | aynı | 27,61 | −0,891 / −0,890 / −0,893 | −0,882 |
| 0,5 | 48,95 / 48,92 / 48,94 | 103,89 / 104,02 / 103,92 (1000×2) | 104,02 / 104,00 / 104,04 | 48,70 | −2,598 / −2,596 / −2,596 | −2,583 |

Eşli bootstrap (2000, %95 GA), buluş − doğrudan hesaplama, RMSE (°): x = 0: +3,18 [+3,05; +3,32], +2,77 [+2,68; +2,87],
+3,90 [+3,75; +4,06]; x = 0,05: +0,39 [+0,36; +0,42], +0,31 [+0,29; +0,34], +0,62 [+0,57; +0,67];
x = 0,2: +0,29 [+0,27; +0,32], +0,25 [+0,22; +0,27], +0,37 [+0,33; +0,40];
x = 0,5: +0,25 [+0,21; +0,28], +0,21 [+0,18; +0,24], +0,23 [+0,20; +0,27]. Hepsi sıfırın üstünde (buluş aleyhine).
Buluş − D3 seçilen: −54,9 ile −101,2° arası, hepsi sıfırın altında. Tam liste: raw/analysis.json.

Kontrol: x = 0'da buluşun üç tekrarı (3,18 / 2,77 / 3,90°) daha önceki bağımsız denetimle (audit/raw/train/cnnlstm_N32_s*.json)
birebir aynı; veri, bölme ve reçete doğru kuruldu. Tekrar 2'nin 2,77°'si makaledeki değerdir.

## İkincil doğruluk ölçütleri (ön kayıtlı)

SR@5: eleman başına |hata| < 5° oranı (run.py, raw/*.json → sr5); p95: eleman hatalarının 95. yüzdeliği.
(raw/analysis.json içindeki sr5 farklı tanımlıdır: senaryo başına RMS < 5°; raporda kullanılmadı.)

| x | Buluş SR@5, tekrar 1/2/3 | Buluş p95 (°) | D3 birebir SR@5 | D3 birebir p95 (°) | Doğrudan hesaplama SR@5 | Doğrudan hesaplama p95 (°) |
|---|---|---|---|---|---|---|
| 0 | 0,948 / 0,963 / 0,929 | 5,1 / 4,4 / 5,8 | 0,027–0,028 | 171,0–171,1 | 1,000 | 0,0 |
| 0,05 | 0,296 / 0,297 / 0,294 | 26,2 / 26,1 / 26,4 | 0,027–0,028 | 171,1 | 0,301 | 25,6 |
| 0,2 | 0,150 / 0,150 / 0,149 | 54,8 / 54,7 / 55,0 | 0,028 | 171,1 | 0,150 | 54,3 |
| 0,5 | 0,091 / 0,092 / 0,093 | 99,9 / 99,8 / 99,9 | 0,028 | 171,0–171,1 | 0,092 | 99,3 |

Alınan güçte de doğrudan hesaplama x > 0'da her tekrarda buluştan biraz iyi (buluş − doğrudan hesaplama −0,0055 ile −0,0153 dB, GA'ların hepsi sıfırın altında).

## Hesaplama süresi (raw/latency.json)

CPU Intel Xeon 2,10 GHz, 1 iş parçacığı, PyTorch 2.15; kestirilen kanaldan (karmaşık F̂, Ĝ) faz vektörüne uçtan uca.
Tek örnek: 1000 çağrı × 5 tur, tur medyanlarının medyanı [en küçük, en büyük tur]. Toplu: 6000 örnek tek çağrı.
Yük ortalaması (1/5/15 dk) önce 0,42/1,89/3,01, sonra 0,51/1,86/2,99: ilk değer kurala uyuyor, ama makine ölçümden
hemen önce eğitimle meşguldü. D3 seçilen satırı: x = 0,5'te seçim, hepsi rastgele düzeyde olan ayarlar arasında
doğrulamada birebir D3 ayarından 0,04°, ikinciden 0,001° farkla yapıldı; bu satır yalnızca daha büyük bir tam bağlantılı ağın süresini gösterir.

| Yöntem | Parametre | Tek örnek (ms) | Toplu (µs/örnek) |
|---|---|---|---|
| Buluş (CNN–LSTM) | 162 562 | 0,751 [0,702; 0,805] | 206,9 |
| D3 birebir (200 nöron, 1 katman) | 38 664 | 0,044 [0,042; 0,057] | 2,5 |
| D3 seçilen (1000 nöron, 2 katman; x = 0,5) | 1 194 064 | 0,241 [0,229; 0,280] | 27,1 |
| Doğrudan hesaplama (D3, Denklem 10) | 0 | 0,019 [0,019; 0,019] | 2,3 |

## Ek kontrol (ön kayıt DIŞI): D3 ağı daha iyi eğitilebilir mi?

D3 ağının hiç öğrenmemesi zayıf taban çizgisi şüphesi doğurduğu için, ön kayıttan sonra ayrı, tek tekrarlı bir kontrol yapıldı.
Bu kontrolde ağ daha büyük (1 194 064 parametre; 104°'lik birebir D3 ağı 38 664) ve reçete farklı:
1000 nöron × 2 katman, ağırlık sönümü 0, 200 epok, öğrenme oranı her 50 epokta yarıya (tekrar 1; run.py --wd 0
--epochs 200 --lr_step 50 --suffix _expl_wd0_e200; raw/fcn_*_expl_wd0_e200.json).

| x | Girdi | Doğrulama RMSE (°) | Test RMSE (°) | 200. epokta (eğilim: doğrulama RMSE'si) |
|---|---|---|---|---|
| 0 | açı sin/cos (D3) | 57,11 | 57,22 | hâlâ iyileşiyor (epok 150: 66,73) |
| 0 | Re/Im | 59,03 | 59,01 | hâlâ iyileşiyor (epok 150: 66,89) |
| 0,2 | açı sin/cos (D3) | 82,43 | 82,61 | hâlâ iyileşiyor (epok 150: 87,50) |
| 0,2 | Re/Im | 102,76 | 102,52 | neredeyse öğrenmiyor |

Sonuç: D3 ağı ağırlık sönümü kaldırılıp uzun eğitilince öğrenmeye başlıyor ve 200 epokta da yakınsamamış.
**Ulaşabileceği en iyi değer bu kontrolle belirlenemedi** (daha uzun eğitim, ≥30 dakikalık iş olduğu için onaysız
başlatılmadı). Dolayısıyla "buluş D3 ağından ~100° daha doğru" gibi bir büyüklük iddia edilemez; söylenebilecek olan,
**aynı eğitim bütçesi ve reçetesiyle** buluşun ağının öğrendiği, D3 ağının öğrenemediğidir. Bunun olası nedeni,
etiketin her eleman için yalnızca o elemanın iki açısına bağlı olması (θ_n = −∠F_n − ∠G_n): eleman başına aynı
ağırlıkları kullanan evrişimli yapı bu eşleşmeyi doğrudan görür, tam bağlantılı ağ ise 128 girdinin hangi ikisinin
eşleştiğini kendisi bulmak zorundadır. Bu bir mimari yatkınlık farkıdır; aynı eşleşme, hiç öğrenmeden, doğrudan hesaplamayla tam olarak bulunabilir.

## Yorum (patent sorusu açısından)

1. **D3'ün sinir ağına göre:** Aynı veri, aynı kanal hatası ve aynı eğitim reçetesiyle (buluşun Adam reçetesi; D3 kendi
   makalesinde SCG/LM kullanıyor) buluşun ağı öğreniyor, D3 ağı öğrenemiyor
   (ön kayıtlı kural sağlandı). Ancak D3 ağı daha uzun ve ağırlık sönümsüz eğitilince iyileşmeye devam ediyor; farkın
   büyüklüğü eğitim reçetesine bağlı ve kesin değildir.
2. **D3'te açıklanan doğrudan hesaplama yöntemine (Denklem 10) göre:** Buluş her düzeyde biraz daha kötü ve yaklaşık 40 kat daha yavaş.
   Vekilin "objektif teknik problem" tanımı (kusurlu kanal bilgisi altında doğruluk–gecikme ilişkisi) bakımından buluş,
   D3'ün kendisinde açıklanan eğitimsiz yönteme göre bir iyileşme sağlamıyor.
3. **0,08 ms:** Patent raporunda çıkarım süresi olarak geçen değer, tüm test kümesinin toplu tahmin süresinin örnek
   sayısına bölünmesiyle elde edilmiş (eğitim GPU'da yapılandırılmış, tahminin hangi aygıtta yapıldığı betikte belirtilmemiş; kayıtlı çıktısı yok). Aynı ağın CPU'da tek örnek gecikmesi 0,75 ms.
4. Bu veriler, buluş basamağı itirazını desteklemek için kullanılırsa 2. madde de birlikte sunulmalıdır; yalnızca birinci
   maddeyi sunmak, D3'teki daha iyi yöntemi gizlemek olur.

## Sınırlar ve ön kayıttan sapmalar

- Karar kuralında GA, kare-hata farkı yerine RMSE farkı üzerinden alındı (analyze.py). Karekök tekdüze olduğu için her
  bootstrap örneğinin işareti aynı; "GA sıfırı dışlıyor" testi değişmez.
- Eğitim gürültüsünün rastgele sayı başlangıcı ön kayıttaki "1000·x-indeksi + epok" yerine kodda 1000·x-indeksi + epok + 100000·s
  (s = tekrar numarası − 1; commit fc0dc05'ten beri, sonuçlardan önce). Aynı tekrar numarasındaki kollar aynı gürültüyü görür; değerlendirme çekilişi (2026) herkes için ortak.
- Doğrudan hesaplama eğitimsiz ve deterministiktir (üç tekrarda aynı değer); D3 ayar seçimi yalnızca tekrar 1'de yapıldı.

- Veri, Makale 1 üretecinin NumPy aktarımı (audit/scripts/m1_data.py); MATLAB örnekleriyle aynı değil, aynı dağılımdan bağımsız çekiliş.
- D3 MATLAB'da SCG/LM ile eğitiyor; burada her kol için aynı Adam reçetesi kullanıldı.
- D3'ün kendi deneyinde etiketler tekrar ediyor (L = 100 farklı kanal, her biri S kez gürültüyle örnekleniyor); burada her senaryo farklı.
- Kanal hatası tanımı: eleman başına göreli, F̂_n = F_n + sqrt(x|F_n|²)·CN(0,1).
