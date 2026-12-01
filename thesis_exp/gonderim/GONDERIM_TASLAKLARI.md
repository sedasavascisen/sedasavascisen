# Gönderim taslakları — IEEE Transactions on Wireless Communications

*Taslak (v32'ye göre güncellendi, 1 Aralık 2026). Göndermeden önce [köşeli parantez] içindekileri doldurun ve ortak
yazarlara onaylatın.*

---

## 1. Kapak mektubu (İngilizce; IEEE Author Portal'a yapıştırılacak: https://ieee.atyponrex.com/journal/twc)

December 1, 2026

Dear Editor,

We are pleased to submit our manuscript entitled **"Latency-Aware Phase
Optimization for Reconfigurable Intelligent Surfaces Serving Mobile
Users"** by Seda Savaşçı Şen, Ali Çalhan and Murtaza Cicioğlu for
consideration as a regular paper in the *IEEE Transactions on Wireless
Communications*.

Phase optimizers for reconfigurable intelligent surfaces (RISs) are usually
compared by the rate they achieve on the channel they are given, although a
pedestrian user changes the channel within tens of milliseconds and an
iterative solver may require seconds. We evaluate each method on the channel
that exists when its computation ends, termed the *effective rate*, using
latencies measured on a processor, in a narrowband multi-user downlink with
the 3GPP TR 38.901 indoor-office channel model and walking users.

The main findings are:

1. At the measured step costs and at deployment, solvers with high
   initial-channel rates (coordinate descent, long-run Adam) are outperformed
   by a single-user heuristic that requires milliseconds.
2. The effective rate has an interior maximum in the number of iterations.
   The optimum is governed by the step time relative to the Doppler frequency;
   a small-delay model shows that it exists for every nonzero step time and,
   with fitted constants, explains its scaling. A rule calibrated at a single
   speed selects the step count within a median of 0.08% of the best in a
   pre-registered test over 60 unseen conditions.
3. A learned update rule that outperforms tuned Adam at equal iteration counts
   is dominated by faster Adam configurations at equal measured latency.

The manuscript also reports robustness checks that a reader is likely to ask
for: standardized user speeds, a second classical optimizer, a larger
surface, a Clarke channel, an operation-count cost model, pilot overhead,
imperfect channel knowledge and discrete phases. Limitations, including the
dependence of the method ranking on the implementation's latency ratio, are
stated explicitly.

We believe the manuscript fits the scope of the Transactions because it
addresses a practical question at the core of RIS-aided system design, namely
which optimizer a base station should run and for how many iterations, with a
general evaluation framework, an analytical model and a reproducible
measurement study. It also gives a methodological recommendation for
learning-based communications: learned and classical methods should be
compared at equal measured latency, against classical baselines tuned at each
budget.

A one-page supplementary material file lists timing details and the sources of
the additional checks. Every number in the manuscript is produced by a script
from stored measurement files. The scripts behind every table and figure and
the stored results are publicly available at
https://github.com/sedasavascisen/ris-latency-mobility; the scripts of the
additional checks are available on request. The use of AI tools is
disclosed in the Acknowledgment, in accordance with IEEE policy.

This manuscript is original, has not been published, and is not under
consideration elsewhere.
All authors have approved the submission.

Thank you for your consideration.

Sincerely,

Seda Savaşçı Şen (corresponding author)
Department of Electrical and Electronics Engineering, Düzce University,
Düzce, Türkiye
sedasavascisen@duzce.edu.tr

---

## 2. Önerilen hakemler (IEEE Author Portal "Suggested Reviewers")

Seçim ölçütü: makalede atıf yaptığımız ve konuya en yakın çalışmaların
yazarları; yazarlarla bilinen ortak çalışması olmayanlar.
**Kurum ve e-postaları göndermeden önce kurum sayfalarından teyit edin;
burada uydurulmuş bir adres yok, bilerek boş bırakıldı.**

| # | Ad | İlgili çalışması (kaynakçamızda) | Neden uygun | Kurum / e-posta |
|---|---|---|---|---|
| 1 | Anastasios Papazafeiropoulos | Channel aging in RIS-aided massive MIMO (IEEE TVT 2023) | RIS'te kanal eskimesi: makalenin temel konusu | **TWC editörü — öneriden çıkarın** |
| 2 | Wei Yu | Learning to reflect and beamform (IEEE JSAC 2021); active sensing for beam tracking with RIS (IEEE TWC 2025) | RIS için öğrenme ve hareketli kullanıcı takibi | [teyit edin] |
| 3 | Chongwen Huang | DRL for RIS-assisted multiuser MISO (IEEE JSAC 2020) | Öğrenmeye dayalı RIS faz tasarımı | **TWC editörü — öneriden çıkarın** |
| 4 | Tiejun Lv | Two-timescale RIS optimization in fast-changing channels (IEEE TWC 2022) | Hızlı değişen kanalda RIS optimizasyonu | [teyit edin] |
| 5 | Marco Di Renzo | RIS with outdated CSI (IEEE TCOM 2022); RIS overview (IEEE JSAC 2020) | RIS'te eskimiş kanal bilgisi | [teyit edin] |

*İsteğe bağlı "karşı olunan hakem" (opposed reviewers): gerekmedikçe boş
bırakın.*

---

## 3. IEEE Author Portal'da istenecek diğer bilgiler (hazırlık listesi)

| Alan | Değer |
|---|---|
| Makale türü | Regular paper |
| Başlık | Latency-Aware Phase Optimization for Reconfigurable Intelligent Surfaces Serving Mobile Users |
| Anahtar kelimeler | Reconfigurable intelligent surface; phase optimization; mobility; channel aging; computation latency (makaledeki Index Terms ile aynı) |
| Yazarlar ve sıra | Seda Savaşçı Şen (sorumlu), Ali Çalhan (Member, IEEE), Murtaza Cicioğlu |
| E-postalar | sedasavascisen@duzce.edu.tr; alicalhan@duzce.edu.tr; murtazacicioglu@uludag.edu.tr |
| ORCID | Seda Savaşçı Şen: 0000-0001-8569-6454 · Ali Çalhan: 0000-0002-5798-3103 · Murtaza Cicioğlu: 0000-0002-5657-7402 |
| Sayfa sayısı | 10 (çift sütun); ek belge 1 sayfa |
| Dosyalar | Ana makale: `Latency-Aware_Phase_Optimization_v32.pdf`. Ek belge: `supplementary.pdf` ("Supplementary Material" olarak). LaTeX kaynağı (`LaTeX_kaynak_v32.zip`) kabulden sonra istenir. IEEE PDF eXpress ilk gönderimde gerekmez. |
| Kod/veri | https://github.com/sedasavascisen/ris-latency-mobility |
| Fon | Yok |
| Çıkar çatışması | Yok |
