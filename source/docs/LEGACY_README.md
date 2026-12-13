# Low-Light Image Enhancement & Comparative Analysis

**Student:** Muhammed Muhammed · **ID:** 230205922  
**Course:** Sayısal Görüntü İşleme  
**Instructor:** Asst. Prof. Dr. Ramin Abbaszadi

## 1. Project Overview

This academic submission compares classical low-light enhancement methods and
an adaptive Gamma + CLAHE pipeline with optional bilateral filtering. It contains
the existing source and original measurements; algorithms, parameters and
recorded values have not been changed. Code preparation used AI coding assistance;
experimental measurements were generated locally. Phase 8 adds a minimal Turkish
Streamlit demonstration interface. No final report, presentation or archive is included.

```text
main.py                 Experiment commands and comparison generation
app.py                  Turkish demonstration and read-only experimental results
methods.py              Enhancement algorithms
evaluation.py           Statistics, paired metrics and ablation analysis
requirements.txt        Pinned direct dependencies
README.md               Methods, provenance, protocol and reproduction instructions
data/                   Three distributable CC0 demonstration JPEGs
results/                Six original CSVs and eight CC0-derived demonstration PNGs
```

The project content consists of 23 files under the root, data/ and results/.
Local runtime folders are excluded from that content count (see Phase 8 verification below). This is a
separate copy; the working project was not modified. The unused .gitignore,
local environments, reference repositories, tools, caches and temporary files
are omitted. The 30 LOL images and their two comparison figures are omitted
because redistribution permission is unresolved. Numerical benchmark/ablation
CSVs remain included without changing measurements.

## 2. Implemented Methods

Inputs/outputs are uint8 BGR with unchanged dimensions. RGB channel-wise
operations act independently, so BGR storage order does not affect them.

| Method | Formula or default settings |
| --- | --- |
| Identity | Copy of decoded input |
| Gamma | round(255 × (I/255)^(1/gamma)); inverse gamma=2.2 |
| HE | Global histogram equalization of Lab L*; an RGB channel-wise control is also available |
| CLAHE | Lab L* only, clipLimit=2, tileGridSize=(8,8) |
| Log | round(255 × log(1+9I/255)/log(10)), channel-wise |
| Original SSR | log(I+1)−log(G_sigma*(I+1)), per channel; joint min-max scaling; sigma=30 |
| Revised SSR | Luma SSR with mean-illumination reconstruction, sigma=30 |
| MSR | Equal-weight luma log ratios at sigmas 15,80,250 |
| LIME-inspired | Max-RGB illumination, Gaussian sigma=3, illumination power=0.7, floor=0.05 |
| Inverted DCP | Inversion, dark-channel dehazing with guided transmission, inversion back |
| Hybrid | Fixed/adaptive Gamma and CLAHE, both orders, optional L* bilateral filtering |

Original SSR is preserved for reproduction, including its gray-lift limitation.
Revised SSR/MSR use this explicit reconstruction instead of channel normalization:

```text
Y = 0.299R+0.587G+0.114B; A = Y+1
L_s = GaussianBlur(A, sigma=s)
r = mean_s(log(A)−log(L_s)); b = mean_s(log(mean_pixels(L_s)))
T = max(exp(r+b)−1, 0)
output_c = round(clip(I_c*T/max(Y,1e-6), 0, 255))
```

One scale gives revised SSR; three give MSR. Gaussians use reflected borders;
sigmas are OpenCV standard deviations in pixels. Revised variants use float64
and a shared RGB gain. Original SSR uses float32 and returns black when the
joint residual range is negligible. This is not full MSRCR.

For normalized LIME-inspired input I, T0=max_c(I_c),
T=max(clip(G_3*T0,0,1)^0.7,0.05), and output=clip(I/T,0,1).
Ordinary Gaussian smoothing replaces structure-aware optimization; published
denoising/recomposition are omitted. This is not a complete LIME reproduction.

