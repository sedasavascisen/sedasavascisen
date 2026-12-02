**Kime:** skalender@bursauludagtto.com
**Bilgi (cc):** tugba.gulmez@destekpatent.com; lokmanatik@duzce.edu.tr; grpdst-ULUDAGTTO@destekpatent.com; murtazacicioglu@uludag.edu.tr; alicalhan@duzce.edu.tr; sedasavascisen@duzce.edu.tr
**Konu:** RE: Dünya Çapında Patent Araştırması Talebi – 183668 (buluş basamağı: aynı koşulda karşılaştırma)

Sevcan Hanım merhaba,

Raporun "Uyarılar" kısmında istenen, D3'e (Fondo-Ferreiro ve ark., IEEE Access 2025) göre aynı test koşullarında doğruluk ve hesaplama süresi karşılaştırmasını yaptık. Deney planını ve karar ölçütünü sonuçlardan önce kayıt altına aldık; ayrıntılı teknik rapor ektedir. Kısaca:

**Koşullar:** Buluşun kendi kanal modeli (32 elemanlı RIS, 40 000 senaryo), dört farklı kanal kestirim hatası düzeyi (D3’tekine benzer biçimde kanala eklenen gürültü), her yöntem için aynı veri, aynı eğitim ve 3 tekrar; hesaplama süresi aynı işlemcide, tek iş parçacığıyla ölçüldü.

1. **D3'teki sinir ağına göre:** Aynı veri ve aynı eğitimle buluş her hata düzeyinde belirgin biçimde daha doğru. Örneğin kanal hatası yokken faz hatası buluşta 2,8–3,9°; D3 ağında yaklaşık 104° (D3 ağı bu eğitimle öğrenemedi). Fark istatistiksel olarak anlamlı. Ancak D3 ağı daha uzun eğitildiğinde iyileşmeye devam ediyor (200 epokta 57°, henüz yakınsamamış). Bu nedenle farkın büyüklüğü eğitim koşullarına bağlıdır.
2. **D3'te açıklanan doğrudan hesaplama yöntemine göre (Denklem 10):** Bu eğitimsiz yöntem, her kanal hatası düzeyinde buluştan biraz daha doğru (fark 0,2–0,6°; hata yokken 0° ile 2,8–3,9°) ve yaklaşık 40 kat daha hızlıdır (örnek başına 0,019 ms ile 0,75 ms).
3. **Hesaplama süresi:** Buluşun tek örnek için çıkarım süresi standart işlemcide 0,75 ms ölçülmüştür. Raporda geçen 0,08 ms, grafik işlemcide toplu hesaplamadan elde edilmiş bir değerdir.

Bu sonuçlar, buluşun D3'teki sinir ağına göre aynı koşullarda daha doğru olduğunu göstermekle birlikte, D3'te açıklanan doğrudan hesaplama yöntemine göre doğruluk ya da hız bakımından bir üstünlük göstermemektedir. Değerlendirmenin bütünlüğü açısından iki sonucu birlikte paylaşıyoruz. Bu veriler ışığında buluş basamağı değerlendirmesinin yeniden yapılıp yapılmayacağı konusundaki takdiri vekil firmaya ve komisyona bırakıyoruz.

Ek bilgi gerekirse hemen dönüş sağlayabiliriz.

Saygılarımızla,
Doç. Dr. Murtaza Cicioğlu
(buluşçular adına: Seda Savaşçı Şen, Prof. Dr. Ali Çalhan)

**Ek:** Patent_D3_Karsilastirma_Raporu.pdf
