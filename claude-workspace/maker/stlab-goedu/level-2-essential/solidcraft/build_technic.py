"""BO CHI TIET TECHNIC IN 3D cap 2 (STLab GoEdu) - lam trong luc cho linh kien (Tuan 2026-12-14).
Khong can linh kien dien: thanh lo, chot bam, truc chu thap, bac chan, banh rang module 1, gach 1xN lo hong.
So rieng: technic-params.json. So luoi/num/ong: level-1-preschool/solidcraft/brick-system.json (brick_lib).

  python build_technic.py --fit   ban in THU khe (in truoc): thanh do lo tron x2, thanh do lo chu thap, 3 chot, 3 truc, banh 12+20, gach 1x4
  python build_technic.py --kit   bo chi tiet v0.1 (so mac dinh - doi theo ket qua ban thu)
  python build_technic.py         ca hai
Moi chi tiet dung o HUONG IN (dat ban o z = 0). Thanh/banh/bac in phang; chot + truc in NAM (lop chay doc truc, ben);
gach lo hong in dung (num len). Khong ve support.
Ra: stl-technic-fit/, stl-technic/ (+ colors.json), technic-fit.sc, technic.sc; asm-technic/ (mau lap de xem/xuat CAD)."""
import json, math, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
L1 = os.path.abspath(os.path.join(HERE, '..', '..', 'level-1-preschool', 'solidcraft'))
sys.path.insert(0, L1)
from brick_lib import load_system, Model, Grid, brick, Checks   # noqa: E402

S = load_system()
P = json.load(open(os.path.join(HERE, 'technic-params.json'), encoding='utf-8'))
PI = P['pitch']; BM, PN, AX, CH, BU, GE, TB = P['beam'], P['pin'], P['axle'], P['cross_hole'], P['bush'], P['gear'], P['tbrick']
BUILD = os.path.join(HERE, 'build')
os.makedirs(BUILD, exist_ok=True)


# ---------------------------------------------------------------- helpers
def poly_extrude(m, tgt, op, pts, origin, xd, yd, dist):
    """Da giac kin ve trong mat (origin, xd, yd), dun dist theo phap tuyen xd x yd."""
    m.A("sketch.create", plane={"origin": list(origin), "x_dir": list(xd), "y_dir": list(yd)})
    m.A("sketch.line", points=[[round(a, 4), round(b, 4)] for a, b in pts], closed=True)
    m.A("sketch.finish")
    p = {"distance": dist}
    p.update({"operation": "new", "body_name": tgt} if op == "new" else {"operation": op, "targets": [tgt]})
    m.A("solid.extrude", **p)


def cross_cut_z(m, B, x, y, z0, z1, d, arm):
    """Lo chu thap doc Z (2 hop cat)."""
    m.box(B, "cut", (x - d / 2, x + d / 2), (y - arm / 2, y + arm / 2), (z0, z1))
    m.box(B, "cut", (x - arm / 2, x + arm / 2), (y - d / 2, y + d / 2), (z0, z1))


def marks(m, B, n, x, y, z_top, step=1.3, along='x'):
    """n cham danh dau O0,8 sau 0,35 tren mat z_top (nhan biet co mau thu)."""
    for i in range(n):
        o = (i - (n - 1) / 2) * step
        cx, cy = (x + o, y) if along == 'x' else (x, y + o)
        m.cyl(B, "cut", 0.8, z_top - 0.35, z_top + 0.1, cx, cy)


def side_marks(m, B, n, x, y_face, z0, z1, step=1.2):
    """n ranh doc rong 0,6 sau 0,4 tren mat ben -Y (y_face) cua thanh, duoi lo."""
    for i in range(n):
        o = (i - (n - 1) / 2) * step
        m.box(B, "cut", (x + o - 0.3, x + o + 0.3), (y_face - 0.1, y_face + 0.4), (z0, z1))


def beam(m, B, n, x0=0.0, y0=0.0, holes=None, cross=()):
    """Thanh 1 x n lo, nam phang (Z = be day). holes: list duong kinh lo tron (mac dinh BM['hole']).
    cross: {idx: (d, arm)} lo chu thap thay lo tron. Tra danh sach x tam lo."""
    w, t, r = BM['w'], BM['t'], BM['w'] / 2
    xs = [x0 + i * PI for i in range(n)]
    m.box(B, "new", (xs[0], xs[-1]), (y0 - r, y0 + r), (0, t))
    for x in (xs[0], xs[-1]):
        m.cyl(B, "join", w, 0, t, x, y0)
    cross = dict(cross)
    for i, x in enumerate(xs):
        if i in cross:
            d, arm = cross[i]
            cross_cut_z(m, B, x, y0, -0.1, t + 0.1, d, arm)
        else:
            d = holes[i] if holes else BM['hole']
            m.cyl(B, "cut", d, -0.1, t + 0.1, x, y0)
            m.cyl(B, "cut", BM['cb_d'], -0.1, BM['cb_depth'], x, y0)
            m.cyl(B, "cut", BM['cb_d'], t - BM['cb_depth'], t + 0.1, x, y0)
    return xs


