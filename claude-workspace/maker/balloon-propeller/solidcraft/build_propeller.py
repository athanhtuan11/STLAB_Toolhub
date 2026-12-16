"""Canh quat bong bay v0.2 (2026-12-16, Tuan chon huong A) - 1 KHOI LIEN: moay-o + 3 canh + ong co, bong quay cung rotor.
v0.1 (2026-12-15, khop quay in lien stem/rotor) khong quay: ro khi qua khe o ~39 mm2 + voi phun xuong nhieu hon ra sau
(docs/research-dong-luc-hoc-va-khop-bong.md). v0.1 con trong git (5e8f5da).
Duong khi: bong -> lo ong co O13 -> buong khi trong moay-o -> 3 ong hop trong canh (4,8 x 2,4) -> voi gan dau canh
(khe thanh sau = tiep tuyen + khe mat duoi = cheo xuong ~23 deg). Tiet dien giam dan: lo co > 3 ong canh > 3 voi.
Ong co: loi O20, 1 go ngach O24 (doc dau vao, mat trong 45 deg in duoc) + ranh day thun O17 phia sau go.
HUONG IN = up nguoc: mat TREN khi dung nam tren ban (z=0), ong co chia len. Khong can support.
Ra: stl/propeller.stl (huong in), asm/rotor.stl (vi tri dung), build/report.json. Exit 1 neu gate FAIL.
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


hR, hh, htop, hw = P['hub_R'], P['hub_h_outer'], P['hub_top'], P['hub_wall']
pt, th, tsw, ttw = P['plate_t'], P['tube_h'], P['tube_side_wall'], P['tube_top_wall']
c_lo, c_hi = pt, th - ttw                  # z long ong khi trong canh
nc, ng, nb, bR = P['neck_core_R'], P['neck_groove_R'], P['neck_barb_R'], P['bore_R']
NZ = P['neck_z']

# ---------------------------------------------------------------- MOAY-O + ONG CO (1 bien dang xoay)
z_sh = hh + (hR - nc)                      # vai 45 deg cua moay-o gap loi co
zg0, zg1 = htop + NZ['groove'][0], htop + NZ['groove'][1]
zb_in, (zc0, zc1) = htop + NZ['barb_in'], (htop + NZ['barb_crest'][0], htop + NZ['barb_crest'][1])
z_ramp, z_end = htop + NZ['ramp_end'], htop + NZ['end']
body_pts = [(0, 0), (hR, 0), (hR, hh), (nc, z_sh),
            (nc, zg0), (ng, zg0 + (nc - ng)), (ng, zg1), (nc, zg1 + (nc - ng)),     # ranh day thun: 2 mep 45 deg (in duoc)
            (nc, zb_in), (nb, zb_in + (nb - nc)),                                   # mat trong go ngach 45 deg
            (nb, zc1), (nc, z_ramp),                                                 # doc dau vao
            (nc, z_end - 0.5), (nc - 0.5, z_end), (0, z_end)]
hub = rev(body_pts)

cav_out = hR - hw                          # thanh ngoai buong khi
ceil_k = cav_out + c_hi                    # tran buong xien 45 deg: r = ceil_k - z (in duoc)
z_cav_top = ceil_k - bR
cavity = rev([(0, pt), (cav_out, pt), (cav_out, c_hi), (bR, z_cav_top), (0, z_cav_top)])
bore = Manifold.cylinder(z_end + 1 - (z_cav_top - 0.5), bR, circular_segments=64).translate([0, 0, z_cav_top - 0.5])

# ---------------------------------------------------------------- CANH (truc +x, quay quanh Z)
R = P['R_tip']
py, ty = P['plate_y'], P['tube_y']
x0, tip_gap, tipw = P['tube_x0'], P['tube_tip_gap'], P['tip_wall']
blade = rbox((x0, R), py, (0, pt), P['plate_corner_r']) + rbox((x0, R - tip_gap), ty, (0, th), 2.0)
x_end = R - tip_gap - tipw
chan = box((cav_out - 4.0, x_end), (ty[0] + tsw, ty[1] - tsw), (c_lo, c_hi))
nx = (x_end - P['nozzle_x'], x_end)
noz = box(nx, (ty[0] - 0.6, ty[0] + tsw + 0.3), (c_lo, c_hi))                               # khe thanh sau: tiep tuyen
noz += box(nx, (ty[0] - 0.6, ty[0] + tsw + P['nozzle_down_y']), (c_hi - 0.01, th + 0.6))    # khe mat tren khi in = duoi khi dung
blades, chans, nozs = Manifold(), Manifold(), Manifold()
for i in range(P['n_blades']):
    a = 360 / P['n_blades'] * i
    blades += blade.rotate([0, 0, a])
    chans += chan.rotate([0, 0, a])
    nozs += noz.rotate([0, 0, a])

rotor = (hub + blades) - cavity - bore - chans - nozs

# ---------------------------------------------------------------- GATE
rep, fails = {}, []
def chk(name, ok, val):
    rep[name] = {'ok': bool(ok), 'val': val}
    if not ok:
        fails.append(name)

ncomp = len(rotor.decompose())
chk('rotor_1_khoi', ncomp == 1, ncomp)
air = bore + cavity + chans + nozs
chk('duong_khi_lien_1_khoang', len(air.decompose()) == 1, len(air.decompose()))
for i in range(P['n_blades']):
    a = 360 / P['n_blades'] * i
    v = (chan.rotate([0, 0, a]) ^ cavity).volume()
    chk('ong_canh_%d_thong_buong' % i, v > 5, round(v, 1))
    vn = (noz.rotate([0, 0, a]) ^ chan.rotate([0, 0, a])).volume()
    chk('voi_%d_thong_ong' % i, vn > 0.5, round(vn, 2))
v_b = (bore ^ cavity).volume()
chk('lo_co_thong_buong', v_b > 5, round(v_b, 1))
# voi mo ra ngoai: phan khe voi nam ngoai than (khong bi bit)
out_v = (nozs - (hub + blades)).volume()
chk('voi_mo_ra_ngoai', out_v > 1, round(out_v, 2))
A_bore = math.pi * bR ** 2
A_tube = P['n_blades'] * (c_hi - c_lo) * (ty[1] - ty[0] - 2 * tsw)
A_noz_side = P['nozzle_x'] * (c_hi - c_lo)
A_noz_down = P['nozzle_x'] * P['nozzle_down_y']
A_noz = P['n_blades'] * (A_noz_side + A_noz_down)
rep['tiet_dien_mm2'] = {'lo_co': round(A_bore, 1), '3_ong_canh': round(A_tube, 1), '3_voi': round(A_noz, 1),
                        'voi_goc_cheo_xuong_deg': round(math.degrees(math.atan2(A_noz_down, A_noz_side)), 1)}
chk('tiet_dien_giam_dan (co > ong > voi)', A_bore > A_tube > A_noz, rep['tiet_dien_mm2'])
chk('voi_cheo_xuong_15_30_deg', 15 <= rep['tiet_dien_mm2']['voi_goc_cheo_xuong_deg'] <= 30, rep['tiet_dien_mm2']['voi_goc_cheo_xuong_deg'])
chk('vach_ong_co_tai_ranh>=1.5', ng - bR >= 1.5, round(ng - bR, 2))
chk('vach_tran_buong>=1.2 (phap tuyen)', ((hR + hh) - ceil_k) / math.sqrt(2) >= 1.2, round(((hR + hh) - ceil_k) / math.sqrt(2), 2))
chk('go_ngach_cao_hon_loi', nb - nc >= 1.5, nb - nc)
chk('doc_dau_vao_thoai (<= 30 deg)', math.degrees(math.atan2(nb - nc, z_ramp - zc1)) <= 30,
    round(math.degrees(math.atan2(nb - nc, z_ramp - zc1)), 1))
bb = rotor.bounding_box()
chk('vua_ban_A1_256', max(bb[3] - bb[0], bb[4] - bb[1]) < 250, round(max(bb[3] - bb[0], bb[4] - bb[1]), 1))
PETG = 1.27e-3
rep['the_tich_cm3'] = round(rotor.volume() / 1000, 2)
rep['khoi_luong_g_dac_100pt'] = round(rotor.volume() * PETG, 1)
rep['ong_co'] = {'loi': 2 * nc, 'go_ngach': 2 * nb, 'ranh_day_thun': 2 * ng, 'lo_khi': 2 * bR, 'dai_tu_dinh_moay_o': NZ['end']}

# ---------------------------------------------------------------- XUAT
def tm(m):
    me = m.to_mesh()
    return trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=True)

tm(rotor).export(os.path.join(OUT['stl'], 'propeller.stl'))
# vi tri dung: lat 180 deg quanh X, mat tren (z=0 in) len cao, ong co xuong duoi
flip = trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0])
t = tm(rotor); t.apply_transform(flip); t.apply_translation([0, 0, z_end])
t.export(os.path.join(OUT['asm'], 'rotor.stl'))
rep['fails'] = fails
json.dump(rep, open(os.path.join(OUT['build'], 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(rep, ensure_ascii=False))
print('GATE', 'PASS' if not fails else 'FAIL ' + ','.join(fails))
sys.exit(1 if fails else 0)
