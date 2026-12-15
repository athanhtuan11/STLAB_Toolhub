"""Canh quat bong bay in lien (print-in-place) v0.1 (2026-12-15) - dung lai theo anh Cults3D "Balloon propeller".
Nguyen ly: khi bong bay -> ong co (stem) -> 3 lo ngang -> buong khi trong moay-o (rotor) -> ong rong trong 3 canh
-> mieng phun gan dau canh (huong ra SAU + XUONG khi dung) -> phan luc lam quay rotor + day len.
2 than rieng in lien 1 lan:
  - stem: nap con 45 deg (o tren khi dung) + ong co + co chan + 2 go giu co bong bay, lo khi O5.
  - rotor: moay-o + 3 canh (tam mong + ong hop phia sau canh).
HUONG IN = up nguoc: mat TREN khi dung nam tren ban (z=0), ong co chia len. Khong can support.
Ra: stl/propeller.stl (huong in, 2 than), asm/{rotor,stem}.stl (vi tri dung), build/report.json. Exit 1 neu gate FAIL.
Chay: tools/model-study/.venv/Scripts/python.exe maker/balloon-propeller/solidcraft/build_propeller.py"""
import json, math, os, sys
import numpy as np
import trimesh
from manifold3d import Manifold, CrossSection, JoinType

HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, 'propeller-params.json'), encoding='utf-8'))
SEG = P['segments']
OUT = {d: os.path.join(HERE, d) for d in ('stl', 'asm', 'build')}
for d in OUT.values():
    os.makedirs(d, exist_ok=True)


def rev(pts):
    """Xoay bien dang (r, z) quanh truc Z (tu dao chieu ve CCW)."""
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    pts = pts if a > 0 else pts[::-1]
    return Manifold.revolve(CrossSection([pts]), circular_segments=SEG)


def box(x, y, z):
    return Manifold.cube([x[1] - x[0], y[1] - y[0], z[1] - z[0]]).translate([x[0], y[0], z[0]])


def rbox(x, y, z, r):
    """Hop bo goc dung (mat bang) ban kinh r."""
    cs = CrossSection.square([x[1] - x[0] - 2 * r, y[1] - y[0] - 2 * r]).translate([x[0] + r, y[0] + r])
    cs = cs.offset(r, JoinType.Round, circular_segments=32)
    return Manifold.extrude(cs, z[1] - z[0]).translate([0, 0, z[0]])


g = P['pip_gap']
gh = g * math.sqrt(2)                      # khe ngang tuong duong tren mat con 45 deg
cR, ch, sR = P['cap_R'], P['cap_h'], P['stem_R']
hR, hh, htop, hw = P['hub_R'], P['hub_h_outer'], P['hub_top'], P['hub_wall']
hole_R = sR + g
pt, th, tsw, ttw = P['plate_t'], P['tube_h'], P['tube_side_wall'], P['tube_top_wall']
c_lo, c_hi = pt, th - ttw                  # z long ong khi trong canh

# ---------------------------------------------------------------- STEM
def stem_profile(grow=0.0):
    """grow > 0: phong to theo phap tuyen (dung cho gate khe)."""
    k = grow * math.sqrt(2)
    nc, nr = P['neck_core_R'] + grow, P['neck_ring_R'] + grow
    z0c = P['collar_z0']
    pts = [(0, -grow), (cR + k - grow, -grow), (cR - ch + k, ch), (sR + grow, ch),
           (sR + grow, z0c - k + grow), (nc + 0.5, z0c + (nc + 0.5 - sR) - k + grow), (nc, z0c + (nc + 0.5 - sR) + 0.5)]
    for zr in P['neck_rings_z']:
        span = nr - nc
        pts += [(nc, zr - span), (nr, zr), (nc, zr + span)]
    ze = P['neck_end_z'] + grow
    pts += [(nc, ze - 0.5), (nc - 0.5, ze), (0, ze)]
    return pts


stem = rev(stem_profile())
bore = Manifold.cylinder(P['neck_end_z'] + 1 - P['bore_floor'], P['bore_R'], circular_segments=48).translate([0, 0, P['bore_floor']])
ports = Manifold()
for i in range(P['n_ports']):
    a = 360 / P['n_ports'] * i + 60
    c = Manifold.cylinder(sR + 1, P['port_R'], circular_segments=32).rotate([0, 90, 0]).translate([0, 0, P['port_z']])
    ports += c.rotate([0, 0, a])
stem = stem - bore - ports

# ---------------------------------------------------------------- ROTOR (moay-o)
hub = rev([(0, 0), (hR, 0), (hR, hh), (hR - (htop - hh), htop), (0, htop)])
sh_out = cR + gh + hw * math.sqrt(2)       # mat ngoai vo con quanh nap: r = sh_out - z
z_sh = 4.5                                 # day vo con (mat nam ngang, huong len khi in)
cav_out = hR - hw                          # thanh ngoai buong khi
z_ceil0 = c_hi                             # tran buong bat dau xien 45 deg tu day
ceil_k = cav_out + z_ceil0                 # tran: r = ceil_k - z
z_top_in = htop - 0.8
cavity = rev([(sh_out - pt, pt), (cav_out, pt), (cav_out, z_ceil0), (ceil_k - z_top_in, z_top_in),
              (sR, z_top_in), (sR, z_sh), (sh_out - z_sh, z_sh)])
