"""STLab GoEdu cap A – buoc 0 "Giao dien": 3 dang hub (A/B/C) + khoi motor encoder + 2 cam bien. Blender bpy.
Chay (nen):  "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b --python make_levela.py -- [ten ...]
  ten = hubA hubB hubC motor color dist  (bo trong = tat ca). Anh tho ra _render/<ten>_<goc>.png ; ghep bang compose.py.
Quy uoc: 1 don vi Blender = 1 mm. Truc +x phai, +y ra sau, -y la MAT TRUOC, +z len. Luoi 8 mm: kich thuoc ngoai = n*8 - 0,2.
Num O5,10 cao 1,8; nap trang day 3,2; tang gach 9,6; lo chot hong O4,92 buoc 8 (chi VE – so ep in la TODO fit-library).
Chi tiet ben trong (pin, mach) khong ve o buoc 0; kiem chua duoc trong design-spec.md.
"""
import math, os, sys
import bpy, bmesh
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
RDIR = os.path.join(HERE, "_render")
P, BH, CAP = 8.0, 9.6, 3.2
WHITE, YEL, BLUE, ORG, PUR, GRN = "#EDEDE7", "#F5C400", "#2E6FD8", "#F28C28", "#8E44AD", "#2E7D32"
DARK, BLACK = "#20262B", "#101214"
# mau cong (TODO: doi khop cap 0 khi co bang mau cong chinh thuc)
PORTC = {"tri": "#E5484D", "star": "#8E44AD", "dot": "#2E9E57", "sq": "#2E88E8"}

MATS = {}
G = Matrix.Identity(4)           # bien doi toan cuc cho moi doi tuong (dung khi dat khoi vao canh xe)


def lin(h):
    h = h.lstrip("#")
    return tuple(((int(h[i:i + 2], 16) / 255.0) ** 2.2) for i in (0, 2, 4)) + (1.0,)


def mat(col, rough=.42, metal=0.0, emit=None, es=0.0):
    key = (col, rough, metal, emit, es)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(col)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = lin(emit)
        b.inputs["Emission Strength"].default_value = es
    MATS[key] = m
    return m


def basis(x, y, z, o):
    m = Matrix.Identity(4)
    for i in range(3):
        m[i][0], m[i][1], m[i][2], m[i][3] = x[i], y[i], z[i], o[i]
    return m


def T(x, y, z):
    return Matrix.Translation((x, y, z))


S2 = math.sqrt(.5)


def face(name, hx, hy, zt=0.0):
    """Khung mat: u = ngang, v = cao (z) – goc tai tam mat, z=0 ; ra ngoai = +z cuc bo. Rieng 'top' lay v theo y, z=zt."""
    return {
        "front": basis((1, 0, 0), (0, 0, 1), (0, -1, 0), (0, -hy, 0)),
        "back": basis((-1, 0, 0), (0, 0, 1), (0, 1, 0), (0, hy, 0)),
        "right": basis((0, 1, 0), (0, 0, 1), (1, 0, 0), (hx, 0, 0)),
        "left": basis((0, -1, 0), (0, 0, 1), (-1, 0, 0), (-hx, 0, 0)),
        "top": basis((1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, zt)),
        "bottom": basis((1, 0, 0), (0, -1, 0), (0, 0, -1), (0, 0, 0)),
    }[name]


def mk(name, bm, m, bevel=0.0, seg=3, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    if bevel:
        md = ob.modifiers.new("b", "BEVEL")
        md.width, md.segments, md.limit_method, md.angle_limit = bevel, seg, "ANGLE", math.radians(35)
        wn = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
        wn.keep_sharp = True
    return ob


def box(F, u, v, w, h, d, m, z0=0.0, r=0.0, name="box"):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=G @ F @ T(u, v, z0 + d / 2) @ Matrix.Diagonal((w, h, d, 1)))
    return mk(name, bm, m, r)


def cyl(F, u, v, rad, h, m, z0=0.0, r=0.0, seg=40, r2=None, name="cyl"):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=rad, radius2=rad if r2 is None else r2,
                          depth=h, matrix=G @ F @ T(u, v, z0 + h / 2))
    return mk(name, bm, m, r)


def poly(F, u, v, pts, h, m, z0=0.0, name="poly"):
    bm = bmesh.new()
    M = G @ F @ T(u, v, z0)
    n = len(pts)
    bot = [bm.verts.new(M @ Vector((x, y, 0))) for x, y in pts]
    top = [bm.verts.new(M @ Vector((x, y, h))) for x, y in pts]
    bm.faces.new(top)
    bm.faces.new(bot[::-1])
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mk(name, bm, m, 0, smooth=False)


def arc(F, u, v, r, wd, a0, a1, h, m, z0=0.0, n=18):
    """Cung tron day wd tu goc a0 den a1 (do, 0 = +u, nguoc kim dong ho)."""
    pts = [(r + wd / 2) * Vector((math.cos(math.radians(a0 + (a1 - a0) * i / n)), math.sin(math.radians(a0 + (a1 - a0) * i / n)))) for i in range(n + 1)]
    pts += [(r - wd / 2) * Vector((math.cos(math.radians(a1 - (a1 - a0) * i / n)), math.sin(math.radians(a1 - (a1 - a0) * i / n)))) for i in range(n + 1)]
    return poly(F, u, v, [(p.x, p.y) for p in pts], h, m, z0)


