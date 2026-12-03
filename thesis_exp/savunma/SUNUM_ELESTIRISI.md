# Savunma sunumu: bir jüri üyesinin göreceği eksikler

3 Aralık 2026. İncelenen: `Doktora_Tez_Savunması_Seda_Savaşçı_Şen.pptx` (23 slayt). Her eksik, depodaki ölçüm dosyasıyla karşılaştırıldı. Bu raporda yeni ölçüm yok; her sayının kaynağı yanında.

## EN ÜSTTE: savunmayı en çok zorlayacak sorun

**Slayt 9 ve 10'daki birinci aşama sayılarının çoğu, tezin kendi bağımsız denetiminde (`audit/AUDIT_REPORT.md`) yeniden üretilemedi ya da yanlış karşılaştırmaya dayanıyor.** Denetimi bilen ya da kodu açan bir jüri üyesi bunları sorabilir. Sunumda bu sayıların kalması, tezin en güçlü yanı olan titizliği zayıflatır.

| Slayttaki iddia | Denetimde bulunan | Kaynak |
|---|---|---|
| CNN–LSTM 2,77°, "5 bağımsız koşu" | 3 tekrar: 3,18 / 2,77 / 3,90°. 2,77° en iyi tekrar; makaledeki ±0,09° GA bu yayılımla uyumsuz | `audit/raw/train/cnnlstm_N32_s*.json` |
| En yakın klasik CD ve AO: 3,50° | Yayımlanan kodla CD (K = 5) 104,0°. Ortak faz çıkarılınca **1,10°**, yani CNN–LSTM'den daha doğru. Alınan güçte CD etiketten **+2,14 dB** önde | `audit/raw/step2_baselines.json` |
| Çıkarım 0,08 ms (CD 0,15 ms) | 0,08 ms toplu tahminin örnek sayısına bölünmesi. Aynı CPU'da tek örnek: CNN–LSTM **0,80 ms**, CD (K = 5, Python) 1,78 ms, kapalı form **0,019 ms** | `audit/raw/step4_latency.json`, `thesis_exp/patent_d3/raw/latency.json` |
| N = 256'da 0,64 ms, 1 ms altında kalan tek yöntem | Tek örnek CNN–LSTM **2,66 ms** (1 ms üstünde); 0,64 ms'nin ölçüm betiği yok | `audit/raw/step4_latency.json` |
| Doğrudan faz 3,95° → sin/cos 2,77° (%29,9) | Aynı üreteçte doğrudan faz (FC-DNN) **83,85°**. Aynı mimaride sin/cos'un açıya üstünlüğü ise başka veride doğrulandı (aşağıda) | `audit/raw/train/fcdnn_direct_N32_s0.json` |
| Hibrit, yalnız-CNN ve yalnız-LSTM'den %20,9 / %19,0 iyi | Bu ablasyonun ölçüm dosyası depoda bulunamadı | — |
| CNN uzamsal komşuluğu yakalıyor (AS2) | Komşu eleman korelasyonu |ρ| ≤ 0,007; eleman sırası karıştırılınca RMSE farkı 3 tekrarın 2'sinde anlamsız | `audit/raw/step5_correlation.json`, `step5_permutation.json` |
| Etiket alınan gücü en büyütür | Etiket doğrudan bağlantıyı yok sayıyor; doğru optimum ortalama **2,20 dB** daha fazla güç alıyor | `audit/raw/step1_label_optimality.json` |

**Önerilen yaklaşım:** Birinci aşamayı "en iyi yöntem" olarak değil, **"faz süreksizliğinin giderilmesi: sin/cos gösterimi"** olarak sun. Bu katkı denetimden sağlam çıktı:
- Aynı mimaride sin/cos, doğrudan açıdan her senaryoda ve 3 tekrarın üçünde de daha doğru. SISO'da 14,63°'ye karşı 21,35° (1−cos kaybı) ve 30,33° (düz MSE). ±π yakınında fark büyüyor: 16,0°'ye karşı 62,7°. Kaynak: `results/sumiso_representation.json`, tez §6.4.
- 3GPP 38.901 kanalında sin/cos, doğrudan açıdan +1,63–1,86 b/s/Hz iyi (3 tekrar, GA sıfırı dışlıyor). Kaynak: `thesis_exp/infra/REPORT.md`.
- Az pilotlu ön kayıtlı deneyde sin/cos her pilot sayısında ve her tekrarda açıyı geçiyor. Kaynak: tez §6.7.

