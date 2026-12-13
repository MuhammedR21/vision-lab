"""Read-only presentation of approved scientific artifacts."""
import math,textwrap
from PySide6.QtWidgets import (QWidget,QVBoxLayout,QHBoxLayout,QComboBox,QTableWidget,
 QDialog,QTabBar,QStackedWidget,QSplitter,QHeaderView,QSizePolicy)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter,QPixmap
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from ..widgets.common import label,button,fill_table
from lowlight.results import GROUPS,read_table,artifact,figures

SECTIONS=['Yöntem Karşılaştırması','Renk Uzayı Analizi','Parametre ve Ablasyon Analizi','Görsel Sonuçlar']
SPACE_NAMES={'rgb':'RGB kanalları','bgr':'RGB kanalları','lab':'Lab L*','hsv':'HSV V','ycrcb':'YCrCb Y'}
LEGACY_NAMES={'original':'Orijinal','he_lab':'Histogram Eşitleme · Lab L*','gamma_bgr':'Gamma Düzeltme · RGB',
 'clahe_lab':'CLAHE · Lab L*','log_bgr':'Logaritmik Dönüşüm','ssr_luminance':'Tek Ölçekli Retinex (SSR)',
 'msr_luminance':'Çok Ölçekli Retinex (MSR)','lime_inspired':'LIME Esinli Yöntem','inverted_dcp':'Ters Karanlık Kanal (DCP)',
 'fixed_hybrid':'Sabit Hibrit · eski','adaptive_hybrid':'Uyarlamalı Hibrit · eski','denoised_hybrid':'Bilateral Hibrit · eski'}
HYBRID_NAMES={'adaptive-gamma-adaptive-clahe':'Uyarlamalı Gamma + Uyarlamalı CLAHE',
 'adaptive-gamma-fixed-clahe':'Uyarlamalı Gamma + Sabit CLAHE','fixed-gamma-adaptive-clahe':'Sabit Gamma + Uyarlamalı CLAHE',
 'fixed-gamma-fixed-clahe':'Sabit Gamma + Sabit CLAHE','bilateral-adaptive':'Uyarlamalı Hibrit + Bilateral',
 'fixed-p0p4':'Gamma · p=0.4','fixed-p0p5':'Gamma · p=0.5','legacy-adaptive':'Uyarlamalı Hibrit · eski',
 'matched-adaptive-clahe':'Eşlenmiş Uyarlamalı CLAHE','matched-adaptive-gamma':'Eşlenmiş Uyarlamalı Gamma',
 'matched-fixed':'Eşlenmiş Sabit Hibrit','original':'Orijinal','reverse-adaptive':'Ters Sıralı Uyarlamalı Hibrit',
 'standalone-clahe':'Tek Başına CLAHE'}
CONTRAST_NAMES={'gamma-adaptation':'Gamma uyarlaması','clahe-adaptation':'CLAHE uyarlaması',
 'gamma-at-adaptive-clahe':'Uyarlamalı CLAHE altında Gamma etkisi','clahe-at-adaptive-gamma':'Uyarlamalı Gamma altında CLAHE etkisi',
 'reverse-order':'İşlem sırasının etkisi','bilateral':'Bilateral filtrenin etkisi','revised-minus-legacy':'Yeni hibrit − eski hibrit',
 'hybrid-minus-locked-gamma':'Hibrit − kilitli Gamma','hybrid-minus-p04':'Hibrit − Gamma p=0.4',
 'hybrid-minus-standalone-clahe':'Hibrit − tek başına CLAHE','hybrid-minus-matched-fixed':'Hibrit − eşlenmiş sabit hibrit',
 'matched-gamma-adaptation':'Eşlenmiş Gamma uyarlaması','matched-clahe-adaptation':'Eşlenmiş CLAHE uyarlaması',
 'matched-gamma-at-adaptive-clahe':'Eşlenmiş Gamma etkisi · uyarlamalı CLAHE',
 'matched-clahe-at-adaptive-gamma':'Eşlenmiş CLAHE etkisi · uyarlamalı Gamma',
 'standard-interaction':'Standart etkileşim','matched-interaction':'Eşlenmiş etkileşim'}
