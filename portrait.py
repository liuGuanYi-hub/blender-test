"""Portrait pass for Bai_v005. Run with Blender 4.5 in a fresh output folder."""
import bpy as b
import numpy as np
from math import pi, sin, cos, exp, sqrt, atan2, radians
from mathutils import Vector
from pathlib import Path
import sys
D=Path(__file__).resolve().parent
final='publish' in sys.argv
dest=D/'Bai_v006.blend'
if final and dest.exists():raise FileExistsError(dest)
s=b.context.scene
O=b.data.objects
rig=next(o for o in s.objects if o.type=='ARMATURE')
s.frame_set(1)
s.view_settings.view_transform='Standard'
s.view_settings.exposure=0
s.render.resolution_percentage=100
s.eevee.taa_render_samples=8
U=.00175
face=O['Face.Continuous']
blink=face.data.shape_keys.key_blocks['Blink']
def render(n,cam='Front'):
    s.camera=O[cam]
    s.render.filepath=str(D/'review'/n)+'.png'
    b.ops.render.render(write_still=True)
def shade(name,color=None,weight=.2):
    a=b.data.materials.new(name);a.use_nodes=True
    tree=a.node_tree;nodes=tree.nodes;nodes.clear()
    def node(kind,x,y):
        v=nodes.new('ShaderNode'+kind);v.location=x,y
        return v
    link=tree.links.new
    out=node('OutputMaterial',590,40)
    emit=node('Emission',380,40)
    link(emit.outputs[0],out.inputs[0])
    mix=node('MixRGB',140,40);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=weight
    if color:
        a.diffuse_color=(*color,1);mix.inputs[1].default_value=(*color,1)
    else:
        col=node('VertexColor',-290,210);col.layer_name='Paint'
        link(col.outputs[0],mix.inputs[1])
    # Smooth normal response to fixed studio key, independent of shadow maps
    geom=node('NewGeometry',-700,-40)
    dot=node('VectorMath',-480,-40);dot.operation='DOT_PRODUCT'
    dot.inputs[1].default_value=(-.43,-.67,.60)
    link(geom.outputs['Normal'],dot.inputs[0])
    ramp=node('ValToRGB',-230,-50);cr=ramp.color_ramp
    cr.elements[0].color=(.28,.28,.42,1)
    cr.elements[1].color=(1,1,1,1)
    cr.elements.new(.22).color=(.48,.5,.65,1)
    cr.elements.new(.38).color=(.92,.94,1,1)
    cr.interpolation='EASE'
    link(dot.outputs['Value'],ramp.inputs[0]);link(ramp.outputs[0],mix.inputs[2])
    link(mix.outputs[0],emit.inputs[0])
    return a
def paint(mesh,colors):
    attr=mesh.color_attributes.new(name='Paint',type='FLOAT_COLOR',domain='POINT')
    for p,c in zip(attr.data,colors):p.color=(*c,1)
def gauss(x,w):return exp(-(x/w)**2)
# Analytic iris pigment on the globe, UV coordinates follow the Down key.
Y,X=np.mgrid[-1:1:512j,-1:1:512j]
x=X*20/6.65;y=(Y*20-.25)/7.3
r=np.hypot(x,y);angle=np.arctan2(y,x)
def arr(rgb):return np.array(rgb,dtype=float)
def smooth(x):return np.clip(x,0,1)[...,None]
def blend(a,b,f):return a+(b-a)*smooth(f)
base=blend(arr([.94,.97,1]),arr([.38,.42,.57]),(y-.02)*1.35)
iris=blend(arr([.025,.07,.21]),arr([.15,.73,1]),.45-y*.62)
iris+=smooth((np.sin(41*angle+r*3)+np.cos(57*angle))*.12*(r<.9)*(y<0))*.6
iris=blend(iris,arr([.58,1,1]),1-np.abs(r-.73)*10-(y+.22)*2)
iris=blend(iris,arr([.026,.08,.19]),(r-.83)*6)
iris=blend(iris,arr([.008,.028,.08]),(1-abs(x)/.275-abs(y)/.76)*18)
rgb=blend(base,iris,(1-r)*100)
for u,v,radius in [(-.43,.28,.158),(-.21,.43,.06),(.43,-.42,.085),(.62,-.27,.045)]:
    rgb=blend(rgb,arr([1,1,1]),(radius-np.hypot(x-u,y-v))*80)
