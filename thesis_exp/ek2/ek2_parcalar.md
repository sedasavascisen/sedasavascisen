# EK-2: Seçilmiş kod parçaları (eke konmaya hazır olanlar)

14 Aralık 2026. Kaynak istem: `Claude_Code_EK2_Kod_Parcalari_Promptu.md`.

Çıktılar istemdeki `ek2/` yerine `thesis_exp/ek2/` klasörüne yazıldı. Projenin CLAUDE.md kuralına göre yeni çıktılar yalnızca `audit/` ya da `thesis_exp/` altına yazılabiliyor. Depolardaki hiçbir kaynak dosyası değiştirilmedi.

Parçalar yayımlanan koddan alıntıdır. Değişiklikler yalnızca şunlar: yorum satırları Türkçeleştirildi; ekranda yazdırma satırları `...` ile kısaltıldı.

## Özet

| Parça | Sonuç | Eke |
|---|---|---|
| P1 Faz farkındalıklı kayıp | ÇELİŞKİLİ: ölçek ×1/2 ve izdüşümsüz çıktı üzerinde hesaplanıyor | Konmadı (`ek2_celiskiler.md`) |
| P2 İzdüşüm ve faz geri kazanımı | ÇELİŞKİLİ (biçim): Denklem 4.11'deki izdüşüm kodda yok. θ̂ bundan etkilenmiyor, çünkü atan2 ölçekten bağımsız | Konmadı; tez metni düzeltilirse konabilir |
| P3 Etkin hız | UYUMLU (iki not ile) | Hazır |
| P4 Kalibre edilmiş adım sayısı kuralı | UYUMLU | Hazır |
| P5 Periyodik denetleyici | BELİRSİZ: pilot süresi ortalamaya sıfır hızla giriyor; tezdeki "dışında alınır" ifadesinin anlamına bağlı | Konmadı; karar gerekiyor |

---

## P3. Etkin hız (Bölüm 5.3, Denklem 5.3, Tanım 1)

**Kaynak 1:** `github.com/sedasavascisen/ris-latency-mobility`, commit `2d4a0bb`, `scripts/mumiso_aging.py`, satır 109–111 ve 179–186

```python
def rate_at(th, m):
    # faz th, m. zaman noktasındaki (t_m) kanalda değerlendirilir; ön kodlayıcı o anki kanaldan yeniden hesaplanır;
    # en düşük kullanıcı hızı alınır
    return S.rates(F, Gt[m], Ht[m], torch.cos(th), torch.sin(th), pt, nv,
                   "zf").min(-1).values
...
eff = {}
for k, th in phases.items():
    lat = LAT[k]
    # eğri, yöntemin kendi gecikmesinde ara değerlenir
    v = float(np.interp(lat, TIMES, curve[k]))
    eff[k] = dict(t0=curve[k][0], latency_ms=lat, effective=v,
                  kept=v / curve[k][0], stale=stale[k],
                  trusted=lat <= TRUST_MS)
```
Eşleme: `th` → θ_A · `Gt[m], Ht[m]` → H(t_m) · `.min(-1)` → min_k (k: kullanıcı) · `lat` → τ_A · `curve[k][m]` → min_k R_k(θ_A; H(t_m)) · `v` → R_A^eff · `nv` → σ² · `pt` → P.

**Kaynak 2:** aynı commit, `scripts/mumiso_mobility_latency.py`, satır 51 ve 68–76

```python
torch.set_num_threads(1)          # tek PyTorch iş parçacığı
...
def med_ms(fn, reps, warm):
    for _ in range(warm):          # ısınma koşuları
        fn()
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter()   # duvar saati
        fn()
        ts.append(time.perf_counter() - t0)
    return float(np.median(ts) * 1e3)   # ortanca, ms
```
Eşleme: `med_ms(...)` → τ_A (ölçülen duvar saati gecikmesi, ms).

**Tez tanımıyla karşılaştırma: UYUMLU**
- **Faz hangi kanalda değerlendiriliyor:** Faz H(0) ile hesaplanıyor (`adam_phase`: `S.rates(F, G0, H0, …)`, satır 119) ve gecikme sonundaki kanalda değerlendiriliyor (`Gt[m], Ht[m]`).
  - Doğrulama: `ek2_dogrulama.py` P3, H(τ) ≠ H(0) kontrolü geçti.
- **min hangi eksen üzerinden:** Son eksen, yani K kullanıcı.
  - Sentetik `[3, 4]` girdiyle doğrulandı.
  - Bu modelde k kullanıcı indeksidir. İstemdeki "alt taşıyıcılar" ifadesi bu parçaya uymuyor: dar bantta alt taşıyıcı yok.
