"""Unchanged approved Phase5 metric calculations; never used for parameter selection."""
import cv2
import numpy as np
from evaluation import image_statistics,reference_metrics
NUMERIC = ('psnr_db','ssim','niqe','brisque','entropy_bits','mean_luma','std_luma',
           'chroma_rms_change','white_fraction','black_fraction','gradient_rmse',
           'target_chroma_rms','laplacian_std','runtime_ms')

def score_output(im,target,out,metrics):
    values={k:None for k in NUMERIC if k!='runtime_ms'}
    values.update(image_statistics(out,im))
    values.update(white_fraction=float(np.mean(np.any(out==255,axis=2))),
                  black_fraction=float(np.mean(np.any(out==0,axis=2))))
    y=cv2.cvtColor(out,cv2.COLOR_BGR2YCrCb)[:,:,0].astype(np.float64)
    values['laplacian_std']=float(cv2.Laplacian(y,cv2.CV_64F).std())
    values['reference_status']='unavailable_no_certified_reference'
    if target is not None:
        ref=reference_metrics(target,out)
        values.update(ref);values['reference_status']='ok'
        if np.isposinf(ref['psnr_db']):
            values['psnr_db']=None;values['reference_status']='exact_match_infinite_psnr'
        ty=cv2.cvtColor(target,cv2.COLOR_BGR2YCrCb)[:,:,0].astype(np.float64)
        dy=cv2.Sobel(y,cv2.CV_64F,1,0)-cv2.Sobel(ty,cv2.CV_64F,1,0)
        dx=cv2.Sobel(y,cv2.CV_64F,0,1)-cv2.Sobel(ty,cv2.CV_64F,0,1)
        values['gradient_rmse']=float(np.sqrt(np.mean(dx*dx+dy*dy)))
        delta=cv2.cvtColor(out,cv2.COLOR_BGR2LAB).astype(float)[:,:,1:]-cv2.cvtColor(target,cv2.COLOR_BGR2LAB).astype(float)[:,:,1:]
        values['target_chroma_rms']=float(np.sqrt(np.mean(np.sum(delta*delta,axis=2))))
    scores=metrics.evaluate(out)
    for name,result in scores.items():
        values[name]=result['value'];values[name+'_status']=result['status']
        values[name+'_error']=result['error']
    for k,v in values.items():
        if isinstance(v,float) and not np.isfinite(v):raise ValueError('Nonfinite metric '+k)
    return values
