"""Blender 4.5.17. Run on fit/BaiFit.blend. No external game assets."""
from pathlib import Path
import sys,math
import bpy as b
from math import sin,cos,pi,exp,sqrt
from mathutils import Vector
D=Path(__file__).resolve().parent
s=b.context.scene
O=b.data.objects
rig=O['Armature']
assert Path(b.data.filepath).name=='BaiFit.blend'
s.frame_set(1)
O.remove(O['Dress'],do_unlink=True)
group=b.data.collections.new('Snowfall | costume')
s.collection.children.link(group)
def g(x,w):return exp(-(x/w)**2)
def fabric(name,hexcode):
    color=[(v/255)**2.2 for v in bytes.fromhex(hexcode)]
    m=b.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    nt=m.node_tree;nt.nodes.clear()
    def new(kind,x):
        N=nt.nodes.new('ShaderNode'+kind);N.location.x=x
        return N
    normal=new('NewGeometry',-780)
    dot=new('VectorMath',-540);dot.operation='DOT_PRODUCT'
    dot.inputs[1].default_value=(-.5,-.68,.53)
    r=new('ValToRGB',-310);r.color_ramp.interpolation='EASE'
    for i,(pos,power) in enumerate([(0,.49),(.35,.72),(.46,.90),(.99,1.04)]):
        e=r.color_ramp.elements[i] if i<2 else r.color_ramp.elements.new(pos)
        e.position=pos;e.color=(*[min(1,x*power+(.048 if j==2 else .013)*(1-pos)) for j,x in enumerate(color)],1)
    light=new('Emission',0)
    out=new('OutputMaterial',240)
    for x,y in [(normal.outputs['Normal'],dot.inputs[0]),(dot.outputs['Value'],r.inputs[0]),(r.outputs[0],light.inputs[0]),(light.outputs[0],out.inputs[0])]:nt.links.new(x,y)
    return m
snow=fabric('Snow','F2F4FF')
ice=fabric('Frost','AEC7E7')
indigo=fabric('Twilight','3F4B72')
steel=fabric('Blue steel','6282B1')
silver=fabric('Silver','E2EAFB')
pale=fabric('Mist','CFDFF8')
jade=fabric('Jade','8DE3F0')
face=O['Face'];body=O['Body'];shoes=O['Shoes']
for o in (body,shoes):
    for mod in list(o.modifiers):
        if mod.type=='NODES':o.modifiers.remove(mod)
    for k in [snow,ice,indigo,steel,silver,pale]:o.data.materials.append(k)
for v in body.data.vertices:
    x,y,z=v.co
    if z<.9:
        q=1 if x>0 else -1
        w=exp(-((z-.73)/.16)**2)
        v.co.x+=q*(.009*w)+(x-.076*q)*.08*w
        v.co.y*=1+.09*w
for p in body.data.polygons:
    x,y,z=p.center
    if z<1.04:p.material_index=6 if z>.48 else 4
    elif z<1.427 and abs(x)<.54:
        p.material_index=7 if .461<abs(x)<.521 else 4
for p in shoes.data.polygons:p.material_index=7 if p.center.z<.038 else 4
def skin(z):
    cuts=[(.97,'Hips'),(1.084,'Spine'),(1.20,'Chest'),(1.35,'UpperChest')]
    z=max(.97,min(1.35,z))
    for (a,n),(e,k) in zip(cuts,cuts[1:]):
        if z<=e:
            t=(z-a)/(e-a)
            return {'C_'+n:1-t,'C_'+k:t}
def mesh(name,V,F,mat,bind=None):
    m=b.data.meshes.new(name);m.from_pydata(V,[],F);m.update()
    o=O.new(name,m);group.objects.link(o)
    o.parent=rig;o.matrix_world.identity()
    # rig is rotated 180 degrees in world space
    o.matrix_parent_inverse=rig.matrix_world.inverted()
    o.location=(0,0,0);o.rotation_euler=(0,0,0)
    m.materials.append(mat)
    for f in m.polygons:f.use_smooth=True
    for i,p in enumerate(V):
        for k,w in ({bind:1} if bind else skin(p[2])).items():
            if w<.00001:continue
            key='J_Bip_'+k
            assert key in rig.data.bones
            (o.vertex_groups.get(key) or o.vertex_groups.new(name=key)).add([i],w,'REPLACE')
    o.modifiers.new('Weights','ARMATURE').object=rig
    return o
def rows(n,R,m,bind=None,closed=False):
    k=len(R[0]);F=[]
    for i in range(1,len(R)):
        for j in range(k if closed else k-1):
            u=i*k+j;v=i*k+(j+1)%k;F.append([u-k,v-k,v,u])
    return mesh(n,sum(R,[]),F,m,bind)
