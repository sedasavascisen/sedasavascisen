# Madde 10 — Gecikme muhasebesi, ızgara, T0, bölme, geniş bant, tohumlar (salt okunur denetim)

Tarih 2026-12-12. Depo `/home/user/sedasavascisen`, dal `thesis/p4-deneyler`, HEAD `0294ff57598810668ecf8e387d52bbbd7b0e6684`.
Açık depo `/home/user/ris-latency-mobility` HEAD `2d4a0bb`. İlgili betikler iki depoda **bayt bayt aynı**
(`cmp`: `mumiso_aging_sensitivity.py`, `mumiso_standard_speeds.py`, `mumiso_mobility_latency.py`, `baselines.py`,
`system.py`, `pathloss.py`).
İlk komut: `python3 scripts/audit_claims.py --all` → `126/126 asserted claims hold; 5 informational`.
Hiçbir mevcut dosya değiştirilmedi. Zamanlama ölçümü **yapılmadı**. Bu klasöre yazılanlar: `kontrol.py` → `kontrol_cikti.json`,
`cd_tarama_say.py` → `cd_tarama_say.json`, `l48_interp.py` → `l48_interp.json`, `ayri_surec.py` → `ayri_surec.json`.
Tez metni (PDF/tex) bu depolarda yok. "Tezdeki değer" sütunu görev tanımındaki alıntılardan alındı.

## En üstte: tezle çelişen bulgular (Kural 10)

1. **CD "8 tarama" değil.** 880.8 ms zamanlamasındaki tek senaryoda `coord_descent` **6 tarama** yapıyor
   (5'i iyileştiriyor, 6.'sı iyileştirmiyor ve erken durduruyor). Bu yüzden 880.8/8 = 110.1 ms/tarama hesabı yanlış.
   Gerçekleşen tarama başına süre 146.8 ms. Tablo 5.2'deki 107 ms ise **başka bir ölçümden** geliyor: 1 taramalık bütçe, 10 senaryo.
2. **Yaşlanma tablosunda (Tablo 6.6) Adam gecikmesine SU-average başlangıç süresi eklenmiyor.** Gecikme L·13.3/8 ms olarak alınıyor.
   Denklem 5.13 ve EK-1 ise başlangıç süresini ekliyor. Yani iki farklı muhasebe kullanılıyor.
3. **Geniş bantta (EK-1) başlangıç süresi iki kez sayılıyor.** Zamanlanan çağrı SU-average'ı zaten içeriyor, bu yüzden a_J de onu içeriyor.
   Buna bir de T0 = 0.30 ms ekleniyor.
4. **Kodda "zf" diye geçen ön kodlayıcı aslında MMSE düzenlileştirmeli RZF**, yani λ = K·σ²/P. Geniş bant belgeleri ise "taze ZF" diyor.

---

## S1 — Adam gecikmesi (Tablo 6.6): 20.0 mı 19.9 mu, T0 ekli mi?

**Kod.** `thesis_exp/makale2_revizyon/make_paper_assets.py:62-71`:
```python
MS_PER_STEP = 13.3 / 8
...
    lat = MS_PER_STEP * int(k[4:]) if k.startswith("adam") else mlat["median"][k]
    curve = age["curve"][k]
    eff[k] = dict(t0=curve[0], latency_ms=lat,
                  effective=float(np.interp(lat, times, curve)), ...
```
Yuvarlama `:101` satırında, yarım-yukarı kuralıyla yapılıyor: `# half-up: 33.25 -> 33.3, like 19.95 -> 20.0`.
Etkin hız tam olarak `lat = L·13.3/8` noktasında, `np.interp` ile hesaplanıyor. SU-average süresi (0.4227 ms) bu gecikmeye **eklenmiyor**.
Faz yine de SU-average'dan başlıyor (`adam_phase(L, TH_SU)`, `scripts/mumiso_aging_sensitivity.py:85`).
Aynı kural her yerde kullanılıyor: `scripts/mumiso_aging_sensitivity.py:46,85`, `scripts/mumiso_standard_speeds.py:53,102-103`
(`LAT[f"adam{L}"] = L * MS_PER_STEP`). p4 tarafında da açıkça yazılmış (`thesis_exp/p4/gecikme_muhasebesi/run.py:5`):
"common.adam_latency(L) excludes the SU-average closed form that every Adam arm starts from (the paper's accounting rule)".

