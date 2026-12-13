# Faz 7A — Yazılım entegrasyonu, yeniden üretilebilirlik ve gösterim

**Tarih:** 3 Aralık 2026 · **Kapsam:** Yalnız Faz 7A. Bilimsel geliştirme/parametre seçimi kapalı; Faz 7B başlamadı.

## 1. Sonuç ve koruma

Mevcut LowLightEnhancement_Submission uygulaması dört Türkçe bölüme genişletildi. Onaylı klasik/renk/uyarlamalı yöntemler taşınarak entegre edildi; matematik veya seçilmiş politika değiştirilmedi. Yeni güvenli komutlar, bağımlılık kilidi, lisans bildirimleri, sayısal eşdeğerlik testleri ve gerçek tarayıcı kanıtları hazırdır.

Araştırma çalışma alanına dosya yazılmadı. Başlangıç ve bitişte **1.475 onaylı araştırma dosyası** SHA-256 ile doğrulandı. Modern baseline verifier **56/56** özgün dosya için hash, boyut ve korunan envanter eşitliği bildirdi. Faz2/3/3B/3C/4/5/6 kaynak ve sonuçları değişmedi. Kaynak inceleme indeksi reports/phase7a-r01/reviewed_sources.json içindedir. Ayrı bir Faz1 audit rapor dosyası bulunamadı; Faz1 bulguları sonraki onaylı raporlar, özgün profesör yol haritası ve en son Faz6 ROADMAP_COMPLIANCE.md üzerinden izlendi. Dosya bulunmaması yeni bir Faz1 raporu varmış gibi sunulmadı.

Değişikliklerden önce preservation/phase7a-start-20261203 altında **14.930 dosyanın** tümü manifestlendi ve 257.761.822 baytlık original_submission.zip oluşturuldu. Arşivdeki her dosyanın açılan içeriği özgün manifest hash'iyle tekrar karşılaştırıldı: **14.930/14.930 eşleşti**. Çalışma klasöründe **14.926 özgün dosya değişmedi**, kayıp yoktur. Değişen dört özgün dosya yalnız app.py, README.md, requirements.txt ve RUN_DEMO.cmd'dir. methods.py, evaluation.py, main.py, üç örnek, tüm14tarihsel sonuç ve eski yerel ortam aynen korundu. Önceki README ayrıca docs/LEGACY_README.md olarak byte eşdeğer arşivlendi.

**Yakalanan mühürleme hatası:** İlk snapshot_seal.json yanlışlıkla kendi oluşturulmadan önceki boş dosya hash'ini de listelemişti. Son verify testi bunu başarısız saydı; hata gizlenmedi. İlk mühür veya yedek değiştirilmedi. configs/preservation_seal_v2.json, ilk mühür dahil dört snapshot dosyasının gerçek hashlerini bağımsız olarak kaydeder. İkinci denetim geçti. İlk başarısız verify/command kayıtları ve r02 başarılı kayıtları birlikte korunur. Bu olay kaynak/veri değişmesi değildir.

## 2. Entegrasyon ve dosya düzeni

| Yol | Amaç |
|---|---|
| app.py + lowlight/style.py | Mevcut tasarımın dört sekmeli devamı |
| methods.py / evaluation.py / main.py | Korunan özgün kaynaklar; eski runner otomatik çalıştırılmaz |
| lowlight/algorithms.py | Tek yöntem kaydı, kabiliyet/girdi denetimi ve onaylı işlevlere adaptör |
| lowlight/colors.py | Faz4 process gövdesi; yalnız modül bağlamı taşındı |
| lowlight/adaptive.py + policy.json | Aynı Faz5 gövdeleri; import ve politika yolu taşındı |
| lowlight/metrics/ | Aynı CPU NIQE/BRISQUE, modeller ve bilimsel ölçüm gövdesi; canlı durum servisi |
| lowlight/datasets.py / reproduction.py | Allowlist/hash ön kontrolü ve 13 sabit nicel grubun yürütülmesi |
| lowlight/output_store.py / integrity.py | Exclusive çıktılar ve hash denetimi |
| lowlight/image_io.py / results.py | Sınırlı güvenli görüntü girişi, PNG, histogram ve salt okunur sonuçlar |
| configs/ | Dondurulmuş aday/deney/veri/model/golden/provenance/koruma/teslim hashleri |
| scientific/ | 26 CSV +15 PNG +5katalog/kaynak/bildirim: toplam46 onaylı dosya |
| tests/ | 17işlev testi +5Streamlit AppTest: toplam22 |
| docs/ | Mimari, protokol, veri/lisans, gösterim ve önceki README |
| reports/phase7a-r01/ | Ortam, komutlar, metrik doğrulama, tarayıcı, koruma ve taşınabilirlik kanıtları |
| preservation/ | Özel tam başlangıç yedeği; dağıtıma dahil değil |
| outputs/ | Yeni sürümlü reproduction/blocked/test/portability çıktıları; dağıtıma dahil değil |
| delivery/phase7a-software-r01.zip | İzin listesine göre oluşturulan yerel yazılım teslim paketi |

