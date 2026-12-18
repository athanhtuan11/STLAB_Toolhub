"""brick_lib - thu vien dung hinh he gach STLab (SolidCraft CLI). So chung: brick-system.json (MOT nguon).
Dung cho: gach/tam co ban (build_bricks.py), khoi dien tu (build_light_block.py, ...). Skill: stlab-brick-block.

Quy uoc toa do: tam khoi o goc XY, z = 0 la mat duoi (mep vay), -Y la MAT TRUOC (mat co jack RJ45).
Moi chi tiet gom cac buoc nho (box/cylinder join/cut) -> doi so trong brick-system.json la moi chi tiet doi theo.

Ham chinh:
  Grid(S, nx, ny)                       -> vi tri num / ong / nua canh ngoai
  Model()                               -> gom lenh SolidCraft, box/cyl/frame, copy, export, run (tu gop tru/hop: coalesce)
  --fast (argv)                         -> SolidCraft --validation off (vong sua; phat hanh chay khong co --fast)
  add_skirt(m, B, g, S, h, bore=..)     -> vach vay 1,2 + gan + ong (kep num khoi duoi)
  add_studs(m, B, g, S, z, skip=..)     -> num tren mat z
  brick(m, name, g, S, plates)          -> gach/tam thuong (vach 1,2, noc 1,0, ong + gan full chieu cao)
  block_body(m, B, g, S, plates, ...)   -> than khoi dien tu: vay + san + vach 2,0 + go + tru vit day
  block_cap(m, name, g, S, ctx, z0,...) -> nap khoi: ranh + num + lo tu ren + khoet tuy chon
  rj45_pocket(m, B, ctx, S)             -> o dinh vi mach RJ45 + khe U mat truoc
  Checks                                -> kiem hinh hoc giai tich (PASS/FAIL co so)
"""
import json, os, subprocess, sys

try:                                    # contains() chia lo 500 diem: luoi nhieu tam giac xin vai GB/lan -> vuot gioi han 90 % RAM (Tuan 2026-12-12)
    import numpy as _np, trimesh as _tm
    if not getattr(_tm.Trimesh.contains, '_batched', False):
        _orig_contains = _tm.Trimesh.contains
        def _contains(self, points, step=500):
            pts = _np.asanyarray(points, dtype=float).reshape(-1, 3)
            if len(pts) <= step:
                return _orig_contains(self, pts)
            return _np.concatenate([_orig_contains(self, pts[i:i + step]) for i in range(0, len(pts), step)])
        _contains._batched = True
        _tm.Trimesh.contains = _contains
except ImportError:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = os.environ.get('SOLIDCRAFT_CLI', r'C:\Program Files\SolidCraft\solidcraft-cli.exe')


FAST = '--fast' in sys.argv          # vong sua: --validation off (2026-12-18). Ban phat hanh / bao Tuan: chay KHONG co --fast
GAP = 0.01                            # mm: 2 hinh trong 1 sketch phai cach nhau it nhat GAP (cham/long nhau -> sai hoac loi SMLib)


def _shape(c):
    """Lenh gop duoc -> (key, hinh 2D, hop bao); None neu khong. key = (than, op, z0, cao)."""
    p = c['params']
    t = p.get('targets') or []
    if p.get('operation') not in ('join', 'cut') or len(t) != 1:
        return None
    if c['command'] == 'solid.cylinder' and set(p) <= {'diameter', 'height', 'base', 'axis', 'operation', 'targets'} \
            and p.get('axis', 'Z') == 'Z' and p['height'] > 0 and p['diameter'] > 0:
        x, y, z = p['base']
        r = p['diameter'] / 2
        return (t[0], p['operation'], round(z, 6), round(p['height'], 6)), ('c', x, y, p['diameter']), (x - r, x + r, y - r, y + r)
    if c['command'] == 'solid.box' and set(p) <= {'corner', 'length', 'width', 'height', 'operation', 'targets'} \
            and min(p['length'], p['width'], p['height']) > 0:
        x, y, z = p['corner']
        x1, y1 = x + p['length'], y + p['width']
        return (t[0], p['operation'], round(z, 6), round(p['height'], 6)), ('r', x, y, x1, y1), (x, x1, y, y1)
    return None


def _apart(a, b):
    return a[1] + GAP <= b[0] or b[1] + GAP <= a[0] or a[3] + GAP <= b[2] or b[3] + GAP <= a[2]