image=b.data.images.new('Ice | iris & sclera',512,512,alpha=True)
image.colorspace_settings.name='Non-Color'
image.pixels.foreach_set(np.dstack((rgb,np.ones_like(X))).astype('f').ravel())
image.pack()
eye_mat=shade('Ice | cornea',(.35,.67,.99),0)
t=eye_mat.node_tree
tex=t.nodes.new('ShaderNodeTexImage');tex.image=image;tex.extension='EXTEND';tex.location=(-230,240)
t.links.new(tex.outputs[0],next(n for n in t.nodes if n.type=='MIX_RGB').inputs[1])
for q in [-1,1]:
    obj=O['Eye'+str(q)]
    mesh=obj.data
    uv=mesh.uv_layers.new(name='Iris')
    for loop in mesh.loops:
        a,_,z=mesh.vertices[loop.vertex_index].co/U
        uv.data[loop.index].uv=((a-20*q+.55*q)/40+.5,(z-910)/40+.5)
    for slot in obj.material_slots:slot.material=eye_mat
    # Collapse the obsolete overlay caps inside the eye surface.
    for k in mesh.shape_keys.key_blocks:
        for v in list(k.data)[680:]:
            v.co.y+=U*4
ink=shade('Ink',(.027,.021,.05),0)
lip=shade('Rose',(.88,.54,.53),.12)
face.data.materials[1]=lip
face.data.materials[2]=shade('Lip seam',(.12,.035,.055),0)
for o in s.objects:
    if o.name.startswith(('Brow','Eyeliner')):o.data.materials[0]=ink
skin=shade('Porcelain',None,.11)
face.data.materials[0]=skin
def derm(v):
    x,y,z=v.co/U;x=abs(x)
    blush=gauss(x-28,14)*gauss(z-899,6)
    shadow=.36*gauss(x-21,16)*gauss(z-915,5)+.22*gauss(x,26)*gauss(z-849,11)
    return (.995-.35*shadow,.836-.09*blush-.62*shadow,.78-.057*blush-.46*shadow)
paint(face.data,map(derm,face.data.vertices))
# soften resting mouth curvature
for k in face.data.shape_keys.key_blocks:
    for p in k.data:
        x,y,z=p.co/U
        if y<-45 and abs(z-881)<7:p.co.z+=U*.58*gauss(abs(x)-9,3)*gauss(z-880,3)
old=[o for o in s.objects if o.type=='MESH' and o.users_collection[0].name.startswith('03')]
for o in old:b.data.objects.remove(o,do_unlink=True)
if final:render('11/eyes')


collection=b.data.collections.new('08 | Silver silk')
s.collection.children.link(collection)
silver=shade('Moon silver',None,.43)
edge=shade('Contour',(.135,.135,.25),.16)
shine=shade('Silk',(.89,.90,1),.28)
def piece(n,V,F,material,colors=None,bone='head'):
    data=b.data.meshes.new(n)
    data.from_pydata([Vector(v)*U for v in V],[],F)
    data.update()
    o=O.new(n,data);collection.objects.link(o)
    data.materials.append(material)
    for p in data.polygons:p.use_smooth=True
    if colors:paint(data,colors)
    o.parent=rig
    main=o.vertex_groups.new(name=bone)
    main.add(range(len(V)),1,'REPLACE')
    if bone=='head' and min(v[2] for v in V)<865:
        chest=o.vertex_groups.new(name='chest')
        for i,v in enumerate(V):
            t=min(1,max(0,(878-v[2])/135))
            if t:
                w=t*t*(3-2*t)
                main.add([i],1-w,'REPLACE')
                chest.add([i],w,'REPLACE')
    o.modifiers.new('Armature','ARMATURE').object=rig
    return o