DCP uses H=1−I, patch dark channel D(H) over 15×15, and atmosphere A chosen as
the maximum channel-sum pixel among the top 0.1% dark-channel pixels
(ceil count, minimum one, stable row-order ties; A floor=1e-6).
Refine 1−0.95D(H/A) with scalar guided filtering (inverted-luma guide,
radius=20, epsilon=0.001), clamp t to [0.1,1], and recover
clip(1−((H−A)/t+A),0,1), rounded to uint8. Erosion uses replicated borders;
guided box means use reflected borders. No channel renormalization is applied.

### Hybrid parameters

Convert to 8-bit Lab. From the original L* plane, define l=L/255,
m=mean(l) and s=population_std(l):

```text
m_safe = clip(m, 1e-6, 1−1e-6)
p_raw = log(0.5)/log(m_safe); p = clip(p_raw, 0.4, 1)
L_gamma = round(255*(L/255)^p)
clipLimit = clip(2−s/0.30, 1, 2)
tiles = max(1, min(8, height//16, width//16))
```

p is a **direct exponent**; the earlier Gamma function's equivalent argument is
1/p. Clamps prevent singular logs and excessive brightening/darkening. Mapping
the scalar mean to 0.5 does not guarantee an output image mean of 0.5.
Constant L* inputs bypass enhancement.

Fixed hybrid uses p=1/2.2 and clipLimit=2. Both adaptive processing orders use
the same original-image settings. The denoised variant applies L* bilateral
filtering after Gamma→CLAHE: diameter=5, sigmaColor=15 in uint8 L units,
sigmaSpace=3 pixels, reflected borders. a*/b* are retained until reconstruction;
clipping/rounding can still change color.

The frozen methods.py SHA-256 below is checked by paired modes. Preserve its
bytes/line endings when copying the project:
```text
3440b1c3728f10aed4c024e198480d1c35302d7e0c83fd49e1ba60ba74db9387
```

## 3. Dataset

### Unpaired demonstration inputs