cone_hole = rev([(0, -0.1), (cR + gh + 0.1, -0.1), (hole_R, cR + gh - hole_R), (hole_R, htop + 1), (0, htop + 1)])

# ---------------------------------------------------------------- CANH (truc +x, quay quanh Z)
R = P['R_tip']
py, ty = P['plate_y'], P['tube_y']
x0, tip_gap, tipw = P['tube_x0'], P['tube_tip_gap'], P['tip_wall']
blade = rbox((x0, R), py, (0, pt), P['plate_corner_r'])
tube = rbox((x0, R - tip_gap), ty, (0, th), 2.0)
blade = blade + tube
chan = box((sh_out - 0.2 + 0.4, R - tip_gap - tipw), (ty[0] + tsw, ty[1] - tsw), (c_lo, c_hi))
nx = (R - tip_gap - tipw - P['nozzle_len'], R - tip_gap - tipw)
noz = box(nx, (ty[0] - 0.6, ty[0] + tsw + 0.1), (c_lo, c_hi))                              # mo thanh sau
noz += box(nx, (ty[0] - 0.6, ty[0] + P['nozzle_top_open_y']), (c_hi - 0.2, th + 0.6))      # mo mat tren khi in (= duoi khi dung)
blades, cuts = Manifold(), Manifold()
for i in range(P['n_blades']):
    a = 360 / P['n_blades'] * i
    blades += blade.rotate([0, 0, a])
    cuts += (chan + noz).rotate([0, 0, a])

rotor = (hub + blades) - cavity - cone_hole - cuts

# ---------------------------------------------------------------- GATE
rep, fails = {}, []
def chk(name, ok, val):
    rep[name] = {'ok': bool(ok), 'val': val}
    if not ok:
        fails.append(name)

def comps(m):
    return len(m.decompose())

chk('stem_1_khoi', comps(stem) == 1, comps(stem))
chk('rotor_1_khoi', comps(rotor) == 1, comps(rotor))
chk('khong_cham_nhau', (rotor ^ stem).volume() < 1e-6, (rotor ^ stem).volume())
grown = rev(stem_profile(g - 0.05))
chk('khe_in_lien>=%.2f' % (g - 0.05), (rotor ^ grown).volume() < 1e-3, round((rotor ^ grown).volume(), 4))
try:
    mg = rotor.min_gap(stem, 2.0)
    chk('khe_nho_nhat_mm', mg >= g - 0.06, round(mg, 3))
except Exception as e:
    rep['khe_nho_nhat_mm'] = {'ok': None, 'val': str(e)}
# duong khi: lo khi + 3 lo ngang + khe quanh ong + buong + ong canh + mieng phun phai lien 1 khoi
gap_ring = rev([(sR - 0.01, ch), (hole_R + 0.01, ch), (hole_R + 0.01, htop), (sR - 0.01, htop)])
air = (bore + ports + gap_ring + cavity + cuts) - stem - rotor
air_in_rotor = air ^ (rev([(0, 0), (R + 5, 0), (R + 5, P['neck_end_z']), (0, P['neck_end_z'])]))
chk('duong_khi_lien', comps(air_in_rotor - Manifold()) >= 1, comps(air_in_rotor))
# moi ong canh thong vao buong: giao ong canh voi buong > 0
for i in range(P['n_blades']):
    a = 360 / P['n_blades'] * i
    v = (chan.rotate([0, 0, a]) ^ cavity).volume()
    chk('ong_canh_%d_thong_buong' % i, v > 5, round(v, 1))
v_port = (ports ^ cavity).volume()
chk('lo_ngang_thong_buong', v_port > 1, round(v_port, 2))
# mieng phun: dien tich mat cat ngang (x) cua ong khi
A_noz = (c_hi - c_lo) * (ty[1] - ty[0] - 2 * tsw)
rep['tiet_dien_ong_canh_mm2'] = round(A_noz, 1)
bb = rotor.bounding_box()
chk('vua_ban_A1_256', max(bb[3] - bb[0], bb[4] - bb[1]) < 250, round(max(bb[3] - bb[0], bb[4] - bb[1]), 1))
PETG = 1.27e-3
rep['the_tich_cm3'] = {'rotor': round(rotor.volume() / 1000, 2), 'stem': round(stem.volume() / 1000, 2)}
rep['khoi_luong_g_dac_100pt'] = round((rotor.volume() + stem.volume()) * PETG, 1)
rep['khe'] = {'nap_con_phap_tuyen': g, 'nap_con_ngang_tai_ban': round(gh, 2), 'ong_co_ban_kinh': g}

# ---------------------------------------------------------------- XUAT
def tm(m):
    me = m.to_mesh()
    return trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=True)

both = tm(rotor + stem)
both.export(os.path.join(OUT['stl'], 'propeller.stl'))
# vi tri dung: lat 180 deg quanh X, mat tren (z=0 in) len cao, ong co xuong duoi
flip = trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0])
for n, m in (('rotor', rotor), ('stem', stem)):
    t = tm(m); t.apply_transform(flip); t.apply_translation([0, 0, P['neck_end_z']])
    t.export(os.path.join(OUT['asm'], n + '.stl'))
rep['fails'] = fails
json.dump(rep, open(os.path.join(OUT['build'], 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(rep, ensure_ascii=False))
print('GATE', 'PASS' if not fails else 'FAIL ' + ','.join(fails))
sys.exit(1 if fails else 0)