def text(F, u, v, s, size, m, h=.6, z0=0.0, ax="CENTER"):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.size, cu.extrude, cu.offset = s, size, h / 2, size * .035
    cu.align_x, cu.align_y = ax, "CENTER"
    cu.materials.append(m)
    ob = bpy.data.objects.new("t", cu)
    bpy.context.collection.objects.link(ob)
    ob.matrix_world = G @ F @ T(u, v, z0 + h / 2)
    return ob


def ngon(r, n, rot=90.0, inner=None):
    pts = []
    for i in range(n * (2 if inner else 1)):
        rr = r if (not inner or i % 2 == 0) else inner
        a = math.radians(rot + 360.0 * i / (n * (2 if inner else 1)))
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    return pts


# ---------------------------------------------------------------- khoi co ban
def block(nx, ny, nb, col, cap=WHITE, name="khoi"):
    W, D, H = nx * P - .2, ny * P - .2, nb * BH - .2
    hx, hy = W / 2, D / 2
    F = face("top", hx, hy, 0)
    box(F, 0, 0, W, D, H - CAP, mat(col, .42), z0=0, r=1.2, name=name + "-than")
    box(F, 0, 0, W, D, CAP, mat(cap, .4), z0=H - CAP, r=1.2, name=name + "-nap")
    return dict(W=W, D=D, H=H, hx=hx, hy=hy, nx=nx, ny=ny)


def studs(nx, ny, z, skip=None, cap=WHITE):
    F = face("top", 0, 0, z)
    m = mat(cap, .4)
    for i in range(nx):
        for j in range(ny):
            x, y = (i - (nx - 1) / 2) * P, (j - (ny - 1) / 2) * P
            if skip and skip(x, y):
                continue
            cyl(F, x, y, 2.55, 1.8, m, r=.3, seg=22, name="num")


def pinhole(F, u, v, body="#808080"):
    cyl(F, u, v, 2.9, .25, mat("#2a2e33", .6), z0=-.02, seg=26, name="lo-vanh")
    cyl(F, u, v, 2.46, .45, mat(BLACK, .8), z0=-.02, seg=26, name="lo-chot")


def holes_row(F, us, v):
    for u in us:
        pinhole(F, u, v)


def jack_hole(F, u, v, col, sym, symdv=13.0, symdu=0.0, ring_h=0.8):
    """Cong RJ45: vanh mau 20,6 x 18,2 + o den 15,3 x 13,4 + chan vang + (nhan hinh tren nen trang)."""
    box(F, u, v, 20.6, 18.2, ring_h, mat(col, .4), z0=-.02, r=.9, name="cong-vanh")
    box(F, u, v, 16.6, 14.6, ring_h + .4, mat("#EDEDE8", .4), z0=-.02, r=.7, name="cong-vien")
    box(F, u, v, 15.3, 13.4, ring_h + .6, mat(BLACK, .7), z0=-.02, r=.4, name="cong-o")
    box(F, u, v + 5.6, 4.4, 2.6, ring_h + .7, mat(BLACK, .7), z0=-.02, name="cong-khuyet")
    for k in range(8):
        box(F, u - 5.25 + k * 1.5, v - 2.6, .55, 4.2, ring_h + .75, mat("#D9B34A", .3, metal=.9), z0=-.02, name="chan")
    if sym:
        symbol(F, u + symdu, v + symdv, sym, col)


def symbol(F, u, v, kind, col, r=3.6):
    box(F, u, v, 9.6, 9.6, .7, mat(WHITE, .4), z0=-.02, r=2.2, name="nhan-nen") if kind != "none" else None
    m = mat(col, .4)
    if kind == "tri":
        poly(F, u, v - .4, ngon(3.6, 3), .6, m, z0=.6, name="nhan")
    elif kind == "star":
        poly(F, u, v, ngon(4.1, 5, 90, 1.7), .6, m, z0=.6, name="nhan")
    elif kind == "dot":
        cyl(F, u, v, 3.1, .6, m, z0=.6, seg=28, name="nhan")
    elif kind == "sq":
        box(F, u, v, 5.6, 5.6, .6, m, z0=.6, r=.4, name="nhan")


def power_button(F, u, v):
    cyl(F, u, v, 8.8, 1.3, mat("#B8BDC2", .25, metal=1), z0=-.02, seg=56, name="nut-vanh")
    cyl(F, u, v, 7.7, 1.7, mat("#39E07B", .3, emit="#39E07B", es=4.0), z0=-.02, seg=56, name="nut-led")
    cyl(F, u, v, 5.9, 2.4, mat("#D6DADE", .22, metal=1), z0=-.02, seg=56, r=.5, name="nut-mat")
    arc(F, u, v - .2, 2.6, 1.0, 125, 415, .3, mat("#3A3F44", .4), z0=2.38, n=30)
    box(F, u, v + 1.6, 1.0, 3.2, .3, mat("#3A3F44", .4), z0=2.38, name="nut-vach")


