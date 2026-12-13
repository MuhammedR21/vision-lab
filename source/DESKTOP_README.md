# VISION LAB — Yerel Windows Uygulaması

Birincil gösterim artık Python / PySide6 Qt Widgets uygulamasıdır. Mevcut Streamlit uygulaması ve tüm Faz7Akomutları değiştirilmeden yedek olarak korunmuştur. Eski README.md onaylı Faz7Akanıtıdır; masaüstü başlangıcı için bu dosyayı kullanın.

## Hazır Windows paketi

desktop_delivery/phase7a1-r05/VISION LAB/ klasörünün tamamını tutun; VISION LAB.exe dosyasını açın. Yalnız .exe dosyasını kopyalamayın. _internal/ Python, Qt, modeller ve onaylı görselleri taşır. Tarayıcı sunucusu gerekmez; çalışma sırasında internet/veri/model indirme yapılmaz.

Yerel Windows build'i kopyalanmış ayrı klasörden ve boş bağımsız çalışma dizininden test edilir. Bu, farklı bir temiz Windows bilgisayarı veya antivirüs kombinasyonunun test edildiği anlamına gelmez. Paket imzasızdır; güvenlik engellerini aşma işlemi yapılmadı.

## Kaynaktan başlatma

LowLightEnhancement_Submission klasöründe:

    .\.venv-desktop\Scripts\python.exe -B run_desktop.py

Veya RUN_DESKTOP.cmd dosyasına çift tıklayın. .venv-desktop ayrı Python3.12.10 ortamıdır. Eski .venv ve .venv-phase7a değiştirilmedi.

Yeni kurulum (yalnız ilk kurulumda ağ gerekir):

    py -3.12 -m venv .venv-desktop
    .\.venv-desktop\Scripts\python.exe -m pip install -r requirements-desktop.lock
    .\.venv-desktop\Scripts\python.exe -m pip check
    .\.venv-desktop\Scripts\python.exe -B run_desktop.py

PySide6-Essentials6.8.3, QtCore/Gui/Widgets için yeterlidir; QtWebEngine/QML/Quick veya web arayüzü kurulmaz. Matplotlib3.10.7 QtAgg histogramı çizer. Onaylı motorun OpenCV/NumPy/SciPy/scikit-image/Pillow sürümleri korunur. 27paketin tam kilidi requirements-desktop.lock içindedir; PyInstaller yalnız build aracıdır.

## Beş sayfa

- Görüntü İyileştirme: JPG/8bitPNG veya üçCC0örnek. Varsayılan seçilmiş Faz5politikası, bilateral kapalı. Boyut korunur; portre görüntünün lacivert boşlukları doğal oranı korur.
- İzleyici: çizgiyi sürükleyin, tekerlekle yakınlaşın, sürükleyerek kaydırın. Sığdır / fiziksel piksel1:1 / tam ekran / yan yana / yalnızorijinal / yalnıziyileştirilmiş. Çıktı yoksa iyileştirilmiş gibi girdi gösterilmez.
- Parametre Analizi: yalnız onaylı p=.4/.5/.7, clip2/3/4, tile8/16 ile elle gösterim. Bilimsel optimizasyon değildir. Uygun olmayan kontroller pasiftir; otomatik politika değişmez. p/clip/tile/alpha ve aşama durumu gerçek sonuçtan gelir.
- Yöntem Karşılaştırması:13seçenek, aynı özgün pikseller. PNG/CSVyeni adla kaydedilir; varolan dosya değişmez. Referans yok/uygunsuz/hizalama beyanı yoksa PSNR/SSIM: Referans gerekli. Eş piksellerde PSNR∞ etiketi korunur.
- Deney Sonuçları:26tablo/15şekil; gerçek/sentetik, özgün/max320 ve veri rolleri ayrı. Kontrollü ablasyon, ek adil süre ve başarı/başarısızlık örnekleri; salt okunur.
- Yöntem Bilgileri:13yöntem için formül, parametre, kullanım, avantaj/sınırlılık, kaynak. LIME esinli/Retinex varyantları tam kanonik yöntem değildir.

Ctrl+O yükleme; Ctrl+S etkin çıktıyı kaydetme; F11tam ekran, Escgeri. Gamma doğrudan exponentp'dir; eski reciprocal gamma=1/p. Sabit/kimlik durumunda seçilen değer, aşamanın uygulandığı anlamına gelmez. NIQE en az192×192, BRISQUE32×32; tanımsız/missingmodel skorları sıfır değildir. Canlı süre bilimsel hız ortalaması değildir.

Küçük pencerede yerleşim yeniden akar ve kaydırma alanları kullanılır. İki fotoğraf aynı koordinat dönüşümünü kullanır. Eşit boyut hizalama kanıtı değildir; nativeSMALLçiftleri sertifikalı değildir. LOL eval15incelenmiş betimleyici benchmarktır. Kayıtlı sonuçlar yüklediğiniz görüntünün skoru değildir.

## Test / yeniden paketleme

    .\.venv-desktop\Scripts\python.exe -B -m unittest discover -s desktop_tests -v
    .\.venv-phase7a\Scripts\python.exe -B run.py smoke
    .\.venv-phase7a\Scripts\python.exe -B run.py verify --research-root ../LowLightEnhancement
    .\.venv-desktop\Scripts\python.exe -B build_desktop.py --run-id kendi-yeni-kimliginiz

Build/teslim dizinleri exclusive oluşturulur; aynı kimlik tekrar kullanılamaz. Gereksiz PDF/SVG/Web/QMLpluginleri ve kütüphane örnek veri setleri dışlanır. SOURCE/ kod inceleme içindir; tam yeniden build için kaynakZIP'in tam ağacını kullanın.

Yalnız prosedürel QA; aynı bayrak paketli .exe üzerinde de vardır:

    .\.venv-desktop\Scripts\python.exe -B run_desktop.py --self-check yeni-qa-kaydi.json

Bu, bilimsel benchmark/parametre seçimi değildir. JSONmevcutsa üzerine yazılmaz. --layout-check yeni-dizin, Qtclientalanı render testi yapar; gerçek monitör testlerinin yerine geçmez.

## Lisanslar ve koruma

Qt/PySide6 LGPLv3, özgün GPL/LGPLmetinleri ve Qtbase üçüncü taraf atıfları desktop/resources/third_party altında. BasicSR/OpenCV/LIVE model bildirimleri licenses/ altında. Qt/PySide6 değiştirilmedi; dinamik DLLler yeniden bağlanabilir; tersine mühendislik hakkını kısıtlayan yeni EULAeklenmedi. Diğer paketlerin özgün bildirimleri saklandı. Yeni genel proje lisansı veya GitHubyayını yoktur.

ÜçCC0örneğin atıfları docs/DATA_AND_LICENSES.md; SMALLCCBY4.0veMEFakademik bildirimler scientific/DATASET_ATTRIBUTION.md içinde. LOL/fixturefotoğrafları, özel yedekler, ortamlar ve gereksiz örnek fotoğrafları dağıtılmaz. Qt kaynak tarball'ından yalnız orijinal lisans/atıf dosyaları alındı; framework kaynağı çalıştırılmadı.

Faz7Azip/manifest/mühür ve300birinci taraf dosya snapshot ile korunur. PHASE7A1_REPORT.md, PHASE7A1_FILE_INVENTORY.json, PHASE7A1_SEAL.json bu fazın kanıtıdır. Faz7B/7CveakademikPDF/PowerPoint başlamadı.
