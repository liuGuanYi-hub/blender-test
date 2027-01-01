"""Blender 4.5: run on Bai_v002.blend. Outputs are isolated from the input."""
import bpy as b, math, sys
from math import sin,cos,pi,exp,sqrt
from pathlib import Path
from mathutils import Vector
D=Path(__file__).parent
if Path(b.data.filepath).name != 'Bai_v002.blend':
    raise ValueError('Open Bai_v002.blend first')
for version in (3,4,5):
    if (D/f'Bai_v00{version}.blend').exists():
        raise FileExistsError('Use a clean output directory')
s=b.context.scene
s.frame_set(1)
O=b.data.objects
rig=next(o for o in s.objects if o.type=='ARMATURE')
U=.00175
s.render.engine='BLENDER_EEVEE_NEXT'
s.eevee.taa_render_samples=12
s.view_settings.view_transform='AgX'
s.view_settings.exposure=.25
s.world.color=(.17,.20,.26)
s.render.resolution_percentage=80
s.render.image_settings.file_format='PNG'
def mat(name,rgb,rough=.64):
    a=b.data.materials.new(name)
    a.diffuse_color=(*rgb,1)
    a.roughness=rough
    return a
grey=mat('Clay',(.55,.57,.62))
layer=s.view_layers[0]
def light(n,xyz,power,size,color):
    a=b.data.lights.new(n,'AREA')
    a.energy=power
    a.shape='DISK'
    a.size=size
    a.color=color
    obj=O.new(n,a);s.collection.objects.link(obj)
    obj.location=xyz
    obj.rotation_euler=(Vector((0,0,1.38))-obj.location).to_track_quat('-Z','Y').to_euler()
light('Key',(-1.6,-2.2,3.1),125,1.6,(1,.91,.84))
light('Fill',(1.6,-1.5,1.9),68,2,(.73,.84,1))
light('Rim',(.7,1.45,2.45),150,1.2,(.8,.88,1))
def camera(name,like,angle):
    o=O[like].copy()
    o.data=o.data.copy()
    o.name=name
    o.location.x=6*sin(angle);o.location.y=-6*cos(angle)
    o.rotation_euler.z=angle
    s.collection.objects.link(o)
camera('SideFull','Full',pi/2)
camera('Left45','Front',-pi/4)
def render(path,cam='Front',clay=True):
    s.camera=O[cam]
    original=[(slot,slot.material) for o in s.objects if o.type=='MESH' for slot in o.material_slots] if clay else []
    for slot,_ in original:slot.material=grey
    s.render.filepath=str(D/'review'/path)+'.png'
    b.ops.render.render(write_still=True)
    for slot,a in original:slot.material=a
def save(ver):
    layer.material_override=None
    s.camera=O['Full']
    s.render.filepath='//preview/'
    b.ops.wm.save_as_mainfile(filepath=str(D/f'Bai_v00{ver}.blend'),compress=True)
if 'late' not in sys.argv:
    render('04/light','ThreeQuarter')
    render('04/front')
    save(3)

def lerp(x,points):
    for (a,u),(z,v) in zip(points,points[1:]):
        if x<=z:return u+(v-u)*(x-a)/(z-a)
    return points[-1][1]
def fit(p):
    x,y,z=p/U
    h=lerp(z,[(0,0),(2,2),(79,117),(325,346),(531,536),(637,653),(695,715),(795,805),(830,830),(1000,1000)])
    w=lerp(z,[(0,1),(350,1),(540,1.10),(640,1.04),(695,1.04),(750,1.03),(800,.98),(850,1)])
    return Vector((x*w,y,h))*U
for o in s.objects:
    if o.type=='MESH':
        for v in o.data.vertices:v.co=fit(v.co)
b.context.view_layer.objects.active=rig
rig.select_set(True)
b.ops.object.mode_set(mode='EDIT')
for e in rig.data.edit_bones:
    e.head,e.tail=fit(e.head),fit(e.tail)
b.ops.object.mode_set(mode='OBJECT')
s.frame_set(1)
if 'late' not in sys.argv:
    render('05/front','Full',False)
    render('05/side','SideFull',False)
    save(4)


