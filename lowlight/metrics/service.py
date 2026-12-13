"""Metrics for live demonstration; no fictitious values or alignment assumptions."""
from functools import lru_cache
from pathlib import Path
import json,hashlib
import numpy as np
from evaluation import image_statistics,reference_metrics
from .nr import NoReferenceMetrics
ROOT=Path(__file__).resolve().parents[2]
def check_models():
 for r in json.loads((ROOT/'configs/model_assets.json').read_bytes()):
  p=Path(__file__).parent/r['path']
  if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:raise ValueError('Kalite metriği model dosyası eksik veya hash değeri değişmiş.')
@lru_cache(maxsize=1)
def backend():check_models();return NoReferenceMetrics()
def evaluate(image,original,reference=None,alignment_confirmed=False):
 result={**image_statistics(image,original),'psnr_db':None,'ssim':None,'reference_status':'Referans verilmedi.',
         'niqe':None,'brisque':None,'niqe_status':'Hesaplanmadı','brisque_status':'Hesaplanmadı'}
 try:
  for name,r in backend().evaluate(image).items():
   result[name]=r['value'];result[name+'_status']='Başarılı' if r['status']=='ok' else 'Tanımsız: '+r['error']
 except (OSError,ValueError,AttributeError) as e:
  result['niqe_status']=result['brisque_status']='Kullanılamıyor: '+str(e)
 if reference is not None:
  if not alignment_confirmed:result['reference_status']='Hizalama doğrulanmadığı için hesaplanmadı.'
  elif reference.shape!=image.shape:result['reference_status']='Referans boyutları eşleşmiyor.'
  else:
   result.update(reference_metrics(reference,image));result['reference_status']='Kullanıcı beyanına dayalı hizalı referans; otomatik doğrulama yapılmadı.'
   if not np.isfinite(result['psnr_db']):result['psnr_db']=None;result['reference_status']='Pikseller aynı: PSNR +∞; SSIM hesaplandı.'
 return result
