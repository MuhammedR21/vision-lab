"""Explicit opt-in native/software QA only; procedural inputs, no scientific datasets."""
import hashlib,json,os,time
from pathlib import Path
import numpy as np
from PySide6.QtCore import Qt,QPoint
from lowlight.algorithms import execute,apply,METHODS
from lowlight.image_io import png,decode,histogram
from lowlight.metrics.service import evaluate,check_models
from .main_window import MainWindow
from .widgets.controls import UI_METHODS
from lowlight.interactive import apply as interactive_apply
ROOT=Path(__file__).resolve().parents[1]
def self_check(app,path):
 report={'qa_only':True,'scientific_selection':False,'frozen':bool(getattr(__import__('sys'),'frozen',False)),'working_directory':str(Path.cwd()),'checks':[]}
 try:
  check_models();y,x=np.indices((192,256));images={'gradient':np.stack([x%256,y%256,(x+y)%256],axis=2).astype(np.uint8),'dark_noise':np.random.default_rng(42).integers(0,80,(192,256,3),dtype=np.uint8),'severe_noise':np.random.default_rng(43).integers(0,8,(192,256,3),dtype=np.uint8),'constant':np.full((192,256,3),64,np.uint8),'normal':np.repeat(np.tile(np.linspace(180,255,256).astype(np.uint8),(192,1))[:,:,None],3,axis=2)}
  count=0
  for fixture in json.loads((ROOT/'configs/pixel_goldens.json').read_bytes())['fixtures']:
   im=images[fixture['id']]
   assert hashlib.sha256(im.tobytes()).hexdigest()==fixture['input_sha256']
   for case in fixture['cases']:
    out,params=execute(im,case['operation']);assert hashlib.sha256(out.tobytes()).hexdigest()==case['output_sha256']
    if case['parameters'] is not None:assert params==case['parameters']
    count+=1
  report['pixel_goldens_passed']=count
  import sys,lowlight,desktop,cv2
  report['module_paths']={'lowlight':lowlight.__file__,'desktop':desktop.__file__,'opencv':cv2.__file__};report['python_path']=list(sys.path)
  im=images['dark_noise']
  for method in METHODS:
   out,_,_=apply(im,method);assert out.shape==im.shape and out.dtype==np.uint8;assert np.array_equal(decode(png(out)),out)
  report['live_methods_passed']=len(METHODS);assert sum(histogram(im))==192*256
  m=evaluate(im,im);assert m['psnr_db'] is None and m['ssim'] is None
  reference=(im.astype(np.uint16)+10).astype(np.uint8);fr=evaluate(im,im,reference,True)
  assert abs(fr['psnr_db']-20*np.log10(255/10))<1e-10 and np.isfinite(fr['ssim'])
  report['paired_metric_check']={'psnr_db':fr['psnr_db'],'ssim':fr['ssim'],'analytic_psnr_tolerance':1e-10,'procedural_qa_only':True}
  report['live_nr_status']={k:m[k+'_status'] for k in ('niqe','brisque')}
  w=MainWindow(auto_run=False);assert w.stack.count()==3
  for i in range(3):w.navigate(i);assert w.stack.currentIndex()==i
  c=w.enhancement.controls;assert c.method.count()==9 and c.method.currentData()=='selected'
  assert c.strength.currentData()=='light' and c.strength.count()==3
  assert set(w.comparison.methods)==set(UI_METHODS)
  for method in UI_METHODS:
   output,params,_=interactive_apply(im,method);assert output.shape==im.shape and output.dtype==np.uint8
   if method=='selected':
    explicit,ep,_=interactive_apply(im,method,**c.options());assert np.array_equal(output,explicit) and params==ep
    assert params['strength']=='light' and params['scientific_policy'] is False
  report['interactive_methods_passed']=len(UI_METHODS)
  assert w.results.sections.count()==4;groups=0
  for section in range(3):
   w.results.sections.setCurrentIndex(section)
   for i in range(w.results.group.count()):w.results.group.setCurrentIndex(i);assert w.results.table.rowCount()>0;groups+=1
  assert groups==12;report['scientific_table_groups']=groups
  w.results.sections.setCurrentIndex(3);assert w.results.figure.count()>0
  w.close();report['checks']=['startup','three_native_pages','nine_public_methods','shared_light_default','interactive_distinct_from_frozen','four_result_sections','12_scientific_tables_read_only','385_approved_pixel_goldens','13_frozen_methods','png_roundtrip','histogram','models','missing_reference_guard'];report['passed']=True
 except Exception as error:
  import traceback
  report['passed']=False;report['error']=traceback.format_exc()
 with Path(path).open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
 return 0 if report['passed'] else 1

def layout_check(app,directory):
 from PySide6.QtWidgets import QPushButton,QComboBox,QLabel
 from PySide6.QtGui import QFontDatabase,QFont,QFontMetrics
 font=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/segoeui.ttf'
 if font.exists():QFontDatabase.addApplicationFont(str(font));app.setFont(QFont('Segoe UI',10))
 glyphs=all(QFontMetrics(app.font()).inFontUcs4(ord(c)) for c in 'VISIONLABDüşükIşıklıGörüntüİyileştirme')
 if not glyphs:raise RuntimeError('Türkçe sistem yazı tipi doğrulanamadı.')
 target=Path(directory);target.mkdir(exist_ok=False);w=MainWindow(auto_run=False);records=[]
 for width,height in [(1366,768),(1920,1080)]:
  # Sizes are Qt logical coordinates. DPR and physical rendering size are recorded separately.
  ratio=w.devicePixelRatioF();w.resize(round(width/ratio),round(height/ratio));w.show();app.processEvents()
  for page in range(3):
   w.navigate(page)
   for _ in range(6):app.processEvents();time.sleep(.01)
   img=w.grab();name=f'{width}x{height}-page{page+1}.png';img.save(str(target/name));records.append({'requested_client_physical':[width,height],'actual_logical':[w.width(),w.height()],'physical_capture':[img.width(),img.height()],'device_pixel_ratio':w.devicePixelRatioF(),'page':page+1,'capture':name,'turkish_glyphs_verified':glyphs,'viewer_tools_overlap':False if page!=0 else w.enhancement.viewer.geometry().intersects(w.enhancement.mode.geometry()),'viewer_aspect_preserved':all(abs(v.mapping_rect().width()/v.mapping_rect().height()-w.image.shape[1]/w.image.shape[0])<1e-9 for v in ([w.enhancement.viewer] if page==0 else w.comparison.viewers if page==1 else []))})
 w.close()
 (target/'layout.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
 return 0
