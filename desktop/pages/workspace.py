"""Image-first enhancement presentation; existing processing services are unchanged."""
from PySide6.QtWidgets import QWidget,QVBoxLayout,QHBoxLayout,QGridLayout,QComboBox,QFrame,QSizePolicy
from PySide6.QtCore import Qt
from ..widgets.common import label,button
from ..widgets.viewer import ComparisonViewer
from ..widgets.controls import Controls
from ..widgets.histogram import Histogram
from ..theme import icon

PAGE_STYLE = """
QPushButton {padding:5px 9px;min-height:18px;border-radius:6px;}
QComboBox {padding:4px 7px;min-height:18px;font-size:12px;}
QCheckBox {font-size:12px;}
QLabel#muted {font-size:11px;color:#687B8E;}
QFrame#imageStage {background:#FFFFFF;border:1px solid #DCE5EE;border-radius:10px;}
QFrame#inspector {background:#FFFFFF;border:1px solid #DCE5EE;border-radius:10px;}
QFrame#controlStrip {background:#FFFFFF;border:1px solid #DCE5EE;border-radius:9px;}
QFrame#metricCell {background:#F0F7F8;border:0;border-radius:6px;}
QLabel#metricValue {font-size:12px;font-weight:650;color:#172438;}
QLabel#sectionTitle {font-size:12px;font-weight:650;color:#172438;}
"""