def coalesce(cmds):
    """Gop tru/hop join|cut cung than + cung (z0, cao) thanh 1 sketch + 1 extrude (2026-12-18, do: hub 118 -> 48 s).
    Boolean tren cung 1 than cham dan theo so lenh (O(N^2)): gop N lenh thanh 1 bo gan het chi phi do.
    Giu nguyen nghia: chi gop trong 1 DOT lenh cung loai (join hoac cut) lien tiep tren than do - phep hop/tru giao hoan
    trong dot; lenh khac (new_body, sketch, export, move...) cat dot. Hinh cham/long nhau (hop bao cach < GAP) tach sang
    sketch khac (SolidCraft: long nhau -> thanh lo, cham canh -> loi SMLib; da thu). Hinh le giu lenh goc.
    Tat: bien moi truong STLAB_NO_COALESCE=1."""
    out, pend, n = [], {}, [0]

    def flush(t):
        op, items = pend.pop(t)
        groups = {}
        for key, geom, bb, c in items:
            groups.setdefault(key, []).append((geom, bb, c))
        for key, lst in groups.items():
            classes = []
            for it in lst:                                  # chia lop: trong 1 lop moi cap hop bao tach roi
                for cl in classes:
                    if all(_apart(it[1], o[1]) for o in cl):
                        cl.append(it)
                        break
                else:
                    classes.append([it])
            for cl in classes:
                if len(cl) < 2:
                    out.append(cl[0][2])
                    continue
                n[0] += 1
                nm = '_grp%d' % n[0]
                out.append({"command": "sketch.create", "params": {"plane": "XY", "offset": key[2], "name": nm}})
                for g, _, _ in cl:
                    if g[0] == 'c':
                        out.append({"command": "sketch.circle.center", "params": {"center": [g[1], g[2]], "diameter": g[3]}})
                    else:
                        out.append({"command": "sketch.rectangle.two_point", "params": {"p0": [g[1], g[2]], "p1": [g[3], g[4]]}})
                out.append({"command": "sketch.finish", "params": {}})
                out.append({"command": "solid.extrude", "params": {"sketch": nm, "distance": key[3], "operation": op, "targets": [t]}})

    for c in cmds:
        s = _shape(c)
        if s is None:
            for t in list(pend):
                flush(t)
            out.append(c)
            continue
        key, geom, bb = s
        if key[0] in pend and pend[key[0]][0] != key[1]:
            flush(key[0])
        pend.setdefault(key[0], (key[1], []))[1].append((key, geom, bb, c))
    for t in list(pend):
        flush(t)
    return out


def load_system(path=None):
    return json.load(open(path or os.path.join(HERE, 'brick-system.json'), encoding='utf-8'))


class Grid:
    def __init__(self, S, nx, ny):
        p = S['grid']['pitch']
        self.nx, self.ny, self.p = nx, ny, p
        self.hx = nx * p / 2 - S['grid']['play']          # nua canh ngoai X
        self.hy = ny * p / 2 - S['grid']['play']
        self.sx = [(-(nx - 1) / 2 + i) * p for i in range(nx)]       # tam num
        self.sy = [(-(ny - 1) / 2 + i) * p for i in range(ny)]
        self.tx = [(-(nx - 2) / 2 + i) * p for i in range(nx - 1)]   # tam ong (giua 4 num)
        self.ty = [(-(ny - 2) / 2 + i) * p for i in range(ny - 1)]

    def tubes(self):
        return [(x, y) for x in self.tx for y in self.ty]


