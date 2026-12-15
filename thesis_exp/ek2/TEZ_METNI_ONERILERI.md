# Tez metnine önerilen değişiklikler (tek liste)

15 Aralık 2026. Kaynaklar: kod denetimi (`audit/denetim_2026_12/DENETIM_RAPORU.md`) ve EK-2 çalışması (`thesis_exp/ek2/`). Tez metni bu depoda olmadığı için bölüm ve denklem numaraları istemlerdeki numaralardan alındı. Her cümleyi teze koymadan önce ilgili yerle karşılaştır.

Kodla doğrulanmış olanlar teze konabilir. **[MATLAB]** işaretli maddeler önce senin MATLAB çıktınla (`audit/denetim_2026_12/matlab_dogrulama.m`) doğrulanmalı; o zamana kadar teze sayı yazılmamalı.

## A. EK-2 ve yöntem tanımları (kodla doğrulandı)

| Yer | Önerilen metin |
|---|---|
| Denklem 4.22 ve sonrası (P1) | *"L_PA = (1/(BN)) Σ_s Σ_n [(ŝ_{s,n} − sin θ*_{s,n})² + (ĉ_{s,n} − cos θ*_{s,n})²]. Kayıp ağın ham çıktısı (ŝ, ĉ) üzerinde, Denklem 4.11'deki izdüşümden önce hesaplanır; böylece kayıp çıktıyı birim çembere de yaklaştırır."* Dipnot: *"Uygulamada ortalama 2BN öğe üzerinden alındığından kodun değeri L_PA/2'dir; sabit çarpan en küçükleyiciyi değiştirmez."* |
| Denklem 4.11 sonrası (P2) | *"Faz θ̂ = atan2(ŝ, ĉ) ∈ (−π, π] ile geri kazanılır. atan2 pozitif ölçekten bağımsız olduğundan Denklem 4.11'deki izdüşüm θ̂'yı değiştirmez ve uygulamada ayrıca yapılmaz. Çıktı vektörünün ilk N öğesi sinüs, sonraki N öğesi kosinüs bileşenidir."* |
| Tanım 1 / Bölüm 5.3 (P3) | *"Etkin hız, H(0) ile hesaplanan fazın, ön kodlayıcı o anki kanaldan yeniden hesaplanarak, zaman ızgarasındaki kanallarda değerlendirilmesiyle elde edilen eğrinin ölçülen gecikmede doğrusal ara değerlenmesiyle bulunur. Izgara 40 ms'ye kadar 0,5 ms, 45–100 ms arasında 5 ms adımlıdır."* |
| Ön kodlayıcı tanımı | *"Ön kodlayıcı, MMSE düzenlileştirmeli sıfır zorlamadır (λ = Kσ²/P)."* "ZF" geçen yerlerde, ilk geçtiği yerde bu tanım verilmeli. Geniş bant ekindeki "taze ZF" ifadesi de buna göre düzeltilmeli. |
| Bölüm 5.5, Denklem 5.14 (P5) | *"Her güncellemede önce T_p süresince pilot gönderilir; bu aralıkta veri iletilmez ve hız sıfır alınır. Ardından soğuk ya da sıcak başlatmalı L adım çalıştırılır ve faz, pilotların bitiminden L·ΔT sonra uygulanır. Pencere ortalaması R̄_W, pilot aralıklarını da içeren W penceresinin tamamı üzerinden alınır."* |

## B. İkinci aşamada gecikme tanımları (kodla doğrulandı)

| Yer | Önerilen metin |
|---|---|
| Çizelge 6.6 notu | *"Adam-L gecikmesi L·1,6625 ms alınmıştır (8 adım için ölçülen 13,3 ms / 8); SU-average başlangıcı (0,42 ms) bu çizelgede eklenmemiştir."* |
| Çizelge 5.2 ve 6.6 (CD) | *"CD gecikmesi (880,8 ms), erken duran varsayılan çağrının tek senaryodaki ortanca süresidir; bu çağrıda 6 tarama yapılmıştır. Tek taramalık süre ayrıca ölçülmüştür: 107 ms, 10 senaryo."* "8 tarama" ve "880,8/8" ifadeleri kaldırılmalı. |
| T₀ | *"T₀, tasarım kuralında ve geniş bant ekinde 0,30 ms, yaşlanma çizelgesinde ölçülen başlangıç süresi olarak 0,42 ms'dir."* |
| Statik küme | *"Statik küme 4200 / 900 / 900 bölünmüştür; sonuçlar 900 test senaryosunun ilk 600'ünde raporlanmıştır (betik varsayılanı). Adam'ın ayarlandığı 400 doğrulama senaryosu, öğrenilmiş ağın 500 senaryoluk doğrulama kümesinin alt kümesidir."* |
| EK-1 gecikme | *"Gecikme τ = 0,30 + a_J + b_J·L ile, L ∈ {1, 4, 16} ölçümlerine uydurulan doğrudan hesaplanmıştır; zamanlanan çağrı SU-average başlangıcını zaten içerdiğinden başlangıç süresi iki kez sayılmıştır (≈ 0,3 ms, sonuca etkisi ihmal edilebilir). (1, 4) yapılandırmasının gecikmesi 5,35 ms'dir."* |
| EK-1 tohumlar | *"Yapılandırmalar 12 numaralı tohumda seçilmiş, sonuçlar 11 numaralı tohumda raporlanmıştır."* |
| Şekil 6.7a | ×0,96 çarpanı iki depoda da bulunamadı. Şeklin betiği bulunana kadar model eğrisi için kaynak belirtilmeli ya da şekil yeniden üretilmeli. |

