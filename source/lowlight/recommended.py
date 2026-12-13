"""Conservative interactive-only hybrid; frozen academic policies stay in adaptive.py.

Encoded BT.601 luma gamma + softly blended CLAHE, spatial highlight weighting,
and a common RGB gain bounded by available channel headroom. No learned model,
reference image, percentile stretching, or histogram-based white normalization.
"""
import cv2
import numpy as np
from .adaptive import validate_image

DEFAULT_STRENGTH='light'
STRENGTHS={'light':(.75,8.),'balanced':(1.,14.),'strong':(1.2,20.)}

def enhance(image,strength=DEFAULT_STRENGTH,bilateral=False):
    validate_image(image)
    if strength not in STRENGTHS:raise ValueError('Geçersiz etki düzeyi.')
    factor,max_gain=STRENGTHS[strength]
    rgb=image.astype(np.float32)/255.
    y=rgb[:,:,0]*.114+rgb[:,:,1]*.587+rgb[:,:,2]*.299
    mean,std=float(y.mean()),float(y.std())
    positive=y[y>2/255.]
    median=float(np.median(positive)) if positive.size else 0.
    need=float(np.clip((.55-mean)/.30,0.,1.))
    raw=float(np.log(.38)/np.log(np.clip(median,1e-6,1-1e-6)))
    base=float(np.clip(raw,.30,1.))
    exponent=float(np.clip(1-factor*need*(1-base),.25,1.))
    flat=float(np.clip((.24-std)/.24,0.,1.))
    clip=float(1.3+.5*flat)
    alpha=float(np.clip(need*factor*(.12+.12*flat),0.,.30))
    info=dict(policy_id='interactive-shadow-hybrid-v1',scientific_policy=False,
              strength=strength,input_mean_luma=mean,input_std_luma=std,
              positive_median_luma=median,guard_amount=need,gamma_raw=raw,
              gamma_applied=exponent,clip_applied=clip,alpha_applied=alpha,
              tile_grid=8,bilateral=bool(bilateral),max_gain=max_gain,
              highlight_start=.20,highlight_end=.85,shadow_chroma_full=.08,
              shadow_chroma_floor=.10,stages_applied=False,skip_reason='')
    # A constant image contains no local detail to recover; preserve exact bytes.
    if np.ptp(y)==0 or exponent==1.:
        info['skip_reason']='constant image' if np.ptp(y)==0 else 'already sufficiently bright'
        info.update(gamma_applied=1.,clip_applied=None,alpha_applied=0.)
        return image.copy(),info
    tone=np.power(y,exponent)
    equalized=cv2.createCLAHE(clipLimit=clip,tileGridSize=(8,8)).apply(np.rint(tone*255).astype(np.uint8)).astype(np.float32)/255.
    tone=(1-alpha)*tone+alpha*equalized
    if bilateral:tone=cv2.bilateralFilter(tone,5,15/255.,3.,borderType=cv2.BORDER_REFLECT_101)
    position=np.clip((y-.20)/(.85-.20),0.,1.)
    protection=1-position*position*(3-2*position)
    target=y+protection*np.maximum(tone-y,0.)
    gain=np.minimum(target/np.maximum(y,1e-6),max_gain)
    # No channel can acquire a new 255 value. Existing saturated pixels stay
    # unchanged, so the policy cannot promise to recover already clipped detail.
    peak=rgb.max(axis=2)
    headroom=np.maximum(1.,(254/255.)/np.maximum(peak,1e-6))
    gain=np.maximum(1.,np.minimum(gain,headroom))
    result=rgb*gain[:,:,None]
    # Near-black channel ratios are dominated by quantization/chroma noise.
    # Retain full color above Y=.08; softly restrain only unreliable dark chroma.
    position=np.clip(y/.08,0.,1.)
    confidence=.10+.90*position*position*(3-2*position)
    neutral=(y*gain)[:,:,None]
    result=neutral+confidence[:,:,None]*(result-neutral)
    out=np.rint(result*255.).clip(0,255).astype(np.uint8)
    info['stages_applied']=True
    return out,info