- **Gecikme ölçümü:** `time.perf_counter`, ısınma, ortanca. Tek iş parçacığı `torch.set_num_threads(1)` ile ayarlanıyor. Kayıtlı ölçümde işlemci `Intel(R) Xeon(R) Processor @ 2.10GHz`, iş parçacığı 1 (`results/mumiso_mobility_latency.json`).

**Tez metninde açıkça yazılması gereken iki not**
1. **Ara değerleme:** Etkin hız, τ_A'da kanal yeniden üretilerek değil, zaman ızgarasında hesaplanan eğrinin doğrusal ara değerlemesiyle bulunuyor.
   - Izgara: 40 ms'ye kadar 0,5 ms, sonra 5 ms adım (`audit/denetim_2026_12/madde10/MADDE10.md` §6).
   - Tam gecikmede yapılan denetim: `thesis_exp/p4/izgara_kontrol/`.
2. **Ön kodlayıcı:** Koddaki `"zf"`, MMSE düzenlileştirmeli ZF'dir (λ = Kσ²/P; `ris_mu/mumiso/system.py:236`).
- T_ov bu parçada yok. Duyarlılık analizinde ayrı bir betikle ekleniyor (`scripts/mumiso_aging_sensitivity.py`).

---

## P4. Kalibre edilmiş adım sayısı kuralı (Bölüm 5.4.4, Denklem 5.13)

**Kaynak:** `github.com/sedasavascisen/ris-latency-mobility`, commit `2d4a0bb`, `thesis_exp/tasarim_kurali/rule.py`, satır 12–13 ve 22–40

```python
T0_MS = 0.30                       # T0: SU-average başlangıcı [ms]
GRID_MS = 0.5                      # ψ̄ ortalamasının zaman adımı [ms]
...
def psi(cal, u):
    return np.interp(u, cal["_u"], cal["_psi"])          # tablonun ötesinde son değer (np.interp sınırlar)

def psi_bar(cal, a, b, du):
    if b <= 0:                                           # W = 0: ψ̄ = ψ
        return float(psi(cal, a))
    n = int(round(b / du))
    v = psi(cal, a + du * np.arange(n + 1))
    return float(np.trapezoid(v, dx=1.0) / n)            # [a, a + b] üzerinde yamuk ortalaması

def predict(cal, dT_ms, fd_hz, W_ms):
    out = {}
    for L in cal["LSET"]:                                # aday küme
        tau = L * dT_ms + T0_MS                          # τ = L·ΔT + T0
        a, b, du = fd_hz * tau / 1000.0, fd_hz * W_ms / 1000.0, fd_hz * GRID_MS / 1000.0
        out[L] = cal["R_floor"] + (cal["R0"][str(L)] - cal["R_floor"]) * psi_bar(cal, a, b, du)
    return max(out, key=out.get), out                    # L̂ = arg max R̂(L)
```
Eşleme: `out[L]` → R̂(L) · `cal["R_floor"]` → R_taban · `cal["R0"][L]` → r₀(L) · `psi_bar(a, b)` → ψ̄(f_d τ, f_d W) · `dT_ms` → ΔT · `fd_hz` → f_d · `W_ms` → W · `T0_MS` → T₀.

**Tez tanımıyla karşılaştırma: UYUMLU**

| Tez | Kod | Kanıt |
|---|---|---|
| T₀ = 0,30 ms | `T0_MS = 0.30` | `rule.py:12` |
| Kalibrasyon tohumu 12, 1,5 m/s | `seed: 12`, `velocity_mps: 1.5` | `raw/calibration.json` |
| 400 senaryo | `Aging(12, TIMES, v=V)`, varsayılan `n=400` | `calibrate.py:19`, `thesis_exp/p4/common.py:35` |
| Aday küme {1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 32, 48} | `LSET`, aynı | `calibrate.py:16` |
| W = 0 için ψ̄ = ψ | `if b <= 0: return psi(...)` | `rule.py:27-28` |
| R̂(L) ve arg max | `predict` | `ek2_dogrulama.py` P4: el hesabıyla 1e-12 içinde eşit |

Not: Yaşlanma çizelgesindeki 0,42 ms (Çizelge 5.2'de ölçülen SU-average süresi) bu kuralda kullanılmıyor. Kural her yerde 0,30 ms kullanıyor. Tezin iki değeri birlikte açıklaması bu kodla tutarlı.
