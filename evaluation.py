"""Descriptive statistics, timing and genuine-pair benchmark metrics."""

import csv
from pathlib import Path
from time import perf_counter_ns

import cv2
import numpy as np


def image_statistics(image, original):
    # These are statistics of gamma-encoded BT.601-style luma, not linear light.
    luma = cv2.cvtColor(image, cv2.COLOR_BGR2YCrCb)[:, :, 0]
    histogram = np.bincount(luma.ravel(), minlength=256)
    probabilities = histogram[histogram > 0] / luma.size
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB).astype(np.float64)
    original_lab = cv2.cvtColor(original, cv2.COLOR_BGR2LAB).astype(np.float64)
    chroma_difference = lab[:, :, 1:] - original_lab[:, :, 1:]
    return {
        "mean_luma": float(luma.mean()),
        "std_luma": float(luma.std()),
        "entropy_bits": float(-np.sum(probabilities * np.log2(probabilities))),
        "chroma_rms_change": float(np.sqrt(np.mean(np.sum(chroma_difference ** 2, axis=2)))),
    }


def write_results(path, records):
    with Path(path).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)


def validate_output(image, expected_shape):
    """Reject invalid method results before statistics or file encoding."""
    if not isinstance(image, np.ndarray) or image.shape != expected_shape:
        raise ValueError("Output dimensions do not match input")
    if not np.isfinite(image).all():
        raise ValueError("Output contains NaN or infinity")
    if image.dtype != np.uint8 or image.min() < 0 or image.max() > 255:
        raise ValueError("Output must contain uint8 pixels in 0..255")


def measure_hybrid(function, image, repeats, **kwargs):
    """Time full configuration calls; validate outside the measured interval."""
    if repeats < 1:
        raise ValueError("repeats must be positive")
    samples = []
    with np.errstate(divide="raise", invalid="raise", over="raise"):
        output, parameters = function(image, **kwargs)
        validate_output(output, image.shape)
        for _ in range(repeats):
            start = perf_counter_ns()
            output, selected = function(image, **kwargs)
            samples.append((perf_counter_ns() - start) / 1_000_000)
            validate_output(output, image.shape)
            if selected != parameters:
                raise ValueError("Selected parameters changed between repeated calls")
    return output, parameters, samples