def spline(points,t):
    z=t*(len(points)-1)
    j=min(int(z),len(points)-2)
    f=z-j
    a,h,k,d=[Vector(points[max(0,min(i,len(points)-1))]) for i in range(j-1,j+3)]
    return .5*((2*h)+(-a+k)*f+(2*a-5*h+4*k-d)*f*f+(-a+3*h-3*k+d)*f*f*f)
def stroke(path,width,color=edge,n='Line',taper=True):
    verts=[];faces=[]
    for i,p in enumerate(path):
        w=width*(.08+.92*sin(pi*i/(len(path)-1))**.52 if taper else 1)
        axis=(path[min(len(path)-1,i+1)]-path[max(0,i-1)]).normalized()
        a=axis.cross(Vector((0,1,0))).normalized();h=axis.cross(a)
        for j in range(5):
            verts.append(p+w*(cos(j*2*pi/5)*a+sin(j*2*pi/5)*h))
            if i:
                k=i*5+j;l=i*5+(j+1)%5
                faces.append((k-5,l-5,l,k))
    return piece(n,verts,faces,color)
def line(points,w,material=ink):
    return stroke([spline(points,i/30) for i in range(31)],w,material)
for q in [-1,1]:
    # Lower lashes follow lower eyelid via the same blink driver
    pts=[];shut=[]
    for i in range(31):
        t=pi*(.14+.85*i/30);f=-cos(t)
        x=20+13*f
        for ls,depth in [(pts,3.8),(shut,2)]:
            z=908.7+2*f-depth*sin(t)
            y=-29-21*sqrt(max(.01,1-((x-20)/18)**2-((z-910)/21)**2))+.49*(x-20)
            ls.append(Vector((x*q,y-1.35,z)))
    lash=stroke(pts,.29,ink,'Lower lash')
    lash.shape_key_add(name='Basis')
    key=lash.shape_key_add(name='Close')
    for i,v in enumerate(key.data):v.co+=(shut[i//5]-pts[i//5])*U
    dr=key.driver_add('value').driver
    var=dr.variables.new();var.name='v';var.targets[0].id_type='KEY'
    var.targets[0].id=face.data.shape_keys;var.targets[0].data_path=blink.path_from_id('value');dr.expression='v'
    for h in range(2):
        w=line([(q*28,-46,914-h*.7),(q*32,-42,914-h),(q*(38-2*h),-36,917-h*2)],1.02-h*.32)
        w.shape_key_add(name='Basis')
        wing=w.shape_key_add(name='Fold')
        for j,p in enumerate(wing.data):p.co.z-=U*(5.9-3.3*j/154)
        dr=wing.driver_add('value').driver
        var=dr.variables.new();var.name='v';var.targets[0].id_type='KEY'
        var.targets[0].id=face.data.shape_keys;var.targets[0].data_path=blink.path_from_id('value');dr.expression='v'
line([(-.5,-59,898),(-1.5,-60.6,895),(-.2,-60.3,893)],.28,shade('Nose',(.63,.28,.27),0))
# Each ribbon is swept with a convex front, folded underside and tapered contour.
def ribbon(name,P,phi,seed=0,trim=True):
    A=Vector((cos(phi),sin(phi),0))
    outward=Vector((sin(phi),-cos(phi),0))
    V=[];F=[];C=[];paths=[[],[],[]]
    N=50;K=18
    for i in range(N+1):
        t=i/N
        x,y,z,w=spline(P,t)
        w=max(w,.035)
        center=Vector((x,y,z))
        tangent=(spline(P,min(1,t+.005)).xyz-spline(P,max(0,t-.005)).xyz).normalized()
        across=(A-tangent*A.dot(tangent)).normalized()
        normal=tangent.cross(across).normalized()
        if normal.dot(outward)<0:normal=-normal
        for j in range(K):
            ang=2*pi*j/K
            u=cos(ang);v=sin(ang)
            pos=center+w*(across*u+normal*(.29*v))
            V.append(pos)
            tone=.68+.16*v-.24*abs(u)**3+.036*sin(9*u+seed)
            band=gauss(z-953-3*sin(u*3+seed),6+2*cos(7*u))
            tone+=.30*band+.11*gauss(u-.3,.13)
            C.append((tone*.93,tone*.95,min(1.0,tone*1.09+.045)))
            if i:
                k=i*K+j;l=i*K+(j+1)%K
                F.append((k-K,l-K,l,k))
            if j==0:paths[0].append(pos)
            if j==K//2:paths[1].append(pos)
            if j==4:paths[2].append(pos+.13*normal)
    piece(name,V,F,silver,C)
    if trim:
        for p in paths[:2]:stroke(p,.32)
        stroke(paths[2][6:-5],.29,shine,'Glint')
# Cap transitions from forehead into nape.
V=[];F=[];C=[]
for i in range(41):
    for j in range(96):
        t=2*pi*j/96
        a=.0001+i/40*(1.21+.56*(1+sin(t)))
        V.append((56*sin(a)*cos(t),4+61*sin(a)*sin(t),924+75*cos(a)))
        C.append((.69,.71,.85))
        if i:
            k=i*96+j;l=i*96+(j+1)%96
            F.append((k-96,k,l,l-96))
piece('Scalp',V,F,silver,C)
for q in (-1,1):
    def lock(P,angle,seed):
        ribbon('Fringe',[(q*x,y,z,w) for x,y,z,w in P],q*angle,seed)
    lock([(0,0,998,2),(24,-14,991,11),(45,-23,966,14),(52,-24,920,11),(48,-31,890,8),(36,-42,872,0)],.84,3)
    lock([(0,-4,999,1),(20,-40,984,12),(35,-44,956,11),(44,-42,922,9),(49,-38,899,0)],.63,2)
    lock([(0,-6,998,2),(12,-42,984,12),(21,-53,952,12),(27,-52,933,7),(40,-47,918,0)],.28,4)
    lock([(18,1,996,3),(43,-12,976,8),(56,-17,938,8),(54,-27,901,6),(48,-35,879,4),(52,-23,857,0)],.75,5)
    lock([(35,0,980,2),(53,-15,946,6),(56,-25,897,8),(51,-38,850,7),(55,-70,796,6),(62,-86,759,3),(55,-91,728,0)],.21,8)
    lock([(44,1,969,1),(57,-12,930,6),(59,-23,878,6),(53,-27,842,4),(55,-52,807,0)],.4,11)
ribbon('Part',[(0,-2,999,1),(-5,-35,991,7),(-9,-54,968,11),(-12,-60,941,9),(-25,-58,919,0)],-.13,0)
ribbon('Hero bang',[(0,-2,1000,.4),(4,-32,994,10),(7,-54,973,15),(8,-63,948,13),(2,-64,924,8),(-11,-62,899,.01)],.04,1)
ribbon('Accent',[(0,-9,999,.3),(9,-47,984,6),(12,-59,956,6),(13,-62,937,3),(8,-64,923,.01)],.11,9)


for q in (-1,1):
    ribbon('Flyaway',[(q*13,-41,984,.08),(q*37,-45,960,1.3),(q*46,-45,933,1.7),(q*43,-45,911,.9),(q*37,-45,898,.04)],q*.45,8)
    ribbon('Flyaway',[(q*26,-30,982,.08),(q*51,-28,957,1.4),(q*61,-19,926,1.6),(q*64,-18,897,1),(q*55,-32,869,.01)],q*.55,13)
ribbon('Wisp',[(3,-43,987,.01),(-1,-61,965,3),(-1,-67,941,2),(-5,-66,918,1.2),(-10,-61,914,.05)],.2,7)
for j in range(19):
    t=-.12+(pi+.24)*j/18
    q=cos(t);v=sin(t)
    bend=sin(j*5)
    ribbon('Mantle',[(q*1,2+v*1,1000,1.5),(q*34,5+v*40,987,9),(q*54,6+v*60,951,11),(q*57,9+v*61,905,12),(q*60,31+v*69,851,14),(q*74,58+v*71,775,16),(q*92+6*bend,70+v*65,663,21),(q*104+8*bend,105+v*51,580+20*bend,15),(q*76+17*bend,128+v*31,480+60*q*q+33*bend,.1)],t+pi/2,j)
for q in (-1,1):
    ribbon('Outer',[(q*10,-1,997,.1),(q*46,-2,969,4),(q*60,-5,925,6),(q*62,1,880,6),(q*72,38,840,3),(q*86,53,775,.1)],q*1.35,7)
for o in s.objects:
    if o.type=='MESH' and o.users_collection[0]!=collection and o!=face and not o.name.startswith(('Eye','Brow')):
        for slot in o.material_slots:
            if slot.material.name in ('snow','ice','skin'):
                slot.material=shade(o.name+' Toon',tuple(slot.material.diffuse_color[:3]),.54)
# Flat cloth strips over provisional jacket
for o in list(s.objects):
    if o.name.startswith('Collar'):b.data.objects.remove(o,do_unlink=True)
cloth=shade('Frost silk',(.40,.60,.87),.52)
piping=shade('Silver piping',(.84,.90,1),.28)
for q in [-1,1]:
    path=[(q*16,-9,848),(q*22,-19,835),(q*21,-32,825),(q*9,-42,813),
          (-q*10,-54,797),(-q*26,-72,778),(-q*35,-81,753),(-q*40,-68,727),(-q*44,-48,704)]
    if q<0:path=path[:4]+[(-q*3,-44,804)]
    for left,right,material in [(-10,10,cloth),(-10,-8,piping),(8,10,piping),(-10.4,-10,edge),(10,10.4,edge)]:
        V=[];F=[]
        for j in range(61):
            t=j/60
            p=spline(path,t)
            v=spline(path,min(1,t+.005))-spline(path,max(0,t-.005))
            a=Vector((-v.z,0,v.x)).normalized()
            for offset in (left,right):
                pos=p+a*offset
                pos.y-= (7 if q>0 else 0)+(0 if material==cloth else .6)
                V.append(pos)
            if j:F.append((2*j-2,2*j,2*j+1,2*j-1))
        piece('Lapel',V,F,material,bone='chest')
face.data.update()
normals=[]
for vert in face.data.vertices:
    x,y,z=vert.co/U
    factor=.74*gauss(x,28)*gauss(z-901,30) if y<-30 else 0
    normals.append(vert.normal.lerp(Vector((x/60,-1,(z-912)/80)).normalized(),factor).normalized())
face.data.normals_split_custom_set_from_vertices(normals)
render('12/front')
render('12/right','ThreeQuarter')
render('12/profile','Profile')
def camera(name,loc,focus,scale):
    o=O['Front'].copy();o.data=o.data.copy();o.name=name
    o.location=loc;o.rotation_euler=(Vector(focus)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.ortho_scale=scale
    s.collection.objects.link(o)
camera('BackSilk',(0,5,1.22),(0,0,1.22),1.22)
camera('Crown',(1,-2,6),(0,0,1.60),.48)
render('13/back','BackSilk')
render('13/crown','Crown')

render('15/left','Left45')
blink.value=1
render('11/closed')
blink.value=0
s.camera=O['Front']
s.render.filepath='//preview/'
if final:
    b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
