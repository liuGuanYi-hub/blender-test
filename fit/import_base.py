from pathlib import Path
import bpy as b,json,struct
D=Path(__file__).resolve().parent
P=D.parent/'cache'/'fit'/'Victoria_Rubin.vrm'
with P.open('rb') as f:
    magic,v,total,n,chunk=struct.unpack('<4sIIII',f.read(20))
    assert magic==b'glTF' and total==P.stat().st_size
    doc=json.loads(f.read(n))['extensions']['VRM']
    assert doc['meta']['licenseName']=='CC0'
b.ops.wm.read_factory_settings(use_empty=True)
import addon_utils
addon_utils.enable('bl_ext.user_default.vrm',default_set=True)
assert b.ops.import_scene.vrm(filepath=str(P))=={'FINISHED'}
s=b.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
meshes=[o for o in s.objects if o.type=='MESH']
print('MODEL',len(meshes),len(rig.data.bones),sum(len(o.data.polygons) for o in meshes))
print('SHAPES',[(o.name,list(o.data.shape_keys.key_blocks.keys())[:42]) for o in meshes if o.data.shape_keys][:3])
print('BONES',[(v['bone'],doc['meta']['title']) for v in doc['humanoid']['humanBones']][:5])
print('NAMES',list(rig.data.bones.keys())[:55])
print('POS',rig.matrix_world)
for o in meshes[:8]:print(o.name,tuple(o.dimensions))
from mathutils import Matrix,Vector
from math import radians,cos,sin
D.mkdir(exist_ok=True)
s.render.engine='BLENDER_EEVEE_NEXT'
s.eevee.taa_render_samples=8
s.view_settings.view_transform='Standard'
s.world=b.data.worlds.new('Studio')
s.world.color=(.29,.36,.49)
def look(o,p):
    o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for xyz,power in [((-2,-3,4),270),((2,-2,2),110),((1,2,3),180)]:
    b.ops.object.light_add(type='AREA',location=xyz)
    a=b.context.object;a.data.energy=power;a.data.size=2.5;look(a,(0,0,1.35))
b.ops.object.camera_add(location=(0,-5,1.47))
cam=s.camera=b.context.object;cam.data.type='ORTHO'
def camera(angle=0,scale=.77,z=1.47):
    t=radians(angle)
    cam.location=(5*sin(t),-5*cos(t),z)
    look(cam,(0,0,z))
    cam.data.ortho_scale=scale
bones=rig.pose.bones
keys=b.data.objects['Face'].data.shape_keys.key_blocks
print('INFO',len(keys)-1,[(o.name,len(o.data.uv_layers)) for o in meshes])
for name in ['UpperArm','LowerArm','Hand','Index1','Middle1','Little1','Thumb1']:
    p=bones['J_Bip_L_'+name]
    print(name,tuple(round(x,3) for x in (rig.matrix_world@p.head)),tuple(round(x,3) for x in (rig.matrix_world@p.tail)))
def pose(n,axis,deg,f):
    p=bones['J_Bip_'+n]
    base=(rig.matrix_world@p.bone.matrix_local).to_3x3().normalized()
    p.rotation_mode='QUATERNION'
    p.rotation_quaternion=(base.inverted()@Matrix.Rotation(radians(deg),3,axis)@base).to_quaternion()
    p.keyframe_insert('rotation_quaternion',frame=f)
def morph(name,v,f):
    k=next(k for k in keys if k.name.endswith('Fcl_'+name))
    k.value=v;k.keyframe_insert('value',frame=f)

for hand,q in [('L',1),('R',-1)]:
    pose(hand+'_UpperArm','Y',q*67,1)
s.frame_set(1)
s.render.resolution_x=540;s.render.resolution_y=810;s.render.resolution_percentage=100
b.ops.file.pack_all()
camera(0,2,.89)
b.ops.wm.save_as_mainfile(filepath=str(D.parent/'cache/fit/base.blend'),compress=True)
for name,ang,size,z in [('original',0,2,.89),('head',0,.62,1.58),('profile',90,2,.89)]:
    camera(ang,size,z);s.render.filepath=str(D/(name+'.png'));b.ops.render.render(write_still=True)
