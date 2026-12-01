# TWC gönderim rehberi (1 Aralık 2026)

Portal: **https://ieee.atyponrex.com/journal/twc** (IEEE Author Portal)

Ekran adları sistemin sürümüne göre biraz farklı olabilir; alanların içeriği aşağıda kopyala-yapıştıra hazır.

## Yüklenecek dosyalar (bu klasörde)

| Dosya | Portalda türü |
| --- | --- |
| `Latency-Aware_Phase_Optimization_v32.pdf` | Main Manuscript (ana makale, 10 sayfa) |
| `supplementary.pdf` | Supplementary Material (ek belge, 1 sayfa) |
| `Cover_Letter.pdf` | Cover Letter (sistem dosya isterse; metin kutusu açarsa `Cover_Letter.txt` içeriğini yapıştır) |

`LaTeX_kaynak_v32.zip` **yüklenmeyecek**; kabulden sonra istenir.

---

## Adım 1: Giriş

1. Portal adresini aç ve IEEE hesabınla giriş yap. Hesabın yoksa **Create account**.
2. Profilinde ORCID'inin (0000-0001-8569-6454) bağlı olduğunu kontrol et. Bağlı değilse profil sayfasından bağla.

## Adım 2: Yeni gönderim

1. **Submit a manuscript** / **Start new submission**.
2. Makale türü: **Regular Paper**.
3. "New submission or resubmission?" sorulursa: **New submission**.

## Adım 3: Başlık, özet, anahtar kelimeler

**Title:**
```
Latency-Aware Phase Optimization for Reconfigurable Intelligent Surfaces Serving Mobile Users
```

**Abstract** (197 kelime; makaledekiyle aynı):
```
Phase optimizers for reconfigurable intelligent surfaces (RISs) are usually compared by their rate on the given channel, although a walking user changes the channel within tens of milliseconds. We evaluate each method by its effective rate, the rate on the channel at the end of its computation, with measured latencies, in a narrowband indoor multi-user multiple-input single-output downlink with a 32-element RIS, perfect channel knowledge and a freshly computed precoder. First, coordinate descent and long-run Adam, despite high initial-channel rates, require 0.9–5.9 s and trail, at deployment, a single-user heuristic taking 2.5 ms. Second, the effective rate has an interior maximum in the number of iterations: at 1.5 m/s it lies at four to six Adam steps, and 48 steps lower it by 14%. This optimum is governed by the step time relative to the Doppler frequency, falling from eight steps at 3 km/h to one at 30 km/h; a small-delay model shows that such an optimum exists for every nonzero step time and, with fitted constants, explains its scaling. Third, a learned update rule that outperforms tuned Adam at equal iteration counts is dominated by faster, better Adam configurations at latencies measured on one processor thread.
```

**Keywords** (her biri ayrı kutuya, ya da noktalı virgülle):
```
Reconfigurable intelligent surface; phase optimization; mobility; channel aging; computation latency
```

## Adım 4: Yazarlar (bu sırayla)

| Sıra | Ad | Kurum | E-posta | ORCID | Not |
| --- | --- | --- | --- | --- | --- |
| 1 | Seda Savaşçı Şen | Department of Electrical and Electronics Engineering, Faculty of Engineering, Düzce University, Düzce, Türkiye | sedasavascisen@duzce.edu.tr | 0000-0001-8569-6454 | **Corresponding author** |
| 2 | Ali Çalhan | Department of Computer Engineering, Faculty of Engineering, Düzce University, Düzce, Türkiye | alicalhan@duzce.edu.tr | 0000-0002-5798-3103 | IEEE Member (alan varsa işaretle) |
| 3 | Murtaza Cicioğlu | Department of Computer Engineering, Faculty of Engineering, Bursa Uludağ University, Bursa, Türkiye | murtazacicioglu@uludag.edu.tr | 0000-0002-5657-7402 | |

Ortak yazarlara sistemden onay e-postası gidebilir; hocalarına onaylamalarını hatırlat.

## Adım 5: Dosyaları yükle

1. `Latency-Aware_Phase_Optimization_v32.pdf` → **Main Manuscript**.
2. `supplementary.pdf` → **Supplementary Material**.
3. `Cover_Letter.pdf` → **Cover Letter** (ya da metin kutusuna `Cover_Letter.txt`).

## Adım 6: Ek sorular

| Soru (yaklaşık) | Cevap |
| --- | --- |
| Funding | None |
| Conflict of interest | None |
| Previously published / under review elsewhere? | No |
| Related or similar manuscripts | Our prior paper: S. Savaşçı Şen et al., "Overcoming the Phase Discontinuity Problem in RIS Optimization: A Robust and Scalable Phase-Aware Deep Regression Framework via Hybrid CNN–LSTM Architecture," Advanced Intelligent Systems, 2026, doi:10.1002/aisy.70460. It addresses single-pass phase prediction on static channels; the submitted manuscript evaluates phase optimizers on time-varying channels at their measured latency. It is cited as [13]. |
| Use of AI tools | Yes; disclosed in the Acknowledgment (Claude, Anthropic): drafting and editing the text, porting the simulation framework to Python, developing scripts with the authors, generating figures and tables, checking references. The authors verified all results and references. |
| Data / code availability | https://github.com/sedasavascisen/ris-latency-mobility |
| Suggested reviewers | İsteğe bağlıysa boş bırak. Doldurursan: Papazafeiropoulos ve C. Huang'ı **ekleme** (TWC editörü); diğerlerinin kurum ve e-postasını teyit et. |
| Opposed reviewers | Boş |

## Adım 7: Önizleme ve gönder

1. Sistemin oluşturduğu PDF önizlemesini aç:
   - 10 sayfa;
   - şekiller ve tablolar görünüyor;
   - Türkçe karakterler (ş, ğ, ı, ç, ü) bozuk değil;
   - yazar satırında "Ali Çalhan, Member, IEEE" var.
2. **Submit**.
3. Sonunda açılırsa **IEEE Copyright Form**'u elektronik olarak imzala.
4. Onay e-postasını ve **makale numarasını** sakla; numarayı bana da yaz.

## Gönderimden sonra

- Hocana `CEVAP_MAILI_26KASIM.md` e-postasını, ekinde v32 PDF'i ve ek belgeyle gönder (henüz göndermediysen).
- Hakem raporları gelince birlikte cevap planı hazırlarız.
