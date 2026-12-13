"""Classical enhancement methods; images are uint8 BGR."""

import cv2
import numpy as np


def identity(image):
    return image.copy()


def gamma_correction(image, gamma=2.2):
    """Use exponent 1/gamma, so gamma > 1 brightens the image."""
    if not np.isfinite(gamma) or gamma <= 0:
        raise ValueError("gamma must be finite and positive")
    levels = np.arange(256, dtype=np.float64) / 255.0
    lookup = np.rint(255.0 * levels ** (1.0 / gamma)).astype(np.uint8)
    return cv2.LUT(image, lookup)


def clahe_luminance(image, clip_limit=2.0, tiles=8):
    """Apply CLAHE to CIELAB L*, keeping a* and b* unchanged before conversion."""
    if not np.isfinite(clip_limit) or clip_limit <= 0 or tiles < 1:
        raise ValueError("clip_limit must be finite and positive; tiles must be >= 1")
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    equalizer = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(tiles, tiles))
    lab[:, :, 0] = equalizer.apply(lab[:, :, 0])
    return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)


def retinex_ssr(image, sigma=30.0):
    """Per-channel log(I+1)-log(G_sigma*(I+1)), then joint min-max display scaling."""
    if not np.isfinite(sigma) or sigma <= 0:
        raise ValueError("sigma must be finite and positive")
    intensity = image.astype(np.float32) + 1.0
    illumination = cv2.GaussianBlur(
        intensity, (0, 0), sigmaX=sigma, sigmaY=sigma,
        borderType=cv2.BORDER_REFLECT_101,
    )
    reflectance = np.log(intensity) - np.log(illumination)
    span = float(np.ptp(reflectance))
    if span < 1e-6:
        return np.zeros_like(image)
    scaled = (reflectance - reflectance.min()) * (255.0 / span)
    return np.rint(np.clip(scaled, 0, 255)).astype(np.uint8)


def histogram_equalization(image, color_space="lab"):
    """Use the same global CDF equalizer on Lab L* or each RGB channel."""
    if color_space == "rgb":
        return cv2.merge([cv2.equalizeHist(channel) for channel in cv2.split(image)])
    if color_space != "lab":
        raise ValueError("color_space must be 'lab' or 'rgb'")
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    lab[:, :, 0] = cv2.equalizeHist(lab[:, :, 0])
    return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)


def logarithmic_transform(image, strength=9.0):
    """Map normalized channels x to log(1 + strength*x)/log(1 + strength)."""
    if not np.isfinite(strength) or strength <= 0:
        raise ValueError("strength must be finite and positive")
    levels = np.arange(256, dtype=np.float64) / 255.0
    lookup = np.rint(255 * np.log1p(strength * levels) / np.log1p(strength))
    return cv2.LUT(image, lookup.astype(np.uint8))


def retinex_luminance(image, sigma=30.0):
    """SSR on encoded luma, with mean illumination anchor and shared RGB gain."""
    if not np.isfinite(sigma) or sigma <= 0:
        raise ValueError("sigma must be finite and positive")
    pixels = image.astype(np.float64)
    luma = 0.114 * pixels[:, :, 0] + 0.587 * pixels[:, :, 1] + 0.299 * pixels[:, :, 2]
    illumination = cv2.GaussianBlur(
        luma + 1.0, (0, 0), sigmaX=sigma, sigmaY=sigma,
        borderType=cv2.BORDER_REFLECT_101,
    )
    log_illumination = np.log(illumination)
    residual = np.log1p(luma) - log_illumination
    target = np.maximum(np.expm1(residual + np.log(illumination.mean())), 0.0)
    gain = target / np.maximum(luma, 1e-6)
    output = pixels * gain[:, :, None]
    return np.rint(np.clip(output, 0, 255)).astype(np.uint8)


def _as_uint8(pixels):
    """Validate floating-point results before clipping or casting can hide errors."""
    if not np.isfinite(pixels).all():
        raise ValueError("Nonfinite intermediate output")
    return np.rint(np.clip(pixels, 0, 255)).astype(np.uint8)