def push_button(F, u, v, rad, col, kind):
    cyl(F, u, v, rad + 1.0, 1.0, mat("#2B3035", .5), z0=-.02, seg=48, name="nut-de")
    cyl(F, u, v, rad, 2.4, mat(col, .35), z0=-.02, seg=48, r=.7, name="nut")
    wm = mat(WHITE, .35)
    if kind == "play":
        poly(F, u + .5, v, [(-2.2, -2.8), (3.0, 0), (-2.2, 2.8)], .5, wm, z0=2.4)
    else:
        arc(F, u, v, rad * .5, 1.2, 0, 360, .5, wm, z0=2.4, n=36)
        cyl(F, u, v, 1.0, .5, wm, z0=2.4, seg=20)


def matrix_leds(F, u, v, pattern, glow="#FFD76A"):
    n = 29.8
    box(F, u, v, n, n, .7, mat(DARK, .3), z0=-.02, r=2.2, name="ma-tran-khung")
    box(F, u, v, n - 2.4, n - 2.4, 1.0, mat("#12181D", .12), z0=-.02, r=1.6, name="ma-tran-kinh")
    on, off = mat(glow, .3, emit=glow, es=6.0), mat("#2A333B", .4)
    for j, row in enumerate(pattern):
        for i, c in enumerate(row):
            box(F, u + (i - 2) * 5.0, v + (2 - j) * 5.0, 3.5, 3.5, .4, on if c == "X" else off, z0=1.0, r=.5, name="den")


SMILE = [".X.X.", ".X.X.", ".....", "X...X", ".XXX."]
HEART = [".X.X.", "XXXXX", "XXXXX", ".XXX.", "..X.."]
ARROW = ["..X..", "...X.", "XXXXX", "...X.", "..X.."]


def grille(F, u, v, nx=5, ny=3, pitch=3.4):
    for i in range(nx):
        for j in range(ny):
            cyl(F, u + (i - (nx - 1) / 2) * pitch, v + (j - (ny - 1) / 2) * pitch, 1.0, .3, mat(BLACK, .8), z0=-.02, seg=14, name="loa")


def usbc(F, u, v):
    box(F, u, v, 9.6, 3.6, .8, mat("#B8BDC2", .3, metal=1), z0=-.02, r=1.7, name="usb-vanh")
    box(F, u, v, 8.4, 2.4, 1.0, mat(BLACK, .8), z0=-.02, r=1.1, name="usb-o")
    cyl(F, u + 11.0, v, 1.3, .8, mat("#FFB020", .3, emit="#FFB020", es=4.0), z0=-.02, seg=16, name="led-sac")
    poly(F, u - 11.5, v, [(-.6, -2.6), (1.4, .4), (.1, .4), (.7, 2.6), (-1.5, -.6), (-.2, -.6)], .5, mat(YEL, .4), z0=-.02)


def owl(F, u, v, s=1.0):
    mo, mw, mb, md = mat("#FFB066", .45), mat("#F3F0E4", .4), mat("#4FC3F7", .35), mat("#16213E", .4)
    box(F, u, v, 8.4 * s, 7.6 * s, .6, mo, z0=-.02, r=1.8 * s, name="cu")
    for sx in (-1, 1):
        poly(F, u + sx * 2.9 * s, v + 3.8 * s, [(-1.6 * s, 0), (1.6 * s, 0), (sx * .6 * s, 3.0 * s)], .6, mo, z0=-.02, name="cu-tai")
        cyl(F, u + sx * 2.0 * s, v + .4 * s, 1.95 * s, .5, mw, z0=.55, seg=24, name="cu-mat")
        cyl(F, u + sx * 2.0 * s, v + .4 * s, 1.45 * s, .5, mb, z0=.7, seg=24)
        cyl(F, u + sx * 2.0 * s, v + .4 * s, .75 * s, .5, md, z0=.9, seg=18)
    poly(F, u, v - 1.4 * s, [(-.7 * s, .5 * s), (.7 * s, .5 * s), (0, -.8 * s)], .5, mat("#FFC83D", .4), z0=.55)


def logo(F, u, v, s=1.0, on_light=False):
    """Cu nho + chu STLAB noi (5 mau theo logo)."""
    owl(F, u, v, s)
    cols = ["#4FC3F7", "#FFC83D", "#5DD27A", "#FF8A3D", "#FF85B0"]
    adv = [3.4, 3.2, 2.9, 3.7, 3.4]
    x = u + 6.0 * s
    for ch, c, a in zip("STLAB", cols, adv):
        text(F, x + a * s / 2, v, ch, 5.4 * s, mat(c, .4), h=.6, z0=-.02)
        x += a * s + .5 * s


def cross_hole(F, u, v):
    d = mat(BLACK, .8)
    cyl(F, u, v, 4.2, .3, mat("#1c1f22", .6), z0=-.02, seg=24)
    box(F, u, v, 4.8, 1.8, 2.5, d, z0=-.02)
    box(F, u, v, 1.8, 4.8, 2.5, d, z0=-.02)


