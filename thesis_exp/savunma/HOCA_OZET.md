# Tez birinci aşama: kod denetimi özeti

Seda Savaşçı Şen · Aralık 2026 · Ayrıntılı rapor: `audit/denetim_2026_12/DENETIM_RAPORU.md`

## Amaç

Teze yalnızca doğrulanmış sayıları koymak. Tez henüz jüriye teslim edilmedi. Makale konusu savunmadan sonra değerlendirilecek.

## Ne yapıldı

Birinci makalenin yayımlanan kodu okundu ve çalıştırıldı. Tezdeki her sayı, onu üreten kod satırıyla karşılaştırıldı. MATLAB olmadığı için veri üreteci Python'a aktarıldı. Bu, aynı dağılımdan bağımsız bir çekiliş verir; kesin değerler MATLAB'da doğrulanacak.

## Bulgular

| Konu | Tezdeki | Koddan | Durum |
|---|---|---|---|
| Etiket istatistikleri (ort, std, çarpıklık, basıklık) | ≈0 / 1,814 / 0,003 / 1,80 | 0,0005 / 1,813 / −0,0007 / 1,80 | ✔ Tutarlı |
| Sin/cos, doğrudan açıdan iyi (aynı mimari) | var | Her testte ve her tekrarda doğrulandı | ✔ Sağlam katkı |
| \|F\| ortalaması | 0,031 | 0,096; hesaplayan satır kodda yok | ✘ |
| SNR: RIS'siz / RIS'li / kazanç | 8 / 25 / 17 dB | 4,8 / 16,9 / 12,1 dB | ✘ |
| 17,9 ve 18,4 dB | var | Üreten betik yok | ? |
| KS testi p > 0,05 | var | Koddaki çağrı normal dağılıma karşı sınıyor: p = 0. Düzgün dağılıma karşı p = 0,85 | ✘ Kod hatası |
| Komşu eleman ilişkisi < 0,10 | var | Tüm veride 0,024; 500 örnekte tek çekilişe bağlı | ~ Değer düzeltilmeli |
| Parametre sayısı ve eğitim ayarları | 727 360; AdamW, yığın 64 | Yayımlanan PyTorch 822 976; MATLAB ana betiği 161 794, Adam, yığın 256 | ✘ |
| CD / AO 3,50° (3,49 / 3,20°) | var | Koda elle yazılmış. Ölçülünce ortak faz çıkarıldığında 1,1°; alınan güçte etiketten +2,1 dB | ✘ |
| Diğer klasikler (PGD, WMMSE, PSO, SPA) | 4,00–5,00° | Betikler faz RMSE'si değil, başka bir büyüklük basıyor | ✘ |
| Doğrudan faz 3,95° (iki ayrı model) | var | Sonuç dosyası yok; aynı üreteçte FC-DNN 84° | ✘ |
| 0,08 ms (CPU) | var | Toplu ve büyük olasılıkla GPU ölçümü; CPU'da tek örnek 0,6–0,8 ms | ✘ |
| Ölçeklenebilirlik 0,08 → 0,64 ms | ölçülmüş | Koda elle yazılmış | ✘ |
| İkinci aşama (gecikme tanımları) | — | Tanım farkları var; sonuçları değiştirmesi beklenmiyor. 126/126 kontrol geçiyor | ~ Tanımlar netleşecek |

## Önerilen yol

1. **MATLAB doğrulaması.** Kendi MATLAB kodlarımla `matlab_dogrulama.m`'yi çalıştırıyorum. Betik bütün birinci aşama sayılarını tek seferde üretiyor.
2. **Kayıp dosyalar.** Eğitilmiş model, test sonuçları, ablasyon ve gecikme betiklerini arıyorum.
3. **Tezde birinci aşama.** Katkı "faz süreksizliğinin sin/cos gösterimiyle giderilmesi" olarak çerçevelenir. Doğrulanamayan her sayı çıkarılır; yerine ölçülmüş değer konur.
4. **Kısa bir alt bölüm:** "Yeniden üretim ve düzeltmeler". Örnek cümle: *"Tez çalışmasında yapılan yeniden ölçümde bazı değerlerin üretici kodla elde edilemediği görülmüş; bu tezde yeniden ölçülen değerler verilmiştir."*
5. **Savunma sunumu.** Slayt 9–10 ölçülmüş değerlerle güncellenir. Köprü slaydı (birinci aşama modeli etkin hız çerçevesinde), olumsuz sonuçlar ve ayrık faz yedek slaytları eklenir.

## Sizden istediğim

- Çizelge 4.3'teki değerler ve klasik yöntemlerin RMSE'leri nasıl üretilmişti, hatırlıyor musunuz? Eski bir betik ya da çıktı olabilir.
- Birinci aşamanın yukarıdaki çerçeveyle yazılması konusunda görüşünüz.
