"""Read-only scientific display; never imports or invokes the experiment runner."""
import csv,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
GROUPS={
 'Özgün LOL klasik benchmark — özgün çözünürlük 600×400, gerçek':'T01_NATIVE_LOL_CLASSICAL.csv',
 'MEF referanssız benchmark — özgün çözünürlük, 17 sahne':'T06_NATIVE_MEF_NO_REFERENCE.csv',
 'Renk uzayı karşılaştırması — max320, sentetik geliştirme':'T10_COLOR_SPACE_COMPARISON.csv',
 'Gamma duyarlılığı — max320, sentetik geliştirme':'T08_GAMMA_SENSITIVITY.csv',
 'CLAHE duyarlılığı — max320, sentetik geliştirme':'T09_CLAHE_SENSITIVITY.csv',
 'Faz 5 geliştirme — max320, sentetik 30 koşul / 5 sahne':'T16_P5_DEVELOPMENT.csv',
 'İncelenmiş doğrulama — max320, sentetik 24 koşul / 4 sahne':'T17_P5_VALIDATION.csv',
 'LOL aktarımı — max320, gerçek 15 incelenmiş çift':'T18_P5_REAL_LOL_INSPECTED.csv',
 'MEF aktarımı — max320, gerçek referanssız 17 sahne':'T19_P5_REAL_MEF.csv',
 'SMALL aktarımı — max320, gerçek referanssız 5 eğitim sahnesi':'T20_P5_REAL_SMALL.csv',
 'Kontrollü ablasyon — veri rolleri ayrı, sahne aralıkları':'T26_P5_PAIRED_SCENE_INTERVALS.csv',
 'Adil çalışma süresi — max320, yalnız ek piksel-eşdeğer ölçüm':'T21_P5_FAIR_RUNTIME.csv'}
def artifact(name):
 records=json.loads((ROOT/'configs/approved_artifacts.json').read_bytes())
 expected=next((r for r in records if r['path']=='scientific/'+name),None)
 if expected is None:raise ValueError('Dosya onaylı bilimsel katalogda değil.')
 path=ROOT/expected['path']
 if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=expected['sha256']:raise ValueError('Onaylı dosya eksik veya değiştirilmiş.')
 return path
def read_table(name):
 with artifact(name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def figures():return json.loads(artifact('figure_manifest_v2.json').read_bytes())
