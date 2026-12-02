# Buluş (Makale 1 CNN–LSTM) ile D3 aynı koşulda — teknik rapor

2 Aralık 2026. Ön kayıt: `ON_KAYIT.md` (commit 1b035ee, sonuçlardan önce). Betikler: `run.py`, `run_all.sh`,
`select_fcn.py`, `analyze.py`, `latency.py`. Ham çıktılar: `raw/`. Amaç: Destek Patent'in 183668 sayılı ön araştırma
raporundaki "Uyarılar" maddesi (D1, D2 ve özellikle D3'e göre aynı test koşullarında doğruluk ve hesaplama süresi).

## EN ÜSTTE: buluşun aleyhine olan bulgu

**D3'ün kendi kıyas kolu olan kapalı form (D3, Denklem 10: θ̂ = −∠F̂ − ∠Ĝ), buluşu her kanal hatası düzeyinde
geçiyor ve ~40 kat daha hızlı.** Kanal hatası yokken kapalı form tanım gereği 0° hata veriyor; buluş 2.77–3.90°.
Hatalı kanalda fark küçük (0.21–0.62°) ama her tohumda ve her düzeyde istatistiksel olarak anlamlı, buluşun aleyhine.
Tek örnek gecikmesi: buluş 0.75 ms, kapalı form 0.019 ms (CPU, tek iş parçacığı).
Bu nedenle "buluş, D3'te açıklanan yöntemlere göre beklenmedik bir teknik etki sağlar" iddiası bu verilerle
**desteklenmez**: D3'te açıklanan en basit yöntem buluştan hem doğru hem hızlıdır.

Ayrıca: patent raporundaki 0,08 ms çıkarım süresi GPU'da toplu iş hacmidir; burada aynı ağın tek örnek gecikmesi
CPU'da 0.75 ms ölçüldü (toplu iş hacmi 0.21 ms/örnek).

## Ön kayıtlı birincil sonuç (D3'ün sinir ağına karşı)

Ön kayıttaki karar kuralı sağlandı: buluşun RMSE'si, doğrulamada seçilen D3 ağından her x'te ve üç tohum
eşleşmesinin üçünde de düşük (GA sıfırı dışlıyor). **Ancak D3 ağı bu veride hiç öğrenemedi**: 8 ayarın
hepsinde test RMSE'si ~104°, yani rastgele faz düzeyi (tekdüze hatanın RMSE'si π/√3 = 103.9°). Fark, D3 ağının
kötü bir taban çizgisi olmasından geliyor; bu, buluşun güçlü bir üstünlüğü olarak sunulmamalı (bkz. ek kontrol).

| x | Buluş RMSE (°), tohum 0/1/2 | D3 seçilen | D3 birebir | Kapalı form | Buluş güç (dB, etikete göre) | Kapalı form güç (dB) |
|---|---|---|---|---|---|---|
| 0 | 3.18 / 2.77 / 3.90 | 103.91 / 103.93 / 103.95 | aynı (seçilen = birebir) | 0.00 | −0.007 / −0.006 / −0.008 | 0.000 |
| 0.05 | 13.39 / 13.32 / 13.62 | 103.95 / 103.97 / 103.97 | aynı | 13.00 | −0.205 / −0.203 / −0.206 | −0.198 |
| 0.2 | 27.90 / 27.86 / 27.98 | 103.98 / 104.00 / 104.04 | aynı | 27.61 | −0.891 / −0.890 / −0.893 | −0.882 |
| 0.5 | 48.95 / 48.92 / 48.94 | 103.89 / 104.02 / 103.92 (1000×2) | 104.02 / 104.00 / 104.04 | 48.70 | −2.598 / −2.596 / −2.596 | −2.583 |

Eşli bootstrap (2000, %95 GA), buluş − kapalı form, RMSE (°): x = 0: +3.18 [+3.05, +3.32], +2.77 [+2.68, +2.87],
+3.90 [+3.75, +4.06]; x = 0.05: +0.39 [+0.36, +0.42], +0.31 [+0.29, +0.34], +0.62 [+0.57, +0.67];
x = 0.2: +0.29 [+0.27, +0.32], +0.25 [+0.22, +0.27], +0.37 [+0.33, +0.40];
x = 0.5: +0.25 [+0.21, +0.28], +0.21 [+0.18, +0.24], +0.23 [+0.20, +0.27]. Hepsi sıfırın üstünde (buluş aleyhine).
Buluş − D3 seçilen: −54.9 ile −101.2° arası, hepsi sıfırın altında. Tam liste: `raw/analysis.json`.

Kontrol: x = 0'da buluşun üç tohumu (3.18 / 2.77 / 3.90°) daha önceki bağımsız denetimle (`audit/raw/train/cnnlstm_N32_s*.json`)
birebir aynı; veri, bölme ve reçete doğru kuruldu. Tohum 1'in 2.77°'si makaledeki değerdir.

## Hesaplama süresi (`raw/latency.json`)

CPU Intel Xeon 2.10 GHz, 1 iş parçacığı, PyTorch 2.15; kestirilen kanaldan (karmaşık F̂, Ĝ) faz vektörüne uçtan uca.
Tek örnek: 1000 çağrı × 5 tur, tur medyanlarının medyanı [en küçük, en büyük tur]. Toplu: 6000 örnek tek çağrı.
Yük ortalaması önce 0.42, sonra 0.51.

| Yöntem | Parametre | Tek örnek (ms) | Toplu (µs/örnek) |
|---|---|---|---|
| Buluş (CNN–LSTM) | 162 562 | 0.751 [0.702, 0.805] | 206.9 |
| D3 birebir (200 nöron, 1 katman) | 38 664 | 0.044 [0.042, 0.057] | 2.5 |
| D3 seçilen (1000 nöron, 2 katman; x = 0.5) | 1 194 064 | 0.241 [0.229, 0.280] | 27.1 |
| Kapalı form (D3, Denklem 10) | 0 | 0.019 [0.019, 0.019] | 2.3 |

## Ek kontrol (ön kayıt DIŞI): D3 ağı daha iyi eğitilebilir mi?

BEKLENİYOR

## Yorum (patent sorusu açısından)

BEKLENİYOR

## Sınırlar

- Veri, Makale 1 üretecinin NumPy aktarımı (`audit/scripts/m1_data.py`); MATLAB örnekleriyle aynı değil, aynı dağılımdan bağımsız çekiliş.
- D3 MATLAB'da SCG/LM ile eğitiyor; burada her kol için aynı Adam reçetesi kullanıldı.
- D3'ün kendi deneyinde etiketler tekrar ediyor (L = 100 farklı kanal, her biri S kez gürültüyle örnekleniyor); burada her senaryo farklı.
- Kanal hatası tanımı: eleman başına göreli, F̂_n = F_n + sqrt(x|F_n|²)·CN(0,1).
