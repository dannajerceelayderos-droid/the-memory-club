from PIL import Image
import numpy as np,cv2
O='../dist/img/'
v=np.asarray(Image.open('r/velvet.png').convert('RGB')).astype(np.float32)/255
v=np.clip((v*1.0)**1.45*[.86,.5,.55],0,1);yy=np.linspace(0,1,v.shape[0])[:,None,None];v*=.74*(1-.28*yy**2)
Image.fromarray((v*255).astype('uint8')).save(O+'bg-velvet.jpg',quality=86)
p=np.asarray(Image.open('r/pleats.png').convert('RGB')).astype(np.float32)/255
p=np.clip(p*1.02,0,1);Image.fromarray((p*255).astype('uint8')).save(O+'bg-pleats.jpg',quality=86)
