import bpy as b
from pathlib import Path
s=b.context.scene
s.frame_set(76)
s.render.image_settings.file_format='PNG'
s.render.engine='BLENDER_WORKBENCH'
s.display.shading.color_type='SINGLE'
s.display.shading.single_color=(.61,.61,.61)
s.display.shading.light='STUDIO'
s.display.shading.show_shadows=True
s.render.filepath=str(Path(__file__).parent/'gray76.png')
b.ops.render.render(write_still=True)
