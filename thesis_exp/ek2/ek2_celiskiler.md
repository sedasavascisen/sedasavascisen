# EK-2: Eke konmayan parçalar ve çelişkiler

Her madde için iki seçenek var: (a) tez metnini koda göre düzeltmek, (b) kodu teze göre düzeltip sonuçları yeniden üretmek. **Karar senin.**

## 0. Model tanımı (eke konmadı)

İstem gereği eke konmadı. Tezin Çizelge 4.1 ve 4.4'teki modeli, iki yayımlanan kodun hiçbiriyle birebir aynı değil:

| Özellik | Tez (Ç. 4.1 / 4.4) | `train_cnn_lstm.py` (61531b5) | `theta_NN_multioutput.m` |
|---|---|---|---|
| LSTM | 128 → 64, seyreltme yok | 2 katman × 128, aralarında seyreltme 0,2, ardından Linear(128→64) | LSTM(128) → LSTM(64) |
| Tam bağlantılı | 2048 → 256 → 128 → 64 | 2048 → 256 → 128 → 64 → 64 | eleman başına FC(2) |
| Parametre | 727 360 | 822 976 | 161 794 (MATLAB) / 162 562 (PyTorch) |
| Girdi normalleştirme | z-skor | z-skor (eğitim kümesi) | yok (`sequenceInputLayer` varsayılanı) |
| En iyileyici | Adam, lr 1e-3, ×0,5 (15/30/45), yığın 256, 50 dönem | aynı; ek olarak gradyan kırpma 1,0 ve en iyi doğrulama denetim noktası | Adam, lr 1e-3, ×0,5 her 15 dönemde, yığın 256, L2 1e-4 |
| İlklendirme | He + dik | PyTorch varsayılanı | MATLAB varsayılanı |
| 5 bağımsız koşu | var | tek tohum (42) | tek koşu |

Tezin 2,77°'si, kaydedilmiş bir model olmadığı için hiçbir koda kesin olarak bağlanamıyor. Aynı reçeteyle 3 tohum yeniden eğitildiğinde MATLAB mimarisi 3,18 / 2,77 / 3,90° veriyor (`audit/raw/train/`). MATLAB doğrulaması (`audit/denetim_2026_12/matlab_dogrulama.m`) bu soruyu kapatacak.

## 1. P1: Faz farkındalıklı kayıp (Denklem 4.12 ve 4.22)

**Kod** (`train_cnn_lstm.py:134-136`, commit 61531b5):
```python
def phase_aware_loss(y_pred, y_true):
    """(sin, cos) çiftleri üzerinde MSE: her yerde düzgün, ±π sıçraması yok."""
    return nn.functional.mse_loss(y_pred, y_true)
```

**Çelişki 1: ölçek.** `mse_loss`, [B, 2N] tensörünün 2·B·N öğesinin ortalamasını alıyor. Yani L_kod = L_PA / 2.
- `ek2_dogrulama.py` sonucu: ±179° (Δ = 2°) için tez tanımı 0,001218 rad², kod 0,000609; oran 0,5000.
- MATLAB'daki `regressionLayer` (yarım MSE) da aynı 1/2 çarpanını taşıyor.
- En iyileyici için önemsiz: sabit bir çarpan, Adam'da öğrenme oranını değiştirmez. Ama eke "birebir" konamaz.

**Çelişki 2: izdüşüm.** Kayıp, ağın ham çıktısı (ŝ, ĉ) üzerinde hesaplanıyor, izdüşümden (Denklem 4.11) önce. Tezdeki sin θ̂ ve cos θ̂ ise izdüşümlü değerler.
- Rastgele bir çıktıda ham kayıp 1,5028, izdüşümlü kayıp 0,9838 çıktı (`ek2_dogrulama.py`).
- Yani tez ile kod farklı bir büyüklüğü en küçüklüyor. Ham çıktıdaki kayıp, (ŝ, ĉ)'yi birim çembere de çekiyor.

**Seçenekler**
- **(a) Önerilen (uygulandı, `ek2_parcalar.md` P1):** Denklem 4.22'yi ve 1/(BN) çarpanını koru; yalnızca kaybın ham çıktı üzerinde hesaplandığını yaz ve kodun ölçeğini bir dipnotla belirt: *"L_PA = (1/(BN)) Σ_s Σ_n [(ŝ_{s,n} − sin θ*_{s,n})² + (ĉ_{s,n} − cos θ*_{s,n})²]; kayıp ağın ham çıktısı (ŝ, ĉ) üzerinde, Denklem 4.11'deki izdüşümden önce hesaplanır. Uygulamada ortalama 2BN öğe üzerinden alındığından kodun değeri L_PA/2'dir; sabit çarpan en küçükleyiciyi değiştirmez."* Bu yolla Şekil 2.5 notundaki 0,0012 rad² değeri (Δ = 2°, birim vektörler) geçerliliğini korur. Yeniden eğitim gerekmez.
- **(b)** Kodu izdüşümlü kayıpla değiştirip yeniden eğit. Sonuçlar değişir; MATLAB'da da yapılması gerekir. Savunmaya 10 gün kala önermiyorum.

## 2. P2: İzdüşüm ve faz geri kazanımı (Denklem 4.10 ve 4.11)

