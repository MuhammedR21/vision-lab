"""Strict bounded JPG/PNG input and lossless PNG downloads."""
from io import BytesIO
import cv2
import numpy as np
from PIL import Image,UnidentifiedImageError
from .algorithms import validate_image
MAX_BYTES=32*1024*1024
MAX_PIXELS=24_000_000
def decode(data):
 if not isinstance(data,bytes) or not data:raise ValueError('Görüntü dosyası boş veya geçersiz.')
 if len(data)>MAX_BYTES:raise ValueError('Görüntü dosyası 32 MB sınırını aşıyor.')
 try:
  with Image.open(BytesIO(data)) as header:
   if header.format not in ('JPEG','PNG'):raise ValueError('Yalnız JPG ve PNG kabul edilir.')
   if header.width*header.height>MAX_PIXELS:raise ValueError('Görüntü 24 megapiksel sınırını aşıyor.')
 except (OSError,UnidentifiedImageError) as e:raise ValueError('Görüntü dosyası okunamadı.') from e
 image=cv2.imdecode(np.frombuffer(data,np.uint8),cv2.IMREAD_UNCHANGED)
 if image is None:raise ValueError('Görüntü çözümlenemedi.')
 if image.dtype!=np.uint8:raise ValueError('Yalnız 8 bit JPG/PNG desteklenir; 16 bit görüntüyü dönüştürün.')
 if image.ndim==2:image=cv2.cvtColor(image,cv2.COLOR_GRAY2BGR)
 if image.ndim!=3 or image.shape[2]!=3:raise ValueError('Alfa kanallı PNG yerine üç kanallı RGB PNG kullanın.')
 validate_image(image)
 return image
def png(image):
 validate_image(image);ok,buf=cv2.imencode('.png',image)
 if not ok:raise ValueError('PNG çıktısı hazırlanamadı.')
 return buf.tobytes()
def histogram(image):
 validate_image(image);y=cv2.cvtColor(image,cv2.COLOR_BGR2YCrCb)[:,:,0]
 return np.bincount(y.ravel(),minlength=256).tolist()
