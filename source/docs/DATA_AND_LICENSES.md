# Veri, modeller ve dağıtım sınırı

Bu faz yeni veri indirmedi. LOL eval15 ve metrik fixture fotoğrafları dış araştırma kökünde kalır; teslim içine kopyalanmaz. Çalıştırıcı tam veri yoksa açık engelle durur. SMALL native eşleşmeleri için hizalama sertifikası yoktur; paired performans iddiası yapılmaz.

## Üç mevcut örnek (önceki onaylı kaynak kaydı)

| Dosya | Piksel | Kaynak |
|---|---|---|
| night_street.jpg |500×789| ONEwhoTHOughts, [Night Street view in our city](https://commons.wikimedia.org/wiki/File:Night_Street_view_in_our_city.jpg) |
| dark_interior.jpg |500×889| Arun D cruze, [Interior best view](https://commons.wikimedia.org/wiki/File:Interior_best_view.jpg) |
| mixed_sunlight.jpg |500×332| Harry Tang, [Furnitures in the sunlight](https://commons.wikimedia.org/wiki/File:Furnitures_in_the_sunlight_(Unsplash).jpg) |

Üçü önceki edinim kaydında CC0 1.0 olarak belgelenmiştir. Wikimedia thumbnail/JPEG işlemi vardır; mixed_sunlight gündüz karşı örneğidir. Yeni indirme veya yeni lisans teyidi iddiası değildir. Hashleri configs/submission_original_files.json içindedir. Tarihsel results/ sekiz PNG bu CC0 örneklerden türemiştir.

## Onaylı bilimsel görseller

SMALL: Do, Mai, Phan, Phan (2026), Mendeley Data v1, DOI10.17632/vnz4gcw8wk.1, CC BY4.0. MEF: Waterloo'nun akademik kullanım bildirimi ve gerekli iki kaynak künyesi aynen scientific/MEF_ORIGINAL_NOTICE.txt ve scientific/references_verified.json içinde korunur. Değişiklikler ve şekil bazlı atıf scientific/DATASET_ATTRIBUTION.md içindedir. LOL görüntü panelleri ve lisansı belirsiz fixture fotoğrafları dahil edilmedi. MEF görsellerinin kullanımını ticari/genel serbest dağıtım lisansı diye tanımlamayın.

## CPU kalite modelleri

configs/model_assets.json kaynak URL, tam model boyutu, SHA-256 ve lisans bilgisini içerir. NIQE BasicSR Apache2.0 ve orijinal MATLAB kökeni; BRISQUE OpenCV4.11 Apache2.0 yanında UT Austin/LIVE orijinal bildirimi taşır. licenses/BasicSR_LICENSE.txt, OpenCV_LICENSE.txt ve opencv_qualitybrisque.cpp orijinal bildirimleri korur. Bunlar fotoğraf fixture'ları için yeniden dağıtım izni sağlamaz. Başka bir model versiyonu aynı deney sayılmaz.

Bağımlılıkların kendi lisansları kurulu paket metadata içinde korunur; bu faz paketleri tek bir yeni proje lisansı altında yeniden lisanslamaz. requirements.lock üçüncü taraf paketleri kurar; yerel .venv dağıtılmaz. Projeye lisans atama ve kamuya yayın bu fazın dışında kalır.

DISTRIBUTION_MANIFEST.json, teslim edilecek kaynak/config/model, izinli örnekler, onaylı sayısal kanıt/görseller ve belgeler için açık dosya izin listesidir. Ortamlar, cache, bytecode, preservation/ içindeki makineye bağlı özel tam yedek, outputs/ çalışma dizinleri ve araştırma veri dizinleri dahil değildir. Yerel preservation/ arşivi 14.930 özgün dosyanın koruma kanıtıdır; dağıtım paketi değildir.
