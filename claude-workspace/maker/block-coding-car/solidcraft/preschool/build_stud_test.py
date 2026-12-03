"""Ban thu do ep num gach tuong thich LEGO (block-coding-car ban mau giao) bang SolidCraft CLI.
Nguon so: docs/preschool-fit-sources.md muc 1 (cfinke/LEGO.scad, Cailliau): buoc 8, num cao 1,8, vach 1,2, khe 0,1/ben
(canh ngoai 2x2 = 15,8), ong day trong 4,8. Tuan cam thu voi LEGO chinh hang Tuan co san.
- m475..m495: tam 2x3 day 3,2 (hang thu 3 khong num, khac co num) + 4 num O4,75 / 4,80 / 4,85 / 4,90 / 4,95 -> cam VAO gach LEGO that.
- Gach 2x2 cao 9,6 rong day (cam num LEGO that VAO): num bi kep giua ONG DAY va GAN trong vach (LEGO.scad: vach 1,2 +
  gan 0,7 day, mat gan cham mep num O4,8 = 6,4 tu tam). Bien the:
  f635 / f645 / f655: ong ngoai O6,35 / 6,45 / 6,55, gan day du (mat gan 6,40);
  f645s: ong 6,45, gan 30 % (preset Bambu A1 Mini PETG cua LEGO.scad: wall_splines_rescale 0.3 -> mat gan 6,61);
  f645w: vach 0,8 (Air & Wodehouse 2024: boi 0,4) + gan toi 6,40.
  In up (mat noc xuong ban) -> khong can support.
v2 (`python build_stud_test.py v2`, 2026-12-03): num 5,00/5,05/5,10; gach f650 (ong 6,50), f645r/f650r (mat gan cach tam num
  2,3 thay 2,4 -> gan nho vao 0,1). Ra stl-v2/, stud-test-v2.sc.
Ra: stl/<ten>.stl (dung huong in, zmin 0), stl/colors.json, stud-test.sc, build/result.json."""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = os.environ.get('SOLIDCRAFT_CLI', r'C:\Program Files\SolidCraft\solidcraft-cli.exe')
FONT = 'C:/Windows/Fonts/arialbd.ttf'
STLD, BUILD = os.path.join(HERE, 'stl'), os.path.join(HERE, 'build')
os.makedirs(STLD, exist_ok=True); os.makedirs(BUILD, exist_ok=True)

PITCH, STUD_H, PLATE_T, BRICK_H = 8.0, 1.8, 3.2, 9.6
HALF = 7.9                 # 2x2: 16 - 2 x 0,1 khe
WALL, TOP_T = 1.2, 1.0
TUBE_ID = 4.8
VER = sys.argv[1] if len(sys.argv) > 1 else 'v1'
STUDS = [4.75, 4.80, 4.85, 4.90, 4.95]
STUD_R_LEGO = 2.4          # num LEGO that O4,8 -> mat gan o 4 + 2,4 = 6,4 tu tam
RIB_W = 0.7
# (ten, ong ngoai, vach, ti le gan, ban kinh mat gan tu tam num)
FEMALES = [('f635', 6.35, 1.2, 1.0, 2.4), ('f645', 6.45, 1.2, 1.0, 2.4), ('f655', 6.55, 1.2, 1.0, 2.4),
           ('f645s', 6.45, 1.2, 0.3, 2.4), ('f645w', 6.45, 0.8, 1.0, 2.4)]
if VER == 'v2':   # 2026-12-03: v1 dat voi LEGO that (num 4,95 / ong 6,45) nhung STLab-STLab hoi long -> chat hon
    STUDS = [5.00, 5.05, 5.10]
    FEMALES = [('f650', 6.50, 1.2, 1.0, 2.4), ('f645r', 6.45, 1.2, 1.0, 2.3), ('f650r', 6.50, 1.2, 1.0, 2.3)]
    STLD = os.path.join(HERE, 'stl-v2'); os.makedirs(STLD, exist_ok=True)
TAG = '' if VER == 'v1' else '-' + VER
TXT_H, TXT_D = 3.5, 0.5

cmds = []
A = lambda c, **p: cmds.append({"command": c, "params": p})


def opkw(op, tgt):
    return {"operation": "new_body", "body_name": tgt} if op == "new" else {"operation": op, "targets": [tgt]}


def box(tgt, op, x, y, z):
    (x0, x1), (y0, y1), (z0, z1) = sorted(x), sorted(y), sorted(z)
    A("solid.box", corner=[x0, y0, z0], length=x1 - x0, width=y1 - y0, height=z1 - z0, **opkw(op, tgt))


