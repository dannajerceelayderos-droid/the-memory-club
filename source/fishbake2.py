from PIL import Image,ImageDraw,ImageFilter
import numpy as np,cv2,math,random
src=open('fishbake.py').read().split("ya=fins(")[0];exec(src)
def depth(S,far):
    for k,a in S.items():
        a=light(a,1.1,.74);im={}
        for d in 'mfn':
            b=a;n=b.shape[1]/460
            p={'m':8,'f':26,'n':90}[d];b=cv2.copyMakeBorder(b,p,p,p,p,cv2.BORDER_CONSTANT);b=cv2.GaussianBlur(b,(0,0),{'m':1.5,'f':6,'n':22}[d])
            if d=='f':
                c=un(b);t=np.array(far[k]);c=c*.5+t*.5*(.4+c.mean(2,keepdims=True));b=re(c,b[...,3]*.75)
            if d!='m':W=200 if d=='f' else 160;b=cv2.resize(b,(W,round(b.shape[0]*W/b.shape[1])),interpolation=cv2.INTER_AREA)
            al=b[...,3:];m=Image.fromarray((np.dstack([np.clip(b[...,:3]/np.maximum(al,1e-3),0,1),al])*255).round().astype('uint8'));m.save(O+f'sw-{k}{d}.webp',quality=86,method=6);out[k+d]=m
out={}
an=load('an2.png',True);c=un(an)
hi=np.maximum(c[...,0],c[...,2]);g=c[...,1];over=np.clip(g-hi*.93,0,1);c[...,1]=g-over;c=np.clip(c*1.12+.03,0,1);gold=re(c,an[...,3])
L=(c*[.4,.42,.18]).sum(2,keepdims=True);w=np.clip(L*.95+.26,0,1)*np.array([.97,.98,1.]);h,W=c.shape[:2];x=np.linspace(0,1,W)[None,:,None];k=np.clip(1-x/.28,0,1)*.45;sat=np.clip((c.max(2,keepdims=True)-c.min(2,keepdims=True))*1.6,0,1);pale=w*(1-k*sat)+np.clip(c*1.1+.08,0,1)*k*sat
dark=(L<.22);pale=np.where(dark,c,pale);pale=re(pale,an[...,3])
mo=load('mo2.png',True);c=un(mo);mx=np.minimum(c[...,0],c[...,1]);y=np.clip((mx-c[...,2])/np.maximum(mx,.05)*2.1-.75,0,1);y=cv2.GaussianBlur(y.astype(np.float32),(0,0),3)[...,None]
L=c.mean(2,keepdims=True);sil=np.clip(L*1.5+.1,0,1)*np.array([.93,.95,1.]);sil=np.where(L<.16,c*.8,sil);yel=np.clip(L*1.9+.12,0,1)*np.array([1.,.86,.2]);mono=re(sil*(1-y)+yel*y,mo[...,3])
S={'a1':fins(gold,.62,.16),'a2':fins(pale,.6,.16),'m1':fins(mono,.75,.14)}
depth(S,{'a1':[.16,.5,.5],'a2':[.2,.55,.58],'m1':[.2,.34,.8]})
# ---- ocean: soft blue water with out-of-focus coral
random.seed(8);N=(1280,960);yy,xx=np.mgrid[:960,:1280].astype(np.float32);v=yy/960;g=np.zeros((960,1280,3),np.float32)
for i,(a,b) in enumerate(((46,24),(98,52),(196,138))):g[...,i]=a+(b-a)*v
g+=np.exp(-(((xx-420)/560)**2+((yy-120)/380)**2))[...,None]*np.array([26,44,52]);g-=np.exp(-(((xx-1200)/420)**2+((yy-900)/420)**2))[...,None]*np.array([6,20,50])
def coral(d,x,y,a,l,w,c,n):
    if n<0 or l<8:return
    X=x+math.cos(a)*l;Y=y+math.sin(a)*l;d.line((x,y,X,Y),fill=c,width=int(w));d.ellipse((X-w/2,Y-w/2,X+w/2,Y+w/2),fill=c)
    for s in(-1,1):coral(d,X,Y,a+s*random.uniform(.25,.6),l*random.uniform(.68,.86),w*.78,c,n-1)
im=g
for blur,items in((26,[(1060,980,90,66,(104,70,150)),(180,1000,74,60,(70,62,150)),(720,1010,56,50,(66,60,146))]),(15,[(1240,990,96,58,(150,92,164)),(40,990,70,44,(126,84,160)),(930,1000,44,30,(176,78,118))])):
    l=Image.new('RGBA',N,(0,0,0,0));d=ImageDraw.Draw(l)
    for x,y,L0,w,cc in items:coral(d,x,y,-math.pi/2,L0*1.5,w,cc+(225,),5)
    a=np.asarray(l.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32);k=a[...,3:]/255*.72;im=im*(1-k)+a[...,:3]*k
for i in range(9):
    x,y,r=random.uniform(0,1280),random.uniform(60,900),random.uniform(26,80);q=np.clip((r-np.hypot(xx-x,yy-y))/(r*.8),0,1)[...,None];im+=q*np.array(random.choice([(18,30,44),(34,24,44),(16,44,36)]))*random.uniform(.3,.7)
im=cv2.GaussianBlur(im,(0,0),9);im=im*.86;im+=np.random.RandomState(1).normal(0,1.6,im.shape);Image.fromarray(np.clip(im,0,255).astype('uint8')).save(O+'bg-ocean.jpg',quality=86)
# ---- planted tank
t=Image.open('ph/tank.png').convert('RGB').crop((142,78,1252,786));t=t.crop((90,0,1034,708)).resize(N,Image.LANCZOS).filter(ImageFilter.GaussianBlur(7));a=np.asarray(t).astype(np.float32)/255
L=a.mean(2,keepdims=True);a=a*.5+L*.5;a=a*np.array([.33,.56,.6])+np.array([.015,.07,.085])*(1.2-v[...,None]);a+=np.exp(-(((xx-660)/520)**2+((yy-60)/430)**2))[...,None]*np.array([.09,.2,.23])*.7
Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(O+'bg-planted.jpg',quality=84)
# ---- leaves close to the glass, bottom corner
t=Image.open('ph/tank.png').convert('RGB').crop((142,78,480,700)).resize((508,935),Image.LANCZOS);a=np.asarray(t).astype(np.float32)/255
m=np.clip((a[...,1]-.2)/.22,0,1);hh,ww=m.shape;Y,X=np.mgrid[:hh,:ww];e=np.clip((1-X/ww)*1.7,0,1)*np.clip((Y/hh-.02)*3,0,1);edge=np.clip((.5-X/ww)*4,0,1);m=cv2.GaussianBlur((m*e*edge).astype(np.float32),(0,0),2.4)
a=cv2.GaussianBlur(a,(0,0),1.6);a=np.clip(a*[.95,1.12,.8]+[.0,.05,.04],0,1);Image.fromarray((np.dstack([a,m*.95])*255).astype('uint8')).save(O+'leaves.webp',quality=84,method=6)
s=Image.new('RGB',(1560,1100),(20,50,90));
for i,k in enumerate(['a1m','a2m','m1m','a1f','m1f','a2n']):m=out[k];m=m.resize((int(m.width*.6),int(m.height*.6))) if k[2]=='m' else m;s.paste(m,(10+i*255,10),m)
s.paste(Image.open(O+'bg-ocean.jpg').resize((640,480)),(0,420));s.paste(Image.open(O+'bg-planted.jpg').resize((640,480)),(650,420));l=Image.open(O+'leaves.webp').resize((255,468));s.paste(l,(1300,420),l);s.save('a.jpg')