class Workspace(QWidget):
 def __init__(self,window):
  super().__init__();self.window=window;self.row=None;self._view_input=None
  self.setStyleSheet(PAGE_STYLE)
  outer=QVBoxLayout(self);outer.setContentsMargins(0,0,0,0);outer.setSpacing(8)
  toolbar=QHBoxLayout();toolbar.setSpacing(8)
  self.load=button('Görüntü Yükle',window.choose_image);self.load.setIcon(icon('image'));self.load.setToolTip('JPG veya 8 bit PNG yükle · Ctrl+O')
  self.samples=QComboBox();self.samples.setAccessibleName('Örnek görüntüler');self.samples.addItem('Örnek Görüntüler',None);self.samples.setMaximumWidth(220);self.samples.setMinimumContentsLength(12);self.samples.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
  for name,file in window.samples.items():self.samples.addItem(name,file)
  self.samples.currentIndexChanged.connect(self.sample_selected)
  self.dim=label('Görüntü bekleniyor','muted');self.time=label('','muted')
  self.save=button('PNG Kaydet',lambda:window.save_image(self));self.save.setIcon(icon('save'));self.save.setEnabled(False);self.save.setToolTip('Gerçek çıktı piksellerini PNG olarak kaydet · Ctrl+S')
  toolbar.addWidget(self.load);toolbar.addWidget(self.samples);toolbar.addWidget(self.dim);toolbar.addStretch();toolbar.addWidget(self.time);toolbar.addWidget(self.save);outer.addLayout(toolbar)

  body=QHBoxLayout();body.setSpacing(10);outer.addLayout(body,1)
  self.stage=QFrame();self.stage.setObjectName('imageStage');stage_layout=QVBoxLayout(self.stage);stage_layout.setContentsMargins(1,1,1,1);stage_layout.setSpacing(0)
  self.viewer=ComparisonViewer();self.viewer.setMinimumSize(240,150);self.viewer.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Expanding);stage_layout.addWidget(self.viewer,1)
  tools=QHBoxLayout();tools.setContentsMargins(7,5,7,5);tools.setSpacing(5)
  self.mode=QComboBox();self.mode.setAccessibleName('Karşılaştırma görünümü')
  for text,key in [('Sürgülü karşılaştırma','wipe'),('Yan yana','side'),('Yalnız orijinal','original'),('Yalnız iyileştirilmiş','enhanced')]:self.mode.addItem(text,key)
  self.mode.setMaximumWidth(190);self.mode.currentIndexChanged.connect(lambda:self.viewer.set_mode(self.mode.currentData()))
  tools.addWidget(self.mode);tools.addStretch()
  for text,action,hint in [('Sığdır',self.viewer.fit,'Görüntüyü oranını koruyarak sığdır'),('1:1',self.viewer.one_to_one,'Bir görüntü pikseli, bir fiziksel ekran pikseli'),('Tam ekran',self.viewer.full_screen,'Tam ekran önizleme · F11')]:
   control=button(text,action);control.setToolTip(hint);tools.addWidget(control)
  stage_layout.addLayout(tools);body.addWidget(self.stage,1)

  self.inspector=QFrame();self.inspector.setObjectName('inspector');self.inspector.setSizePolicy(QSizePolicy.Fixed,QSizePolicy.Maximum)
  right=QVBoxLayout(self.inspector);right.setContentsMargins(10,10,10,10);right.setSpacing(6)
  self.metrics_title=label('Canlı ölçümler','sectionTitle');self.metrics_title.setToolTip('Bu değerler yüklenen görüntüye aittir; kayıtlı benchmark ortalamaları değildir.');right.addWidget(self.metrics_title)
  grid=QGridLayout();grid.setContentsMargins(0,0,0,0);grid.setSpacing(5);self.metric_labels={}
  for index,(key,title) in enumerate([('psnr_db','PSNR'),('ssim','SSIM'),('niqe','NIQE'),('brisque','BRISQUE')]):
   cell=QFrame();cell.setObjectName('metricCell');cell_layout=QVBoxLayout(cell) if index<2 else QHBoxLayout(cell);cell_layout.setContentsMargins(6,4,6,4);cell_layout.setSpacing(2)
   cell_layout.addWidget(label(title,'muted'));value=label('Referans gerekli' if index<2 else '—');value.setObjectName('metricValue');cell_layout.addWidget(value)
   if index>=2:value.setAlignment(Qt.AlignRight|Qt.AlignVCenter)
   grid.addWidget(cell,index//2,index%2);self.metric_labels[key]=value
  right.addLayout(grid)
  self.entropy=label('Y —  ·  σ —  ·  H —','muted');self.entropy.setToolTip('Y: ortalama parlaklık; σ: kontrast (standart sapma); H: entropi (bit).');right.addWidget(self.entropy)
  self.metric_note=label('');self.metric_note.hide()
  self.histogram=Histogram();self.histogram.setMinimumHeight(85);self.histogram.setMaximumHeight(165);self.histogram.setToolTip('Gerçek orijinal ve çıktı piksellerinin kodlanmış Y histogramları.');right.addWidget(self.histogram)

  self.auto_card=QWidget();auto_layout=QVBoxLayout(self.auto_card);auto_layout.setContentsMargins(0,0,0,0);auto_layout.setSpacing(3)
  auto_header=QHBoxLayout();auto_header.addWidget(label('Otomatik parametreler','sectionTitle'));auto_header.addStretch();self.stage_status=label('Bekleniyor','muted');auto_header.addWidget(self.stage_status);auto_layout.addLayout(auto_header)
  self.auto=label('İyileştirme sonrası hesaplanır.','muted',True);auto_layout.addWidget(self.auto);right.addWidget(self.auto_card)
  body.addWidget(self.inspector,0,Qt.AlignTop)

  strip=QFrame();strip.setObjectName('controlStrip');strip_layout=QVBoxLayout(strip);strip_layout.setContentsMargins(10,7,10,8)
  self.controls=Controls(lambda:window.run_workspace(self));strip_layout.addWidget(self.controls);outer.addWidget(strip)
  self.auto_card.setVisible(self.controls.method.currentData()=='selected')
  for widget in [self.controls.method,self.controls.space,self.controls.gamma,self.controls.clip,self.controls.tiles,self.controls.strength]:widget.currentIndexChanged.connect(self.settings_changed)
  self.controls.bilateral.toggled.connect(self.settings_changed)

 def settings_changed(self,*args):
  self.auto_card.setVisible(self.controls.method.currentData()=='selected')
  if self.window.image is not None:self.reset(self.window.image)

 def sample_selected(self):
  file=self.samples.currentData()
  if file:self.window.load_image(self.window.root/'data'/file)

 def reset(self,image):
  self.row=None;self.viewer.set_images(image)
  if self._view_input is not image:
   self._view_input=image;self.mode.setCurrentIndex(self.mode.findData('side' if image.shape[0]>image.shape[1]*1.1 else 'wipe'))
  self.histogram.set_images(image);self.dim.setText(f'{image.shape[1]} × {image.shape[0]} piksel');self.time.setText('');self.auto.setText('İyileştirme sonrası hesaplanır.');self.stage_status.setText('Bekleniyor');self.save.setEnabled(False)
  for key,w in self.metric_labels.items():w.setText('Referans gerekli' if key in ('psnr_db','ssim') else '—')
  self.entropy.setText('Y —  ·  σ —  ·  H —');self.metric_note.setText('Sonuç üretilince hesaplanır.');self.metrics_title.setToolTip('Sonuç üretilince gerçek piksel değerlerinden hesaplanır.')

 def display(self,row,image):
  self.row=row;self.viewer.set_images(image,row['image']);self.histogram.set_images(image,row['image']);self.time.setText(f"{row['runtime_ms']:.2f} ms");self.time.setToolTip('Yalnız iyileştirme süresi; dosya okuma ve metrik hesabı hariç. Benchmark ortalaması değildir.');self.save.setEnabled(True)
  m=row['metrics']
  for key,w in self.metric_labels.items():
   value=m.get(key);w.setText(f'{value:.3f}' if value is not None else '+∞ (eş pikseller)' if key=='psnr_db' and m['reference_status'].startswith('Pikseller aynı') else 'Referans gerekli' if key in ('psnr_db','ssim') else 'Kullanılamıyor')
   w.setToolTip(m.get('reference_status','') if key in ('psnr_db','ssim') else 'Gerçek çıktıdan hesaplandı.' if value is not None else 'Boyut, sabit parlaklık veya model koşulu uygun değil.')
  self.entropy.setText(f"Y {m['mean_luma']:.3f}  ·  σ {m['std_luma']:.3f}  ·  H {m['entropy_bits']:.3f}")
  notes=['Canlı görüntü ölçümleri; bilimsel benchmark ortalaması değildir.',m['reference_status'],'NIQE ve BRISQUE tek başına insan tercihi veya üstünlük kanıtı değildir.']
  for metric,minimum in [('niqe',192),('brisque',32)]:
   if m[metric] is None:notes.append(metric.upper()+(': en az '+str(minimum)+'×'+str(minimum)+' piksel gerekli.' if min(image.shape[:2])<minimum else ': model kullanılamıyor veya görüntü istatistiği tanımsız.'))
  self.metric_note.setText('\n'.join(notes));self.metrics_title.setToolTip(self.metric_note.text())
  p=row['parameters']
  def first(*names):return next((p[k] for k in names if p.get(k) is not None),None)
  def number(value):return '—' if value is None else f'{value:.4f}'
  gamma=first('gamma_applied','gamma','p');clip=first('clip_applied','clip_limit','clip');alpha=first('alpha_applied','alpha');tile=first('tile_grid','tiles')
  skipped=bool(p.get('skip_reason'));stage='Atlandı' if skipped else 'Uygulandı' if p.get('stages_applied',row['method']!='original') else 'Kimlik'
  self.stage_status.setText(stage);self.auto.setText(f'p {number(gamma)}  ·  clip {number(clip)}\nα {number(alpha)}  ·  ızgara {str(tile)+"×"+str(tile) if tile else "—"}')
  if p.get('policy_id')=='interactive-shadow-hybrid-v1':
   self.auto.setText(self.auto.text()+f'\nKazanç ≤{p["max_gain"]:g}× · koruma %20–85')
  self.auto.setToolTip(f'Doğrudan gamma üssü: {number(gamma)}\nCLAHE clipLimit: {number(clip)}\nKarışım katsayısı: {number(alpha)}\nAşamalar: {stage}. Atlanan aşamalarda seçilen değer, işlemin uygulandığı anlamına gelmez.'+(f'\nEtki: {self.controls.strength.currentText()}\nParlaklık gereksinimi: {p["guard_amount"]:.3f}\nRenk modeli: kayan noktalı Y / ortak RGB kazancı.\nBu canlı politika geçmiş bilimsel deneylerden ayrıdır.' if p.get('policy_id')=='interactive-shadow-hybrid-v1' else ''))

 def resizeEvent(self,event):
  super().resizeEvent(event)
  if hasattr(self,'inspector'):
   self.inspector.setFixedWidth(248 if self.width()<1000 else 280)
   self.histogram.setFixedHeight(100 if self.height()<470 else 140)
