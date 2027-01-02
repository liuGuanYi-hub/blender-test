import bpy as b, addon_utils
addon_utils.enable('bl_ext.user_default.vrm',default_set=True)
from pathlib import Path
from mathutils import Matrix,Vector
from math import radians,pi,cos,sin
import time
D=Path(__file__).resolve().parent
s=b.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
bones=rig.pose.bones
print('MAPPING',[(str(h.bone),h.node.bone_name) for h in rig.data.vrm_addon_extension.vrm0.humanoid.human_bones if h.bone in ('hips','head','leftHand','upperChest')])
s.frame_end=180
rig.animation_data_clear()
keys=b.data.objects['Face'].data.shape_keys
keys.animation_data_clear()
def key(n,angle,f,axis='Y',twist=0):
 p=bones['J_Bip_'+n]
 base=(rig.matrix_world@p.bone.matrix_local).to_3x3().normalized()
 p.rotation_mode='QUATERNION'
 mat=Matrix.Rotation(radians(angle),3,axis)@Matrix.Rotation(radians(twist),3,'X')
 p.rotation_quaternion=(base.inverted()@mat@base).to_quaternion()
 p.keyframe_insert('rotation_quaternion',frame=f)
def morph(n,f,v):
 p=next(k for k in keys.key_blocks if k.name.endswith('Fcl_'+n))
 p.value=v;p.keyframe_insert('value',frame=f)
for f in range(1,182,2):
 t=(f-1)/180
 lift=min(1,(1-cos(min(1,min(t,1-t)*5)*pi))/2)
 wave=sin(t*8*pi)
 key('C_Head',9*sin(t*2*pi),f,'Z')
 key('R_UpperArm',-73,f)
 key('L_UpperArm',72-6*lift,f)
 key('L_LowerArm',-6-124*lift,f,'Y',-43*lift)
 key('L_Hand',(-17+17*wave)*lift,f,'Z',-41*lift)
 for digit,spread in zip(('Index','Middle','Ring','Little'),(-10,0,10,21)):
  key('L_'+digit+'1',spread*lift,f,'Z')
  key('L_'+digit+'2',7*(wave+1)*lift,f)
 for name,value in [('EYE_Close',max(0,1-abs(f-47)/6)),('MTH_A',.48*max(0,1-abs(f-73)/15)),('ALL_Joy',.83*max(0,1-abs(f-117)/31))]:
  morph(name,f,value)
s.camera.location=(.116,-5,1.35)
s.camera.data.ortho_scale=1.21
s.frame_set(55)
s.render.resolution_x=540;s.render.resolution_y=960
s.render.filepath=str(D/'hand.png')
b.ops.render.render(write_still=True)
s.frame_set(1)
s.render.resolution_x=1080;s.render.resolution_y=1920
s.render.image_settings.file_format='FFMPEG'
s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.ffmpeg.audio_codec='NONE'
s.render.ffmpeg.constant_rate_factor='HIGH'
s.render.filepath='//Vita.mp4'
b.ops.wm.save_as_mainfile(filepath=str(D/'Vita.blend'),compress=True)
