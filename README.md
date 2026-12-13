# VISION LAB — Düşük Işıklı Görüntü İyileştirme

Sayısal Görüntü İşleme dersi dönem projesi · OSTİM Teknik Üniversitesi

Düşük ışıklı görüntülerde görünürlüğü artırmak, klasik yöntemleri karşılaştırmak ve görüntü istatistiklerine göre Gamma ile CLAHE parametrelerini seçen uyarlanabilir bir hibrit yöntemi değerlendirmek amacıyla geliştirilmiştir.

## Özellikler

- Python, OpenCV ve PySide6 ile yerel masaüstü uygulaması.
- Üç ekran: Görüntü İyileştirme, Yöntem Karşılaştırması, Deney Sonuçları.
- HE, CLAHE, Gamma, logaritmik dönüşüm, SSR ve MSR parlaklık varyantları, LIME esinli yöntem, ters DCP ve hibrit yöntem.
- Canlı histogramlar, uygun kalite ölçütleri ve PNG dışa aktarma.
- Hibrit uygulama için Hafif (varsayılan), Dengeli ve Güçlü etki düzeyleri.

## Kurulum (Windows x64, Python 3.12)

PowerShell:

```powershell
cd source
py -3.12 -m venv .venv-desktop
.\.venv-desktop\Scripts\python.exe -m pip install -r requirements-desktop.lock
.\.venv-desktop\Scripts\python.exe -B run_desktop.py
```

Windows uygulaması daha önce Python 3.12.10 ortamında doğrulanmıştır. Başka işletim sistemlerinde veya ayrı temiz bilgisayarda doğrulama yapılmamıştır.

## Bilimsel çalışma

LOL (15 önceden incelenmiş çift, max320) ortalama sonuçları:

| Yöntem | PSNR (dB) | SSIM |
|---|---:|---:|
| Orijinal | 7.81 | 0.1926 |
| Gamma p=0.5 (Lab) | 11.28 | 0.5585 |
| Eski hibrit | 14.24 | 0.7034 |
| Seçilen Faz 5 hibrit | 16.60 | 0.7496 |
| Uyarlanabilir Gamma + sabit CLAHE | 16.90 | 0.7553 |

Seçilen Faz 5 yöntemi, incelenmiş sentetik doğrulamada 20.01 dB PSNR ve 0.8171 SSIM elde etmiştir. Evrensel üstünlük iddia edilmez. Masaüstü uygulamasındaki etkileşimli hibrit, bilimsel Faz 5 yönteminden farklıdır; bu skorlar canlı sürüme ait değildir.

Bilimsel yöntem: `source/lowlight/adaptive.py`. Canlı yöntem: `source/lowlight/recommended.py`. Ayrıntılar: [yeniden üretim](source/docs/REPRODUCIBILITY.md).

## Testler ve yeniden üretim

```powershell
cd source
.\.venv-desktop\Scripts\python.exe -B -m unittest discover -s desktop_tests -v
py -3.12 -m venv .venv-phase7a
.\.venv-phase7a\Scripts\python.exe -m pip install -r requirements.lock
.\.venv-phase7a\Scripts\python.exe -B run.py smoke
.\.venv-phase7a\Scripts\python.exe -B run.py verify
.\.venv-phase7a\Scripts\python.exe -B run.py reproduce --data-root <research-root> --suite approved --run-id yeni-kimlik
```

Son teslimde 36 masaüstü ve 22 Faz 7A testi geçmiştir. Önceki yeniden üretim çalışması 13 onaylı deney grubunda 3537 kayıt üretmiştir. Yeniden üretim dış veri dosyalarına ve doğru SHA-256 değerlerine ihtiyaç duyar. Veri paketi bu depoya dahil edilmez.

## Dosya yapısı

- `source/desktop/`: masaüstü arayüzü
- `source/lowlight/`: algoritmalar ve kalite ölçütleri
- `source/configs/`: dondurulmuş deney yapılandırmaları
- `source/scientific/`: bilimsel tablolar ve şekiller
- `source/tests/`, `source/desktop_tests/`: testler

## Dağıtım notu

**Yerel akademik inceleme kopyası — henüz GitHub yayını için onaylanmamıştır.** Kaynak dosyaları tarihsel doğrulama için korunmuştur. İç README ve manifestler önceki fazların tarihsel belgeleridir; güncel kullanım için bu README esas alınır. Veri ve üçüncü taraf model/lisans koşulları, kişisel bilgiler ve yerel yol bilgileri yayın öncesinde incelenmelidir. Yeni bir açık kaynak lisansı atanmadı. Windows EXE ayrı akademik teslim paketindedir. Rapor ve sunum ayrı teslim dosyalarıdır.

[Veri ve lisans notları](source/docs/DATA_AND_LICENSES.md) · [Mimari](source/docs/ARCHITECTURE.md)