def tube(n,P,r,m,bind=None):
    R=[]
    for i,p in enumerate(P):
        d=(Vector(P[min(i+1,len(P)-1)])-Vector(P[max(i-1,0)])).normalized()
        u=d.orthogonal().normalized();v=d.cross(u)
        R.append([Vector(p)+r*(u*cos(t*pi/5)+v*sin(t*pi/5)) for t in range(10)])
    return rows(n,R,m,bind,True)
def ring(n,levels,m,bind=None):
    return rows(n,[[(x+w*sin(t*pi/48),y-d*cos(t*pi/48),z) for t in range(96)] for z,w,d,x,y in levels],m,bind,True)
# fitted white jacket; front half has extra depth
levels=[(1.01,.157,.113),(1.06,.14,.128),(1.105,.119,.134),(1.15,.12,.149),(1.19,.132,.161),(1.23,.146,.181),(1.265,.152,.19),(1.29,.152,.181),(1.315,.15,.161),(1.34,.153,.135),(1.37,.151,.108),(1.402,.126,.082),(1.424,.098,.061),(1.444,.054,.05)]
def dim(z):
    for (a,w,d),(e,W,H) in zip(levels,levels[1:]):
        if z<=e+.00001:
            t=(z-a)/(e-a)
            return w+(W-w)*t,d+(H-d)*t
    return .054,.05
def chest(x,z):
    w,d=dim(z);return -d*max(.001,1-abs(x/w)**2.6)**(1/2.6)
R=[]
for i in range(87):
    z=1.01+.434*i/86;w,d=dim(z);row=[]
    for j in range(120):
        t=j*pi/60;x=w*sin(t)
        row.append((x,chest(x,z) if cos(t)>0 else -min(.099,d)*cos(t),z))
    R.append(row)
rows('Silk jacket',R,snow,None,True)
for q in [-1,1]:
    for a,c,m in [(-.019,.019,ice),(-.021,-.018,steel),(.018,.022,silver)]:
        R=[]
        for i in range(66):
            z=1.444-i*(.337 if q>0 else .094)/65
            x=q*(.037-.152*(1-exp(-(1.444-z)*3.13)))
            R.append([(x+j,chest(x+j,z)-(.008 if q>0 else .004),z) for j in (a,(a+c)/2,c)])
        rows('Cross lapel',R,m)
ring('Sash',[(1.027,.159,.124,0,-.009),(1.09,.131,.128,0,-.022),(1.148,.132,.134,0,-.03)],indigo)
for h in (1.034,1.137):
    ring('Braid',[(z,.16 if h<1.05 else .135,.14,0,-.025) for z in (h,h+.005)],ice)
for q in [-1,1]:
    for h,mat in [(0,steel),(.019,silver)]:
        rows('Fold',[[(.136*sin(a),-.033-.144*cos(a),1.064+h+j+q*.033*sin(a)) for a in [i*pi/50 for i in range(-25,26)]] for j in [0,.019 if not h else .003]],mat)
# Continuous wrapped panels with a dipped hem at the side seams
def panel(t,u):
    h=.245+.31*sin(t)**2-.105*sin(t)*cos(t)+.08*(1-cos(t))
    return ((.151+.121*u**.78)*sin(t),-(.146+.055*u**.86)*cos(t),1.044-u*h)
R=[[panel(i*pi/90,u/40) for i in range(180)] for u in range(41)]
rows('Outer skirt',R[:34][::-1],snow,None,True)
rows('Silk edge',R[33:][::-1],ice,None,True)
tube('Hem thread',R[-1]+R[-1][:1],.0024,steel)
# Diagonal front silk panel
R=[]
for i in range(31):
    u=i/30;row=[]
    for j in range(61):
        v=j/60;a=-1.28+2.05*v+.13*u
        x=(.155+.11*u)*sin(a)
        y=-(.15+.071*u)*cos(a)-.012
        row.append((x,y,1.041-u*(.485-.292*v)))
    R.append(row)
rows('Folded silk',R[::-1],pale)
tube('Lap trim',R[-1],.003,steel)
tube('Seam',[r[-1] for r in R],.002,steel)
for q in (-1,1):
    bind=('L' if q>0 else 'R')+'_LowerLeg'
    for z,h,r,m in [(.13,.34,.046,snow),(.45,.024,.050,steel),(.435,.009,.050,ice),(.152,.018,.037,steel)]:
        ring('Boot',[(Z,r*(.72+.32*exp(-((Z-.402)/.118)**2)) if h>.2 else r,r*(.86+.35*exp(-((Z-.389)/.127)**2)) if h>.2 else r*1.14,q*(.044+.011*(Z-.144)/.44),.042-.014*(Z-.144)/.44) for Z in [z+i*h/20 for i in range(21)]],m,bind)
for i in range(6):
    t=pi*i/3
    def tip(d,h=0):return (.075+d*sin(t)+h*cos(t),-.179,1.085+d*cos(t)-h*sin(t))
    tube('Crystal',[tip(0),tip(.048)],.003,silver)
    for q in [-1,1]:tube('Crystal',[tip(.023),tip(.037,.012*q)],.002,silver)
