from PySide6.QtWidgets import QFrame,QVBoxLayout,QPushButton,QHBoxLayout,QScrollArea,QWidget
from .widgets.common import label
from .theme import icon
PAGES=['Görüntü İyileştirme','Yöntem Karşılaştırması','Deney Sonuçları']
class Navigation(QFrame):
 def __init__(self,callback):
  super().__init__();self.setObjectName('sidebar');self.setFixedWidth(224);shell=QVBoxLayout(self);shell.setContentsMargins(0,0,0,0);scroll=QScrollArea();scroll.setWidgetResizable(True);content=QWidget();content.setObjectName('sidebarContent');content.setStyleSheet('QWidget#sidebarContent {background:#0B1D30;}');scroll.setWidget(content);shell.addWidget(scroll);l=QVBoxLayout(content);l.setContentsMargins(17,25,17,22);l.setSpacing(9)
  brand=QHBoxLayout();logo=label('');logo.setPixmap(icon('layers','#4BD6D9').pixmap(32,32));brand.addWidget(logo);brand.addWidget(label('VISION','brand'));lab=label('LAB','brand');lab.setStyleSheet('color:#35D3D5;font-size:25px;font-weight:750;');brand.addWidget(lab);brand.addStretch();l.addLayout(brand);l.addWidget(label('Düşük Işıklı\nGörüntü İyileştirme','muted',True));l.addSpacing(28);self.buttons=[]
  for i,(title,kind) in enumerate(zip(PAGES,['image','compare','chart'])):
   b=QPushButton(title);b.setObjectName('nav');b.setCheckable(True);b.setIcon(icon(kind,'#D4F3F3'));b.setToolTip(title);b.clicked.connect(lambda checked=False,index=i:callback(index));l.addWidget(b);self.buttons.append(b)
  l.addStretch();l.addWidget(label('PROJE BİLGİSİ','cardTitle'));l.addWidget(label('Sayısal Görüntü İşleme\nDönem Projesi\n\nMuhammed Muhammed\n230205922','muted',True));l.addSpacing(12);l.addWidget(label('YEREL ÇALIŞMA\nBilimsel politika dondurulmuştur.','muted',True));self.select(0)
 def select(self,index):
  for i,b in enumerate(self.buttons):b.setChecked(i==index)
