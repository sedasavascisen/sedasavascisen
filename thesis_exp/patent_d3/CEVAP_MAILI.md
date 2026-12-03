**Kime:** skalender@bursauludagtto.com
**Bilgi (cc):** tugba.gulmez@destekpatent.com; lokmanatik@duzce.edu.tr; grpdst-ULUDAGTTO@destekpatent.com; murtazacicioglu@uludag.edu.tr; alicalhan@duzce.edu.tr; sedasavascisen@duzce.edu.tr
**Konu:** RE: Dünya Çapında Patent Araştırması Talebi – 183668 (buluş basamağı: aynı koşulda karşılaştırma)

Sevcan Hanım merhaba,

Raporun "Uyarılar" kısmında istenen, D3'e (Fondo-Ferreiro ve ark., IEEE Access 2025) göre aynı test koşullarında doğruluk ve hesaplama süresi karşılaştırmasını yaptık. Deney planını ve karar ölçütünü sonuçlardan önce kayıt altına aldık; ayrıntılı teknik rapor ektedir. Kısaca:

**Koşullar:** Buluşun kendi kanal modeli (32 elemanlı RIS, 40 000 senaryo); kanala eklenen gürültüyle dört farklı kanal kestirim hatası düzeyi; tüm yöntemler için aynı veri ve aynı gürültü; sinir ağları için aynı eğitim reçetesi (buluşun reçetesi) ve 3 tekrar. Hesaplama süresi aynı işlemcide, tek iş parçacığıyla ölçüldü.

**D1 ve D2 hakkında:** D1 ve D2 ile aynı koşullarda doğrudan karşılaştırma yapılmamıştır. D1'in girdisi pilot sinyalidir ve esas amacı faz vektörünün yüzeye iletim yükünü azaltmaktır; buluşun kanal katsayısı girdisiyle aynı koşulda çalıştırılabilmesi için ağlarının uyarlanması gerekir ve bu durumda karşılaştırılan yöntem artık D1'in kendisi olmaz. D2 ise RIS değil, güç ölçümlerinden anten dizisi kalibrasyonu yöntemidir; raporunuzda da esas olarak evrişim–LSTM yapısının ve gerçek–sanal bileşenli hata kaybının bilindiğini göstermek için kullanılmıştır. Bu nedenle karşılaştırma, raporunuzda özellikle vurgulanan D3 üzerinden yapılmıştır.

1. **D3'teki sinir ağına göre:** Bu eğitim reçetesiyle buluşun ağı öğrenirken D3 ağı öğrenemedi. Kanal hatası yokken faz hatası buluşta 2,8–3,9°, D3 ağında yaklaşık 104° (rastgele düzey); fark her hata düzeyinde istatistiksel olarak anlamlı. Ancak sonradan yaptığımız tek tekrarlı ek bir kontrolde, daha büyük bir D3 tipi ağ farklı bir reçeteyle (ağırlık sönümü olmadan, 200 epok) eğitildiğinde öğrenmeye başladı ve 200 epokta hâlâ iyileşiyordu (kanal hatası yokken 57°). Bu nedenle farkın büyüklüğü eğitim koşullarına bağlıdır ve kesin değildir. Ayrıca D3, kendi makalesinde farklı bir eğitim algoritması kullanmaktadır.
2. **D3'te açıklanan doğrudan hesaplama yöntemine göre (Denklem 10):** Bu eğitimsiz yöntem, her kanal hatası düzeyinde buluştan daha doğrudur (hata yokken 0°'ye karşı 2,8–3,9°; hatalı kanalda fark 0,2–0,6°). Fark her düzeyde ve her tekrarda istatistiksel olarak anlamlıdır. Bu yöntem ayrıca yaklaşık 40 kat daha hızlıdır (örnek başına 0,019 ms'ye karşı 0,75 ms).
3. **Hesaplama süresi:** Buluşun tek örnek için çıkarım süresi standart işlemcide 0,75 ms ölçülmüştür. Raporda geçen 0,08 ms, tüm test kümesinin toplu tahmin süresinin örnek sayısına bölünmesiyle elde edilmiş bir değerdir (bu, ölçümü yapan betikten anlaşılmaktadır; ölçümün kayıtlı çıktısı bulunmamaktadır); tek örnek gecikmesi değildir.

Bu sonuçlar, buluşun ağının aynı eğitim koşullarında D3'teki sinir ağından daha iyi öğrendiğini göstermekle birlikte, D3'te açıklanan doğrudan hesaplama yöntemine göre doğruluk ya da hız bakımından bir üstünlük göstermemektedir. Değerlendirmenin bütünlüğü açısından iki sonucu birlikte paylaşıyoruz. Bu veriler ışığında buluş basamağı değerlendirmesinin yeniden yapılıp yapılmayacağı konusundaki takdiri vekil firmaya ve komisyona bırakıyoruz.

Ek bilgi gerekirse hemen dönüş sağlayabiliriz.

Saygılarımızla,
Doç. Dr. Murtaza Cicioğlu
(buluşçular adına: Seda Savaşçı Şen, Prof. Dr. Ali Çalhan)

**Ek:** Patent_D3_Karsilastirma_Raporu.pdf