# Face chart: closed head and neck with three inset quad-ring patches.
for o in list(s.objects):
    if o.type=='MESH' and (o.users_collection[0].name.startswith('02') or o.name.startswith('Neck')):
        O.remove(o,do_unlink=True)
face= b.data.collections.new('07 Facial topology')
s.collection.children.link(face)
skin=b.data.materials['skin']
dark=mat('Lash',(.028,.019,.056))
pink=mat('Vermilion',(.53,.14,.15))
inner=mat('Oral',(.065,.008,.023))
rose=mat('Ear fold',(.72,.38,.32))
def g(t,h):return exp(-(t/h)**2)
# z, half width, front depth, rear depth
profile=[(798,27,22,26),(822,21,19,22),(846,19,18,22),(852,19,19,23),
(855,18,29,25),(857,17,41,27),(860,20,47,29),(866,25,50,33),(875,33,52,39),
(888,42,53,46),(900,48,54,51),(915,50,54,55),(925,50,55,56),(946,50,54,55),
(961,47,48,53),(976,37,36,42),(987,19,17,21),(990,6,6,6),(991,1,1,1)]
def dims(z):
    def sample(i):
        return sum(lerp(z+offset,[(p[0],p[i]) for p in profile])*weight for offset,weight in ((-3,.12),(-1,.20),(0,.36),(1,.20),(3,.12)))
    return [sample(i) for i in (1,2,3)]
def sculpt(x,z):
    nose=(6.4*g(z-894,4.5)+3*g(z-902,10))*g(x,4.8)
    cheek=2*g(abs(x)-23,13)*g(z-894,9)
    lips=1.7*g(x,10)*g(z-881,4)
    orbit=2*g(abs(x)-20,15)*g(z-910,9)
    return nose+cheek+lips-orbit
def surf(x,z):
    w,d,r=dims(z)
    return -d*sqrt(max(0,1-(x/w)**2))-sculpt(x,z)
def eye_y(x,z):
    return -29-21*sqrt(max(.01,1-((abs(x)-20)/18)**2-((z-910)/21)**2))+.49*(abs(x)-20)
V=[];F=[];M=[];B=[];J=[]
def add(v,blink=None,jaw=None):
    V.append(Vector(v));B.append(Vector(blink if blink is not None else v));J.append(Vector(jaw if jaw is not None else v))
    return len(V)-1
def poly(ids,m=0):
    F.append(ids);M.append(m)
def bridge(a,b,k=0):
    for i in range(len(a)):
        poly([a[i-1],a[i],b[i],b[i-1]],k)
def make(name,materials,bone='head',sub=1,neck=False):
    data=b.data.meshes.new(name)
    data.from_pydata([v*U for v in V],[],F);data.update()
    o=O.new(name,data);face.objects.link(o)
    for material in materials:data.materials.append(material)
    for p,k in zip(data.polygons,M):p.use_smooth=True;p.material_index=k
    o.parent=rig
    h=o.vertex_groups.new(name=bone)
    if neck:n=o.vertex_groups.new(name='neck')
    for i,v in enumerate(V):
        a=min(1,max(0,(v.z-819)/35)) if neck else 1
        h.add([i],a,'REPLACE')
        if a<1:n.add([i],1-a,'REPLACE')
    if V!=B or V!=J:
        o.shape_key_add(name='Basis')
        for label,L in [('Blink',B),('Open',J)]:
            if L!=V:
                key=o.shape_key_add(name=label)
                for k,v in zip(key.data,L):k.co=v*U
    o.modifiers.new('Rig','ARMATURE').object=rig
    if sub:
        mod=o.modifiers.new('Smooth','SUBSURF');mod.levels=sub;mod.render_levels=sub
    V.clear();B.clear();J.clear();F.clear();M.clear()
    return o
levels=[798,812,825,839,847,851,854,856,858,861,865,869,872,875,878,881,884,887,890,892,894,896,898,900,904,908,912,916,920,922,925,929,934,940,947,954,960,966,972,977,981,985,988,990,991]
patches=[(-12,-1,898,922,-1),(1,12,898,922,1),(-6,6,875,887,0)]
P={}
for z in levels:
    w,d,r=dims(z)
    for i in range(-48,48):
        if any(l<i<h and a<z<c for l,h,a,c,q in patches):continue
        t=i*pi/48;x=w*sin(t)
        y=surf(x,z) if abs(i)<24 else -r*cos(t)
        # Lift the jaw corners toward the ear roots.
        lift=15*(1-cos(t))*.5*g(z-859,18)
        P[i,z]=add((x,y,z+lift))