class Model:
    def __init__(self):
        self.cmds = []

    def A(self, c, **p):
        self.cmds.append({"command": c, "params": p})

    @staticmethod
    def _op(op, tgt):
        return {"operation": "new_body", "body_name": tgt} if op == "new" else {"operation": op, "targets": [tgt]}

    def box(self, tgt, op, x, y, z):
        (x0, x1), (y0, y1), (z0, z1) = sorted(x), sorted(y), sorted(z)
        self.A("solid.box", corner=[x0, y0, z0], length=x1 - x0, width=y1 - y0, height=z1 - z0, **self._op(op, tgt))

    def cyl(self, tgt, op, d, z0, z1, x, y):
        self.A("solid.cylinder", diameter=d, height=z1 - z0, base=[x, y, z0], axis="Z", **self._op(op, tgt))

    def frame(self, tgt, op, ix, iy, ox, oy, z0, z1, gap_front=None):
        """Khung chu nhat giua nua canh trong (ix, iy) va ngoai (ox, oy). gap_front=(x0,x1): bo doan mat truoc."""
        self.box(tgt, op, (-ox, ox), (iy, oy), (z0, z1))
        self.box(tgt, op, (-ox, -ix), (-oy, oy), (z0, z1))
        self.box(tgt, op, (ix, ox), (-oy, oy), (z0, z1))
        gaps = [] if not gap_front else ([gap_front] if not isinstance(gap_front[0], (tuple, list)) else sorted(gap_front))
        x = -ox                                                     # gap_front: (x0,x1) hoac danh sach [(x0,x1), ...]
        for g0, g1 in gaps:
            if g0 > x:
                self.box(tgt, op, (x, g0), (-oy, -iy), (z0, z1))
            x = max(x, g1)
        if x < ox:
            self.box(tgt, op, (x, ox), (-oy, -iy), (z0, z1))

    def export(self, body, path):
        self.A("file.export_stl", path=path.replace(os.sep, '/'), bodies=[body], quality="fine")

    def copy(self, src, dst, dx=0.0, dy=0.0, dz=0.0):
        """Ban sao than da dung, dich (dx, dy, dz) - 1 lenh solid.move thay vi dung lai ca chuoi (vd. nap o vi tri lap)."""
        self.A("solid.move", bodies=[src], translate=[dx, dy, dz], copy=True, body_name=dst)

    def run(self, json_path, sc_path, result_path, validation=None):
        """validation: None -> 'off' neu chay voi --fast, con lai 'each_feature' (mac dinh SolidCraft)."""
        self.A("inspect.measure")
        cmds = self.cmds if os.environ.get('STLAB_NO_COALESCE') else coalesce(self.cmds)
        json.dump({"commands": cmds}, open(json_path, 'w'))
        v = validation or ('off' if FAST else 'each_feature')
        r = subprocess.run([CLI, 'run', json_path, '--save', sc_path, '--results', '--json-out', result_path, '--quiet',
                            '--validation', v], capture_output=True, text=True, encoding='utf-8', errors='replace')
        if r.returncode != 0:
            raise SystemExit('SolidCraft LOI:\n' + r.stdout[-2000:] + r.stderr[-2000:])
        return json.load(open(result_path, encoding='utf-8'))[-1]['bodies']


# ---------------------------------------------------------------- vay + num
def add_skirt(m, B, g, S, h, bore=None, top_overlap=0.05):
    """Vay kep num khoi duoi, z 0..h: vach 1,2 + gan (moi num hang ngoai cham vach) + ong. bore: {(x,y): d} ong doi lo."""
    sk, tu = S['skirt'], S['tube']
    ix, iy = g.hx - sk['wall'], g.hy - sk['wall']
    m.frame(B, "join", ix, iy, g.hx, g.hy, 0, h + top_overlap)
    for c in g.sx:                                   # gan tren 2 vach +-Y
        f = g.sy[-1] + sk['rib_r']
        if f < iy:
            for s in (-1, 1):
                m.box(B, "join", (c - sk['rib_w'] / 2, c + sk['rib_w'] / 2), sorted((s * (iy + 0.05), s * f)), (0, h + top_overlap))
    for c in g.sy:                                   # gan tren 2 vach +-X
        f = g.sx[-1] + sk['rib_r']
        if f < ix:
            for s in (-1, 1):
                m.box(B, "join", sorted((s * (ix + 0.05), s * f)), (c - sk['rib_w'] / 2, c + sk['rib_w'] / 2), (0, h + top_overlap))
    bore = bore or {}
    for x, y in g.tubes():
        m.cyl(B, "join", tu['od'], 0, h + top_overlap, x, y)
        if (x, y) not in bore:
            m.cyl(B, "cut", tu['id'], -0.1, h, x, y)
    for (x, y), d in bore.items():
        m.cyl(B, "cut", d, -0.1, h + 0.1, x, y)


def add_studs(m, B, g, S, z, skip=None):
    st = S['stud']
    for x in g.sx:
        for y in g.sy:
            if skip and skip(x, y):
                continue
            m.cyl(B, "join", st['d'], z - 0.1, z + st['h'], x, y)


