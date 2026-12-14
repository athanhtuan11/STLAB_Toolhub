"""Render anh duyet hub cap 2 (Blender workbench, chay nen): 4 goc tu asm-hub/.
  blender -b --python render_hub.py -- <asm_dir> <out_prefix>
1 no 3 tang | 2 lap xong | 3 bo nap (tang mach) | 4 chi khay. Ghep: ../../level-1-preschool/solidcraft/make_sheet.py"""
import bpy, os, sys, mathutils
argv = sys.argv[sys.argv.index('--') + 1:]
ASM, OUT = os.path.abspath(argv[0]), os.path.abspath(argv[1])
def hexc(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)) + (1,)
TRAY = ('tray', 'x-cell', 'x-bms', 'x-charger', 'x-sport', 'x-speaker', 'x-gyro')
CAP = ('cap', 'x-matrix', 'x-button')
COL = [('tray', '#F5C400'), ('body', '#F5C400'), ('cap', '#EEEEEE'), ('x-cell', '#7CB342'), ('x-bms', '#2E8B57'),
       ('x-charger', '#1565C0'), ('x-devkit', '#2B2B2B'), ('x-driver', '#C62828'), ('x-matrix', '#222222'),
       ('x-button-run', '#2E9E57'), ('x-button-select', '#BBBBBB'), ('x-power', '#9E9E9E'),
       ('x-speaker', '#6D4C41'), ('x-gyro', '#00897B')]
def rule(n):
    c = next((v for k, v in COL if n.startswith(k)), None)
    if c is None:
        c = '#3A3A3A' if n.endswith('j') else '#2E8B57'          # x-bport/x-sport: bo xanh, jack xam
    z = -30 if n.startswith(TRAY) else (24 if n.startswith(CAP) else 0)
    return c, (0, 0, z)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = True; sh.show_object_outline = True
sh.object_outline_color = (0.09, 0.14, 0.11); sh.background_type = 'VIEWPORT'; sh.background_color = (1, 1, 1)
sc.render.resolution_x = sc.render.resolution_y = 900
O = {}
for f in sorted(os.listdir(ASM)):
    if not f.endswith('.stl'): continue
    n = f[:-4]; bpy.ops.wm.stl_import(filepath=os.path.join(ASM, f))
    o = bpy.context.selected_objects[0]; c, off = rule(n); o.color = hexc(c); O[n] = (o, off)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'
def shot(tag, explode, d, scale, target, hide=()):
    for n, (o, off) in O.items():
        o.location = off if explode else (0, 0, 0); o.hide_render = n in hide
    t = mathutils.Vector(target); cam.location = t + mathutils.Vector(d)
    cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = scale
    sc.render.filepath = OUT + '-' + tag + '.png'; bpy.ops.render.render(write_still=True)
shot('1', True, (90, -120, 80), 210, (0, 0, 30))
shot('2', False, (-90, -110, 75), 150, (0, 0, 30))
shot('3', False, (60, -70, 120), 140, (0, 0, 35), hide=[n for n in O if n.startswith(CAP)])
shot('4', False, (60, -70, 120), 135, (0, 0, 10), hide=[n for n in O if not n.startswith(TRAY)])