def cylz(tgt, op, d, z0, z1, x, y):
    A("solid.cylinder", diameter=d, height=z1 - z0, base=[x, y, z0], axis="Z", **opkw(op, tgt))


def text(tgt, plane, txt, at, depth):
    A("sketch.create", plane=plane)
    A("sketch.text", text=txt, at=at, height=TXT_H, align="center", font=FONT)
    A("sketch.finish")
    A("solid.extrude", distance=depth, operation="cut", targets=[tgt])


names = []
for d in STUDS:                                    # tam co num: num nhin len (+Z)
    n = 'm%03d' % round(d * 100); names.append(n)
    box(n, "new", (-HALF, HALF), (-HALF, HALF + PITCH), (0, PLATE_T))
    for sx in (-1, 1):
        for sy in (-1, 1):
            cylz(n, "join", d, PLATE_T - 0.1, PLATE_T + STUD_H, sx * PITCH / 2, sy * PITCH / 2)
    text(n, {"origin": [0, 0, PLATE_T - TXT_D], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}, '%.2f' % d, [0, HALF + 4.0], TXT_D + 0.1)

for n, t, wall, rib_k, rib_r in FEMALES:                # gach up: noc z 0..1, vach + ong + gan moc len toi 9,6
    names.append(n)
    box(n, "new", (-HALF, HALF), (-HALF, HALF), (0, TOP_T))
    box(n, "join", (-HALF, HALF), (-HALF, -HALF + wall), (0, BRICK_H))
    box(n, "join", (-HALF, HALF), (HALF - wall, HALF), (0, BRICK_H))
    box(n, "join", (-HALF, -HALF + wall), (-HALF, HALF), (0, BRICK_H))
    box(n, "join", (HALF - wall, HALF), (-HALF, HALF), (0, BRICK_H))
    inner = HALF - wall                              # mat trong vach
    face = inner - rib_k * (inner - (PITCH / 2 + rib_r))   # mat gan (tu tam)
    for c in (-PITCH / 2, PITCH / 2):                # 8 gan: moi num cham 2 vach
        for sgn in (-1, 1):
            box(n, "join", (c - RIB_W / 2, c + RIB_W / 2), sorted((sgn * (inner + 0.05), sgn * face)), (TOP_T - 0.1, BRICK_H))
            box(n, "join", sorted((sgn * (inner + 0.05), sgn * face)), (c - RIB_W / 2, c + RIB_W / 2), (TOP_T - 0.1, BRICK_H))
    cylz(n, "join", t, TOP_T - 0.1, BRICK_H, 0, 0)
    cylz(n, "cut", TUBE_ID, TOP_T, BRICK_H + 0.1, 0, 0)
    lab = n[1:2] + '.' + n[2:4] + n[4:].upper()      # vd 6.45S
    td = min(TXT_D, wall - 0.5)                      # chua lai >= 0,5 vach sau chu (vach 0,8 -> khac 0,3; mong hon slicer bo)
    text(n, {"origin": [0, -HALF + td, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, lab, [0, BRICK_H / 2 - TXT_H / 2], td + 0.1)

for n in names:
    A("file.export_stl", path=os.path.join(STLD, n + '.stl').replace(os.sep, '/'), bodies=[n], quality="fine")
A("inspect.measure")

jp = os.path.join(BUILD, 'stud-test%s.json' % TAG)
json.dump({"commands": cmds}, open(jp, 'w'))
r = subprocess.run([CLI, 'run', jp, '--save', os.path.join(HERE, 'stud-test%s.sc' % TAG), '--results',
                    '--json-out', os.path.join(BUILD, 'result%s.json' % TAG), '--quiet'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
if r.returncode != 0:
    sys.exit('SolidCraft LOI:\n' + r.stdout[-2000:] + r.stderr[-2000:])
json.dump({n + '.stl': '#F5C400' for n in names},
          open(os.path.join(STLD, 'colors.json'), 'w'), indent=1)
bodies = json.load(open(os.path.join(BUILD, 'result%s.json' % TAG), encoding='utf-8'))[-1]['bodies']
for b in bodies:
    print(b['name'], 'closed=%s' % b.get('closed'), 'vol=%.0f' % (b.get('volume_mm3') or 0), 'bbox=%s' % b['bbox'])
print('STUD-TEST OK %d chi tiet' % len(names))