**Kod** (`train_cnn_lstm.py:142`; MATLAB `theta_NN_multioutput.m:107`):
```python
tp = torch.atan2(y_pred[:, :N], y_pred[:, N:])     # ilk N: sin, sonraki N: cos
```
```matlab
THETA_pred(i,:) = atan2(Ypred{i}(1,:), Ypred{i}(2,:));   % satır 1: sin, satır 2: cos (eleman başına)
```

**Çelişki:** Denklem 4.11'deki (s̃, c̃) = (ŝ, ĉ)/√(ŝ² + ĉ²) izdüşümü kodda yok; ε de yok.
- atan2 pozitif ölçekten bağımsız olduğu için θ̂ aynı çıkıyor (`ek2_dogrulama.py` P2 geçti). Fark yalnızca ŝ = ĉ = 0 durumunda: atan2(0, 0) = 0 döner, izdüşüm ise tanımsızdır.
- Çıktı düzeni iki kodda farklı:
  - PyTorch: [sin₁…sin_N, cos₁…cos_N].
  - MATLAB: eleman başına [sin; cos].

**Seçenekler**
- **(a) Önerilen (uygulandı, `ek2_parcalar.md` P2):** Tez metnini şöyle düzelt: *"θ̂ = atan2(ŝ, ĉ). atan2 pozitif ölçekten bağımsız olduğundan Denklem 4.11'deki izdüşüm θ̂'yı değiştirmez ve uygulamada ayrıca yapılmaz."* Bu cümleyle P2 eke konabilir.
- **(b)** İzdüşümü koda ekle. Sonuç değişmez, ama yayımlanan kod değişmiş olur.

## 3. P5: Periyodik denetleyici (Bölüm 5.5, Denklem 5.14)

**Kod** (`sedasavascisen` deposu, commit `12fda55`, `thesis_exp/p4/takip_duzeltme/run.py`, satır 151–170; `--fix 1` ile raporlanan sürüm):
```python
        ov = sum(max(0.0, min(b, q1) - max(a, q0)) for q0, q1 in pil_iv)   # [a, b) içindeki pilot süresi
        out[:, j] = acc * max(0.0, 1.0 - ov / DT_GRID)                    # pilot süresince hız 0
    return out.mean(1).astype(np.float32)                                   # pencerenin TAMAMI üzerinden ortalama
```
Faz, anlık görüntüden t_p + L·ΔT sonra uygulanıyor (`busy = t_p + L * MS_PER_STEP`, satır 115). Bu, tezdeki "pilotlardan sonra L·ΔT" ile aynı.

**Belirsizlik:** Kodda pilot aralığında hız sıfır sayılıyor, ama pilot süresi ortalamanın paydasında kalıyor. Yani ortalama pencerenin tamamı üzerinden alınıyor; bu, pilot yükünü bedel olarak yazan ("net of pilots") tanım. Tezdeki "pencere ortalaması pilot aralıkları dışında alınır" ifadesi iki biçimde okunabilir:
- pilot sırasında veri yok ve bu süre hesaba kayıp olarak girer: koda uygun;
- pilot süresi paydadan çıkarılır: koda aykırı ve pilot bedelini gizler.

**Seçenekler**
- **(a) Önerilen (uygulandı, `ek2_parcalar.md` P5):** Tez metnini şöyle düzelt: *"Pilot aralıklarında veri iletilmez ve bu aralıklarda hız sıfır alınır; pencere ortalaması pilot süresini de içeren pencerenin tamamı üzerinden hesaplanır."* Bu cümleyle P5 eke konabilir.
- **(b)** Pilot süresini paydadan çıkar. Bu, pilot bedelini azaltır ve Çizelge 6.8 değişir. Önermiyorum.

## 4. İstemdeki diğer kontroller

- **Değerlendirme kümeleri:** Önceki denetimde bulunan 900 / 600 farkı çözülmedi.
  - Statik küme 4200 / 900 / 900 bölünmüş, sonuçlar 600 test senaryosunda raporlanıyor. 600, betik varsayılanı; gerekçesi kayıtlı değil.
  - Adam'ın ayarlandığı 400 doğrulama senaryosu, öğrenilmiş ağın 500 senaryoluk kümesinin alt kümesi (`audit/denetim_2026_12/madde10/MADDE10.md` §4).
  - Tezde şöyle yazılabilir: *"Sonuçlar 900 test senaryosunun ilk 600'ünde raporlanmıştır."* Kodda doğrulandı: rapor `ev = te[:a.eval_n]` ile 900'lük test bölmesinin ilk 600 senaryosunda, `--eval-n 600` varsayılanıyla (`scripts/mumiso_equal_step.py:74, 107`). Gerekçesi kayıtlı değil; tezde "betik varsayılanı" olarak yazılmalı.
- **Tohumlar:** Kalibrasyon 12 ve sınama 13 (`thesis_exp/tasarim_kurali/`) tutarlı. EK-1'de seçim 12, raporlama 11 tohumuyla yapılıyor (`thesis_exp/genis_bant/REPORT.md`). Tezde "EK-1 için 11" yazıyorsa seçimin 12'de yapıldığı da belirtilmeli.
