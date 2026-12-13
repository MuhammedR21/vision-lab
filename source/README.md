# Düşük Işıklı Görüntü İyileştirme — Faz 7A

Muhammed Muhammed · 230205922 · Sayısal Görüntü İşleme · Dr. Ramin Abbaszadi

Onaylı klasik yöntemlerin Türkçe Streamlit gösterimi ve dondurulmuş deneylerin güvenli yeniden üretimi. Bilimsel yöntem geliştirme ve parametre seçimi kapalıdır. Araştırma çalışma alanı bu teslimden ayrıdır; mevcut `methods.py`, `evaluation.py`, `main.py`, `data/` ve `results/` korunmuştur. Kod hazırlamada yapay zekâ kodlama desteği kullanıldı; testler ve ölçümler yerelde gerçekten çalıştırıldı.

## Hızlı başlatma — PowerShell / Windows

Bu klasörde, önceden hazırlanmış ve test edilmiş temiz ortamla:

```powershell
.\.venv-phase7a\Scripts\python.exe -B run.py app
```

Tarayıcı: http://127.0.0.1:8501 · Durdurma: başlatılan terminalde Ctrl+C. `RUN_DEMO.cmd` aynı komutu başlatır. Önceki `.venv` otomatik kullanılmaz. Başka klasörden çalışıyorsanız önce bu teslim klasörüne geçin.

Yeni bilgisayarda Python **3.12.10** kurulu olmalıdır. Python ortamını kopyalamayın; yeniden oluşturun:

```powershell
py -3.12 -m venv .venv-phase7a
.\.venv-phase7a\Scripts\python.exe -m pip install -r requirements.lock
.\.venv-phase7a\Scripts\python.exe -m pip check
.\.venv-phase7a\Scripts\python.exe -B run.py smoke
.\.venv-phase7a\Scripts\python.exe -B run.py app
```

Kurulum yalnız bu yeni ortamda yapılır. Windows/Python 3.12.10 bu fazda test edildi; Linux/macOS kurulumu veya farklı Python sürümü test edilmiş sayılmaz. GPU, PyTorch veya başka ortamdan gizli import gerekmez. `requirements-phase7a.txt` doğrudan, `requirements.lock` test edilen 41 doğrudan/geçişli paketi sabitler. OpenCV contrib gereklidir; aynı ortama ikinci bir opencv-python paketi kurmayın.

## Güvenli komutlar

```powershell
.\.venv-phase7a\Scripts\python.exe -B run.py smoke
.\.venv-phase7a\Scripts\python.exe -B run.py verify
.\.venv-phase7a\Scripts\python.exe -B run.py verify --research-root ../LowLightEnhancement
.\.venv-phase7a\Scripts\python.exe -B run.py reproduce --data-root ../LowLightEnhancement --suite approved --run-id kendi-yeni-kimliginiz
```

Son komut 13 anlaşılmış nicel deney grubunu, 3.537 sabit kaydı üretir. Gerekli dış veri/model hashleri kontrol edilmeden ölçüm başlamaz. Eksik veri indirilmez; açık engel kaydı ve sıfırdan farklı çıkış kodu üretilir. Ayrılmış test görüntülerine erişilmez. Aynı çıktı kimliği ikinci kez kullanılamaz. Yeni kayıtlar yalnız `outputs/` altındadır. `main.py` eski deney yürütücüsü olarak korunur; güvenli teslim komutları onu çalıştırmaz. Eski README komutları güncel başlatma talimatı değildir.

Gerçek doğrulama: 3.537/3.537 kayıt, 0 uyuşmazlık; tarihsel piksel hash'i bulunan 3.357 çıktı eşleşti. 180 özgün LOL kaydında tarihsel çıktı hash'i yoktur. Ek 385 bağımsız prosedürel piksel testi bu yöntemleri de denetler. Kapsam ve dışarıda kalan eski deneyler: [yeniden üretim protokolü](docs/REPRODUCIBILITY.md).

## Dört ekran

- **Görüntü İyileştirme:** JPG/PNG veya üç mevcut CC0 örnek; yöntem/renk uzayı; yan yana görüntüler, boyut, süre, histogram ve PNG indirme.
- **Parametre Analizi:** onaylı gamma/CLAHE değerleriyle elle gösterim; sabit/otomatik karşılaştırma, otomatik p/clipLimit/α ve doğrulanmış bilateral seçeneği. Bu ekran bilimsel parametre seçimi yapmaz.
- **Yöntem Karşılaştırması:** aynı özgün pikseller; geçerli metrikler ve durumlar. Referans yoksa veya hizalama beyan edilmemişse PSNR/SSIM boş kalır. Eşit boyut hizalama kanıtı değildir.
- **Deney Sonuçları:** hash kontrollü, salt okunur 26 tablo ve 15 şekil; özgün çözünürlük, max320, gerçek/sentetik ve veri rolleri ayrı. Başarısızlıklar ve sınırlılıklar gösterilir. Ekran benchmark çalıştırmaz.

Yüklemeler yeniden ölçeklenmez. JPEG/PNG, 8 bit, en az 16×16, en fazla 24 megapiksel ve 32 MB; gri görüntü üç kanala açılır. Alpha/16-bit PNG açıklamalı reddedilir. Histogram kodlanmış Y, 256 kutudur. Canlı tek çağrı süresi bilimsel hız sıralaması değildir. Bazı üçüncü taraf erişilebilirlik etiketleri Streamlit'in İngilizce metnini korur; görünür temel akış Türkçedir.

## Yapı ve bilimsel sınırlar

`lowlight/` algoritma adaptörleri, renk uzayı, sabit uyarlama politikası, metrikler, veri/hash denetimi ve deney yürütme içerir. `configs/` dondurulmuş tanımlar; `scientific/` onaylı tablolar/şekiller; `tests/` işlev ve arayüz testleri; `docs/` teknik açıklamalar; `reports/phase7a-r01/` gerçek doğrulama kanıtlarıdır. Ayrıntılar [mimari](docs/ARCHITECTURE.md), [veri ve lisanslar](docs/DATA_AND_LICENSES.md), [gösterim adımları](docs/DEMONSTRATION.md) ve [Faz 7A raporu](PHASE7A_REPORT.md) içindedir.

LIME esinli yöntem tam LIME değildir; SSR/MSR parlaklık varyantları MSRCR değildir; ters DCP düşük ışık için sezgiseldir. Seçilmiş hibrit evrensel olarak üstün değildir. SMALL native çiftleri full-reference değerlendirmeye sertifikalı değildir. LOL eval15 önceden incelenmiş betimleyici benchmarktır. Sentetik bozulma gerçek kamera davranışını bütünüyle modellemez. Doğrulama kümesi önceki fazlarda incelenmiştir.

Dağıtım için `DISTRIBUTION_MANIFEST.json` izin listesini kullanın. `.venv*`, `.cache`, `preservation/`, `outputs/`, bytecode ve özel veri dağıtıma alınmaz. Tam yerel koruma arşivi özel olarak saklanır; sanal ortam veya arşivin tamamını üniversite teslimi diye kopyalamayın. Lisans kısıtlı LOL fotoğrafları ve metrik fixture fotoğrafları bu pakete alınmadı. Proje koduna bu fazda yeni bir açık kaynak lisansı atanmadı. GitHub'a yayın yapılmadı; Faz 7B başlatılmadı.
