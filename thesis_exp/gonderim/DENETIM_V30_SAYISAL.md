# v30 sayısal denetim — gönderim öncesi son kontrol (1 Aralık 2026)

Kapsam: `thesis_exp/makale2_revizyon/mobility_paper_ieee.tex` (özet), `sections/section_01…07.tex` (Tablo II `tab:hyper` ve Tablo I literatür tablosu dahil), `tables/tab_aging.tex`, `tab_speeds.tex`, `tab_tracking.tex`, şekil altyazıları, `supplementary.tex`.
`gonderim/LaTeX_kaynak_v30.zip` içindeki 12 .tex dosyası, çalışma ağacındaki dosyalarla birebir aynı. `gonderim/` ve `makale2_revizyon/` altındaki v30 PDF'leri ve supplementary.pdf'ler de birebir aynı (cmp). LaTeX günlüklerinde tanımsız başvuru yok. Tablo ve şekil numaraları (Tablo III = yaşlanma, Şekil 3 = adım taraması, VI-C/D/G/H) PDF'teki numaralarla uyuşuyor.

## Denetim betikleri (son satırlar)

- `python3 scripts/audit_claims.py --all` → `126/126 asserted claims hold; 5 informational`
- `python3 thesis_exp/iddia_denetimi/check_claims.py` → `=== 120/120 claims hold`

## 1) Uyuşmazlıklar

**KRİTİK: yok. ORTA: yok.**

### KÜÇÜK

| # | Yer | Makalede | Kaynakta | Kaynak yolu | Not |
|---|---|---|---|---|---|
| K1 | `tables/tab_aging.tex:13` | Adam L=20 gecikmesi "33.2" ms | 33.25 ms (tam olarak 20 × 1.6625) | `results/mumiso_standard_speeds.json` latency_ms.adam20; `p4/izgara_kontrol/raw/results_tab1.json` | Yarıyı çifte yuvarlama (Python `%.1f`) sonucu. Aynı tabloda L=12'nin 19.950000000000003 ms'si "20.0"a yuvarlanmış. Olağan yuvarlamayla "33.3" olmalı. Hiçbir hükmü değiştirmiyor. |
| K2 | `section_05_methodology.tex:27` ("1–8 sweeps (best: 2)"), `:35` ("for up to 8 sweeps"), `section_06_results.tex:10` ("the best of one to eight sweeps"), `supplementary.tex:14` | 1–8 tarama | Taranan küme {1, 2, 3, 4, 8}; 5, 6 ve 7 tarama ölçülmedi | `results/mumiso_cd_budget.json` config.sweeps = "1,2,3,4,8" | "Bir ile sekiz arasındaki en iyi" ifadesi, ızgaradan daha geniş bir tarama ima ediyor. 5.014 / 0.26 [0.17, 0.36] / 107 ms değerleri doğru. |
| K3 | `section_06_results.tex:108` ("It uses 6–8 Adam steps; 3–20 steps are tied with it, and coordinate descent and long-run Adam are significantly behind") | Cümle, serbest tazelemeyi (5.21) de kapsıyor gibi okunuyor | Seçilen kola karşı eşli GA yalnızca pilot ücretli üç numerolojide hesaplanmış. Orada bağlı küme Adam-3…20, CD ve PGA anlamlı geride. Serbest tazelemede (taze W) `minus_selected` hiç hesaplanmamış. | `p4/onkodlayici_siralama/raw/results.json` (`fresh.rows.*` içinde yalnız `minus_su_best_of` var); REPORT §5 (denetim U71) | Bağlılık ve anlamlılık iddiası serbest tazeleme için kaynaksız. Cümle "with pilots" ile sınırlanmalı. |
| K4 | `section_06_results.tex:108` ("leads by 0.09–0.18 b/s/Hz with free refresh or at W=100 ms") | Serbest tazelemede CD, SU-best-of'un önünde | W=50 serbest: +0.100 [0.014, 0.190]; W=100 serbest: +0.184; W=100, 30/60 kHz: +0.090 / +0.097. **W=25 serbest: −0.040 [−0.144, +0.063]**, yani CD önde değil, bağlı. | `p4/onkodlayici_siralama/raw/results_win25.json`, `results.json`, `results_win100.json` | Sayı aralığı doğru. Ancak "with free refresh" W=25'i kapsamıyor; W=25 pilotlu durumda CD 15 kHz'de SU-best-of'un anlamlı gerisinde (−0.083 [−0.168, −0.004]). Kapsam "W ≥ 50 ms" diye yazılmalı. |
| K5 | `section_05_methodology.tex:40` ("$L^\star=6$, $L=48$ costs 14.9%, … so the optimum and the cost of $L=48$ do not depend on which aging-set value is used") | 14.9% (yeniden ölçüm), 14.0% (ana tarama) ile karşılaştırılıyor | 14.93% tam gecikmede; aynı yeniden ölçüm interpolasyonla 14.40%. Ana taramanın 14.0%'ı ise interpolasyonla (tam gecikmede 14.20%). | `p4/izgara_kontrol/REPORT.md` ("rerun" ve "paper" kümeleri), `raw/results.json` | İki farklı değerlendirme biçimi (tam ve interpolasyon) yan yana konmuş. Aynı biçimle karşılaştırıldığında fark 14.0 → 14.4 (interp.) ya da 14.2 → 14.9 (tam). Hüküm değişmiyor. KEY_NUMBERS 14.9'u kaynak gösteriyor. 0.26 [0.15, 0.37] de tam gecikme değeri (interp. 0.29). |
| K6 | `section_04_latency_analysis.tex:64` ("holds over our range ($xL^\star\le 0.17$)") | ≤ 0.17 | Hiçbir çıktıda doğrudan yok. Türetilmiş değerler: 18 km/h için 0.083125 × 2 = 0.166 (`results/mumiso_standard_speeds.json`); ölçekleme taramasında en büyük u* 0.150 / 0.156 (`paper_numbers.txt:116`). Ön kayıtlı kural sınamasında ise xL* 0.27'ye kadar (18 km/h, ΔT = 5.32, L* = 1) ve daha yukarı çıkıyor. | `tasarim_kurali/REPORT.md` §2 | Sayı türetilebiliyor, ama betik çıktısı değil. "Our range" ifadesi, VI-C'deki kural sınamasının koşullarını kapsamıyor. |

