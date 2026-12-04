"""Khoi den v0.2 (NHAP 2026-12-04) - block-coding-car ban mau giao, SolidCraft CLI. So: light-block-params.json.
6x6 num, cao 8 tam (25,6) = than (tim, z 0..22,4) + nap chup sang (trang, 3,2) co 36 num O5,10.
- Than in dung (vay xuong ban): vay 2,4 co vach 1,2 + gan + 25 ong O6,50 (kep num khoi duoi), san 0,8, vach 2,0,
  go 1,0 x 1,5 tren mep vach -> nap co ranh (go-ranh, khong mat rap tron).
- Jack RJ45 nam tren MACH RA CHAN ban san (Tuan 2026-12-04: han chan jack tran kho -> dung mach, ban NGANG 34 x 28):
  bo nam trong o dinh vi tren go ke cao 3 (cho chan han day), mep truoc bo sat vach truoc, jack lo qua khe U ho tren.
  Han day vao lo 2,54 cua bo TRUOC khi lap (khong han header duc chia xuong). Nap chan tren jack (khe 1,2 -> keo xop 1 mm).
- LED KB003 nam trong cot vuong rong, chieu len nap; nap khoet tui O8 sau 2,0 cho sang deu.
- 2 vit M2.5x6 BHCS tu DAY len qua ong vay (lo bac O5,2 -> luc giac chu L 1,5), an vao nap tu ren O2,4.
Ra: stl-light/<ten>.stl (huong in), asm-light/<ten>.stl (vi tri lap + linh kien gia), light-block.sc, build/light-result.json.
Chay: python build_light_block.py  ->  export_cad.py asm-light light-block [--fast]"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = os.environ.get('SOLIDCRAFT_CLI', r'C:\Program Files\SolidCraft\solidcraft-cli.exe')
P = json.load(open(os.path.join(HERE, 'light-block-params.json'), encoding='utf-8'))
STLD, ASMD, BUILD = (os.path.join(HERE, d) for d in ('stl-light', 'asm-light', 'build'))
for d in (STLD, ASMD, BUILD):
    os.makedirs(d, exist_ok=True)

G, ST, TU, SK, TG, J, BRD, LED, SC = (P[k] for k in ('grid', 'stud', 'tube', 'skirt', 'tongue', 'jack', 'board', 'led', 'screw'))
PITCH = G['pitch']
HALF = G['studs'] * PITCH / 2 - G['play']           # 15,9
H = G['height_plates'] * G['plate_h']                # 22,4
CAP_T = P['cap_t']
BT = H - CAP_T                                       # mat tren than 19,2
FLT = SK['h'] + P['floor_t']                         # mat san 3,2
W_IN = HALF - P['wall']                              # mat trong vach tren 13,9
SK_IN = HALF - SK['wall']                            # mat trong vay 14,7
OUTER_C = (G['studs'] / 2 - 0.5) * PITCH             # tam num hang ngoai 12
STUD_POS = [(-OUTER_C + i * PITCH) for i in range(G['studs'])]
TUBE_POS = [(-OUTER_C + PITCH / 2 + i * PITCH) for i in range(G['studs'] - 1)]
SEAT = BT - (SC['len'] - (SC['tap_depth'] - 0.1))    # mat tua dau vit
BRD_Z0 = FLT + BRD['under']                          # day bo
JACK_Z0 = BRD_Z0 + BRD['t']
JACK_Y0 = -W_IN - BRD['jack_overhang']              # mat jack (mep bo sat vach truoc)
JX = BRD['jack_x']
LED_TOP = BT - 0.5
POST_TOP = LED_TOP - 0.5
LED_Z0 = POST_TOP - LED['h']
POST_O = LED['w'] + 2 * LED['clear'] + 2 * LED['post_wall']

cmds = []
A = lambda c, **p: cmds.append({"command": c, "params": p})


def opkw(op, tgt):
    return {"operation": "new_body", "body_name": tgt} if op == "new" else {"operation": op, "targets": [tgt]}


def box(tgt, op, x, y, z):
    (x0, x1), (y0, y1), (z0, z1) = sorted(x), sorted(y), sorted(z)
    A("solid.box", corner=[x0, y0, z0], length=x1 - x0, width=y1 - y0, height=z1 - z0, **opkw(op, tgt))


def cylz(tgt, op, d, z0, z1, x, y):
    A("solid.cylinder", diameter=d, height=z1 - z0, base=[x, y, z0], axis="Z", **opkw(op, tgt))


def frame(tgt, op, r_in, r_out, z0, z1, skip_front=None):
    """Khung vuong (vach/go/ranh) giua 2 nua canh r_in..r_out. skip_front=(x0,x1): bo doan mat truoc (-y)."""
    box(tgt, op, (-r_out, r_out), (r_in, r_out), (z0, z1))
    box(tgt, op, (-r_out, -r_in), (-r_out, r_out), (z0, z1))
    box(tgt, op, (r_in, r_out), (-r_out, r_out), (z0, z1))
    if skip_front:
        box(tgt, op, (-r_out, skip_front[0]), (-r_out, -r_in), (z0, z1))
        box(tgt, op, (skip_front[1], r_out), (-r_out, -r_in), (z0, z1))
    else:
        box(tgt, op, (-r_out, r_out), (-r_out, -r_in), (z0, z1))


# ---------------- THAN ----------------
B = 'body'
slot_x = J['w'] / 2 + J['clear'] / 2                 # khe = jack + 0,2
box(B, "new", (-SK_IN - 0.05, SK_IN + 0.05), (-SK_IN - 0.05, SK_IN + 0.05), (SK['h'], FLT))      # san
frame(B, "join", SK_IN, HALF, 0, SK['h'] + 0.05)                                                   # vach vay 1,2
frame(B, "join", W_IN, HALF, SK['h'], BT)                                                          # vach tren 2,0
frame(B, "join", W_IN, W_IN + TG['t'], BT - 0.05, BT + TG['h'], skip_front=(JX - slot_x, JX + slot_x))     # go
rib_face = OUTER_C + SK['rib_r']                                                                   # 14,4
for c in STUD_POS:                                   # gan: moi num hang ngoai cham vach
    for s in (-1, 1):
        box(B, "join", (c - SK['rib_w'] / 2, c + SK['rib_w'] / 2), sorted((s * (SK_IN + 0.05), s * rib_face)), (0, SK['h'] + 0.05))
        box(B, "join", sorted((s * (SK_IN + 0.05), s * rib_face)), (c - SK['rib_w'] / 2, c + SK['rib_w'] / 2), (0, SK['h'] + 0.05))
screw_xy = [tuple(p) for p in SC['pos']]
for x in TUBE_POS:                                   # 9 ong vay
    for y in TUBE_POS:
        cylz(B, "join", TU['od'], 0, SK['h'] + 0.05, x, y)
        if (x, y) not in screw_xy:
            cylz(B, "cut", TU['id'], -0.1, SK['h'], x, y)
for x, y in screw_xy:                                # tru vit: bac dau tu day, lo xuyen tren
    cylz(B, "join", SC['boss_od'], FLT - 0.05, BT, x, y)
    cylz(B, "cut", SC['head_bore'], -0.1, SEAT, x, y)
    cylz(B, "cut", SC['clear_d'], SEAT - 0.05, BT + 0.1, x, y)
# o dinh vi bo mach: go ke (vien trong 1,5) cao 'under' + vanh dinh vi quanh 3 canh (mep truoc sat vach)
bx = BRD['w'] / 2 + BRD['clear']
by1 = -W_IN + BRD['d'] + BRD['clear']
lg = BRD['ledge']
frame_x = [(-bx, -bx + lg), (bx - lg, bx)]
for x0, x1 in frame_x:
    box(B, "join", (x0, x1), (-W_IN - 0.05, by1), (FLT - 0.05, BRD_Z0))
box(B, "join", (-bx, bx), (by1 - lg, by1), (FLT - 0.05, BRD_Z0))
rim_top = BRD_Z0 + BRD['t']
box(B, "join", (-bx - BRD['rim'], -bx), (-W_IN - 0.05, by1 + BRD['rim']), (FLT - 0.05, rim_top))
box(B, "join", (bx, bx + BRD['rim']), (-W_IN - 0.05, by1 + BRD['rim']), (FLT - 0.05, rim_top))
box(B, "join", (-bx - BRD['rim'], bx + BRD['rim']), (by1, by1 + BRD['rim']), (FLT - 0.05, rim_top))
lx, ly = LED['pos']                                  # cot LED: rong, go do LED, cua so day cho day cap
box(B, "join", (lx - POST_O / 2, lx + POST_O / 2), (ly - POST_O / 2, ly + POST_O / 2), (FLT - 0.05, POST_TOP))
pk = LED['w'] / 2 + LED['clear']
box(B, "cut", (lx - pk, lx + pk), (ly - pk, ly + pk), (LED_Z0, POST_TOP + 0.1))
box(B, "cut", (lx - pk + 1.0, lx + pk - 1.0), (ly - pk + 1.0, ly + pk - 1.0), (FLT, LED_Z0 + 0.05))
box(B, "cut", (lx - 1.6, lx + 1.6), (ly - POST_O / 2 - 0.1, ly), (FLT, FLT + 4.0))
box(B, "cut", (JX - slot_x, JX + slot_x), (-HALF - 0.1, -W_IN + 0.1), (JACK_Z0 - J['clear'], BT + TG['h'] + 0.1))   # khe U jack

# ---------------- NAP (dung 2 lan: huong in z0 = 0, va vi tri lap z0 = BT) ----------------
def cap(name, z0):
    box(name, "new", (-HALF, HALF), (-HALF, HALF), (z0, z0 + CAP_T))
    frame(name, "cut", W_IN - TG['clear'], W_IN + TG['t'] + TG['clear'], z0 - 0.1, z0 + TG['h'] + TG['clear'])
    for x in STUD_POS:
        for y in STUD_POS:
            cylz(name, "join", ST['d'], z0 + CAP_T - 0.1, z0 + CAP_T + ST['h'], x, y)
    for x, y in screw_xy:
        cylz(name, "cut", SC['tap_d'], z0 - 0.1, z0 + SC['tap_depth'], x, y)
    cylz(name, "cut", P['diffuser_pocket']['d'], z0 - 0.1, z0 + P['diffuser_pocket']['depth'], lx, ly)


cap('cap', 0.0)
cap('cap_asm', BT)

# ---------------- LINH KIEN GIA (chi de xem lap rap) ----------------
box('x_board', "new", (-BRD['w'] / 2, BRD['w'] / 2), (-W_IN, -W_IN + BRD['d']), (BRD_Z0, BRD_Z0 + BRD['t']))
box('x_jack', "new", (JX - J['w'] / 2, JX + J['w'] / 2), (JACK_Y0, JACK_Y0 + J['d']), (JACK_Z0, JACK_Z0 + J['h']))
box('x_led', "new", (lx - LED['w'] / 2, lx + LED['w'] / 2), (ly - LED['w'] / 2, ly + LED['w'] / 2), (LED_Z0, POST_TOP))
for i, (x, y) in enumerate(screw_xy):
    cylz('x_screw%d' % i, "new", 2.5, SEAT, SEAT + SC['len'], x, y)

PRINT = ['body', 'cap']
ASM = {'body': 'body', 'cap_asm': 'cap', 'x_jack': 'x-jack-rj45', 'x_board': 'x-board-rj45', 'x_led': 'x-led-kb003',
       'x_screw0': 'x-screw-m2-5x6-a', 'x_screw1': 'x-screw-m2-5x6-b'}
for n in PRINT:
    A("file.export_stl", path=os.path.join(STLD, 'light-' + n + '.stl').replace(os.sep, '/'), bodies=[n], quality="fine")
for n, f in ASM.items():
    A("file.export_stl", path=os.path.join(ASMD, f + '.stl').replace(os.sep, '/'), bodies=[n], quality="fine")
A("inspect.measure")

# ---------------- KIEM HINH HOC (giai tich, tu so) ----------------
chk = []
def need(name, val, lim, ge=True):
    ok = val >= lim - 1e-9 if ge else val <= lim + 1e-9
    chk.append((ok, '%s = %.2f (%s %.2f)' % (name, val, '>=' if ge else '<=', lim)))
need('khe tren jack toi nap', BT - (JACK_Z0 + J['h']), 0.2)
need('khe tren jack toi nap (<= 1,5 de keo xop chan)', BT - (JACK_Z0 + J['h']), 1.5, ge=False)
need('khoang chan han duoi bo', BRD['under'], 2.5)
need('vanh bo trong vach (x)', W_IN - (bx + BRD['rim']), 0.0)
need('vanh bo -> tru vit (y)', (screw_xy[0][1] - SC['boss_od'] / 2) - (by1 + BRD['rim']), 0.5)
need('vanh bo -> cot LED (y)', (ly - POST_O / 2) - (by1 + BRD['rim']), 0.5)
need('mat jack lui sau mat khoi <= vach', BRD['jack_overhang'] + P['wall'], 0.0)
need('cot LED -> tru vit (x)', (abs(screw_xy[0][0]) - SC['boss_od'] / 2) - (abs(lx) + POST_O / 2), 0.2)
need('cot LED -> vach sau', W_IN - (ly + POST_O / 2), 0.5)
need('tui sang -> ranh nap', (W_IN - TG['clear']) - (ly + P['diffuser_pocket']['d'] / 2), 0.4)
need('vit an vao nap', SC['len'] - (BT - SEAT), 2.0)
need('vit an vao nap <= sau lo', SC['len'] - (BT - SEAT), SC['tap_depth'] - 0.05, ge=False)
need('than tru vit tren bac dau', BT - SEAT, 3.0)
need('mep ngoai ranh nap', HALF - (W_IN + TG['t'] + TG['clear']), 0.8)
need('nap tren ranh', CAP_T - (TG['h'] + TG['clear']), 1.2)
need('vach ong vit o vay', (TU['od'] - SC['head_bore']) / 2, 0.6)

jp = os.path.join(BUILD, 'light-block.json')
json.dump({"commands": cmds}, open(jp, 'w'))
r = subprocess.run([CLI, 'run', jp, '--save', os.path.join(HERE, 'light-block.sc'), '--results',
                    '--json-out', os.path.join(BUILD, 'light-result.json'), '--quiet'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
if r.returncode != 0:
    sys.exit('SolidCraft LOI:\n' + r.stdout[-2000:] + r.stderr[-2000:])
json.dump({'light-body.stl': P['colors']['body'], 'light-cap.stl': P['colors']['cap']},
          open(os.path.join(STLD, 'colors.json'), 'w'), indent=1)
bodies = json.load(open(os.path.join(BUILD, 'light-result.json'), encoding='utf-8'))[-1]['bodies']
bad = 0
for b in bodies:
    print(b['name'], 'closed=%s' % b.get('closed'), 'vol=%.0f' % (b.get('volume_mm3') or 0), 'bbox=%s' % b['bbox'])
    bad += not b.get('closed')
for ok, s in chk:
    print('  %s %s' % ('PASS' if ok else 'FAIL', s))
nf = sum(not ok for ok, _ in chk) + bad
print('LIGHT-BLOCK %s (%d loi) cao %.1f, than %.1f + nap %.1f' % ('PASS' if nf == 0 else 'FAIL', nf, H, BT, CAP_T))
sys.exit(1 if nf else 0)
