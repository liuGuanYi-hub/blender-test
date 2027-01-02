from pathlib import Path
import bpy as b,bmesh,math
from mathutils import Vector
D=Path(__file__).resolve().parent
s=b.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
O=b.data.objects
body=O['Body'];face=O['Face']
def g(v,w):return math.exp(-(v/w)**2)
def recolor(m,kind):
    nodes=m.node_tree.nodes;link=m.node_tree.links.new
    tex=nodes['Mtoon1BaseColorTexture.Image']
    out=list(tex.outputs[0].links)
    ramp=nodes.new('ShaderNodeValToRGB')
    ramp.location=(-900,400);link(tex.outputs[0],ramp.inputs[0])
    r=ramp.color_ramp
    pairs={'robe':[(0,(.024,.06,.18)),(.37,(.08,.19,.44)),(.72,(.33,.54,.82)),(.93,(.85,.93,1))],
    'eye':[(0,(.004,.012,.06)),(.09,(.03,.16,.46)),(.35,(.11,.68,1)),(.8,(.7,.99,1))],
    'boot':[(0,(.025,.055,.11)),(.6,(.25,.35,.6)),(1,(.85,.93,1))]}[kind]
    for v,(pos,col) in enumerate(pairs):
        e=r.elements[v] if v<2 else r.elements.new(pos)
        e.position=pos;e.color=(*col,1)
    for a in out:link(ramp.outputs[0],a.to_socket)
recolor(face.data.materials[5],'eye')
recolor(body.data.materials[1],'robe')
recolor(body.data.materials[2],'boot')
# Transfer the same cage displacement to every expression.
for k in face.data.shape_keys.key_blocks:
    for v in k.data:
        x,y,z=v.co
        u=abs(x)
        band=g(z-1.557,.042)*g(u-.037,.034)*min(1,max(0,y/.05))
        v.co.z=z-.054*(z-1.558)*min(1,max(0,(z-1.49)/.05))+band*((1.558-z)*.4+(u-.034)*.25)-.004*g(z-1.502,.008)*g(u-.024,.009)
        v.co.x=x*(1-(.071+.07*g(z-1.49,.028))*min(1,max(0,(z-1.476)/.037)))
        v.co.y=y*(1-.05*min(1,max(0,(z-1.51)/.04)))
# room for the fitted upper garment, taper into original shoulder/limb axes
for v in body.data.vertices:
    x,y,z=v.co
    side=g(x,.203)
    v.co.x=x*(1+side*(.135*g(z-1.215,.115)-.04*g(z-1.045,.065)+.18*g(z-.895,.12))+.16*g(z-.73,.13)*g(x,.17))
    v.co.y=y*(1+side*(.19*g(z-1.22,.104)+.13*g(z-.885,.105))+.13*g(z-.72,.13)*g(x,.19))
# split material islands with original deform weights, keep skin covered
for slot,name in [(3,None),(2,'Shoes'),(1,'Dress')]:
    ob=body.copy() if name else None
    if ob:
        ob.data=body.data.copy();s.collection.objects.link(ob);ob.name=name
    for o in ([ob,body] if ob else [body]):
        bm=bmesh.new();bm.from_mesh(o.data)
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if (f.material_index==slot)==(o==body)],context='FACES')
        bm.to_mesh(o.data);bm.free();o.data.update()
O.remove(O['Hair001'],do_unlink=True)
with b.data.libraries.load(str(D.parent/'Bai_v006.blend')) as (src,target):
    target.collections=[c for c in src.collections if c.startswith('08')]
hair=target.collections[0]
s.collection.children.link(hair)
for o in list(hair.objects):
    if o.name.startswith(('Lapel','Lower lash','Line')):O.remove(o,do_unlink=True);continue
    o.parent=rig
    for mod in o.modifiers:
        if mod.type=='ARMATURE':mod.object=rig
    for group in o.vertex_groups:group.name={'head':'J_Bip_C_Head','chest':'J_Bip_C_UpperChest'}[group.name]
    for v in o.data.vertices:
        x,y,z=v.co
        v.co=Vector((x*1.075,y*1.14+.004,1.558+(z-1.5925)*1.045))
for k in face.data.shape_keys.key_blocks:
    if k.name.endswith('BRW_Angry'):k.value=.38
    if k.name.endswith('EYE_Angry'):k.value=.24
    if k.name.endswith('MTH_Down'):k.value=.86
cam=s.camera
def shot(n,size,z,a=0):
    cam.location=(5*math.sin(a),-5*math.cos(a),z)
    cam.rotation_euler=(math.pi/2,0,a)
    cam.data.ortho_scale=size
    s.render.filepath=str(D/(n+'.png'));b.ops.render.render(write_still=True)
shot('face',.62,1.58)
shot('angled',.65,1.565,.68)
shot('body',2,.89)
s.render.filepath='//preview/'
b.ops.wm.save_as_mainfile(filepath=str(D.parent/'cache/fit/adapt.blend'),compress=True)