**Aritmetik** (`kontrol.py` → `kontrol_cikti.json` → `A_adam`):

| L | L·13.3/8 | tablo (yarım-yukarı) | L·1.66 | L·1.664 | +0.4227 (SU-average) |
|---|---|---|---|---|---|
| 8 | 13.3 | 13.3 | 13.28 | 13.312 | 13.72 → 13.7 |
| 12 | 19.95 | **20.0** | **19.92 → 19.9** | 19.968 | 20.37 → 20.4 |
| 16 | 26.6 | 26.6 | 26.56 | 26.624 | 27.02 → 27.0 |
| 20 | 33.25 | 33.3 | 33.20 | 33.28 | 33.67 → 33.7 |

`thesis_exp/makale2_revizyon/tables/tab_aging.tex` şu satırları içeriyor:
`SU-average & 4.624 & 0.42 ...`, `Adam, $L=12$ & 6.631 & 20.0 & 5.515`, `Coord. descent & 6.925 & 880.8 & 4.975$^\dagger$`.

- Kodda geçen sabit 1.664 değil, **13.3/8 = 1.6625** ms/adım. `grep -rn "1\.664"` komutu hiçbir gecikme kodunda eşleşme bulmadı
  (yalnızca `genis_bant/raw/curves.json` içindeki hız değerlerinde geçiyor).
- 20.0 ile 19.9 arasındaki fark, 1.6625 yerine yuvarlanmış 1.66 yazılmasından kaynaklanıyor. T0 eklenmiş değil: eklenseydi sonuç 20.4 olurdu.
- 13.3 ms/8 değeri, aynı tabloyu besleyen `results/mumiso_mobility_latency.json` dosyasında ölçülmüş bir değer değil. O dosyada:
  medyan `adam8 = 13.93`, adım başına süre 1.49–2.02 ms, eğim `slope_ms_per_step 1.50`. `adam12` hiç ölçülmemiş.
  Betiğin yorumu (`make_paper_assets.py:58-60`) bunu "per-step model ... checked against that timing" diye niteliyor.
- Aynı JSON'da yük şöyle kayıtlı: `load_before 0.2`, `load_per_round [0.2, 0.43, 0.59, 0.73, 0.81]`, `load_after 0.86`.
  Yani turların 3'ü CLAUDE.md'deki 0.5 sınırının üstünde koşmuş.
- Başlangıç süresi eklenirse etkin hız ne kadar değişir? Bu `thesis_exp/p4/gecikme_muhasebesi/raw/results.json` dosyasında ölçülmüş
  (T0 = 0.297 ms): Adam-4 −0.0090, Adam-6 −0.0162 b/s/Hz. Yani etki küçük.

**Sınıf: TUTARSIZ.** Denklem 5.13 başlangıç süresini ekliyor, Tablo 6.6 eklemiyor. 20.0 değeri 1.6625 ms/adımdan çıkıyor, 1.66 ms/adımdan değil.
Öneri: *"Tablo 6.6'da Adam-L gecikmesi L·13.3/8 = L·1.6625 ms alınmış, SU-average başlangıcı (0.42 ms) eklenmemiştir; eklenmesi etkin hızı en çok 0.02 b/s/Hz değiştirir."*

## S2 — CD: 880.8 ms, 8 tarama = 110.1 ms/tarama mı, yoksa 107 ms/tarama mı?

**Kod.** Toplam süre `scripts/mumiso_mobility_latency.py:97` satırında ölçülüyor:
`jobs["cd"] = (lambda: B.coord_descent(F, G, H, pt, nv), 3, 1)`. Bu, **tek senaryo**, 3 tekrar, 1 ısınma ve 5 tur demek.
Sonuç `results/mumiso_mobility_latency.json` dosyasında: `"cd": 880.784626000036`, turlar `[1109.8, 750.6, 880.8, 1155.3, 687.7]`.
`coord_descent` için varsayılan `iters=8` (`ris_mu/mumiso/baselines.py:163`). Ancak erken durma var (`:207`):
```python
        if (cur - start).max() < 1e-7:
            break
```
Zamanlanan senaryoda kaç tarama yapıldığını `cd_tarama_say.py` ile saydım. `_obj` çağrıları sayıldı, zamanlama yapılmadı:
```
$ python3 audit/denetim_2026_12/madde10/cd_tarama_say.py
{"N": 32, "grid": 16, "obj_calls": 3073, "sweeps_executed": 6.0, "ms_per_executed_sweep": 146.79743766667266}
```
(3073 = 1 + 6·32·16.) `kontrol.py` de aynı sonuca ulaşıyor: `iters=5` ile elde edilen sonuç varsayılan sonuçla aynı (`first_k_matching_default: 5`).

