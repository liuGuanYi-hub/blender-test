from pathlib import Path
import bpy as b
from mathutils import Vector
s=b.context.scene
r=next(o for o in s.objects if o.type=='ARMATURE')
m=b.data.objects['Body']
k=b.data.objects['Face'].data.shape_keys.key_blocks
print('KEYS',len(k)-1,'UV',len(m.data.uv_layers))
ids={g.index:g.name for g in m.vertex_groups if any(x in g.name for x in ['Thumb','Little','Middle','Ring','Index'])}
weighted={ids[g.group] for v in m.data.vertices for g in v.groups if g.group in ids and g.weight>.01}
print('WEIGHTED',len(weighted))
assert len(weighted)==30
for name in ('Body','Dress','Shoes'):
 if name in s.objects:
  o=s.objects[name]
  assert o.find_armature()==r and len(o.data.uv_layers)
  print(name,len(o.data.polygons),len([v for v in o.data.vertices if not v.groups]))
def xyz(n):return (r.matrix_world@r.pose.bones['J_Bip_'+n].head).copy()
frames=[]
for i in range(1,242):
 s.frame_set(i)
 frames.append([xyz(n) for n in ('L_Hand','R_Hand','L_Foot','R_Foot')])
print('range xyz m',[[round(max(p[j][i] for p in frames)-min(p[j][i] for p in frames),4) for i in range(3)] for j in range(4)])
assert all((p-q).length<.001 for p,q in zip(frames[0],frames[-1]))
print('PASS')
assert max(max(p[j][i] for p in frames)-min(p[j][i] for p in frames) for j in [2,3] for i in range(3))<.001
