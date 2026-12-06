"""Buoc 0 vong 2 – ban mau giao: mo hinh lap ghep tuong thich LEGO System/Technic (Blender bpy) + khoi dien tu co jack RJ12.
Chay:  python make_models.py   (goi Blender nen).  Dung lai ha tang ../make_concepts.py (khong sua).
Luoi: P = 8 mm, tang gach H = 9,6 mm, stud O4,8 x 1,8 la SO DANH NGHIA CONG KHAI de ve concept – KHONG phai so ep in.
fit-library CHUA co so stud (chi co ddw-kart/technic-pin-printed: lo O4,92, chot O4,6) -> TODO lay so ep tu mau cong dong in that.
Loi ben trong chi la uoc luong tu bbox components.yaml. Hanh xay dung xe: truc +x la huong chay.
"""
from pathlib import Path
import math, subprocess, sys
HERE = Path(__file__).resolve().parent
OUT = HERE / "concepts"
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
sys.path.insert(0, str(HERE.parent))
try:
    import bpy
    import make_concepts as mc
except ImportError:
    bpy = None

P, H = 8.0, 9.6
WHITE, GREEN, YELLOW, BLUE, PURPLE, BLACK = "#F2F2EE", "#2F9E57", "#F2C230", "#2B66C4", "#7A4FB5", "#25272A"
RED, ORANGE, SKY = "#C8312B", "#EE7F2B", "#69B7E8"

