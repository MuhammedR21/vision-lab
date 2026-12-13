"""Exclusive versioned output allocation, independent of the historical runner."""
import json,re
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
def allocate(kind,run_id=None):
 run_id=run_id or datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
 for token in (kind,run_id):
  if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,100}',token) or token.endswith('.') or token.split('.')[0].upper() in {'CON','NUL','PRN','AUX','COM1','LPT1'}:raise ValueError('Geçersiz çıktı kimliği.')
 path=ROOT/'outputs'/kind/run_id
 for parent in [path,*path.parents]:
  if parent.exists() and (parent.is_symlink() or getattr(parent.lstat(),'st_file_attributes',0)&0x400):raise ValueError('Yönlendirilmiş çıktı yolu kabul edilmez.')
 path.parent.mkdir(parents=True,exist_ok=True);path.mkdir(exist_ok=False)
 write_json(path/'run.json',dict(kind=kind,run_id=run_id,created_utc=datetime.now(timezone.utc).isoformat()))
 return path
def write_bytes(path,data):
 path=Path(path).resolve()
 if not path.is_relative_to((ROOT/'outputs').resolve()):raise ValueError('Çıktı yalnız outputs içinde oluşturulabilir.')
 with path.open('xb') as f:f.write(data)
def write_json(path,data):write_bytes(path,(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode('utf-8'))
