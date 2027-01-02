from pathlib import Path
import bpy as b,addon_utils,struct,json
addon_utils.enable('bl_ext.user_default.vrm',default_set=True)
s=b.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
s.frame_set(1)
mapping=[(h.bone,h.node.bone_name) for h in rig.data.vrm_addon_extension.vrm0.humanoid.human_bones if h.node.bone_name]
print('CHECK',len(mapping),len(set(x for x,y in mapping)),len(set(y for x,y in mapping)),[y for x,y in mapping if y not in rig.pose.bones])
print('IMAGES',len([a for a in b.data.images if a.packed_file]))
out=Path(__file__).resolve().parent.parent/'cache'/'routeA'/'roundtrip.vrm'
print('EXPORT',b.ops.export_scene.vrm(filepath=str(out)))
with out.open('rb') as f:
 f.seek(12);n=struct.unpack('<I',f.read(4))[0];f.read(4);d=json.loads(f.read(n))
 v=d['extensions']['VRM']
 print('ROUNDTRIP',v['meta']['licenseName'],len(v['humanoid']['humanBones']),len(v['blendShapeMaster']['blendShapeGroups']))