Karşılaştırma ve hız iddiaları (CD'den iyi, 0,08 ms, URLLC) ise sunumdan çıkarılmalı ya da ölçülmüş değerlerle değiştirilmeli. Bu konu, yayımlanmış makale için ne anlama geldiğiyle birlikte danışmanlarla konuşulmalı (`audit/AUDIT_REPORT.md` §4).

## Diğer eksikler (önem sırasıyla)

### 1. İki aşama arasındaki köprü eksik; gelecek çalışma olarak verilen şey zaten yapılmış

Slayt 21'de "tek geçişli kestiriciyi etkin hız çerçevesinde değerlendirmek" gelecek çalışma olarak geçiyor. Bu tezde yapıldı (tez §6.2):
- Hareketli kullanıcıda, aynı senaryolarda tek bir Adam adımı CNN–LSTM'i baskılıyor. t = 0'da CNN − Adam-1 = −0,143 b/s/Hz [−0,197; −0,089].
- CNN–LSTM yalnızca kapalı-form hizalamaya yakın: 400 senaryoda fark anlamsız, 6000 senaryoda biraz üstünde.

Jüri iki aşamayı ayrı iki tez gibi görebilir: birinci aşama "öğrenme en iyisi", ikinci aşama "öğrenilen kural milisaniye başına kaybediyor". Köprü slaydı bu gerilimi tezin ana mesajına çevirir: *doğru faz yetmez, zamanında olmalı*.

### 2. Yapay zekâ ekseninin olumsuz sonuçları sunumda yok

Sunumda öğrenmenin olumsuz bulgularından yalnızca biri var: eşit sürede baskılanan öğrenilmiş kural (slayt 16). Tezdeki diğer olumsuz bulgular eksik:
- **Çok kullanıcılı tek geçişli tahmin çapada donuyor.** Eğitilmemiş ve eğitilmiş ağ 3,7230 / 3,7230 (tez §4.1). Nedeni belirlenmiş ama düzgün olmayan bir fonksiyon (§4.2).
- **Az pilotlu kısmi kanal bilgisi deneyi (ön kayıtlı):** birincil ölçüt sağlanmadı. 9 pilotta yeni model en iyi klasik kolun 1,207 b/s/Hz altında (§6.7).
- **Konumdan faz tahmini:** kazanç öğrenmeye özgü değil. Eğitimsiz radyo haritası her odada CNN'i geçiyor (§6.6).

Titiz olumsuz sonuçlar bir doktora tezinin güçlü yanıdır. Sunmazsan jüri, birinci aşamanın olumlu tablosunu tezin genel sonucu sanar.

### 3. Ayrık faz (1/2/3 bit) slaydı yok

Jüri büyük olasılıkla soracak. Sonuçlar hazır:
- Tek kullanıcıda 1 bitte ayrık CD-1 11,998, CNN 11,589–11,718 b/s/Hz (§6.5).
- Makale 2, §VI-H'de çok kullanıcılı sonuçlar var.

Bir yedek slayt yeter.

### 4. Birinci aşamada kusurlu kanal bilgisi

Makalede "%10 hatada 4,2°" iddiası var. Denetimde model 19,00°, aynı girdiyle kapalı form 18,66° çıktı (`audit/raw/step6_eval.json`). Patent karşılaştırmasında da sonuç aynı: kapalı form her hata düzeyinde CNN–LSTM'den biraz iyi (`thesis_exp/patent_d3/RAPOR.md`).

Sunumda bu konu yok. Sorulursa doğru cevap: *"Kusurlu kanalda ağ, kapalı formu geçmiyor."*

### 5. İki aşama farklı kanal modelleri kullanıyor

Birinci aşamada Rayleigh ve 6 saçıcı var, ikinci aşamada 3GPP 38.901. Jüri "birinci aşamanın modeli gerçekçi kanalda çalışıyor mu?" diye sorabilir.

Tezdeki cevap:
- 38.901'de, SISO'da, ölçek-normalize girdiyle sin/cos CNN–LSTM'in RMSE'si 58,4–59,8°.
- Optimum 10,349 b/s/Hz iken model 9,302 b/s/Hz'e ulaşıyor (`thesis_exp/infra/REPORT.md`).
- Gösterimin katkısı korunuyor, mutlak doğruluk ise düşüyor.

### 6. İstatistik ve tekrar bilgisi

- Slayt 9 ve 10'da güven aralığı ya da tekrar yayılımı yok.
- İkinci aşama slaytlarında eşli GA var; birinci aşamada da aynı standart beklenir.

### 7. Küçük noktalar

- Slayt 8'deki "5 bağımsız koşu" bilgisinin depoda karşılığı yok. Denetimde 3 tekrar var.
- Slayt 21'deki "birinci aşama etiketleri kapalı biçimli çözümden" sınırı, jürinin şu sorusunu doğurur: *"Kapalı formu neden öğreniyoruz?"* Cevap hazırlanmalı. Katkı gösterimin kendisidir; kapalı formun olmadığı durumlar (çok kullanıcı, kısmi kanal bilgisi) tezde denendi ve olumsuz çıktı.
- Slayt 3'teki "Şekil 4.2" ile slayt 9'daki "Şekil 6.2" numaraları teze göre kontrol edilmeli.

## 20 günde yapılabilecek işler

| İş | Yeni ölçüm | Süre | Durum |
|---|---|---|---|
| A. Slayt 9–10 için ölçülmüş değerlerle yeni tablo | Hayır, mevcut dosyalar | 1 gün | Bu raporla hazır |
| B. Köprü slaydı (§6.2), olumsuz sonuçlar slaydı, ayrık faz yedek slaydı | Hayır | 1 gün | Hazırlanabilir |
| C. Hibrit / yalnız-CNN / yalnız-LSTM ablasyonu (AS2'nin %19–21'i), 3 tekrar, makale üreteci | Evet | ~40 dk, 2 paralel | Onay gerekiyor |
| D. Aynı mimaride FC-DNN sin/cos ile açı karşılaştırması (slayttaki 3,95 → 3,41) | Evet | ~10 dk | Onay gerekiyor |
| E. N = 256 doğruluk eğitimi | Evet | ~3 saat | İsteğe bağlı; düşük öncelik |
