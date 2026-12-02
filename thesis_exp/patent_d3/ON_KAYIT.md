# Ön kayıt: patent buluşu (Makale 1 CNN–LSTM) ile D3 (Fondo-Ferreiro ve ark., IEEE Access 2025) aynı koşulda

Tarih: 2 Aralık 2026. Bu dosya, sonuç alınmadan önce commit edilir. Ölçüm fazı 20 Kasım'da kapandı;
bu deney kullanıcının 2 Aralık'taki açık talebiyle açıldı (patent vekili Destek Patent'in 1 Aralık 2026
tarihli 183668 sayılı ön araştırma raporundaki "Uyarılar" maddesine cevap için).

## Soru
Vekilin istediği: buluşun D3'e göre, **aynı test koşullarında**, doğruluk ve hesaplama süresi bakımından
ilave/beklenmedik bir teknik etki sağlayıp sağlamadığı.

## Veri (buluşun kendi ortamı)
- Makale 1 kanal üretecinin NumPy aktarımı `audit/scripts/m1_data.py` (N = 32, 8×4 panel), 40 000 senaryo,
  veri tohumu 42, bölme 70/15/15 (`split`, tohum 42). MATLAB örnekleriyle aynı değil; aynı dağılımdan bağımsız çekiliş.
- Etiket: Makale 1'in etiketi θ_n = wrap(−∠F_n − ∠G_n) (gerçek kanaldan).
- Kanal kestirim hatası (D3'teki CEE; `audit/scripts/step2_baselines.py` ile aynı tanım):
  F̂_n = F_n + sqrt(x |F_n|²) CN(0,1), Ĝ_n aynı biçimde. x ∈ {0, 0.05, 0.2, 0.5}.
  Eğitimde gürültü her epokta yeniden çekilir (tohum 1000·x-indeksi + epok); doğrulama/test için tek, sabit çekiliş
  (tohum 2026). Her kol aynı gürültü çekilişlerini görür.

## Kollar (hepsi aynı veri, aynı gürültü, aynı eğitim reçetesi)
Eğitim reçetesi (Makale 1 / `audit/scripts/m1_train.py`): Adam lr 1e-3, weight decay 1e-4, ×0.5 her 15 epok,
50 epok, batch 256, son epoktaki ağ kullanılır.
1. **Buluş (A):** Makale 1 CNN–LSTM (Conv1D×2 + LSTM(128) + LSTM(64) + eleman başına FC(2)), girdi
   [Re F̂; Im F̂; Re Ĝ; Im Ĝ] (4×N, satır öncelikli), çıktı (sin, cos), half-MSE, atan2. Ayar yapılmaz (buluşun tanımı).
2. **D3 (birebir):** tek gizli katman, 200 nöron, tanh; girdi sin/cos(∠F̂_n), sin/cos(∠Ĝ_n) (4N), çıktı sin/cos (2N),
   MSE, atan2. D3 MATLAB'da SCG/LM ile eğitiyor; burada eşitlik için aynı Adam reçetesi kullanılır (sapma, raporda belirtilir).
3. **D3 (ayarlı, güçlü taban çizgisi):** aynı aile; gizli nöron {200, 1000} × katman {1, 2} × girdi {açı sin/cos, z-skorlu Re/Im}
   = 8 ayar; her x için tohum 0'da **doğrulama** RMSE'siyle seçilir, test kümesinde raporlanır.
4. **Kapalı form (D3'ün "direct" kıyas kolu, Denklem 10):** θ̂ = −∠F̂ − ∠Ĝ. Eğitimsiz.

Tohumlar: eğitim tohumu 0, 1, 2 (A ve D3-ayarlı için üçü; D3-birebir için üçü).

## Ölçütler
- Faz RMSE (derece, sarılı fark, gerçek etikete göre), SR@5°, 95. yüzdelik hata.
- Alınan güç, etikete göre dB (h_d dahil gerçek kanal; Makale 1 tanımı).
- Hesaplama süresi: tek örnek gecikmesi (CPU, 1 iş parçacığı, 1000 çağrı × 5 tur, medyan + tur-arası yayılım) ve
  toplu iş hacmi (6000 örnek tek çağrı). Ölçüm öncesi/sonrası yük ortalaması kaydedilir; ilk değer 0.5 altında olmalı.
- İstatistik: test örnekleri üzerinde eşli bootstrap, 2000 yeniden örnekleme, %95 GA; tohum i ↔ tohum i eşlenir.

## Karar kuralı (önceden)
**Birincil:** "Buluş, D3'e göre aynı koşulda daha doğru" ancak şu durumda yazılır: bir x değerinde,
A'nın RMSE'si D3-ayarlı'dan düşük ve kare-hata farkının %95 GA'sı üç tohum eşleşmesinin üçünde de sıfırı dışlıyor.
Aksi hâlde "üstünlük gösterilemedi" yazılır. D3-birebir ile karşılaştırma ayrıca raporlanır ama tek başına iddia taşımaz
(zayıf taban çizgisi kuralı).
**İkincil:** kapalı form (x'te), alınan güç, gecikme. Sonuç ne çıkarsa çıksın raporlanır; buluş aleyhine bulgu raporun en üstüne yazılır.

## Önceden bilinen ve sonucu etkileyebilecek durumlar
- x = 0'da etiket girdinin eleman bazlı kapalı-form fonksiyonudur; kapalı form tanım gereği 0° hata verir.
- Bu üreteçte komşu elemanların kanal korelasyonu |ρ| ≤ 0.007 (`audit/raw/step5_correlation.json`).
