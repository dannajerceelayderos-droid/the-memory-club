import bpy,sys,math
from mathutils import Vector
exec(open('/home/claude/kislap/render.py').read().split('def scene(n)')[0])
import random
def cloth(fn,m,W=9,H=7,nx=1500,ny=60):
    vs=[];fs=[]
    for j in range(ny+1):
        y=-H/2+H*j/ny
        for i in range(nx+1):
            x=-W/2+W*i/nx;dx,z=fn(x,y);vs.append((x+dx,y,z))
    for j in range(ny):
        for i in range(nx):a=j*(nx+1)+i;fs.append((a,a+1,a+nx+2,a+nx+1))
    me=bpy.data.meshes.new('c');me.from_pydata(vs,[],fs);[setattr(p,'use_smooth',True) for p in me.polygons];o=bpy.data.objects.new('c',me);add(o,m);return o
for n in sys.argv[1:]:
    s=reset();s.cycles.samples=64
    for o in list(s.collection.objects):bpy.data.objects.remove(o)
    for q in s.world.node_tree.nodes:
        if q.type=='BACKGROUND':q.inputs[1].default_value=.05
    def L(loc,sx,sy,p,t=(0,0,0)):
        d=bpy.data.lights.new('a','AREA');d.shape='RECTANGLE';d.size=sx;d.size_y=sy;d.energy=p;o=bpy.data.objects.new('a',d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(t)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if n=='velvet':
        m=mat((.36,.002,.008),.75,0,0,0,.25);b=m.node_tree.nodes['Principled BSDF'];b.inputs['Sheen Weight'].default_value=.55;b.inputs['Sheen Roughness'].default_value=.35;b.inputs['Sheen Tint'].default_value=(1,.12,.12,1);b.inputs['Specular IOR Level'].default_value=.15
        random.seed(5);C=[];x=-5.2
        while x<5.2:w=random.uniform(.34,.62);C.append((x,w,random.uniform(.75,1.15),random.uniform(-.06,.06)));x+=w
        def fn(x,y):
            z=0
            for c,w,a,k in C:
                cx=c+w/2+k*math.sin(y*.5+c*3)+.03*math.sin(y*1.1+c*7);u=abs(x-cx)/(w*.62)
                if u<1:z=max(z,a*.42*math.sqrt(max(0,1-u**2.3)))
            return .05*math.sin(y*.45+x),z+.02*math.sin(x*23+y*.7)
        cloth(fn,m);L((-5.5,2.5,6),1.6,4,620);L((1,1,10),3,3,240)
    else:
        m=mat((.5,.485,.47),.7,0,0,0,.2);b=m.node_tree.nodes['Principled BSDF'];b.inputs['Sheen Weight'].default_value=.25
        random.seed(9);C=[];x=-5.2
        while x<5.2:w=random.uniform(.2,.34);C.append((x,w,random.uniform(.7,1.2)));x+=w
        def fn(x,y):
            z=0;d=0
            for c,w,a in C:
                if c<=x<c+w:
                    u=(x-c)/w;z=a*.34*math.sin(math.pi*u)**.8;d=.06*a*math.sin(math.pi*u)
            return d+.018*math.sin(y*.8+x*2),z+.03*math.sin(y*.6+x*4)
        cloth(fn,m);L((-5.5,2,5.5),1.4,4,420);L((1,1,10),3,3,170)
    cam(1280,960,6.4);s.render.film_transparent=False;s.render.filepath=OUT+n+'.png';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';bpy.ops.render.render(write_still=True);print('OK',n,flush=True)
