"""Public desktop choices; research configuration identifiers stay in the engine."""
from PySide6.QtWidgets import QWidget,QVBoxLayout,QGridLayout,QComboBox,QCheckBox
from lowlight.algorithms import SPACES,supported_spaces
from lowlight.recommended import DEFAULT_STRENGTH
from .common import label,button

UI_METHODS={
 'he':'Histogram Eşitleme',
 'clahe':'CLAHE',
 'gamma':'Gamma Düzeltme',
 'log':'Logaritmik Dönüşüm',
 'ssr':'Tek Ölçekli Retinex (SSR)',
 'msr':'Çok Ölçekli Retinex (MSR)',
 'lime':'LIME Esinli Yöntem',
 'dcp':'Ters Karanlık Kanal (DCP)',
 'selected':'Önerilen Hibrit Yöntem',
}

class Controls(QWidget):
 def __init__(self,callback):
  super().__init__();layout=QVBoxLayout(self);layout.setContentsMargins(0,0,0,0);layout.setSpacing(0)
  self.grid=QGridLayout();self.grid.setContentsMargins(0,0,0,0);self.grid.setHorizontalSpacing(10);self.grid.setVerticalSpacing(4);layout.addLayout(self.grid)
  self.method=QComboBox();self.method.setAccessibleName('İyileştirme yöntemi');self.method.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon);self.method.setMinimumContentsLength(20)
  for key,name in UI_METHODS.items():self.method.addItem(name,key)
  self.method.setCurrentIndex(self.method.findData('selected'))
  self.method_label=label('Yöntem','muted')
  self.space=QComboBox();self.space.setAccessibleName('Renk uzayı');self.space.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon);self.space.setMinimumContentsLength(8)
  self.gamma=QComboBox();self.gamma.addItems(['0.4','0.5','0.7']);self.gamma.setCurrentText('0.5');self.gamma.setAccessibleName('Doğrudan gamma üssü');self.gamma.setToolTip('Doğrudan üs p. p<1 aydınlatır; eski ters gamma=1/p.')
  self.clip=QComboBox();self.clip.addItems(['2','3','4']);self.clip.setAccessibleName('CLAHE clipLimit');self.clip.setToolTip('Yerel histogramın kontrast sınırlama değeri (clipLimit).')
  self.tiles=QComboBox();self.tiles.addItems(['8 × 8','16 × 16']);self.tiles.setAccessibleName('CLAHE bölge sayısı');self.tiles.setToolTip('Her yöndeki bölge sayısı; piksel boyutu değildir.')
  self.strength=QComboBox();self.strength.setAccessibleName('Etki Düzeyi')
  for title,key in [('Hafif','light'),('Dengeli','balanced'),('Güçlü','strong')]:self.strength.addItem(title,key)
  self.strength.setCurrentIndex(self.strength.findData(DEFAULT_STRENGTH));self.strength.setToolTip('Hafif varsayılandır. Güçlü etki çok karanlık görüntülerde gürültüyü de belirginleştirebilir.')
  self.field_labels={key:label(title,'muted') for key,title in [('space','Renk uzayı'),('gamma','Gamma üssü · p'),('clip','clipLimit'),('tiles','Bölge sayısı'),('strength','Etki Düzeyi')]}
  self.bilateral=QCheckBox('Bilateral filtre');self.bilateral.setToolTip('Doğrulanmış sabitler: d=5, σcolor=15, σspace=3.')
  self.note=label('');self.note.hide()
  self.run=button('İyileştir',callback,True);self.run.setMinimumWidth(132);self.run.setMaximumWidth(160)
  for widget in [self.method,self.method_label,self.space,self.gamma,self.clip,self.tiles,self.strength,self.bilateral,self.note,self.run,*self.field_labels.values()]:widget.setParent(self)
  self.method.currentIndexChanged.connect(self.method_changed);self.method_changed()

 def arrange(self):
  if not hasattr(self,'grid'):return
  while self.grid.count():self.grid.takeAt(0)
  self.grid.addWidget(self.method_label,0,0);self.grid.addWidget(self.method,1,0);self.grid.setColumnStretch(0,1)
  key=self.method.currentData();fields={'he':['space'],'gamma':['space','gamma'],'clahe':['space','clip','tiles'],'selected':['strength']}.get(key,[])
  for column,field in enumerate(fields,1):
   self.grid.addWidget(self.field_labels[field],0,column);self.grid.addWidget(getattr(self,field),1,column)
  if key=='selected':self.grid.addWidget(self.bilateral,1,2,1,2)
  self.grid.addWidget(self.run,1,4)
  for column in range(1,5):self.grid.setColumnStretch(column,0)

 def method_changed(self):
  key=self.method.currentData();self.method.setToolTip(UI_METHODS[key])
  for widget in (self.space,self.gamma,self.clip,self.tiles,self.strength,self.bilateral):widget.blockSignals(True)
  self.space.clear()
  for space in supported_spaces(key):self.space.addItem(SPACES[space],space)
  if self.space.findData('lab')>=0:self.space.setCurrentIndex(self.space.findData('lab'))
  self.gamma.setCurrentText('0.5');self.clip.setCurrentText('2');self.tiles.setCurrentIndex(0);self.strength.setCurrentIndex(self.strength.findData(DEFAULT_STRENGTH));self.bilateral.setChecked(False)
  relevant={'space':key in ('he','gamma','clahe'),'gamma':key=='gamma','clip':key=='clahe','tiles':key=='clahe','strength':key=='selected'}
  for field,visible in relevant.items():self.field_labels[field].setVisible(visible);getattr(self,field).setVisible(visible)
  self.space.setEnabled(self.space.count()>1);self.bilateral.setVisible(key=='selected')
  if key=='selected':text='Gölgeler uyarlamalı aydınlatılır; parlak alanlar ve kanal sınırları korunur. Etki düzeyleri canlı uygulamaya aittir; kayıtlı bilimsel sonuçları değiştirmez.'
  elif key=='gamma':text='p<1 görüntüyü aydınlatır. Eski ters gamma=1/p. Bu kontroller yalnız canlı gösterim içindir.'
  elif key=='clahe':text='Bölge sayısı piksel boyutu değildir. Elle yapılan seçimler yalnız canlı gösterim içindir.'
  elif key=='he':text='Histogram eşitleme seçilen renk uzayının ilgili kanalına uygulanır.'
  else:text='Bu yöntem doğrulanmış varsayılan ayarlarıyla çalışır.'
  self.note.setText(text);self.setToolTip(text);self.arrange()
  for widget in (self.space,self.gamma,self.clip,self.tiles,self.strength,self.bilateral):widget.blockSignals(False)

 def options(self):
  key=self.method.currentData();options={'space':self.space.currentData()}
  if key=='gamma':options['gamma']=float(self.gamma.currentText())
  elif key=='clahe':options.update(clip=int(self.clip.currentText()),tiles=16 if self.tiles.currentIndex()==1 else 8)
  elif key=='selected':options.update(bilateral=self.bilateral.isChecked(),strength=self.strength.currentData())
  return options
