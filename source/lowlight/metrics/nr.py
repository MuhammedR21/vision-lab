"""CPU no-reference metrics. Never download models or substitute failed scores."""
from pathlib import Path
import warnings

import cv2
import numpy as np

from .niqe_cpu import niqe_features_score

BASE = Path(__file__).resolve().parent


def validate_image(image):
    if not isinstance(image, np.ndarray) or image.ndim != 3 or image.shape[2] != 3:
        raise ValueError('Expected H x W x 3 BGR image')
    if min(image.shape[:2]) < 1 or not np.isfinite(image).all():
        raise ValueError('Empty or nonfinite image')
    if image.dtype != np.uint8:
        raise ValueError('Expected uint8 BGR values in 0..255; no implicit rescaling')


def read_image(path):
    encoded = np.frombuffer(Path(path).read_bytes(), dtype=np.uint8)
    image = cv2.imdecode(encoded, cv2.IMREAD_UNCHANGED)
    if image is None:
        raise ValueError('Image cannot be decoded')
    # Strict benchmark contract: no implicit alpha stripping, grayscale expansion
    # or 16-bit conversion. Such entries stay in coverage with a failure status.
    validate_image(image)
    return image


def metric_result(function):
    """Keep each metric's failure independent; JSON-safe undefined values."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error', RuntimeWarning)
            value, details = function()
        value = float(value)
        if not np.isfinite(value):
            raise ValueError('Metric returned a nonfinite score')
        return {'value': value, 'status': 'ok', 'error': '', 'details': details}
    except (ValueError, FloatingPointError, RuntimeWarning, np.linalg.LinAlgError, cv2.error) as error:
        return {'value': None, 'status': 'undefined',
                'error': f'{type(error).__name__}: {error}', 'details': {}}


class NoReferenceMetrics:
    def __init__(self, model_root=BASE / 'models'):
        model_root = Path(model_root)
        with np.load(model_root / 'niqe_pris_params.npz', allow_pickle=False) as model:
            self.niqe_model = {key: model[key].copy() for key in model.files}
        self.brisque_model = cv2.quality.QualityBRISQUE_create(
            str(model_root / 'brisque_model_live.yml'),
            str(model_root / 'brisque_range_live.yml'))

    def niqe(self, image):
        def calculate():
            validate_image(image)
            if min(image.shape[:2]) < 192:
                raise ValueError('NIQE protocol requires both dimensions >=192 (96x96 blocks)')
            # BasicSR MATLAB limited-range Y conversion: BGR float32 /255,
            # float64 coefficients, then cast to float32 /255 *255 and round.
            normalized = image.astype(np.float32) / 255.0
            y = np.dot(normalized, [24.966, 128.553, 65.481]) + 16.0
            y = y.astype(np.float32) / 255.0 * 255.0
            y = y.round()
            if np.ptp(y) == 0:
                raise ValueError('Constant Y has undefined natural-scene statistics')
            return niqe_features_score(y, **self.niqe_model)
        return metric_result(calculate)

    def brisque(self, image):
        def calculate():
            validate_image(image)
            if min(image.shape[:2]) < 32:
                raise ValueError('BRISQUE protocol requires both dimensions >=32')
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            if np.ptp(gray) == 0:
                raise ValueError('Constant grayscale has undefined natural-scene statistics')
            features = cv2.quality.QualityBRISQUE_computeFeatures(image)
            if features.shape != (1, 36) or not np.isfinite(features).all():
                raise ValueError('Nonfinite or invalid BRISQUE features')
            return self.brisque_model.compute(image)[0], {'features': 36}
        return metric_result(calculate)

    def evaluate(self, image):
        return {'niqe': self.niqe(image), 'brisque': self.brisque(image)}