# ---------------------------------------------------------------- 3 dang hub
def hub_A(g=None):
    """A "Phien ngang": 12x8 num, 95,8 x 63,8 x 47,8; 2 cong moi dau hong; ma tran trai-giua, 3 nut ben phai."""
    b = block(12, 8, 5, YEL, name="hubA")
    hx, hy, H = b["hx"], b["hy"], b["H"]
    Ft = face("top", hx, hy, H)

    def skip(x, y):
        return (abs(x + 20) < 15 + 3.0 and abs(y) < 15 + 3.0) or math.hypot(x - 30, y - 12) < 11.8 \
            or math.hypot(x - 16, y + 14) < 10.2 or math.hypot(x - 36, y + 14) < 9.2
    studs(12, 8, H, skip)
    matrix_leds(Ft, -20, 0, SMILE)
    power_button(Ft, 30, 12)
    push_button(Ft, 16, -14, 7, "#2E9E57", "play")
    push_button(Ft, 36, -14, 5.5, "#D5DAD9", "sel")
    for side, syms in (("left", ("tri", "star")), ("right", ("dot", "sq"))):
        F = face(side, hx, hy)
        for k, s in enumerate(syms):
            u = (1 if k == 0 else -1) * 13.0
            jack_hole(F, u, 24, PORTC[s], s, 14.2)
        holes_row(F, [-28 + 8 * i for i in range(8)], 8)
    F = face("front", hx, hy)
    holes_row(F, [-44 + 8 * i for i in range(12)], 16)
    logo(F, -33, 27, 1.4)
    grille(F, 30, 24, 6, 3)
    F = face("back", hx, hy)
    holes_row(F, [-44 + 8 * i for i in range(12)], 16)
    usbc(F, -12, 24)
    return dict(b=b, ports={"tri": ("left", 13, 24), "dot": ("right", 13, 24)})


def hub_B(g=None):
    """B "Khoi vuong": 10x10 num, 79,8 x 79,8 x 47,8; 4 cong luoi 2x2 tren MAT TRUOC; dieu khien 1 hang truoc ma tran."""
    b = block(10, 10, 5, YEL, name="hubB")
    hx, hy, H = b["hx"], b["hy"], b["H"]
    Ft = face("top", hx, hy, H)

    def skip(x, y):
        return (abs(x) < 15 + 3.0 and abs(y - 12) < 15 + 3.0) or math.hypot(x + 26, y + 22) < 11.8 \
            or math.hypot(x, y + 22) < 10.2 or math.hypot(x - 26, y + 22) < 10.2
    studs(10, 10, H, skip)
    matrix_leds(Ft, 0, 14, HEART)
    power_button(Ft, -26, -22)
    push_button(Ft, 0, -22, 7, "#2E9E57", "play")
    push_button(Ft, 26, -22, 7, "#D5DAD9", "sel")
    F = face("front", hx, hy)
    layout = {"tri": (-22, 33), "star": (18, 33), "dot": (-22, 14), "sq": (18, 14)}
    for s, (u, v) in layout.items():
        jack_hole(F, u, v, PORTC[s], None)
        symbol(F, u - 14.0, v, s, PORTC[s])
    for side in ("left", "right", "back"):
        F = face(side, hx, hy)
        holes_row(F, [-36 + 8 * i for i in range(10)], 16)
    logo(face("left", hx, hy), -4, 30, 1.3)
    F = face("back", hx, hy)
    usbc(F, -20, 24)
    grille(F, 24, 24, 6, 3)
    return dict(b=b, ports={"tri": ("front", -22, 33), "dot": ("front", -22, 14)})