if bpy:
    def blk(gx, gy, gz, nx, ny, nh, col, studs=True, shell=False, r=1.6):
        """gx,gy theo o 8 mm, gz theo tang 9,6 mm; nh = so tang gach."""
        m = mc.mat(col, .42, shell=shell)
        mc.box("khoi", (nx * P, ny * P, nh * H), ((gx + nx / 2) * P, (gy + ny / 2) * P, (gz + nh / 2) * H), m, r=r, seg=3)
        if studs:
            for i in range(int(nx)):
                for j in range(int(ny)):
                    mc.cyl("stud", 2.4, 1.8, ((gx + i + .5) * P, (gy + j + .5) * P, (gz + nh) * H + .9), m, seg=14)

    def jack(x, y, z, col, ax="y"):
        """O jack RJ12 (6P6C) tren mat -y (ax='y') hoac -x (ax='x'): khung mau 16 x 13, mieng den 10,6 x 7,6, khuyet kheo o TREN
        (cam nguoc khong vao duoc – kieu RJ co lay)."""
        def O(sx, sy, sz, dx, dy, dz, m, r=0):
            if ax == "y":
                mc.box("jack", (sx, sy, sz), (x + dx, y - dy, z + dz), m, r=r)
            else:
                mc.box("jack", (sy, sx, sz), (x - dy, y + dx, z + dz), m, r=r)
        dk = mc.mat("#15171A", .6)
        O(16, 2.2, 13, 0, .6, 0, mc.mat(col, .4), 1.1)
        O(10.6, 3.2, 7.6, 0, 1.0, -.6, dk, .4)
        O(3.4, 3.2, 2.2, 0, 1.0, 4.6, dk, .3)
        for k in range(6):
            O(.5, 3.4, 2.6, -3.75 + k * 1.5, .8, -3.0, mc.mat("#D9B34A", .3, metal=.9))

    def plug_cable(pts, col, r=1.5):
        mc.tube("day", pts, r, mc.mat(col, .5), robot=False)

    def wheel(x, y, z, side, r=20, w=10):
        mc.cyl("banh", r, w, (x, y + side * w / 2, z), mc.mat(BLACK, .7), axis="y", rb=2.0, seg=56)
        mc.cyl("banh-nap", r * .6, 2.4, (x, y + side * (w + .3), z), mc.mat(WHITE, .4), axis="y", rb=.8, seg=40)

    def base():
        mc.reset()
        mc.box("san", (3000, 3000, 2), (0, 0, -1), mc.mat("#DDE6E2", .9))

    def cam(t, d, az=-52, el=26, lens=50):
        a, e = math.radians(az), math.radians(el)
        mc.camera((t[0] + d * math.cos(e) * math.cos(a), t[1] + d * math.cos(e) * math.sin(a), t[2] + d * math.sin(e)),
                  target=t, lens=lens)

    def shot(path, size=(1200, 800)):
        sc = bpy.context.scene
        sc.render.resolution_x, sc.render.resolution_y = size
        sc.render.filepath = str(path)
        if hasattr(sc, "eevee") and hasattr(sc.eevee, "taa_render_samples"):
            sc.eevee.taa_render_samples = 40
        bpy.ops.render.render(write_still=True)

    def xray_on():
        for m in mc.SHELL:
            m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .16
            try:
                m.surface_render_method = "BLENDED"
            except Exception:
                pass

    def inner_brain(cx, cy, z0):      # XA003 + XA004 (29 x 22.6 x 30) + bo jack (TODO)
        mc.box("xa004", (29, 22.6, 12), (cx, cy + 2, z0 + 8), mc.mat("#1F7A5A", .5), r=.6)
        mc.box("xa003", (23.2, 20, 14), (cx, cy + 2, z0 + 21), mc.mat("#2D4FA8", .5), r=.6)
        mc.box("bo-jack", (40, 3, 22), (cx, cy - 19, z0 + 16), mc.mat("#1F7A5A", .5), r=.5)

    def inner_motor(cx, cy, z0):      # LA024 12 x 52.2 x 15.5
        mc.box("motor", (52.2, 12, 15.5), (cx, cy, z0), mc.mat("#B9BEC4", .3, metal=.8), r=1)

    def face_x(x, cy, z):
        """Mat (huong +x): tam den + 2 mat trang (trong that: gach mat den 1 tang, 2 lo lo lung trang)."""
        mc.box("mat-tam", (3.2, 28, 15), (x + 1.6, cy, z), mc.mat(BLACK, .5), r=1.4)
        for s in (-1, 1):
            mc.cyl("mat", 3.8, 1.2, (x + 3.6, cy + s * 7, z + .5), mc.mat(WHITE, .35), axis="x", rb=.5, seg=28)

    # 1. XE LAP GHEP -------------------------------------------------------
    def car(xr=False, uno=False):
        base()
        blk(0, 0, 0, 10, 6, 1, WHITE)                         # de 80 x 48
        blk(0, 0, 1, 6, 6, 4, YELLOW, shell=True)              # bo nao 48 x 48 x 38,4
        blk(6, 0, 1, 4, 6, 2, RED)                             # mui do
        face_x(80, 24, 1 * H + 9)
        for gy, side in ((-4, -1), (6, 1)):
            blk(1, gy, 0, 8, 4, 4, BLUE, shell=True)           # khoi banh 64 x 32 x 38,4
            wheel(40, gy * P + (0 if side < 0 else 32), 20, side, r=20)
        # jack tren mat sau (-x) bo nao: 2 o x 2 hang; day cap noi 1 o toi khoi banh trai
        for i, y in enumerate((14, 34)):
            for j, z in enumerate((H * 2.2 + 3, H * 4 - 7)):
                jack(0, y, z, ((BLUE, BLUE), (BLUE, PURPLE))[i][j], ax="x")
        jack(8, -20, H * 2 + 6, BLUE, ax="x")
        jack(8, 68, H * 2 + 6, BLUE, ax="x")
        plug_cable([(-2.6, 14, H * 2.2 + 3), (-14, 14, H * 2.2 - 2), (-14, -8, H * 2), (5, -14, H * 2 + 4), (5.4, -20, H * 2 + 6)], BLUE)
        if xr:
            inner_brain(24, 24, H)
            for gy in (-4, 6):
                inner_motor(40, (gy + 2) * P, 20)
            xray_on()
        cam((40, 24, 30), 300, az=-140, el=24)
        return

    # 2. CUN VAY DUOI -------------------------------------------------------
    def dog():
        base()
        blk(0, 0, 0, 16, 8, 1, GREEN)                          # de 128 x 64
        blk(0, 2, 1, 6, 4, 4, BLUE, shell=True)                # khoi servo 48 x 32 x 38,4
        blk(6, 1, 1, 6, 6, 4, YELLOW, shell=True)              # bo nao = than cun
        blk(12, 2, 1, 4, 4, 4, ORANGE)                         # dau
        for s in (-1, 1):
            blk(13, 2 + (0 if s < 0 else 3), 5, 2, 1, 2, ORANGE)   # tai
        face_x(16 * P, 4 * P, 5 * H - 5)
        mc.cyl("mui", 4, 3.4, (16 * P + 3, 4 * P, 5 * H - 17), mc.mat(BLACK, .5), axis="x", rb=1, seg=28)
        # duoi: dia O30 tren hong khoi servo (-x) + thanh 2 x 10 gach (16 x 80)
        mc.cyl("duoi-dia", 15, 4, (-2, 4 * P, 3 * H + 6), mc.mat(WHITE, .4), axis="x", rb=1.6, seg=56)
        mc.box("duoi", (4, 16, 80), (-6, 4 * P - 8, 3 * H + 6 + 30), mc.mat(RED, .42), r=1.6, rot=(math.radians(16), 0, 0))
        # jack tren bo nao (mat -y) + day cap toi jack tren khoi servo
        jack(6 * P + 14, 1 * P, 1 * H + 26, BLUE)
        jack(6 * P + 34, 1 * P, 1 * H + 26, PURPLE)
        jack(3 * P, 2 * P, 1 * H + 26, BLUE)
        plug_cable([(6 * P + 14, 1 * P - 2.6, 1 * H + 26), (6 * P + 14, -6, 1 * H + 20), (4 * P, -8, 1 * H + 16),
                    (3 * P, 2 * P - 8, 1 * H + 20), (3 * P, 2 * P - 2.6, 1 * H + 26)], BLUE)
        cam((62, 30, 40), 330, az=-62, el=24)

    # 3. QUAT + DEN -----------------------------------------------------------
    def fan():
        base()
        blk(0, 0, 0, 10, 8, 1, WHITE)
        blk(0, 1, 1, 6, 6, 4, YELLOW, shell=True)              # bo nao
        blk(6, 2, 1, 4, 4, 6, BLUE, shell=True)                # khoi motor 32 x 32 x 57,6
        blk(1, 2, 5, 4, 4, 2, PURPLE, shell=True)              # khoi den
        mc.cyl("den-chao", 14, 22, (24, 4 * P, 7 * H + 14), mc.mat("#FFF4C8", .25, emit=1.4), rb=6, seg=48, r2=12)
        cx, cz = 10 * P + 8, 4.4 * H + 8
        mc.cyl("truc", 6, 10, (cx - 4, 5 * P, cz), mc.mat(WHITE, .4), axis="x", rb=1.6, seg=40)
        for k in range(3):
            a = math.radians(k * 120 + 20)
            mc.box("canh", (3, 14, 30), (cx + 2, 5 * P - math.sin(a) * 17, cz + math.cos(a) * 17), mc.mat(RED, .45), r=1.4, rot=(a, 0, 0))
        bpy.ops.mesh.primitive_torus_add(major_radius=34, minor_radius=3, major_segments=64, minor_segments=14,
                                          location=(cx + 2, 5 * P, cz), rotation=(0, math.pi / 2, 0))
        bpy.context.object.data.materials.append(mc.mat(WHITE, .42))
        jack(14, 1 * P, 1 * H + 26, BLUE)
        jack(34, 1 * P, 1 * H + 26, PURPLE)
        jack(8 * P, 2 * P, 3 * H + 6, BLUE)
        plug_cable([(14, 1 * P - 2.6, 1 * H + 26), (14, -8, 1 * H + 14), (6 * P, -10, 1 * H + 10),
                    (8 * P, 2 * P - 9, 3 * H), (8 * P, 2 * P - 2.6, 3 * H + 6)], BLUE)
        cam((60, 40, 50), 360, az=-48, el=26)

    # Khoi bo nao UNO (phuong an re) ---------------------------------------------
    def uno():
        base()
        blk(0, 0, 0, 12, 10, 1, WHITE)                         # de 96 x 80
        blk(1, 1, 1, 10, 8, 4, YELLOW, shell=True)             # bo nao UNO 80 x 64 x 38,4
        cx, cy = 6 * P, 5 * P
        mc.box("uno", (68.6, 53.3, 2), (cx, cy, H + 8), mc.mat("#1B6FA8", .5), r=.8)           # TODO do bo that
        mc.box("uno-usb", (12, 16, 11), (cx - 28, cy + 14, H + 14), mc.mat("#B9BEC4", .3, metal=.8))
        mc.box("mach-dc-servo", (60, 44, 10), (cx + 2, cy, H + 20), mc.mat("#1F7A5A", .5), r=.6)
        mc.box("bo-jack", (64, 3, 20), (cx, cy - 27.5, H + 20), mc.mat("#1F7A5A", .5), r=.5)
        for i, x in enumerate((26, 42, 58, 74)):
            for j, z in enumerate((H * 2.2 + 3, H * 4 - 7)):
                jack(x, 1 * P, z, (BLUE, BLUE, PURPLE, BLUE)[i] if j == 0 else (BLUE, PURPLE, PURPLE, YELLOW)[i])
        xray_on()
        cam((50, 40, 24), 330, az=-50, el=30)

    # So sanh: gach LEGO nho / chot Technic / khoi dien tu -----------------------
    def parts():
        base()
        for k, (nx, ny) in enumerate(((1, 1), (2, 2), (2, 4))):
            blk(k * 6, 0, 0, nx, ny, 1, (RED, ORANGE, GREEN)[k])
        # chot Technic nho (O4,6 x 15,7) vs chot dau nam O22
        for k in range(3):
            mc.cyl("chot", 2.3, 15.7, (8 + k * 8, 30, 8), mc.mat(BLACK, .5), axis="y", seg=16)
        mc.cyl("chot-nam", 11, 4, (70, 26, 2), mc.mat(SKY, .45), axis="y", rb=1.2, seg=40)
        mc.cyl("chot-than", 2.3, 15, (70, 36, 2), mc.mat(SKY, .45), axis="y", seg=16)
        blk(10, 6, 0, 6, 6, 4, YELLOW)
        blk(18, 6, 0, 6, 4, 4, BLUE)
        cam((120, 22, 16), 320, az=-55, el=28)

    JOBS = (("car", lambda: car(False)), ("car-xray", lambda: car(True)), ("dog", dog), ("fan", fan), ("uno", uno),
            ("parts", parts))

    def entry():
        OUT.mkdir(exist_ok=True)
        for name, f in JOBS:
            f()
            shot(OUT / ("model-%s.png" % name))
            print("RENDER", name)


def run():
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "-P", str(Path(__file__).resolve())],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    sys.stdout.write("\n".join(l for l in r.stdout.splitlines() if l.startswith(("RENDER", "Error", "Traceback")) or "Error" in l) + "\n")
    if r.returncode != 0 or "Traceback" in r.stdout + r.stderr:
        sys.stderr.write(r.stdout[-2500:] + r.stderr[-2500:])
        raise SystemExit("Blender loi")


if __name__ == "__main__":
    entry() if bpy else run()
