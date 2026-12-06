"""Khoi bo nao v0.1 (NHAP 2026-12-04) - ESP32-S3-DevKitC-1 + 2 cong RJ45 (A tri / B star) + driver L9110S. brick_lib + brick-system.json.
10x10 num, cao 11 tam: 2 mach RJ45 canh nhau mat truoc (go ke cao -> jack sat nap), DevKit nam NGUA (chan len, cam Dupont tu tren)
tren khay co vien dinh vi giua khoi, cua so USB vach trai (co nap firmware), L9110S cam DUNG vao ranh sat vach sau, lo day pin vach trai.
Ra: stl-brain/, asm-brain/, brain-block.sc. Skill: stlab-brick-block."""
import json, os, sys
from brick_lib import HERE, load_system, Grid, Model, block_body, block_cap, rj45_pocket, rj45_proxies, jack_gap, Checks

S = load_system()
P = json.load(open(os.path.join(HERE, 'brain-block-params.json'), encoding='utf-8'))
STLD, ASMD, BUILD = (os.path.join(HERE, d) for d in ('stl-brain', 'asm-brain', 'build'))
for d in (STLD, ASMD, BUILD):
    os.makedirs(d, exist_ok=True)
g = Grid(S, P['nx'], P['ny'])
m = Model()
B = 'body'
ctx = block_body(m, B, g, S, P['plates'], screws=P['screws'], jack_gap=[jack_gap(S, x) for x in P['ports_x0']])
for x0 in P['ports_x0']:
    rj45_pocket(m, B, ctx, S, under=P['rj45_under'], x0=x0)
FLT, BT, ix, iy, wall = ctx['FLT'], ctx['BT'], ctx['ix'], ctx['iy'], S['block']['wall']

D = P['devkit']                                   # khay DevKit nam ngua: vien dinh vi quanh PCB, ke xop comp_h (TODO)
dx0 = D['x_left']; dx1 = dx0 + D['l'] + D['ant']
dy0 = ctx['board_y1'] + D['y_gap_board']; dy1 = dy0 + D['w']
c = D['clear']; lt = D['lip_t']
pcb_z0 = FLT + D['pad'] + D['module_h']            # PCB ti len vo module (mat linh kien up xuong)
m.box(B, "join", (dx0 + D['module_x'][0], dx0 + D['module_x'][1]), (dy0 + D['module_y'][0], dy0 + D['module_y'][1]), (FLT - 0.05, FLT + D['pad']))   # dem duoi module
lip_top = pcb_z0 + D['lip']
m.box(B, "join", (dx0 - c - lt, dx1 + c + lt), (dy0 - c - lt, dy0 - c), (FLT - 0.05, lip_top))       # vien truoc
m.box(B, "join", (dx0 - c - lt, dx1 + c + lt), (dy1 + c, dy1 + c + lt), (FLT - 0.05, lip_top))       # vien sau
m.box(B, "join", (dx1 + c, dx1 + c + lt), (dy0 - c - lt, dy1 + c + lt), (FLT - 0.05, lip_top))       # vien dau anten
win = D['usb_window']                                                                                 # cua so USB vach trai
m.box(B, "cut", (-g.hx - 0.1, -ix + 0.1), (dy0 - c, dy1 + c), (FLT, FLT + win['h']))
pins_top = pcb_z0 + D['t'] + D['hdr_h'] + D['pin_h']
dupont_top = pcb_z0 + D['t'] + D['dupont_h'] + D['wire_bend']

DR = P['driver']                                  # L9110S cam dung: PCB mat phang x-z, ranh 2 ben
pcb_y1 = iy - DR['back_gap']; pcb_y0 = pcb_y1 - DR['t']
sx = DR['l'] / 2 + 0.2
for s in (-1, 1):
    xa, xb = sorted((s * (sx - DR['slot_depth']), s * (sx + DR['rib'])))
    m.box(B, "join", (xa, xb), (pcb_y0 - DR['slot'] / 2 - DR['rib'] + DR['t'] / 2, pcb_y0 + DR['t'] / 2 - DR['slot'] / 2), (FLT - 0.05, FLT + DR['h']))
    m.box(B, "join", (xa, xb), (pcb_y0 + DR['t'] / 2 + DR['slot'] / 2, pcb_y0 + DR['t'] / 2 + DR['slot'] / 2 + DR['rib']), (FLT - 0.05, FLT + DR['h']))
drv_front = pcb_y0 - DR['comp_t']