# SHA-256 of the 30 PNGs extracted from the authors' original LOL archive.
LOL_TEST_SHA256 = {
    "high/1.png": "e47ae1d4a84c19cabdc1092a4bab1f8c99f7909e9783ba2930580d7f2cf7a856",
    "high/111.png": "35f002dcc27712b1662e764c75326e7576205ca191440ae31b5ae98d999f530a",
    "high/146.png": "2384b23a21e8e1e552019324a412345a703ce166227b0df8bc5bd3200df2e9ce",
    "high/179.png": "8c65ac7c4398920a47edca40e7a1cf6f4bf0e5c051db96e59045ab2e54d5f2de",
    "high/22.png": "7342c992ede8d4e082c58769373bdbc78d71410bc848e597e56f1ef85270a5e0",
    "high/23.png": "0ae69022f3e425461d9e29c3de17b7266dd489b3fb851f20190fa62f0b108031",
    "high/493.png": "2e48ec4965f096d02c92a0b562c452d728cd0ee2200b78076b7a15eaa00daf93",
    "high/547.png": "bb1c9a160338a61d1f49003f045dcd269e53143d7e1a70c2d0956b22f18859de",
    "high/55.png": "e4b4035aad7b2493eb6470b7e26b21d49231c7b4e3dfd8729a747d7e2354d11a",
    "high/665.png": "0811a6a47f00c7c4da1ae1f3b28dd9705e78a0fa966d8d34c56fea067e1f5d02",
    "high/669.png": "2ad42c19775e0e08bcfcd8e11ef05f8306a448c17654cd377438a6e995112534",
    "high/748.png": "76df8a51b327ed2ca0867f9111f1bd6393e890894845689b3700b8adf1588e5e",
    "high/778.png": "4d414e32e8dc885901bbde91bf679db3ae1f6646f13616177c62fa92eeb28077",
    "high/780.png": "67ee66f4900db3d82b834583f49326ac93cb967f9610db60a075ef9c932a7bed",
    "high/79.png": "065fdc7f79a0fcce86b79e169ebd536a7ec98c1912343c5bd4deae99027bb175",
    "low/1.png": "12f3b5d4c3823dbf2503e825944213974248e788726b6f7aebb275b644c76c89",
    "low/111.png": "5f10ef298a617c239e0728610a565416b4503ed40384cc9710e8bbd55f22ef47",
    "low/146.png": "6a955842b2f8dde700487973958ee1f99c43123764d579744b2ff517fac5870e",
    "low/179.png": "57897f167aa7fb5d3dc0759b4406c038023d97a6dd154bb9e5cf28043bdea75c",
    "low/22.png": "7cf9d3f9ac01336c6249afd2ea5389e6bf588df7f27eb3cf5124e6f0394e30b6",
    "low/23.png": "76921fb9387b71a2d2f69ed2895425d401c418ed767dd533d590878caa92d53b",
    "low/493.png": "d196959186cb53980d2138ef13a5dd18840e613c0296c6c7b9a720fde3e0a37d",
    "low/547.png": "cafe00e2a3b0063696ab7aae46148c540797ab029f7374d25c05ad90a9015b38",
    "low/55.png": "ec184979d51b4aaab7d31a788b9c8cda9d9b26620ae16f70905192e1873aa2eb",
    "low/665.png": "a4c456b2d579d06506525eee05376ab7595a995fa01bc45314a917e2ebf78c30",
    "low/669.png": "d89c9566f9c867eec4942e37b3d7c200b72f47877c761e49711702ad9bbb2d05",
    "low/748.png": "325c720df5669e37b9f192bfa9a60add144b82e5e68d9f684c0010a0047b0056",
    "low/778.png": "26667c53ff5d97a794c3bfed729a6fb88ed5298e834787b28a21852853a2e830",
    "low/780.png": "f78aad566110d3c2efc7dc3ebc086043385af27231f44d3b03780becb492e972",
    "low/79.png": "09de3b7526bcddedc8b24317592632f4007c989a79e2ada173424dbbf91f35f2"
}


def reference_metrics(reference_bgr, output_bgr):
    """Full-range RGB PSNR and Gaussian RGB SSIM; inputs must be genuine pairs."""
    from skimage.metrics import structural_similarity

    if (reference_bgr.ndim != 3 or reference_bgr.shape[2] != 3
            or min(reference_bgr.shape[:2]) < 11):
        raise ValueError("Metrics require H x W x 3 images at least 11 x 11")
    validate_output(reference_bgr, reference_bgr.shape)
    validate_output(output_bgr, reference_bgr.shape)
    reference = cv2.cvtColor(reference_bgr, cv2.COLOR_BGR2RGB)
    output = cv2.cvtColor(output_bgr, cv2.COLOR_BGR2RGB)
    difference = reference.astype(np.float64) - output.astype(np.float64)
    mse = float(np.mean(difference ** 2))
    psnr = float("inf") if mse == 0 else float(10 * np.log10(255.0 ** 2 / mse))
    ssim = float(structural_similarity(
        reference, output, data_range=255, channel_axis=2, win_size=11,
        gaussian_weights=True, sigma=1.5, use_sample_covariance=False,
        K1=0.01, K2=0.03,
    ))
    if (not np.isfinite(ssim) or not -1.000000001 <= ssim <= 1.000000001
            or np.isnan(psnr) or psnr < 0 or (not np.isfinite(psnr) and mse != 0)):
        raise ValueError("Invalid reference metric value")
    return {"psnr_db": psnr, "ssim": ssim}


