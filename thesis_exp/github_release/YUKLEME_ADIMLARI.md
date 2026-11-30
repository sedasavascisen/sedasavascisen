# Kodları GitHub'a yükleme adımları

Makalede verilen adres: **https://github.com/sedasavascisen/ris-latency-mobility**

Yüklenecek paket `ris-latency-mobility.zip` (179 dosya, açılınca yaklaşık 18 MB). Paket, makalenin son hâlinin (v28) dayandığı kodu ve kayıtlı sonuçları içeriyor:
- simülasyon paketi;
- ana deney betikleri ve sonuçları;
- tablo ve şekil üreticileri;
- revizyon kontrolleri;
- İngilizce README.

**Sınandı:** paket boş bir klasörde açılıp çalıştırıldığında Tablo III, IV ve V makaledekilerle birebir aynı çıkıyor ve beş şekil üretiliyor.

## Adım 0: Hazırlık (bir kez)

1. Bilgisayarında Git kurulu olsun: `git --version`.
2. GitHub hesabına giriş yap. Komut satırından yükleme için ya GitHub Desktop'ı ya da bir "personal access token"ı kullanman gerekir. GitHub artık şifreyle push kabul etmiyor.

## Adım 1: Depo var mı kontrol et

Tarayıcıda https://github.com/sedasavascisen/ris-latency-mobility adresini aç.
- **Sayfa açılmıyorsa (404):** depo yok, Adım 2A.
- **Depo var ve içinde eski dosyalar varsa:** Adım 2B.

## Adım 2A: Depo yoksa, yeni depo

1. GitHub'da sağ üstte **+** → **New repository**.
2. Ad: `ris-latency-mobility`. **Public** seç. README, .gitignore ve lisans **ekleme** (paketin içinde zaten var).
3. **Create repository**'ye bas.
4. Bilgisayarında zip'i aç ve terminalde:

```bash
cd ris-latency-mobility
git init -b main
git add .
git commit -m "Code and stored results for the TWC submission"
git remote add origin https://github.com/sedasavascisen/ris-latency-mobility.git
git push -u origin main
```

## Adım 2B: Depo varsa, eski içeriği güncelle

```bash
git clone https://github.com/sedasavascisen/ris-latency-mobility.git eski_depo
```

Sonra `eski_depo` klasöründe `.git` klasörü **dışındaki** her şeyi sil ve yerine zip'ten çıkan `ris-latency-mobility` klasörünün içeriğini kopyala. Gizli dosyalar dahil: `.gitignore`. Ardından:

```bash
cd eski_depo
git add -A
git commit -m "Update for the revised manuscript (v28): revision checks, corrected Table V, new README"
git push
```

`git add -A` silinen eski dosyaları da kaydeder. Örneğin makalede artık olmayan CNN–LSTM dosyaları depodan da kalkar.

## Adım 3: Kontrol

- GitHub sayfasında README'nin göründüğünü ve `paper/`, `scripts/`, `results/`, `ris_mu/`, `thesis_exp/` klasörlerinin geldiğini kontrol et.
- İsteğe bağlı: sağ menüden **Releases → Create a new release**, etiket `v1.0-twc-submission`. Gönderim anındaki sürüm sabitlenir.
- İsteğe bağlı: depoyu Zenodo'ya bağlarsan kalıcı bir DOI alırsın; hakemler bunu sever.

## Dikkat edilecekler

- **Öğrenilen modelin ağırlıkları** (`mumiso_eqstep_L*.pt`) pakette yok. README bunların istek üzerine verileceğini söylüyor. Ağırlık arşivini (`ris_mu_agirliklar_2026-10-27.tar.gz`) bulursan depoya değil, bir GitHub Release'e ek dosya olarak yükle.
- **Pakette olmayanlar:** kaynak PDF'leri, tezin Türkçe notları, Makale 1'e ait dosyalar ve bu oturumun kayıtları. Kişisel bilgi ve mutlak dosya yolu taraması temiz.
- Makaleyi gönderirken **Data and Code Availability** bölümündeki adres bu depoyu gösteriyor; depo herkese açık (public) olmalı.

## Paketi yeniden üretmek

Paket, tez deposundan tek komutla yeniden kurulur:

```bash
python3 thesis_exp/github_release/build_release.py
```
