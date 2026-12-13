"""Run classical/advanced/hybrid experiments or the frozen paired LOL benchmark."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
from statistics import median
from time import perf_counter_ns

import cv2
import numpy as np

from evaluation import (LOL_TEST_SHA256, image_statistics, measure_hybrid,
                        ablation_analysis, reference_metrics, summarize_benchmark,
                        validate_output, write_results)
from methods import (identity, gamma_correction, clahe_luminance, retinex_ssr,
                     histogram_equalization, logarithmic_transform, retinex_luminance,
                     retinex_msr, lime_inspired, inverted_dcp, hybrid_enhancement)

ROOT = Path(__file__).resolve().parent
BENCHMARK_METHODS_SHA256 = "3440b1c3728f10aed4c024e198480d1c35302d7e0c83fd49e1ba60ba74db9387"


def read_image(path):
    # imdecode supports Windows paths containing non-ASCII characters.
    image = cv2.imdecode(np.frombuffer(path.read_bytes(), np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"Cannot decode image: {path}")
    return image


def save_image(path, image):
    ok, encoded = cv2.imencode(".png", image)
    if not ok:
        raise OSError(f"Cannot encode image: {path}")
    temporary = path.with_suffix(".tmp")
    try:
        temporary.write_bytes(encoded.tobytes())
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    decoded = read_image(path)
    if not np.array_equal(decoded, image):
        raise OSError(f"PNG round-trip verification failed: {path}")


def comparison_grid(images, cols=2, panel_width=None):
    panels = []
    for title, image in images:
        if panel_width is not None:
            height = max(1, round(image.shape[0] * panel_width / image.shape[1]))
            image = cv2.resize(image, (panel_width, height), interpolation=cv2.INTER_AREA)
        panel = cv2.copyMakeBorder(image, 48, 0, 0, 0, cv2.BORDER_CONSTANT)
        text_width = cv2.getTextSize(title, cv2.FONT_HERSHEY_SIMPLEX, 1, 1)[0][0]
        scale = min(0.7, max(0.1, (image.shape[1] - 24) / max(text_width, 1)))
        cv2.putText(panel, title, (12, 31), cv2.FONT_HERSHEY_SIMPLEX,
                    scale, (255, 255, 255), 1, cv2.LINE_AA)
        panels.append(panel)
    while len(panels) % cols:
        panels.append(np.zeros_like(panels[0]))
    return np.vstack([np.hstack(panels[i:i + cols]) for i in range(0, len(panels), cols)])


def run_advanced(args):
    paths = args.inputs or [ROOT / "data" / name for name in
                           ("night_street.jpg", "dark_interior.jpg", "mixed_sunlight.jpg")]
    if not args.inputs and args.input != ROOT / "data" / "night_street.jpg":
        paths = [args.input]
    jobs = [
        ("identity", identity, {}),
        ("ssr_phase1", retinex_ssr, {"sigma": args.sigma}),
        ("ssr_luminance", retinex_luminance, {"sigma": args.sigma}),
        ("msr_luminance", retinex_msr, {"sigmas": [15.0, 80.0, 250.0]}),
        ("lime_inspired", lime_inspired, {"sigma": 3.0, "gamma": 0.7, "floor": 0.05}),
        ("inverted_dcp", inverted_dcp, {
            "patch_size": 15, "omega": 0.95, "top_fraction": 0.001,
            "transmission_floor": 0.1, "radius": 20, "epsilon": 0.001,
        }),
    ]
    records, panels, failures = [], [], []
    stamp = datetime.now(timezone.utc).isoformat()
    args.outdir.mkdir(parents=True, exist_ok=True)
    for path in paths:
        image = read_image(path)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        for name, function, parameters in jobs:
            record = {
                "run_utc": stamp, "input": path.name, "input_sha256": digest,
                "width": image.shape[1], "height": image.shape[0],
                "preprocessing": "decode BGR uint8; native resolution; no exposure changes",
                "method": name, "parameters": json.dumps(parameters, sort_keys=True),
                "status": "ok", "error": "", "runtime_ms": "", "runtime_samples_ms": "[]",
                "repeats": args.repeats, "warmup_runs": 1, "threads": 1,
                "python": platform.python_version(), "numpy": np.__version__,
                "opencv": cv2.__version__, "platform": platform.platform(),
                "mean_luma": "", "std_luma": "", "entropy_bits": "", "chroma_rms_change": "",
                "black_pixel_fraction": "", "white_pixel_fraction": "",
                "reference": "", "psnr_db": "", "ssim": "",
                "evaluation_status": "not calculated: no genuine aligned reference",
            }
            timings = []
            try:
                with np.errstate(divide="raise", invalid="raise", over="raise"):
                    validate_output(function(image, **parameters), image.shape)
                    for _ in range(args.repeats):
                        start = perf_counter_ns()
                        output = function(image, **parameters)
                        timings.append((perf_counter_ns() - start) / 1_000_000)
                        validate_output(output, image.shape)
                record.update(image_statistics(output, image))
                record["runtime_ms"] = f"{median(timings):.6f}"
                record["black_pixel_fraction"] = float(np.mean(np.all(output == 0, axis=2)))
                record["white_pixel_fraction"] = float(np.mean(np.all(output == 255, axis=2)))
            except (ValueError, FloatingPointError, cv2.error) as error:
                record.update(status="failed", error=f"{type(error).__name__}: {error}")
                failures.append(f"{path.name}/{name}")
                output = np.zeros_like(image)
            record["runtime_samples_ms"] = json.dumps(timings)
            records.append(record)
            # Letterbox only the display; statistics use the native-size output.
            cell = np.zeros((480, 300, 3), np.uint8)
            scale = min(300 / output.shape[1], 480 / output.shape[0])
            width, height = max(1, round(output.shape[1] * scale)), max(1, round(output.shape[0] * scale))
            display = cv2.resize(output, (width, height), interpolation=cv2.INTER_AREA)
            x, y = (300 - width) // 2, (480 - height) // 2
            cell[y:y + height, x:x + width] = display
            label = f"{path.stem}: {name}" if record["status"] == "ok" else f"FAILED: {path.stem}/{name}"
            panels.append((label, cell))
            print(f"{path.name}/{name}: {record['status']} {record['runtime_ms']} ms", flush=True)
    save_image(args.outdir / "advanced_comparison.png", comparison_grid(panels, cols=len(jobs)))
    write_results(args.outdir / "advanced_results.csv", records)
    if failures:
        raise SystemExit(f"Failed methods recorded in CSV and comparison: {', '.join(failures)}")
    print(f"Verified {len(records)} advanced rows; saved advanced comparison and CSV")


def run_hybrid(args):
    paths = args.inputs or [ROOT / "data" / name for name in
                           ("night_street.jpg", "dark_interior.jpg", "mixed_sunlight.jpg")]
    if not args.inputs and args.input != ROOT / "data" / "night_street.jpg":
        paths = [args.input]
    configurations = [
        ("original", "Original"), ("fixed_gamma", "Fixed gamma L*"),
        ("fixed_clahe", "Fixed CLAHE L*"), ("fixed_hybrid", "Fixed G + C"),
        ("adaptive_gamma", "Adaptive gamma"), ("adaptive_hybrid", "Adaptive G + C"),
        ("reverse_hybrid", "Adaptive C + G"), ("denoised_hybrid", "Adaptive G + C + bilateral"),
    ]
    records, panels, failures = [], [], []
    args.outdir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).isoformat()
    for path in paths:
        image = read_image(path)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        for configuration, title in configurations:
            record = {
                "run_utc": stamp, "input": path.name, "input_sha256": digest,
                "width": image.shape[1], "height": image.shape[0],
                "configuration": configuration, "parameters": "{}",
                "gamma_convention": "direct_power", "selected_gamma": "",
                "gamma_raw": "", "input_mean_lab_l": "", "input_std_lab_l": "",
                "clip_limit": "", "tile_grid": "", "denoising_enabled": "",
                "skip_reason": "", "status": "ok", "error": "",
                "runtime_ms": "", "runtime_samples_ms": "[]", "repeats": args.repeats,
                "warmup_runs": 1, "threads": 1, "python": platform.python_version(),
                "numpy": np.__version__, "opencv": cv2.__version__, "platform": platform.platform(),
                "mean_luma": "", "std_luma": "", "entropy_bits": "", "chroma_rms_change": "",
                "reference": "", "psnr_db": "", "ssim": "",
                "evaluation_status": "not calculated: no genuine aligned reference",
            }
            try:
                output, parameters, samples = measure_hybrid(
                    hybrid_enhancement, image, args.repeats, configuration=configuration,
                    bilateral_d=args.bilateral_d, bilateral_sigma_color=args.bilateral_sigma_color,
                    bilateral_sigma_space=args.bilateral_sigma_space,
                )
                record.update(image_statistics(output, image))
                record["parameters"] = json.dumps(parameters, sort_keys=True)
                for column, key in (("selected_gamma", "gamma"), ("gamma_raw", "gamma_raw"),
                                    ("input_mean_lab_l", "input_mean_lab_l"),
                                    ("input_std_lab_l", "input_std_lab_l"),
                                    ("clip_limit", "clip_limit"), ("skip_reason", "skip_reason"),
                                    ("denoising_enabled", "denoising_enabled")):
                    record[column] = parameters[key] if parameters[key] is not None else ""
                record["tile_grid"] = json.dumps(parameters["tile_grid"]) if parameters["tile_grid"] else ""
                record["runtime_ms"] = f"{median(samples):.6f}"
                record["runtime_samples_ms"] = json.dumps(samples)
            except (ValueError, FloatingPointError, cv2.error) as error:
                record.update(status="failed", error=f"{type(error).__name__}: {error}")
                failures.append(f"{path.name}/{configuration}")
                output = np.zeros_like(image)
            records.append(record)
            cell = np.zeros((480, 300, 3), np.uint8)
            scale = min(300 / output.shape[1], 480 / output.shape[0])
            width, height = max(1, round(output.shape[1] * scale)), max(1, round(output.shape[0] * scale))
            x, y = (300 - width) // 2, (480 - height) // 2
            cell[y:y + height, x:x + width] = cv2.resize(output, (width, height), interpolation=cv2.INTER_AREA)
            label = f"{path.stem}: {title}" if record["status"] == "ok" else f"FAILED: {title}"
            panels.append((label, cell))
            print(f"{path.name}/{configuration}: {record['status']} {record['runtime_ms']} ms", flush=True)
    save_image(args.outdir / "hybrid_comparison.png", comparison_grid(panels, cols=len(configurations)))
    write_results(args.outdir / "hybrid_results.csv", records)
    if failures:
        raise SystemExit(f"Failed hybrid configurations recorded: {', '.join(failures)}")
    print(f"Verified {len(records)} hybrid rows; saved hybrid comparison and CSV")


def load_lol_pairs(root):
    """Accept only the unchanged official LOL-v1 eval15 release verified locally."""
    actual = {path.relative_to(root).as_posix() for path in root.rglob("*.png")}
    if actual != set(LOL_TEST_SHA256):
        raise ValueError("LOL eval15 must contain exactly the 30 verified low/high PNGs")
    for relative, expected in LOL_TEST_SHA256.items():
        if hashlib.sha256((root / relative).read_bytes()).hexdigest() != expected:
            raise ValueError(f"LOL integrity check failed: {relative}")
    pairs = []
    for name in sorted(path.name for path in (root / "low").glob("*.png")):
        low, reference = read_image(root / "low" / name), read_image(root / "high" / name)
        if low.shape != (400, 600, 3) or reference.shape != low.shape:
            raise ValueError(f"Invalid LOL pair dimensions: {name}")
        if np.array_equal(low, reference):
            raise ValueError(f"Low image duplicates reference: {name}")
        pairs.append((name, low, reference))
    return pairs


def benchmark_jobs():
    """Frozen accepted configurations; no reference-dependent tuning."""
    return [
        ("original", identity, {}),
        ("he_lab", histogram_equalization, {"color_space": "lab"}),
        ("gamma_bgr", gamma_correction, {"gamma": 2.2}),
        ("clahe_lab", clahe_luminance, {"clip_limit": 2.0, "tiles": 8}),
        ("log_bgr", logarithmic_transform, {"strength": 9.0}),
        ("ssr_luminance", retinex_luminance, {"sigma": 30.0}),
        ("msr_luminance", retinex_msr, {"sigmas": [15.0, 80.0, 250.0]}),
        ("lime_inspired", lime_inspired, {"sigma": 3.0, "gamma": 0.7, "floor": 0.05}),
        ("inverted_dcp", inverted_dcp, {"patch_size": 15, "omega": 0.95,
            "top_fraction": 0.001, "transmission_floor": 0.1, "radius": 20, "epsilon": 0.001}),
        ("fixed_hybrid", hybrid_enhancement, {"configuration": "fixed_hybrid"}),
        ("adaptive_hybrid", hybrid_enhancement, {"configuration": "adaptive_hybrid"}),
        ("denoised_hybrid", hybrid_enhancement, {"configuration": "denoised_hybrid",
            "bilateral_d": 5, "bilateral_sigma_color": 15.0, "bilateral_sigma_space": 3.0}),
    ]


def run_benchmark(args):
    import os
    import skimage
    import scipy

    methods_hash = hashlib.sha256((ROOT / "methods.py").read_bytes()).hexdigest()
    if methods_hash != BENCHMARK_METHODS_SHA256:
        raise ValueError("Enhancement source changed since protocol freeze; review before benchmarking")
    pairs = load_lol_pairs(args.dataset)
    jobs = benchmark_jobs()
    protocol = {"methods_sha256": methods_hash, "jobs": [
        (name, function.__name__, parameters) for name, function, parameters in jobs],
        "metrics": "RGB uint8/255; Gaussian SSIM 11x11 sigma1.5 population covariance",
        "preprocessing": "native pixels; no resize, crop, alignment warp or brightness matching",
    }
    protocol_hash = hashlib.sha256(json.dumps(protocol, sort_keys=True).encode()).hexdigest()
    cpu = platform.processor()
    if os.name == "nt":
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                            r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
            cpu = winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
    example_names = {pairs[i][0] for i in (0, 7, 14)}
    examples, records, failures = [], [], []
    stamp = datetime.now(timezone.utc).isoformat()
    args.outdir.mkdir(parents=True, exist_ok=True)
    for name, low, reference in pairs:
        example_row = [(f"{name}: Reference", reference)] if name in example_names else []
        for method, function, parameters in jobs:
            record = {
                "run_utc": stamp, "dataset": "LOL-v1 eval15", "input": name,
                "input_sha256": LOL_TEST_SHA256[f"low/{name}"],
                "reference": f"high/{name}", "reference_sha256": LOL_TEST_SHA256[f"high/{name}"],
                "width": low.shape[1], "height": low.shape[0], "method": method,
                "parameters": json.dumps({"requested": parameters, "selected": {}}, sort_keys=True),
                "protocol_sha256": protocol_hash, "methods_sha256": methods_hash,
                "status": "ok", "error": "", "psnr_db": "", "ssim": "",
                "mean_luma": "", "std_luma": "", "entropy_bits": "", "chroma_rms_change": "",
                "runtime_ms": "", "runtime_samples_ms": "[]", "repeats": args.repeats,
                "warmup_runs": 1, "threads": 1, "opencl": False,
                "python": platform.python_version(), "numpy": np.__version__,
                "opencv": cv2.__version__, "skimage": skimage.__version__, "scipy": scipy.__version__,
                "cpu": cpu, "logical_processors": os.cpu_count(), "platform": platform.platform(),
            }
            samples, selected = [], {}
            try:
                with np.errstate(divide="raise", invalid="raise", over="raise"):
                    for iteration in range(args.repeats + 1):
                        start = perf_counter_ns()
                        result = function(low, **parameters)
                        elapsed = (perf_counter_ns() - start) / 1_000_000
                        output, actual = result if isinstance(result, tuple) else (result, {})
                        validate_output(output, low.shape)
                        if iteration == 0:
                            selected = actual
                        else:
                            if actual != selected:
                                raise ValueError("Selected parameters changed across repeated calls")
                            samples.append(elapsed)
                record["parameters"] = json.dumps({"requested": parameters, "selected": selected}, sort_keys=True)
                record.update(image_statistics(output, low))
                record.update(reference_metrics(reference, output))
                record["runtime_ms"] = f"{median(samples):.6f}"
            except (ValueError, FloatingPointError, cv2.error) as error:
                record.update(status="failed", error=f"{type(error).__name__}: {error}")
                failures.append(f"{name}/{method}")
                output = np.zeros_like(low)
            record["runtime_samples_ms"] = json.dumps(samples)
            records.append(record)
            if example_row:
                label = f"{name}: {method}" if record["status"] == "ok" else f"{name}: FAILED {method}"
                example_row.append((label, output))
            print(f"{name}/{method}: {record['status']} PSNR={record['psnr_db']} SSIM={record['ssim']}", flush=True)
        examples.extend(example_row)
    save_image(args.outdir / "benchmark_comparison.png",
               comparison_grid(examples, cols=len(jobs) + 1, panel_width=240))
    write_results(args.outdir / "benchmark_results.csv", records)
    write_results(args.outdir / "benchmark_summary.csv", summarize_benchmark(records))
    if failures:
        raise SystemExit(f"Benchmark failures retained in CSV: {', '.join(failures)}")
    print(f"Verified {len(pairs)} genuine pairs; evaluated {len(records)} image/method combinations")


def run_ablation(args):
    import skimage
    import scipy

    if hashlib.sha256((ROOT / "methods.py").read_bytes()).hexdigest() != BENCHMARK_METHODS_SHA256:
        raise ValueError("Enhancement source changed since Phase 4/5 freeze")
    pairs = load_lol_pairs(args.dataset)
    configurations = ["original", "fixed_hybrid", "adaptive_gamma", "adaptive_hybrid",
                      "reverse_hybrid", "denoised_hybrid"]
    measurements, failures = [], []
    stamp = datetime.now(timezone.utc).isoformat()
    for name, low, reference in pairs:
        for configuration in configurations:
            row = {
                "record_type": "measurement", "run_utc": stamp, "input": name,
                "method": configuration, "status": "ok", "error": "",
                "dataset": "LOL-v1 eval15", "input_sha256": LOL_TEST_SHA256[f"low/{name}"],
                "reference": f"high/{name}", "reference_sha256": LOL_TEST_SHA256[f"high/{name}"],
                "methods_sha256": BENCHMARK_METHODS_SHA256, "width": low.shape[1],
                "height": low.shape[0], "parameters": "{}", "selected_gamma": "",
                "clip_limit": "", "tile_grid": "", "denoising_enabled": "",
                "psnr_db": "", "ssim": "", "mean_luma": "", "std_luma": "",
                "entropy_bits": "", "chroma_rms_change": "", "reference_mean_luma": "",
                "reference_chroma_rms": "",
                "runtime_ms": "", "runtime_samples_ms": "[]", "repeats": args.repeats,
                "warmup_runs": 1, "threads": 1, "opencl": False,
                "python": platform.python_version(), "numpy": np.__version__,
                "opencv": cv2.__version__, "skimage": skimage.__version__, "scipy": scipy.__version__,
                "platform": platform.platform(), "visual_role": "",
            }
            try:
                output, parameters, samples = measure_hybrid(
                    hybrid_enhancement, low, args.repeats, configuration=configuration)
                row.update(image_statistics(output, low))
                row.update(reference_metrics(reference, output))
                row["reference_mean_luma"] = image_statistics(reference, reference)["mean_luma"]
                row["reference_chroma_rms"] = image_statistics(output, reference)["chroma_rms_change"]
                row["parameters"] = json.dumps(parameters, sort_keys=True)
                row["selected_gamma"] = parameters["gamma"] if parameters["gamma"] is not None else ""
                row["clip_limit"] = parameters["clip_limit"] if parameters["clip_limit"] is not None else ""
                row["tile_grid"] = json.dumps(parameters["tile_grid"]) if parameters["tile_grid"] else ""
                row["denoising_enabled"] = parameters["denoising_enabled"]
                row["runtime_ms"] = f"{median(samples):.6f}"
                row["runtime_samples_ms"] = json.dumps(samples)
            except (ValueError, FloatingPointError, cv2.error) as error:
                row.update(status="failed", error=f"{type(error).__name__}: {error}")
                failures.append(f"{name}/{configuration}")
            measurements.append(row)
            print(f"{name}/{configuration}: {row['status']} PSNR={row['psnr_db']} SSIM={row['ssim']}", flush=True)
    args.outdir.mkdir(parents=True, exist_ok=True)
    if failures:
        write_results(args.outdir / "ablation_results.csv", measurements)
        raise SystemExit(f"Incomplete ablation; failure rows retained: {', '.join(failures)}")
    analysis = ablation_analysis(measurements)
    roles = {name: role for role, name in analysis["selected"].items()}
    for row in measurements:
        row["visual_role"] = roles.get(row["input"], "")
    records = measurements + analysis["summaries"] + analysis["differences"] + analysis["paired_summaries"]
    fields = list(dict.fromkeys(key for row in records for key in row))
    write_results(args.outdir / "ablation_results.csv",
                  [{key: row.get(key, "") for key in fields} for row in records])
    pair_lookup = {name: (low, reference) for name, low, reference in pairs}
    panels = []
    for role, name in analysis["selected"].items():
        low, reference = pair_lookup[name]
        prefix = f"{role} {name}"
        panels.extend([(f"{prefix}: Low", low), (f"{prefix}: Reference", reference)])
        for configuration in ("fixed_hybrid", "adaptive_hybrid", "reverse_hybrid", "denoised_hybrid"):
            output, _ = hybrid_enhancement(low, configuration=configuration)
            validate_output(output, low.shape)
            panels.append((f"{prefix}: {configuration}", output))
    save_image(args.outdir / "ablation_comparison.png", comparison_grid(panels, cols=6))
    print(f"Verified {len(measurements)} measurements and {len(records)} CSV records; selected {analysis['selected']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--advanced", action="store_true", help="Run only Phase 3; preserve Phase 2 outputs")
    parser.add_argument("--hybrid", action="store_true", help="Run only Phase 4; preserve previous outputs")
    parser.add_argument("--benchmark", action="store_true", help="Run frozen Phase 5 LOL evaluation only")
    parser.add_argument("--ablation", action="store_true", help="Run Phase 6 paired hybrid analysis only")
    parser.add_argument("--dataset", type=Path, default=ROOT / "data" / "LOL" / "eval15")
    parser.add_argument("--inputs", nargs="+", type=Path, help="Advanced/hybrid input paths; default: three documented samples")
    parser.add_argument("--input", type=Path, default=ROOT / "data" / "night_street.jpg")
    parser.add_argument("--outdir", type=Path, default=ROOT / "results")
    parser.add_argument("--gamma", type=float, default=2.2)
    parser.add_argument("--clip-limit", type=float, default=2.0)
    parser.add_argument("--tiles", type=int, default=8)
    parser.add_argument("--sigma", type=float, default=30.0)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--bilateral-d", type=int, default=5)
    parser.add_argument("--bilateral-sigma-color", type=float, default=15.0)
    parser.add_argument("--bilateral-sigma-space", type=float, default=3.0)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be >= 1")
    if any(not np.isfinite(x) or x <= 0 for x in
           (args.gamma, args.clip_limit, args.sigma)) or args.tiles < 1:
        parser.error("gamma, clip-limit, sigma must be finite and positive; tiles >= 1")

    if sum((args.advanced, args.hybrid, args.benchmark, args.ablation)) > 1:
        parser.error("choose only one experiment mode")
    if args.benchmark or args.ablation:
        if (args.inputs or args.input != ROOT / "data" / "night_street.jpg"
                or (args.gamma, args.clip_limit, args.tiles, args.sigma,
                    args.bilateral_d, args.bilateral_sigma_color, args.bilateral_sigma_space)
                != (2.2, 2.0, 8, 30.0, 5, 15.0, 3.0)):
            parser.error("paired experiments use frozen methods and all 15 pairs; use --dataset/--repeats only")
        cv2.setNumThreads(1)
        cv2.ocl.setUseOpenCL(False)
        if args.ablation:
            run_ablation(args)
        else:
            run_benchmark(args)
        return
    if args.inputs and not (args.advanced or args.hybrid):
        parser.error("--inputs requires --advanced or --hybrid")
    if args.hybrid:
        if (args.bilateral_d < 1 or args.bilateral_d % 2 != 1
                or any(not np.isfinite(v) or v <= 0 for v in
                       (args.bilateral_sigma_color, args.bilateral_sigma_space))):
            parser.error("bilateral diameter must be positive/odd and sigmas finite/positive")
        cv2.setNumThreads(1)
        cv2.ocl.setUseOpenCL(False)
        run_hybrid(args)
        return
    if args.advanced:
        cv2.setNumThreads(1)
        cv2.ocl.setUseOpenCL(False)
        run_advanced(args)
        return

    image = read_image(args.input)
    if min(image.shape[:2]) < 16:
        parser.error("input must be at least 16 x 16 pixels")
    cv2.setNumThreads(1)
    cv2.ocl.setUseOpenCL(False)
    jobs = [
        ("identity", "Identity (original)", identity, {}),
        ("gamma", f"Gamma = {args.gamma:g}", gamma_correction, {"gamma": args.gamma}),
        ("clahe", f"CLAHE L*: clip {args.clip_limit:g}, {args.tiles}x{args.tiles}",
         clahe_luminance, {"clip_limit": args.clip_limit, "tiles": args.tiles}),
        ("retinex", f"SSR Phase 1: sigma {args.sigma:g}", retinex_ssr, {"sigma": args.sigma}),
        ("he_lab", "HE: Lab L*", histogram_equalization, {"color_space": "lab"}),
        ("he_rgb", "HE: RGB channels", histogram_equalization, {"color_space": "rgb"}),
        ("log", "Log: strength 9", logarithmic_transform, {"strength": 9.0}),
        ("retinex_luminance", f"SSR luma anchored: sigma {args.sigma:g}",
         retinex_luminance, {"sigma": args.sigma}),
    ]
    parameter_jobs = [
        (f"gamma_power_{power:g}", f"Gamma: direct power {power:g}",
         gamma_correction, {"gamma": 1.0 / power}) for power in (0.4, 0.5, 0.7)
    ]
    parameter_jobs += [
        (f"clahe_clip_{clip:g}_tiles_{tiles}", f"CLAHE: clip {clip:g}, {tiles}x{tiles}",
         clahe_luminance, {"clip_limit": clip, "tiles": tiles})
        for tiles in (8, 16) for clip in (2.0, 3.0, 4.0)
    ]
    classical_names = {job[0] for job in jobs}
    args.outdir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).isoformat()
    digest = hashlib.sha256(args.input.read_bytes()).hexdigest()
    records, images, parameter_images = [], [], []
    for name, title, function, parameters in jobs + parameter_jobs:
        function(image, **parameters)  # One unmeasured warm-up per method.
        timings = []
        for _ in range(args.repeats):
            start = perf_counter_ns()
            output = function(image, **parameters)
            timings.append((perf_counter_ns() - start) / 1_000_000)
        if (output.shape != image.shape or output.dtype != np.uint8
                or not np.isfinite(output).all()):
            raise ValueError(f"Invalid output from {name}")
        if name in {"identity", "gamma", "clahe", "retinex"}:
            save_image(args.outdir / f"{name}.png", output)
        if name in classical_names:
            images.append((title, output))
        else:
            parameter_images.append((title, output))
        elapsed = median(timings)
        records.append({
            "run_utc": stamp, "input": args.input.name, "input_sha256": digest,
            "width": image.shape[1], "height": image.shape[0], "method": name,
            "experiment": "classical" if name in classical_names else "parameter",
            "parameters": json.dumps(parameters, sort_keys=True),
            "direct_power": 1.0 / parameters["gamma"] if "gamma" in parameters else "",
            "runtime_ms": f"{elapsed:.6f}",
            "runtime_samples_ms": json.dumps(timings), "repeats": args.repeats,
            "warmup_runs": 1, "threads": 1, "python": platform.python_version(),
            "numpy": np.__version__, "opencv": cv2.__version__,
            "platform": platform.platform(),
            "reference": "", "psnr_db": "", "ssim": "",
            "evaluation_status": "not calculated: no genuine aligned reference",
            **image_statistics(output, image),
        })
        print(f"{name}: {elapsed:.3f} ms (median of {args.repeats})")
    save_image(args.outdir / "comparison.png", comparison_grid(images, cols=4))
    save_image(args.outdir / "parameters.png", comparison_grid(parameter_images, cols=3, panel_width=300))
    write_results(args.outdir / "results.csv", records)
    print(f"Verified 6 PNGs; wrote {len(records)} CSV rows to {args.outdir.resolve()}")


if __name__ == "__main__":
    main()
