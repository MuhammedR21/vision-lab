"""Immutable image snapshots and generation tokens prevent stale GUI updates."""
import copy,traceback
from PySide6.QtCore import QObject,Signal,QRunnable,Slot
from lowlight.interactive import apply
from lowlight.metrics.service import evaluate
class Signals(QObject):
 done=Signal(int,object,str)
 progress=Signal(int,str)
class Worker(QRunnable):
 def __init__(self,token,image,methods,options,reference=None,aligned=False):
  super().__init__();self.token=token;self.image=image.copy();self.methods=list(methods);self.options=copy.deepcopy(options);self.reference=reference.copy() if reference is not None else None;self.aligned=aligned;self.signals=Signals()
 @Slot()
 def run(self):
  try:
   rows=[]
   for index,method in enumerate(self.methods):
    self.signals.progress.emit(self.token,f'İşleniyor: {index+1}/{len(self.methods)} · kalite ölçütleri hesaplanıyor…')
    options=self.options if len(self.methods)==1 else {};out,params,ms=apply(self.image,method,**options)
    metrics=evaluate(out,self.image,self.reference,self.aligned);rows.append(dict(method=method,image=out,parameters=params,runtime_ms=ms,metrics=metrics))
   self.signals.done.emit(self.token,rows,'')
  except Exception:
   self.signals.done.emit(self.token,None,traceback.format_exc())