def pin(m, B, x0=0.0, y0=0.0, d=None):
    """Chot bam 2 dau, NAM doc X, 2 mat phang z 0 / flat_t (lop chay doc chot). Khe xe doc Z o 2 dau -> 2 ngon bop theo Y."""
    d = d or PN['d']; L, ft = PN['len'], PN['flat_t']; zc = ft / 2; h = L / 2
    m.A("solid.cylinder", diameter=d, height=L, base=[x0 - h, y0, zc], axis="X", operation="new", body_name=B)
    m.A("solid.cylinder", diameter=PN['collar_d'], height=PN['collar_len'], base=[x0 - PN['collar_len'] / 2, y0, zc], axis="X", operation="join", targets=[B])
    for s in (-1, 1):
        a, b = PN['barb_x0'], PN['barb_x1']
        m.A("solid.cylinder", diameter=PN['barb_d'], height=b - a, base=[x0 + s * (a if s > 0 else b), y0, zc], axis="X", operation="join", targets=[B])
        m.A("solid.cone", radius=PN['barb_d'] / 2, top_radius=d / 2, height=h - b, base=[x0 + s * b, y0, zc], axis=[s, 0, 0], operation="join", targets=[B])
    big = max(PN['barb_d'], PN['collar_d']) / 2 + 0.5
    m.box(B, "cut", (x0 - h - 1, x0 + h + 1), (y0 - big, y0 + big), (-big, 0))          # mat phang day
    m.box(B, "cut", (x0 - h - 1, x0 + h + 1), (y0 - big, y0 + big), (ft, ft + big))       # mat phang tren
    sw = PN['slot_w']
    for s in (-1, 1):                                                                     # khe xe: dau tron O slot_w + hop toi mut
        xa = x0 + s * PN['slot_x0']
        m.box(B, "cut", sorted((xa, x0 + s * (h + 1))), (y0 - sw / 2, y0 + sw / 2), (-0.1, ft + 0.1))
        m.cyl(B, "cut", sw, -0.1, ft + 0.1, xa, y0)
    return dict(zc=zc)


def axle(m, B, n, x0=0.0, y0=0.0, d=None):
    """Truc chu thap dai n*8 - 0,2, NAM doc X; 1 canh dung (cham ban rong 'arm'), canh ngang o giua."""
    d = d or AX['d']; a = AX['arm']; L = n * PI - 0.2
    m.box(B, "new", (x0 - L / 2, x0 + L / 2), (y0 - a / 2, y0 + a / 2), (0, d))
    m.box(B, "join", (x0 - L / 2, x0 + L / 2), (y0 - d / 2, y0 + d / 2), (d / 2 - a / 2, d / 2 + a / 2))
    return L


def bush(m, B, x0=0.0, y0=0.0):
    m.cyl(B, "new", BU['d'], 0, BU['t'], x0, y0)
    cross_cut_z(m, B, x0, y0, -0.1, BU['t'] + 0.1, CH['d'], CH['arm'])


def involute_gear_pts(z, mod, pa_deg, backlash, n_flank=8):
    """Bien dang rang tham khai (khong dich bien dang), tru khe rang 'backlash' (tong) tai vong chia."""
    pa = math.radians(pa_deg)
    rp = z * mod / 2; rb = rp * math.cos(pa); ra = rp + mod; rf = rp - 1.25 * mod
    inv = lambda al: math.tan(al) - al
    s = math.pi * mod / 2 - backlash                      # day rang tai vong chia
    psi = s / (2 * rp)                                    # nua goc day rang
    r0 = max(rb, rf)

    def theta(r):
        al = math.acos(min(1.0, rb / r))
        return psi + inv(pa) - inv(al)
    rs = [r0 + (ra - r0) * i / n_flank for i in range(n_flank + 1)]
    pts = []
    for k in range(z):
        c = 2 * math.pi * k / z
        flank1 = [(r, c - theta(r)) for r in rs]
        flank2 = [(r, c + theta(r)) for r in reversed(rs)]
        if rf < r0:
            flank1 = [(rf, c - theta(r0))] + flank1
            flank2 = flank2 + [(rf, c + theta(r0))]
        for r, t in flank1 + flank2:
            pts.append((r * math.cos(t), r * math.sin(t)))
    return pts, dict(rp=rp, ra=ra, rf=rf, rb=rb)


