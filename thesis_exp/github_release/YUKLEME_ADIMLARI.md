# Kodları GitHub'a yükleme (web arayüzüyle, 100 dosya sınırına göre)

Depo adresi (makalede geçen): **https://github.com/sedasavascisen/ris-latency-mobility**

GitHub'ın web arayüzü tek seferde en fazla 100 dosya kabul ediyor. Paket 185 dosya; bu yüzden üç parçaya bölündü. Her parça 100 dosyanın altında:

| Dosya | İçerik | Dosya sayısı |
| --- | --- | --- |
| `parti1.zip` | README, LICENSE, requirements, .gitignore, `ris_mu/`, `scripts/`, `paper/` | 67 |
| `parti2.zip` | `results/` ve `thesis_exp/` (p4 hariç) | 72 |
| `parti3.zip` | `thesis_exp/p4/` | 46 |

Üç parça birleştirilip sınandı: tablolar makaledekilerle birebir aynı çıkıyor. Pakette `__pycache__`, `.ipynb_checkpoints`, şifre, API anahtarı ya da kişisel not yok.

## Adımlar

1. **Depoyu hazırla.**
   - **Depo yoksa:** GitHub'da **+ → New repository**; ad `ris-latency-mobility`, **Public**; README, .gitignore ve lisans ekleme. **Create repository**.
   - **Depo varsa ve içinde eski dosyalar varsa:** önce eskileri sil. Web arayüzünde klasör silmek zahmetli; en kolayı depoyu **Settings → Delete this repository** ile silip yukarıdaki gibi yeniden oluşturmak.
2. Üç zip'i bilgisayarında aç. `parti1`, `parti2` ve `parti3` klasörleri çıkar.
3. **Parti 1:**
   - Depo sayfasında **Add file → Upload files**.
   - `parti1` klasörünün **içindekileri** (klasörün kendisini değil) sürükle bırak.
   - Alttaki **Commit changes**'e bas.
4. **Parti 2 ve 3:** aynı şekilde, sırayla `parti2` ve `parti3` klasörlerinin içindekileri yükle.
5. **Gizli dosya:** `.gitignore` bazı işletim sistemlerinde görünmez ve sürüklemeye girmeyebilir. Yükleme sonrasında depoda yoksa **Add file → Create new file** ile `.gitignore` adlı bir dosya oluşturup içine şunu yaz:
   ```
   __pycache__/
   *.pyc
   data_sumiso/
   results/*.pt
   ```
6. **Kontrol:** depo ana sayfasında README görünmeli ve `paper/`, `scripts/`, `results/`, `ris_mu/`, `thesis_exp/` klasörleri olmalı. `thesis_exp/` içinde `p4/`, `juri/`, `genis_bant/`, `infra/`, `denetim_log/`, `makale2_revizyon/` ve `tasarim_kurali/` bulunmalı.

İsteğe bağlı: **Releases → Create a new release** ile `v1.0-twc-submission` etiketi; Zenodo bağlantısıyla kalıcı DOI.

## Komut satırıyla (alternatif, tek seferde)

`ris-latency-mobility.zip` dosyasını açıp:
```bash
cd ris-latency-mobility
git init -b main
git add .
git commit -m "Code and stored results for the TWC submission"
git remote add origin https://github.com/sedasavascisen/ris-latency-mobility.git
git push -u origin main
```

## Not

Öğrenilen modelin ağırlıkları pakette yok; README bunların istek üzerine verileceğini söylüyor.
