"""Isolated topology study. Run on Bai_v002.blend."""
from pathlib import Path
import bpy as b
import math as m
from mathutils import Vector

root = Path(__file__).resolve().parent
dest = root / 'review' / '03'
dest.mkdir(parents=True, exist_ok=True)
s = b.context.scene
assert Path(b.data.filepath).name == 'Bai_v002.blend'
s.frame_set(1)
for ob in list(s.objects):
    if ob.type != 'CAMERA':
        b.data.objects.remove(ob, do_unlink=True)
s.world.color = (.34,.41,.53)
s.render.resolution_percentage = 100
# Unit coordinates share the original rig's vertical landmarks.
def pt(x,y,z):
    return Vector((x,y,z))*.00175
def gauss(x,w):
    return m.exp(-(x/w)**2)
def surface(t,z):
    u=(z-856)/139
    r=max(.00001,4*u*(1-u))
    w=53*r**(.48 if u<.5 else .41)
    x=w*m.sin(t)
    y=4-58*r**.46*m.cos(t)
    front=max(0,m.cos(t))**3
    nose=gauss(x,6)*(5*gauss(z-896,6)+4*gauss(z-905,16))
    lips=gauss(x,11)*(2.4*gauss(z-882,2.4)+1.6*gauss(z-878,2))
    socket=gauss(abs(x)-20,14)*gauss(z-910,9)*4
    y-=front*(nose+lips-socket+25*gauss(z-858,23)+2*gauss(z-893,13))
    return pt(x,y,z)
# Continuous surface with two openings. Upper/lower eyelid rows meet on blink.
N=144
cols=range(-72,72)
levels=list(range(856,900,2))+[901,903,905,909,913,917,919,921]+list(range(923,996,2))
def point(i,z,blink):
    t=i*2*m.pi/N
    a=abs(i)
    if 3<=a<=16 and 899<z<923:
        f=(a-3)/13
        arch=m.sin(m.pi*f)**.8
        base=907+5*f-2*arch
        hi=base+(1-blink)*11*arch
        lo=base-(1-blink)*3*arch
        edge=hi if z>=913 else lo
        weight=max(0,min(1,(923-z)/6 if z>=913 else (z-899)/6))
        z=z*(1-weight)+weight*edge
        v=surface(t,z)
        v.y-=.00175*weight*arch*(4.5+blink)
        return v
    return surface(t,z)
def idx(i,z):
    return levels.index(z)*N+(i+72)%N
verts=[point(i,z,0) for z in levels for i in cols]
faces=[]
for z,nextz in zip(levels,levels[1:]):
    for i in cols:
        if 905<=z<917 and (3<=i<16 or -16<=i<-3):
            continue
        faces.append((idx(i,z),idx(i+1,z),idx(i+1,nextz),idx(i,nextz)))
# Remove unused vertices and weld eye corners.
def corner(k):
    i=k%N-72
    if abs(i) in (3,16) and levels[k//N] in (909,913,917):
        return idx(i,905)
    return k
faces=[list(dict.fromkeys(map(corner,f))) for f in faces]
used=sorted({v for f in faces for v in f})
mapping={k:i for i,k in enumerate(used)}
data=b.data.meshes.new('Surface')
data.from_pydata([verts[k] for k in used],[],[[mapping[k] for k in f] for f in faces])
data.update()
obj=b.data.objects.new('Face study',data)
s.collection.objects.link(obj)
data.materials.append(b.data.materials['skin'])
for p in data.polygons:p.use_smooth=True
obj.shape_key_add(name='Basis')
key=obj.shape_key_add(name='Blink')
for k,i in mapping.items():
    key.data[i].co=point(k%N-72,levels[k//N],1)
for f,v in [(1,0),(7,.5),(13,1),(25,0)]:
    key.value=v
    key.keyframe_insert('value',frame=f)
# Shallow eye backing follows the socket at all times.
for side in (-1,1):
    grid=[]
    for z in range(900,922):
        for i in range(2,18):
            p=surface(side*i*2*m.pi/N,z)
            p.y+=.001
            grid.append(p)
    eye=b.data.meshes.new('Socket')
    eye.from_pydata(grid,[],[(j,j+1,j+17,j+16)[::side] for j in range(336) if j%16<15])
    eye.update()
    eye.materials.append(b.data.materials['white'])
    s.collection.objects.link(b.data.objects.new('Socket',eye))
    for p in eye.polygons:p.use_smooth=True
s.frame_end=25
s.camera=s.objects['Front']
s.frame_set(1)
out=dest/'FaceStudy.blend'
if out.exists(): raise FileExistsError(out)
b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
for cam,f in [('Front',1),('Front',7),('Front',13),('Profile',1),('ThreeQuarter',1)]:
    s.camera=s.objects[cam]
    s.frame_set(f)
    s.render.filepath=str(dest/f'{cam}{f}.png')
    b.ops.render.render(write_still=True)
