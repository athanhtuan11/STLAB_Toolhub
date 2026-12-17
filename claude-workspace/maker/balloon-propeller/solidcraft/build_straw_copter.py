"""Canh quat bong bay v0.3 STRAW-COPTER (2026-12-17, Tuan: van muon bay + dung ong hut lam duong khi, go giu thay keo).
Hoc mau da bay: kwalus Thingiverse 152804 (ong thoi O13,2 ep lo O13,0; canh rong 16; goc 13 deg) + Printables 276366 (ong hut).
Part in (PETG):
  hub    - moay-o: lo O13,0 nhan ong thoi + buong khi + 3 lo CON (O5,3 -> O4,7) ep ong hut kin, khong keo. In up (mai nam ban).
  nozzle - ong thoi: long co bong vao, thoi bong QUA ong, bop co, ep vao hub toi vanh chan. In dung.
  blade  - canh 65 x 16 x 0,4 + 3 KEP CHU C om ong hut (bam vao, xoay quanh ong de chinh goc canh). In nam.
  gauge  - thuoc thu O ong hut 4,6..5,6 (6 lo, nho -> to).
Ong hut uon (mua): doan dai = ong khi doc canh, khop uon o dau canh be ra SAU = voi phun.
Ra: straw-copter/stl (huong in), straw-copter/asm (vi tri dung), straw-copter/build/report.json. Exit 1 neu gate FAIL.
Chay: tools/model-study/.venv/Scripts/python.exe maker/balloon-propeller/solidcraft/build_straw_copter.py"""
import json, math, os, sys
import numpy as np
import trimesh
from manifold3d import Manifold, CrossSection

HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, 'straw-copter-params.json'), encoding='utf-8'))
SEG = P['segments']
ROOT = os.path.join(HERE, 'straw-copter')
OUT = {d: os.path.join(ROOT, d) for d in ('stl', 'asm', 'build')}
for d in OUT.values():
    os.makedirs(d, exist_ok=True)


def rev(pts):
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    pts = pts if a > 0 else pts[::-1]
    return Manifold.revolve(CrossSection([pts]), circular_segments=SEG)


def box(x, y, z):
    return Manifold.cube([x[1] - x[0], y[1] - y[0], z[1] - z[0]]).translate([x[0], y[0], z[0]])


def cyl_x(r0, r1, x0, x1):
    """Tru/con doc truc X tu x0 (ban kinh r0) toi x1 (ban kinh r1)."""
    return Manifold.cylinder(x1 - x0, r0, r1, SEG).rotate([0, 90, 0]).translate([x0, 0, 0])


def to_tri(m):
    g = m.to_mesh()
    return trimesh.Trimesh(np.array(g.vert_properties)[:, :3], np.array(g.tri_verts), process=True)


# ---------- hub (huong in: mai z0..roof, lo ong thoi mo len tren) ----------
rb = P['hub_bore_d'] / 2
rc = rb + P['hub_wall']
H, roof, zs = P['hub_h'], P['hub_roof'], P['sock_z']
rs_o = P['sock_mouth_d'] / 2 + P['sock_wall']
r_end = rc + P['sock_len']
hub = Manifold.cylinder(H, rc, rc, SEG)
for i in range(3):
    boss = cyl_x(rs_o, rs_o, rb - 0.5, r_end).translate([0, 0, zs]) + box([rb - 0.5, r_end], [-rs_o, rs_o], [0, zs])
    hub = hub + boss.rotate([0, 0, 120 * i])
hub = hub - Manifold.cylinder(H - roof + 1, rb, rb, SEG).translate([0, 0, roof])
for i in range(3):
    hole = cyl_x(P['sock_inner_d'] / 2, P['sock_mouth_d'] / 2, rb - 1.0, r_end + 0.01).translate([0, 0, zs])
    flare = cyl_x(P['sock_mouth_d'] / 2, P['sock_mouth_d'] / 2 + 0.4, r_end - 0.4, r_end + 0.01).translate([0, 0, zs])
    hub = hub - (hole + flare).rotate([0, 0, 120 * i])

