"""One registry around the approved implementations; no parameter search."""
import copy,json,time
from pathlib import Path
import cv2
import numpy as np
import methods as legacy
from evaluation import validate_output
from .colors import process
from .adaptive import enhance as adaptive_enhance
ROOT=Path(__file__).resolve().parents[1]
LOCK=json.loads((ROOT/'configs/locked_candidate.json').read_bytes())
CONFIGS={c['id'].split('.')[-1]:c for c in LOCK['configs']}
METHODS={
 'original':'Orijinal görüntü', 'he':'Histogram eşitleme (HE)', 'gamma':'Gamma düzeltmesi',
 'clahe':'CLAHE', 'log':'Logaritmik dönüşüm', 'ssr':'SSR — parlaklık varyantı',
 'msr':'MSR — parlaklık varyantı', 'lime':'LIME esinli iyileştirme', 'dcp':'Ters karanlık kanal önseli (DCP)',
 'legacy':'Eski uyarlanabilir Gamma + CLAHE', 'selected':'Seçilmiş Gamma + harmanlanmış CLAHE',
 'gamma_legacy':'Eski Gamma (RGB, p=1/2.2)', 'ssr_rgb':'Özgün SSR (RGB)'}
SPACES={'rgb':'RGB kanalları','lab':'Lab L*','hsv':'HSV V','ycrcb':'YCrCb Y'}
LEGACY_NAMES={'original':'identity','he_lab':'histogram_equalization','gamma_bgr':'gamma_correction',
 'clahe_lab':'clahe_luminance','log_bgr':'logarithmic_transform','ssr_luminance':'retinex_luminance',
 'msr_luminance':'retinex_msr','lime_inspired':'lime_inspired','inverted_dcp':'inverted_dcp',
 'fixed_hybrid':'hybrid_enhancement','adaptive_hybrid':'hybrid_enhancement','denoised_hybrid':'hybrid_enhancement'}
def validate_image(image):
 if not isinstance(image,np.ndarray) or image.dtype!=np.uint8 or image.ndim!=3 or image.shape[2]!=3 or min(image.shape[:2])<16:
  raise ValueError('En az 16×16 boyutunda, 8 bit üç kanallı görüntü gerekir.')
def supported_spaces(method):
 if method in ('he','gamma','clahe'):return list(SPACES)
 return ['lab'] if method in ('selected','legacy') else ['rgb']
def execute(image,operation):
 validate_image(image)
 backend=operation['backend']
 if backend=='legacy':
  result=getattr(legacy,operation['function'])(image,**operation.get('kwargs',{}))
  out,params=result if isinstance(result,tuple) else (result,{})
 elif backend=='color':out=process(image,**operation['kwargs']);params=dict(operation['kwargs'])
 elif backend=='adaptive':out,params=adaptive_enhance(image,operation['config'])
 else:raise ValueError('Bilinmeyen yöntem kaydı.')
 validate_output(out,image.shape)
 return out,params
def named_operation(method,space=None,gamma=.5,clip=2,tiles=8,bilateral=False):
 if method not in METHODS:raise ValueError('Geçersiz yöntem.')
 space=space or ('lab' if 'lab' in supported_spaces(method) else 'rgb')
 if space not in supported_spaces(method):raise ValueError('Bu yöntem seçilen renk uzayını desteklemiyor.')
 if bilateral and method not in ('legacy','selected'):raise ValueError('Bilateral yalnız doğrulanmış hibrit varyantlarında kullanılabilir.')
 if method in ('he','gamma','clahe','original'):
  if gamma not in (.4,.5,.7) or clip not in (2,3,4) or tiles not in (8,16):raise ValueError('Denetimler doğrulanmış gamma/CLAHE değerleriyle sınırlıdır.')
  return dict(backend='color',kwargs=dict(method=method,space=space,p=float(gamma),clip=int(clip),tiles=int(tiles)))
 if method=='selected':return dict(backend='adaptive',config=copy.deepcopy(CONFIGS['bilateral-adaptive' if bilateral else 'adaptive-gamma-adaptive-clahe']))
 if method=='legacy':return dict(backend='legacy',function='hybrid_enhancement',kwargs=dict(configuration='denoised_hybrid' if bilateral else 'adaptive_hybrid'))
 functions={'log':'logarithmic_transform','ssr':'retinex_luminance','msr':'retinex_msr','lime':'lime_inspired','dcp':'inverted_dcp','gamma_legacy':'gamma_correction','ssr_rgb':'retinex_ssr'}
 return dict(backend='legacy',function=functions[method],kwargs={})
def apply(image,method,space=None,gamma=.5,clip=2,tiles=8,bilateral=False):
 operation=named_operation(method,space,gamma,clip,tiles,bilateral)
 start=time.perf_counter_ns();out,params=execute(image,operation);elapsed=(time.perf_counter_ns()-start)/1e6
 return out,params,elapsed
