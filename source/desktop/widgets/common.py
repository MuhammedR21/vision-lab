from PySide6.QtWidgets import QFrame,QVBoxLayout,QLabel,QPushButton,QFileDialog,QTableWidgetItem,QHeaderView,QAbstractItemView
from PySide6.QtCore import Qt

def label(text,kind=None,wrap=False):
 w=QLabel(text);w.setWordWrap(wrap)
 if kind:w.setObjectName(kind)
 return w

def card(title=None):
 w=QFrame();w.setObjectName('card');layout=QVBoxLayout(w);layout.setContentsMargins(15,13,15,13);layout.setSpacing(10)
 if title:layout.addWidget(label(title,'cardTitle',True))
 return w,layout

def button(text,callback=None,primary=False):
 w=QPushButton(text)
 if primary:w.setObjectName('primary')
 if callback:w.clicked.connect(callback)
 return w

def dialog_path(parent,title,save=False,filter='Görüntüler (*.jpg *.jpeg *.png)'):
 d=QFileDialog(parent,title);d.setOption(QFileDialog.DontUseNativeDialog,True);d.setNameFilter(filter)
 d.setLabelText(QFileDialog.LookIn,'Dizin:');d.setLabelText(QFileDialog.FileName,'Dosya adı:');d.setLabelText(QFileDialog.FileType,'Dosya türü:');d.setLabelText(QFileDialog.Accept,'Kaydet' if save else 'Aç');d.setLabelText(QFileDialog.Reject,'İptal')
 if save:d.setAcceptMode(QFileDialog.AcceptSave);d.setOption(QFileDialog.DontConfirmOverwrite,True)
 else:d.setFileMode(QFileDialog.ExistingFile)
 return d.selectedFiles()[0] if d.exec() else None

def fill_table(table,headers,rows):
 table.clear();table.setColumnCount(len(headers));table.setHorizontalHeaderLabels(headers);table.setRowCount(len(rows));table.setEditTriggers(QAbstractItemView.NoEditTriggers)
 for i,row in enumerate(rows):
  for j,v in enumerate(row):
   text='—' if v is None else f'{v:.4f}' if isinstance(v,float) else str(v)
   item=QTableWidgetItem(text);item.setToolTip(text);table.setItem(i,j,item)
 table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents);table.horizontalHeader().setStretchLastSection(True);table.verticalHeader().setVisible(False)

def reference_value(metrics,key):
 value=metrics.get(key)
 if value is not None:return value
 if key=='psnr_db' and metrics.get('reference_status','').startswith('Pikseller aynı'):return '∞ (eş pikseller)'
 return 'Referans gerekli'
