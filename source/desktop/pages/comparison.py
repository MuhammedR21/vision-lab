"""Compact comparison UI; enhancement and metric services remain unchanged."""
import math
from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter,QColor
from PySide6.QtWidgets import (QWidget,QVBoxLayout,QHBoxLayout,QGridLayout,QCheckBox,
 QTableWidget,QScrollArea,QFrame,QToolButton,QMenu,QWidgetAction,QHeaderView,QSizePolicy,QLabel)
from ..widgets.common import label,button,fill_table,reference_value
from ..widgets.viewer import ComparisonViewer
from ..widgets.controls import UI_METHODS as METHODS

class PanelTitle(QLabel):
 def __init__(self,text):
  super().__init__(text);self.full_text=text;self.setObjectName('panelTitle');self.setToolTip(text);self.setMinimumWidth(0);self.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Fixed)
 def resizeEvent(self,event):
  super().resizeEvent(event);self.setText(self.fontMetrics().elidedText(self.full_text,Qt.ElideRight,max(0,self.width()-16)))

class PanelViewer(ComparisonViewer):
 def __init__(self):
  super().__init__();self.setToolTip('Tekerlek: yakınlaştır · Sürükle: kaydır · Çift tık: sığdır')
 def paintEvent(self,event):
  if self.mode=='enhanced' and self.enhanced is None:
   painter=QPainter(self);painter.fillRect(self.rect(),QColor('#0F2133'));painter.setPen(QColor('#BCD0DF'));painter.drawText(self.rect(),Qt.AlignCenter,'Karşılaştırmaya hazır');return
  super().paintEvent(event)
 def badge(self,painter,text,x):
  # Each panel already has its method title immediately above the image.
  pass

