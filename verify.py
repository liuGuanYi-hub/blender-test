import bpy as b
from pathlib import Path
s=b.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
assert len(rig.data.bones)==50
assert len([i for i in b.data.images if i.packed_file])>=3
positions=[]
for frame in [1,24,45,62,90]:
 s.frame_set(frame)
 positions.append(rig.pose.bones['hand.L'].head.copy())
 if frame==45:
  assert rig.pose.bones['index2.L'].rotation_euler.x<-.5
  assert positions[-1].y<0
  assert positions[-1].z>positions[0].z+.2
assert (positions[-1]-positions[0]).length<.0001
assert all(o.find_armature()==rig and len(o.vertex_groups)>0 for o in s.objects if o.type=='MESH')
print('PASS',len(rig.data.bones),'bones,',sum(o.type=='MESH' for o in s.objects),'meshes, lift, curl, return, packed refs')