def hub_C(g=None):
    """C "Bac thang": 12x8 num, 95,8 x 63,8; san truoc 28,6 cao, thap phia sau 47,8 cao co mat DOC 45 do mang ma tran + nut;
    4 cong ngang tren mat sau."""
    W, D = 12 * P - .2, 8 * P - .2
    hx, hy = W / 2, D / 2
    HL, HT = 3 * BH - .2, 5 * BH - .2
    F0 = face("top", hx, hy, 0)
    ym = mat(YEL, .42)
    wm = mat(WHITE, .4)
    # than duoi (ca chieu sau) + nap truoc
    box(F0, 0, 0, W, D, HL - CAP, ym, r=1.2, name="C-than-duoi")
    box(F0, 0, -hy / 2, W, hy, CAP, wm, z0=HL - CAP, r=1.2, name="C-nap-truoc")
    # thap sau (profile y,z) day tu y=0..hy
    t = CAP * S2
    y_top = 2.26 + (HT - CAP) - (HL - 2.26)
    prof = [(0, 0), (hy, 0), (hy, HT - CAP), (y_top, HT - CAP), (0, HL - 4.52)]
    # ve profile = extrude theo x: dung khung 'right' (u=y, v=z)
    Fr = basis((0, 1, 0), (0, 0, 1), (1, 0, 0), (-hx, 0, 0))
    bm = bmesh.new()
    n = len(prof)
    bot = [bm.verts.new(G @ Fr @ Vector((y, z, 0))) for y, z in prof]
    top = [bm.verts.new(G @ Fr @ Vector((y, z, W))) for y, z in prof]
    bm.faces.new(top)
    bm.faces.new(bot[::-1])
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mk("C-thap", bm, ym, 1.2)
    box(F0, 0, hy - (hy - 19.2) / 2 + 0, W, hy - 19.2, CAP, wm, z0=HT - CAP, r=1.2, name="C-nap-sau")
    # mat doc 45 do
    Fs = basis((1, 0, 0), (0, S2, S2), (0, -S2, S2), (0, 0, HL))
    L = 19.2 / S2
    box(Fs, 0, L / 2, W, L, CAP, wm, z0=-CAP, r=1.0, name="C-doc")

    skipf = lambda x, y: False
    # num san truoc (4 hang) + 1 hang tren dinh thap
    for i in range(12):
        x = (i - 5.5) * P
        for j in range(4):
            cyl(face("top", 0, 0, HL), x, -hy + 4.1 + j * P, 2.55, 1.8, wm, r=.3, seg=22, name="num")
        cyl(face("top", 0, 0, HT), x, hy - 3.8, 2.55, 1.8, wm, r=.3, seg=22, name="num")
    # tren mat doc: dung khung doc (u, v doc theo mat; ra ngoai = phap tuyen)
    matrix_leds(Fs, -22, 13.5, ARROW)
    power_button(Fs, 8, 16)
    push_button(Fs, 26, 16, 6.3, "#2E9E57", "play")
    push_button(Fs, 41, 16, 5.0, "#D5DAD9", "sel")
    logo(Fs, 6, 5.0, .9)
    # mat sau: 4 cong 1 hang
    F = face("back", hx, hy)
    syms = ["tri", "star", "dot", "sq"]
    for k, s in enumerate(syms):
        jack_hole(F, -36 + 24 * k, 24, PORTC[s], s, 14.2)
    holes_row(F, [-44 + 8 * i for i in range(12)], 8)
    # hong tuong thap: loa (phai), usb-c (trai); hong san truoc: lo chot
    for side in ("left", "right"):
        Fh = face(side, hx, hy)
        holes_row(Fh, [-28 + 8 * i for i in range(8)], 16)
    usbc(face("left", hx, hy), -19, 33)    # u>0 = -y world (huong truoc cua khung left) -> doi sang +: dung u<0 cho phia sau
    grille(face("right", hx, hy), 16, 34, 5, 3)
    F = face("front", hx, hy)
    holes_row(F, [-44 + 8 * i for i in range(12)], 8)
    logo(F, -30, 19, 1.0)
    return dict(b=dict(W=W, D=D, H=HT, hx=hx, hy=hy), ports={"tri": ("back", -36, 24), "dot": ("back", 12, 24)})


# ---------------------------------------------------------------- khoi motor / cam bien
def motor_block(jack_dir=-1):
    """Khoi motor encoder 8x4 num, 63,8 x 31,8 x 28,6 (xanh 'chuyen dong'). Truc chu thap tren hong +y (x = -jack_dir*12),
    jack o dau jack_dir. Khoang motor+encoder ~40x24x24 la TODO (chua chon motor)."""
    b = block(8, 4, 3, BLUE, name="motor")
    hx, hy, H = b["hx"], b["hy"], b["H"]
    Ft = face("top", hx, hy, H)
    ax = -jack_dir * 12.0
    studs(8, 4, H)
    # truc ra
    Fy = face("back", hx, hy)
    # u cua khung 'back' = -x ; dung u = -ax
    ua = -ax
    cyl(Fy, ua, 14.3, 8.4, 1.6, mat(WHITE, .35), z0=-.02, seg=56, r=.5, name="truc-vanh")
    cyl(Fy, ua, 14.3, 5.2, 2.2, mat("#D6DADE", .3, metal=.9), z0=-.02, seg=40, name="truc-co")
    cross_hole(Fy, ua, 14.3)
    for k in range(12):                      # 12 vach chia goc (encoder) quanh truc
        a = math.radians(k * 30)
        box(Fy, ua + 10.6 * math.cos(a), 14.3 + 10.6 * math.sin(a), 1.2, 1.2, .5,
            mat("#1C4FA8" if k % 3 == 0 else "#B9D0F5", .4), z0=-.02, name="vach")
    for xx in range(-28, 29, 8):             # lo chot hong +y, tru vung truc
        if abs(xx - ax) > 14:
            pinhole(Fy, -xx, 16)
    Ff = face("front", hx, hy)
    holes_row(Ff, [-28 + 8 * i for i in range(8)], 16)
    logo(Ff, -16, 22, .8)
    # dau jack
    Fe = face("right" if jack_dir > 0 else "left", hx, hy)
    jack_hole(Fe, 0, 14.3, PORTC["sq"], None)
    # nhan "quay": cung + mui ten
    Fe2 = Fe
    # dau doi dien: lo chot
    Fo = face("left" if jack_dir > 0 else "right", hx, hy)
    for u in (-12, -4, 4, 12):
        pinhole(Fo, u, 16)
    return dict(b=b, jack_face=Fe)