def summarize_benchmark(records):
    """Macro average over successful pairs; sample SD uses ddof=1."""
    summaries = []
    for method in dict.fromkeys(row["method"] for row in records):
        rows = [row for row in records if row["method"] == method]
        successful = [row for row in rows if row["status"] == "ok"]
        summary = {
            "method": method, "n_success": len(successful), "n_failed": len(rows) - len(successful),
            "mean_psnr_db": "", "std_psnr_db": "", "mean_ssim": "", "std_ssim": "",
            "mean_runtime_ms": "", "summary_note": "",
        }
        if successful:
            for column, mean_name, std_name in (
                ("psnr_db", "mean_psnr_db", "std_psnr_db"),
                ("ssim", "mean_ssim", "std_ssim"),
            ):
                values = np.array([float(row[column]) for row in successful])
                if np.isnan(values).any() or np.isneginf(values).any():
                    raise ValueError("Invalid score in benchmark summary")
                if np.isposinf(values).any():
                    if column != "psnr_db":
                        raise ValueError("Infinite SSIM is invalid")
                    summary[mean_name] = float("inf")
                    summary["summary_note"] = "Exact-match infinite PSNR; PSNR SD undefined"
                else:
                    summary[mean_name] = float(values.mean())
                    summary[std_name] = float(values.std(ddof=1)) if len(values) > 1 else ""
            summary["mean_runtime_ms"] = float(np.mean(
                [float(row["runtime_ms"]) for row in successful]
            ))
        summaries.append(summary)
    return summaries


def ablation_analysis(measurements):
    """Descriptive, image-matched comparisons of all frozen LOL ablations."""
    methods = {"original", "fixed_hybrid", "adaptive_gamma", "adaptive_hybrid",
               "reverse_hybrid", "denoised_hybrid"}
    images = {Path(name).name for name in LOL_TEST_SHA256 if name.startswith("low/")}
    expected = {(image, method) for image in images for method in methods}
    lookup = {(row["input"], row["method"]): row for row in measurements}
    if len(lookup) != len(measurements) or set(lookup) != expected:
        raise ValueError("Ablation requires exactly one row per image/configuration: 15 x 6")
    for row in measurements:
        if row["status"] != "ok":
            raise ValueError("Ablation analysis requires all configurations; failed rows cannot be excluded")
        values = [float(row[key]) for key in ("psnr_db", "ssim", "runtime_ms")]
        if not np.isfinite(values).all() or values[0] < 0 or not -1 <= values[1] <= 1 or values[2] <= 0:
            raise ValueError("Invalid measurement in ablation analysis")

    summaries = [{"record_type": "summary", **row} for row in summarize_benchmark(measurements)]
    differences, paired_summaries = [], []
    comparisons = [
        ("adaptive_minus_fixed", "adaptive_hybrid", "fixed_hybrid"),
        ("denoised_minus_adaptive", "denoised_hybrid", "adaptive_hybrid"),
        ("reverse_minus_standard", "reverse_hybrid", "adaptive_hybrid"),
    ]
    for label, method, baseline in comparisons:
        group = []
        for image in sorted(images):
            a, b = lookup[image, method], lookup[image, baseline]
            row = {"record_type": "paired_difference", "input": image,
                   "comparison": label, "method": method, "baseline_method": baseline}
            for metric in ("psnr_db", "ssim", "runtime_ms"):
                row[f"delta_{metric}"] = float(a[metric]) - float(b[metric])
            group.append(row)
        differences.extend(group)
        summary = {"record_type": "paired_summary", "comparison": label,
                   "method": method, "baseline_method": baseline, "n_pairs": len(group)}
        for metric in ("psnr_db", "ssim", "runtime_ms"):
            values = np.array([row[f"delta_{metric}"] for row in group])
            summary[f"mean_delta_{metric}"] = float(values.mean())
            if metric != "runtime_ms":
                summary[f"{metric}_improved"] = int(np.sum(values > 1e-12))
                summary[f"{metric}_worsened"] = int(np.sum(values < -1e-12))
                summary[f"{metric}_tied"] = int(np.sum(np.abs(values) <= 1e-12))
        paired_summaries.append(summary)

    ranked = sorted((row for row in differences if row["comparison"] == "adaptive_minus_fixed"),
                    key=lambda row: (row["delta_ssim"], row["input"]))
    selected = {"strong": ranked[-1]["input"], "moderate": ranked[7]["input"],
                "weakness": ranked[0]["input"]}
    return {"summaries": summaries, "differences": differences,
            "paired_summaries": paired_summaries, "selected": selected}