**FILE_INVENTORY.json** yerel birinci taraf kaynak/kanıt dosyalarının her yolunu, baytını, SHA-256 değerini, yeni/değişen/korunan durumunu ve amacını listeler. Ortam/cache/bytecode dosyaları ürün kaynağı sayılmaz; özgün14.930dosya için tam liste snapshot manifestindedir. Döngüsel self-hash oluşmaması için envanter/mühür/dağıtım metadata hiyerarşisi açıkça belirtilmiştir. **DISTRIBUTION_MANIFEST.json** teslim ZIP'inin dosya izin listesidir. **PHASE7A_SEAL.json** son metadata ve ZIP hashlerini ayrıca bağlar.

Yeni algoritma geliştirilmedi. HE, doğrudan Gamma, CLAHE, Log, parlaklık SSR/MSR, LIME esinli, ters DCP, eski hibrit ve seçilmiş harmanlanmış hibrit; ayrıca original/reciprocalGamma/özgünRGBSSR kontrolleri olmak üzere13canlı seçenek vardır. HE/Gamma/CLAHE RGB/LabL*/HSVV/YCrCbY destekler. Hibritler Lab, diğerleri onaylı RGB/parlaklık hattını kullanır. Bilateral yalnız doğrulanmış hibrit varyantında d5/σcolor15/σspace3'tür.

Etkin doğrudan exponent p kullanılır; reciprocal gamma argümanı=1/p. Eski otomatik sınır [.4,1], seçilmiş sınır [.25,1], hedef .5 aynen korunur. Elle p=.4/.5/.7, clip2/3/4 ve tile8/16 kontrolleri gösterim içindir. Politika arama, aday tekrar seçimi veya optimizasyon yapılmadı.

## 3. Piksel ve metrik doğrulaması

Araştırma ortamında özgün onaylı kaynaklar ile bağımsız üretilen5prosedürel girdi ×77işlem = **385 golden case**, yeni Python3.12 ortamında tam çıktı hash'i/otomatik parametre eşitliği ve girdi değişmezliği testinden geçti. Girdiler gradient, deterministik karanlık/gürültülü, aşırı karanlık, sabit ve normal rampadır; yeni bilimsel veri seti değildir. Kapsam18legacy+41renk+14lockedablation+4frozenpolicy işlemdir. Ayrıntı configs/pixel_goldens.json içinde.

Asıl yeniden üretimde **3.537/3.537** kayıt geçti; **0 uyuşmazlık**. Tarihsel hash'i olan **3.357** çıktı pikselleri tam eşleşti. Kalan180nativeLOL kaydında tarihsel çıktı hash'i bulunmadığından bu satırlar için tarihsel piksel hash doğrulaması iddia edilmez; kaynak/golden eşdeğerliği ayrıca sağlandı. Sonlu beklenen skalerlerde mutlak tolerans1e-10, otomatik parametrelerde tam eşitlik kullanıldı.

| Güvenilir fixture | Yeni değer | Önceden tanımlı beklenen | Mutlak tolerans | Sonuç |
|---|---:|---:|---:|---|
| NIQE baboon / MATLAB R2021a |5.729632365657724|5.72957338|.001|Geçti|
| BRISQUE rock_1 / OpenCV4.11 |31.867429733276367|31.86638832092285|.002|Geçti|
| BRISQUE RubberWhale1 / OpenCV4.11 |9.75438117980957|9.754480361938477|.002|Geçti|

Toleranslar ayarlanmadı; yeni metrik algoritması geliştirilmedi. NIQE BGRuint8→MATLABlimited-rangeY→round, iki boyut≥192; BRISQUE OpenCV gri ön işleme, iki boyut≥32. Küçük/sabit/invalid/non-finite metrikler açıklamalı None olarak kalır; sıfır uydurulmaz. NR/FR ayrı alanlardır. PSNR/SSIM için referans ve kullanıcı piksel hizalama beyanı gerekir; eşit boyut yeterli değildir. Eş piksellerde PSNR+∞ metinle açıklanır. Tam metrik sözleşmesi docs/REPRODUCIBILITY.md içindedir.

Model hashleri configs/model_assets.json içinde tam olarak bulunur:

- NIQE: 2a7c182a68c9e7f1b2e2e5ec723279d6f65d912b6fcaf37eb2bf03d7367c4296
- BRISQUE model: 4c44c7eec9e5139830c0bb0e4a044c9cd351ba5bbc9e3798beca3243e2782ff4
- BRISQUE range: a18427f4f7ad087524bd0d63389649a3899b51ca6d44a4d5f8d8171f1f914a9c

## 4. Gerçek tek komut kapsamı

Çalıştırılan tam komut:

```powershell
.\.venv-phase7a\Scripts\python.exe -B run.py reproduce --data-root ../LowLightEnhancement --suite approved --run-id phase7a-approved-r01
```

Bu çıktı kimliği artık doludur; tekrar çalıştırırken yeni kimlik seçilmelidir. Tam kayıt outputs/reproduction/phase7a-approved-r01 altındadır: run, preflight, metric_validation, measurements, differences, summary, completed JSON'ları. Tam özet/fixture kanıtları reports/ içine dağıtılabilir kopya olarak da alınmıştır.

| Grup | Kayıt |
|---|---:|
| Native LOL / MEF |180 /204|
| Faz4 gerçek LOL / MEF / SMALL |195 /221 /65|
| Faz4 sentetik development / validation |1230 /48|
| Faz5 frozen candidate development |120|
| Faz5 development / validation |420 /336|
| Faz5 gerçek LOL / MEF / SMALL |210 /238 /70|
| Toplam13grup |3537|

163dış girdi (3trusted fixture dahil) ve3model hash ön kontrolünden geçti. Son run.py bütünlük koruması eklendikten sonra ek native-lol180kayıtlı CLI koşusu da yeni phase7a-cli-final-r01 dizininde0uyuşmazlıkla tamamlandı. Bu ek koşu3.537'nin yerine geçen yeni bilimsel deney değildir.

Kapsam **bütün tarihsel araştırmanın yeniden çalıştırılması değildir**. Üç demo üzerindeki eski keşif,90satırlık eski adil olmayan ablasyon ve olumsuz geometri araştırması korunur fakat yeniden yürütülmez. Faz6 türetilmiş grafik/sahne aralıkları ve ek adil hız ölçümleri hash kontrollü mevcut kanıttan sunulur. Detaylı kapsam tablosu docs/REPRODUCIBILITY.md içindedir. Süreler yeni tek çağrı gözlemleridir; bilimsel hız tablolarını değiştirmez.

## 5. Testler ve gerçek tarayıcı

| Kontrol | Kanıt / sonuç |
|---|---|
| Son otomatik smoke |smoke-final.log:22test,0hata,0skip|
| Ayrı teslim kopyası smoke |portable-smoke.log:22test,0hata,0skip|
| Ayrı kopya verify |Geçti; özel yedek/oldvenv/önceki reproduction dizini yok|
| Özgün baseline |baseline56.log:56/56PASS|
| Araştırma ve bilimsel kopyalar |verify-r02.log:1475korunan,46bilimsel dosya;0değişim|
| Tam yeniden üretim |3537/3537; differences.json boş|
| Eksik veri gerçek CLI |missing_dataset-r02.log; exit2; preflight+blocked; ölçüm yok|
| Aynı çıktı kimliği gerçek CLI |collision-r02.log; exit2; önceki7çıktı dosyası hashleri aynı|
| Başlangıç arşivi |14930içerikhash'i doğru; kayıp veya yetkisiz değişim yok|
| Temiz bağımlılık ortamı |pip check:No broken requirements found|

Testler tüm13yöntemi,385golden'i, renk/parametre değerlerini, upload tür/boyut/alpha/16bit/gri davranışlarını, kayıpsız PNG'yi, histogram toplamını, otomatik p/clip/alpha'yı, bilateral parametre eşitliğini, referans guard'ını, analitik PSNR'yi, tanımsız/non-finite NR'ı, eksik modelleri/veriyi, test-yolu korumasını, exclusive allocation'ı, değişmeyen kaynakları ve arayüz karşılaştırma/ablasyon/hız sayfalarını kapsar. AppTest'in beklenen bare-mode ScriptRunContext uyarıları loglarda saklandı.

Gerçek in-app tarayıcıda dörtsekme açıldı; dark_interior.jpg500×889yükleme ve işleme, elle gamma denemesi, dört yöntemli referanssız panel, kayıtlı sonuçlar, histogram ve otomatik parametreler gözlendi. Son kod için sunucu yeniden başlatıldı; Türkçe yöntem adı ve Parametre Analizi bilateral kontrolü tekrar gözlendi. Konsolda kontrol anında hata yoktu. reports/phase7a-r01/screenshots altında9gerçek JPEG yakalama vardır; eski/son durumlar numaralıdır. Streamlit iç kaydırma alanı nedeniyle fullPage her alt tabloyu aynı kareye sığdırmaz; sayısal tablo alanları ayrıca AppTest'te doğrulandı.