def sensor_color(jack_dir=1):
    """Cam bien mau 6x4 num, 47,8 x 31,8 x 28,6 (cam 'su kien'): cua so nhin XUONG san (4 LED trang + o cam bien), hong co lo chot."""
    b = block(6, 4, 3, ORG, name="mau")
    hx, hy, H = b["hx"], b["hy"], b["H"]
    Ft = face("top", hx, hy, H)
    studs(6, 4, H, lambda x, y: abs(x + 16) < 10 and abs(y) < 10)
    # bieu tuong tren nap: 3 cham RGB trong cua so tron
    cyl(Ft, -16, 0, 9.0, .5, mat(DARK, .5), z0=-.02, seg=40, name="bt-nen")
    for k, c in enumerate(("#E5484D", "#2E9E57", "#2E88E8")):
        a = math.radians(90 + 120 * k)
        cyl(Ft, -16 + 3.9 * math.cos(a), 3.9 * math.sin(a) * 1.0 - .8, 3.2, .5, mat(c, .35), z0=.45, seg=26, name="bt-cham")
    F = face("bottom", hx, hy)
    box(F, 0, 0, 22, 22, .8, mat(DARK, .3), z0=-.02, r=3, name="cs-khung")
    cyl(F, 0, 0, 5.2, 1.0, mat("#12181D", .1), z0=-.02, seg=36, name="cs-kinh")
    cyl(F, 0, 0, 2.6, 1.2, mat("#3C4A57", .1), z0=-.02, seg=24, name="cs-mat")
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(F, sx * 7.6, sy * 7.6, 1.7, 1.0, mat("#FFFFFF", .2, emit="#FFFFFF", es=8.0), z0=-.02, seg=18, name="cs-led")
    Fe = face("right" if jack_dir > 0 else "left", hx, hy)
    jack_hole(Fe, 0, 14.3, PORTC["tri"], None)
    logo(face("front", hx, hy), -14, 14.3, 1.0)
    for side in ("back",):
        Fh = face(side, hx, hy)
        holes_row(Fh, [-20 + 8 * i for i in range(6)], 16)
    return dict(b=b)


def sensor_dist(jack_dir=1):
    """Cam bien khoang cach 8x4 num, 63,8 x 31,8 x 28,6 (cam): doi 'mat' O16 (module sieu am 2 mat) tren hong truoc, nhu cu."""
    b = block(8, 4, 3, ORG, name="kc")
    hx, hy, H = b["hx"], b["hy"], b["H"]
    Ft = face("top", hx, hy, H)
    studs(8, 4, H, lambda x, y: abs(x + 16) < 6 and abs(y) < 6)
    F = face("front", hx, hy)
    for sx in (-1, 1):
        u = sx * 13.0
        cyl(F, u, 14.3, 10.6, 1.4, mat(WHITE, .35), z0=-.02, seg=56, r=.6, name="mat-vanh")
        cyl(F, u, 14.3, 8.4, 4.4, mat("#C9CED3", .22, metal=1), z0=-.02, seg=56, name="mat-ong")
        cyl(F, u, 14.3, 7.0, 4.6, mat("#14181C", .6), z0=-.02, seg=48, name="mat-long")
        for rr in (5.4, 3.5):
            arc(F, u, 14.3, rr, .5, 0, 360, .3, mat("#3A434B", .5), z0=4.55, n=40)
        cyl(F, u, 14.3, 1.5, .5, mat("#3A434B", .5), z0=4.55, seg=18)
    cyl(Ft, -16, 0, 9.0, .5, mat(DARK, .5), z0=-.02, seg=40, name="bt-nen")
    for r in (3.2, 5.8, 8.2):
        arc(Ft, -20.0, 0, r, 1.1, -48, 48, .5, mat("#30B7C9", .4), z0=.45, n=14)
    cyl(Ft, -20.0, 0, 1.3, .5, mat("#30B7C9", .4), z0=.45, seg=18)
    Fe = face("right" if jack_dir > 0 else "left", hx, hy)
    jack_hole(Fe, 0, 14.3, PORTC["star"], None)
    for side in ("back",):
        Fh = face(side, hx, hy)
        holes_row(Fh, [-28 + 8 * i for i in range(8)], 16)
    logo(face("back", hx, hy), -16, 22, .8)
    return dict(b=b)


# ---------------------------------------------------------------- canh, sang, may anh
def reset():
    global G
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    G = Matrix.Identity(4)


def stage(floor=True, size=3000, bg="#D5DEDA"):
    sc = bpy.context.scene
    try:
        sc.render.engine = "BLENDER_EEVEE"
    except TypeError:
        sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    bg_n = w.node_tree.nodes["Background"]
    bg_n.inputs["Color"].default_value = lin(bg)
    bg_n.inputs["Strength"].default_value = 0.55
    sc.world = w
    if floor:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0, matrix=T(0, 0, -1) @ Matrix.Diagonal((size, size, 2, 1)))
        mk("san", bm, mat("#B9C6C0", .85), 0, smooth=False)
    for nm, en, ang, rot in (("key", 2.3, .08, (math.radians(52), 0, math.radians(-38))),
                             ("fill", 0.55, .5, (math.radians(62), 0, math.radians(120)))):
        ld = bpy.data.lights.new(nm, "SUN")
        ld.energy, ld.angle = en, ang
        ob = bpy.data.objects.new(nm, ld)
        bpy.context.collection.objects.link(ob)
        ob.rotation_euler = rot
    try:
        sc.eevee.taa_render_samples = 64
        sc.eevee.shadow_ray_count = 3
        sc.eevee.shadow_step_count = 8
    except Exception:
        pass