bh = P['battery_hole']
m.A("solid.cylinder", diameter=bh['d'], height=wall + 0.4, base=[-g.hx - 0.2, bh['y'], bh['z']], axis="X", operation="cut", targets=[B])

for name, z0 in (('cap', 0.0), ('cap_asm', BT)):
    block_cap(m, name, g, S, ctx, z0)

names = rj45_proxies(m, ctx, S)
m.box('x_devkit', "new", (dx0, dx0 + D['l']), (dy0, dy1), (pcb_z0, pcb_z0 + D['t']))
m.box('x_devkit_ant', "new", (dx0 + D['l'], dx1), (dy0 + 3, dy1 - 3), (pcb_z0, pcb_z0 + D['t']))
for yy in (dy0 + 1.27, dy1 - 1.27):
    m.box('x_hdr%d' % (yy > 0), "new", (dx0 + 8.0 - 1.27, dx0 + 8.0 + 21 * 2.54 + 1.27), (yy - 1.27, yy + 1.27), (pcb_z0 + D['t'], pins_top))
m.box('x_driver', "new", (-DR['l'] / 2, DR['l'] / 2), (drv_front, pcb_y1), (FLT + 0.2, FLT + DR['h']))
sc = S['screw']
for i, (x, y) in enumerate(ctx['screws']):
    m.cyl('x_screw%d' % i, "new", 2.5, ctx['seat'], ctx['seat'] + sc['len'], x, y)
for n in ('body', 'cap'):
    m.export(n, os.path.join(STLD, 'brain-' + n + '.stl'))
ASM = {'body': 'body', 'cap_asm': 'cap', 'x_devkit': 'x-devkit-esp32s3', 'x_devkit_ant': 'x-devkit-ant', 'x_hdr0': 'x-header-a', 'x_hdr1': 'x-header-b',
       'x_driver': 'x-driver-l9110s', 'x_screw0': 'x-screw-m2-5x6-a', 'x_screw1': 'x-screw-m2-5x6-b'}
ASM.update({n: n.replace('_', '-').replace('x-board', 'x-board-rj45-').replace('x-jack', 'x-jack-rj45-').rstrip('-') for n in names})
for n, f in ASM.items():
    m.export(n, os.path.join(ASMD, f + '.stl'))

k = Checks()
k.block_common(S, g, ctx)
k.ge('2 o RJ45 khong chong nhau (x)', (P['ports_x0'][1] - P['ports_x0'][0]) - 2 * (S['rj45_board']['w'] / 2 + S['rj45_board']['clear'] + S['rj45_board']['rim']), -S['rj45_board']['rim'] * 2 - 0.01)
k.ge('vien DevKit -> vanh bo RJ45 (y)', (dy0 - c - lt) - ctx['board_y1'], 0.0)
k.ge('dau micro-USB -> vach trai', dx0 - D['usb_over'] - (-ix), 0.3)
k.ge('micro-USB ho tren san', D['pad'] + D['module_h'] - D['usb_h'], 0.5)
k.ge('vien anten -> vach phai', ix - (dx1 + c + lt), 0.5)
k.ge('vien DevKit sau -> driver', drv_front - (dy1 + c + lt), 1.0)
k.ge('Dupont + uon day duoi nap', BT - dupont_top, 0.5)
k.ge('driver -> tru vit (x)', (abs(ctx['screws'][0][0]) - sc['boss_od'] / 2) - (sx + DR['rib']), 0.5)
k.ge('tru vit -> vien DevKit (y)', (ctx['screws'][0][1] - sc['boss_od'] / 2) - (dy1 + c + lt), 0.5)
k.ge('driver duoi nap', BT - (FLT + DR['h']), 1.0)
k.ge('lo day pin khong cat vien DevKit (y)', bh['y'] - bh['d'] / 2 - (dy1 + c + lt), 0.5)

bodies = m.run(os.path.join(BUILD, 'brain-block.json'), os.path.join(HERE, 'brain-block.sc'), os.path.join(BUILD, 'brain-result.json'))
json.dump({'brain-body.stl': S['colors'][P['color']], 'brain-cap.stl': S['colors']['cap']}, open(os.path.join(STLD, 'colors.json'), 'w'), indent=1)
nf = k.report(bodies)
print('BRAIN-BLOCK %s (%d loi) %dx%d num, cao %.1f' % ('PASS' if nf == 0 else 'FAIL', nf, g.nx, g.ny, ctx['H']))
sys.exit(1 if nf else 0)