İndirme otomasyonu ilk denemede gecikti/oturumu kesintiye uğrattı; button downloadMedia doğrudan URL göstermedi. Olay tabanlı ikinci indirme tamamlandı. **Gerçek indirilen iyilestirilmis(1).png**,500×889,471837bayt, SHA256 **20b86a805679e15494d59d5ae729d6faf73894aa8bdef7b92685d0480ef4a6e4**; aynı girdide seçilmiş hibrit pikselleriyle birebir eşleşti (download_verification.json). Kullanıcının Downloads dosyaları değiştirilmedi.

## 6. Ortam, dağıtım ve sınırlar

Temiz `.venv-phase7a` Python**3.12.10**; NumPy2.2.6, SciPy1.17.1, scikit-image0.25.2, opencv-contrib-python-headless4.11.0.86, Streamlit1.66.1, pandas3.1.0, Altair6.3.0, Pillow13.0.0. requirements.lock41paketi sabitler. Başka ortamdan site-packages/sys.path importu yoktur. Araştırma Python3.11.18ile yeni3.12ortamının sayısal/piksel eşdeğerliği gerçek testlerle doğrulandı. Taşınabilirlik testi aynı temiz ortamla ayrı kaynak ağacında yapıldı; ikinci bir offline kurulum veya başka işletim sistemi testi yapıldığı iddia edilmez.

BasicSR/OpenCV lisansları ve orijinalLIVEbildirimi licenses/ içinde. SMALLCCBY4.0, MEFakademik bildirim ve görsel değişiklik atıfları scientific/ içinde. Dağıtım üç mevcutCC0örneği, izinli türetilmiş bilimsel görselleri, tabloları ve modelleri içerir. LOLfotoğrafları, belirsizfixturefotoğrafları, `.venv*`,cache,bytecode, özel tam yedek ve çalışma çıktıları teslimZIP'ine alınmaz. Kaynak/config dosyaları makineye bağlı mutlak veri yolu kullanmaz; yerel kanıt raporları gerçek yürütme ortamını kaydeder. Projeye yeni lisans atanmadı; yayın yapılmadı.

Bilimsel sınırlılıklar korunur: LIME esinli yöntem tam LIME, SSR/MSR tam MSRCR değildir; tersDCPsezgiseldir. Seçilmiş hibritin evrensel üstünlüğü yoktur; NRmetrikler çatışabilir, bilateral detay kaybettirebilir. SMALLnativeFRsertifikalı değildir. LOLeval15incelenmiş betimleyici benchmarktır. Sentetikdevelopment5sahne/30koşul, önceden incelenmişvalidation4sahne/24koşul; koşullar bağımsız sahne sayılmaz. Ayrılmış test görüntüsü açılmadı; yeni veri, kayıt, optimizasyon, aday seçimi veya derin enhancement yapılmadı.

Görünür temel uygulama akışı Türkçedir. Bazı Streamlit erişilebilirlik etiketleri ve onaylı bilimsel şekillerin teknik terimleri özgün İngilizceyi korur; tam Türkçe ekran okuyucu yerelleştirmesi doğrulanmadı. Tüm yöntem/renk kombinasyonlarının tarayıcıda elle tek tek denenmesi iddia edilmez; otomatik kapsam yukarıdadır. Bu açık sınırlar gizlenmemiştir.

## 7. Kesin başlatma ve teslim

Submissionklasöründe:

```powershell
.\.venv-phase7a\Scripts\python.exe -B run.py app
.\.venv-phase7a\Scripts\python.exe -B run.py smoke
.\.venv-phase7a\Scripts\python.exe -B run.py verify --research-root ../LowLightEnhancement
```

Standart adres http://127.0.0.1:8501. Bu fazda tarayıcı doğrulaması için8507portunda sunucu çalıştırıldı; terminalCtrl+Cile durdurulur. `RUN_DEMO.cmd` standart8501başlatır. Yeni makine kurulumunun tam komutları README.md içinde; temiz ortamı requirements.lock'tan oluşturun, sanal ortamı kopyalamayın. Dış bilimsel veri olmadan canlı demo/smoke/yerel verify çalışır; tam reproduction veri eksikliğini açıkça bildirir.

Yeni/değişen her dosyanın amacı FILE_INVENTORY.json'da; paket kapsamı DISTRIBUTION_MANIFEST.json'da; son hashler PHASE7A_SEAL.json ve delivery ZIP SHA dosyasında kayıtlıdır. Faz7B kapsamındaki akademik PDF/PowerPoint hazırlanmadı. Sonraki adım yalnız kullanıcının Faz7Aincelemesi ve açık onayıdır.
