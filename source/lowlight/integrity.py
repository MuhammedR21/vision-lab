"""Read-only verification of research preservation and distributable assets."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def verify(research_root=None):
 changed=[]
 manifest=json.loads((ROOT/'configs/approved_artifacts.json').read_bytes())
 for r in manifest:
  p=ROOT/r['path']
  if not p.is_file() or digest(p)!=r['sha256']:changed.append(r['path'])
 source=json.loads((ROOT/'configs/integration_provenance.json').read_bytes())
 for relative,r in source['files'].items():
  p=ROOT/relative
  if digest(p)!=r['sha256']:changed.append(relative)
 snapshot=ROOT/'preservation/phase7a-start-20261203'
 snapshot_status='Dağıtım paketinde bulunmayan yerel koruma arşivi.'
 if (snapshot/'snapshot_seal.json').is_file():
  for name,expected in json.loads((ROOT/'configs/preservation_seal_v2.json').read_bytes())['files'].items():
   if not (snapshot/name).is_file() or digest(snapshot/name)!=expected:changed.append('snapshot/'+name)
  snapshot_status='Yerel koruma arşivi v2 bağımsız mühürü ile doğrulandı.' if not any(v.startswith('snapshot/') for v in changed) else 'Yerel koruma arşivi doğrulanamadı.'
 if (ROOT/'configs/release_integrity.json').is_file():
  for name,expected in json.loads((ROOT/'configs/release_integrity.json').read_bytes()).items():
   if not (ROOT/name).is_file() or digest(ROOT/name)!=expected:changed.append('release/'+name)
 research={'status':'Atlandı: bilimsel çalışma alanı yolu verilmedi.','verified':0}
 if research_root is not None:
  base=Path(research_root);prior=json.loads((ROOT/'configs/research_preservation.json').read_bytes())
  for r in prior:
   p=base/r['path']
   if not p.is_file() or digest(p)!=r['sha256']:changed.append('research/'+r['path'])
  research={'status':'Doğrulandı' if not any(s.startswith('research/') for s in changed) else 'Başarısız','verified':len(prior)}
 return dict(passed=not changed,changed=changed,research=research,approved_artifact_count=len(manifest),snapshot=snapshot_status)