class ComparisonPage(QWidget):
 def __init__(self,window):
  super().__init__();self.window=window;self.rows=[];self.panel_boxes=[];self.viewers=[];self.columns=0
  self.setStyleSheet("""
   QPushButton,QToolButton {padding:5px 9px;min-height:18px;border-radius:6px;}
   QFrame#comparisonPanel,QFrame#comparisonControls {background:white;border:1px solid #DCE5EE;border-radius:8px;}
   QLabel#panelTitle {font-size:12px;font-weight:650;color:#172438;}
   QTableWidget {background:white;font-size:12px;gridline-color:#E8EEF3;border:1px solid #DCE5EE;}
   QHeaderView::section {background:#EDF5F7;color:#172438;padding:5px;border:0;}
  """)
  outer=QVBoxLayout(self);outer.setContentsMargins(0,0,0,0);outer.setSpacing(8)
  self.top=QFrame();self.top.setObjectName('comparisonControls');tl=QVBoxLayout(self.top);tl.setContentsMargins(9,7,9,7);tl.setSpacing(6)
  toolbar=QHBoxLayout();toolbar.setSpacing(8)
  self.selector=QToolButton();self.selector.setPopupMode(QToolButton.InstantPopup);self.selector.setAccessibleName('Karşılaştırılacak yöntemler')
  menu=QMenu(self.selector);choices=QWidget();choices_layout=QVBoxLayout(choices);choices_layout.setContentsMargins(12,8,12,8);choices_layout.setSpacing(8)
  choices_layout.addWidget(label('En fazla dört yöntem seçin','muted'));self.methods={}
  for key,name in METHODS.items():
   check=QCheckBox(name);check.setChecked(key in ('he','clahe','gamma','selected'));self.methods[key]=check;choices_layout.addWidget(check)
   check.toggled.connect(lambda checked,k=key:self.selection_changed(k,checked))
  action=QWidgetAction(menu);action.setDefaultWidget(choices);menu.addAction(action);self.selector.setMenu(menu)
  toolbar.addWidget(self.selector);self.input_info=label('Geçerli görüntü','muted');toolbar.addWidget(self.input_info);toolbar.addStretch()
  self.run=button('Karşılaştır',self.run_selected,True);self.run.setToolTip('Seçilen yöntemleri doğrulanmış varsayılan ayarlarıyla aynı görüntüye uygular.');toolbar.addWidget(self.run)
  self.export=button('CSV Kaydet',window.export_comparison);self.export.setEnabled(False);toolbar.addWidget(self.export);tl.addLayout(toolbar)
  self.advanced=QToolButton();self.advanced.setText('Gelişmiş · hizalı referans');self.advanced.setCheckable(True);self.advanced.setArrowType(Qt.RightArrow);self.advanced.setToolButtonStyle(Qt.ToolButtonTextBesideIcon);tl.addWidget(self.advanced,0,Qt.AlignLeft)
  self.reference_controls=QWidget();refs_layout=QVBoxLayout(self.reference_controls);refs_layout.setContentsMargins(0,0,0,0);refs_layout.setSpacing(5)
  refs=QHBoxLayout();refs.addWidget(button('Referans Yükle',window.choose_reference));refs.addWidget(button('Kaldır',window.clear_reference));self.ref=label('Referans gerekli','muted');refs.addWidget(self.ref,1);refs_layout.addLayout(refs)
  self.aligned=QCheckBox('Aynı sahneyi ve piksel düzeyinde hizalamayı doğruluyorum');self.aligned.setToolTip('Eşit boyut hizalama kanıtı değildir. PSNR ve SSIM yalnız boyutları eşleşen ve hizalaması doğrulanan referansla gösterilir.');self.aligned.toggled.connect(window.reference_confirmation);refs_layout.addWidget(self.aligned)
  self.reference_controls.hide();self.advanced.toggled.connect(self.toggle_advanced);tl.addWidget(self.reference_controls);outer.addWidget(self.top)
  self.panels=QWidget();self.panels_layout=QGridLayout(self.panels);self.panels_layout.setContentsMargins(0,0,0,0);self.panels_layout.setSpacing(8)
  self.scroll=QScrollArea();self.scroll.setWidgetResizable(True);self.scroll.setFrameShape(QFrame.NoFrame);self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff);self.scroll.setWidget(self.panels);outer.addWidget(self.scroll,1)
  self.table=QTableWidget();self.table.setToolTip('Gerçek çıktı ölçümleri. Parlaklık: ortalama Y; kontrast: Y standart sapması (0–255). Süre: tek iyileştirme çağrısı, metrik hesabı hariç. Orijinal görüntü yalnız görsel karşılaştırma içindir.');outer.addWidget(self.table)
  self.update_selection();self.reset()

 def toggle_advanced(self,expanded):
  self.reference_controls.setVisible(expanded);self.advanced.setArrowType(Qt.DownArrow if expanded else Qt.RightArrow)

 def selected_methods(self):return [key for key,check in self.methods.items() if check.isChecked()]

 def selection_changed(self,key,checked):
  if checked and len(self.selected_methods())>4:
   self.methods[key].blockSignals(True);self.methods[key].setChecked(False);self.methods[key].blockSignals(False)
  self.update_selection();self.reset()

 def update_selection(self):
  selected=self.selected_methods();self.selector.setText(f'Yöntemler · {len(selected)}/4');self.selector.setToolTip('\n'.join(METHODS[key] for key in selected) or 'En az bir yöntem seçin.')
  for key,check in self.methods.items():check.setEnabled(check.isChecked() or len(selected)<4)
  self.run.setEnabled(bool(selected) and not self.window.busy)

 def run_selected(self):
  if 1<=len(self.selected_methods())<=4:self.window.run_comparison()

 def reference_suitable(self):
  return self.window.image is not None and self.window.reference is not None and self.window.aligned and self.window.reference.shape==self.window.image.shape

 def reset(self):
  self.rows=[];self.export.setEnabled(False);self.populate_table([]);self.build_panels(self.window.image,[])

 def build_panels(self,original,rows):
  while self.panels_layout.count():self.panels_layout.takeAt(0)
  for box in self.panel_boxes:box.hide();box.deleteLater()
  self.panel_boxes=[];self.viewers=[]
  results={r['method']:r for r in rows}
  keys=['original']+([r['method'] for r in rows] if rows else self.selected_methods())
  for key in keys:
   box=QFrame();box.setObjectName('comparisonPanel');box.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Expanding);lay=QVBoxLayout(box);lay.setContentsMargins(1,5,1,1);lay.setSpacing(5)
   title=PanelTitle('Orijinal' if key=='original' else METHODS[key]);title.setContentsMargins(8,0,8,0);lay.addWidget(title)
   viewer=PanelViewer();viewer.setMinimumSize(190,180);viewer.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Expanding)
   viewer.set_images(original,results[key]['image'] if key in results else None);viewer.set_mode('original' if key=='original' else 'enhanced');lay.addWidget(viewer,1)
   self.panel_boxes.append(box);self.viewers.append(viewer)
  if original is not None:self.input_info.setText(f'{original.shape[1]} × {original.shape[0]} piksel')
  self.reflow()

 def reflow(self):
  image=self.window.image;portrait=image is not None and image.shape[0]>image.shape[1]*1.1
  columns=min(len(self.panel_boxes),(5 if portrait else 3) if self.width()>=1000 else 2 if self.width()>=650 else 1)
  while self.panels_layout.count():self.panels_layout.takeAt(0)
  for i in range(5):self.panels_layout.setColumnStretch(i,0);self.panels_layout.setRowStretch(i,0)
  for i,box in enumerate(self.panel_boxes):self.panels_layout.addWidget(box,i//columns,i%columns)
  for i in range(columns):self.panels_layout.setColumnStretch(i,1)
  for i in range(math.ceil(len(self.panel_boxes)/columns)):self.panels_layout.setRowStretch(i,1)
  self.columns=columns

 def populate_table(self,rows):
  headers=['Yöntem','NIQE','BRISQUE','Parlaklık (Y)','Kontrast (σ)','Süre (ms)'];data=[];paired=self.reference_suitable()
  if paired:headers+=['PSNR (dB)','SSIM']
  def score(value):return 'Kullanılamıyor' if value is None or isinstance(value,(int,float)) and not math.isfinite(value) else value
  for r in rows:
   m=r['metrics'];values=[METHODS[r['method']],score(m.get('niqe')),score(m.get('brisque')),score(m.get('mean_luma')),score(m.get('std_luma')),score(r['runtime_ms'])]
   if paired:values += [reference_value(m,'psnr_db'),reference_value(m,'ssim')]
   data.append(values)
  fill_table(self.table,headers,data);self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch);self.table.horizontalHeader().setSectionResizeMode(0,QHeaderView.Interactive);self.table.setColumnWidth(0,230 if self.width()>=1000 else 190);self.table.horizontalHeader().setStretchLastSection(False)
  self.table.verticalHeader().setDefaultSectionSize(25);self.table.setFixedHeight(32+25*max(1,len(rows))+4)
  for i,r in enumerate(rows):
   for column,key in [(1,'niqe'),(2,'brisque')]:self.table.item(i,column).setToolTip(r['metrics'].get(key+'_status','Hesaplama durumu belirtilmedi.'))
   if paired:
    for column in (6,7):self.table.item(i,column).setToolTip(r['metrics'].get('reference_status',''))

 def display(self,rows,original):
  self.rows=rows;self.build_panels(original,rows);self.populate_table(rows);self.export.setEnabled(bool(rows))

 def resizeEvent(self,event):
  super().resizeEvent(event)
  if self.panel_boxes:self.reflow()