def cam(target, dist, az=-48, el=26, lens=60, size=(1000, 760)):
    sc = bpy.context.scene
    a, e = math.radians(az), math.radians(el)
    t = Vector(target)
    pos = t + Vector((dist * math.cos(e) * math.cos(a), dist * math.cos(e) * math.sin(a), dist * math.sin(e)))
    cd = bpy.data.cameras.new("c")
    cd.lens = lens
    cd.clip_end = 20000
    co = bpy.data.objects.new("c", cd)
    bpy.context.collection.objects.link(co)
    co.location = pos
    co.rotation_euler = (t - pos).to_track_quat("-Z", "Y").to_euler()
    sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = size


def shot(path):
    sc = bpy.context.scene
    sc.render.filepath = path
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print("SHOT", path)


def plug(F, u, v, col, z0=0):
    box(F, u, v, 14.6, 12.6, 12, mat(col, .45), z0=z0 + 2.4, r=1.0, name="phich")
    box(F, u, v, 8, 6, 14.5, mat(col, .45), z0=z0 + 2.4, r=1.0, name="phich-duoi")


def cable(p0, n0, p3, n3, col, k=26.0):
    p0, n0, p3, n3 = Vector(p0), Vector(n0), Vector(p3), Vector(n3)
    c1, c2 = p0 + n0 * k, p3 + n3 * k
    pts = []
    for i in range(25):
        t = i / 24
        pts.append((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t * t * c2 + t ** 3 * p3)
    cu = bpy.data.curves.new("cap", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = 1.7, 3
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (q.x, q.y, q.z, 1)
    cu.materials.append(mat(col, .5))
    ob = bpy.data.objects.new("cap", cu)
    bpy.context.collection.objects.link(ob)


def wp(F, u, v, z=0.0):
    return (G @ F @ Vector((u, v, z)))


def wn(F):
    return (G.to_3x3() @ F.to_3x3() @ Vector((0, 0, 1)))


def cylw(c, axis, rad, h, m, seg=56, r=0.0):
    rot = {"x": Matrix.Rotation(math.radians(90), 4, "Y"), "y": Matrix.Rotation(math.radians(90), 4, "X"), "z": Matrix.Identity(4)}[axis]
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=rad, radius2=rad, depth=h, matrix=T(*c) @ rot)
    return mk("cylw", bm, m, r)


def wheel(x, y, z, side):
    cylw((x, y, z), "x", 22, 12, mat("#1B1D20", .8), seg=72, r=2.0)
    cylw((x + side * 6.2, y, z), "x", 14.5, 1.4, mat(WHITE, .35), seg=60, r=.4)
    cylw((x + side * 7.0, y, z), "x", 4.2, 1.6, mat("#D6DADE", .3, metal=.9), seg=24)
    for k in range(5):
        a = math.radians(k * 72 + 10)
        cylw((x + side * 6.6, y + 9.2 * math.cos(a), z + 9.2 * math.sin(a)), "x", 2.4, 1.0, mat("#1B1D20", .7), seg=16)


def car_scene(hub_fn, hub_rot=0.0, name="hub", gg=12.0):
    """2 khoi motor + hub tren khung 3,2 mm; banh O44; day nhan mau vanh cong."""
    global G
    zb = 7.7
    hb = hub_fn   # chi de lay kich thuoc: dung dict tra ve
    # hub
    G = T(0, 0, zb) @ Matrix.Rotation(math.radians(hub_rot), 4, "Z")
    info = hub_fn()
    b = info["b"]
    hx, hy = b["hx"], b["hy"]
    ports = info["ports"]
    hubG = G
    # motor trai/phai
    mw = 31.8
    jacks = {}
    for sgn, jd, th in ((-1, 1, 90), (1, -1, -90)):
        cx = sgn * (max(hx, hy if hub_rot else hx) + gg + mw / 2)
        G = T(cx, 0, zb) @ Matrix.Rotation(math.radians(th), 4, "Z")
        mi = motor_block(jack_dir=jd)
        Fe = mi["jack_face"]
        jacks[sgn] = (wp(Fe, 0, 14.3), wn(Fe), G)
        wheel(cx + sgn * (mw / 2 + 6.4), -12.0, 22.0, sgn)
    # khung
    G = Matrix.Identity(4)
    span = max(hx, hy if hub_rot else hx) + gg + mw + 0
    bm = bmesh.new()
    py = max(hy if not hub_rot else hx, 31.9) + 4
    bmesh.ops.create_cube(bm, size=1.0, matrix=T(0, 0, 4.5 + 1.6) @ Matrix.Diagonal((2 * span, 2 * py, 3.2, 1)))
    mk("khung", bm, mat(WHITE, .4), 1.2)
    for yy in (-py + 5, py - 5):
        cylw((0, yy, 6.0), "x", 6.0, 0.01, mat("#000000"), seg=3)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=6.0, matrix=T(0, yy, 6.0))
        mk("bi", bm, mat("#D6DADE", .3, metal=.8))
    # day: tu cong tri/dot cua hub toi jack motor
    G = hubG
    for key, sgn in (("tri", -1), ("dot", 1)):
        side, u, v = ports[key]
        F = face(side, hx, hy)
        p0, n0 = wp(F, u, v, 14.5), wn(F)
        pj, nj, Gm = jacks[sgn]
        G = hubG
        plug(F, u, v, PORTC[key])
        G = Gm
        Fm = face("right" if (sgn == -1) else "left", 0, 0)  # khong dung
        pe = pj + nj * 14.5
        cable(p0, n0, pe, nj, PORTC[key])
        # phich ben jack motor
        G = Matrix.Identity(4)
        bm = bmesh.new()
        axisv = nj.normalized()
        rot = axisv.to_track_quat("Z", "Y").to_matrix().to_4x4()
        bmesh.ops.create_cube(bm, size=1.0, matrix=T(*(pj + nj * 8.4)) @ rot @ Matrix.Diagonal((14.6, 12.6, 12, 1)))
        mk("phich", bm, mat(PORTC[key], .45), 1.0)
    G = Matrix.Identity(4)
    return dict(span=span, py=py, hub_h=b["H"] + zb)


