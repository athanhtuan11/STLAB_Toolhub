"""Render anh duyet canh quat bong bay (Blender workbench, chay nen) tu asm/ + qua bong gia.
  blender -b --python render_propeller.py -- <asm_dir> <out_prefix>"""
import bpy, os, sys, mathutils
argv = sys.argv[sys.argv.index('--') + 1:]
ASM, OUT = os.path.abspath(argv[0]), os.path.abspath(argv[1])
def hexc(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)) + (1,)
COL = {'rotor': '#5FA8D3', 'stem': '#E0703A'}
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = True; sh.show_object_outline = True
sh.object_outline_color = (0.1, 0.12, 0.15); sh.background_type = 'VIEWPORT'; sh.background_color = (1, 1, 1)
sc.render.resolution_x = sc.render.resolution_y = 900
O = {}
for f in sorted(os.listdir(ASM)):
    if f.endswith('.stl'):
        bpy.ops.wm.stl_import(filepath=os.path.join(ASM, f)); o = bpy.context.selected_objects[0]
        o.color = hexc(COL.get(f[:-4], '#888888')); O[f[:-4]] = o
# qua bong gia (chi de minh hoa ti le, khong xuat)
bpy.ops.mesh.primitive_uv_sphere_add(radius=110, location=(0, 0, -112), segments=64, ring_count=32)
b = bpy.context.active_object; b.scale = (1, 1, 1.25); b.location = (0, 0, -137); b.color = hexc('#D9534F')
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'
def shot(tag, d, scale, target, ball=True, flip=False):
    b.hide_render = not ball
    for o in O.values():
        o.rotation_euler = (3.14159, 0, 0) if flip else (0, 0, 0)
        o.location = (0, 0, 30) if flip else (0, 0, 0)
    t = mathutils.Vector(target); cam.location = t + mathutils.Vector(d)
    cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = scale
    sc.render.filepath = OUT + '-' + tag + '.png'; bpy.ops.render.render(write_still=True)
shot('1-iso', (150, -170, 110), 240, (0, 0, 10))
shot('2-hub', (60, -70, 25), 70, (0, 0, 15))
shot('3-duoi', (90, -110, -120), 120, (0, 0, 20), ball=False)
shot('4-huong-in', (120, -140, 160), 220, (0, 0, 5), ball=False, flip=True)