def retinex_msr(image, sigmas=(15.0, 80.0, 250.0)):
    """Equal-weight, three-scale luma MSR with mean-illumination reconstruction."""
    if len(sigmas) != 3 or any(not np.isfinite(s) or s <= 0 for s in sigmas):
        raise ValueError("sigmas must contain three finite positive values")
    pixels = image.astype(np.float64)
    luma = 0.114 * pixels[:, :, 0] + 0.587 * pixels[:, :, 1] + 0.299 * pixels[:, :, 2]
    residual = np.zeros_like(luma)
    anchor = 0.0
    for sigma in sigmas:
        illumination = cv2.GaussianBlur(
            luma + 1.0, (0, 0), sigmaX=sigma, sigmaY=sigma,
            borderType=cv2.BORDER_REFLECT_101,
        )
        residual += (np.log1p(luma) - np.log(illumination)) / 3.0
        anchor += np.log(illumination.mean()) / 3.0
    target = np.maximum(np.expm1(residual + anchor), 0.0)
    gain = target / np.maximum(luma, 1e-6)
    return _as_uint8(pixels * gain[:, :, None])


def lime_inspired(image, sigma=3.0, gamma=0.7, floor=0.05):
    """Max-RGB illumination, Gaussian refinement, fixed power and shared division."""
    if (not np.isfinite(sigma) or sigma <= 0 or not np.isfinite(gamma)
            or not 0 < gamma <= 1 or not np.isfinite(floor) or not 0 < floor <= 1):
        raise ValueError("sigma > 0, 0 < gamma <= 1, 0 < floor <= 1 required")
    pixels = image.astype(np.float64) / 255.0
    illumination = cv2.GaussianBlur(
        pixels.max(axis=2), (0, 0), sigmaX=sigma, sigmaY=sigma,
        borderType=cv2.BORDER_REFLECT_101,
    )
    corrected = np.maximum(np.clip(illumination, 0, 1) ** gamma, floor)
    return _as_uint8(255.0 * pixels / corrected[:, :, None])


def _guided_filter(guide, source, radius, epsilon):
    """Scalar guided filter using normalized box means and reflected borders."""
    size = (2 * radius + 1, 2 * radius + 1)

    def mean(values):
        return cv2.boxFilter(values, -1, size, normalize=True,
                             borderType=cv2.BORDER_REFLECT_101)

    mean_guide, mean_source = mean(guide), mean(source)
    variance = np.maximum(mean(guide * guide) - mean_guide ** 2, 0.0)
    covariance = mean(guide * source) - mean_guide * mean_source
    a = covariance / (variance + epsilon)
    b = mean_source - a * mean_guide
    return mean(a) * guide + mean(b)


def inverted_dcp(image, patch_size=15, omega=0.95, top_fraction=0.001,
                 transmission_floor=0.1, radius=20, epsilon=0.001):
    """Invert, DCP dehaze with scalar guided transmission, then invert back."""
    if (not isinstance(patch_size, int) or patch_size < 1 or patch_size % 2 != 1
            or not isinstance(radius, int) or radius < 0
            or any(not np.isfinite(v) or not 0 < v <= 1
                   for v in (omega, top_fraction, transmission_floor))
            or not np.isfinite(epsilon) or epsilon <= 0):
        raise ValueError("Invalid DCP patch, radius, omega, fraction, floor or epsilon")
    inverted = 1.0 - image.astype(np.float64) / 255.0
    kernel = np.ones((patch_size, patch_size), np.uint8)

    def dark_channel(values):
        return cv2.erode(values.min(axis=2), kernel, borderType=cv2.BORDER_REPLICATE)

    dark = dark_channel(inverted)
    count = max(1, int(np.ceil(dark.size * top_fraction)))
    indices = np.argsort(-dark.ravel(), kind="stable")[:count]
    candidates = inverted.reshape(-1, 3)[indices]
    atmosphere = np.maximum(candidates[np.argmax(candidates.sum(axis=1))], 1e-6)
    coarse = 1.0 - omega * dark_channel(inverted / atmosphere)
    guide = (0.114 * inverted[:, :, 0] + 0.587 * inverted[:, :, 1]
             + 0.299 * inverted[:, :, 2])
    transmission = _guided_filter(guide, coarse, radius, epsilon)
    transmission = np.clip(transmission, transmission_floor, 1.0)
    recovered = (inverted - atmosphere) / transmission[:, :, None] + atmosphere
    return _as_uint8(255.0 * (1.0 - recovered))


