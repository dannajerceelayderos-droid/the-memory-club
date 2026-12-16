import bpy,bmesh,sys,math,os,glob
from mathutils import Vector
OUT='/home/claude/kislap/test/r/'
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
    s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.use_denoising=True;s.cycles.device='CPU';s.render.film_transparent=True
    s.view_settings.view_transform='Standard';s.view_settings.look='None'
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links
    h=glob.glob(os.path.join(os.path.dirname(bpy.__file__),'**','studiolights','world','studio.exr'),recursive=True)
    if h:
        e=n.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(h[0]);l.new(e.outputs[0],n['Background'].inputs[0])
        m=n.new('ShaderNodeMapping');t=n.new('ShaderNodeTexCoord');l.new(t.outputs['Generated'],m.inputs[0]);l.new(m.outputs[0],e.inputs[0]);m.inputs['Rotation'].default_value=(math.radians(75),0,math.radians(25))
    n['Background'].inputs[1].default_value=1.1
    g=n.new('ShaderNodeBackground');g.inputs[0].default_value=(1,.97,.98,1);g.inputs[1].default_value=.5;ad=n.new('ShaderNodeAddShader');l.new(n['Background'].outputs[0],ad.inputs[0]);l.new(g.outputs[0],ad.inputs[1]);l.new(ad.outputs[0],n['World Output'].inputs[0])
    def area(loc,size,p,c=(1,1,1)):
        d=bpy.data.lights.new('a','AREA');d.energy=p;d.size=size;d.color=c;o=bpy.data.objects.new('a',d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    area((-4,5,7),3,420);area((5,-2,6),2,120,(1,.95,.9));return s
def cam(w,h,scale,loc=(0,0,12),tgt=(0,0,0)):
    s=bpy.context.scene;d=bpy.data.cameras.new('c');d.type='ORTHO';d.ortho_scale=scale;o=bpy.data.objects.new('c',d);s.collection.objects.link(o);o.location=loc
    o.rotation_euler=(0,0,0) if loc[0]==loc[1]==0 else (Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    s.camera=o;s.render.resolution_x=w;s.render.resolution_y=h
def mat(c,rough=.3,metal=0,coat=0,brush=0,bump=0):
    m=bpy.data.materials.new('m');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat
    if brush or bump:
        t=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');ns=n.new('ShaderNodeTexNoise');bp=n.new('ShaderNodeBump');l.new(t.outputs['Object'],mp.inputs[0]);l.new(mp.outputs[0],ns.inputs[0]);l.new(ns.outputs[0],bp.inputs['Height']);l.new(bp.outputs[0],b.inputs['Normal'])
        mp.inputs['Scale'].default_value=(.5,55,1) if brush else (1,1,1);ns.inputs['Scale'].default_value=3 if brush else 60;ns.inputs['Detail'].default_value=6;bp.inputs['Strength'].default_value=brush or bump;bp.inputs['Distance'].default_value=.02
    return m
def add(o,m,loc=(0,0,0),rot=(0,0,0)):
    if o.name not in bpy.context.scene.collection.objects:bpy.context.scene.collection.objects.link(o)
    o.data.materials.clear();o.data.materials.append(m);o.location=loc;o.rotation_euler=rot;return o
def curve(pts,fill=False,ext=0,bev=0,res=6,closed=True,smooth=False):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='2D' if fill or ext else '3D';c.fill_mode='BOTH' if fill else ('NONE' if ext else 'FULL');c.extrude=ext;c.bevel_depth=bev;c.bevel_resolution=res
    s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts):p.co=(q[0],q[1],q[2] if len(q)>2 else 0,1)
    s.use_cyclic_u=closed;return bpy.data.objects.new('c',c)
def rrect(w,h,r,n=14):
    o=[]
    for cx,cy,a in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1):t=math.radians(a+90*i/n);o.append((cx+r*math.cos(t),cy+r*math.sin(t)))
    return o
