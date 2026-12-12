# Tez kod denetimi (Aralık 2026)

12 Aralık 2026. Görev tanımı: `Claude_Code_Kod_Denetimi_Promptu.md`. Bu denetimde yalnızca kod okundu, betikler çalıştırıldı ve rapor yazıldı. Sonuç dosyalarına, ham çıktılara, makaleye ve teze dokunulmadı.

**İncelenen kaynaklar**
- [A] deposu: `github.com/sedasavascisen/RIS-Phase-Discontinuity-Dataset`, commit `61531b5`, klon `/home/user/ris-phase-discontinuity-dataset`.
- [A]'nın yayımlanmış PDF'i: `audit/raw/sources/aisy2026_published.pdf`.
- Depoda olmayan MATLAB dosyalarının yerel kopyaları: `aisy_paket/orijinal/`. Bunlar `theta_NN_multioutput.m`, `RIS_dataset_large_2D_UPDATED.m` ve ölçeklenebilirlik betikleri; kullanıcının daha önce yüklediği zip'ten geliyor.
- [B] deposu: `/home/user/ris-latency-mobility` ve tezin tam deposu.

**Yeniden üretim betikleri:** `audit/denetim_2026_12/*.py`. Ham çıktılar `audit/denetim_2026_12/raw/*.json` dosyalarında.

**Ortam ve sınır:**
- Bu ortamda MATLAB yok. [A]'nın üreteci NumPy'a aktarıldı (`audit/scripts/m1_data.py`) ve 40 000 senaryo, tohum 42 ile çalıştırıldı.
- Bu, MATLAB'ın `rng(42)` örnekleriyle aynı veri değil, aynı dağılımdan bağımsız bir çekiliştir. Sayılar istatistik düzeyinde karşılaştırılabilir, bit düzeyinde karşılaştırılamaz.
- Bu oturum kullanıcının bilgisayarına bağlı değil. "Yerel dosyaları ara" adımı yalnızca bu bulut ortamında yapılabildi (bkz. §3).

## 1. Özet çizelge

