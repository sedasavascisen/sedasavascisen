% =====================================================================
%  matlab_dogrulama.m  --  Tez, birinci asama: tezdeki sayilarin MATLAB'da dogrulanmasi
%
%  Kullanim (RIS_dataset_large_2D.m ile ayni klasorde):
%    1) RIS_dataset_large_2D.mat yoksa once RIS_dataset_large_2D.m'yi calistir (rng(42), ~15 dk).
%    2) Bu betigi calistir. Egitilmis model ve test sonuclari (cnn_lstm_trained_model.mat,
%       cnn_lstm_test_results.mat) ayni klasordeyse onlar da kontrol edilir.
%  Ciktilar: dogrulama_sonuclari.txt (ekran ciktisinin kopyasi) ve dogrulama_sonuclari.mat
%  Hicbir mevcut dosyayi degistirmez.
%
%  Python denetimindeki karsiliklar (NumPy aktarimi, ayni dagilim, farkli orneklem):
%    |F| ort 0.096, RIS'siz SNR ortanca 4.8 dB, etiketle 16.9 dB, optimumla 18.8 dB,
%    kazanc (ortanca farki) 12.1 / 14.0 dB, KS normal p=0, KS duzgun p~0.85,
%    CD (K=5) ortak fazsiz 1.1 deg, guc etikete gore +2.1 dB, tek ornek CPU ~0.6-0.8 ms.
% =====================================================================
clear; clc;
diary('dogrulama_sonuclari.txt'); diary on;
S = load('RIS_dataset_large_2D.mat');
F = S.F; G = S.G; hd = S.h_d(:); TH = S.THETA;
Pt = S.Pt; nv = S.noise_var; [Ns, N] = size(F);
fprintf('Veri: %d senaryo, N = %d\n\n', Ns, N);
p = @(x, q) prctile(x(:), q);

%% 1) Genlik istatistikleri (Cizelge 4.3 ust bolum)
aF = abs(F); aG = abs(G);
fprintf('|F| ortalama / std / min / max : %.4f / %.4f / %.2e / %.4f\n', mean(aF(:)), std(aF(:)), min(aF(:)), max(aF(:)));
fprintf('|G| ortalama / std / min / max : %.4f / %.4f / %.2e / %.4f\n', mean(aG(:)), std(aG(:)), min(aG(:)), max(aG(:)));
fprintf('faz(F) ort / std : %.4f / %.4f rad;  faz(G) ort / std : %.4f / %.4f rad\n\n', ...
    mean(angle(F(:))), std(angle(F(:))), mean(angle(G(:))), std(angle(G(:))));

%% 2) SNR ve RIS kazanci
snr0   = 10*log10(Pt*abs(hd).^2/nv);
heff   = @(T) hd + sum(G .* exp(1j*T) .* F, 2);
snrLab = 10*log10(Pt*abs(heff(TH)).^2/nv);
THopt  = wrapToPi(angle(hd) - angle(G.*F));        % dogrudan baglantiya hizali gercek optimum
snrOpt = 10*log10(Pt*abs(heff(THopt)).^2/nv);
fprintf('RIS''siz SNR  ortanca %.2f dB (%%5-%%95: %.2f .. %.2f), ortalama %.2f\n', median(snr0), p(snr0,5), p(snr0,95), mean(snr0));
fprintf('Etiketle SNR ortanca %.2f dB (%%5-%%95: %.2f .. %.2f), ortalama %.2f\n', median(snrLab), p(snrLab,5), p(snrLab,95), mean(snrLab));
fprintf('Optimumla SNR ortanca %.2f dB (%%5-%%95: %.2f .. %.2f), ortalama %.2f\n', median(snrOpt), p(snrOpt,5), p(snrOpt,95), mean(snrOpt));
fprintf('Kazanc, ortancalar farki (etiket / optimum): %.2f / %.2f dB\n', median(snrLab)-median(snr0), median(snrOpt)-median(snr0));
fprintf('Kazanc, ornek basina ortanca (etiket / optimum): %.2f / %.2f dB\n', median(snrLab-snr0), median(snrOpt-snr0));
fprintf('Kazanc, ornek basina ortalama (etiket / optimum): %.2f / %.2f dB\n', mean(snrLab-snr0), mean(snrOpt-snr0));
fprintf('Optimum - etiket alinan guc: ortalama %.2f dB, ortanca %.2f dB\n\n', mean(snrOpt-snrLab), median(snrOpt-snrLab));

%% 3) Etiket istatistikleri ve KS testi
t = TH(:); tn = (t + pi)/(2*pi);
fprintf('Etiket ort / std / carpiklik / basiklik: %.4f / %.4f / %.4f / %.4f  (pi/sqrt(3) = %.4f)\n', ...
    mean(t), std(t), skewness(t), kurtosis(t), pi/sqrt(3));
[~, p1, k1] = kstest(tn);                                            % koddaki cagri: standart normale karsi
[~, p2, k2] = kstest(tn, 'CDF', makedist('Uniform', 0, 1));
[~, p3, k3] = kstest(t,  'CDF', makedist('Uniform', -pi, pi));
fprintf('KS (koddaki cagri, standart normal) : p = %.4g, D = %.4f, n = %d\n', p1, k1, numel(tn));
fprintf('KS (Uniform(0,1), normalize)        : p = %.4g, D = %.4f\n', p2, k2);
fprintf('KS (Uniform(-pi,pi))                : p = %.4g, D = %.4f\n\n', p3, k3);

