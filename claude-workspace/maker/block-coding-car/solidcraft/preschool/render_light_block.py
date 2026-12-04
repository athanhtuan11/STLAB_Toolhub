"""Anh duyet khoi den (Blender workbench): 3 goc -> design/preschool/light-block-v0.png
Chay: blender -b --python render_light_block.py"""
import bpy, os, math, mathutils
HERE = os.path.dirname(os.path.abspath(__file__)); ASM = os.path.join(HERE, 'asm-light')
OUTD = os.path.join(HERE, '..', '..', 'design', 'preschool')
PARTS = {'body': ('#8E44AD', (0, 0, 0)), 'cap': ('#EEEEEE', (0, 0, 16)), 'x-jack-rj45': ('#3A3A3A', (0, -40, 8)), 'x-board-rj45': ('#2E8B57', (0, -40, 8)),
         'x-led-kb003': ('#FFD000', (0, 0, 9)),
         'x-screw-m2-5x6-a': ('#9A9A9A', (0, 0, -24)), 'x-screw-m2-5x6-b': ('#9A9A9A', (0, 0, -24))}
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = True; sh.show_object_outline = True
sh.object_outline_color = (0.09, 0.14, 0.11)
sc.render.resolution_x, sc.render.resolution_y = 900, 900; sc.render.film_transparent = False
w = bpy.data.worlds.new('w'); sc.world = w; w.color = (1, 1, 1)
sh.background_type = 'VIEWPORT'; sh.background_color = (1, 1, 1)
def hexc(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)) + (1,)
O = {}
for n, (c, off) in PARTS.items():
    bpy.ops.wm.stl_import(filepath=os.path.join(ASM, n + '.stl'))
    o = bpy.context.selected_objects[0]; o.name = n; o.color = hexc(c); O[n] = (o, off)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'
def shot(fname, explode, d, ortho, target=(0, 0, 13), hide=()):
    for n, (o, off) in O.items():
        o.location = off if explode else (0, 0, 0); o.hide_render = n in hide
    t = mathutils.Vector(target); cam.location = t + mathutils.Vector(d)
    cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = ortho
    sc.render.filepath = os.path.join(OUTD, fname); bpy.ops.render.render(write_still=True)
shot('_lb-explode.png', True, (60, -90, 60), 130, target=(0, -14, 6))
shot('_lb-assembled.png', False, (70, -80, 55), 68)
shot('_lb-bottom.png', False, (45, -55, -70), 68, target=(0, 0, 8), hide=[n for n in O if n != 'body'])
shot('_lb-inside.png', False, (40, -50, 90), 68, hide=['cap'])