# ---------------------------------------------------------------- gach thuong
def brick(m, name, g, S, plates):
    """Gach/tam thuong nx x ny, cao plates x 3,2 (+ num). Vach 1,2 + gan + ong full chieu cao, noc 1,0 (= gach thu f650).
    In DUNG (num len): noc la cau giua ong/gan (khoang ho xa nhat ~2,4)."""
    H = plates * S['grid']['plate_h']
    roof = S['brick']['roof_t']
    m.box(name, "new", (-g.hx, g.hx), (-g.hy, g.hy), (H - roof, H))
    add_skirt(m, name, g, S, H - roof)
    add_studs(m, name, g, S, H)
    return {'H': H}


# ---------------------------------------------------------------- khoi dien tu
def block_body(m, B, g, S, plates, screws=(), jack_gap=None):
    """Than khoi dien tu. Tra ctx (cac cao do/nua canh) cho cac ham sau.
    screws: vi tri vit day (PHAI la vi tri ong cua luoi). jack_gap: (x0,x1) bo go o khe jack mat truoc."""
    sk, bl, tg, sc, tu = S['skirt'], S['block'], S['tongue'], S['screw'], S['tube']
    for p in screws:
        assert tuple(p) in g.tubes(), 'vit %s khong o vi tri ong %s' % (p, g.tubes())
    H = plates * S['grid']['plate_h']
    BT = H - bl['cap_t']
    SKH = sk['block_h']
    FLT = SKH + bl['floor_t']
    ix, iy = g.hx - bl['wall'], g.hy - bl['wall']
    six, siy = g.hx - sk['wall'], g.hy - sk['wall']
    m.box(B, "new", (-six - 0.05, six + 0.05), (-siy - 0.05, siy + 0.05), (SKH, FLT))             # san
    add_skirt(m, B, g, S, SKH, bore={tuple(p): sc['head_bore'] for p in screws})
    m.frame(B, "join", ix, iy, g.hx, g.hy, SKH, BT)                                               # vach tren
    m.frame(B, "join", ix, iy, ix + tg['t'], iy + tg['t'], BT - 0.05, BT + tg['h'], gap_front=jack_gap)  # go
    seat = BT - (sc['len'] - (sc['tap_depth'] - 0.1))
    for x, y in screws:                                                                            # tru vit
        m.cyl(B, "join", sc['boss_od'], FLT - 0.05, BT, x, y)
        m.cyl(B, "cut", sc['head_bore'], -0.1, seat, x, y)
        m.cyl(B, "cut", sc['clear_d'], seat - 0.05, BT + 0.1, x, y)
    return dict(H=H, BT=BT, FLT=FLT, SKH=SKH, ix=ix, iy=iy, seat=seat, screws=[tuple(p) for p in screws],
                tube_wall_at_screw=(tu['od'] - sc['head_bore']) / 2)


def block_cap(m, name, g, S, ctx, z0, holes=(), stud_skip=None, pockets=()):
    """Nap khoi in phang (num len), dung tai z0. holes: [(x0,x1,y0,y1)] khoet xuyen; pockets: [(x,y,d,depth)] tui tu duoi."""
    bl, tg, sc = S['block'], S['tongue'], S['screw']
    T = bl['cap_t']
    m.box(name, "new", (-g.hx, g.hx), (-g.hy, g.hy), (z0, z0 + T))
    ix, iy = ctx['ix'], ctx['iy']
    m.frame(name, "cut", ix - tg['clear'], iy - tg['clear'], ix + tg['t'] + tg['clear'], iy + tg['t'] + tg['clear'],
            z0 - 0.1, z0 + tg['h'] + tg['clear'])
    add_studs(m, name, g, S, z0 + T, skip=stud_skip)
    for x, y in ctx['screws']:
        m.cyl(name, "cut", sc['tap_d'], z0 - 0.1, z0 + sc['tap_depth'], x, y)
    for x, y, d, dep in pockets:
        m.cyl(name, "cut", d, z0 - 0.1, z0 + dep, x, y)
    for x0, x1, y0, y1 in holes:
        m.box(name, "cut", (x0, x1), (y0, y1), (z0 - 0.1, z0 + T + 0.1))


