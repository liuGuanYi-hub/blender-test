"""Render from the reopened portrait; keep original rig action in the file."""
import bpy as b
from pathlib import Path
from math import radians,cos,pi
D=Path(__file__).resolve().parent
s=b.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
rig.animation_data.action=None
p=rig.pose.bones['head']
p.rotation_mode='XYZ'
s.frame_start=1
s.frame_end=73
s.render.fps=24
s.camera=s.objects['Front']
s.eevee.taa_render_samples=6
s.render.resolution_percentage=80
for i in range(73):
    p.rotation_euler=(0,radians(45*cos(i*pi/36)),0)
    p.keyframe_insert('rotation_euler',frame=i+1)
for i,t in [(1,0),(15,0),(18,1),(21,0),(73,0)]:
    k=s.objects['Face.Continuous'].data.shape_keys.key_blocks['Blink']
    k.value=t
    k.keyframe_insert('value',frame=i)
s.render.filepath=str(D/'cache'/'turn'/'frame_')
b.ops.render.render(animation=True)