## 2) Kaynağa bağlanamayan ya da yalnızca kısmen bağlanan sayılar

- **1.66 ms "earlier two-thread measurement made before a precoder fix"** (`section_05_methodology.tex:40`, `supplementary.tex:11`): KEY_NUMBERS.md'de kaynağı yok; betiklerde sabit `13.3/8` olarak yazılı (`scripts/mumiso_aging*.py`). Ham ölçüm bulundu: `results/mumiso_budget_fraction.json`, threads = 2, Adam-8 p50 = 13.306 ms, yük 0.16 → 0.295. Sayı izlenebilir, ancak bu kaynak KEY_NUMBERS'a eklenmeli (bilgi düzeyinde).
- **Literatür sayıları** (Tablo I: 0–1.2 ms, 1–10 ms, 20 ms, 2 ms; "256-element", "≥0.72 ms", 15–19 küme, 10 m / 6 m, 3/10/30 km/h): betik çıktısı değiller. `makale2_revizyon/kaynak_kontrol/` (grup1, grup4, grup10, TOPLU_RAPOR) kaynak sayfalarıyla doğrulanmış; ben PDF'lerine bakmadım.
- **Supplementary S2/S4'teki "available from the authors on request" kontrolleri** (11,008 FLOP, Kendall τ 0.86–0.87, Clarke 3–8 adım ve %27–32, derlenmiş CD 62–63×, +0.514 / +0.602, −1.43…−0.12, OFDM 3/16): hepsi `thesis_exp/juri/REPORT_S3_S1.md`, `REPORT_S4_S2.md` ve `thesis_exp/genis_bant/REPORT.md` ile uyuşuyor (ham: `juri/raw/*.json`, `genis_bant/raw/`). Kaynaksız değiller, yalnızca yayın deposunda değiller.