| # | Konu | Tezdeki değer | Koddan elde edilen | Sınıf | Kanıt |
|---|---|---|---|---|---|
| 1a | \|F_n\| ortalama / std / en büyük | 0,031 ± 0,018 / 0,022 / 0,21 | 0,096 / 0,092 / 2,25. Bu istatistiği hesaplayan satır hiçbir betikte yok | TUTARSIZ | `m1_stats.json`; grep sonucu §2.1 |
| 1b | RIS'siz SNR (ortanca) | ≈ 8 dB (0–20) | 4,8 dB (%5–95: −8,0 … 18,1) | TUTARSIZ | `github RIS_dataset_large_2D.m:245-249` |
| 1c | RIS'li SNR (etiket, ortanca) | ≈ 25 dB (10–40) | 16,9 dB (etiket), 18,8 dB (gerçek optimum) | TUTARSIZ | aynı dosya :252-263 |
| 1d | RIS kazancı (ortanca) | 17 dB | 12,05 dB (betiğin tanımı: ortancaların farkı); gerçek optimumla 13,99 dB | TUTARSIZ | aynı dosya :264-265 |
| 1e | 17,9 / 18,4 dB | Bölüm 6 | Üreten betik bulunamadı | BELİRSİZ | §2.1 |
| 1f | Etiket istatistikleri | ort ≈ 0, std 1,814, çarpıklık 0,003, basıklık 1,80 | 0,0005 / 1,8128 / −0,0007 / 1,801 | TUTARLI | aynı dosya :225-232 |
| 2 | KS testi p > 0,05 | düzgün dağılımla tutarlı | Koddaki çağrı standart normale karşı sınıyor: p = 0 (D = 0,50). Düzgün dağılıma karşı p = 0,854 | TUTARSIZ (kod) | aynı dosya :235-236 |
| 3 | "Örnekler arası ilişki < 0,10" | < 0,10 | Kod 1. ve 2. eleman arasındaki ilişkiyi hesaplıyor. Tüm veride 0,024; 500'lük alt örneklemde \|r\| ortanca 0,074, %95'lik değer 0,209, alt örneklemlerin yalnızca %64'ünde < 0,10 | TUTARLI (tanım) / BELİRSİZ (değer) | aynı dosya :239-242; `m1_corr.json` |
| 4 | Parametre sayısı ve eğitim ayarları | 727 360; AdamW, yığın 64, He/dik ilklendirme | Yayımlanan PyTorch modeli 822 976; MATLAB ana betiği 162 562 (PyTorch). Tezin mimarisi birebir kurulunca 728 128, tek sapmayla 727 360. Hiçbir betik AdamW, yığın 64 veya He/dik ilklendirme kullanmıyor | TUTARSIZ | `train_cnn_lstm.py:93-116,197,227`; `theta_NN_multioutput.m:56-91`; `params.json` |
| 5 | Doğrudan fazlı modeller: 3,95° (iki ayrı model) | Çizelge 6.1 ve 6.2'de aynı sayı | İkisi için de sonuç dosyası ya da eğitim kaydı yok. FC-DNN'in MATLAB betiği var, çıktısı kaydedilmemiş. "Aynı mimaride doğrudan faz" CNN–LSTM'inin betiği bulunamadı. Aynı üreteçte FC-DNN doğrudan: 83,6–84,0° | TUTARSIZ / BELİRSİZ | `transformer_baseline.m:113-144`; makale PDF Tablo 1 ve 6 |
| 6a | CD/AO 3,50°; CD 3,49 / 3,20° | Çizelge 6.1 | Bu sayılar koda elle yazılmış. Ölçüldüğünde: kaymasız 102,4–102,9°, ∠h_d kadar kaymayla 32,0 / 12,2 / 2,4°, en iyi ortak kaymayla 1,08 / 0,26 / 0,04° | TUTARSIZ | `baseline_fairness_K_analysis.m.txt:41-42`; `m1_klasik.json` |
| 6b | AO, PGD, WMMSE, PSO, SPA | 3,50 / 4,00 / 4,00 / 4,50 / 5,00° | Bu dört betik faz RMSE'si değil, \|h_d + ΣG·F − h_eff\| üzerinden bir "RMSE" basıyor. AO, CD ile aynı güncelleme. WMMSE sabit adımlı bir gradyan adımı. PGD ve WMMSE fazı neredeyse hiç değiştirmiyor (etikete göre −9,7 dB) | TUTARSIZ | `ris_AO.m.txt:26-28` vb.; `m1_klasik.json` |
| 7 | CNN-Transformer gecikmesi | 1,1 ms (tez) | Makalede üç farklı değer var: 0,11 ms (Tablo 3, 6), 1,1 ms (Şekil 1, Tablo 8 notu), 0,17 ms (§3.2.1). Ölçüm çıktısı kayıtlı değil | BELİRSİZ | makale PDF; `transformer_baseline.m:101-103` |
| 8 | 0,08 ms (i7-9700K CPU, tek ileri geçiş) | 0,08 ms | İki betik de toplu tahmin süresini örnek sayısına bölüyor. MATLAB ortamı GPU'ya ayarlı; README "Expected output (N=32, GPU)" diyor. Aynı ağ CPU'da, tek iş parçacığıyla, tek örnekte 0,64 ms | TUTARSIZ | `train_cnn_lstm.py:266-283`; `theta_NN_multioutput.m:91,101-103`; `m1_gecikme.json` |
| 9 | Ölçeklenebilirlik 0,08 / 0,16 / 0,32 / 0,64 ms | ölçülmüş | Değerler betiklere elle yazılmış; tam ×2 artış bir hesap, ölçüm değil. Gizli boyut kuralı N = 64 ve 256'da belirsiz (log₂ tam .5) | TUTARSIZ | `Scalability Analysis.m.txt:10-21`; `scalability_analysis_zip.m:9-18` |
| 10.1 | Adam gecikmesi (Çizelge 6.6) | L × 1,664; L = 12 → 20,0 | L × 13,3/8 = 1,6625 ms/adım (12 × 1,6625 = 19,95 → 20,0). SU-average başlangıcı (0,42 ms) eklenmiyor; Denklem 5.13 ve EK-1 ekliyor | TUTARSIZ | `thesis_exp/makale2_revizyon/make_paper_assets.py:62-71` |
| 10.2 | CD tarama süresi | 880,8 ms / 8 = 110,1; Çizelge 5.2'de 107 | 880,8 ms, erken duran tek senaryonun ölçümü ve 6 tarama içeriyor (146,8 ms/tarama). 107 ms ayrı bir ölçüm: 1 taramalık bütçe, 10 senaryo (106,74) | TUTARSIZ | `ris_mu/mumiso/baselines.py:207`; `madde10/cd_tarama_say.json`; `results/mumiso_cd_budget.json` |
| 10.3 | T₀ | kural 0,30; yaşlanma 0,42 | 0,30 `rule.py:12`'de sabit; geniş bant 0,2967 (yeniden ölçüm); 0,4227 yaşlanma tablosunda Adam'a eklenmiyor | TUTARSIZ (etkisi küçük) | `thesis_exp/tasarim_kurali/rule.py:12` |
| 10.4 | Statik küme (4200/900/900, 600 test) | — | 400'lük Adam doğrulama kümesi, öğrenilen ağın 500'lük kümesinin alt kümesi. 600 betik varsayılanı; gerekçesi bulunamadı | TUTARLI (gerekçe eksik) | `madde10/MADDE10.md` §4 |
| 10.5 | EK-1: ön kodlayıcı ve gecikme | "taze ZF"; (1, 4) 5,3 mü 5,4 mü | "zf" adıyla MMSE düzenlileştirmeli RZF kullanılıyor (λ = Kσ²/P). (1, 4) gecikmesi uydurmadan 5,346 → 5,3 ms; ölçülen 5,39 kullanılmıyor. Başlangıç süresi iki kez sayılıyor. Dar bant en iyisi tohum 12'de seçiliyor | TUTARSIZ | `ris_mu/mumiso/system.py:236,241`; `thesis_exp/genis_bant/run.py:52,75` |
| 10.6 | İnce ızgara (40 ms'ye kadar 0,5 ms) | L = 48 ≈ 80 ms | 40 ms'den sonra 45–100 ms arası 5 ms adım; L = 48 (79,8 ms), 75 ile 80 ms arasında doğrusal ara değerleme (ağırlık 0,96). Tam değere fark 0,0003 b/s/Hz | TUTARSIZ (tanım eksik) | `madde10/l48_interp.json` |
| 10.7 | Şekil 6.7a, ×0,96 | model ×0,96 | İki depoda da 0,96 çarpanı yok; makaledeki model eğrisi kapalı formla aynı. Tezin şekil betiği depoda yok. (10.6'daki 0,96 bir ara değerleme ağırlığı; ilgisi olabilir, doğrulanamadı) | BELİRSİZ | `madde10/MADDE10.md` §7 |
| 10.8 | Ek kayıp, LoS'ta negatif | 6 m'de ≈ −2,1 dB | Sıfırda kırpılmıyor: 6 m'de −2,101 dB | TUTARLI | `release/ris-latency-mobility/ris_mu/pathloss.py:108` |
| 10.9 | Tohum 11/12/13, tekrarlanabilirlik | sabit | `default_rng(seed)`; kısa tarama aynı süreçte iki kez ve ayrı süreçte koşturuldu, SHA-256 aynı | TUTARLI | `ris_mu/channel.py:97`; `madde10/ayri_surec.json` |

## 2. Ayrıntı

### 2.1 Çizelge 4.3: genlik ve SNR

**Kanal üretimi** (`github RIS_dataset_large_2D.m:111-182`)
- BS ve UE odada düzgün dağılımla çekiliyor; yükseklikler 1–2 m (:115-120).
- Saçıcılar oda hacminde düzgün dağılıyor (:125-127).
- h_d = α_d·e^{−jkd}/d, α_d ~ CN(0,1) (:132-134).
- F_n'nin LoS terimi α_{F,n}·e^{−jkd}/d (:148-153). Saçılma terimi β·CN(0,1)·e^{−jk(d₁+d₂)}/(d₁d₂) ve L = 6 (:158-171). G_n de aynı biçimde.
- Kanal ifadelerindeki ölçekler:
  - **λ/(4π) çarpanı yok.** Referans uzaklık da yok; genlik doğrudan 1/d.
  - √N ya da 1/N normalleştirmesi yok.
  - β = 0,15, her saçılma yolunun genliğine çarpılıyor.
  - Saçıcı–eleman uzaklığı için alt sınır yok. Bu yüzden saçıcı elemana çok yakınsa 1/(d₁d₂) büyüyor; \|F\|'nin en büyük değeri 2,25 çıkıyor.

**SNR tanımları**
- RIS'siz SNR: P·\|h_d\|²/σ², 10·log10 (:245-246).
- RIS'li SNR: P·\|h_d + Σ G_n e^{jθ_n} F_n\|²/σ², etiket θ ile (:257-259). :255'teki hatalı satırın üzerine :257 yazıyor; sonuca etkisi yok.
- RIS kazancı: median(SNR_RIS) − median(SNR_noRIS), yani ortancaların farkı (:264-265). Örnek başına kazancın ortancası değil.

**Yeniden üretim** (S = 40 000; `audit/denetim_2026_12/m1_stats.py` → `raw/m1_stats.json`):

| Büyüklük | Tez | Yeniden üretim |
|---|---|---|
| \|F\| ortalama / std / en büyük | 0,031 / 0,022 / 0,21 | 0,0963 / 0,0921 / 2,248 |
| \|G\| ortalama / en büyük | 0,029 / 0,19 | 0,0972 / 2,468 |
| RIS'siz SNR ortanca (%5–%95) | ≈ 8 (0–20) dB | 4,82 (−7,95 … 18,07) dB |
| RIS'li SNR, etiket | ≈ 25 dB | 16,87 dB |
| RIS'li SNR, gerçek optimum (∠h_d hizalı) | — | 18,81 dB |
| RIS kazancı, betiğin tanımı (etiket / optimum) | 17 dB | 12,05 / 13,99 dB |
| Örnek başına kazanç ortalaması (etiket / optimum) | — | 12,40 / 14,59 dB |

**Fiziksel kontrol:**
- CN(0,1) katsayının beklenen genliği E\|α\| = √π/2 = 0,886.
- Ortalama \|F\| = 0,031 olması için ortalama uzaklığın 0,886/0,031 = 28,6 m olması gerekir.
- Bu odada BS'nin RIS merkezine ortalama uzaklığı 12,0 m. Yalnızca LoS terimiyle bile E\|F\| ≈ 0,097 çıkıyor.
- Yani 0,031, bu kodun ürettiği kanalla elde edilemez.

**Arama sonucu:**
- `abs(F)` ya da `mean(abs(F))` hesaplayan satır [A] deposunda ve yerel kopyalarda yok (`grep -n "abs(F\|mean(abs" *.m *.txt` yalnızca SR hesabını buluyor).
- 17,9 dB ve 18,4 dB değerleri hiçbir betikte geçmiyor. Makalede geçtikleri yerler: Sonuç §2, "18.4 dB gain over no-RIS baseline (optimal closed-form: 17.9 dB)".
- Etiket, optimumdan ortalama 2,2 dB düşük (`audit/raw/step1_label_optimality.json`). Bu yüzden "CNN–LSTM 18,4 > kapalı form 17,9" sıralaması, etiketi öğrenen bir ağ için beklenmez.

### 2.2 Kolmogorov–Smirnov

Kod (`github RIS_dataset_large_2D.m:235-236`):
```matlab
theta_normalized = (theta_flat - (-pi)) / (2*pi);
[~, p_ks] = kstest(theta_normalized);
```
`theta_flat = THETA(:)` bütün etiketler: n = 40 000 × 32 = 1 280 000. `RIS_dataset_large_2D_UPDATED.m:151`'de aynı çağrı var.

MATLAB'de `kstest(x)` varsayılan olarak standart normale karşı sınar. SciPy'de aynı üç test (`m1_stats.json`):

| Çağrı | n | p |
|---|---|---|
| `kstest(theta_normalized)`, standart normal | 1 280 000 | 0 (D = 0,500) |
| `kstest(theta_normalized, Uniform(0,1))` | 1 280 000 | 0,854 |
| `kstest(theta, Uniform(−π, π))` | 1 280 000 | 0,854 |
| Düzgün, 1000'lik alt örneklem | 1000 | 0,911 |
| Standart normal, 1000'lik alt örneklem | 1000 | 1,7·10⁻²³² |

**Sonuç:** Kodda yazılı çağrı p ≈ 0 verir. Raporlanan "p > 0,05" ancak düzgün dağılıma karşı yapılmış bir testten gelebilir. Bu çağrı kodda yok.

Etiket θ = −∠G − ∠F ve fazlar sürekli düzgün dağılımlı olduğundan düzgün dağılım tanım gereği beklenir. Bu yüzden test bilgi taşımaz.

### 2.3 "Örnekler arası ilişki < 0,10"

Kod (`github RIS_dataset_large_2D.m:240-242`):
```matlab
sample_idx = randsample(numSamples, min(500, numSamples));
corr_F = corr(real(F(sample_idx, 1)), real(F(sample_idx, 2)));
```
Bu, 500 rastgele senaryoda **1. ve 2. elemanın** F'sinin gerçel kısımları arasındaki ilişki. Tezdeki "komşu elemanlar arası ilişki" düzeltmesi tanım olarak doğru.

Değer (`m1_corr.py` → `raw/m1_corr.json`):
- Tüm veride 0,024; karmaşık ilişki 0,013.
- 1000 farklı 500'lük alt örneklemde \|r\|'nin ortancası 0,074, %95'lik değeri 0,209. Alt örneklemlerin yalnızca %64'ünde < 0,10.
- Tek bir 500'lük çekiliş (tohum 0) 0,19 verdi.

**Sonuç:** "< 0,10" tek bir çekilişe bağlı. Önerilen ifade: *tüm veride 0,024*.

### 2.4 Mimari ve parametre sayısı

`audit/denetim_2026_12/tez_mimarisi.py` → `raw/params.json` (model kuruldu, eğitilmedi):

| Model | CNN | LSTM | İzdüşüm | TB | Toplam |
|---|---|---|---|---|---|
| Yayımlanan `train_cnn_lstm.py` | 13 440 | 231 424 (64→128→128, iki katman da 128) | 8 256 | 569 856 (256-128-64-64) | **822 976** |
| Tezin Çizelge 4.1'i, PyTorch | 13 440 | 148 992 (99 328 + 49 664) | — | 565 696 | **728 128** |
| Tez, tek LSTM sapmasıyla | | 148 224 | | | **727 360** |
| `theta_NN_multioutput.m` (MATLAB ana betiği) | Conv-BN-ReLU ×2, LSTM(128) → LSTM(64), eleman başına FC(2) | | | | 162 562 (PyTorch), 161 794 (MATLAB) |

**Eğitim ayarları:**
- `train_cnn_lstm.py` (:197-228, :168): Adam (AdamW değil), weight decay yok, yığın 256, MultiStepLR [15, 30, 45] × 0,5, gradyan normu kırpma 1,0, en iyi doğrulama denetim noktası, PyTorch varsayılan ilklendirmesi.
- `theta_NN_multioutput.m` (:80-91): `adam`, 50 dönem, yığın 256, lr 1e-3, ×0,5 her 15 dönemde, L2 varsayılanı 1e-4, `ExecutionEnvironment = 'gpu'`.
- Tezdeki "AdamW, yığın 64, He / dik ilklendirme" hiçbir betikte yok.

**`theta_NN_multioutput.m`:** README ana eğitim betiği olarak gösteriyor ama depoda yok. Kullanıcının yüklediği zip'te var (`aisy_paket/orijinal/theta_NN_multioutput.m`).

**Kaydedilmiş model:** Bu ortamda [A]'ya ait `.pt`, `.pth`, `.mat` ya da `.h5` dosyası yok. `find / -name "*.pth" -o -name "*.h5" …` yalnızca tezin kendi yeniden eğitimlerini ve ilgisiz dosyaları buldu.

**2,77° hangi modelden geliyor:** Elde kaydedilmiş model olmadığı için kesin söylenemez. Ancak MATLAB ana betiğinin mimarisi (162 K) PyTorch'a aktarılıp aynı reçeteyle 3 tohum eğitildiğinde 3,18 / 2,77 / 3,90° çıkıyor (`audit/raw/train/cnnlstm_N32_s*.json`). Yani 2,77°, tezdeki 727 K'lık mimariyle değil, MATLAB betiğinin 162 K'lık mimarisiyle uyumlu.

### 2.5 Doğrudan fazlı modeller ve 3,95°

- Makale Tablo 1: "A baseline model with identical architecture but direct phase output … 3.95° → 2.77° (29.9%)".
- Makale Tablo 6: FC-DNN (direct θ) 3.95 ± 1.71.
- **İki farklı model için aynı sayı veriliyor.** İkisinin de sonuç dosyası ya da eğitim kaydı yok.
- FC-DNN'in betiği var (`transformer_baseline.m:113-144`, 512-512-256-N, doğrudan θ); RMSE'yi ekrana yazıyor ama kaydetmiyor.
- "Aynı mimaride doğrudan faz" CNN–LSTM'inin betiği bulunamadı.
- Aynı üreteçte FC-DNN doğrudan θ, 3 tekrar: 83,85 / 83,60 / 84,04° (`thesis_exp/savunma/ablasyon/raw/fc_angle_s*.json`).
- **Sonuç:** "%29,9'luk aynı-mimari kazancı" kanıtlanamıyor. 3,95 büyük olasılıkla FC-DNN satırının kopyası, ama bu da doğrulanamadı.
- Aynı mimaride sin/cos'un doğrudan açıya üstünlüğü başka veride ölçüldü: tez §6.4, `results/sumiso_representation.json`.

### 2.6 Klasik yöntemler

**Elle yazılmış değerler:**
- `baseline_fairness_K_analysis.m.txt:41-42`: `RMSE_CD_paper = [3.50, 3.49, 3.20]; TIME_CD_paper = [0.15, 0.60, 1.50];`
- `aisy_paket/orijinal/baseline_fairness_K_analysis_v2_sekil.m:10, 126`: aynı sayılar şekil etiketi olarak.
- AO, PGD, WMMSE, PSO ve SPA için tezdeki 3,50 / 4,00 / 4,00 / 4,50 / 5,00°'yi basan bir satır yok.

**Metrik tanımları:**
- `ris_CD.m` faz RMSE'sini etikete göre ve kaymasız hesaplıyor (:39-44).
- AO, PGD, WMMSE, PSO ve SPA ise şunu basıyor: `h_eff_true = h_d + sum(G.*F,2); MSE = mean(abs(h_eff_true - h_eff_est).^2)` (ör. `ris_AO.m.txt:26-28`). Bu, fazların sıfır olduğu kanala uzaklıktır; faz doğruluğu değildir.

**Güncelleme kuralları:**
- `ris_AO.m.txt`'deki güncelleme `ris_CD.m` ile satır satır aynı; varsayılan tur sayısı 1.
- `ris_WMMSE.m.txt`, Shi ve ark.'nın WMMSE'si değil: eleman başına, sabit adımlı (0,1) bir faz gradyan adımı, tur başına kanal bir kez güncelleniyor.
- `ris_PGD.m.txt`'de adım `conj(h)*a`. |h|²'nin gradyanı a*·h olduğu için yön hatalı. Sonuçta faz neredeyse hiç değişmiyor.

**Ölçüm** (500 test senaryosu; `m1_klasik.py` → `raw/m1_klasik.json`):

| Yöntem | (i) kaymasız | (ii) ∠h_d kadar | (iii) en iyi ortak kayma | Depodaki "RMSE" | Güç, etikete göre |
|---|---|---|---|---|---|
| CD I = 5 (= AO I = 5) | 102,38° | 32,02° | 1,08° | 0,385 | +2,14 dB |
| CD I = 20 | 102,93° | 12,17° | 0,26° | 0,415 | +2,20 dB |
| CD I = 50 | 102,91° | 2,41° | 0,04° | 0,421 | +2,21 dB |
| AO I = 1 (varsayılan) | 102,47° | 48,01° | 5,90° | 0,359 | +1,96 dB |
| SPA | 102,91° | 0,00° | 0,00° | 0,422 | +2,21 dB |
| PGD (varsayılan) | 103,92° | 104,12° | 93,70° | 0,024 | −9,73 dB |
| WMMSE (varsayılan) | 103,89° | 104,05° | 93,63° | 0,004 | −9,65 dB |
| PSO (varsayılan) | 104,14° | 75,76° | 71,43° | 0,296 | −0,71 dB |

**CD'nin yakınsaması:** Ortalama \|h\|² tur başına 0,2505, 0,2552, 0,2574, 0,2591, 0,2604, 0,2615 (1–6. tur); 20. turda 0,2655, 50. turda 0,2660. CD, ∠h_d'ye hizalı optimuma (SPA, +2,2106 dB) yavaş yaklaşıyor.

**Sonuç:** Hiçbir tanımla 3,50 / 3,49 / 3,20° çıkmıyor. CD, etiketten daha iyi bir çözüme gidiyor (+2,1–2,2 dB). Etiket RMSE'si bunu ceza olarak gösteriyor.

### 2.7 CNN-Transformer gecikmesi

Makalede üç değer var:
- 0,11 ms (Tablo 3, Tablo 6, §Ek "2.91° RMSE at 0.11 ms");
- 1,1 ms (Şekil 1 altyazısı, Tablo 8 notu, §5.4 "already exceeds 1 ms at N = 32");
- 0,17 ms (§3.2.1 "single-encoder Transformer … requires 0.17 ms").

Ölçüm betiği `transformer_baseline.m:101-103` toplu süreyi örnek sayısına bölüyor; ortam GPU'ya ayarlı (:45). Çıktısı kaydedilmemiş. Bu yüzden hangi değerin doğru olduğu kanıtlanamıyor.

Bu ortamda, denetimdeki aktarımla (17 442 parametre; makale 201 K diyor, yani aynı model değil) CPU'da tek iş parçacığıyla:
- Transformer: tek örnek 0,47 ms, toplu 0,53 ms/örnek.
- CNN–LSTM: tek örnek 0,64 ms.
- Kaynak: `m1_gecikme.json`. Yük ortalaması 0,31 → 1,14; sonraki değer ölçümün kendi iş parçacığını içeriyor.

Tezde 1,1 ms kullanmak, makaledeki 0,11 ms ile çelişiyor. Önerilen yaklaşım: ölçülmüş bir değer yoksa bu karşılaştırmayı tezden çıkarmak.

### 2.8 0,08 ms

**Zamanlama kodu:**
- `train_cnn_lstm.py:266-283`: `t1 = time.perf_counter(); Yh = model(X); times.append((... - t1) / X.shape[0] * 1000)`.
  - Yığın 256; ısınma yok.
  - Cihaz `cuda` (varsa): :208.
  - Ekrana "(paper: 0.08 ms, CPU)" yazıyor.
- `theta_NN_multioutput.m:101-103`: `t_inf = tic; Ypred = predict(net, Xtest); t_per_sample = toc(t_inf) / nTest * 1e3`.
  - Bütün test kümesi tek seferde; ısınma yok.
  - Eğitim `ExecutionEnvironment = 'gpu'` (:91); `predict` varsayılanı da GPU varsa GPU.
- README: "Expected output (N=32, GPU): Avg inference: 0.08 ms/sample".

**Sonuç:** 0,08 ms toplu iş hacmi; büyük olasılıkla GPU'da ölçülmüş. Tek ileri geçiş gecikmesi değil.

**Tek örnek ölçümü** (CPU, 1 iş parçacığı, 1000 çağrı × 5 tur):
- 0,64 ms (`m1_gecikme.json`);
- daha önceki ölçümler 0,80 ms (`audit/raw/step4_latency.json`) ve 0,75 ms (`thesis_exp/patent_d3/raw/latency.json`).

### 2.9 Ölçeklenebilirlik

- `Scalability Analysis.m.txt:10`: `time_cnn = [0.08, 0.16, 0.32, 0.64]`, yorum: "(identical to paper's Table 8, unchanged)".
- `:14`: `time_cd_k5 = [0.15, 3.04, 12.2, 73.0]`, yorum: "ACTUAL PUBLISHED VALUES FROM THE PAPER".
- `:17-20`: Transformer için N = 32 ve 256 elle yazılmış, 64 ve 128 kuvvet yasasıyla ara değerlenmiş (`time_transformer_isMeasured = [true,false,false,true]`).
- Aynı diziler `aisy_paket/orijinal/scalability_analysis_zip.m:18` ve `Scalability_Analysis_sekil.m:11` dosyalarında da var.
- **Sonuç:** Tam ×2 artış elle yazılmış; ölçüm betiği yok.

**Gizli boyut kuralı** (`scalability_analysis_zip.m:9-10`): "{128,64} × (N/32)^0,5, en yakın ikinin kuvvetine". N = 64'te 181,0 ve 90,5; N = 256'da 362,0 ve 181,0. Bunların log₂'si tam olarak 7,5 ve 8,5. Yani "en yakın ikinin kuvveti" tanımsız (ör. 181 → 128 mi 256 mı?). Bu boyutları kullanan bir model tanımı da bulunamadı.

Tek örnek ölçümü (`audit/raw/step4_latency.json`, sabit gizli boyut): 0,80 / 1,11 / 1,64 / 2,66 ms; N = 256'da 1 ms'nin üstünde.

### 2.10 İkinci aşama

Ayrıntı, kod alıntıları ve komut çıktıları: `audit/denetim_2026_12/madde10/MADDE10.md`. Bu madde ayrı bir alt ajanla yapıldı. Üç ana bulgusu ayrıca elle kontrol edildi:
- `make_paper_assets.py:62`: `MS_PER_STEP = 13.3 / 8`.
- `cd_tarama_say.json`: `sweeps_executed: 6.0`, `ms_per_executed_sweep: 146.80`.
- `system.py:236`: `lam = K * noise_var / pt`.

Denetimden önce `scripts/audit_claims.py --all` 126/126 verdi. Tez metni depoda olmadığı için "tezdeki değer" sütunu görev tanımındaki alıntılardan alındı.

**Ek gözlem:** `results/mumiso_mobility_latency.json` ölçümünde 5 turun son 3'ü, 0,5'in üstündeki yükte koşmuş (0,59 / 0,73 / 0,81; bitişte 0,86). CLAUDE.md bu ölçümün boş makinede yapılmasını istiyor.

## 3. Bulunamayanlar

- \|F\|, \|G\| genlik istatistiklerini (Çizelge 4.3 üst bölümü) hesaplayan betik.
- 17,9 dB ve 18,4 dB'yi üreten betik.
- KS testinin düzgün dağılıma karşı yapılmış hâli.
- "Aynı mimaride doğrudan faz" CNN–LSTM'inin betiği ve 3,95° için herhangi bir sonuç dosyası.
- Yalnız-CNN (3,50°) ve yalnız-LSTM (3,42°) ablasyon betikleri (yeniden ölçüm: `thesis_exp/savunma/ablasyon/RAPOR.md`).
- AO, PGD, WMMSE, PSO ve SPA için Çizelge 6.1 değerlerini (3,50 / 4,00 / 4,00 / 4,50 / 5,00°) üreten satır.
- CNN-Transformer gecikmesinin ölçüm çıktısı; makalede 201 K parametreli olduğu söylenen modelin tanımı.
- Ölçeklenebilirlik gecikmelerinin ölçüm betiği; N = 64, 128 ve 256 için eğitilmiş modeller.
- [A]'nın eğitilmiş model dosyaları (`cnn_lstm_trained_model.mat`, `best_model_N32.pth`) ve eğitim kayıtları.
- **Kullanıcının bilgisayarı aranamadı:** Bu bulut oturumu bilgisayarına bağlı değil. Bilgisayarında aranması gereken adlar: `cnn_lstm_trained_model.mat`, `cnn_lstm_test_results.mat`, `best_model_N32.pth`, `RIS_dataset_large_2D.mat`, `*training*.log`, ablasyon, ölçeklenebilirlik ve Transformer çıktıları.

## 4. Önerilen düzeltmeler (öneri; uygulanmadı)

**Tez metni**

- **Çizelge 4.3:** Genlik ve SNR satırları yeniden üretilen değerlerle değiştirilmeli. Önerilen cümle: *"Veri üretecinin kendisiyle hesaplanan istatistikler (S = 40 000): ortalama \|F_n\| 0,096, RIS'siz SNR ortancası 4,8 dB, etiketle RIS'li SNR ortancası 16,9 dB, ortancalar arası RIS kazancı 12,1 dB'dir; doğrudan bağlantıya hizalanmış gerçek optimumda bu değerler 18,8 dB ve 14,0 dB'dir."* Not: bu değerler NumPy aktarımından geliyor; MATLAB'da `RIS_dataset_large_2D.m` çalıştırılıp ekrandaki değerlerle teyit edilmeli.
- **KS:** *"Etiketler, Uniform(−π, π) dağılımına karşı yapılan Kolmogorov–Smirnov testinde düzgün dağılımla tutarlıdır (n = 1 280 000, p = 0,85). Etiket iki bağımsız düzgün fazın farkı olduğundan bu sonuç tanım gereği beklenir."*
- **İlişki:** *"Komşu iki elemanın kanal katsayılarının gerçel kısımları arasındaki ilişki tüm veride 0,024'tür."*
- **Mimari:** Çizelge 4.1, sonucu üreten modelle eşleşmeli. 2,77° MATLAB betiğinin mimarisiyle uyumlu: Conv×2, LSTM(128) → LSTM(64), eleman başına FC(2); 161 794 parametre; Adam, yığın 256. AdamW, yığın 64 ve He/dik ilklendirme ifadeleri kaldırılmalı.
- **3,95° ve %29,9:** Kaynağı olmadığı için kaldırılmalı. Yerine ölçülmüş gösterim karşılaştırması konmalı (tez §6.4).
- **Çizelge 6.1'deki klasik yöntemler:** Etiket RMSE'si yerine alınan güç (dB) ya da ortak fazdan bağımsız RMSE verilmeli. *"Klasik yöntemler doğrudan bağlantıya hizalanmış optimuma yakınsadığından etikete göre RMSE ortak bir faz kaymasını cezalandırır; ortak faz çıkarıldığında CD (I = 5) 1,1°, alınan güçte etiketten 2,1 dB üstündür."*
- **Gecikmeler (0,08 ms, Transformer, ölçeklenebilirlik):** Ölçülmüş tek örnek değerleriyle değiştirilmeli ya da toplu iş hacmi olduğu açıkça yazılmalı.
- **İkinci aşama:**
  - *"Adam-L gecikmesi L·1,6625 ms alınmıştır; SU-average başlangıcı (0,42 ms) eklenmemiştir."*
  - *"CD süresi (880,8 ms), erken duran varsayılan çağrının tek senaryodaki medyanıdır (6 tarama); tek taramalık bütçe ayrıca ölçülmüştür: 107 ms, 10 senaryo."*
  - *"T₀, tasarım kuralında ve geniş bantta 0,30 ms, yaşlanma tablosunda 0,42 ms alınmıştır."*
  - *"Geniş bantta MMSE düzenlileştirmeli ZF kullanılmıştır; (K_opt = 1, L = 4) gecikmesi 5,35 ms'dir ve başlangıç süresini iki kez içerir."*
  - *"Izgara 40 ms'ye kadar 0,5 ms, 45–100 ms arasında 5 ms adımlıdır; L = 48 değeri 75 ve 80 ms noktaları arasında ara değerlemeyle bulunmuştur."*

**Kod** (yalnızca istenirse, `denetim-2026-12` dalında):
- `kstest(theta_normalized, 'CDF', makedist('Uniform',0,1))`.
- \|F\| istatistiklerini hesaplayan satırlar eklenmeli.
- `ris_AO/PGD/WMMSE/PSO/SPA` faz RMSE'sini, CD ile aynı tanımla ve ortak fazdan bağımsız biçimde hesaplamalı.
- PGD gradyanının yönü düzeltilmeli.
- Sabit yazılmış sayılar betiklerden kaldırılmalı.

## 5. Savunmada nasıl açıklanır

- **Çizelge 4.3:** *"Tez yazımında yaptığım bağımsız kontrolde, yayımlanan çizelgedeki genlik ve SNR değerlerinin üretici kodla yeniden üretilemediğini gördüm. Tezde kodun kendisinden hesaplanan değerleri veriyorum. Etiket ve faz istatistikleri ise tutarlı."*
- **KS:** *"Koddaki çağrı yanlış dağılıma karşı sınıyordu. Doğru testle p = 0,85; ama bu sonuç tanım gereği beklendiği için bir doğrulama değeri taşımıyor."*
- **Mimari:** *"Yayımlanan PyTorch dosyası, sonuçları üreten MATLAB modelinden farklıydı. Tezde 2,77°'yi üreten modeli ve gerçek parametre sayısını veriyorum."*
- **Klasik yöntemler:** *"Klasik yöntemler etiketten daha iyi bir çözüme gidiyor. Etikete göre RMSE bunu ceza olarak gösterdiği için karşılaştırmayı alınan güçle yapıyorum. Bu ölçütte CD önde. Birinci aşamanın katkısı, en iyi yöntem olmak değil; faz süreksizliğini sin/cos gösterimiyle gidermektir."*
- **İkinci aşama:** *"Bu farklar gecikme hesabının tanımıyla ilgili, sonuçları değiştirmiyor: başlangıç süresi eklense Adam-12 20,4 ms olur, sıralama ve en iyi adım sayısı aynı kalır. Tezde tanımları açıkça yazdım."* Not: bu cümledeki "sıralama aynı kalır" iddiası ayrıca sınanmadı; savunmadan önce kontrol edilmeli.
- **Gecikme:** *"0,08 ms bir toplu iş hacmiydi. Tek örnek gecikmesi CPU'da yaklaşık 0,6–0,8 ms. İkinci aşamanın asıl katkısı da gecikmeyi böyle tutarlı biçimde ölçmektir."*