DATASETS={'development':'Sentetik geliştirme · 5 sahne / 30 koşul','validation':'İncelenmiş sentetik doğrulama · 4 sahne / 24 koşul',
 'real-lol-inspected':'LOL eval15 · incelenmiş gerçek 15 çift','real-mef':'MEF · gerçek referanssız 17 sahne',
 'real-small':'SMALL · gerçek referanssız 5 eğitim sahnesi'}
METRICS={'psnr_db':('PSNR (dB) ↑',('mean_psnr_db','psnr_db_mean')),'ssim':('SSIM ↑',('mean_ssim','ssim_mean')),
 'niqe':('NIQE ↓',('niqe_mean',)),'brisque':('BRISQUE ↓',('brisque_mean',)),
 'chroma_rms_change':('Kroma değişimi',('chroma_rms_change_mean',)),
 'mean_luma':('Parlaklık (Y)',('mean_luma_mean',)),'std_luma':('Kontrast (σ)',('std_luma_mean',)),
 'entropy_bits':('Entropi (bit)',('entropy_bits_mean',)),'runtime_ms':('Süre (ms) ↓',('mean_ms',))}
LIMITS=('Hibrit her koşulda üstün değildir; NIQE ve BRISQUE çelişebilir. Bilateral filtre ayrıntı kaybı oluşturabilir. '
 'LOL eval15 önceden incelenmiştir. Sentetik doğrulama el değmemiş test değildir. SMALL doğal çiftleri geometrik olarak sertifikalı değildir; '
 'yalnız referanssız ve nitel yorumlanır. Özgün çözünürlük ile max320 ve gerçek ile sentetik sonuçlar ortak sıralamada birleştirilmez. '
 'Retinex ve LIME esinli varyantlar tam kanonik uygulamalar değildir. Süre karşılaştırması yalnız adil ek ölçüm grubunda yapılır.')

def display_name(value):
 if value in LEGACY_NAMES:return LEGACY_NAMES[value]
 if value in CONTRAST_NAMES:return CONTRAST_NAMES[value]
 if value.startswith('hybrid-v3.lab-l.'):return HYBRID_NAMES.get(value.split('.')[-1],value)+' · Lab L*'
 parts=value.split('-')
 if len(parts)>1 and parts[0] in ('he','gamma','clahe'):
  name={'he':'Histogram Eşitleme','gamma':'Gamma Düzeltme','clahe':'CLAHE'}[parts[0]]+' · '+SPACE_NAMES.get(parts[1],parts[1])
  for part in parts[2:]:
   if part.startswith('p'):name+=' · p='+part[1:]
   elif part.startswith('c'):name+=' · sınır='+part[1:]
   elif part.startswith('t'):name+=' · '+part[1:]+'×'+part[1:]
  return name
 return value