def gear(m, B, z, x0=0.0, y0=0.0):
    pts, g = involute_gear_pts(z, GE['module'], GE['pa_deg'], GE['backlash'])
    poly_extrude(m, B, "new", [(x0 + a, y0 + b) for a, b in pts], (0, 0, 0), (1, 0, 0), (0, 1, 0), GE['t'])
    cross_cut_z(m, B, x0, y0, -0.1, GE['t'] + 0.1, CH['d'], CH['arm'])
    if z >= 30:                                           # 4 lo chot cach tam 8 (= 1 buoc luoi): tay quay / giam nhua
        for i in range(4):
            a = i * math.pi / 2
            m.cyl(B, "cut", BM['hole'], -0.1, GE['t'] + 0.1, x0 + PI * math.cos(a), y0 + PI * math.sin(a))
    return g


def tt_adapter(m, B, x0=0.0, y0=0.0):
    """Dau noi truc motor vang TT (double-D, ep) -> lo chu thap. In dung: mieng double-D o day (z 0), lo chu thap o tren."""
    A = P['tt_adapter']; r = A['dd_d'] / 2; f = A['dd_flat'] / 2
    m.cyl(B, "new", A['d'], 0, A['h'], x0, y0)
    a0 = math.asin(f / r)                                  # cung tron giua 2 mat phang x = +-f
    pts = [(x0 + r * math.sin(a), y0 + r * math.cos(a)) for a in [-a0 + 2 * a0 * i / 8 for i in range(9)]]
    pts += [(x0 - r * math.sin(a), y0 - r * math.cos(a)) for a in [-a0 + 2 * a0 * i / 8 for i in range(9)]]
    poly_extrude(m, B, "cut", pts, (0, 0, -0.1), (1, 0, 0), (0, 1, 0), A['dd_depth'] + 0.1)
    cross_cut_z(m, B, x0, y0, A['h'] - A['cross_depth'], A['h'] + 0.1, CH['d'], CH['arm'])


def tbrick(m, B, n, x0=0.0, y0=0.0):
    """Gach 1 x n num (doc Y), cao 3 tam, n-1 lo hong xuyen X giua 2 num. Than dac tren vay; lo giot nuoc cat dinh (in dung)."""
    from brick_lib import add_skirt, add_studs
    g = Grid(S, 1, n)
    H = TB['plates'] * S['grid']['plate_h']; sk = S['skirt']['block_h']
    m2 = Model()                                          # dung o goc roi doi: brick_lib dung o tam -> them offset bang move
    m2.box(B, "new", (-g.hx, g.hx), (-g.hy, g.hy), (sk, H))
    add_skirt(m2, B, g, S, sk)
    add_studs(m2, B, g, S, H)
    zc, r = TB['hole_z'], BM['hole'] / 2
    for i in range(n - 1):
        yc = g.sy[i] + PI / 2
        tip = zc + r + 0.3                                # giot nuoc 45 do, cat dinh (cau ngan khi in dung)
        k45 = r * math.sqrt(2) - (tip - zc)               # nua be rong mat cat dinh
        pts = [(yc + r * math.cos(math.radians(a)), zc + r * math.sin(math.radians(a))) for a in range(135, 406, 15)]
        pts += [(yc + k45, tip), (yc - k45, tip)]
        poly_extrude(m2, B, "cut", pts, (-g.hx - 0.1, 0, 0), (0, 1, 0), (0, 0, 1), 2 * g.hx + 0.2)
        for xf in (-g.hx - 0.1, g.hx - BM['cb_depth']):
            m2.A("solid.cylinder", diameter=BM['cb_d'], height=BM['cb_depth'] + 0.1, base=[xf, yc, zc], axis="X", operation="cut", targets=[B])
    if x0 or y0:
        m2.A("solid.move", bodies=[B], vector=[x0, y0, 0])
    m.cmds += m2.cmds
    return dict(H=H, g=g)