for z,Z in zip(levels,levels[1:]):
    for i in range(-48,48):
        j=i+1 if i<47 else -48
        if any(l<=i<h and a<=z<c for l,h,a,c,q in patches):continue
        poly([P[i,z],P[j,z],P[j,Z],P[i,Z]])
poly([P[i,798] for i in reversed(range(-48,48))])
poly([P[i,991] for i in range(-48,48)])
for l,h,a,c,q in patches:
    A=levels.index(a);C=levels.index(c)
    ring=[P[i,a] for i in range(l,h)]+[P[h,z] for z in levels[A:C]]+[P[i,c] for i in range(h,l,-1)]+[P[l,z] for z in levels[C:A:-1]]
    outer=[V[v] for v in ring]
    count=len(ring)
    for n in range(6):
        new=[]
        for i,p in enumerate(outer):
            t=2*pi*(i-(h-l)-(C-A)/2)/count
            f=cos(t);u=sin(t);top=u>1e-5
            def shape(close,openjaw):
                if q:
                    x=q*20+13*f
                    z=908.7+2*q*f+abs(u)*((6.1 if top else -3.8)*(1-close)-close*2)
                    y=eye_y(x,z)-.87
                    if n<4:
                        amt=[.79,.52,.28,.12][n]
                        x=x*(1-amt)+p.x*amt;z=z*(1-amt)+p.z*amt
                        y=min(surf(x,z),eye_y(x,z)-.6) if abs(x-q*20)<20 else surf(x,z)
                    if n==5:y+=.32
                else:
                    x=8.7*f
                    z=881+-1.15*f*f+u*(.15+openjaw*4.4)
                    y=surf(x,z)-.22
                    if n<4:
                        v=Vector((x,y,z)).lerp(p,[.76,.49,.16,.075][n])
                        return (v.x,surf(v.x,v.z)-[0,.15,.5,.52][n],v.z)
                    if n==5:y+=4
                return x,y,z
            new.append(add(shape(0,0),shape(1,0),shape(0,1)))
        bridge(ring,new,0 if q or n<3 else (1 if n<5 else 2))
        ring=new
    if not q:poly(ring,2)
skull=make('Face.Continuous',[skin,pink,inner],sub=2,neck=True)