class FigureView(QWidget):
 def __init__(self):super().__init__();self.pix=QPixmap();self.setMinimumSize(200,180);self.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Expanding)
 def paintEvent(self,event):
  if self.pix.isNull():return
  p=QPainter(self);p.setRenderHint(QPainter.SmoothPixmapTransform);size=self.pix.size().scaled(self.size(),Qt.KeepAspectRatio);p.drawPixmap((self.width()-size.width())//2,(self.height()-size.height())//2,size.width(),size.height(),self.pix)

class ResultsPage(QWidget):
 def __init__(self,window):
  super().__init__();self.window=window;self.filtered_rows=[];self.chart_values=[]
  self.setStyleSheet("""QPushButton,QComboBox {padding:5px 9px;min-height:18px;}
   QTabBar::tab {background:#EDF3F8;color:#172438;padding:9px 11px;border-bottom:3px solid transparent;}
   QTabBar::tab:selected {background:white;color:#007F88;border-bottom:3px solid #008C95;}
   QTableWidget {background:white;gridline-color:#E8EEF3;font-size:12px;}
   QHeaderView::section {background:#EDF5F7;padding:5px;border:0;color:#172438;}""")
  outer=QVBoxLayout(self);outer.setContentsMargins(0,0,0,0);outer.setSpacing(8)
  self.sections=QTabBar();self.sections.setExpanding(False);self.sections.setAccessibleName('Sonuç bölümleri')
  for title in SECTIONS:self.sections.addTab(title)
  outer.addWidget(self.sections)
  self.context=label('','muted',True);outer.addWidget(self.context)
  self.controls=QWidget();row=QHBoxLayout(self.controls);row.setContentsMargins(0,0,0,0);row.setSpacing(7)
  self.group=QComboBox();self.group.setAccessibleName('Deney grubu');self.group.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon);self.group.setMinimumContentsLength(20)
  self.dataset=QComboBox();self.dataset.setAccessibleName('Ayrı veri rolü');self.metric_selector=QComboBox();self.metric_selector.setAccessibleName('Gösterilen ölçüt')
  row.addWidget(self.group,2);row.addWidget(self.dataset,1);row.addWidget(self.metric_selector,1)
  self.details=button('Ayrıntılı Tablo',self.full_table);row.addWidget(self.details);self.export_button=button('CSV Kaydet',self.export);row.addWidget(self.export_button);outer.addWidget(self.controls)
  self.content=QStackedWidget();outer.addWidget(self.content,1)
  analysis=QSplitter(Qt.Horizontal);self.chart_figure=Figure(facecolor='white',layout='constrained');self.chart=FigureCanvasQTAgg(self.chart_figure);self.chart.setMinimumWidth(300);analysis.addWidget(self.chart)
  self.table=QTableWidget();self.table.setMinimumWidth(280);analysis.addWidget(self.table);analysis.setStretchFactor(0,3);analysis.setStretchFactor(1,2);analysis.setSizes([600,400]);self.content.addWidget(analysis)
  visual=QWidget();vl=QVBoxLayout(visual);vl.setContentsMargins(0,0,0,0);vl.setSpacing(6)
  figures_row=QHBoxLayout();self.figure_records=figures();self.figure=QComboBox();self.figure.setAccessibleName('Onaylı bilimsel şekil');self.figure.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon);self.figure.setMinimumContentsLength(30)
  # Keep every approved figure, with success and both failure examples discoverable first.
  order={'F12_SUCCESS':0,'F13_SYNTHETIC_FAILURE':1,'F14_REAL_FAILURE':2}
  for record in sorted(self.figure_records,key=lambda r:order.get(r['id'],3)):self.figure.addItem(record['caption'],record)
  figures_row.addWidget(self.figure,1);figures_row.addWidget(button('Büyük Göster',self.full_figure));vl.addLayout(figures_row)
  self.view=FigureView();vl.addWidget(self.view,1);self.caption=label('','muted',True);vl.addWidget(self.caption);self.content.addWidget(visual)
  footer=QHBoxLayout();self.caution=label('Salt okunur onaylı sonuçlar · Hibrit her koşulda üstün değildir.','muted');footer.addWidget(self.caution,1);footer.addWidget(button('Bilimsel Notlar',self.show_limits));outer.addLayout(footer)
  self.sections.currentChanged.connect(self.change_section);self.group.currentIndexChanged.connect(self.load_group);self.dataset.currentIndexChanged.connect(self.render);self.metric_selector.currentIndexChanged.connect(self.render);self.figure.currentIndexChanged.connect(self.show_figure)
  self.change_section(0);self.show_figure()

 def change_section(self,index):
  visual=index==3;self.controls.setVisible(not visual);self.content.setCurrentIndex(1 if visual else 0)
  if visual:self.show_figure();return
  wanted=[('T01','T06','T16','T17','T18','T19','T20'),('T10',),('T08','T09','T26','T21')][index]
  self.group.blockSignals(True);self.group.clear()
  for title,file in GROUPS.items():
   if file.startswith(wanted):self.group.addItem(title,file)
  self.group.blockSignals(False);self.load_group()

 def load_group(self):
  self.filename=self.group.currentData();self.rows=read_table(self.filename);self.group.setToolTip(self.group.currentText())
  self.dataset.blockSignals(True);self.dataset.clear()
  for key in dict.fromkeys(r.get('dataset') for r in self.rows if r.get('dataset')):self.dataset.addItem(DATASETS.get(key,key),key)
  self.dataset.setVisible(bool(self.dataset.count()));self.dataset.blockSignals(False)
  self.metric_selector.blockSignals(True);previous=self.metric_selector.currentData();self.metric_selector.clear()
  for key,(title,columns) in METRICS.items():
   if self.filename.startswith('T26') and any(r['metric']==key for r in self.rows) or not self.filename.startswith('T26') and any(any(r.get(c) not in (None,'') for c in columns) for r in self.rows):self.metric_selector.addItem(title,key)
  if self.metric_selector.findData(previous)>=0:self.metric_selector.setCurrentIndex(self.metric_selector.findData(previous))
  self.metric_selector.blockSignals(False);self.render()

 def render(self):
  rows=self.rows
  if self.dataset.count():rows=[r for r in rows if r.get('dataset')==self.dataset.currentData()]
  metric=self.metric_selector.currentData();ablation=self.filename.startswith('T26')
  if ablation:rows=[r for r in rows if r['metric']==metric]
  self.filtered_rows=rows;self.chart_values=[];names=[];data=[]
  for r in rows:
   raw=r.get('config',r.get('method',r.get('comparison','')));name=display_name(raw);names.append(name)
   columns=('scene_mean_delta',) if ablation else METRICS[metric][1]
   value=next((r[c] for c in columns if r.get(c) not in ('',None)),None)
   try:value=float(value) if value is not None else None
   except ValueError:value=None
   if value is not None and not math.isfinite(value):value=None
   self.chart_values.append(value)
   n=r.get('conditions',r.get('n_complete',r.get('n_success',r.get('n','—'))))
   expected=r.get('n_expected');coverage=str(n)+('/'+expected if expected else '')
   data.append([name,coverage,value,r.get('ci95','')])
  headers=['Yöntem / ayar','Kapsam',('Sahne farkı · ' if ablation else '')+self.metric_selector.currentText()]
  if ablation:headers+=['Betimleyici %95 aralık']
  fill_table(self.table,headers,[r if ablation else r[:3] for r in data]);self.table.horizontalHeader().setSectionResizeMode(0,QHeaderView.Stretch);self.table.verticalHeader().setDefaultSectionSize(27)
  for i,r in enumerate(rows):self.table.item(i,0).setToolTip(names[i]+'\nKaynak kodu: '+r.get('config',r.get('method',r.get('comparison',''))))
  role=self.dataset.currentText() if self.dataset.count() else ''
  protocol=self.group.currentText()+(' · '+role if role else '')
  if self.filename.startswith('T26'):protocol+=' · max320 · sahne düzeyinde eşlenik farklar'
  note='Kayıtlı sonuçlar; canlı görüntü ölçümü değildir.'
  if self.filename.startswith('T26'):note+=' Fark ilk yöntem eksi kontroldür; pozitif NIQE/BRISQUE farkı kötüleşmedir. Aralıklar anlamlılık testi değildir.'
  elif self.filename.startswith('T21'):note+=' Tek CPU iş parçacığı · 1 ısınma / 3 tekrarın medyanı · yalnız iyileştirme.'
  elif self.filename.startswith(('T16','T17','T18','T19','T20')):note+=' Tanılama süreleri hız karşılaştırması için kullanılmaz.'
  self.context.setText(protocol+'\n'+note);self.context.setToolTip('\n'.join(dict.fromkeys(r.get('evidence_context','') for r in rows)))
  self.draw_chart(names,ablation)

 def draw_chart(self,names,ablation):
  self.chart_figure.clear();ax=self.chart_figure.add_subplot(111)
  values=[v if v is not None else 0 for v in self.chart_values]
  bars=ax.barh(range(len(names)),values,color='#008C95',height=.64)
  for bar,value in zip(bars,self.chart_values):
   if value is None:bar.set_visible(False);ax.text(0,bar.get_y()+bar.get_height()/2,'Kullanılamıyor',fontsize=8,va='center',color='#687B8E')
  ax.set_yticks(range(len(names)),['\n'.join(textwrap.wrap(name,34)) for name in names],fontsize=8);ax.invert_yaxis()
  ax.set_xlabel(('Sahne farkı · ' if ablation else '')+self.metric_selector.currentText(),fontsize=9,color='#172438');ax.tick_params(axis='x',labelsize=8);ax.set_axisbelow(True);ax.grid(axis='x',color='#E4ECF2');ax.axvline(0,color='#687B8E',linewidth=.7)
  for spine in ax.spines.values():spine.set_visible(False)
  self.chart.draw_idle()

 def full_table(self):
  dialog=QDialog(self);dialog.setWindowTitle('VISION LAB — Ayrıntılı onaylı tablo');layout=QVBoxLayout(dialog);layout.addWidget(label(self.context.text(),'muted',True));table=QTableWidget();rows=self.filtered_rows;keys=list(rows[0]) if rows else []
  titles={'config':'Yöntem / ayar','method':'Yöntem','comparison':'Eşlenik karşılaştırma','dataset':'Veri rolü','metric':'Ölçüt','source_path':'Kaynak dosya','source_sha256':'Kaynak SHA-256','evidence_context':'Kaynak protokolü'}
  def show(key,value):
   if key in ('config','method','comparison'):return display_name(value)
   if key=='dataset':return DATASETS.get(value,value)
   return value
  fill_table(table,[titles.get(k,k) for k in keys],[[show(k,r[k]) for k in keys] for r in rows]);layout.addWidget(table);layout.addWidget(button('CSV Kaydet',self.export));layout.addWidget(button('Kapat',dialog.close));dialog.resize(1120,650);dialog.exec()

 def show_figure(self):
  r=self.figure.currentData()
  if r is None:return
  self.view.pix=QPixmap(str(artifact(r['png'])));self.view.update();self.caption.setText(r['caption']);self.caption.setToolTip('Kaynak: '+r['png']+'\nSeçim kuralı: '+r['selection_rule'])
  if self.sections.currentIndex()==3:
   self.context.setText('Onaylı özgün şekil · '+ ' · '.join(r['contexts'])+'\nBaşarı ve başarısızlık örnekleri temsili dağılım değildir; seçimleri mevcut katalogda kayıtlıdır.')

 def full_figure(self):
  d=QDialog(self);d.setWindowTitle('VISION LAB — Onaylı bilimsel şekil');l=QVBoxLayout(d);v=FigureView();v.pix=self.view.pix;l.addWidget(v);l.addWidget(button('Kapat',d.close));d.resize(1100,740);d.exec()

 def show_limits(self):
  d=QDialog(self);d.setWindowTitle('Bilimsel Notlar');l=QVBoxLayout(d);l.addWidget(label(LIMITS,None,True));l.addWidget(button('Kapat',d.close));d.resize(640,300);d.exec()

 def export(self):self.window.save_bytes(artifact(self.filename).read_bytes(),'Onaylı tabloyu kaydet','CSV (*.csv)','.csv')