def view_set(prefix, build, views, target, dist, **kw):
    for vn, (az, el, d) in views.items():
        reset()
        stage()
        build()
        cam(target, d or dist, az, el, **kw)
        shot(os.path.join(RDIR, f"{prefix}_{vn}.png"))


def main(names):
    os.makedirs(RDIR, exist_ok=True)
    hubs = {"hubA": (hub_A, 0.0, (0, 0, 22), 330), "hubB": (hub_B, 180.0, (0, 0, 22), 300), "hubC": (hub_C, 0.0, (0, 0, 22), 330)}
    for hn, (fn, rot, tgt, d) in hubs.items():
        if names and hn not in names:
            continue
        view_set(hn, fn, {"iso": (-48, 27, d * .86), "rear": (135, 28, d * .86), "top": (-90, 78, d * .88)}, tgt, d)
        reset()
        stage()
        car_scene(fn, rot, gg=(36.0 if hn == "hubA" else 12.0))
        cam((0, 0, 20), 520, 128, 32, size=(1000, 760))
        shot(os.path.join(RDIR, f"{hn}_car.png"))
    if not names or "motor" in names:
        view_set("motor", lambda: motor_block(-1), {"iso": (-35, 28, 235), "rear": (140, 30, 235), "top": (-90, 80, 220)}, (0, 0, 14), 235)
    if not names or "color" in names:
        view_set("color", lambda: sensor_color(1), {"iso": (-40, 28, 215), "rear": (140, 28, 215)}, (0, 0, 14), 215)
        reset()
        stage(floor=False)
        sensor_color(1)
        cam((0, 0, 14), 215, -40, -32, size=(1000, 760))
        shot(os.path.join(RDIR, "color_under.png"))
        # canh: cam bien tren chan, nhin xuong o mau
        reset()
        stage()
        global G
        for k, c in enumerate(("#E5484D", "#2E9E57", "#2E88E8", "#FFC83D")):
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0, matrix=T(-45 + k * 30, 0, .6) @ Matrix.Diagonal((28, 28, 1.2, 1)))
            mk("o-mau", bm, mat(c, .55), 0.3)
        bm = bmesh.new()
        bmesh.ops.create_cylinder(bm, cap_ends=True, segments=48, radius1=9, radius2=9, depth=.2, matrix=T(-15, 0, 1.3)) if hasattr(bmesh.ops, "create_cylinder") else None
        cylw((-15, 0, 1.3), "z", 11.0, .3, mat("#FFFFFF", .3, emit="#FFFFFF", es=5.0), seg=48)
        G = T(-15, 0, 14)
        sensor_color(1)
        G = T(-15, 0, 0)
        for sx in (-1, 1):
            for sy in (-1, 1):
                cylw((-15 + sx * 20, sy * 11, 7), "z", 2.2, 14, mat(WHITE, .4), seg=20)
        cam((-15, 0, 10), 250, -35, 38, size=(1000, 760))
        shot(os.path.join(RDIR, "color_scene.png"))
    if not names or "dist" in names:
        view_set("dist", lambda: sensor_dist(1), {"iso": (-38, 22, 235), "rear": (140, 30, 235)}, (0, 0, 14), 235)
        reset()
        stage()
        sensor_dist(1)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0, matrix=T(0, -130, 24) @ Matrix.Diagonal((96, 9.6, 48, 1)))
        mk("tuong", bm, mat(WHITE, .5), 1.5)
        for r in (26, 46, 66, 86):
            arc(face("top", 0, 0, .3), 0, -16, r, 2.4, 245, 295, .3, mat("#30B7C9", .4, emit="#30B7C9", es=2.5), n=16)
        cam((0, -60, 14), 380, -62, 52, size=(1000, 760))
        shot(os.path.join(RDIR, "dist_scene.png"))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    main(args)
