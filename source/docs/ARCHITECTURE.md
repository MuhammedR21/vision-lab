# Mimari ve sözlü savunma rehberi

Akış: app.py → algorithms.apply → tek onaylı uygulama → metrik servisi/gösterim. CLI: run.py → veri/model ön kontrolü → exclusive allocator → sabit tanımlı yürütme → yeni JSON kayıtları. Sonuç görüntüleme bu yürütücüyü çağırmaz.

| Dosya/modül | Sorumluluk |
|---|---|
| methods.py / evaluation.py | Değiştirilmemiş tarihsel algoritmalar ve metrik sözleşmesi |
| lowlight/algorithms.py | Ad/kabiliyet denetimi ve mevcut algoritmalara tek kayıt/adaptör |
| lowlight/colors.py | Faz 4 process işlevinin aynı gövdesi; HE/Gamma/CLAHE, RGB/Lab/HSV/YCrCb |
| lowlight/adaptive.py + policy.json | Faz 5 aynı algoritma gövdeleri; yalnız import ve politika yolu taşındı |
| lowlight/metrics/ | Aynı CPU NIQE/BRISQUE ve bilimsel metrik gövdeleri; canlı durum açıklamaları |
| lowlight/datasets.py | 163 hash-izinli dış girdi, kök/yol ve ayrılmış test koruması |
| lowlight/reproduction.py | 13 sabit nicel grup; seçim veya optimizasyon içermez |
| lowlight/output_store.py | Yeni dizin mkdir(exist_ok=False), dosya xb; overwrite yok |
| lowlight/results.py | 46 onaylı bilimsel dosyanın salt okunur kataloğu |
| lowlight/integrity.py | Onaylı/kaynak/teslim hashleri ve isteğe bağlı araştırma kontrolü |
| lowlight/image_io.py | Boyut/tür sınırı, kayıpsız PNG, 256 kutulu Y histogramı |
| app.py / style.py | Mevcut uygulamanın dört sekmeli Türkçe devamı |

Yeni bir algoritma kopyası oluşturulmadı: tarihsel fonksiyonlar root methods.py'den çağrılır; renk işlevi ve Faz5 gövdeleri deneylerden alınmıştır. Adaptörler girdi/çıktı denetler; matematiklerini değiştirmez. Araştırma ortamından sys.path eklenmez.

13 canlı kayıt, orijinal görüntü ve iki tarihsel kontrol dahil: HE, doğrudan Gamma, CLAHE, Log, parlaklık SSR/MSR, LIME esinli, ters DCP, eski hibrit, seçilmiş harmanlanmış hibrit, eski reciprocal Gamma, özgün RGB SSR. HE/Gamma/CLAHE dört renk uzayında; hibrit yalnız Lab; diğerleri doğrulanmış kendi RGB/parlaklık hattında çalışır.

Etkin doğrudan exponent p: y=round(255(x/255)^p); reciprocal argüman gamma=1/p. Eski varsayılan 2.2 ⇒ p≈0.454545. Elle izinli p=.4/.5/.7; clip=2/3/4, tile=8/16. Eski otomatik sınır [.4,1], seçilmiş sınır [.25,1], hedef .5 korunmuştur. Bilateral yalnız doğrulanmış hibritte d5/sigmaColor15/sigmaSpace3. Arayüzden aday/politika değiştirilemez.

Sözlü savunmada önce renk uzayı kanalını, sonra p/clip/alpha'nın özgün görüntü istatistiklerinden hesaplanmasını, en son metrik sözleşmesini anlatın. NIQE/BRISQUE öğrenilmiş kalite modelleri içerir; bunlar derin öğrenmeli görüntü iyileştirme yöntemi değildir. Otomatik parametre hesabı, parametre optimizasyonuyla karıştırılmamalıdır.