def cyl(r,d,m,loc,bev=.03,rot=(0,0,0),v=96):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,vertices=v,location=loc,rotation=rot);o=bpy.context.object;b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=4;b.limit_method='ANGLE';bpy.ops.object.shade_smooth_by_angle(angle=.6);o.data.materials.append(m);return o
def box(sx,sy,sz,m,loc,bev=.1,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot);o=bpy.context.object;o.scale=(sx,sy,sz);bpy.ops.object.transform_apply(location=False,rotation=False);b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=8;bpy.ops.object.shade_smooth();o.data.materials.append(m);return o
def tor(R,r,m,loc,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,location=loc,rotation=rot,major_segments=96,minor_segments=20);o=bpy.context.object;bpy.ops.object.shade_smooth();o.data.materials.append(m);return o
def text(t,size,m,loc,ext=.01,rot=(0,0,0)):
    c=bpy.data.curves.new('t','FONT');c.body=t;c.size=size;c.extrude=ext;c.align_x='CENTER';c.align_y='CENTER';return add(bpy.data.objects.new('t',c),m,loc,rot)
def heart(s=1,n=64):
    return [(s*.0625*16*math.sin(t)**3,s*.0625*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))) for t in (i/n*2*math.pi for i in range(n))]
def star(R,r,n=5):return [((R if i%2==0 else r)*math.cos(math.pi/2+i*math.pi/n),(R if i%2==0 else r)*math.sin(math.pi/2+i*math.pi/n)) for i in range(n*2)]
def gem(outline,m,loc,h=.28,table=.55,s=1,rot=0):
    bm=bmesh.new();n=len(outline);A=[bm.verts.new((x*s,y*s,0)) for x,y in outline];step=1
    B=[bm.verts.new((x*s*.86,y*s*.86,h*s*.55)) for x,y in outline];C=[]
    for i in range(0,n,1):
        x=(outline[i][0]+outline[(i+1)%n][0])/2;y=(outline[i][1]+outline[(i+1)%n][1])/2;C.append(bm.verts.new((x*s*table,y*s*table,h*s)))
    for i in range(n):
        j=(i+1)%n;bm.faces.new((A[i],A[j],B[j],B[i]));bm.faces.new((B[i],B[j],C[i]));bm.faces.new((B[j],C[j],C[i]))
    bm.faces.new(C);me=bpy.data.meshes.new('g');bm.to_mesh(me);o=bpy.data.objects.new('g',me);return add(o,m,loc,(0,0,rot))
def gm(c):return mat(c,.04,.55,1)
STEEL=lambda b=.25:mat((.62,.63,.65),.26,1,0,b)
def camera_body():
    sil=mat((.93,.80,.86),.28,.25,.6,0,.02);chrome=mat((.85,.86,.88),.08,1);dark=mat((.03,.03,.035),.25,0,.6);glass=mat((.015,.02,.05),.02,0,1)
    box(6.2,3.7,1.1,sil,(0,0,0),.34);box(6.22,.07,1.12,chrome,(0,-1.2,0),.02)
    for r,z,m in((1.62,.62,chrome),(1.5,.78,sil),(1.34,.92,chrome),(1.22,1.02,sil),(1.02,1.1,dark)):cyl(r,.5,m,(1.05,-.1,z),.05)
    for R in(1.36,1.1,.9):tor(R,.018,chrome,(1.05,-.1,1.27 if R<1.2 else 1.17))
    cyl(.78,.1,dark,(1.05,-.1,1.36),.03);o=cyl(.6,.1,glass,(1.05,-.1,1.4),.05)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.6,location=(1.05,-.1,1.32),segments=64,ring_count=32);o=bpy.context.object;o.scale=(1,1,.3);bpy.ops.object.shade_smooth();o.data.materials.append(glass)
    box(1.2,.42,.12,mat((.9,.9,.86),.12,.2,1),(-1.55,1.32,.54),.05);box(1.3,.52,.1,chrome,(-1.55,1.32,.51),.05);cyl(.13,.1,dark,(-.35,1.35,.56),.02);cyl(.1,.1,mat((.9,.25,.1),.1,0,1),(.05,1.35,.56),.02)
    box(1.1,.22,.5,chrome,(-1.7,1.94,0),.08);box(.5,.14,.4,sil,(-.4,1.9,0),.05)
    text('memory club',.34,mat((.25,.26,.28),.3,.8),(-1.75,-1.5,.56));text('7.2 mega pixels',.15,mat((.25,.26,.28),.3,.8),(2.3,1.5,.56))