%% 4) Komsu eleman iliskisi
rng(0); idx = randsample(Ns, 500);
r500 = corr(real(F(idx,1)), real(F(idx,2)));
rAll = corr(real(F(:,1)), real(F(:,2)));
fprintf('corr(Re F1, Re F2): tum veri %.4f, 500 ornek (rng 0) %.4f\n\n', rAll, r500);

%% 5) Klasik yontemler (ris_CD.m ile ayni guncelleme), test kumesinin ilk 500 senaryosu
te = S.idx_te(1:500); Fs = F(te,:); Gs = G(te,:); hs = hd(te); Ls = TH(te,:);
for K = [5 20 50]
    Th = ones(500, N);
    for it = 1:K
        for n = 1:N
            Hm = hs + sum(Gs.*Th.*Fs, 2) - Gs(:,n).*Th(:,n).*Fs(:,n);
            Th(:,n) = exp(1j*wrapToPi(angle(Hm) - angle(Gs(:,n).*Fs(:,n))));
        end
    end
    e1 = wrapToPi(angle(Th) - Ls);
    e2 = wrapToPi(angle(Th) - angle(hs) - Ls);
    e3 = wrapToPi(e1 - angle(mean(exp(1j*e1), 2)));
    pw = 10*log10(abs(hs + sum(Gs.*Th.*Fs,2)).^2 ./ abs(hs + sum(Gs.*exp(1j*Ls).*Fs,2)).^2);
    fprintf('CD K=%2d: RMSE kaymasiz %.2f, -angle(hd) %.2f, en iyi ortak kayma %.2f deg; guc etikete gore %+.2f dB\n', ...
        K, rad2deg(sqrt(mean(e1(:).^2))), rad2deg(sqrt(mean(e2(:).^2))), rad2deg(sqrt(mean(e3(:).^2))), mean(pw));
end
fprintf('\n');

%% 6) Egitilmis model (varsa): dogruluk ve CPU tek ornek gecikmesi
if isfile('cnn_lstm_trained_model.mat')
    M = load('cnn_lstm_trained_model.mat'); net = M.net;
    fprintf('Model katmanlari:\n'); disp(net.Layers);
    try
        nP = 0; L = net.Layers;
        for i = 1:numel(L)
            pr = properties(L(i));
            for k = 1:numel(pr)
                v = L(i).(pr{k});
                if isnumeric(v) && any(strcmp(pr{k}, {'Weights','Bias','InputWeights','RecurrentWeights','Offset','Scale'}))
                    nP = nP + numel(v);
                end
            end
        end
        fprintf('Ogrenilebilir parametre sayisi: %d\n', nP);
    catch
        fprintf('Parametre sayisi hesaplanamadi.\n');
    end
    teI = M.testIdx; X = cell(numel(teI),1);
    for s = 1:numel(teI)
        k = teI(s); X{s} = [real(F(k,:)); imag(F(k,:)); real(G(k,:)); imag(G(k,:))];
    end
    Yp = predict(net, X, 'ExecutionEnvironment', 'cpu');
    thp = zeros(numel(teI), N);
    for s = 1:numel(teI), thp(s,:) = atan2(Yp{s}(1,:), Yp{s}(2,:)); end
    er = wrapToPi(thp - TH(teI,:));
    fprintf('Model test RMSE %.3f deg, SR@5 %.2f %%  (n = %d)\n', rad2deg(sqrt(mean(er(:).^2))), 100*mean(abs(er(:)) < deg2rad(5)), numel(teI));
    for w = 1:20, predict(net, X(w), 'ExecutionEnvironment', 'cpu'); end   % isinma
    tt = zeros(1000,1);
    for s = 1:1000
        t0 = tic; predict(net, X(s), 'ExecutionEnvironment', 'cpu'); tt(s) = toc(t0);
    end
    t1 = tic; predict(net, X, 'ExecutionEnvironment', 'cpu', 'MiniBatchSize', numel(X)); tb = toc(t1)/numel(X);
    fprintf('CPU tek ornek gecikmesi: ortanca %.3f ms (1000 cagri); toplu: %.4f ms/ornek\n', 1e3*median(tt), 1e3*tb);
    fprintf('Not: olcum sirasinda baska is calismamali; islemci modelini de yazin.\n');
else
    fprintf('cnn_lstm_trained_model.mat bulunamadi: model kontrolu atlandi.\n');
end
if isfile('cnn_lstm_test_results.mat')
    R = load('cnn_lstm_test_results.mat'); fprintf('\ncnn_lstm_test_results.mat icerigi:\n'); disp(R);
end

save('dogrulama_sonuclari.mat', 'snr0', 'snrLab', 'snrOpt', 'p1', 'p2', 'p3', 'rAll', 'r500');
diary off;
fprintf('Bitti: dogrulama_sonuclari.txt ve dogrulama_sonuclari.mat yazildi.\n');
