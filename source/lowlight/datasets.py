"""Allowlisted external scientific inputs; no fetching and no reserved test traversal."""
import json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def specification():
 path=ROOT/'configs/reproduction.json'
 if digest(path)!=(ROOT/'configs/reproduction.sha256').read_text().strip():raise ValueError('Dondurulmuş deney tanımı değişmiş.')
 return json.loads(path.read_bytes())
def safe_path(data_root,relative):
 base=Path(data_root).resolve();path=(base/relative).resolve()
 if not path.is_relative_to(base) or '/test/' in path.as_posix().lower() or 'archive_tail' in path.name:raise ValueError('İzin verilen veri kökü dışındaki veya ayrılmış test girdisi reddedildi.')
 return path
def preflight(data_root,suite='approved'):
 from .metrics.service import check_models
 check_models();spec=specification()
 cases=spec['cases'] if suite=='approved' else [r for r in spec['cases'] if r['suite']==suite]
 if not cases:raise ValueError('Bilinmeyen deney grubu.')
 paths={r[k] for r in cases for k in ('input','target') if r[k]}
 paths.update('experiments/phase3/'+r['path'] for r in spec['metric_fixtures'])
 missing=[];changed=[]
 for relative in sorted(paths):
  p=safe_path(data_root,relative)
  if not p.is_file():missing.append(relative)
  elif digest(p)!=spec['input_hashes'][relative]:changed.append(relative)
 return dict(passed=not missing and not changed,cases=len(cases),files=len(paths),missing=missing,changed=changed,
             dataset_status='Tüm izinli veri dosyaları doğrulandı.' if not missing and not changed else 'Gerekli dış veri eksik veya değişmiş; deney çalıştırılmadı.'),cases
