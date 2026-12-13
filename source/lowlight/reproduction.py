"""Re-execute the approved frozen suite; never search, reselect, download or overwrite."""
import csv,json,io,time,hashlib,math
from collections import Counter
from pathlib import Path
from functools import lru_cache
import cv2
import numpy as np
from evaluation import image_statistics,reference_metrics
from .algorithms import execute
from .datasets import specification,preflight,safe_path
from .output_store import allocate,write_json,write_bytes
from .metrics.service import backend
from .metrics.nr import read_image
from .metrics.scientific import score_output
ROOT=Path(__file__).resolve().parents[1]
def fixtures(data_root):
 policy=json.loads((ROOT/'configs/metric_validation.json').read_bytes());metrics=backend();records=[]
 entry=policy['niqe'];value=metrics.niqe(read_image(safe_path(data_root,'experiments/phase3/fixtures/'+entry['fixture'])))['value']
 records.append(dict(metric='NIQE',value=value,expected=entry['expected_matlab_r2021a'],tolerance=entry['absolute_tolerance']))
 for entry in policy['brisque']['fixtures']:
  path=safe_path(data_root,'experiments/phase3/fixtures/'+entry['path'])
  if entry['decode']=='grayscale':
   gray=cv2.imdecode(np.frombuffer(path.read_bytes(),np.uint8),cv2.IMREAD_GRAYSCALE);image=cv2.cvtColor(gray,cv2.COLOR_GRAY2BGR)
  else:image=read_image(path)
  value=metrics.brisque(image)['value'];records.append(dict(metric='BRISQUE',value=value,expected=entry['expected'],tolerance=policy['brisque']['absolute_tolerance']))
 for r in records:r['passed']=r['value'] is not None and abs(r['value']-r['expected'])<=r['tolerance']
 return records
@lru_cache(maxsize=24)
def image(path,max_side):
 im=read_image(path)
 if max_side:
  h,w=im.shape[:2];s=min(1,max_side/max(h,w));im=cv2.resize(im,(round(w*s),round(h*s)),interpolation=cv2.INTER_AREA)
 return im
def measure(case,data_root):
 im=image(str(safe_path(data_root,case['input'])),case['max_side'])
 target=image(str(safe_path(data_root,case['target'])),case['max_side']) if case['target'] else None
 start=time.perf_counter_ns();out,params=execute(im,case['operation']);ms=(time.perf_counter_ns()-start)/1e6
 if case['protocol']=='phase5':values=score_output(im,target,out,backend())
 else:
  values=image_statistics(out,im)
  if target is not None:values.update(reference_metrics(target,out))
  if case['protocol'] in ('phase3','phase4'):
   for name,r in backend().evaluate(out).items():values[name]=r['value'];values[name+'_status']=r['status']
  if case['protocol']=='phase4':values.update(white_fraction=float(np.mean(np.any(out==255,axis=2))),black_fraction=float(np.mean(np.any(out==0,axis=2))))
 return dict(case_id=case['id'],suite=case['suite'],input=case['input'],status='ok',error='',
             parameters=params,output_sha256=hashlib.sha256(out.tobytes()).hexdigest(),runtime_ms=ms,**values)
def compare(case,row):
 differences=[]
 if case['pixel_sha256'] and row['output_sha256']!=case['pixel_sha256']:differences.append('output_sha256')
 if case['expected_parameters'] is not None and row['parameters']!=case['expected_parameters']:differences.append('parameters')
 for key,expected in case['expected'].items():
  actual=row.get(key)
  if actual is None or not math.isfinite(actual) or abs(actual-expected)>1e-10:differences.append(key)
 return differences
def reproduce(data_root,suite='approved',run_id=None):
 cv2.setNumThreads(1);cv2.ocl.setUseOpenCL(False)
 run=allocate('reproduction',run_id);pre,cases=preflight(data_root,suite);write_json(run/'preflight.json',pre)
 if not pre['passed']:
  print(pre['dataset_status'],flush=True);write_json(run/'blocked.json',pre);return 2
 validation=fixtures(data_root);write_json(run/'metric_validation.json',validation)
 if not all(r['passed'] for r in validation):write_json(run/'blocked.json',dict(reason='Metric fixture tolerance failed'));return 3
 rows=[];mismatches=[]
 for i,case in enumerate(cases):
  try:
   row=measure(case,data_root);bad=compare(case,row)
   if bad:mismatches.append(dict(case_id=case['id'],fields=bad));row['status']='reproduction_mismatch'
  except (ValueError,cv2.error,MemoryError,OSError) as e:
   row=dict(case_id=case['id'],suite=case['suite'],input=case['input'],status='failed',error=f'{type(e).__name__}: {e}');mismatches.append(dict(case_id=case['id'],fields=['execution']))
  rows.append(row)
  if (i+1)%50==0 or i+1==len(cases):print(f'Yeniden üretim: {i+1}/{len(cases)}; uyuşmazlık: {len(mismatches)}',flush=True)
 write_json(run/'measurements.json',rows);write_json(run/'differences.json',mismatches)
 summary=dict(passed=not mismatches,cases=len(rows),failures=len(mismatches),
              suites=dict(Counter(r['suite'] for r in rows)),numerical_tolerance=1e-10,
              selection_performed=False,original_outputs_overwritten=False,
              expected_pixel_hashes=sum(c['pixel_sha256'] is not None for c in cases),
              native_lol_pixel_note='No historical output hash in180nativeLOLrows;function-source equivalence and independent golden tests provide pixel validation.',
              timing_note='New single-call demo timing;not a replacement for approved speed benchmarks.')
 write_json(run/'summary.json',summary)
 if not mismatches:write_json(run/'completed.json',summary)
 else:write_json(run/'failed.json',summary)
 print(json.dumps(summary,ensure_ascii=False,indent=2),flush=True)
 return 0 if not mismatches else 1
