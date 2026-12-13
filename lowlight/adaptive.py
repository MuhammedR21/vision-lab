"""Classical policies defined by policy.json; no reference image is accepted."""
import json
from pathlib import Path
import cv2
import numpy as np
from methods import hybrid_enhancement, select_adaptive_parameters

BASE = Path(__file__).resolve().parent
POLICY = json.loads((BASE / 'policy.json').read_bytes())
CANDIDATES = POLICY['candidates']


def validate_image(image):
    if (not isinstance(image, np.ndarray) or image.dtype != np.uint8
            or image.ndim != 3 or image.shape[2] != 3
            or min(image.shape[:2]) < 16):
        raise ValueError('Expected uint8 BGR HxWx3, both dimensions >=16')


def select(luminance, policy):
    x = luminance.astype(np.float64) / 255
    mean, std = float(x.mean()), float(x.std())
    lo, hi = np.quantile(x, [.05, .95], method='linear')
    b = mean if policy['statistic'] == 'mean' else float(np.clip(x, lo, hi).mean())
    raw = float(np.log(policy['target']) / np.log(np.clip(b, 1e-6, 1-1e-6)))
    p = float(np.clip(raw, policy['lower'], 1))
    q = float(np.clip((.20-std)/.20, 0, 1))
    d = float(np.clip(b/.10, 0, 1)); g = float(np.clip(p/.5, 0, 1))
    alpha = float(np.clip((policy['target']-b)/policy['target'], 0, 1)*np.clip(b/.05, 0, 1))
    return dict(input_mean_lab_l=mean, input_std_lab_l=std, brightness_stat=b,
                gamma_raw=raw, gamma=p, clip_limit=1+q*d*g, alpha=alpha,
                lower=policy['lower'], upper=1., lower_clamped=raw<policy['lower'],
                upper_clamped=raw>1, constant=bool(np.ptp(luminance)==0))


def configs(policy, strengths):
    def make(name, gamma=None, clahe=None, order='gamma_clahe', bilateral=False):
        return dict(id='hybrid-v3.lab-l.'+name, gamma_mode=gamma, clahe_mode=clahe,
                    order=order, bilateral=bilateral, policy=policy, strengths=strengths)
    return [make('original'), make('fixed-p0p4', 'p04'), make('fixed-p0p5', 'p05'),
            make('standalone-clahe', None, 'fixed'),
            make('fixed-gamma-fixed-clahe', 'p05', 'fixed'),
            make('adaptive-gamma-fixed-clahe', 'adaptive', 'fixed'),
            make('fixed-gamma-adaptive-clahe', 'p05', 'adaptive'),
            make('adaptive-gamma-adaptive-clahe', 'adaptive', 'adaptive'),
            make('reverse-adaptive', 'adaptive', 'adaptive', 'clahe_gamma'),
            make('bilateral-adaptive', 'adaptive', 'adaptive', bilateral=True),
            make('legacy-adaptive'),
            make('matched-fixed', 'matched', 'matched'),
            make('matched-adaptive-gamma', 'adaptive', 'matched'),
            make('matched-adaptive-clahe', 'matched', 'adaptive')]


def enhance(image, config):
    validate_image(image)
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB); l = lab[:,:,0]
    chosen = select(l, config['policy'])
    info = {**chosen, 'gamma_applied':None, 'clip_applied':None, 'alpha_applied':None,
            'stages_applied':False, 'skip_reason':'', 'order':config['order'],
            'bilateral':config['bilateral'], 'tile_grid':8}
    if config['id'].endswith('.legacy-adaptive'):
        out, old = hybrid_enhancement(image, 'adaptive_hybrid')
        legacy = select_adaptive_parameters(l)
        info.update(brightness_stat=legacy['input_mean_lab_l'], gamma_raw=legacy['gamma_raw'],
                    gamma=legacy['gamma'], clip_limit=legacy['clip_limit'], alpha=1.,
                    lower=.4, upper=1., lower_clamped=legacy['gamma_raw']<.4,
                    upper_clamped=legacy['gamma_raw']>1, gamma_applied=old['gamma'],
                    clip_applied=old['clip_limit'], alpha_applied=1.,
                    stages_applied=not bool(old['skip_reason']), skip_reason=old['skip_reason'])
        return out, info
    gm, cm = config['gamma_mode'], config['clahe_mode']
    if gm is None and cm is None:
        info['skip_reason']='original input'
        return image.copy(), info
    strengths = config['strengths']
    p = {'p04':.4, 'p05':.5, 'adaptive':chosen['gamma'],
         'matched':strengths['gamma']}.get(gm)
    clip, alpha = None, None
    if cm == 'fixed':clip, alpha = 2., 1.
    elif cm == 'adaptive':clip, alpha = chosen['clip_limit'], chosen['alpha']
    elif cm == 'matched':clip, alpha = strengths['clip_limit'], strengths['alpha']
    info.update(gamma_applied=p, clip_applied=clip, alpha_applied=alpha)
    if chosen['constant']:
        info['skip_reason']='constant Lab L*: all stages bypassed'
        return image.copy(), info
    if (p is None or p==1) and (alpha is None or alpha==0) and not config['bilateral']:
        info['skip_reason']='identity stages bypassed'
        return image.copy(), info
    for step in config['order'].split('_'):
        if step=='gamma' and p is not None:
            lut=np.rint(255*(np.arange(256,dtype=np.float64)/255)**p).astype(np.uint8)
            l=cv2.LUT(l,lut)
        elif step=='clahe' and clip is not None and alpha>0:
            equalized=cv2.createCLAHE(clipLimit=clip,tileGridSize=(8,8)).apply(l)
            l=np.rint((1-alpha)*l.astype(np.float64)+alpha*equalized).astype(np.uint8)
    if config['bilateral']:
        l=cv2.bilateralFilter(l,5,15.,3.,borderType=cv2.BORDER_REFLECT_101)
    info['stages_applied']=True
    lab[:,:,0]=l
    return cv2.cvtColor(lab,cv2.COLOR_LAB2BGR),info
