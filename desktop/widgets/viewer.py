"""One coordinate transform for both original and processed pixels; no content stretching."""
import cv2
from PySide6.QtWidgets import QWidget,QDialog,QVBoxLayout,QPushButton
from PySide6.QtGui import QImage,QPainter,QColor,QPen
from PySide6.QtCore import Qt,QRectF,QPointF,Signal

def qimage(bgr):
 rgb=cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB);h,w=rgb.shape[:2]
 return QImage(rgb.data,w,h,rgb.strides[0],QImage.Format_RGB888).copy()

class ComparisonViewer(QWidget):
 changed=Signal()
 def __init__(self,parent=None):
  super().__init__(parent);self.original=None;self.enhanced=None;self.mode='wipe';self.divider=.5;self.zoom=1.;self.pan=QPointF();self.dragging=None;self.last=QPointF();self.setMinimumSize(260,220);self.setMouseTracking(True);self.setFocusPolicy(Qt.StrongFocus)
  self.setToolTip('Çizgiyi sürükleyin. Tekerlek: yakınlaştır. Yakınken sürükle: kaydır. Çift tık: sığdır. Esc: tam ekrandan çık.')
 def set_images(self,original,enhanced=None):
  self.original=qimage(original) if original is not None else None;self.enhanced=qimage(enhanced) if enhanced is not None else None;self.fit()
 def set_mode(self,mode):self.mode=mode;self.fit()
 def fit(self):self.zoom=1.;self.pan=QPointF();self.update();self.changed.emit()
 def base_scale(self):
  if self.original is None:return 1.
  width=self.width()/2 if self.mode=='side' else self.width()
  return min(width/self.original.width(),self.height()/self.original.height())
 def one_to_one(self):self.zoom=1/(self.base_scale()*self.devicePixelRatioF());self.pan=QPointF();self.update();self.changed.emit()
 def mapping_rect(self,side=0):
  if self.original is None:return QRectF()
  cell=self.width()/2 if self.mode=='side' else self.width();scale=self.base_scale()*self.zoom;w=self.original.width()*scale;h=self.original.height()*scale
  return QRectF(side*cell+(cell-w)/2+self.pan.x(),(self.height()-h)/2+self.pan.y(),w,h)
 def badge(self,p,text,x):
  p.setPen(Qt.NoPen);p.setBrush(QColor(11,29,48,215));p.drawRoundedRect(QRectF(x,12,115,29),6,6);p.setPen(QColor('white'));p.drawText(QRectF(x,12,115,29),Qt.AlignCenter,text)
 def paintEvent(self,event):
  p=QPainter(self);p.setRenderHint(QPainter.SmoothPixmapTransform);p.fillRect(self.rect(),QColor('#0F2133'))
  if self.original is None:p.setPen(QColor('#BCD0DF'));p.drawText(self.rect(),Qt.AlignCenter,'Bir görüntü yükleyin');return
  if self.mode=='enhanced' and self.enhanced is None:
   p.setPen(QColor('#BCD0DF'));p.drawText(self.rect(),Qt.AlignCenter,'Sonuç bekleniyor · Önce İyileştir düğmesine basın.');return
  out=self.enhanced or self.original
  if self.mode=='side':
   for i,img in enumerate([self.original,out]):
    p.save();p.setClipRect(QRectF(i*self.width()/2,0,self.width()/2,self.height()));p.drawImage(self.mapping_rect(i),img);p.restore()
   self.badge(p,'Orijinal',12);self.badge(p,'İyileştirilmiş' if self.enhanced else 'Sonuç bekleniyor',self.width()/2+12)
  else:
   p.drawImage(self.mapping_rect(),out if self.mode=='enhanced' else self.original)
   if self.mode=='wipe':
    x=self.divider*self.width();p.save();p.setClipRect(QRectF(x,0,self.width()-x,self.height()));p.drawImage(self.mapping_rect(),out);p.restore()
    p.setPen(QPen(QColor('#E8FFFF'),2));p.drawLine(QPointF(x,0),QPointF(x,self.height()));p.setBrush(QColor('#008C95'));p.drawEllipse(QPointF(x,self.height()/2),18,18);p.drawText(QRectF(x-18,self.height()/2-18,36,36),Qt.AlignCenter,'‹ ›')
    self.badge(p,'Orijinal',12);self.badge(p,'İyileştirilmiş' if self.enhanced else 'Sonuç bekleniyor',self.width()-127)
   else:self.badge(p,'Orijinal' if self.mode=='original' else 'İyileştirilmiş',12)
 def wheelEvent(self,event):
  before=self.zoom;self.zoom=max(.25,min(20,self.zoom*(1.2 if event.angleDelta().y()>0 else 1/1.2)))
  center=QPointF(self.width()/2,self.height()/2);anchor=event.position()-center;ratio=self.zoom/before;self.pan=anchor-(anchor-self.pan)*ratio;self.update();self.changed.emit();event.accept()
 def mousePressEvent(self,event):
  self.last=event.position();self.dragging='divider' if self.mode=='wipe' and abs(event.position().x()-self.divider*self.width())<24 else 'pan';self.setCursor(Qt.ClosedHandCursor)
 def mouseMoveEvent(self,event):
  if self.dragging=='divider':self.divider=max(0,min(1,event.position().x()/self.width()))
  elif self.dragging=='pan':self.pan+=event.position()-self.last
  self.last=event.position();self.update()
 def mouseReleaseEvent(self,event):self.dragging=None;self.unsetCursor()
 def mouseDoubleClickEvent(self,event):self.fit()
 def keyPressEvent(self,event):
  if event.key()==Qt.Key_Escape and self.window().isFullScreen():self.window().close()
  else:super().keyPressEvent(event)
 def full_screen(self):
  d=QDialog(self);d.setWindowTitle('VISION LAB — Tam ekran karşılaştırma');l=QVBoxLayout(d);v=ComparisonViewer();v.original=self.original;v.enhanced=self.enhanced;v.mode=self.mode;l.addWidget(v);b=QPushButton('Kapat · Esc');b.clicked.connect(d.close);l.addWidget(b);d.setWindowState(Qt.WindowFullScreen);d.exec()
