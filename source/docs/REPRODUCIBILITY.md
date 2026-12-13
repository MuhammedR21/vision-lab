# Dondurulmuş yeniden üretim protokolü

`run.py reproduce --data-root <araştırma kökü> --suite approved --run-id <yeni-kimlik>` tek komuttur. Kurulum ayrı bir ön koşuldur; çalıştırıcı bağımlılık kurmaz/veri indirmez. Yalnız allowlist girdileri hash kontrolünden sonra açılır; dizin ağacında test görüntüsü aramaz. Konfigürasyonun kendi SHA-256 dosyası, modellerin SHA-256 değerleri ve 163 gerekli dış girdinin hashleri kontrol edilir. Portatif göreli yollar kullanılır.

| Sabit grup | Kayıt |
|---|---:|
| native-lol |180|
| native-mef |204|
| phase4-real-lol-inspected |195|
| phase4-real-mef |221|
| phase4-real-small |65|
| phase4-synthetic-development |1230|
| phase4-synthetic-validation |48|
| phase5-candidate-development |120|
| phase5-development |420|
| phase5-real-lol-inspected |210|
| phase5-real-mef |238|
| phase5-real-small |70|
| phase5-validation |336|
| Toplam |3537|

Bu kapsam başlıca nicel deneylerin anlaşılmış yeniden üretim paketidir. Eski üç örnek üzerindeki keşif deneyleri, eski 90 ölçümlük adil olmayan ablasyon ve geometri araştırması tekrar çalıştırılmaz; eski kaynak ve sonuçları aynen korunur. Faz6 derleme grafikleri/sahne bootstrap aralıkları ve ek hız benchmarkı da yeni bilimsel sonuç gibi yeniden hesaplanmaz; onaylı artefaktlardan hash kontrollü görüntülenir. Candidate-development mevcut dört dondurulmuş politikayı yeniden hesaplar; seçilmiş adayı tekrar seçmez.

Tüm 3.537 ölçüm gerçekten çalıştırıldı. Beklenen sonlu skalerlerde mutlak tolerans 1e-10, otomatik parametrelerde tam eşitlik; 3.357 tarihsel ham çıktı piksel hashinde tam eşitlik. 180 özgün LOL kaydı tarihsel çıktı hash'i içermediğinden bu satırlar için tarihsel piksel hash eşleşmesi iddia edilmez. Araştırma Python3.11.18 altında bağımsız üretilen 5 prosedürel girdi ×77 işlem=385 golden case, temiz Python3.12.10 ortamında bit düzeyinde eşleşir.

CPU OpenCV thread=1, OpenCL kapalıdır. Yeni tek çağrı süreleri sadece bu yeniden üretim çağrısına aittir. Adil yöntem hız kıyaslaması için yalnız Faz6 T21/F11'in onaylı ek enhancement-only ölçümlerini kullanın; tanılama/pipeline/native ve max320 sürelerini karıştırmayın.

NIQE: BasicSR CPU/MATLAB Y sözleşmesi; [0,255] uint8 BGR → limited-range BT.601 Y → round; 96×96 bloklar ve yarım ölçek nedeniyle iki boyut en az192; block crop ayrı belge/kodda korunur. BRISQUE: OpenCV quality, BGR→gri, [0,255], iki boyut en az32. Model hash/kökenleri configs/model_assets.json içinde. Trusted fixture toleransları NIQE .001, BRISQUE .002; ayarlanmadı. Fotoğraf fixture'ları lisans belirsizliği nedeniyle dağıtılmıyor; dış araştırma kökünde aynı hashler gerekir.

PSNR: RGB/BGR kanallarında MSE, data_range255; SSIM: kanal ortalaması, gaussian_weights=True, sigma1.5, use_sample_covariance=False, data_range255. Bilimsel işlem exact evaluation.py ile aynıdır. Entropi kodlanmış Y Shannon bit, ortalama/kontrast Y mean/population std; chroma değişimi referans kalite skoru değildir. Bilimsel non-finite davranışları korunur. Canlı serviste eksik/uygunsuz referansın PSNR/SSIM değeri None; eş piksellerde PSNR+∞ metinle belirtilir, sayısal alan boş bırakılır. Eksik/tanımsız NR skorları sıfır yapılmaz.

Veri rolleri: LOL eval15 incelenmiş betimleyici gerçek benchmark; MEF referanssız; SMALL gerçek training görüntüleri yalnız referanssız. SMALL'ın 5 development ve4 validation sahnesinden önceden üretilmiş sentetik girdiler uzamsal eşleşmiş hedefleriyle değerlendirilir. Validation önceden incelenmiştir; untouched holdout değildir. Reserved test açılmaz. Bu faz yeni sentetik görüntü üretmez, parametre aramaz veya veri rolünü değiştirmez.

Yeni çıktı allocation deney ön kontrolünden önce yapılır; eksik veri durumunda `blocked.json` ve `preflight.json` saklanır, ölçüm yapılmaz. Aynı dizin/dosya asla overwrite edilmez. run.json zaman damgası ve runtime tekrarlar arasında değişir; görüntü/parametre/non-timing metriklerin eşitliği asıl kabul kriteridir.
