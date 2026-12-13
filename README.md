<div align="center">

# VISION LAB

**Proje Ekibi:** [Muhammed Muhammed (@MuhammedR21)](https://github.com/MuhammedR21) ve [Mohammad Alhamoud (@anwer-1)](https://github.com/anwer-1)

Bu proje, Muhammed Muhammed ve Mohammad Alhamoud tarafından ortaklaşa geliştirilmiştir.

### Düşük Işıklı Görüntü İyileştirme

Karanlık görüntülerde ayrıntıları daha görünür hale getiren, farklı görüntü işleme yöntemlerini tek bir arayüzde deneyebileceğiniz masaüstü uygulaması.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-4.11-008C95?logo=opencv&logoColor=white)
![PySide6](https://img.shields.io/badge/PySide6-Qt-41CD52?logo=qt&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-x64-0078D4)

**[⬇ VISION LAB İndir](https://github.com/MuhammedR21/vision-lab/releases/download/v1.0.0/VISION-LAB-Windows.zip)** · [Sürümler](../../releases)

</div>

![VISION LAB görüntü iyileştirme ekranı](assets/workspace.png)

## Proje Hakkında

VISION LAB, düşük ışıklı görüntülerde parlaklık ve kontrastı iyileştirmek amacıyla geliştirilmiştir. Klasik görüntü işleme yöntemleri ile Gamma ve CLAHE'yi birleştiren uyarlanabilir hibrit yaklaşımı aynı uygulamada sunar. Görüntüler yerel olarak işlenir; internet bağlantısı gerekmez.

## Özellikler

- **Görüntü iyileştirme:** JPG ve PNG yükleme, önce/sonra görüntüleme, yakınlaştırma ve PNG kaydetme.
- **Dokuz yöntem:** Histogram Equalization, CLAHE, Gamma, logaritmik dönüşüm, SSR, MSR, LIME esinli yaklaşım, ters DCP ve önerilen hibrit yöntem.
- **Uyarlanabilir hibrit:** Hafif, Dengeli ve Güçlü etki düzeyleri ile isteğe bağlı bilateral filtre.
- **Yöntem karşılaştırması:** Aynı görüntü üzerinde birden fazla yöntemi karşılaştırma.
- **Kalite analizi:** Histogram, parlaklık, kontrast, entropi, NIQE ve BRISQUE; uygun referansla PSNR ve SSIM.

## Uygulama Ekranları

| Yöntem Karşılaştırması | Deney Sonuçları |
| :---: | :---: |
| ![Yöntem karşılaştırması](assets/comparison.png) | ![Deney sonuçları](assets/results.png) |

## Kurulum ve Kullanım

### Hazır Windows uygulaması

1. [VISION-LAB-Windows.zip](https://github.com/MuhammedR21/vision-lab/releases/download/v1.0.0/VISION-LAB-Windows.zip) dosyasını indirin.
2. ZIP dosyasının **tamamını** bir klasöre çıkartın.
3. `VISION LAB/VISION LAB.exe` dosyasını açın.
4. Görüntünüzü yükleyin, yöntem seçin ve **İyileştir** düğmesine basın.

Windows x64 için hazırlanmıştır. Python kurulumu gerekmez. `_internal` klasörü EXE ile birlikte kalmalıdır. Uygulama imzasızdır.

### Kaynak koddan çalıştırma

Python 3.12 ve Windows üzerinde, depo klasöründe PowerShell ile:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-desktop.lock
.\.venv\Scripts\python.exe run_desktop.py
```

## Proje Yapısı

| Dosya / klasör | İçerik |
| --- | --- |
| `desktop/` | PySide6 kullanıcı arayüzü |
| `lowlight/` | Görüntü işleme algoritmaları ve kalite ölçümleri |
| `methods.py`, `evaluation.py` | Temel işlemler ve değerlendirme fonksiyonları |
| `configs/`, `data/`, `scientific/` | Uygulamanın çalışması ve sonuç ekranı için gerekli kaynaklar |
| `run_desktop.py` | Uygulamanın başlangıç dosyası |

## Geliştiriciler

| Muhammed Muhammed | Mohammad Alhamoud |
| :---: | :---: |
| [@MuhammedR21](https://github.com/MuhammedR21) | [@anwer-1](https://github.com/anwer-1) |

## Akademik Bilgi

**OSTİM Teknik Üniversitesi — Sayısal Görüntü İşleme Dönem Projesi**

Bilimsel deneyler, yöntemlerin matematiksel açıklamaları ve ayrıntılı sonuçlar proje raporunda yer almaktadır. Masaüstü uygulaması etkileşimli kullanım için ayrı bir hibrit sürüm içerir.


