"""VISION LAB native widget theme and original outline icon assets."""
from PySide6.QtGui import QIcon,QColor,QPixmap,QPainter,QPen,QPolygonF
from PySide6.QtCore import Qt,QPointF
STYLE="""
QWidget {font-family:'Segoe UI';font-size:13px;color:#172438;}
QMainWindow, QWidget#workspace {background:#F4F7FB;}
QFrame#sidebar {background:#0B1D30;border:0;}
QFrame#sidebar QLabel {color:#CED9E5;background:transparent;}
QLabel#brand {font-size:25px;font-weight:750;color:white;}
QLabel#title {font-size:27px;font-weight:750;}
QLabel#muted {color:#6D7C8D;}
QLabel#cardTitle {font-size:15px;font-weight:650;}
QFrame#card {background:white;border:1px solid #DFE7EF;border-radius:13px;}
QPushButton {background:#FFFFFF;border:1px solid #D7E1EB;border-radius:7px;padding:8px 12px;font-weight:550;min-height:18px;}
QPushButton:hover {background:#EAF5F6;border-color:#70BDC2;}
QPushButton:pressed {background:#D9EEF0;}
QPushButton:disabled {color:#9BA7B4;background:#EDF1F5;border-color:#E3E9EF;}
QPushButton#primary {background:#008C95;color:white;border:1px solid #008C95;}
QPushButton#primary:hover {background:#007680;}
QPushButton#primary:disabled {background:#8BBAC0;border-color:#8BBAC0;}
QPushButton#nav {background:transparent;border:0;color:#D4DFEB;text-align:left;padding:13px 10px;font-size:14px;}
QPushButton#nav:checked {background:#008C95;color:white;border-left:3px solid #56DDE0;border-radius:7px;}
QPushButton#nav:hover {background:#173448;}
QComboBox,QSpinBox,QDoubleSpinBox {border:1px solid #D5DFEA;border-radius:6px;background:#F9FBFE;padding:6px;min-height:19px;}
QComboBox:disabled,QSpinBox:disabled,QDoubleSpinBox:disabled {background:#F1F4F8;color:#99A6B4;}
QComboBox::drop-down {border:0;width:22px;}
QComboBox QAbstractItemView {background:white;selection-background-color:#E0F2F3;selection-color:#172438;}
QCheckBox {spacing:7px;} QCheckBox::indicator {width:15px;height:15px;border:1px solid #B9C9D9;border-radius:3px;background:white;}
QCheckBox::indicator:checked {background:#008C95;border-color:#008C95;}
QCheckBox:disabled {color:#98A5B2;}
QTableWidget {background:white;border:1px solid #E0E7EE;border-radius:6px;gridline-color:#EDF1F5;selection-background-color:#DFF1F3;selection-color:#172438;}
QHeaderView::section {background:#EFF5F9;border:0;border-bottom:1px solid #DAE4ED;padding:8px;color:#52677D;font-weight:600;}
QScrollArea {background:transparent;border:0;} QScrollBar:vertical {background:#EDF2F7;width:9px;border:0;}
QScrollBar::handle:vertical {background:#BDCCD8;border-radius:4px;min-height:28px;}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {height:0;}
QToolTip {background:#172438;color:white;border:0;padding:7px;}
QProgressBar {border:0;background:#DDECEE;height:4px;border-radius:2px;}
QProgressBar::chunk {background:#008C95;}
QStatusBar {background:#F4F7FB;color:#60758A;}
"""
def icon(kind='image',color='#008C95'):
 pix=QPixmap(24,24);pix.fill(Qt.transparent);p=QPainter(pix);p.setRenderHint(QPainter.Antialiasing);p.setPen(QPen(QColor(color),1.7));p.setBrush(Qt.NoBrush)
 if kind=='layers':
  for y in (3,8,13):p.drawPolyline(QPolygonF([QPointF(3,y+4),QPointF(12,y),QPointF(21,y+4),QPointF(12,y+8),QPointF(3,y+4)]))
 elif kind=='chart':
  for x,h in [(5,8),(11,15),(17,11)]:p.drawRoundedRect(x,21-h,3,h,1,1)
 elif kind=='sliders':
  for y,x in [(6,8),(12,16),(18,10)]:p.drawLine(3,y,21,y);p.setBrush(QColor('white'));p.drawEllipse(QPointF(x,y),2.5,2.5);p.setBrush(Qt.NoBrush)
 elif kind=='compare':p.drawRoundedRect(3,4,18,16,2,2);p.drawLine(12,4,12,20)
 elif kind=='book':p.drawPolyline(QPolygonF([QPointF(3,4),QPointF(10,5),QPointF(12,7),QPointF(14,5),QPointF(21,4),QPointF(21,20),QPointF(14,20),QPointF(12,22),QPointF(10,20),QPointF(3,20),QPointF(3,4)]));p.drawLine(12,7,12,22)
 elif kind=='save':p.drawLine(12,3,12,16);p.drawLine(7,12,12,17);p.drawLine(12,17,17,12);p.drawPolyline(QPolygonF([QPointF(3,16),QPointF(3,21),QPointF(21,21),QPointF(21,16)]))
 else:p.drawRoundedRect(3,4,18,16,3,3);p.drawEllipse(QPointF(8,9),2,2);p.drawPolyline(QPolygonF([QPointF(4,18),QPointF(10,12),QPointF(14,16),QPointF(18,11),QPointF(21,15)]))
 p.end();return QIcon(pix)
