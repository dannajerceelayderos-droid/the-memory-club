from PIL import Image
import numpy as np,cv2
O='../dist/img/';rs=np.random.RandomState(2)
def coat(h,w,seed,amp=1.):   # fine powder-coat bumps, lit from above
    r=np.random.RandomState(seed);n=np.zeros((h,w),np.float32)
    for s,a in((1.1,1.),(2.2,1.3),(5,.9)):g=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),s);n+=a*g/g.std()
    return np.clip((np.roll(n,-1,0)-np.roll(n,1,0))*amp*5.2+(np.roll(n,-1,1)-np.roll(n,1,1))*amp*2.4,-34,34)
# wall
H,W=900,1400;yy,xx=np.mgrid[:H,:W].astype(np.float32);b=172-20*(yy/H)+16*np.exp(-(((xx-W*.36)/520)**2+((yy-H*.2)/420)**2))-12*((xx-W/2)/W*2)**2
im=(b+cv2.resize(coat(H*2,W*2,3),(W,H),interpolation=cv2.INTER_AREA)*.8)[...,None]*np.array([1.,.988,.985]);Image.fromarray(np.clip(im,0,255).astype('uint8')).save(O+'wall.jpg',quality=80)
# slot: raised rim around a dark opening. middle columns are identical, so it can stretch
W,H,P=900,330,30;yy,xx=np.mgrid[:H,:W].astype(np.float32);cx,cy=W/2,H/2-6
def rr(hw,hh,r):
    qx=np.abs(xx-cx)-(hw-r);qy=np.abs(yy-cy)-(hh-r);return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
hw,hh=W/2-P,H/2-P-2;B=62;d=rr(hw,hh,112);t=np.clip(-d/B,0,1)
def S(a,b,v):v=np.clip((v-a)/(b-a),0,1);return v*v*(3-2*v)
z=S(0,.26,t)*17+np.sin(np.pi*t)*5-S(.74,1,t)*30
z=cv2.GaussianBlur(z,(0,0),1.6);gy,gx=np.gradient(z);n=np.dstack([-gx,-gy,np.ones_like(z)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
L=np.array([-.12,-.62,.78]);L/=np.linalg.norm(L);dif=np.clip((n*L).sum(2),0,1);hv=L+np.array([0,0,1]);hv/=np.linalg.norm(hv);sp=np.clip((n*hv).sum(2),0,1)**26
c=58+132*dif+34*sp;g=cv2.resize(coat(H*2,W*2,9),(W,H),interpolation=cv2.INTER_AREA)*.6;g[:,165:-165]*=np.clip(np.abs(xx[:,165:-165]-cx)/(cx-165),0,1)*0+1;col=(c+g)[...,None]*np.array([1.,.988,.98])
ins=S(-B-1.5,-B+1.5,-(-d))  # 1 outside opening
depth=np.clip((yy-(cy-hh+B))/(2*(hh-B)),0,1);hole=(5+20*depth**5)[...,None]*np.array([1,1,1.04]);col=col*ins[...,None]+hole*(1-ins[...,None])
a=np.clip(.5-d,0,1);sh=cv2.GaussianBlur(np.roll((d<0).astype(np.float32),11,0),(0,0),11)*.5;hl=np.clip(.5-rr(hw+1.5,hh+1.5,113),0,1)*(1-a)
A=a+(1-a)*np.maximum(sh,hl*.35);rgb=col*a[...,None]/np.maximum(A,1e-3)[...,None]
Image.fromarray(np.dstack([np.clip(rgb,0,255),A*255]).astype('uint8')).save(O+'slot.webp',quality=90,method=6)
print('inner top',(cy-hh+B)/H,'inner h',2*(hh-B)/H,'lip',(P+B)/H)
# plate
H,W=200,640;n=rs.normal(0,1,(H,W)).astype(np.float32);n=cv2.blur(n,(161,1))*9+cv2.blur(rs.normal(0,1,(H,W)).astype(np.float32),(31,1))*2.4;x=np.linspace(0,1,W)[None,:];b=186+24*np.sin(x*3.1+.5)-10*np.linspace(0,1,H)[:,None]+n*5
b[:3]=228;b[-3:]=96;b[:,:3]=212;b[:,-3:]=112;Image.fromarray(np.clip(b[...,None]*np.array([1,.99,.975]),0,255).astype('uint8')).save(O+'plate.jpg',quality=82)