def select_adaptive_parameters(luminance):
    """Select a direct-power gamma and mild CLAHE strength from original Lab L*."""
    normalized = luminance.astype(np.float64) / 255.0
    mean = float(normalized.mean())
    contrast = float(normalized.std())
    safe_mean = np.clip(mean, 1e-6, 1.0 - 1e-6)
    raw_gamma = float(np.log(0.5) / np.log(safe_mean))
    return {
        "input_mean_lab_l": mean,
        "input_std_lab_l": contrast,
        "gamma_raw": raw_gamma,
        "gamma": float(np.clip(raw_gamma, 0.4, 1.0)),
        "clip_limit": float(np.clip(2.0 - contrast / 0.30, 1.0, 2.0)),
    }


def hybrid_enhancement(image, configuration="adaptive_hybrid", bilateral_d=5,
                       bilateral_sigma_color=15.0, bilateral_sigma_space=3.0):
    """Return (BGR image, actual parameters) for a controlled Lab-L* ablation."""
    configurations = {"original", "fixed_gamma", "fixed_clahe", "fixed_hybrid",
                      "adaptive_gamma", "adaptive_hybrid", "reverse_hybrid",
                      "denoised_hybrid"}
    if configuration not in configurations:
        raise ValueError(f"Unknown hybrid configuration: {configuration}")
    if (not isinstance(bilateral_d, int) or bilateral_d < 1 or bilateral_d % 2 != 1
            or not np.isfinite(bilateral_sigma_color) or bilateral_sigma_color <= 0
            or not np.isfinite(bilateral_sigma_space) or bilateral_sigma_space <= 0):
        raise ValueError("Bilateral diameter must be positive/odd; sigmas finite/positive")
    parameters = {
        "color_space": "Lab L*", "gamma_convention": "direct_power",
        "input_mean_lab_l": None, "input_std_lab_l": None, "gamma_raw": None,
        "gamma": None, "clip_limit": None, "tile_grid": None,
        "order": "identity", "denoising_enabled": False,
        "bilateral_d": None, "bilateral_sigma_color": None,
        "bilateral_sigma_space": None, "skip_reason": "",
    }
    if configuration == "original":
        return image.copy(), parameters

    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    luminance = lab[:, :, 0]
    selected = select_adaptive_parameters(luminance)
    parameters["input_mean_lab_l"] = selected["input_mean_lab_l"]
    parameters["input_std_lab_l"] = selected["input_std_lab_l"]
    use_gamma = configuration != "fixed_clahe"
    use_clahe = configuration not in {"fixed_gamma", "adaptive_gamma"}
    adaptive = configuration.startswith("adaptive") or configuration in {"reverse_hybrid", "denoised_hybrid"}
    if use_gamma:
        parameters["gamma"] = selected["gamma"] if adaptive else 1.0 / 2.2
        parameters["gamma_raw"] = selected["gamma_raw"] if adaptive else None
    if use_clahe:
        parameters["clip_limit"] = selected["clip_limit"] if adaptive else 2.0
        tiles = max(1, min(8, image.shape[0] // 16, image.shape[1] // 16))
        parameters["tile_grid"] = [tiles, tiles]
    parameters["order"] = ("clahe_gamma" if configuration == "reverse_hybrid" else
                           "gamma_clahe" if use_gamma and use_clahe else
                           "gamma" if use_gamma else "clahe")
    if configuration == "denoised_hybrid":
        parameters.update(denoising_enabled=True, bilateral_d=bilateral_d,
                          bilateral_sigma_color=bilateral_sigma_color,
                          bilateral_sigma_space=bilateral_sigma_space)
    # A constant L* plane contains no recoverable contrast; avoid inventing it.
    if np.ptp(luminance) == 0:
        parameters["skip_reason"] = "constant Lab L*: all enhancement stages bypassed"
        return image.copy(), parameters

    levels = np.arange(256, dtype=np.float64) / 255.0
    for step in parameters["order"].split("_"):
        if step == "gamma":
            lookup = _as_uint8(255.0 * levels ** parameters["gamma"])
            luminance = cv2.LUT(luminance, lookup)
        else:
            clahe = cv2.createCLAHE(clipLimit=parameters["clip_limit"],
                                    tileGridSize=tuple(parameters["tile_grid"]))
            luminance = clahe.apply(luminance)
    if parameters["denoising_enabled"]:
        luminance = cv2.bilateralFilter(
            luminance, bilateral_d, bilateral_sigma_color, bilateral_sigma_space,
            borderType=cv2.BORDER_REFLECT_101,
        )
    lab[:, :, 0] = luminance
    return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR), parameters
