"""Exact approved Phase4 color-space function, imports only reorganized."""
import cv2
import numpy as np

def process(im,method,space,p=.5,clip=2,tiles=8):
 if method=='original':return im.copy()
 def operation(c):
  if method=='he':return cv2.equalizeHist(c)
  if method=='gamma':return cv2.LUT(c,np.rint(255*(np.arange(256)/255)**p).astype(np.uint8))
  return cv2.createCLAHE(clipLimit=float(clip),tileGridSize=(tiles,tiles)).apply(c)
 if space=='rgb':return cv2.merge([operation(c) for c in cv2.split(im)])
 codes={'lab':(cv2.COLOR_BGR2LAB,cv2.COLOR_LAB2BGR,0),'hsv':(cv2.COLOR_BGR2HSV,cv2.COLOR_HSV2BGR,2),'ycrcb':(cv2.COLOR_BGR2YCrCb,cv2.COLOR_YCrCb2BGR,0)}
 forward,back,channel=codes[space];x=cv2.cvtColor(im,forward);x[:,:,channel]=operation(x[:,:,channel]);return cv2.cvtColor(x,back)
