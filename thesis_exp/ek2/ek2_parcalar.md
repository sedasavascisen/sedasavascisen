# EK-2: Seçilmiş kod parçaları (eke konmaya hazır olanlar)

14 Aralık 2026. Kaynak istem: `Claude_Code_EK2_Kod_Parcalari_Promptu.md`.

Çıktılar istemdeki `ek2/` yerine `thesis_exp/ek2/` klasörüne yazıldı. Projenin CLAUDE.md kuralına göre yeni çıktılar yalnızca `audit/` ya da `thesis_exp/` altına yazılabiliyor. Depolardaki hiçbir kaynak dosyası değiştirilmedi.

Parçalar yayımlanan koddan alıntıdır. Değişiklikler yalnızca şunlar: kaynakta var olan yorum ve belge dizeleri Türkçeleştirildi; aradaki satırlar `...` ile kısaltıldı. Koda yeni yorum eklenmedi; açıklamalar parçaların altındaki eşleme satırlarında.

## Özet (15 Aralık güncellemesi: önerilen tez metinleri uygulandı)

| Parça | Sonuç | Eke |
|---|---|---|
| P1 Faz farkındalıklı kayıp | UYUMLU, aşağıdaki **tez metniyle** (kayıp ham çıktıda; kodun ölçeği L_PA/2, dipnotta) | Hazır, metin değişikliğine bağlı |
| P2 Faz geri kazanımı | UYUMLU, aşağıdaki **tez metniyle** (izdüşüm θ̂'yı değiştirmez) | Hazır, metin değişikliğine bağlı |
| P3 Etkin hız | UYUMLU (iki not ile) | Hazır |
| P4 Kalibre edilmiş adım sayısı kuralı | UYUMLU | Hazır |
| P5 Periyodik denetleyici | UYUMLU, aşağıdaki **tez metniyle** (pilot süresi sıfır hızla ortalamada) | Hazır, metin değişikliğine bağlı |
| Model tanımı (`nn.Module`) | Eke konmaz (istem gereği); Çizelge 4.1 ve 4.4 MATLAB doğrulamasını bekliyor | — |

İstemin 6. kuralı en fazla 5 parça diyor. Beş parçanın hepsi bu sınırın içinde.

**Önemli:** P1, P2 ve P5 yalnızca tez metnindeki ilgili cümleler aşağıdaki gibi değiştirilirse eke konabilir. Metin değişmezse bu üç parça yine ÇELİŞKİLİ olur (`ek2_celiskiler.md`).

---

## P1. Faz farkındalıklı kayıp (Bölüm 4.3, Denklem 4.12 ve 4.22)

**Kaynak:** `github.com/sedasavascisen/RIS-Phase-Discontinuity-Dataset`, commit `61531b5`, `train_cnn_lstm.py`, satır 134–136 ve 165–166

```python
def phase_aware_loss(y_pred, y_true):
    """(sin, cos) çiftleri üzerinde MSE: her yerde düzgün, ±π sıçraması yok."""
    return nn.functional.mse_loss(y_pred, y_true)
...
        Yh = model(X)
        L  = phase_aware_loss(Yh, Y)
```
Eşleme: `Yh` → ağın ham çıktısı [B, 2N], izdüşüm yok · `Yh[:, :N]` → ŝ · `Yh[:, N:]` → ĉ · `Y` → (sin θ*, cos θ*) · `phase_aware_loss` → L_PA/2.

**Önerilen tez metni (Denklem 4.22 ve hemen ardından):**
> L_PA = (1/(BN)) Σ_s Σ_n [(ŝ_{s,n} − sin θ*_{s,n})² + (ĉ_{s,n} − cos θ*_{s,n})²]. Kayıp ağın ham çıktısı (ŝ, ĉ) üzerinde, Denklem 4.11'deki izdüşümden önce hesaplanır; böylece kayıp çıktıyı birim çembere de yaklaştırır.¹
>
> ¹ Uygulamada ortalama 2BN öğe üzerinden alındığı için kodun değeri L_PA/2'dir. Sabit bir çarpan en küçükleyiciyi değiştirmez.

**Karşılaştırma:**
- Önerilen metinle **UYUMLU**. `ek2_dogrulama.py`: kod = L_PA/2, ham çıktıda eşit (fark < 1e-6).
- Ham çıktı, birim çemberdeki hedeflere eşit olduğunda L_PA(θ, θ) = 0.
- Birim vektörler için Δ = 2° (±179°) değeri 0,001218 rad². Şekil 2.5 notundaki 0,0012 geçerliliğini koruyor.
- Fonksiyon mimariden bağımsız: girdisi yalnızca [B, 2N] çıktı ve hedef.

---

## P2. Faz geri kazanımı (Denklem 4.10 ve 4.11)

**Kaynak:** aynı commit, `train_cnn_lstm.py`, satır 139–145

```python
def rmse_deg(y_pred, y_true, N):
    """Faz farkındalıklı RMSE, derece (makalede Denklem 9)."""
    with torch.no_grad():
        tp = torch.atan2(y_pred[:, :N], y_pred[:, N:])
        tt = torch.atan2(y_true[:, :N], y_true[:, N:])
        diff = torch.atan2(torch.sin(tp - tt), torch.cos(tp - tt))
        return (torch.sqrt((diff**2).mean()) * 180 / torch.pi).item()
```
Eşleme: `y_pred[:, :N]` → ŝ (ilk N: sin) · `y_pred[:, N:]` → ĉ (sonraki N: cos) · `tp` → θ̂ = atan2(ŝ, ĉ) · `tt` → θ* · `diff` → sarılı hata, (−π, π].

**Önerilen tez metni (Denklem 4.11'in ardından):**
> Faz θ̂ = atan2(ŝ, ĉ) ∈ (−π, π] ile geri kazanılır. atan2 pozitif ölçekten bağımsız olduğundan Denklem 4.11'deki izdüşüm θ̂'yı değiştirmez ve uygulamada ayrıca yapılmaz. Çıktı vektörünün ilk N öğesi sinüs, sonraki N öğesi kosinüs bileşenidir.

**Karşılaştırma:**
- Önerilen metinle **UYUMLU**. `ek2_dogrulama.py`: izdüşümlü ve izdüşümsüz θ̂ eşit; çıktı düzeni doğru; θ̂ aralıkta.
- Not: MATLAB betiğinde çıktı eleman başına [sin; cos] (`theta_NN_multioutput.m:107`). Ekte PyTorch parçası gösterildiği için metindeki düzen cümlesi PyTorch'a göre yazıldı.

---
---

## P3. Etkin hız (Bölüm 5.3, Denklem 5.3, Tanım 1)

**Kaynak 1:** `github.com/sedasavascisen/ris-latency-mobility`, commit `2d4a0bb`, `scripts/mumiso_aging.py`, satır 109–111 ve 179–186

```python
def rate_at(th, m):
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
Eşleme: `th` → θ_A (H(0) ile hesaplanmış faz) · `Gt[m], Ht[m]` → H(t_m); ön kodlayıcı `S.rates` içinde bu kanaldan yeniden hesaplanır · `.min(-1)` → min_k (k: kullanıcı) · `lat` → τ_A · `curve[k][m]` → min_k R_k(θ_A; H(t_m)) · `v` → R_A^eff · `nv` → σ² · `pt` → P.

**Kaynak 2:** aynı commit, `scripts/mumiso_mobility_latency.py`, satır 51 ve 68–76

```python
torch.set_num_threads(1)
...
def med_ms(fn, reps, warm):
    for _ in range(warm):
        fn()
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter()
        fn()
        ts.append(time.perf_counter() - t0)
    return float(np.median(ts) * 1e3)
```
Eşleme: `set_num_threads(1)` → tek PyTorch iş parçacığı · `warm` → ısınma koşusu sayısı · `perf_counter` → duvar saati · `med_ms(...)` → τ_A, ortanca, ms.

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
T0_MS = 0.30
GRID_MS = 0.5
...
def psi(cal, u):
    return np.interp(u, cal["_u"], cal["_psi"])          # tablonun ötesinde son değer (np.interp sınırlar)

def psi_bar(cal, a, b, du):
    if b <= 0:
        return float(psi(cal, a))
    n = int(round(b / du))
    v = psi(cal, a + du * np.arange(n + 1))
    return float(np.trapezoid(v, dx=1.0) / n)

def predict(cal, dT_ms, fd_hz, W_ms):
    out = {}
    for L in cal["LSET"]:
        tau = L * dT_ms + T0_MS
        a, b, du = fd_hz * tau / 1000.0, fd_hz * W_ms / 1000.0, fd_hz * GRID_MS / 1000.0
        out[L] = cal["R_floor"] + (cal["R0"][str(L)] - cal["R_floor"]) * psi_bar(cal, a, b, du)
    return max(out, key=out.get), out
```
Eşleme: `T0_MS` → T₀ = 0,30 ms · `GRID_MS` → ψ̄ ortalamasının zaman adımı (0,5 ms) · `b <= 0` → W = 0 için ψ̄ = ψ · `trapezoid` → [a, a + b] üzerinde yamuk ortalaması · `LSET` → aday küme · `tau` → τ = L·ΔT + T₀ · `max(out, key=out.get)` → L̂ = arg max R̂(L) · `out[L]` → R̂(L) · `cal["R_floor"]` → R_taban · `cal["R0"][L]` → r₀(L) · `psi_bar(a, b)` → ψ̄(f_d τ, f_d W) · `dT_ms` → ΔT · `fd_hz` → f_d · `W_ms` → W · `T0_MS` → T₀.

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

---

## P5. Periyodik denetleyici (Bölüm 5.5, Denklem 5.14)

**Kaynak:** `github.com/sedasavascisen/sedasavascisen` (tez deposu), commit `12fda55`, `thesis_exp/p4/takip_duzeltme/run.py`, satır 112–116 ve 151–170 (`--fix 1`, Çizelge 6.8'i üreten sürüm)

```python
def simulate(L, t_p, warm, period=None):
    """Her `period` ms'de (None ise ardışık) anlık görüntü: pilotlar [s, s + t_p]
    veri taşımaz, ardından L adım, sonra uygulama."""
    busy = t_p + L * MS_PER_STEP
    cycle = busy if period is None else period
...
def _fixed_rates(events, pil_iv):
    """Izgara örneği m için [t_m, t_m + DT) üzerinde zaman ağırlıklı hız: tam uygulama anları, kesirli pilotlar."""
...
        # [a, b) içindeki etkin fazlar: a anında ya da öncesindeki son olay, sonra (a, b) içindeki olaylar
        before = [e for e in events if e[0] <= a]
        cur = before[-1][1] if before else th0
        cuts = [(a, cur)] + [(t, ph) for t, ph in events if a < t < b]
        acc = np.zeros(400)
        for i, (t0, ph) in enumerate(cuts):
            t1 = cuts[i + 1][0] if i + 1 < len(cuts) else b
            acc += (t1 - t0) / DT_GRID * minrate(ph, m).numpy()
        ov = sum(max(0.0, min(b, q1) - max(a, q0)) for q0, q1 in pil_iv)
        out[:, j] = acc * max(0.0, 1.0 - ov / DT_GRID)
    return out.mean(1).astype(np.float32)
```
Eşleme: `busy` → T_p + L·ΔT (faz, pilotlar bittikten L·ΔT sonra uygulanır) · `ov` → [a, b) içindeki pilot süresi · `1 − ov/DT_GRID` → pilot süresince hız 0 · `out.mean(1)` → W penceresinin tamamı üzerinden ortalama · `t_p` → T_p · `L * MS_PER_STEP` → L·ΔT · `period` → U · `warm` → sıcak/soğuk başlatma · `out.mean(1)` → R̄_W · `minrate` → min_k R_k.

**Önerilen tez metni (Denklem 5.14'ün açıklaması):**
> Her güncellemede önce T_p süresince pilot gönderilir; bu aralıkta veri iletilmez ve hız sıfır alınır. Ardından soğuk ya da sıcak başlatmalı L adım çalıştırılır ve faz, pilotların bitiminden L·ΔT sonra uygulanır. Pencere ortalaması R̄_W, pilot aralıklarını da içeren W penceresinin tamamı üzerinden alınır; böylece pilot süresi bir kayıp olarak hesaba girer.

**Karşılaştırma:**
- Önerilen metinle **UYUMLU**. Kodda `busy = t_p + L·ΔT` (satır 115) ve pilot payı `1 − ov/DT` ile sıfırlanıyor.
- `ek2_dogrulama.py`'de P5 için otomatik bir sınama yok: fonksiyon betik düzeyindeki veri ve argümanlara bağlı. Uyum kod okumasıyla belirlendi.