def rj45_pocket(m, B, ctx, S, under=None, x0=0.0, holes=None):
    """O dinh vi mach RJ45 (mep truoc sat vach truoc) tren go ke + khe U o mat truoc cho jack. Cap nhat ctx.
    under: cao go ke rieng (khoi cao hon 8 tam -> nang bo de khe tren jack van <= top_gap_max); mac dinh so chung.
    x0: tam bo theo x (nhieu cong canh nhau o mat truoc, vd bo nao: x0 = -18,6 / +18,6). Moi lan goi them 1 muc vao ctx['boards'].
    holes: chi so lo bo co tru vit (mac dinh ca 4 trong rj45_board.holes; khoi vuong linh kien duoi bo -> bo bot, toi thieu 2 cheo)."""
    bd, j = S['rj45_board'], S['jack']
    FLT, ix, iy = ctx['FLT'], ctx['ix'], ctx['iy']
    z_b = FLT + (bd['under'] if under is None else under)
    bx = bd['w'] / 2 + bd['clear']
    by1 = -iy + bd['d'] + bd['clear']
    lg, rim = bd['ledge'], bd['rim']
    for a0, a1 in [(-bx, -bx + lg), (bx - lg, bx)]:                                              # go ke 2 ben + sau
        m.box(B, "join", (x0 + a0, x0 + a1), (-iy - 0.05, by1), (FLT - 0.05, z_b))
    m.box(B, "join", (x0 - bx, x0 + bx), (by1 - lg, by1), (FLT - 0.05, z_b))
    top = z_b + bd['t']                                                                            # vanh dinh vi
    m.box(B, "join", (x0 - bx - rim, x0 - bx), (-iy - 0.05, by1 + rim), (FLT - 0.05, top))
    m.box(B, "join", (x0 + bx, x0 + bx + rim), (-iy - 0.05, by1 + rim), (FLT - 0.05, top))
    m.box(B, "join", (x0 - bx - rim, x0 + bx + rim), (by1, by1 + rim), (FLT - 0.05, top))
    sc = S['screw']                                                                                # tru vit giu bo (Tuan 2026-12-12)
    hl = bd.get('holes', [])
    for hx, hy in (hl if holes is None else [hl[i] for i in holes]):
        m.A("solid.cylinder", diameter=bd['hole_boss'], height=z_b - FLT + 0.05, base=[x0 + hx, -iy + hy, FLT - 0.05], axis="Z", operation="join", targets=[B])
        dep = sc['len'] - bd['t'] + 0.3
        m.A("solid.cylinder", diameter=bd.get('tap_d', sc['tap_d']), height=dep + 0.1, base=[x0 + hx, -iy + hy, z_b - dep], axis="Z", operation="cut", targets=[B])
    jx, sx = x0 + bd['jack_x'], j['w'] / 2 + j['clear'] / 2
    jz0 = top
    m.box(B, "cut", (jx - sx, jx + sx), (-iy - S['block']['wall'] - 0.1, -iy + 0.1), (jz0 - j['clear'], ctx['BT'] + S['tongue']['h'] + 0.1))
    ctx.update(board_z=z_b, board_y1=by1 + rim, board_x=max(ctx.get('board_x', 0), abs(x0) + bx + rim), jack_z0=jz0, jack_top=jz0 + j['h'],
               jack_y0=-iy - bd['jack_overhang'], jack_x=jx)
    ctx.setdefault('boards', []).append(dict(x0=x0, z=z_b, jack_x=jx))
    return ctx


def jack_gap(S, x0=0.0):
    j, bd = S['jack'], S['rj45_board']
    sx = j['w'] / 2 + j['clear'] / 2
    return (x0 + bd['jack_x'] - sx, x0 + bd['jack_x'] + sx)


def rj45_proxies(m, ctx, S):
    """Linh kien gia (chi xem lap rap): bo mach + than jack cho moi bo trong ctx['boards'] (ten x_board, x_jack, x_board2, x_jack2...)."""
    bd, j = S['rj45_board'], S['jack']
    names = []
    for i, b in enumerate(ctx.get('boards') or [dict(x0=0.0, z=ctx['board_z'], jack_x=ctx['jack_x'])]):
        sfx = '' if i == 0 else str(i + 1)
        z_top = b['z'] + bd['t']
        m.box('x_board' + sfx, "new", (b['x0'] - bd['w'] / 2, b['x0'] + bd['w'] / 2), (-ctx['iy'], -ctx['iy'] + bd['d']), (b['z'], z_top))
        m.box('x_jack' + sfx, "new", (b['jack_x'] - j['w'] / 2, b['jack_x'] + j['w'] / 2), (ctx['jack_y0'], ctx['jack_y0'] + j['d']), (z_top, z_top + j['h']))
        names += ['x_board' + sfx, 'x_jack' + sfx]
    return names