# ---------------------------------------------------------------- kiem so (giai tich)
def checks_common(k):
    hole = BM['hole']
    k.ge('chot: khe than-lo (0,32 da chay)', hole - PN['d'], 0.30)
    k.ge('chot: nganh to hon lo (bam)', PN['barb_d'] - hole, 0.5)
    k.le('chot: nganh lot qua bac khi bop', (PN['barb_d'] - hole) - (PN['slot_w'] - 0.6), 0.0)
    k.ge('chot: ngon day >= 0,9 (2 duong in)', (PN['d'] - PN['slot_w']) / 2, 0.9)
    k.ge('chot: nganh nam trong bac mat xa (x0 > mat - bac)', PN['barb_x0'] - (PI - 0.1 - BM['cb_depth']), 0.0)
    k.le('chot: mut chot khong lo ra khoi mat thanh', PN['len'] / 2 - (PI - 0.1), 0.0)
    k.le('chot: go giua vua 2 bac + khe 0,2', PN['collar_len'], 2 * BM['cb_depth'] + 0.2)
    k.ge('chot: go giua nho hon bac', BM['cb_d'] - PN['collar_d'], 0.3)
    k.ge('truc: khe trong lo tron', hole - AX['d'], 0.30)
    k.ge('truc: lo chu thap = truc + 0,2 (dai)', CH['d'] - AX['d'], 0.2)
    k.ge('truc: lo chu thap = truc + 0,2 (canh)', CH['arm'] - AX['arm'], 0.2)
    k.ge('thanh: vach giua 2 bac', PI - BM['cb_d'], 1.6)
    k.ge('thanh: vanh quanh lo chu thap', BM['w'] - CH['d'], 2.0)
    k.ge('bac: vanh quanh lo chu thap', (BU['d'] - CH['d']) / 2, 1.2)
    A = P['tt_adapter']
    k.ge('dau noi TT: vach quanh double-D', (A['d'] - A['dd_d']) / 2, 2.0)
    k.ge('dau noi TT: vach quanh chu thap', (A['d'] - CH['d']) / 2, 2.0)
    k.ge('dau noi TT: san giua 2 lo', A['h'] - A['cross_depth'] - A['dd_depth'], 0.8)
    k.ge('gach lo: day lo tren vay', TB['hole_z'] - hole / 2 - S['skirt']['block_h'], 0.5)
    k.le('gach lo: bac khong cham noc', TB['hole_z'] + BM['cb_d'] / 2, TB['plates'] * S['grid']['plate_h'] - 0.6)
    for za, zb in ((12, 20), (12, 36), (20, 36)):
        cd = (za + zb) * GE['module'] / 2
        if abs(cd / PI - round(cd / PI)) < 1e-6:
            k.ge('banh %d+%d: tam truc %.0f = %d lo' % (za, zb, cd, round(cd / PI)), cd, PI)
    _, g36 = involute_gear_pts(36, GE['module'], GE['pa_deg'], GE['backlash'])
    k.ge('banh 36: vanh giua lo r8 va chan rang', g36['rf'] - (PI + hole / 2), 1.2)
    k.ge('banh 36: vanh giua lo r8 va lo chu thap', PI - hole / 2 - CH['d'] / 2 * math.sqrt(2) / 2 - CH['arm'] / 2, 1.2)


def run(m, name, bodies, outdir, colors, copies=None):
    os.makedirs(outdir, exist_ok=True)
    for f in os.listdir(outdir):
        if f.endswith('.stl'):
            os.remove(os.path.join(outdir, f))
    for b in bodies:
        m.export(b, os.path.join(outdir, b.replace('_', '-') + '.stl'))
    res = m.run(os.path.join(BUILD, name + '.json'), os.path.join(HERE, name + '.sc'), os.path.join(BUILD, name + '-result.json'))
    cmap = {}
    for b in bodies:
        f = b.replace('_', '-') + '.stl'
        cmap[f] = colors[b]
        for i in range(2, (copies or {}).get(b, 1) + 1):          # ban sao: slicer xep (file rieng de yaml liet ke)
            fc = f[:-4] + '-%02d.stl' % i
            shutil.copy(os.path.join(outdir, f), os.path.join(outdir, fc))
            cmap[fc] = colors[b]
    json.dump(cmap, open(os.path.join(outdir, 'colors.json'), 'w'), indent=1)
    return res