# Eye ellipsoids with spherical iris caps. Each cap follows gaze.
from mathutils import Matrix
pupil=mat('Deep blue',(.012,.045,.13))
blue=mat('Glacier',(.08,.45,.78))
glint=mat('Glint',(1,1,1))
eyes=[]
for q in (-1,1):
    def eyevec(t,r,pitch=0):
        return Vector((sin(r)*cos(t),-cos(r),sin(r)*sin(t)))
    def globe(v,offset):
        x,y,z=v*(1+offset)
        return (q*20+18*x,-29+21*y+q*8.82*x,910+21*z)
    for off,lim,k in [(0,pi,0),(.004,.33,1),(.008,.28,2),(.013,.147,3),(.019,.045,4)]:
        prev=None
        for r in range(17 if not k else 6):
            radius=.0005+(lim-.001)*r/(16 if not k else 5)
            row=[]
            for i in range(40):
                vec=eyevec(i*pi/20,radius)
                if k==4:vec=Matrix.Rotation(-.11,3,'X')@Matrix.Rotation(-.09,3,'Z')@vec
                row.append(add(globe(vec,off)))
            if prev is not None:bridge(row,prev,k)
            else:poly(row,k)
            prev=row
        if not k:poly(prev[::-1],k)
    eye=make('Eye'+str(q),[b.data.materials['white'],pupil,blue,dark,glint],sub=1)
    key=eye.shape_key_add(name='Basis')
    down=eye.shape_key_add(name='Down')
    for dest,v in zip(down.data,eye.data.vertices):
        x,y,z=v.co/U
        dx=x-q*20
        vec=Vector((dx/18,(y+29-q*.49*dx)/21,(z-910)/21))
        dest.co=Vector(globe(Matrix.Rotation(.14,3,'X')@vec,0))*U
    eyes.append(down)
    # Retract the corneal highlight under closing lids.
    retreat=eye.shape_key_add(name='LidClearance')
    for vertex in retreat.data:vertex.co.y+=1.7*U
    drv=retreat.driver_add('value').driver
    var=drv.variables.new();var.name='blink'
    target=var.targets[0];target.id_type='KEY';target.id=skull.data.shape_keys
    target.data_path='key_blocks["Blink"].value'
    drv.expression='blink*blink'
    for brow in (False,True):
        prev=None
        for i in range(33):
            t=i*pi/32;f=-cos(t);u=sin(t)
            x=q*(20+13*f)
            def lash(close,d):
                if brow:
                    z=925+3*f+1.2*u+d*.85*u
                    return x,surf(x,z)-.55,z
                z=908.7+2*f+u*(6.1-8.1*close)
                y=eye_y(x,z)-1.32
                return x,y,z+d*(.25+2.55*u)
            row=[add(lash(0,j),lash(1,j)) for j in (0,1)]
            if prev:poly([*prev,*row[::-1]])
            prev=row
        o=make('Brow' if brow else 'Eyeliner',[dark],sub=1)
        if not brow:
            fc=o.data.shape_keys.key_blocks['Blink'].driver_add('value').driver
            var=fc.variables.new();var.name='blink'
            target=var.targets[0];target.id_type='KEY';target.id=skull.data.shape_keys
            target.data_path='key_blocks["Blink"].value'
            fc.expression='blink'
    # Nested cartilage ridges embedded in the side of the head.
    for i,(depth,w,h) in enumerate([(39,8,12),(49,8,14),(54,8,13),(54,6,11),(51,5,9),(53,3,5),(50,.5,1)]):
        row=[add((q*(depth+sin(t*pi/16)*2),-1+w*cos(t*pi/16),902+h*sin(t*pi/16))) for t in range(32)]
        if i:bridge(prev,row,1 if i in (4,5) else 0)
        prev=row
    poly(row)
    make('Ear'+str(q),[skin,rose],sub=2)
keys=skull.data.shape_keys.key_blocks
def expression(blink=0,mouth=0,down=0):
    keys['Blink'].value=blink
    keys['Open'].value=mouth
    for eye in eyes:eye.value=down
    b.context.view_layer.update()
s.frame_set(1)
s.eevee.taa_render_samples=12
save(5)
render('09/with_hair','Front',False)
for ob in s.objects:
    if ob.type=='MESH' and ob.users_collection[0].name.startswith('03'):ob.hide_render=True
render('06/front')
render('06/side','Profile')
render('08/left','Left45',False)
render('08/right','ThreeQuarter',False)
render('09/front','Front',False)
expression(1,1)
render('07/test','Front',False)
expression(1)
render('09/closed','Front',False)
expression(down=1)
render('09/down','Front',False)
expression()


# Hair is hidden for unobstructed anatomy review only.
for cam in ('Front','ThreeQuarter','Profile'):
    render('08/'+cam,cam,False)
s.eevee.taa_render_samples=5
rig.animation_data.action=None
for pitch in (-15,0,15):
    for yaw in (-35,0,35):
        p=rig.pose.bones['head']
        p.rotation_euler=(-math.radians(pitch),math.radians(yaw),0)
        b.context.view_layer.update()
        expected=p.bone.matrix_local.to_3x3() @ p.rotation_euler.to_matrix()
        actual=p.matrix.to_3x3()
        assert max((actual[i]-expected[i]).length for i in range(3))<1e-4
        print('pose',pitch,yaw,p.matrix.to_translation())
        render('10/p%+d_y%+d'%(pitch,yaw),'ThreeQuarter')
p.rotation_euler=(0,0,0)
s.frame_set(1)
s.render.engine='BLENDER_WORKBENCH'
s.display.shading.color_type='MATERIAL'
for ob in s.objects:
    if ob.type=='MESH' and ob!=skull:ob.hide_render=True
skull.modifiers['Smooth'].show_render=False
wire=skull.modifiers.new('Cage','WIREFRAME')
wire.use_replace=False;wire.thickness=.00043;wire.material_offset=3
skull.data.materials.append(dark)
render('07/cage','Front',False)
