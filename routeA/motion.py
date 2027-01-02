"""Three-bone local VMD smoke test. This is not a general MMD retargeter."""
import bpy as b
import sys,hashlib
from pathlib import Path
from mathutils import Quaternion,Matrix
from math import radians
D=Path(__file__).resolve().parent
lib=D.parent/'cache'/'routeA'
assert hashlib.sha256((lib/'vmd.py').read_bytes()).hexdigest()=='acd55402a33c7b72f78fe907b093d976dad44cfa50b4bc74e1d7d6a66925c5b4'
sys.path.insert(0,str(lib))
import vmd
s=b.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
rig.animation_data_clear()
b.data.objects['Face'].data.shape_keys.animation_data_clear()
axes={'左腕':('L_UpperArm',70,25),'右腕':('R_UpperArm',-70,-25),'頭':('C_Head',0,23)}
motion=vmd.File()
motion.header=vmd.Header()
motion.header.model_name='Route A'
motion.boneAnimation=vmd.BoneAnimation()
for name,(_,a,z) in axes.items():
    for i,angle in [(0,a),(15,z),(30,a)]:
        k=vmd.BoneFrameKey()
        k.frame_number=i;k.location=(0,0,0)
        q=Quaternion((0,1,0) if name=='頭' else (0,0,1),radians(-angle))
        k.rotation=(q.x,q.y,q.z,q.w)
        k.interp=([20]*8+[107]*8)*4
        motion.boneAnimation[name].append(k)
path=str(D/'gesture.vmd')
motion.save(filepath=path)
read=vmd.File()
read.load(filepath=path)
assert set(read.boneAnimation)==set(axes)
for name,frames in read.boneAnimation.items():
    p=rig.pose.bones['J_Bip_'+axes[name][0]]
    base=(rig.matrix_world@p.bone.matrix_local).to_3x3().normalized()
    p.rotation_mode='QUATERNION'
    for k in frames:
        x,y,z,w=k.rotation
        p.rotation_quaternion=(base.inverted()@Quaternion((w,-x,-z,-y)).to_matrix()@base).to_quaternion()
        p.keyframe_insert('rotation_quaternion',frame=1+2*k.frame_number)
positions=[]
for frame in [1,31,61]:
    s.frame_set(frame)
    positions.append((rig.matrix_world@rig.pose.bones['J_Bip_L_Hand'].head).copy())
assert positions[1].z>positions[0].z+.15 and (positions[0]-positions[-1]).length<.001
print('PASS VMD',len(read.boneAnimation),[round(v.z,3) for v in positions])
s.frame_set(31)
s.camera.location=(0,-5,1.2)
s.camera.data.ortho_scale=1.73
s.render.resolution_x=720;s.render.resolution_y=810
s.render.image_settings.file_format='PNG'
s.render.filepath=str(D/'vmd.png')
b.ops.render.render(write_still=True)