# ---------------------------------------------------------------- kiem
WS = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
VPY = os.path.join(WS, 'tools', 'model-study', '.venv', 'Scripts', 'python.exe')        # co manifold3d


def collide_pairs(meshes, pairs, work_dir):
    """Va cham = THE TICH GIAO KHOI (tools/print/scripts/collide.py, manifold3d) thay trimesh.contains (2026-12-18, Tuan duyet:
    khoi motor/cham/TT 2-4 ph + 3-5 GB RAM -> vai giay). meshes {ten: trimesh} (da o vi tri lap), pairs [(a, b)].
    Tra {(a, b): {'vol': mm3} | {'points': n}} - luoi ho thi collide.py du phong dem diem contains. Kiem bang Checks.no_hit()."""
    os.makedirs(work_dir, exist_ok=True)
    for f in os.listdir(work_dir):
        if f.endswith('.stl') or f.endswith('.json'):
            os.remove(os.path.join(work_dir, f))
    for n, mesh in meshes.items():
        mesh.export(os.path.join(work_dir, n + '.stl'))
    jp = os.path.join(work_dir, 'collide.json')
    subprocess.run([VPY, os.path.join(WS, 'tools', 'print', 'scripts', 'collide.py'), work_dir, '--solids', ','.join(meshes),
                    '--prefix', '#none#', '--pairs', ','.join('%s:%s' % p for p in pairs), '--json', jp],
                   check=True, stdout=subprocess.DEVNULL)
    r = json.load(open(jp))
    return {(a, b): r['%s|%s' % (a, b)] for a, b in pairs}


class Checks:
    def __init__(self):
        self.items = []

    def ge(self, name, val, lim):
        self.items.append((val >= lim - 1e-9, '%s = %.2f (>= %.2f)' % (name, val, lim)))

    def le(self, name, val, lim):
        self.items.append((val <= lim + 1e-9, '%s = %.2f (<= %.2f)' % (name, val, lim)))

    def block_common(self, S, g, ctx):
        sc, tg, bl = S['screw'], S['tongue'], S['block']
        tap_in = sc['len'] - (ctx['BT'] - ctx['seat'])
        self.ge('vit an vao nap', tap_in, 2.0)
        self.le('vit an vao nap <= sau lo', tap_in, sc['tap_depth'] - 0.05)
        self.ge('than tru vit tren bac dau', ctx['BT'] - ctx['seat'], 3.0)
        self.ge('mep ngoai ranh nap', bl['wall'] - tg['t'] - tg['clear'], 0.8)
        self.ge('nap tren ranh', bl['cap_t'] - (tg['h'] + tg['clear']), 1.2)
        self.ge('vach ong vit o vay', ctx['tube_wall_at_screw'], 0.6)
        self.ge('so vit giu nap', len(ctx['screws']), 2)
        if 'jack_top' in ctx:
            gap = ctx['BT'] - ctx['jack_top']
            self.ge('khe tren jack toi nap', gap, 0.2)
            self.le('khe tren jack (keo xop chan)', gap, S['jack']['top_gap_max'])
            self.ge('khoang han duoi bo RJ45', S['rj45_board']['under'], 2.5)
            self.ge('vanh bo trong vach (x)', ctx['ix'] - ctx['board_x'], 0.0)

    def no_hit(self, name, r, lim=0.01):
        """r tu collide_pairs: {'vol': mm3} -> giao <= lim (mm3); {'points': n} (luoi ho, du phong contains) -> 0 diem."""
        if 'vol' in r:
            self.le(name + ' (mm3 giao)', r['vol'], lim)
        else:
            self.le(name + ' (diem, luoi khong kin)', r['points'], 0)

    def report(self, bodies):
        bad = 0
        for b in bodies:
            print(b['name'], 'closed=%s' % b.get('closed'), 'vol=%.0f' % (b.get('volume_mm3') or 0), 'bbox=%s' % b['bbox'])
            bad += not b.get('closed')
        for ok, s in self.items:
            print('  %s %s' % ('PASS' if ok else 'FAIL', s))
        return bad + sum(not ok for ok, _ in self.items)