def scene(n):
    s=reset()
    if n in('clip','keys','disco','locket'):
        N=s.world.node_tree.nodes
        for q in N:
            if q.type=='BACKGROUND':q.inputs[1].default_value=.9 if q.inputs[0].is_linked else .3
        for loc,sx,sy,pw in(((-3.2,0,5),.7,8,230),((1.6,2.2,6),.5,7,170),((4.5,-3,4),1.4,5,150),((0,-5,3),8,.8,160)):
            d=bpy.data.lights.new('st','AREA');d.shape='RECTANGLE';d.size=sx;d.size_y=sy;d.energy=pw*.2;o=bpy.data.objects.new('st',d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if n=='tin':
        st=STEEL(.1);fl=STEEL(.16);rim=mat((.8,.81,.83),.12,1)
        for y,d in((2.06,1),(-2.06,-1)):
            P=rrect(6.6,3.9,.75);add(curve(P,True),fl,(0,y,0));add(curve(P,ext=.36),st,(0,y,.36));add(curve([(a,b,0) for a,b in P],bev=.075),rim,(0,y,.72));Q=rrect(6.42,3.72,.68);add(curve([(a,b,0) for a,b in Q],bev=.1),st,(0,y,.06))
            Q=rrect(5.7,3.0,.45);add(curve([(a,b,0) for a,b in Q],bev=.028),fl,(0,y,.0))
        for x in(-1.7,1.7):cyl(.1,1.0,rim,(x,0,.66),.02,(0,math.pi/2,0))
        cam(1040,1250,8.5);s.camera.data.ortho_scale=8.6
    if n=='digicam':
        camera_body();Z=.56
        gem(heart(.42,18),gm((1,.15,.45)),(-2.45,-.62,Z),.5);gem(star(.46,.21),gm((.1,.8,.78)),(-1.35,.55,Z),.5);gem(star(.36,.2,6),gm((.65,.42,.98)),(-.85,-.55,Z),.5);gem(heart(.22,16),gm((1,.35,.6)),(-2.6,.55,Z),.5);gem(star(.26,.12),gm((1,.6,.05)),(-1.75,-.25,Z),.5);gem(star(.2,.13,8),gm((.9,.9,.95)),(2.65,.95,Z),.5)
        cam(1200,800,6.7)
    if n=='viewer':
        red=mat((.62,.005,.012),.28,0,.5,0,.05);dk=mat((.02,.02,.025),.4);gl=mat((.16,.17,.19),.05,.2,1);top=[(-3.2,-1.5),(-2.9,1.2),(-1.5,1.45),(-1.15,1.05),(1.15,1.05),(1.5,1.45),(2.9,1.2),(3.2,-1.5)]
        box(6.3,2.2,1.5,red,(0,-.55,0),.3);box(5.2,1.5,1.3,red,(0,.75,-.1),.28)
        for x in(-1.75,1.75):box(2.5,1.9,.6,red,(x,-.75,.75),.26);cyl(.74,.2,red,(x,-.72,1.06),.06);tor(.66,.07,red,(x,-.72,1.16));cyl(.6,.06,gl,(x,-.72,1.15),.02)
        box(1.0,.5,.3,mat((.75,.76,.78),.2,.1,1),(0,.62,.62),.06);box(.5,.9,.6,red,(3.2,.35,.1),.16)
        cam(1100,640,7.3,(0,-1.6,12))
    if n=='heart':gem(heart(1.2,20),gm((1,.2,.5)),(0,0,0),.5);cam(420,420,2.9)
    if n=='gstar':gem(star(1.35,.62),gm((.15,.82,.8)),(0,0,0),.45);cam(420,420,2.9)
    if n=='gflower':
        for i in range(5):a=math.pi/2+i*2*math.pi/5;gem([(math.cos(t)*.48,math.sin(t)*.56) for t in(j/10*2*math.pi for j in range(10))],gm((.9,.4,.8)),(.72*math.cos(a),.72*math.sin(a),0),.6,rot=a-math.pi/2)
        gem([(math.cos(t)*.34,math.sin(t)*.34) for t in(j/8*2*math.pi for j in range(8))],gm((1,.7,.1)),(0,0,.25),.6);cam(420,420,2.9)
    if n=='button':
        p=mat((.93,.28,.5),.22,0,.8);tor(1.05,.2,p,(0,0,.12));cyl(1.1,.2,p,(0,0,.05),.05)
        for x in(-.26,.26):
            for y in(-.26,.26):cyl(.13,.1,mat((.25,.04,.1),.5),(x,y,.12),.02);tor(.15,.035,p,(x,y,.17))
        cam(420,420,2.8)
    if n=='pin':
        r=mat((.7,.01,.02),.1,0,1);bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=64,ring_count=32);o=bpy.context.object;o.scale=(1,1,.75);bpy.ops.object.shade_smooth();o.data.materials.append(r);cam(300,300,2.3)
    if n=='clip':
        ch=mat((.8,.81,.83),.22,1,0,.12);box(2.6,.8,.35,ch,(0,-.6,0),.1);tor(.55,.07,ch,(0,.55,.15));box(1.3,1.1,.14,ch,(0,.1,.1),.16);cyl(.28,.3,mat((.05,.05,.06),.4),(0,.25,.05),.02);cam(420,360,3.1)
    if n=='locket':
        ch=mat((.82,.82,.84),.1,1)
        for x,rt in((-1.08,.1),(1.08,-.1)):
            H=[(a*math.cos(rt)-b*math.sin(rt),a*math.sin(rt)+b*math.cos(rt),0) for a,b in heart(1.12,90)];add(curve(H,bev=.13),ch,(x,0,0))
            add(curve([(a,b) for a,b,c in H],True),mat((.95,.75,.82),.5),(x,0,-.05))
        tor(.5,.05,ch,(0,1.55,0),(0,.5,0));cyl(.07,.7,ch,(0,.0,.05),.02,(math.pi/2,0,0));cam(760,560,5.2);s.camera.location.y=.35
    if n=='keys':
        ch=mat((.78,.79,.81),.26,1,0,.14);br=mat((.86,.64,.3),.28,1,0,.14)
        tor(.95,.06,ch,(0,1.6,0));tor(.95,.06,ch,(.02,1.62,.1),(.06,0,0))
        for a,m in((-.5,ch),(0,br),(.45,ch)):
            c=Vector((.95*math.sin(a),1.6-.95*math.cos(a),0));z=.1*(a+1);u=Vector((math.sin(a),-math.cos(a),0));rt=(0,0,a)
            p=c+u*.42;cyl(.56,.1,m,(p.x,p.y,z),.03,rt);cyl(.15,.14,mat((.03,.03,.03),.6),(p.x-u.x*.28,p.y-u.y*.28,z),.01)
            p=c+u*1.75;box(.36,1.75,.08,m,(p.x,p.y,z),.03,rt);v=Vector((-u.y,u.x,0))
            for k,w in enumerate((.1,.16,.08,.14,.1)):q=c+u*(1.35+k*.25)+v*.2;box(.1+w,.17,.075,m,(q.x,q.y,z),.02,rt)
        cam(560,760,5.9);s.camera.location.y=.15
    if n=='phone':
        r=mat((.62,.008,.015),.14,0,1);P=[]
        for i in range(41):t=i/40;P.append((.55*math.sin(math.pi*t)+.1,-2+4*t,.0))
        c=curve(P,bev=.36,closed=False);add(c,r)
        for y in(-2,2):box(1.35,.95,.95,r,(-.15,y,0),.34);cyl(.5,.25,r,(-.75,y,0),.06,(0,math.pi/2,0));cyl(.4,.1,mat((.03,.0,.0),.5),(-.87,y,0),.02,(0,math.pi/2,0))
        C=[(.1+.16*math.cos(i*.7)+.05*math.sin(i*.02),-2.45-i*.011,.16*math.sin(i*.7)) for i in range(150)];add(curve(C,bev=.045,closed=False),r);cam(380,900,7.2);s.camera.location=(-.0,-.7,12)
    if n=='disco':
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=26,ring_count=16);o=bpy.context.object;o.data.materials.append(mat((.95,.95,1),.05,1));bm=bmesh.new();bm.from_mesh(o.data);import random;random.seed(3);[setattr(v,'co',v.co*(1+random.uniform(-.018,.018))) for v in bm.verts];bmesh.ops.inset_individual(bm,faces=bm.faces,thickness=.012,depth=.02);bm.to_mesh(o.data);o.rotation_euler=(1.2,.2,0);cyl(.16,.3,mat((.8,.8,.82),.15,1),(0,1.08,0),.02,(math.pi/2,0,0));cam(380,400,2.6);s.camera.location.y=.08
    if n=='beads':
        cols=[(.95,.35,.55),(.95,.95,.97),(.45,.75,.95),(1,.8,.25),(.65,.5,.9),(.5,.85,.6)]
        for i in range(30):
            a=i/30*2*math.pi;bpy.ops.mesh.primitive_uv_sphere_add(radius=.17 if i%3 else .21,location=(1.7*math.cos(a),1.35*math.sin(a),0),segments=32,ring_count=16);o=bpy.context.object;bpy.ops.object.shade_smooth();o.data.materials.append(mat(cols[i%6],.15,0,1))
        cam(560,460,4.1)
    if n in('bunnydoll','catdoll'):
        def fur(c):
            m=mat(c,.95,0,0,0,.9);b=m.node_tree.nodes['Principled BSDF'];b.inputs['Sheen Weight'].default_value=.7;b.inputs['Sheen Roughness'].default_value=.4;return m
        bun=n=='bunnydoll';F=fur((.93,.86,.8) if bun else (.86,.66,.44));W=fur((.97,.94,.9));K=fur((.9,.55,.6));D=mat((.95,.6,.7) if bun else (.55,.72,.9),.7,0,0,0,.5);E=mat((.02,.015,.015),.08,0,1)
        def sp(r,loc,sc,m,rot=(0,0,0)):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,rotation=rot,segments=64,ring_count=32);o=bpy.context.object;o.scale=sc;bpy.ops.object.shade_smooth();o.data.materials.append(m);return o
        EA=fur((.80,.62,.50));
        if bun:
            RB=mat((.93,.28,.36),.8,0,0,0,.6);sp(.86,(.16,1.52,-.02),(1.08,.56,.92),RB,(0,0,-.16));sp(.12,(.33,2.0,.0),(.6,1.3,.6),mat((.35,.6,.3),.7),(0,0,-.2))
            for i in range(7):a=i/7*2*math.pi;sp(.2,(.3+.22*math.cos(a),1.95+.03*math.sin(a),.22*math.sin(a)),(1.0,.28,.7),mat((.42,.68,.36),.7),(0,-a,-.2))
            for q in((-.5,1.6,.62),(-.12,1.78,.66),(.3,1.6,.82),(.72,1.66,.5),(-.15,1.46,.86),(.6,1.36,.78),(-.62,1.33,.66)):sp(.05,q,(.8,1.3,.6),mat((1,.9,.6),.5))
        sp(1,(0,.75,0),(1.05,.92,.9),F);sp(.5,(0,.5,.62),(1,.72,.6),W);sp(.1,(0,.63,.95),(1.2,.8,.7),mat((.45,.2,.22),.3))
        for x in(-1,1):
            sp(.15 if bun else .125,(.43*x,.72,.79),(1,1.1,.6),E);sp(.045,(.43*x+.05,.8,.9),(1,1,.5),mat((1,1,1),.3));sp(.18,(.62*x,.5,.68),(1.1,.7,.4),K)
            if bun:sp(.42,(1.12*x,.42,.12),(.78,2.0,.55),EA,(0,0,.2*x));sp(.3,(1.14*x,.34,.33),(.62,2.0,.3),K,(0,0,.2*x))
            else:
                bpy.ops.mesh.primitive_cone_add(radius1=.42,radius2=.06,depth=.75,location=(.66*x,1.6,0),rotation=(-math.pi/2,0,0));o=bpy.context.object;o.scale=(1,.5,1);o.rotation_euler=(-math.pi/2,.0,-.35*x);b=o.modifiers.new('b','BEVEL');b.width=.1;b.segments=5;bpy.ops.object.shade_smooth();o.data.materials.append(F)
            sp(.3,(.75*x,-.55,.25),(.6,1.2,.6),F,(0,0,.5*x));sp(.33,(.36*x,-1.55,.35),(.75,.85,1),F)
        bpy.ops.mesh.primitive_cone_add(radius1=1.0,radius2=.42,depth=1.5,location=(0,-.75,0),rotation=(-math.pi/2,0,0),vertices=96);o=bpy.context.object;o.scale=(1,.75,1);b=o.modifiers.new('b','BEVEL');b.width=.12;b.segments=6;bpy.ops.object.shade_smooth();o.data.materials.append(D)
        for i in range(26):a=i/26*2*math.pi;sp(.11,(.98*math.cos(a),-1.46,.74*math.sin(a)),(1,.8,1),mat((.98,.97,.95),.8))
        for i in range(5):sp(.1,(-.2+i*.1,-.1+.02*abs(i-2),.5),(1,.8,.7),mat((.98,.97,.95),.8))
        sp(.07,(0,-.45,.62),(1,1,.5),mat((1,.95,.9),.2,0,1));cam(620 if bun else 520,700,4.75);s.camera.location.y=.15
    s.render.filepath=OUT+n+'.png';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';bpy.ops.render.render(write_still=True)
for n in sys.argv[1:]:scene(n);print('OK',n,flush=True)
