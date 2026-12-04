# Birinci aşama ablasyonu: sonuç raporu

4 Aralık 2026. Ön kayıt `ON_KAYIT.md` (commit ab710c1, sonuçlardan önce). Betikler `run.py`, `analyze.py`, `run_all.sh`, `resume.sh`. Ham çıktılar `raw/`; istatistik `raw/analysis.json`.

## EN ÜSTTE: sunumdaki iddialarla çelişen bulgular

1. **Sunumdaki "tam bağlantılı ağda 3,95° → 3,41°" bu üreteçte üretilemiyor.**
   - Aynı tam bağlantılı ağ doğrudan açıyla 83,6–84,0°, sin/cos ile 73,3–78,8° hata veriyor.
   - Yönün kendisi doğru: sin/cos her tekrarda anlamlı olarak daha iyi.
   - Ama iki kol da makaledeki değerlerden çok uzak.
2. **Sunumdaki "yalnız-LSTM'den %19,0 iyi" bu tanımla karşılaştırılamaz.**
   - Evrişim katmanları çıkarılmış ağ (iki LSTM katmanı ve eleman başına çıkış) bu reçeteyle hiç öğrenmiyor: 103,9°, yani rastgele faz düzeyi.
   - Makaledeki varyantın tanımı kaynak kodda yok. Farklı bir tanımla farklı bir sonuç çıkabilir.
3. **Sunumdaki "yalnız-CNN'den %20,9 iyi" yönünde tutuyor, büyüklüğü farklı.**
   - Hibrit, yalnız-CNN'den her tekrarda anlamlı olarak daha doğru.
   - Göreli iyileşme ortalama %37,2; sunumda %20,9.

## Sonuçlar (3 tekrar)

| Kol | Parametre | RMSE (°), tekrar 1/2/3 | SR@5, tekrar 1/2/3 | Alınan güç, etikete göre (dB) |
|---|---|---|---|---|
| Hibrit CNN–LSTM (yayımlanan) | 162 562 | 3,18 / 2,77 / 3,90 | 0,948 / 0,963 / 0,929 | −0,007 / −0,006 / −0,008 |
| Yalnız-CNN | 13 570 | 5,54 / 5,04 / 5,13 | 0,786 / 0,815 / 0,798 | −0,022 / −0,019 / −0,019 |
| Yalnız-LSTM | 118 402 | 103,87 / 103,93 / 103,89 | 0,028 / 0,027 / 0,028 | −9,931 / −9,991 / −9,944 |
| Tam bağlantılı, açı | 470 304 | 83,85 / 83,60 / 84,04 | 0,067 / 0,068 / 0,066 | −6,434 / −6,456 / −6,520 |
| Tam bağlantılı, sin/cos | 478 528 | 78,79 / 73,33 / 77,29 | 0,114 / 0,117 / 0,095 | −6,271 / −5,403 / −6,182 |

Eşli bootstrap, RMSE farkı (°), %95 GA, tekrar i ile tekrar i:

| Karşılaştırma | Tekrar 1 | Tekrar 2 | Tekrar 3 | Ön kayıtlı kural |
|---|---|---|---|---|
| Hibrit − yalnız-CNN | −2,36 [−2,51; −2,22] | −2,27 [−2,40; −2,14] | −1,23 [−1,39; −1,07] | Sağlandı; göreli iyileşme ort. %37,2 |
| Hibrit − yalnız-LSTM | −100,69 [−100,94; −100,43] | −101,16 [−101,40; −100,93] | −99,98 [−100,23; −99,72] | Sağlandı, ama yalnız-LSTM öğrenmiyor; göreli %96,8 anlamlı bir büyüklük değil |
| Sin/cos − açı (tam bağlantılı) | −5,06 [−5,38; −4,75] | −10,27 [−10,59; −9,98] | −6,75 [−7,09; −6,42] | Sağlandı |

## Yorum

- **Evrişim katmanları gerekli.** Yalnız-CNN 5,0–5,5°'ye iniyor, LSTM'siz de iyi çalışıyor. Yalnız-LSTM hiç öğrenmiyor. LSTM katmanları evrişimin üstüne hatayı 1,2–2,4° daha azaltıyor.
- **Bu, "uzamsal ilişki" kanıtı değildir.** Etiket her eleman için yalnızca o elemanın iki açısına bağlı (θ_n = −∠F_n − ∠G_n). Elemanlar arasında aynı ağırlıkları kullanan evrişim bu eleman bazlı eşlemeyi doğrudan öğreniyor. Komşu eleman korelasyonu |ρ| ≤ 0,007 (`audit/raw/step5_correlation.json`). Patent karşılaştırmasındaki açıklamayla aynı (`thesis_exp/patent_d3/RAPOR.md`).
- **Gösterim (sin/cos) etkisi tutarlı.** Tam bağlantılı ağda da sin/cos her tekrarda daha iyi. Ama bu ağ bu veride eşlemeyi öğrenemiyor, dolayısıyla yalnızca yönü destekler.

## Sınırlar ve ön kayıttan sapmalar

- Varyant tanımları makaledeki kaynak kodda yok. Burada yayımlanan mimariden katman çıkarılarak kuruldu.
- Hibrit yeniden eğitilmedi. `thesis_exp/patent_d3/raw/cnnlstm_x0.0_s*` kullanıldı; bu dosyalar denetimdeki değerlerle birebir aynı.
- Çalışma ortamı iki kez yeniden başladı. Yarıda kalan eğitimler aynı tohumla baştan koşuldu (`resume.sh`).
- Yalnız-LSTM tekrar 2, 2 yerine 4 iş parçacığıyla koşuldu. Bu kol rastgele düzeyde olduğu için sonuca etkisi yok.
- Yalnız-LSTM eğitimi sonlara doğru epok başına 8 saniyeden yaklaşık 290 saniyeye yavaşladı. Nedeni araştırılmadı; olası açıklama doygun LSTM'de denormal sayılar.
- Veri, makale üretecinin NumPy aktarımı. MATLAB örnekleriyle aynı değil, aynı dağılımdan bağımsız çekiliş.
