"""Run on v001 to create v002, or on v002 to check and render the camera set."""
import math
from pathlib import Path
import bpy

from bpy_extras.object_utils import world_to_camera_view

root = Path(__file__).resolve().parent
source = Path(bpy.data.filepath)
scene = bpy.context.scene
scene.frame_set(1)
shots = {
    "Full": (0, .875, 1.98),
    "Front": (0, 1.55, .51),
    "ThreeQuarter": (45, 1.55, .51),
    "Profile": (90, 1.55, .51),
}

if source.name == "Bai_v001.blend":
    target = root / "Bai_v002.blend"
    if target.exists():
        raise FileExistsError(target)
    group = bpy.data.collections.new("06 Review cameras")
    scene.collection.children.link(group)
    for name, (angle, height, scale) in shots.items():
        if name == "Full":
            cam = scene.camera
            for collection in list(cam.users_collection):
                collection.objects.unlink(cam)
        else:
            cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        group.objects.link(cam)
        cam.name = cam.data.name = name
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = scale
        radians = math.radians(angle)
        cam.location = (6 * math.sin(radians), -6 * math.cos(radians), height)
        cam.rotation_euler = (math.pi/2, 0, radians)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)
elif source.name == "Bai_v002.blend":
    out = root / "review" / "01"
    out.mkdir(parents=True, exist_ok=True)
    assert {o.name for o in scene.objects if o.type == 'CAMERA'} == set(shots)
    assert scene.camera.name == "Full"
    for name, (angle, height, scale) in shots.items():
        cam = scene.objects[name]
        assert cam.data.type == 'ORTHO'
        assert abs(cam.data.ortho_scale - scale) < 1e-5
        assert abs(cam.rotation_euler.z - math.radians(angle)) < 1e-5
        assert abs(cam.location.z - height) < 1e-5
        scene.camera = cam
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()
        coords = []
        for ob in scene.objects:
            if ob.type != 'MESH':
                continue
            obj = ob.evaluated_get(deps)
            for vertex in obj.data.vertices:
                p = obj.matrix_world @ vertex.co
                if name == 'Full' or p.z > 1.49:
                    coords.append(world_to_camera_view(scene, cam, p))
        margin = min(min(v.x, v.y, 1-v.x, 1-v.y) for v in coords)
        print(name, len(coords), 'points, min margin %.3f' % margin)
        assert margin > .01
        scene.render.filepath = str(out / (name + '.png'))
        bpy.ops.render.render(write_still=True)
else:
    raise ValueError(source)
