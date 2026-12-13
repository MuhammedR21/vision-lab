# Native mimari

run_desktop.py → MainWindow → beş QStackedWidget sayfası → Worker(QRunnable/QThreadPool) → değiştirilmemiş lowlight.algorithms.apply ve metrik servisi → @Slot ile GUIthread.

İş başında görüntü/veri kopyaları sabitlenir. Her istek generationtoken taşır. Yeni görüntü/referans token'ı değiştirir; eski sonuç yeni görüntüyü değiştiremez. Tek iş çalışır; çakışan kontroller pasiftir. Kapanış çalışan işi güvenle tamamlar.

ComparisonViewer iki QImage için tek koordinat dönüşümü kullanır. BGR→RGByalnızgösterim içindir. PNG, önizleme piksellerinden değil gerçek uint8motor çıktısından kodlanır. Gamma/CLAHE/hibrit matematiği bu katmanda yeniden yazılmaz.

Controls onaylı kabiliyet ve sayısal seçimleri oluşturur; bilimsel konfigürasyon yazıcısı yoktur. Histogram encodedY256kutu işlevinden gelir. ResultsPage approved_artifacts hashlerini doğrulayarak CSV/PNGokur; araştırma runner'ını çağırmaz. InformationPage yerel düz metin Qtwidget'tır; webview/HTMLarayüzü değildir.

Varlık yolları __file__ tabanlı göreli köktür; frozen ortamda _internal kullanılır. Başka ortamdan site-packages importu yoktur. Yalnız Matplotlibfontcache normal kullanıcı LOCALAPPDATA/VisionLab altında yazılır; QA bunu çalışma alanındaki ayrıcache'e yönlendirmiştir.