**107 ms nereden geliyor?** `scripts/mumiso_cd_budget.py:112-118` satırları: 10 senaryo, 3 tekrar, 3 tur, `iters=k`.
Sonuçlar `results/mumiso_cd_budget.json` dosyasında: `cd1 106.74`, `cd2 200.98`, `cd3 300.16`, `cd4 403.07`, `cd8 763.33` ms.
`load_avg` 0.445 → 0.989. Denetim iddiası `scripts/audit_claims.py:710`:
`claim("cd_one_sweep_ms", "8", "statistical", 107.0, _cdb["latency_ms"]["cd1"], ...)`.
cd1 değeri SU-average başlangıcını, ilk amaç değerlendirmesini ve son hız hesabını da içeriyor.
cd8/8 = 95.4 ms. 10 senaryoda kaç tarama fiilen koşturulduğunu ölçmedim, sayısı **bulunamadı**.
Altyapı yeniden ölçümünde CD = 702.97 ms (`thesis_exp/infra/raw/mumiso_mobility_latency_rerun.json`).

**Sınıf: TUTARSIZ.** 880.8 ms, 8 taramanın süresi değil. Ayrıca 880.8 ms ile 107 ms farklı ölçümlerden geliyor.
Öneri: *"CD süresi (880.8 ms) tek senaryoda erken durmalı varsayılan çağrının medyanıdır; bu senaryoda 6 tarama yapılmıştır. Tek taramalık bütçe ayrı ölçülmüş ve 107 ms bulunmuştur (10 senaryo)."*

## S3 — T0: 0.30 ms ile 0.42 ms

| Değer | Kaynak dosya | Kullanıldığı yer |
|---|---|---|
| 0.4227 ms | `results/mumiso_mobility_latency.json` → `median.su_average` (yük 0.2→0.86) | Tablo 6.6'nın SU-average satırı (`make_paper_assets.py:66`), `scripts/mumiso_standard_speeds.py:54-55` (`LAT["su_average"]`, kolun kendi gecikmesi). Adam'a **eklenmiyor**. |
| 0.29667 ms | `thesis_exp/infra/raw/mumiso_mobility_latency_rerun.json` → `median.su_average` (yük 0.45→0.88) | `thesis_exp/p4/common.py:18` `LAT` → `thesis_exp/genis_bant/run.py:27` `T0 = LAT["su_average"]`, `:75` `lat = T0 + a + b·L`. Ayrıca `p4/gecikme_muhasebesi`. |
| 0.30 ms (sabit) | `thesis_exp/tasarim_kurali/rule.py:12` `T0_MS = 0.30` | `rule.py:37` `tau = L * dT_ms + T0_MS`, `validate.py:32` `tau = L * dT + RULE.T0_MS`. Ön kayıtta da var: `ON_KAYIT.md:28` "T_0: SU-average başlangıcının süresi (0.30 ms)". |

`scripts/` altındaki yayımlanmış betiklerin hiçbiri T0'ı Adam gecikmesine eklemiyor (bkz. S1).
Aynı büyüklük için iki ayrı tek iş parçacıklı ölçüm var ve aralarında 0.126 ms fark var. Hiçbiri tam olarak boş makinede alınmamış.

**Sınıf: TUTARSIZ** (belgelenmemiş iki değer var, ama etkisi küçük).
Öneri: *"T0, tasarım kuralı ve geniş bant deneyinde altyapı yeniden ölçümünden 0.30 ms; yaşlanma tablosunda ilk ölçümden 0.42 ms alınmıştır. Yaşlanma tablosunda T0 Adam gecikmesine eklenmemiştir."*

## S4 — Statik küme: 4200/900/900 ama 600 test