def build_fit():
    m, k, F, C = Model(), Checks(), P['fit'], P['colors']['fit']
    bodies, y = [], 0.0
    for j in (1, 2):                                               # 2 thanh do lo tron (chot noi 2 thanh cung co)
        B = 'fit_holes_%d' % j
        xs = beam(m, B, len(F['holes']), 0, y, holes=F['holes'])
        for i, x in enumerate(xs):
            side_marks(m, B, i + 1, x, y - BM['w'] / 2, 0.8, BM['t'] - 0.8)
        bodies.append(B); y += 12
    B = 'fit_cross'                                                # thanh do lo chu thap
    xs = beam(m, B, len(F['cross_holes']), 0, y, cross={i: tuple(v) for i, v in enumerate(F['cross_holes'])})
    for i, x in enumerate(xs):
        side_marks(m, B, i + 1, x, y - BM['w'] / 2, 0.8, BM['t'] - 0.8)
    bodies.append(B); y += 12
    for i, d in enumerate(F['pins']):
        B = 'fit_pin_%d' % (i + 1)
        pin(m, B, 40 + i * 0, y + i * 8, d=d)
        marks(m, B, i + 1, 40 - 4.0, y + i * 8, PN['flat_t'], step=1.0, along='y')
        bodies.append(B)
    for i, d in enumerate(F['axles']):
        B = 'fit_axle_%d' % (i + 1)
        axle(m, B, 3, 0, y + i * 8, d=d)
        for q in range(i + 1):                                     # khia ngang tren canh dung: so khia = co
            xq = -9 + q * 1.5
            m.box(B, "cut", (xq - 0.3, xq + 0.3), (y + i * 8 - AX['arm'], y + i * 8 + AX['arm']), (d - 0.4, d + 0.1))
        bodies.append(B)
    y += 3 * 8 + 6
    gear(m, 'fit_gear_12', 12, 0, y); gear(m, 'fit_gear_20', 20, 20, y)
    bodies += ['fit_gear_12', 'fit_gear_20']
    tbrick(m, 'fit_tbrick_4', 4, 45, y)
    bodies.append('fit_tbrick_4')
    tt_adapter(m, 'fit_tt_adapter', 60, y)
    bodies.append('fit_tt_adapter')
    checks_common(k)
    res = run(m, 'technic-fit', bodies, os.path.join(HERE, 'stl-technic-fit'), {b: C for b in bodies})
    nf = k.report(res)
    print('TECHNIC-FIT %s (%d loi) %d mau thu' % ('PASS' if nf == 0 else 'FAIL', nf, len(bodies)))
    return nf


def build_kit():
    m, k, K, C = Model(), Checks(), P['kit'], P['colors']
    bodies, col, copies, y = [], {}, {}, 0.0
    for n in K['beams']:
        B = 'beam_%d' % n
        beam(m, B, n, 0, y); bodies.append(B); col[B] = C['beam']; copies[B] = K['beam_count'][str(n)]; y += 10
    for n in K['beam_cross_end']:
        B = 'beam_%d_cross' % n
        beam(m, B, n, 0, y, cross={0: (CH['d'], CH['arm']), n - 1: (CH['d'], CH['arm'])})
        bodies.append(B); col[B] = C['beam']; copies[B] = 2; y += 10
    for n, c in K['axles'].items():
        B = 'axle_%s' % n
        axle(m, B, int(n), 0, y); bodies.append(B); col[B] = C['pin']; copies[B] = c; y += 8
    B = 'pin_2'; pin(m, B, 0, y); bodies.append(B); col[B] = C['pin']; copies[B] = K['pins']; y += 8
    B = 'bush'; bush(m, B, 0, y); bodies.append(B); col[B] = C['pin']; copies[B] = K['bushes']
    B = 'tt_adapter'; tt_adapter(m, B, 14, y); bodies.append(B); col[B] = C['pin']; copies[B] = K['tt_adapters']; y += 12
    x = 0.0
    for z, c in K['gears'].items():
        B = 'gear_%s' % z
        g = gear(m, B, int(z), x, y + 20); bodies.append(B); col[B] = C['gear']; copies[B] = c; x += 2 * g['ra'] + 4
    y += 45
    for n, c in K['tbricks'].items():
        B = 'tbrick_1x%s' % n
        tbrick(m, B, int(n), 0 + 12 * len([b for b in bodies if b.startswith('tbrick')]), y)
        bodies.append(B); col[B] = C["beam"]; copies[B] = c
    checks_common(k)
    res = run(m, 'technic', bodies, os.path.join(HERE, 'stl-technic'), col, copies)
    nf = k.report(res)
    print('TECHNIC-KIT %s (%d loi) %d loai, %d chi tiet' % ('PASS' if nf == 0 else 'FAIL', nf, len(bodies), sum(copies.values())))
    return nf


if __name__ == '__main__':
    a = sys.argv[1:]
    nf = 0
    if '--kit' not in a:
        nf += build_fit()
    if '--fit' not in a:
        nf += build_kit()
    sys.exit(1 if nf else 0)
