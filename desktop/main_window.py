"""Thin native layer; no scientific experiment or policy modification."""
import csv,io
from pathlib import Path
import cv2
from PySide6.QtCore import Qt,QThreadPool,QTimer,QThread,Slot
from PySide6.QtGui import QKeySequence,QShortcut,QIcon
from PySide6.QtWidgets import QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QStackedWidget,QMessageBox,QProgressBar,QDialog
from lowlight.image_io import decode,png
from .widgets.controls import UI_METHODS as METHODS
from .theme import STYLE
from .navigation import Navigation,PAGES
from .workers import Worker
from .widgets.common import label,button,dialog_path,reference_value
from .pages.workspace import Workspace
from .pages.comparison import ComparisonPage
from .pages.results import ResultsPage
from .pages.information import InformationPage
class MainWindow(QMainWindow):
 def __init__(self,auto_run=True):
  super().__init__();self.root=Path(__file__).resolve().parents[1];self.samples={'Gece sokağı':'night_street.jpg','Karanlık iç mekân':'dark_interior.jpg','Karma gün ışığı':'mixed_sunlight.jpg'};self.image=None;self.reference=None;self.aligned=False;self.token=0;self.jobs={};self.targets={};self.busy=False;self.closing=False;self.last_error='';self.completion_count=0
  self.pool=QThreadPool(self);self.pool.setMaxThreadCount(1);cv2.setNumThreads(1);cv2.ocl.setUseOpenCL(False)
  self.setWindowTitle('VISION LAB — Düşük Işıklı Görüntü İyileştirme');self.setWindowIcon(QIcon(str(self.root/'desktop/resources/visionlab.ico')));self.setStyleSheet(STYLE);self.setMinimumSize(840,460)
  host=QWidget();body=QHBoxLayout(host);body.setContentsMargins(0,0,0,0);body.setSpacing(0);self.setCentralWidget(host);self.nav=Navigation(self.navigate);body.addWidget(self.nav)
  work=QWidget();work.setObjectName('workspace');layout=QVBoxLayout(work);layout.setContentsMargins(20,20,20,12);layout.setSpacing(13);body.addWidget(work,1);self.title=label(PAGES[0],'title');header=QHBoxLayout();header.addWidget(self.title,1);header.addWidget(button('Yöntem Bilgisi',self.show_method_information));layout.addLayout(header);self.subtitle=label('Seçilen yöntemle gerçek görüntü piksellerini iyileştirin.','muted',True);layout.addWidget(self.subtitle)
  self.stack=QStackedWidget();self.enhancement=Workspace(self);self.comparison=ComparisonPage(self);self.results=ResultsPage(self)
  for page in [self.enhancement,self.comparison,self.results]:self.stack.addWidget(page)
  layout.addWidget(self.stack,1);self.progress=QProgressBar();self.progress.setRange(0,0);self.progress.setVisible(False);layout.addWidget(self.progress);self.statusBar().showMessage('Hazır · yerel çalışma · ağ bağlantısı gerekmez')
  QShortcut(QKeySequence('Ctrl+O'),self,activated=self.choose_image);QShortcut(QKeySequence('Ctrl+S'),self,activated=lambda:self.save_image(self.stack.currentWidget()) if self.stack.currentIndex()==0 else None);QShortcut(QKeySequence('F11'),self,activated=lambda:self.stack.currentWidget().viewer.full_screen() if self.stack.currentIndex()==0 else None)
  available=self.screen().availableGeometry();self.resize(min(1460,available.width()-40),min(900,available.height()-60));self.load_image(self.root/'data/night_street.jpg')
  if auto_run:QTimer.singleShot(0,lambda:self.run_workspace(self.enhancement))
 def navigate(self,index):
  self.stack.setCurrentIndex(index);self.nav.select(index);self.title.setText(PAGES[index]);self.subtitle.setText(['Seçilen yöntemle gerçek görüntü piksellerini iyileştirin.','Aynı girdi, aynı ön işlem; referanslı ve referanssız ölçütler ayrı.','Onaylı deney kanıtları · salt okunur · canlı ölçümlerden ayrı.'][index])
 def show_method_information(self):
  dialog=QDialog(self);dialog.setWindowTitle('Yöntem Bilgileri');layout=QVBoxLayout(dialog);information=InformationPage();information.methods.setCurrentIndex(information.methods.findData(self.enhancement.controls.method.currentData()));layout.addWidget(information);layout.addWidget(button('Kapat',dialog.close));dialog.resize(820,600);dialog.exec()
 def message(self,text):
  box=QMessageBox(self);box.setWindowTitle('VISION LAB');box.setIcon(QMessageBox.Warning);box.setText(text);box.addButton('Tamam',QMessageBox.AcceptRole);box.exec()
 def choose_image(self):
  if self.busy:return
  path=dialog_path(self,'Görüntü Yükle')
  if path:self.load_image(Path(path))
 def load_image(self,path):
  try:image=decode(Path(path).read_bytes())
  except (OSError,ValueError,cv2.error):self.message('Görüntü açılamadı. JPG veya 8 bit, alfa kanalsız PNG kullanın. En az16×16, en fazla24megapiksel ve32MB gerekir.');return False
  self.image=image;self.token+=1
  for p in (self.enhancement,):p.reset(image)
  self.comparison.reset();self.statusBar().showMessage(f'Yüklendi: {Path(path).name} · {image.shape[1]} × {image.shape[0]}');return True
 def choose_reference(self):
  path=dialog_path(self,'Hizalı Referans Görüntü Yükle')
  if path:
   try:self.reference=decode(Path(path).read_bytes())
   except (OSError,ValueError,cv2.error):self.message('Referans görüntü açılamadı. Desteklenen JPG/PNG ve boyut koşullarını denetleyin.');return
   self.comparison.aligned.setChecked(False);self.aligned=False;self.comparison.ref.setText(Path(path).name);self.invalidate_reference()
 def clear_reference(self):self.reference=None;self.aligned=False;self.comparison.aligned.setChecked(False);self.comparison.ref.setText('Referans gerekli');self.invalidate_reference()
 def reference_confirmation(self,checked):self.aligned=checked;self.invalidate_reference()
 def invalidate_reference(self):
  self.token+=1;self.comparison.reset()
  if self.image is not None:
   for p in (self.enhancement,):p.reset(self.image)
  self.statusBar().showMessage('Referans koşulları değişti. Güncel ölçütler için yeniden işleyin.')
 def set_busy(self,busy):
  self.busy=busy;self.progress.setVisible(busy);self.comparison.top.setEnabled(not busy)
  for page in (self.enhancement,):
   page.controls.setEnabled(not busy);page.load.setEnabled(not busy);page.samples.setEnabled(not busy)
  self.comparison.run.setEnabled(not busy)
 def submit(self,target,methods,options):
  if self.busy or self.image is None:return
  self.token+=1;token=self.token;worker=Worker(token,self.image,methods,options,self.reference,self.aligned);self.jobs[token]=worker;self.targets[token]=target;worker.signals.done.connect(self.accept_result);worker.signals.progress.connect(self.show_progress);self.set_busy(True);self.statusBar().showMessage('Görüntü işleniyor…');self.pool.start(worker)
 def run_workspace(self,page):self.submit(page,[page.controls.method.currentData()],page.controls.options())
 def run_comparison(self):
  methods=[key for key,check in self.comparison.methods.items() if check.isChecked()]
  if not methods:self.message('Karşılaştırmak için en az bir yöntem seçin.');return
  self.submit(self.comparison,methods,{})
 @Slot(int,str)
 def show_progress(self,token,text):
  if token==self.token:self.statusBar().showMessage(text)
 @Slot(int,object,str)
 def accept_result(self,token,rows,error):
  self.last_delivery_thread=QThread.currentThread()
  self.jobs.pop(token,None);target=self.targets.pop(token,None);self.set_busy(bool(self.jobs));self.completion_count+=1
  if self.closing:QTimer.singleShot(0,self.close);return
  if token!=self.token:self.statusBar().showMessage('Eski iş sonucu atlandı; yeni görüntü korundu.');return
  if error:self.last_error=error;self.message('İşlem tamamlanamadı. Görüntü veya model dosyası uygun olmayabilir. Girdiyi ve kurulum bütünlüğünü denetleyin.');return
  if target is self.comparison:target.display(rows,self.image)
  else:target.display(rows[0],self.image)
  self.statusBar().showMessage('Tamamlandı · gerçek çıktı ve ölçütler güncellendi · bilimsel dosyalara yazılmadı')
 def save_bytes(self,data,title,filter,suffix):
  path=dialog_path(self,title,True,filter)
  if not path:return False
  path=Path(path)
  if path.suffix.lower()!=suffix:path=Path(str(path)+suffix)
  try:
   with path.open('xb') as f:f.write(data)
  except FileExistsError:self.message('Bu dosya zaten var. Var olan dosya değiştirilmedi; yeni bir ad seçin.');return False
  except OSError:self.message('Dosya kaydedilemedi. Yazılabilir bir konum seçin.');return False
  self.statusBar().showMessage('Kaydedildi: '+path.name);return True
 def save_image(self,page):
  if page.row:self.save_bytes(png(page.row['image']),'İyileştirilmiş PNG Kaydet','PNG görüntüsü (*.png)','.png')
 def export_comparison(self):
  if not self.comparison.rows:return
  out=io.StringIO(newline='');w=csv.writer(out);w.writerow(['Yöntem','Süre_ms','Ortalama_Y','Kontrast','Entropi_bit','NIQE','NIQE_durumu','BRISQUE','BRISQUE_durumu','PSNR_dB','SSIM','Referans_durumu'])
  for r in self.comparison.rows:
   m=r['metrics'];w.writerow([METHODS[r['method']],r['runtime_ms'],m['mean_luma'],m['std_luma'],m['entropy_bits'],m['niqe'],self.metric_status(m,'niqe'),m['brisque'],self.metric_status(m,'brisque'),reference_value(m,'psnr_db'),reference_value(m,'ssim'),m['reference_status']])
  self.save_bytes(out.getvalue().encode('utf-8-sig'),'Canlı Karşılaştırmayı Kaydet','CSV tablosu (*.csv)','.csv')
 @staticmethod
 def metric_status(m,key):return 'Başarılı' if m[key] is not None else 'Kullanılamıyor; boyut, sabit görüntü veya model koşulu uygun değil.'
 def closeEvent(self,event):
  if self.jobs:self.closing=True;self.token+=1;self.statusBar().showMessage('Devam eden işlem güvenle tamamlanınca kapanacak…');event.ignore()
  else:self.pool.waitForDone();event.accept()

 def resizeEvent(self,event):
  super().resizeEvent(event)
  if hasattr(self,'nav'):
   compact=self.width()<1200;self.nav.setFixedWidth(204 if compact else 224)
   for button in self.nav.buttons:button.setStyleSheet('font-size:12px;padding:11px 8px;' if compact else '')
   from PySide6.QtWidgets import QLabel
   for brand in self.nav.findChildren(QLabel,'brand'):brand.setStyleSheet(('font-size:20px;' if compact else 'font-size:25px;')+('color:#35D3D5;' if brand.text()=='LAB' else 'color:white;')+'font-weight:750;')