# ---------- nozzle (in dung: dau bong z0, dau ep hub o tren) ----------
ro, ri = P['noz_od'] / 2, P['noz_od'] / 2 - P['noz_wall']
L, ins = P['noz_len'], P['noz_insert']
zst = L - ins                                    # mat tren vanh chan
rst, rbd = P['noz_stop_d'] / 2, P['noz_bead_d'] / 2
noz = rev([(ri, 0), (rbd, 0), (rbd, 1.2), (ro, 1.2 + (rbd - ro)),          # go giu co bong (vat 45 deg)
           (ro, zst - 1.2 - (rst - ro)), (rst, zst - 1.2), (rst, zst),      # vanh chan, mat duoi vat 45 deg
           (ro, zst), (ro, L - 0.5), (ro - 0.3, L), (ri, L)])

# ---------- blade (in nam: nhip theo X, day cung theo Y tu mep truoc y=0, mat z0..t) ----------
BL, BC, BT = P['blade_len'], P['blade_chord'], P['blade_t']
Ri = P['straw_d'] / 2
Ro = Ri + P['clip_wall']
g2 = P['clip_gap'] / 2
yc = -(g2 + 0.1)                                # chan kep phia +y chong len mep la canh
zc = math.sqrt(Ro ** 2 - g2 ** 2) - 0.3         # chan kep an 0,3 vao ban -> mat chan phang (ban 0,15 noi = floating)
cs = CrossSection.square([BL - 6, BC]).translate([3, 0])
cs = cs + CrossSection.circle(3, SEG).translate([3, BC - 3]) + CrossSection.circle(3, SEG).translate([BL - 3, BC - 3])
cs = cs + CrossSection.square([BL, BC - 3])
blade = Manifold.extrude(cs, BT)
xs = np.linspace(0, BL - P['clip_len'], P['clip_n'])
for x0 in xs:
    ring = Manifold.cylinder(P['clip_len'], Ro, Ro, SEG) - Manifold.cylinder(P['clip_len'], Ri, Ri, SEG)
    ring = ring.rotate([0, 90, 0]).translate([x0, yc, zc])
    ring = ring - box([x0 - 1, x0 + P['clip_len'] + 1], [yc - g2, yc + g2], [-1, zc])   # khe bam ong (duoi)
    ring = ring ^ box([x0 - 1, x0 + P['clip_len'] + 1], [-10, 10], [0, 10])
    blade = blade + ring

# ---------- gauge ----------
gd = P['gauge_d']
gw = 8.0 * len(gd) + 4
gauge = box([0, gw], [0, 9], [0, 1.6])
for k, d in enumerate(gd):
    gauge = gauge - Manifold.cylinder(4, d / 2, d / 2, SEG).translate([6 + 8 * k, 5, -1])
    for j in range(k + 1):                       # vach dem 1..6 o mep (lo nho nhat = 1 vach)
        gauge = gauge - box([4.5 + 8 * k + j * 0.9, 4.5 + 8 * k + j * 0.9 + 0.45], [0, 1.2], [0.8, 2])

parts = {'hub': hub, 'nozzle': noz, 'blade': blade, 'gauge': gauge}

# ---------- gate ----------
fails, rep = [], {}
rho = P['petg_density'] / 1000
for n, m in parts.items():
    t = to_tri(m)
    nb = len(t.split(only_watertight=False))
    rep[n] = {'watertight': bool(t.is_watertight), 'bodies': nb, 'vol_mm3': round(t.volume, 1),
              'mass_solid_g': round(t.volume * rho, 2), 'bbox': np.round(t.bounds, 2).tolist()}
    if not t.is_watertight or nb != 1:
        fails.append(f'{n}: watertight={t.is_watertight} bodies={nb}')
    if t.bounds[0][2] < -1e-6 or t.bounds[0][2] > 1e-6:
        fails.append(f'{n}: khong nam tren ban (zmin {t.bounds[0][2]:.3f})')