Bu farklar ikinci aşamanın sonuçlarını değiştirmez, yalnızca tanımları netleştirir. "Başlangıç süresi eklense de sıralama değişmez" iddiası ayrıca sınanmadı; teze bu iddia yazılacaksa önce kontrol edilmeli.

## C. Birinci aşama (MATLAB doğrulaması bekleniyor)

| Yer | Durum | Öneri |
|---|---|---|
| Çizelge 4.3, genlik ve SNR | **[MATLAB]** Kodla üretilemedi (NumPy aktarımı: \|F\| 0,096; SNR 4,8 / 16,9 dB; kazanç 12,1 dB) | MATLAB çıktısındaki değerler yazılacak; 17,9 ve 18,4 dB kaynağı bulunmazsa çıkarılacak |
| Çizelge 4.3, etiket istatistikleri | Tutarlı | Olduğu gibi kalabilir |
| KS testi | Koddaki çağrı yanlış | *"Etiketler Uniform(−π, π) dağılımına karşı yapılan Kolmogorov–Smirnov testinde düzgün dağılımla tutarlıdır (n = 1 280 000, p = [MATLAB değeri]). Etiket iki bağımsız düzgün fazın farkı olduğundan bu sonuç tanım gereği beklenir."* |
| Komşu eleman ilişkisi | Tanım doğru; değer tek çekilişe bağlı | *"Komşu iki elemanın kanal katsayılarının gerçel kısımları arasındaki ilişki tüm veride [MATLAB değeri]'dir."* (NumPy aktarımında 0,024) |
| Çizelge 4.1 ve 4.4, model ve eğitim | **[MATLAB]** İki kodla da uyuşmuyor | Sonucu üreten model (büyük olasılıkla MATLAB: LSTM(128) → LSTM(64), eleman başına FC(2); 161 794 parametre; z-skor yok) yazılmalı. "He + dik ilklendirme" ve "5 bağımsız koşu" kayıt yoksa çıkarılmalı |
| 2,77° ve SR@5 | **[MATLAB]** | Kaydedilmiş model ya da test sonucu bulunursa oradan; bulunmazsa tekrar yayılımıyla birlikte (3 tekrar: 2,77–3,90°) |
| Doğrudan faz 3,95° ve %29,9 | Kaynak yok | Çıkarılmalı. Yerine aynı mimaride ölçülen gösterim karşılaştırması konmalı: SISO 14,63°'ye karşı 21,35° / 30,33° (tez §6.4, `results/sumiso_representation.json`) |
| Ablasyon: yalnız-CNN 3,50°, yalnız-LSTM 3,42° | Kaynak yok | Ölçülen değerler: yalnız-CNN 5,04–5,54°, hibrit %37,2 daha iyi; yalnız-LSTM bu reçeteyle öğrenmiyor (`thesis_exp/savunma/ablasyon/RAPOR.md`) |
| Çizelge 6.1, klasik yöntemler | Değerler koda elle yazılmış; dört betiğin metriği faz RMSE'si değil | Karşılaştırma alınan güç (dB) ve ortak fazdan bağımsız RMSE ile verilmeli: CD (I = 5) 1,08°, +2,14 dB. Kesin değerler MATLAB çıktısından |
| 0,08 ms, Transformer 1,1 ms, ölçeklenebilirlik | Toplu ve elle yazılmış değerler | Ya ölçülmüş tek örnek gecikmesi (MATLAB çıktısı) ya da *"toplu tahmin iş hacmi"* olduğu açıkça yazılmalı; ölçeklenebilirlik ve Transformer karşılaştırması ölçüm bulunmazsa çıkarılmalı |

## D. Yeniden üretilebilirlik çizelgesi (EK-2.1)

`thesis_exp/ek2/ek2_ortam.md`. İkinci aşama sütunu hazır. Birinci aşamadaki BELİRSİZ alanlar (MATLAB ve Toolbox sürümü, işlemci, GPU, "5 koşu"nun tohumları) senin bilgisayarındaki kayıtlardan doldurulmalı.
