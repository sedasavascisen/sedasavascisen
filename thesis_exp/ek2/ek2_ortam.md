# Çizelge EK-2.1: Yeniden üretilebilirlik ortamı (taslak)

Her alan kod ve kayıtlı çıktılarla doldurulmuştur. Kayıtta bulunmayan alanlar **BELİRSİZ** olarak işaretlenmiştir; tahmin yazılmamıştır.

| Alan | Birinci aşama | İkinci aşama |
|---|---|---|
| Dil ve sürüm | MATLAB, sürümü BELİRSİZ (betik "R2020a veya sonrası" istiyor: `RIS_dataset_large_2D.m:44`). Yayımlanan PyTorch betiği de var; sonuçları hangisinin ürettiği BELİRSİZ | Python 3.11. Kayıtlı ölçüm dosyası sürüm yazmıyor; denetimin yürütüldüğü ortam 3.11.18 |
| Temel kütüphaneler | MATLAB Deep Learning Toolbox, sürümü BELİRSİZ | PyTorch 2.15 CPU ("results produced with 2.15 on CPU", `requirements.txt`). NumPy ≥ 2.0; denetim ortamında 2.4.6. SciPy'ye gerek yok. matplotlib yalnızca şekiller için |
| BLAS/LAPACK ve iş parçacığı | BELİRSİZ | Gecikme ölçümünde `torch.set_num_threads(1)` (`scripts/mumiso_mobility_latency.py:51`). PyTorch 2.15 CPU derlemesi MKL ve OpenMP kullanıyor (bu ortamda `torch.__config__.show()`; ölçüm anında kayıt yok) |
| İşlemci | Makalede Intel Core i7-9700K; ölçüm kaydı yok, BELİRSİZ | `Intel(R) Xeon(R) Processor @ 2.10GHz` (`results/mumiso_mobility_latency.json`). Çekirdek sayısı ölçüm dosyasında yok; denetim ortamında 4 |
| GPU | `ExecutionEnvironment = 'gpu'` (`theta_NN_multioutput.m:91`); README "Expected output (N=32, GPU)". Modeli BELİRSİZ | Yok (CPU) |
| İşletim sistemi | BELİRSİZ | Linux; çekirdek sürümü ölçüm anında kayıtlı değil |
| Rastgele tohumlar | Veri `rng(42)` (`RIS_dataset_large_2D.m:54`). Bölme `randperm` (aynı akış). PyTorch eğitimi `torch.manual_seed(42)` (`train_cnn_lstm.py:38`). "5 bağımsız koşu"nun tohumları BELİRSİZ | Senaryo çekilişi `make_mumiso_scenario(seed)` → `np.random.default_rng(seed)` (`ris_mu/channel.py:97`). Ana değerlendirme 11; kalibrasyon ve seçim 12; ön kayıtlı sınama 13. EK-1'de seçim 12, rapor 11. Bootstrap tohumu 0 |
| Gecikme ölçüm yöntemi | MATLAB'da `tic`/`toc`, bütün test kümesi tek `predict` çağrısı / nTest (`theta_NN_multioutput.m:101-103`). PyTorch'ta `perf_counter`, yığın başına süre / yığın boyutu (`train_cnn_lstm.py:271-273`). İkisinde de ısınma yok, tek örnek ölçümü yok | `time.perf_counter`, ısınma koşuları, ortanca; tek iş parçacığı. Yük ortalaması kaydediliyor (`scripts/mumiso_mobility_latency.py:68-76`) |
| Depo ve commit | `github.com/sedasavascisen/RIS-Phase-Discontinuity-Dataset`, `61531b5`. Ana MATLAB eğitim betiği (`theta_NN_multioutput.m`) depoda yok | `github.com/sedasavascisen/ris-latency-mobility`, `2d4a0bb` (1 Aralık 2026). Revizyon kontrolleri `sedasavascisen` deposunda |
| Tek komutla yeniden üretim | `run('RIS_dataset_large_2D.m'); run('theta_NN_multioutput.m')` (README :69-75; ikinci betik depoda yok) | `pip install -r requirements.txt && python3 paper/make_paper_assets.py && python3 paper/make_tab_tracking_corrected.py`. Bu komut çizelgeleri kayıtlı sonuçlardan üretir; ölçümler için her betik ayrı koşturulur (README "Which script produces which result") |

**Not (gecikme):** `results/mumiso_mobility_latency.json` ölçümünde 5 turun son 3'ü 0,5'in üstündeki yük ortalamasında koştu (0,59 / 0,73 / 0,81). Kaynak: `audit/denetim_2026_12/madde10/MADDE10.md`.
