"""Reopen the saved project, check geometry and facial drivers."""
import bpy as b
import bmesh
s=b.context.scene
assert s.render.engine=='BLENDER_EEVEE_NEXT'
assert len([o for o in s.objects if o.type=='LIGHT'])==3
o=s.objects['Face.Continuous']
bm=bmesh.new()
bm.from_mesh(o.data)
assert not any(len(e.link_faces)>2 for e in bm.edges)
boundary={e for e in bm.edges if e.is_boundary}
sizes=[]
while boundary:
    stack=[boundary.pop()]
    seen=set()
    while stack:
        e=stack.pop()
        seen.add(e)
        for v in e.verts:
            for u in v.link_edges:
                if u in boundary:
                    boundary.remove(u)
                    stack.append(u)
    sizes.append(len(seen))
print('Eye boundaries:',sizes)
assert sizes==[2*(11+7)]*2
assert all(not v.is_wire for v in bm.verts)
assert len(o.vertex_groups)==2
assert sum(len(p.vertices)==4 for p in o.data.polygons)>4000
keys=o.data.shape_keys.key_blocks
for v in (0,.5,1,0):
    keys['Blink'].value=v
    keys['Open'].value=v
    b.context.view_layer.update()
    for lash in [a for a in s.objects if a.name.startswith('Eyeliner')]:
        assert abs(lash.data.shape_keys.key_blocks['Blink'].value-v)<1e-5
print('PASS: EEVEE, three lights, head',len(bm.verts),'verts, jaw & eyelid controls, lash links')
bm.free()
