# Ön kayıt: birinci aşama ablasyonu (savunma sunumu, slayt 10 ve AS2)

3 Aralık 2026. Sonuç alınmadan önce commit edilir. Kullanıcı onayı: 3 Aralık ("İkisini de").

## Amaç
Sunumdaki iki iddianın ölçülmüş karşılığını üretmek; ikisinin de depoda ölçüm dosyası yok:
- **C:** "Hibrit CNN–LSTM, yalnız-CNN ve yalnız-LSTM varyantlarından %20,9 / %19,0 iyi" (slayt 10, AS2).
- **D:** "Tam bağlantılı ağda doğrudan fazdan sin/cos'a geçiş 3,95° → 3,41°" (slayt 10).

## Veri ve reçete (değişmez)
- Makale 1 üretecinin NumPy aktarımı (`audit/scripts/m1_data.py`), N = 32, 40 000 senaryo, veri tohumu 42, bölme 70/15/15 (tohum 42).
  Önbellek: `audit/raw/data/m1_N32_n40000_seed42.npz`. Etiket: makalenin etiketi θ = wrap(−∠F − ∠G). Kanal hatası yok.
- Eğitim: `audit/scripts/m1_train.py` reçetesi (MATLAB varsayılanları): Adam 1e-3, weight decay 1e-4, her 15 epokta ×0,5,
  50 epok, batch 256, son epoktaki ağ. Tekrarlar: eğitim tohumu 0, 1, 2.

## Kollar
- **Hibrit (karşılaştırma tabanı):** yayımlanan CNN–LSTM. Yeniden eğitilmez; `thesis_exp/patent_d3/raw/cnnlstm_x0.0_s{0,1,2}`
  kullanılır (aynı veri, bölme, reçete; denetimle birebir aynı: 3,18 / 2,77 / 3,90°).
- **Yalnız-CNN:** hibritten iki LSTM katmanı çıkarılır: Conv1D(4→64,k3)+BN+ReLU, Conv1D(64→64,k3)+BN+ReLU, Dropout(0,2),
  Dropout(0,3), eleman başına FC(64→2). Girdi ve çıktı hibritle aynı (ham Re/Im, sin/cos, half-MSE, atan2).
- **Yalnız-LSTM:** hibritten iki evrişim katmanı çıkarılır: LSTM(4→128), LSTM(128→64), Dropout(0,3), eleman başına FC(64→2).
- **FC açı:** `m1_train.py` FC-DNN (512-BN-ReLU-Drop0,2-512-BN-ReLU-Drop0,2-256-ReLU-N), z-skorlu düz girdi, çıktı açı, MSE.
- **FC sin/cos:** aynı ağ, yalnızca çıktı 2N (sin, cos), half-MSE, atan2.

## Ölçütler ve karar kuralı
Faz RMSE (derece, gerçek etikete göre sarılı fark), SR@5°, alınan güç (etikete göre dB). Eşli bootstrap: test senaryoları
üzerinde 2000 yeniden örnekleme, tohum 0, %95 GA; tekrar i ile tekrar i eşlenir.
- **C:** "Hibrit, X varyantından iyi" ancak RMSE farkının (hibrit − X) GA'sı üç tekrarın üçünde de sıfırın altındaysa yazılır.
  Göreli iyileşme (1 − RMSE_hibrit / RMSE_X) üç tekrarın ortalamasıyla raporlanır ve sunumdaki %20,9 / %19,0 ile yan yana konur.
- **D:** "Sin/cos, aynı FC ağda açıdan iyi" ancak (sin/cos − açı) GA'sı üç tekrarın üçünde de sıfırın altındaysa yazılır.
Sonuç ne çıkarsa çıksın raporlanır; sunumdaki iddiayla çelişen bulgu raporun en üstüne yazılır.

## Önceden bilinenler
- Bu üreteçte komşu eleman korelasyonu |ρ| ≤ 0,007 (`audit/raw/step5_correlation.json`).
- Denetimde FC-DNN açı kolu (tek tekrar) 83,85° verdi (`audit/raw/train/fcdnn_direct_N32_s0.json`).
- Makaledeki varyant tanımları (yalnız-CNN, yalnız-LSTM, FC sin/cos) kaynak kodda bulunamadı; yukarıdaki tanımlar yayımlanan
  mimariden katman çıkarılarak kuruldu ve raporda bu şekilde belirtilir.
