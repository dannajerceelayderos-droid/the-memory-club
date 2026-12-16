from PIL import Image
import numpy as np,cv2,os
P='ph/';O='../dist/img/'
def load(n,flip):
    a=np.asarray(Image.open(P+n).convert('RGBA')).astype(np.float32)/255
    if flip:a=a[:,::-1]
    al=(a[...,3]>.12);ys,xs=np.where(al);a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]
    h,w=a.shape[:2];W=460;a[...,:3]*=a[...,3:];a=cv2.resize(a,(W,round(h*W/w)),interpolation=cv2.INTER_AREA);return a
def fins(a,k=.62,op=.17):  # thin parts let light through
    al=a[...,3];h=al.shape[0];s=int(h*op)|1;ker=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(s,s))
    body=cv2.morphologyEx((al>.5).astype(np.uint8),cv2.MORPH_OPEN,ker).astype(np.float32);body=cv2.GaussianBlur(body,(0,0),h*.03)
    return a*(k+(1-k)*body)[...,None]
def un(a):return a[...,:3]/np.maximum(a[...,3:],1e-3)
def re(c,al):return np.dstack([np.clip(c,0,1)*al[...,None],al])
def light(a,top=1.12,bot=.62): # lit from above
    h=a.shape[0];g=np.linspace(top,bot,h)[:,None,None];b=a.copy();b[...,:3]=np.minimum(b[...,:3]*g,b[...,3:]);return b
def stretch(a,k):return cv2.resize(a,(a.shape[1],round(a.shape[0]*k)),interpolation=cv2.INTER_AREA)
ya=fins(load('ya2.png',True),.6);yb=fins(load('yb2.png',False),.72)
ora=load('f3.png',True)
src=ora[88:134,186:240].copy();k=np.zeros(src.shape[:2],np.float32);cv2.ellipse(k,(27,23),(22,18),0,0,360,1,-1);k=cv2.GaussianBlur(k,(0,0),4)[...,None];t=ora[92:138,132:186];t[:]=t*(1-k)+src*k
ora=stretch(fins(ora,.5),.82)
# which way does it face? checked by eye below
def pale(a,head,tint,back):
    c=un(a);al=a[...,3];h,w=al.shape;L=(c*[.45,.4,.15]).sum(2);L=cv2.GaussianBlur(L.astype(np.float32),(0,0),1.2);L=np.clip(L*.75+.34,0,1)
    x=np.linspace(0,1,w)[None,:];y=np.linspace(0,1,h)[:,None]
    base=L[...,None]*np.array(tint)
    t=np.clip(1-x/.2,0,1)**1.2*head;t2=np.clip(1-np.abs(y-.36)/.14,0,1)*np.clip((.8-x)/.5,0,1)*back
    org=np.clip(c*[1.05,.8,.55],0,1);m=np.clip(t+t2,0,1)[...,None]
    return re(base*(1-m)+org*m,al)
S={'y1':ya,'y2':yb,'o1':ora,'p1':pale(ora,1.5,[1,.9,.84],.25),'p2':pale(ora,.12,[.82,.93,.92],.0)}
S['p1'][...]*=.93;S['p2'][...]*=.9
out={}
for k,a in S.items():
    a=light(a);
    for d in 'mfn':
        b=a
        if d=='m':
            b=cv2.copyMakeBorder(b,8,8,8,8,cv2.BORDER_CONSTANT);b=cv2.GaussianBlur(b,(0,0),1.5);c=un(b);L=c.mean(2,keepdims=True);b=re((c*.86+L*.14)*[.97,.95,.92],b[...,3]*.97)
        if d=='f': # far: small, dim, lost in the water
            c=un(b);L=c.mean(2,keepdims=True);c=(c*.72+L*.28)*[.62,.5,.42]+np.array([.01,.045,.05]);b=re(c,b[...,3]*.8)
            b=cv2.copyMakeBorder(b,26,26,26,26,cv2.BORDER_CONSTANT);b=cv2.GaussianBlur(b,(0,0),6);b=cv2.resize(b,(200,round(b.shape[0]*200/b.shape[1])),interpolation=cv2.INTER_AREA)
        if d=='n': # touching the glass: only colour left
            b=cv2.copyMakeBorder(b,90,90,90,90,cv2.BORDER_CONSTANT);b=cv2.GaussianBlur(b,(0,0),25);b=cv2.resize(b,(160,round(b.shape[0]*160/b.shape[1])),interpolation=cv2.INTER_AREA)
        al=b[...,3:];im=np.dstack([np.clip(b[...,:3]/np.maximum(al,1e-3),0,1),al]);m=Image.fromarray((im*255).round().astype('uint8'));out[k+d]=m;m.save(O+f'sw-{k}{d}.webp',quality=86,method=6)
# caustics, seamless
N=256;rs=np.random.RandomState(3);pts=rs.rand(34,2)*N;yy,xx=np.mgrid[:N,:N]
wx=xx+9*np.sin(yy*2*np.pi/N*2)+5*np.sin(yy*2*np.pi/N*5+1);wy=yy+9*np.sin(xx*2*np.pi/N*2+2)+5*np.sin(xx*2*np.pi/N*4)
d=np.stack([np.hypot((wx-p[0]+N*1.5)%N-N/2,(wy-p[1]+N*1.5)%N-N/2) for p in pts]);d.sort(0);v=np.exp(-((d[1]-d[0])/3.4)**1.25);v=v*(.45+.55*np.sin(d[0]/9)**2)
v=cv2.GaussianBlur(np.tile(v.astype(np.float32),(3,3)),(0,0),1.1)[N:2*N,N:2*N];v/=v.max();Image.fromarray((v*255).astype('uint8')).save(O+'caustic.jpg',quality=84)
sh=Image.new('RGB',(1500,860),(9,26,30))
for i,k in enumerate(['y1m','y2m','o1m','p1m','p2m','y1f','o1f','p1f','y1n','o1n']):
    m=out[k];sh.paste(m,(i%3*490+10,i//3*210+5),m)
sh.paste(Image.open(O+'caustic.jpg').convert('RGB'),(1200,600));sh.save('a.jpg');print(sum(os.path.getsize(O+f) for f in os.listdir(O) if f.startswith(('sw-','caus')))//1024,'KB')