| File | Size | Creator/source |
| --- | --- | --- |
| night_street.jpg | 500×789 | ONEwhoTHOughts, [Night Street view in our city](https://commons.wikimedia.org/wiki/File:Night_Street_view_in_our_city.jpg) |
| dark_interior.jpg | 500×889 | Arun D cruze, [Interior best view](https://commons.wikimedia.org/wiki/File:Interior_best_view.jpg) |
| mixed_sunlight.jpg | 500×332 | Harry Tang, [Furnitures in the sunlight](https://commons.wikimedia.org/wiki/File:Furnitures_in_the_sunlight_(Unsplash).jpg) |

All are documented as [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
Harry Tang's 2014 publication predates Unsplash's license change. Wikimedia
performed thumbnail resizing/JPEG encoding; no artificial darkness or ground
truth was created. Downloads were on 2026-10-28/29. The mixed scene is a daylight
stress case. These inputs have no aligned reference, so PSNR/SSIM remain blank.

```text
SHA-256:
night_street.jpg   73a8e1f590e278254e16ea8a8fd36e4f46687aa4b836bc5b6ee247789e8e4e97
dark_interior.jpg  b1f272110819ebacc10d5383c4b0d75693fb67c5cdf08ec1cecc5632429f142c
mixed_sunlight.jpg e2a77282e8a0b31c2f8b39267ee0a73349b8ed0aa96e58ecaa8c968bf4526dde
```

### Genuine paired evaluation

The original **LOL-v1 eval15 split contains 15 low/normal-light pairs** at
600×400. Source: [authors' project page](https://daooshee.github.io/BMVC2018website/)
and its [LOLdataset.zip](https://drive.google.com/file/d/157bjO1_cFuSd0HWDUuAmcHRJDVyWpOxB/view).
This is not LOL-v2 or the separately released synthetic data.

Accessed 2026-10-29; archive HTTP Last-Modified was 2019-12-17. Byte-range
retrieval obtained only the directory and 30 test PNGs: 10,952,184 compressed
image bytes, avoiding the 347,426,968-byte full archive and 485 training pairs.
Entry sizes/CRCs matched the official archive. All 30 SHA-256 hashes are retained
in evaluation.py and checked at each paired run. Central-directory hash
(not a full-archive checksum):

```text
9806076318d380ecf2f61f2332c7e00d81cd014b43afbdc0d0c69e0091160e5f
```

Pairs match by filename under data/LOL/eval15/low/ and high/:
1,22,23,55,79,111,146,179,493,547,665,669,748,778,780.
All decoded successfully with matching dimensions and scene content. SIFT/CLAHE
diagnostics (ratio=0.75, RANSAC=2 px) gave 111–785 inliers and median
displacements 0.261–0.823 px. Residual misalignment is still possible.
No registration warp, crop, brightness matching or resizing is used in scoring.

**LOL image-use/redistribution terms remain unresolved.** Neither the official
page nor archive supplied dataset-specific terms. RetinexNet's software MIT
license does not establish a license for these external photos. Keep the
dataset and derived images local; academic availability is not permission
to redistribute them.

### Obtaining the omitted dataset independently

The LOL images are **not included in this submission**. To repeat the paired
benchmark or ablation, consult the authors' project page and linked original
LOLdataset.zip above, establish permission for your intended use, and obtain
LOL-v1 eval15 independently. Extract only its original eval15/low/ and
eval15/high/ test folders into a separate local dataset directory, for example
C:\Datasets\LOL\eval15\low\ and C:\Datasets\LOL\eval15\high\.
Each must contain the 15 original PNG filenames listed above. Do not substitute
LOL-v2, training images, synthetic references or resized/re-encoded files.
The application verifies all 30 hashes against evaluation.py before scoring.
The authors' complete archive is approximately 347 MB; downloading it is a
separate user action, not a requirement for running the included demonstrations.
Do not redistribute the images or derived benchmark/ablation figures without
appropriate permission. The CSVs permit inspection and independent summary
recalculation, but do not replace the genuine pairs needed to rerun scoring.

## 4. Requirements and Installation

Python 3.11 or 3.12; pinned direct dependencies:

- NumPy 2.2.6
- opencv-python-headless 4.11.0.86
- scikit-image 0.25.2
- Streamlit 1.66.1 (includes its table/chart dependencies)

Install Python 3.11 or 3.12 independently. Create the environment **outside** the
submission folder to keep runtime installations separate from project content:

```powershell
Set-Location 'C:\Users\ASUS\Desktop\projects\LowLightEnhancement_Submission'
$envPath = Join-Path $env:LOCALAPPDATA 'LowLightEnhancement_Submission_venv'
python -m venv $envPath
$python = Join-Path $envPath 'Scripts\python.exe'
& $python -m pip install -r requirements.txt
```

Application source imports only its own methods/evaluation modules, standard
Python libraries, NumPy, OpenCV, scikit-image, SciPy (a scikit-image dependency)
and Streamlit for the interface.
No application import, path injection or external execution targets .reference
or the inspected GitHub repository. The original working environment's Python
base was located in .reference/python/; that is a local runtime arrangement,
not an algorithm dependency. This submission needs neither that folder nor
the working environment. Verification used a separate relocated Python 3.11.18
runtime and installed packages outside both project folders; this checks
independence but is not a fresh package-download/install test.

Recorded environment: Python 3.11.18, NumPy 2.2.6, OpenCV 4.11.0, scikit-image
0.25.2, SciPy 1.17.1; Windows build 26200; AMD Ryzen 9 8945H, 16 logical processors.
Experiments use one OpenCV CPU thread with OpenCL disabled.

## 5. How to Run

### Turkish demonstration interface

On this computer, use the existing local .venv or double-click RUN_DEMO.cmd. For a fresh external environment, use its Python path instead.

```powershell
Set-Location 'C:\Users\ASUS\Desktop\projects\LowLightEnhancement_Submission'
$python = Join-Path (Get-Location) '.venv\Scripts\python.exe'
& $python -B -m streamlit run app.py --server.address 127.0.0.1 --theme.base light --browser.gatherUsageStats false
```

Open http://127.0.0.1:8501. Stop with Ctrl+C in the launching terminal.
The page has only **Görüntü İyileştirme** and **Deney Sonuçları** tabs.
Upload a JPG/PNG or choose one of the three included CC0 samples, select a method,
then press **İyileştir**. The ten choices call methods.py directly, using default
parameters (SSR uses the revised luminance implementation). Original/enhanced
images are shown in color with unchanged pixel dimensions. A checkbox displays
grayscale histograms; the PNG download preserves the enhanced pixels. Changing
the input or method clears the previous result. Processing time measures one
method call, excluding decoding, validation and PNG encoding; it is not the
five-repeat benchmark protocol. Grayscale and transparent uploads are decoded
as three-channel BGR; alpha is discarded and 16-bit PNGs are converted to 8-bit.
No PSNR/SSIM is assigned to uploaded or demonstration images.

The results tab reads **results/benchmark_summary.csv** (12 methods) and only
`summary` rows from **results/ablation_results.csv** (six configurations).
It displays mean PSNR, SSIM and runtime, plus PSNR/SSIM benchmark bar charts.
The source is explicitly the previously measured LOL-v1 15-pair test split.
No metrics are hardcoded, no experiment is rerun, and no benchmark reference
image is reconstructed. Missing, incomplete or invalid summary files produce
a warning in the results tab while image enhancement remains available.

Results organization is an interface filter: all six original CSVs and eight
PNGs remain in place. Development-phase tables and figures are hidden from the
interface. The live demo needs the three data JPEGs and these two summary CSVs;
the source modules and installed dependencies are also required. No cleanup,
moving, deletion, duplicate CSV or additional results folder is needed.

Phase 8 verification (2026-10-30): an independent external virtual environment
was freshly installed with Python 3.12.10 and Streamlit 1.66.1; `pip check`
passed. Streamlit AppTest exercised all ten methods on all three JPEG uploads
(30 combinations), checked output dimensions/type, exact existing-method pixels,
PNG round-trips, histograms, sample selection, stale-result clearing, corrupt
uploads and grayscale/RGBA/16-bit PNG normalization. Both tables matched CSV
floating-point values exactly. Missing/malformed CSV warnings did not prevent
enhancement. The actual light-theme server was started on 127.0.0.1:8501 and
both tabs were inspected in a browser. Default/advanced/hybrid CLI runs produced
17/18/24 records and readable PNGs in temporary storage. Benchmark and ablation
commands rejected the absent LOL images without fabricating results; full paired
re-evaluation was not possible from this submission alone. No benchmark was rerun.

During verification a local `.venv/` and `__pycache__/` also appeared in the
submission. The Phase 8 environment commands targeted an external environment;
these additional folders have been left in place because moving/deleting files
requires user approval. Final on-disk inventory: 14,929 files and 1,537 descendant
directories, including runtime dependencies/cache; four immediate subdirectories
(`data`, `results`, `.venv`, `__pycache__`). Project content remains 23 files and
two data/results directories. No result cleanup was performed.

The final checksum audit detected that results/results.csv had been overwritten
with a fresh CLI run during verification, outside the Phase 8 temporary-output
commands. It was restored from a read-only original-project file whose SHA-256
matched the initial submission checksum. The final audit confirmed all 20
protected source/input/result files match their initial bytes. The original
project was never modified.

### Existing experiment CLI

Use the existing local .venv, or the external environment created above. To preserve the supplied CSVs
and figures, write new experiment outputs **outside** this submission:

```powershell
Set-Location 'C:\Users\ASUS\Desktop\projects\LowLightEnhancement_Submission'
$python = Join-Path (Get-Location) '.venv\Scripts\python.exe'
$runs = Join-Path $env:LOCALAPPDATA 'LowLightEnhancement_Submission_runs'
& $python -B main.py --outdir (Join-Path $runs 'classical')
& $python -B main.py --advanced --outdir (Join-Path $runs 'advanced')
& $python -B main.py --hybrid --outdir (Join-Path $runs 'hybrid')
```

Only after independently obtaining the genuine dataset with appropriate
permission (the example path must contain the verified low/ and high/ folders):

```powershell
$dataset = 'C:\Datasets\LOL\eval15'
& $python -B main.py --benchmark --dataset $dataset --outdir (Join-Path $runs 'benchmark')
& $python -B main.py --ablation --dataset $dataset --outdir (Join-Path $runs 'ablation')
```

| Mode | Files in results/ | Records |
| --- | --- | --- |
| Default | identity/gamma/clahe/retinex.png, comparison.png, parameters.png, results.csv | 17 runs |
| --advanced | advanced_comparison.png, advanced_results.csv | 18 measurements |
| --hybrid | hybrid_comparison.png, hybrid_results.csv | 24 measurements |
| --benchmark | benchmark_results.csv, benchmark_summary.csv; comparison PNG omitted from delivery | 180 measurements + 12 summaries |
| --ablation | ablation_results.csv; comparison PNG omitted from delivery | 90 measurements + 6 summaries + 45 paired differences + 3 paired summaries |

Without --outdir, normal runs overwrite the corresponding supplied files, including timestamps/runtimes. Use the external output paths above to preserve them.
Quality scores and images reproduce under identical settings. Demonstrations
accept --input/--outdir; advanced/hybrid also accept --inputs. Paired modes use
all 15 verified pairs, accept --dataset/--repeats, and reject changed enhancement
parameters. The default parameter grid uses direct Gamma powers 0.4,0.5,0.7
(inverse arguments 2.5,2,1/0.7) and CLAHE clips 2,3,4 with 8×8/16×16 tiles.

Submission verification runs the actual CLI in an external Python environment
with bytecode disabled and all output paths outside the submission. The three
included demonstration modes and both paired modes (using the independently
retained local working dataset read-only) are checked. The absent default LOL
dataset is also checked to fail explicitly, rather than generate invented scores.
New timings are verification observations only: all supplied source, input and
result bytes, including original timestamps and runtimes, remain unchanged.

## 6. Experimental Results

PSNR uses float64 RGB MSE and 10 log10(255²/MSE); exact matches return infinity.
SSIM averages RGB channels, using Gaussian 11×11 windows, sigma=1.5,
K1=0.01/K2=0.03, population covariance and data_range=255. Its valid-window
mean excludes five boundary pixels; PSNR uses the full frame.

Other statistics use quantized YCrCb Y (0.299R+0.587G+0.114B), not linear-light
luminance or Lab L*. Entropy is −sum(p log2 p), over 256 Y bins. Chroma RMS is
a diagnostic, not Delta-E. Invalid inputs/metrics are rejected.

Each per-image runtime is the median of five calls after one warm-up; summaries
average those medians. Timing excludes I/O, validation, metrics and statistics.
Method-internal parameter selection is included. Quality means weight all 15
images equally; sample SDs (ddof=1) are available in the CSVs. PSNR is not
calculated from pooled MSE.

### Classical benchmark: Phase 5

| Method | Mean PSNR dB | Mean SSIM | Mean ms |
| --- | ---: | ---: | ---: |
| original | 7.773 | 0.1952 | 0.024 |
| he_lab | 14.255 | 0.4192 | 2.235 |
| gamma_bgr | 13.280 | 0.5935 | 0.175 |
| clahe_lab | 9.132 | 0.3617 | 2.619 |
| log_bgr | 11.002 | 0.4689 | 0.171 |
| ssr_luminance | 7.577 | 0.2051 | 36.554 |
| msr_luminance | 7.610 | 0.1982 | 277.465 |
| lime_inspired | 16.215 | 0.4838 | 19.046 |
| inverted_dcp | 16.893 | 0.4886 | 52.457 |
| fixed_hybrid | 13.020 | 0.5951 | 4.556 |
| adaptive_hybrid | 13.932 | 0.6215 | 4.621 |
| denoised_hybrid | 13.904 | 0.6763 | 6.768 |

The denoised hybrid has the highest mean SSIM in this benchmark; inverted DCP
has the highest mean PSNR. This applies only to these implementations/protocol.

### Hybrid ablation: Phase 6

Adaptive Gamma alone gives 12.993 dB / 0.6121 SSIM. Reverse order gives
15.674 dB / 0.6640 SSIM. The ablation CSV contains all six configurations'
means, sample SDs, runtimes and image-matched differences.

| Paired difference | Mean ΔPSNR dB | PSNR improved/worsened | Mean ΔSSIM | SSIM improved/worsened |
| --- | ---: | ---: | ---: | ---: |
| Adaptive − fixed | +0.9124 | 14/1 | +0.02645 | 14/1 |
| Bilateral − adaptive | −0.0279 | 2/13 | +0.05482 | 15/0 |
| Reverse − standard | +1.7417 | 13/2 | +0.04254 | 13/2 |

No ties occurred (tolerance 1e-12). In the Phase 6 run, bilateral filtering cost
2.483 ms on average, raising runtime from 4.546 to 7.028 ms. Timing runs differ;
small fluctuations are not a stable speed advantage.

All 15 LOL images selected Gamma's **0.4 lower bound**, while CLAHE clips ranged
1.645533–1.950190. These comparisons cannot isolate Gamma adaptivity from the
different fixed strengths.

Benchmark examples are lexicographic positions 0,7,14: 1.png,547.png,79.png.
Ablation examples use best/median/worst adaptive-minus-fixed SSIM change:
111.png,778.png,179.png. They include a regression. On 111.png the standard
hybrid remains dark (mean Y 81.99 vs reference 149.25); 179.png overshoots
brightness (85.44 vs 71.17) and retains muted colors. Dark-region grain remains.
Distinct banding or systematic fine-detail loss was not conclusively isolated.
Poor results were not hidden.

## 7. Limitations

Only 15 held-out pairs are used, with related scenes and residual registration
differences. Heuristic bounds/global statistics do not guarantee correct local
brightness or color, and every LOL Gamma value hits its lower bound.
Noise, clipping, halos and color artifacts remain; bilateral filtering may
smooth texture and does not denoise chroma. Luma SSR/MSR can retain dark exposure.
LIME is simplified; inverted DCP uses a heuristic low-light/haze connection.

RGB Gaussian SSIM is not directly comparable to Y-channel/uniform-window
protocols. Higher entropy/brightness is not necessarily better quality.
No significance test, scientific novelty or general superiority is claimed.

### Exact delivery contents and exclusions

Included root files: main.py, methods.py, evaluation.py, app.py, requirements.txt, README.md.
Phase 8 creates app.py and updates requirements.txt/README.md. main.py, methods.py,
evaluation.py, all input images and every recorded result remain byte-identical.

Included data files (CC0, attributed in Section 3):
data/night_street.jpg, data/dark_interior.jpg, data/mixed_sunlight.jpg.

Included results, copied byte-for-byte:

- results/results.csv (17 records)
- results/advanced_results.csv (18 records)
- results/hybrid_results.csv (24 records)
- results/benchmark_results.csv (180 records)
- results/benchmark_summary.csv (12 records)
- results/ablation_results.csv (144 typed records)
- results/identity.png, results/gamma.png, results/clahe.png, results/retinex.png
- results/comparison.png, results/parameters.png
- results/advanced_comparison.png, results/hybrid_comparison.png

The eight included PNGs are derived only from the three attributed CC0 samples.
All six CSVs preserve genuine recorded values, parameters, software versions,
input hashes and available timing samples. The ablation CSV includes 90
measurements, six summaries, 45 paired differences and three paired summaries.

Excluded from the working project:

- .reference/ in full: downloaded third-party repository, samples/outputs,
  verification helper, Python base and package tools; unnecessary for delivery.
- .venv/ in full: local installed environment; recreate externally instead.
- .gitignore: local exclusions file, outside the requested submission allowlist.
- data/LOL/ in full: high/ and low/ each contain
  1.png, 22.png, 23.png, 55.png, 79.png, 111.png, 146.png, 179.png,
  493.png, 547.png, 665.png, 669.png, 748.png, 778.png, 780.png;
  these 30 images have unresolved redistribution terms.
- results/benchmark_comparison.png and results/ablation_comparison.png:
  derivatives of those LOL images, also withheld.
- All bytecode, caches and temporary files: unnecessary generated infrastructure.

No original working files were modified or deleted. No ZIP, PDF, final report,
presentation or new algorithm module was created. Full image-based
benchmark reproducibility requires independent, appropriately permitted access
to the exact LOL split; the submission does not silently replace missing data.

## 8. References

1. Chen Wei, Wenjing Wang, Wenhan Yang and Jiaying Liu. *Deep Retinex
   Decomposition for Low-Light Enhancement*. BMVC, 2018.
   [Paper](https://arxiv.org/abs/1808.04560) ·
   [Official dataset](https://daooshee.github.io/BMVC2018website/).
2. D. J. Jobson, Z. Rahman and G. A. Woodell. *A Multiscale Retinex for Bridging
   the Gap Between Color Images and the Human Observation of Scenes*. IEEE TIP
   6(7), 965–976, 1997. DOI: 10.1109/83.597272.
   [Paper](https://ntrs.nasa.gov/api/citations/19990005051/downloads/19990005051.pdf).
3. Xiaojie Guo, Yu Li and Haibin Ling. *LIME: Low-Light Image Enhancement via
   Illumination Map Estimation*. IEEE TIP 26(2), 982–993, 2017.
   [Author's page](https://sites.google.com/view/xjguo/lime);
   [2016 precursor](https://arxiv.org/html/1605.05034).
4. Kaiming He, Jian Sun and Xiaoou Tang. *Single Image Haze Removal Using Dark
   Channel Prior*. CVPR, 2009.
   [Paper](https://people.csail.mit.edu/kaiming/publications/cvpr09.pdf).
5. Kaiming He, Jian Sun and Xiaoou Tang. *Guided Image Filtering*. ECCV, 2010.
   [Paper](https://people.csail.mit.edu/kaiming/publications/eccv10guidedfilter.pdf).
6. [OpenCV equalization/CLAHE](https://docs.opencv.org/4.x/d5/daf/tutorial_py_histogram_equalization.html),
   [color conversions](https://docs.opencv.org/4.x/de/d25/imgproc_color_conversions.html),
   [filtering](https://docs.opencv.org/4.x/d4/d86/group__imgproc__filter.html);
   [scikit-image 0.25.2 metrics](https://scikit-image.org/docs/0.25.x/api/skimage.metrics.html).
7. Inspected [reference repository](https://github.com/jorgedoiany/low-light-image-enhancement),
   commit 7bf223ef65c69094fb7dd2938dddd1c77701e912 (2026-10-28).
   Its LICENSE is empty despite a README MIT claim. No upstream source, sample
   or output was copied into this project; standard algorithms were implemented
   independently. Do not describe this as an MIT-licensed derivative, or reuse
   upstream code later without clarifying its license.