tube('Pearl',[(.075,-.176,1.055),(.075,-.197,.976)],.003,steel)
ring('Jade',[(.913,.008,.008,.075,-.219),(.977,.007,.007,.075,-.197)],jade)


# Frost-branch embroidery draped on the diagonal panel.
def vine(u,v):
    a=(v-.5)*2.05-.255+.13*u
    return ((.155+.11*u)*sin(a),-(.15+.071*u)*cos(a)-.017,1.041-u*(.485-.292*v))
def branch(x,y,dx,dy,r,depth):
    path=[vine(x+dx*t,y+dy*t+.012*sin(pi*t)) for t in (0,.2,.4,.6,.8,1)]
    tube('Frost embroidery',path,r,steel if depth else silver)
    if depth:
        for j,t in enumerate((.25,.46,.64,.84)):
            q=(-1)**j
            branch(x+dx*t,y+dy*t+.012*sin(pi*t),.4*dx+q*dy*.27,.43*dy-q*dx*.43,r*.69,depth-1)
branch(.91,.18,-.34,.46,.0019,2)
for t in (.29,.47,.62,.78):
    tube('Seed',[vine(.91-.34*t,.18+.46*t),vine(.905-.34*t,.19+.46*t)],.004,silver)
for i in range(3):
    t=i*pi/3
    tube('Brooch',[(x,chest(x,z)-.004,z) for x,z in [(.072+j*.026*cos(t),1.347+j*.026*sin(t)) for j in [-1,-.5,0,.5,1]]],.0017,steel)
for q in [-1,1]:
    for z in (.462,.45,.439):
        ring('Silver welt',[(Z,.051,.06,q*.052,.032) for Z in (z,z+.002)],silver,('L' if q==1 else 'R')+'_LowerLeg')
# cool the complexion and tint the brows
for j in [2,3,4,7]:
    mat=face.data.materials[j]
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    src=nodes['Mtoon1BaseColorTexture.Image'].outputs[0]
    old=list(src.links)
    h=nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=.53 if j==7 else .18
    h.inputs['Value'].default_value=.88 if j==7 else (.24 if j==4 else .64)
    links.new(src,h.inputs['Color'])
    for a in old:links.new(h.outputs['Color'],a.to_socket)
for k in face.data.shape_keys.key_blocks:
    if k.name.endswith('MTH_Down'):k.value=.72
    for p in k.data:
        x,y,z=p.co
        p.co.z+=.004*g(z-1.50,.012)*g(x,.009)-.005*g(z-1.50,.012)*g(abs(x)-.023,.006)
        p.co.x*=1-.045*g(z-1.504,.04)
        p.co.z+=.0003*g(z-1.56,.03)*g(abs(x)-.052,.015)
# Add a tapered cool-toned iris by mapping luminance in the existing UV.
nodes=face.data.materials[5].node_tree.nodes
for n in nodes:
    if n.type=='VALTORGB':
        for e,col in zip(n.color_ramp.elements,[(.001,.006,.035,1),(.008,.048,.13,1),(.035,.30,.53,1),(.48,.92,1,1)]):e.color=col
for q in (-1,1):
    for z,scale,m in [(.422,.94,steel),(.407,.94,ice)]:
        tube('Boot chevron',[(q*.097,-.012,z+.018),(q*.049,-.035,z-.023),(q*.003,-.009,z+.018)],.004,m,('L' if q==1 else 'R')+'_LowerLeg')
for i in range(6):
    a=i*pi/3
    tube('Ice halo',[(.075+.042*sin(a+t),-.18,1.085+.042*cos(a+t)) for t in [0,pi/3]],.0018,silver)
cam=s.camera
s.render.image_settings.file_format='PNG'
s.render.resolution_x=720;s.render.resolution_y=1080
s.eevee.taa_render_samples=14
def shot(n,size,z,a=0,f=1):
    s.frame_set(f);cam.location=(5*sin(a),-5*cos(a),z)
    cam.rotation_euler=(pi/2,0,a);cam.data.ortho_scale=size
    s.render.filepath=str(D/(n+'.png'));b.ops.render.render(write_still=True)
shot('front',1.96,.88)
shot('head',.605,1.548)
shot('side',1.98,.89,1.40)
shot('move',1.85,.925,0,76)


shot('angle',.68,1.51,.67)
shot('turn',1.97,.88,-.52,143)
s.frame_set(1)
cam.location=(0,-5,.89);cam.rotation_euler=(pi/2,0,0);cam.data.ortho_scale=2.14
s.render.resolution_x=816;s.render.resolution_y=1080
s.render.image_settings.file_format='FFMPEG'
s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264'
s.render.ffmpeg.constant_rate_factor='HIGH';s.render.ffmpeg.audio_codec='NONE'
s.render.filepath='//Snowfall.mp4'
s.eevee.taa_render_samples=8
out=D/'Snowfall.blend'
if out.exists():raise FileExistsError(out)
b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
