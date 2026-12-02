"""Buoc 0 – ban mau giao: 3 concept mo hinh lap ghep (Blender bpy) + xray + dung cu thu vat nho.
Chay:  python make_models.py   (goi Blender nen).  Dung lai ha tang ../make_concepts.py (khong sua).
Luoi stud P=16 mm, cao H=19 mm la GIA DINH kieu Duplo (TODO do/thu in that). Loi ben trong chi la uoc luong tu bbox components.yaml.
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

P, H = 16.0, 19.0
WHITE, GREEN, YELLOW, BLUE, PURPLE, BLACK = "#F2F2EE", "#2F9E57", "#F2C230", "#2B66C4", "#7A4FB5", "#25272A"

if bpy:
    def blk(gx, gy, gz, nx, ny, nh, col, studs=True, r=3.0, shell=False):
        m = mc.mat(col, .42, shell=shell)
        mc.box("khoi", (nx * P, ny * P, nh * H), ((gx + nx / 2) * P, (gy + ny / 2) * P, (gz + nh / 2) * H), m, r=r, seg=4)
        if studs:
            for i in range(int(nx)):
                for j in range(int(ny)):
                    mc.cyl("stud", 4.7, 4.6, ((gx + i + .5) * P, (gy + j + .5) * P, (gz + nh) * H + 2.3), m, rb=1.1, seg=28)

    def port(x, y, z, col):
        mc.cyl("o-cam", 6.4, 2.4, (x, y - 1.0, z), mc.mat(col, .4), axis="y", rb=.7, seg=36)
        mc.cyl("o-lo", 3.6, 2.8, (x, y - 1.3, z), mc.mat("#1A1C1F", .6), axis="y", seg=24)

    def wheel(x, y, z, side, r=26, w=14):
        mc.cyl("banh", r, w, (x, y + side * w / 2, z), mc.mat(GREEN, .5), axis="y", rb=3.5, seg=64)
        mc.cyl("banh-nap", r * .55, 3, (x, y + side * (w + .4), z), mc.mat(WHITE, .4), axis="y", rb=1.0, seg=48)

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
            sc.eevee.taa_render_samples = 48
        bpy.ops.render.render(write_still=True)

    def inner(cx, cy, z0, kind):
        if kind == "brain":     # XA003+XA004 29 x 22.6 x 30 (components.yaml)
            mc.box("xa004", (29, 22.6, 12), (cx, cy, z0 + 8), mc.mat("#1F7A5A", .5), r=.6)
            mc.box("xa003", (23.2, 20, 14), (cx, cy, z0 + 21), mc.mat("#2D4FA8", .5), r=.6)
        elif kind == "motor":   # LA024 12 x 52.2 x 15.5
            mc.box("motor", (52.2, 12, 15.5), (cx, cy, z0 + 9), mc.mat("#B9BEC4", .3, metal=.8), r=1)

    def xray_on():
        for m in mc.SHELL:
            m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .17
            try:
                m.surface_render_method = "BLENDED"
            except Exception:
                pass

    def face_y(cx, y, z, sp=8):
        """Mat nhin ve +y: tam den 30x4x15 + 2 mat trang."""
        mc.box("mat-tam", (30, 4, 15), (cx, y + 2, z), mc.mat(BLACK, .5), r=2.2)
        for s in (-1, 1):
            mc.cyl("mat", 4.6, 1.6, (cx + s * sp, y + 4.4, z + .5), mc.mat(WHITE, .35), axis="y", rb=.6, seg=28)

    def face_x(x, cy, z, sp=7):
        """Mat nhin ve +x."""
        mc.box("mat-tam", (4, 26, 15), (x + 2, cy, z), mc.mat(BLACK, .5), r=2.2)
        for s in (-1, 1):
            mc.cyl("mat", 4.4, 1.6, (x + 4.4, cy + s * sp, z + .5), mc.mat(WHITE, .35), axis="x", rb=.6, seg=28)

    # 1. XE CYBERBRICK ---------------------------------------------------
    def car(xr=False):
        base()
        blk(0, 0, 0, 3, 5, 1, WHITE)                       # san xe 48 x 80
        blk(0, 0, 1, 3, 3, 2, YELLOW, shell=True)           # bo nao 48 x 48 x 38
        for x, c in ((9, BLUE), (19, BLUE), (29, BLUE), (39, PURPLE)):
            port(x, 0, H + 14, c)
        blk(0, 3, 1, 3, 2, 1, GREEN)                        # mui xe
        face_y(24, 80, H + 9.5)
        for gy, side in ((-2, -1), (5, 1)):
            blk(0, gy, 0, 4, 2, 1, BLUE, shell=True)        # khoi banh 64 x 32
            wheel(2 * P, (gy + (0 if side < 0 else 2)) * P, 28, side, r=28)
        mc.cyl("chan-truot", 11, 8, (24, 79, 4), mc.mat(WHITE, .4), rb=3, seg=40)
        if xr:
            inner(24, 24, H, "brain")
            for gy in (-2, 5):
                inner(2 * P, (gy + 1) * P, 0, "motor")
            xray_on()
        cam((30, 40, 22), 360, az=58, el=26)

    # 2. CUN VAY DUOI ------------------------------------------------------
    def dog():
        base()
        blk(0, 0, 0, 7, 4, 1, WHITE)                        # de 112 x 64
        blk(0, 1, 1, 2, 2, 2, BLUE, shell=True)             # khoi servo
        blk(2, 0.5, 1, 3, 3, 2, YELLOW, shell=True)         # bo nao = than cun
        blk(5, 1, 1, 2, 2, 2, WHITE)                        # dau
        for x, c in ((2 * P + 9, BLUE), (2 * P + 24, PURPLE)):
            port(x, 0.5 * P, H + 14, c)
        for s in (-1, 1):
            mc.box("tai", (14, 5, 20), (6 * P, 2 * P + s * 14, 3 * H + 8), mc.mat(GREEN, .42), r=2.4)
        face_x(7 * P, 2 * P, 2 * H - 4)
        mc.cyl("mui", 5.5, 4, (7 * P + 4, 2 * P, 2 * H - 14), mc.mat(BLACK, .5), axis="x", rb=1.2, seg=28)
        mc.cyl("duoi-dia", 15, 6, (-3, 2 * P, 2 * H), mc.mat(WHITE, .4), axis="x", rb=2, seg=56)
        mc.box("duoi", (8, 12, 62), (-9, 2 * P - 8, 2 * H + 22), mc.mat(WHITE, .4), r=3, rot=(math.radians(14), 0, 0))
        mc.box("duoi-dau", (8, 12, 14), (-9, 2 * P - 18, 2 * H + 58), mc.mat(GREEN, .4), r=3, rot=(math.radians(14), 0, 0))
        cam((52, 32, 40), 340, az=-62, el=22)

    # 3. QUAT + DEN ----------------------------------------------------------
    def fan():
        base()
        blk(0, 0, 0, 5, 4, 1, WHITE)
        blk(0, 0, 1, 3, 3, 2, YELLOW, shell=True)           # bo nao
        for x, c in ((9, BLUE), (19, BLUE), (29, PURPLE)):
            port(x, 0, H + 14, c)
        blk(3, 0.5, 1, 2, 3, 3, BLUE, shell=True)           # khoi motor 32 x 48 x 57
        blk(0, 3, 1, 3, 1, 1, WHITE)
        mc.cyl("den-de", 18, 8, (24, 24, 3 * H + 4), mc.mat(PURPLE, .42), rb=2.5, seg=56)
        mc.cyl("den-chao", 17, 26, (24, 24, 3 * H + 21), mc.mat("#FFF4C8", .25, emit=1.4), rb=8, seg=56, r2=15)
        cx, cz = 5 * P + 6, 2.1 * H + 8
        mc.cyl("truc", 8, 12, (cx, 2 * P, cz), mc.mat(WHITE, .4), axis="x", rb=2, seg=40)
        for k in range(3):
            a = math.radians(k * 120 + 20)
            mc.box("canh", (4, 16, 38), (cx + 8, 2 * P - math.sin(a) * 20, cz + math.cos(a) * 20), mc.mat(GREEN, .45), r=1.8,
                   rot=(a, 0, 0))
        bpy.ops.mesh.primitive_torus_add(major_radius=46, minor_radius=4, major_segments=64, minor_segments=14,
                                          location=(cx + 8, 2 * P, cz), rotation=(0, math.pi / 2, 0))
        bpy.context.object.data.materials.append(mc.mat(WHITE, .42))
        cam((60, 34, 55), 380, az=-48, el=26)

    # Dung cu thu vat nho -----------------------------------------------------
    def gauge():
        base()
        blk(0, 0, 0, 2, 2, 1, WHITE)                        # vat nho nhat 32 x 32 x 19 (+ stud)
        blk(3, 0, 0, 2, 1, 1, GREEN)                        # 1 x 2 SE LOT ong
        o = mc.cyl("ong-thu", 15.85, 57, (150, 16, 28.5), mc.mat("#9BB7C9", .2), seg=64)
        mt = o.data.materials[0]
        mt.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .3
        try:
            mt.surface_render_method = "BLENDED"
        except Exception:
            pass
        cam((75, 16, 22), 330, az=-55, el=24)

    JOBS = (("car", lambda: car(False)), ("car-xray", lambda: car(True)), ("dog", dog), ("fan", fan), ("gauge", gauge))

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