Bölme kodu: `ris_mu.features.split_indices(6000, seed=0)`, çağrıldığı yerler `scripts/mumiso_unrolled.py:55`, `mumiso_equal_step.py:104`,
`mumiso_latency_parity.py:111`. Kullanımlar:
- öğrenilen model `run_eval(va[:500])` ile doğrulanıyor (`mumiso_unrolled.py:104,128`);
- Adam `vv = va[:a.val_n]` ile ayarlanıyor, varsayılan `--val-n 400` (`mumiso_equal_step.py:75,108`; `mumiso_latency_parity.py:74,113`);
- rapor `ev = te[:a.eval_n]` üzerinde, varsayılan `--eval-n 600` (`mumiso_equal_step.py:74,107`).

Doğrulama (`thesis_exp/makale2_revizyon/veri_bolme/veri_bolme.json`, ayrıca kendi komutum):
```
$ python3 -c "...split_indices(6000,seed=0)..."  ->  4200 900 900 True 0
```
`va[:400]`, `va[:500]` kümesinin alt kümesi (`adam_val_subset_of_learned_val: true`). Kümeler kesişmiyor (`disjoint: true`).
Kullanılmayan senaryo sayısı 700: 400 doğrulama + 300 test.

**Neden 600?** Bu yalnızca betiğin varsayılan değeri. Gerekçesi kodda ya da belgede **bulunamadı**.
`thesis_exp/makale2_revizyon/HAKEM_HAZIRLIK.md:16` de aynı şeyi söylüyor: "Gerekçesi hiçbir yerde yazılı değil."
Sağlamlık kontrolü `veri_bolme/saglamlik_900.json` dosyasında: V0 yayımlanan değerleri yeniden üretiyor (`max_abs_learned 0.0`).
Adam 500 senaryoda ayarlandığında (V1a) seçim aynı kalıyor (her L'de 0.75/soft). Fark ve kazanma oranları aynı (%68.3–83.7).
900 testli varyantta (V1) öğrenilen kol yok, çünkü ağırlık arşivi gerekiyor.

**Sınıf: TUTARLI.** Alt küme ilişkisi doğru, ayrı bir küme değil. Yalnız 600'ün gerekçesi yok, bunu "betik varsayılanı" diye yazmak gerekir.

## S5 — EK-1 geniş bant

**Ön kodlayıcı.** `thesis_exp/genis_bant/wb.py:55` ve `:63` her alt taşıyıcıda `S.rates(..., "zf")` çağırıyor.
`ris_mu/mumiso/system.py:236,241` satırlarına göre bu çağrı varsayılan olarak RZF/MMSE:
```python
        lam = K * noise_var / pt
    W = He.conj().transpose(-1, -2) @ torch.linalg.inv(M + lam * I)
```
`PLAN.md:22` ve `ON_KAYIT.md:13` "taze ZF (makalenin varsayımı)" diyor. Gerekçe paket genelinde aynı ve CLAUDE.md'de geçiyor:
"`zf`'in MMSE varsayılanı | Kusurlu CSI'da karşılığını veriyor". Bedeli kusursuz CSI'da %2.20. Geniş banda özel bir gerekçe **bulunamadı**.

**Gecikme.** `thesis_exp/genis_bant/run.py:75`: `lat[f"K{k}-L{L}"] = T0 + f["intercept_ms"] + f["per_step_ms"] * L`.
a_K ve b_K, L ∈ {1, 4, 16} ölçümlerine doğrusal fitten geliyor (`:61-62`). Zamanlanan çağrı ise şu (`:52`):
```python
                    f = lambda: v_.adam(v_.su_average(), L, k)
```
Yani SU-average zamanlanan sürenin **içinde** ve a_K onu zaten kapsıyor. Üstüne T0 = 0.2967 ms eklenince başlangıç süresi iki kez sayılıyor.
Değerlendirme tam gecikmede yapılıyor, interpolasyon yok (`:94-97`, ızgara `[0] + [lat...]`).

**(K_opt = 1, L = 4) gecikmesi** (`kontrol_cikti.json` → `A_wb_K1_L4`):
- kodun kullandığı değer: 0.29667 + 0.98377 + 4·1.01640 = **5.3461 ms**. `raw/results.json` ve `raw/sens200.json` ile birebir aynı (5.346056708…).
  Bir ondalığa yuvarlanınca **5.3**;
- yuvarlanmış katsayılarla 0.30 + 0.98 + 4·1.016 = 5.344;
- doğrudan ölçülen K1_L4 medyanı **5.388 ms** (`raw/timing.json`). Bu değer SU-average'ı içeriyor ve kodda kullanılmıyor;
- çift sayım kaldırılırsa fit değeri a + 4b = 5.049 ms olur.

**Seçim tohumu.** `run.py:105,107`: `ev, et = EFF[(12, ...)], EFF[(11, ...)]`; `nb_best = max([x for x in ev if x.startswith("K1-")], key=lambda x: ev[x].mean())`.
Aynısı `sens200.py:19-23` satırlarında. "En iyi dar bant konfigürasyonu" **tohum 12'de seçiliyor** ve **tohum 11'de raporlanıyor**.

**Sınıf: TUTARSIZ** (ön kodlayıcının adı ve T0'ın çift sayımı). 5.3 değeri kodla tutarlı.
Öneri: *"Geniş bantta her alt taşıyıcıda MMSE düzenlileştirmeli ZF (λ = Kσ²/P) kullanılmıştır. (K_opt=1, L=4) gecikmesi 5.35 ms'dir; bu değer SU-average başlangıcını (≈0.30 ms) iki kez içerir."*

## S6 — İnce ızgara: 40 ms'den sonra ne var, L=48 nasıl hesaplanıyor?

"0.5 ms ile 40 ms'ye kadar" ızgarayı L=48'e kadar tarayan betik `scripts/mumiso_standard_speeds.py`. Tablo 6.7 büyük olasılıkla buradan geliyor
(`make_writing_reference.py:486` "0.5 ms izgara (40 ms'ye kadar)"). Izgara tanımı `:57-58`:
```python
TIMES = np.unique(np.r_[np.arange(0, 40.01, 0.5), np.arange(45, 101, 5), 150, 200, 300, 500,
                        LAT["cd"], 1500, LAT["pga"], 6000])
```
40 ms'den sonra 45–100 ms aralığı 5 ms adımla gidiyor. Ardından 150, 200, 300, 500, 880.78, 1500, 5851.66 ve 6000 ms var.
Etkin hız `:129` satırında hesaplanıyor: `eff = lambda k, ov: np.array([np.interp(LAT[k] + ov, TIMES, row) for row in curves[k]])`.
L=48 için τ = 79.8 ms. Bu değer 75 ile 80 arasında **doğrusal interpolasyonla** bulunuyor: ağırlık 80'e 0.96, 75'e 0.04.
Yani uç değer kullanılmıyor (`l48_interp.json`). Ana tarama `scripts/mumiso_aging_sensitivity.py:44` daha kaba bir ızgara kullanıyor:
75'ten sonra doğrudan 100 geliyor, ağırlık 0.192.

Etkisi (kayıtlı, 400 senaryo): `thesis_exp/p4/izgara_kontrol/raw/results.json`, kaba ızgarada Adam-48 için
`interpolated 5.14510, exact 5.13441, exact_minus_interp −0.0107`. Aynı dosyada L=48 kaybı %13.99'dan %14.20'ye çıkıyor, L* 5'ten 4'e iniyor.
İnce ızgarada 5.4 km/h için `results/mumiso_standard_speeds.json` → `adam48 effective 5.1347`, yani tam değere 0.0003 yakın.
Benim küçük örnek kontrolüm (n=48, `l48_interp.json`): ince ızgarada fark +0.0030, kaba ızgarada +0.0669.

**Sınıf: TUTARSIZ** (tanım eksik; ince ızgarada etkisi ihmal edilebilir).
Öneri: *"Izgara 40 ms'ye kadar 0.5 ms, 45–100 ms arasında 5 ms adımlıdır; L=48'in değeri (79.8 ms) 75 ve 80 ms noktaları arasında doğrusal interpolasyonla bulunmuştur."*

## S7 — Şekil 6.7a'daki 0.96 çarpanı

Çalıştırdığım komutlar ve sonuçları:
```
$ grep -rnE "\*\s*0?\.96\b|\b0?\.96\s*\*" --include=*.py --include=*.js --include=*.html --include=*.tex --include=*.svg sedasavascisen ris-latency-mobility   -> (boş)
$ grep -rnE "\b0\.96\b" --include=*.py sedasavascisen ris-latency-mobility                                                                         -> (boş)
```
İki depoda da 0.96 çarpanı **bulunamadı**. Çizim betiklerine baktım: `thesis_exp/makale2_revizyon/make_paper_assets.py`,
`thesis_exp/infra/scripts/{make_paper_assets,plot_newlat}.py`, `paper_mobility/make_paper_assets.py`, `thesis_exp/makale_kontrol/tez_ekleri/make_tez_ekleri.py`.
Tez şekillerini üreten betik bu depolarda yok.

"(a) Optimum" panelindeki model eğrisi (`make_paper_assets.py:425-427`) şöyle:
`cst = (γD/(2κ̄))^(1/(γ+2)); a1.plot(xx, cst * xx ** P1["exponent_model"])`. Bunu `results/mumiso_optimum_model.json` ile kontrol ettim:
her x'te `L_closed_form` ile oranı **1.000**. Yani bu eğride çarpan yok.
Kodda 0.96 olarak görülen tek sayı, S6'daki interpolasyon ağırlığı (79.8 ms → 80 ms). Şekille bir ilişkisi **doğrulanmadı**.

**Sınıf: BELİRSİZ** (tezin şekil kodu yok, kanıt bulunamadı). Tezin şekil betiği sağlanmadan karar verilemez.

## S8 — "Aşırı kayıp" negatif olabiliyor mu, sıfırda kırpılıyor mu?

`ris_mu/pathloss.py:108`: `return self.pl_db(d3d, los) - self.pl_free_space_db(d3d)`. Kırpma yok.
Kullanıldığı yerler: `ris_mu/mumiso/channel.py:183,185` ve `ris_mu/mumiso/mobile.py:245,264`:
`* 10 ** (-pl.excess_db(d3_bs, los_bs) / 20)`.
Ölçüm:
```
LoS  d=[1,2,6,10,20] m: [ 0. -0.813 -2.101 -2.7 -3.513] dB
NLoS d=[1,2,6,10,20] m: [ 0. -0.813  1.478  5.538 11.047] dB
10**(-ex/20) @ 6 m LoS = 1.2737
```
LoS'ta aşırı kayıp −2.7·log10(d) dB. Negatif değer genliği 1'in üstüne çıkarıyor: 6 m'de ×1.27.
NLoS'ta da yakın mesafede negatif çıkıyor (2 m'de −0.81 dB), çünkü `pl_nlos_db = max(NLoS, LoS)` (`:69`).

**Sınıf: TUTARLI** (kodda kırpma yok, değer negatif olabiliyor). Tez "aşırı kayıp ≥ 0" diyorsa TUTARSIZ olur.
Öneri: *"Aşırı kayıp kırpılmaz; LoS'ta −2.7·log10 d dB'dir (6 m'de −2.1 dB), yani serbest uzaydan hafif kazanç olarak modele girer."*

## S9 — Tohum 11/12/13: nerede ayarlanıyor, sonuçlar bit düzeyinde aynı mı?

Tohumun yolu: `make_mumiso_scenario(..., seed=s)` → `ChannelConfig.seed` → `ris_mu/channel.py:97` `self.rng = np.random.default_rng(self.cfg.seed)`.
Ayrıca `torch.manual_seed(0)` çağrısı var (ör. `thesis_exp/p4/common.py:36`, `scripts/mumiso_aging_sensitivity.py:54`).
- **11** yaşlanma ve rapor kümesi. `scripts/mumiso_aging*.py`, `mumiso_standard_speeds.py:65`, `mumiso_mobility_latency.py:55`.
  Statik küme için `--seed 11` (`mumiso_equal_step.py:79`).
- **12** seçim ve kalibrasyon kümesi. `thesis_exp/tasarim_kurali/calibrate.py:19` `Aging(12, ...)`, `genis_bant/run.py:78` `for seed in (12, 11)`.
- **13** yeni test kümesi. `thesis_exp/tasarim_kurali/validate.py:34` `Aging(13, times, v=v)`, ayrıca `scripts/sumiso_t0_robustness.py:44`.

Yeniden koşum `kontrol.py` ile yapıldı: `curves_at` kurulumu, n=24, L ∈ {0, 4, 12, 48}, 22 zaman noktası. Zamanlama yok.
```
s11_a  curves f0973ac21467807e316d…  G_t 97043b334204b386c963…
s11_b  curves f0973ac21467807e316d…  G_t 97043b334204b386c963…
s12    curves edb21e6f6d2e4aff4482…  G_t c4340b234a6844af49a6…
s13    curves bd5ac73bbeffd5c967d8…  G_t f47512545e545f1bfef4…
s11 bit-identical: True   seeds differ: True
$ python3 ayri_surec.py   (ayrı süreçte tohum 11)  -> same_as_kontrol_s11_a: True
```
Not: n=24 ile n=400'ün ilk 24'ü aynı kanallar **değil** (CLAUDE.md'ye göre veri prefix-kararlı değil). Bu yüzden yayımlanan sayılarla karşılaştırma yapılmadı.

**Sınıf: TUTARLI.**

---

## Özet tablo

| # | Konu | Tezdeki değer | Koddan | Sınıf | Kanıt |
|---|---|---|---|---|---|
| 1 | Adam gecikmesi, Tablo 6.6 | L×1.664; L=12 → 20.0; Denk. 5.13 T0 ekliyor | L×13.3/8 = L×1.6625; 19.95 → yarım-yukarı 20.0; T0 (0.42) **eklenmiyor** (eklenseydi 20.4) | TUTARSIZ | `make_paper_assets.py:62-71,101`; `kontrol_cikti.json:A_adam` |
| 2 | CD tarama süresi | 880.8 ms / 8 = 110.1; Tablo 5.2: 107 | 880.8 = tek senaryo, erken durmalı, **6 tarama** (146.8 ms/tarama); 107 = ayrı ölçülen `cd1` (106.74, 10 senaryo) | TUTARSIZ | `baselines.py:207`; `mumiso_mobility_latency.py:97`; `cd_tarama_say.json`; `mumiso_cd_budget.json` |
| 3 | T0 | kural 0.30, yaşlanma 0.42 | 0.30 sabit (`rule.py:12`), 0.2967 (infra yeniden ölçümü, `genis_bant/run.py:27`), 0.4227 (`mumiso_mobility_latency.json`, Adam'a eklenmiyor) | TUTARSIZ | S3 tablosu |
| 4 | Statik bölme | 4200/900/900, 600 test, 400/500 doğrulama | `va[:400]` ⊂ `va[:500]`; 600 betik varsayılanı, gerekçesi yok; 700 senaryo kullanılmıyor | TUTARLI | `veri_bolme.json`; `mumiso_equal_step.py:74-75,107-108` |
| 5 | EK-1 geniş bant | ZF; τ = 0.30 + a + bL; 5.3/5.4 ms; seçim tohumu? | "zf" = RZF/MMSE (λ=Kσ²/P); T0 iki kez sayılıyor; τ(K1,L4) = 5.346 (ölçülen 5.388); seçim tohum 12, rapor tohum 11 | TUTARSIZ | `system.py:236,241`; `genis_bant/run.py:52,75,105,107`; `timing.json` |
| 6 | İnce ızgara | 0.5 ms, 40 ms'ye kadar; L=48 ≈ 80 ms | 45–100 ms arası 5 ms adım; L=48 (79.8) 75–80 arasında interpolasyon (ağırlık 0.96), uç değer değil; tam değere fark 0.0003 | TUTARSIZ (eksik tanım) | `mumiso_standard_speeds.py:57-58,129`; `izgara_kontrol/raw/results.json`; `l48_interp.json` |
| 7 | Şekil 6.7a ×0.96 | model eğrisi ×0.96 | kodda 0.96 çarpanı bulunamadı; makale model eğrisi kapalı formla birebir (oran 1.000) | BELİRSİZ | grep çıktıları (boş); `make_paper_assets.py:425-427` |
| 8 | Aşırı kayıp | 6 m LoS'ta ≈ −2.1 dB | kırpma yok; −2.101 dB, genlik ×1.27 | TUTARLI | `pathloss.py:108`; `channel.py:183,185` |
| 9 | Tohum 11/12/13 | sabit tohumlar | `ris_mu/channel.py:97` default_rng(seed); tekrar koşumda (aynı süreç ve ayrı süreç) SHA-256 aynı; 11/12/13 birbirinden farklı | TUTARLI | `kontrol_cikti.json:C_determinism`; `ayri_surec.json` |