th = to_tri(hub)
# duong khi: diem tren truc lo con (giua vach) phai rong; buong khi duoi ong thoi rong
for i in range(3):
    a = math.radians(120 * i)
    for r in (rb - 0.3, rc + 0.4, r_end - 0.2):
        q = Manifold.cube([0.2, 0.2, 0.2], True).translate([r * math.cos(a), r * math.sin(a), zs])
        if (hub ^ q).volume() > 1e-6:
            fails.append(f'hub lo {i} bi bit tai r={r:.1f}')
noz_bottom_in_hub = H - ins                      # hub lat nguoc khi dung: ong thoi tu mat duoi vao sau ins
top_hole_from_roof = zs + P['sock_mouth_d'] / 2
rep['khi'] = {'ong_thoi_cach_mai': round(H - ins, 2), 'dinh_lo_con_cach_mai': round(top_hole_from_roof, 2)}
if H - ins <= top_hole_from_roof + 0.3:
    fails.append('ong thoi che lo ong hut')
if P['clip_gap'] >= P['straw_d'] - 0.6:
    fails.append('khe kep qua rong, ong hut tuot')
tot = rep['hub']['mass_solid_g'] + rep['nozzle']['mass_solid_g'] + 3 * rep['blade']['mass_solid_g']
rep['tong_in_bay_g'] = round(tot, 2)
rep['so_sanh_kwalus_g'] = 11.6
if tot > P['mass_budget_g']:
    fails.append(f'qua nang {tot:.2f} g > {P["mass_budget_g"]} g')

# ---------- xuat ----------
for n, m in parts.items():
    if n == 'blade':
        for k in 'abc':
            to_tri(m).export(os.path.join(OUT['stl'], f'straw-blade-{k}.stl'))
    else:
        to_tri(m).export(os.path.join(OUT['stl'], f'straw-{n}.stl'))
json.dump({f: '#5FA8D3' for f in os.listdir(OUT['stl']) if f.endswith('.stl')},   # 1 mau / ban (slice.py doc)
          open(os.path.join(OUT['stl'], 'colors.json'), 'w'), indent=1)
# asm vi tri dung: hub lat (mai len tren), ong thoi tu duoi, ong hut + canh nghieng pitch, quay CCW nhin tu tren
hub_u = hub.rotate([180, 0, 0]).translate([0, 0, H])
zax = H - zs
asm = {'hub': hub_u, 'nozzle': noz.translate([0, 0, -zst])}
p = math.radians(P['pitch_deg'])
blades, straws = None, None
for i in range(3):
    a = math.radians(120 * i)
    er, ef, ez = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]), np.array([0, 0, 1.0])
    eb = -ef
    yv = math.cos(p) * eb - math.sin(p) * ez     # day cung: ra sau + chuc xuong (mep truoc cao hon)
    zv = math.sin(p) * eb + math.cos(p) * ez
    R = np.column_stack([er, yv, zv])
    o = np.array([0, 0, zax]) + er * P['blade_r0'] - R @ np.array([0, yc, zc])
    M = np.hstack([R, o.reshape(3, 1)])
    b = blade.transform(M.tolist())
    blades = b if blades is None else blades + b
    s = cyl_x(Ri, Ri, P['straw_r0'], P['straw_r1']).rotate([0, 0, 120 * i]).translate([0, 0, zax])
    tip = Manifold.cylinder(P['tip_len'], Ri, Ri, SEG)
    Rt = np.column_stack([ez, np.cross(eb, ez), eb])  # truc Z cua tru -> eb
    tip = tip.transform(np.hstack([Rt, (np.array([0, 0, zax]) + er * P['straw_r1']).reshape(3, 1)]).tolist())
    straws = (s + tip) if straws is None else straws + s + tip
asm['blade'], asm['straw'] = blades, straws
for n, m in asm.items():
    to_tri(m).export(os.path.join(OUT['asm'], f'{n}.stl'))

rep['gate'] = 'FAIL' if fails else 'PASS'
rep['fails'] = fails
json.dump(rep, open(os.path.join(OUT['build'], 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps({k: rep[k] for k in ('gate', 'fails', 'tong_in_bay_g', 'khi')}, ensure_ascii=False))
for n in parts:
    print(n, rep[n]['mass_solid_g'], 'g', rep[n]['bbox'])
sys.exit(1 if fails else 0)
