"""QtAgg histogram of the actual approved encoded Y pixels."""
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from lowlight.image_io import histogram
class Histogram(FigureCanvasQTAgg):
 def __init__(self,parent=None):
  self.figure=Figure(figsize=(3,1.8),dpi=95,facecolor='white');super().__init__(self.figure);self.setParent(parent);self.setMinimumHeight(150);self.setMaximumHeight(210);self.original_counts=None;self.enhanced_counts=None
 def set_images(self,original,enhanced=None):
  self.original_counts=histogram(original);self.enhanced_counts=histogram(enhanced) if enhanced is not None else None
  self.figure.clear();ax=self.figure.add_subplot(111)
  for counts,color,name in [(self.original_counts,'#97A5B5','Orijinal'),(self.enhanced_counts,'#008C95','İyileştirilmiş')]:
   if counts is not None:
    y=np.array(counts,dtype=float)/sum(counts)*100;ax.fill_between(np.arange(256),y,color=color,alpha=.22);ax.plot(y,color=color,linewidth=1,label=name)
  ax.set_xlim(0,255);ax.set_xlabel('Kodlanmış Y (0–255)',fontsize=8,color='#60758A');ax.set_ylabel('Piksel (%)',fontsize=8,color='#60758A');ax.tick_params(labelsize=7,colors='#60758A');ax.spines[['top','right']].set_visible(False);ax.spines[['left','bottom']].set_color('#DCE5ED');ax.legend(frameon=False,fontsize=7,loc='upper right');self.figure.tight_layout(pad=1.3);self.draw_idle()