Bunların dışında kaynaksız sayı bulunmadı.

## 3) İç tutarlılık

- 1.5 m/s'de L*: özet "four to six", Tablo II "4–6", Tablo IV "4 (4–6)", S3 "4–6", Şekil 3 "4–6". Tutarlı.
- L=48 kaybı: 14% (özet), 14.0% (VI-B, Şekil 3), 14.2% (VI-D, Tablo IV, S3 tam gecikme), 14.9% (V-C yeniden ölçüm). Her biri farklı ızgara ya da gecikme kümesinden ve metinde etiketli. Yalnızca K5'teki karşılaştırma iki farklı değerlendirme biçimini karıştırıyor.
- Adam adım süresi üç oturum değeriyle veriliyor: 1.66 / 1.60–1.71 / 1.33 ms. Bunlara ön kodlayıcı oturumundaki 1.60 ms ile ayrı oturumdaki 1.086 ms (ikisi de ekte) ekleniyor. Tablo II dipnotu ve S1 ile tutarlı.
- CD gecikmesi: 0.88 s (Tablo III, 8 tarama), 0.70 s (yeniden ölçüm), 107 ms/tarama (`cd_budget`). Her biri kendi bağlamında doğru.
- SU-best-of − CD: 0.297 (Tablo III ızgarası), +0.31 (Tablo IV, 0.5 ms ızgara), 0.26 (yeniden ölçüm, tam). Tablo IV altyazısı ızgara farkını belirtiyor.
- 3 → 30 km/h optimumu 8/3/2/1: özet, VI-D, Tablo IV ve sonuç bölümünde aynı.
- Pilot ücreti "%17–32" (sonuç) ile 5.21 → 3.54 / 4.00 / 4.33 tutarlı: %32.1 / %23.2 / %16.9.
- Tablo III 5.276 / 5.272 ile Şekil 3 altyazısındaki SU-best-of değerleri aynı.

## 4) Sayım özeti

- Denetlenen sayısal değer: yaklaşık 470. Bunlara özet, bölümler, Tablo I–V, şekil altyazıları ve supplementary dahil. Denklem sabitleri ve kaynakça numaraları hariç.
- Kaynakla (makul yuvarlamadan sonra) uyuşan: K1 dışındaki bütün değerler. K1 tek gerçek sayısal sapma, 0.05 ms'lik bir yuvarlama farkı. K2–K6 değer hatası değil; kapsam, ifade ya da kaynak belgesi sorunu.
- Ayrıca doğrudan ham dosyadan yeniden okunan değerler: Tablo III (40 hücre), Tablo IV (35), Tablo V (28), yeniden ölçüm (`infra/raw/mumiso_mobility_latency_rerun.json`), izgara_kontrol, tasarim_kurali `validation.json` / `calibration.json`, `veri_bolme/*.json`, `mumiso_eqstep_L*.json`, `mumiso_equal_step.json`, `mumiso_latency_repeat.json`, `mumiso_precoder_vs_step.json`, `mumiso_beam_staleness*.json`, `mumiso_optimum_model.json`, `mumiso_step_scaling.json`, `mumiso_cd_budget.json`, `mumiso_standard_speeds{,_shared}.json`, p4 (onkodlayici_siralama W=25/50/100, onkodlayici_csi, kusurlu_csi, ayrik_faz 1/2/3 bit, takip_duzeltme fix1), juri S3/S1 ve S4/S2, genis_bant, kazanc_duyarlilik. Kod sabitleri de `ris_mu/channel.py`, `geometry.py` ve `mumiso/baselines.py` ile karşılaştırıldı.
