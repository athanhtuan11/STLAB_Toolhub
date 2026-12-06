"""Render anh duyet 1 khoi (Blender workbench, khong can GUI): 4 goc tu thu muc asm-<khoi>/.
  blender -b --python render_block.py -- <asm_dir> <out_prefix> <size_mm>
Mau + huong tach theo ten file: body (mau khoi), cap/disc (len), x-board/x-jack (ra truoc), x-screw (xuong), x-* khac (len nhe).
Sau do: python make_sheet.py <out_prefix> <png> "<tieu de>" "<dong phu>" "<chu thich 1>|<2>|<3>|<4>"."""
import bpy, os, sys, mathutils
argv = sys.argv[sys.argv.index('--') + 1:]
ASM, OUT, SIZE = os.path.abspath(argv[0]), os.path.abspath(argv[1]), float(argv[2])
BODY_COLOR = argv[3] if len(argv) > 3 else '#8E44AD'
def hexc(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)) + (1,)
def rule(n):
    if n == 'body': return BODY_COLOR, (0, 0, 0)
    if n == 'cap': return '#EEEEEE', (0, 0, 16)
    if n == 'disc': return '#F5C400', (0, 0, 30)
    if n.startswith('x-board'): return '#2E8B57', (0, -SIZE * 0.9, 8)
    if n.startswith('x-jack'): return '#3A3A3A', (0, -SIZE * 0.9, 8)
    if n.startswith('x-screw'): return '#9A9A9A', (0, 0, -24)
    if n.startswith('x-servo'): return '#2B2B2B', (0, 0, 10)
    if n.startswith('x-devkit') or n.startswith('x-header'): return '#2B2B2B', (0, 0, 22)
    if n.startswith('x-driver'): return '#C62828', (0, 0, 22)
    if n.startswith('x-gearbox'): return '#5A5A5A', (0, 0, 10)
    if n == 'tray': return BODY_COLOR, (0, 0, 0 if os.environ.get('TRAY_ONLY') else -22)
    if n.startswith('x-cell'): return '#7CB342', (0, 0, 0 if os.environ.get('TRAY_ONLY') else -22)
    if n == 'x-bms': return '#2E8B57', (0, 0, 12 if os.environ.get('TRAY_ONLY') else -22)
    if n.startswith('x-charger') or n == 'x-usbc': return '#1565C0', (0, 0, 0 if os.environ.get('TRAY_ONLY') else -22)
    if n.startswith('x-screw-tray'): return '#9A9A9A', (0, 0, -44)
    if n == 'hub': return '#F5C400', (0, SIZE * 0.5, 0)
    if n.startswith('x-tire'): return '#222222', (0, SIZE * 0.5, 0)
    return '#FFD000', (0, 0, 9)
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
S = SIZE
shot('1', True, (60, -90, 60), S * 2.7, (0, -S * 0.3, 8))
shot('2', False, (70, -80, 55), S * 1.45, (0, 0, 14))
shot('3', False, (40, -50, 90), S * 1.45, (0, 0, 10), hide=[n for n in O if n in ('cap', 'disc')])
shot('4', False, (45, -55, -70), S * 1.45, (0, 0, 8), hide=[n for n in O if n != 'body'])
