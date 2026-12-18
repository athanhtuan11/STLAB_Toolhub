"""1 LENH cho he gach STLab ban mau giao: dung moi chi tiet (song song) -> cat lop + xuat CAD.
  python run_all.py            dung + cat lop + CAD nhanh (.3mf)
  python run_all.py --fast     VONG SUA: SolidCraft --validation off (nhanh ~1,4x, chua kiem hop le SMLib) - khong dung de phat hanh
  python run_all.py --release  + .sc/.step/.blend lap rap (truoc khi bao Tuan do); cam di cung --fast
  python run_all.py --no-slice chi dung + kiem hinh hoc
  python run_all.py --hub      them hub chung (../../hub/solidcraft/build_hub.py + bàn in hub) - lau hon ~1 ph
  python run_all.py --force    bo cache dung (dung lai moi khoi)
Cache dung (2026-12-18): khoi co script + brick_lib + brick-system.json + file params/STL no doc + ban CLI + che do KHONG DOI
-> bo qua, in lai dong ket qua cu. Cat lop + xuat CAD da co cache rieng (slice.py, export_cad.py).
Do luong: moi lan chay ghi 1 dong vao maker/stlab-goedu/metrics/runs.jsonl (tools/metrics/runlog.py; xem: python
tools/metrics/runlog.py maker/stlab-goedu/metrics).
Doi so chung -> sua brick-system.json roi chay lenh nay. Skill: stlab-brick-block."""
import ctypes, hashlib, json, os, re, subprocess, sys, time
T0 = time.time()
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
GOEDU = os.path.abspath(os.path.join(HERE, '..', '..'))
HUB = os.path.join(GOEDU, 'hub', 'solidcraft')
PY = sys.executable
sys.path.insert(0, os.path.join(WS, 'tools', 'metrics'))
from runlog import RunLog  # noqa: E402
from brick_lib import CLI  # noqa: E402

A = sys.argv[1:]
FAST, RELEASE, FORCE = '--fast' in A, '--release' in A, '--force' in A
if FAST and RELEASE:
    sys.exit('--release phai kiem hop le day du: bo --fast')
BUILDS = [(HERE, b) for b in ['build_bricks.py', 'build_light_block.py', 'build_servo_block.py', 'build_motor_block.py',
                              'build_touch_block.py', 'build_tt_motor_block.py']]   # them khoi moi vao day
PDIR = 'maker/stlab-goedu/level-1-preschool/print/'
YAMLS = [PDIR + y for y in ['print-preschool-bricks.yaml', 'print-preschool-light.yaml', 'print-preschool-servo.yaml',
                            'print-preschool-motor.yaml', 'print-preschool-touch.yaml', 'print-preschool-tt-motor.yaml']]
SC1 = 'maker/stlab-goedu/level-1-preschool/solidcraft/'
ASMS = [(SC1 + d, n) for d, n in [('asm-light', 'light-block'), ('asm-servo', 'servo-block'), ('asm-motor', 'motor-block'),
                                  ('asm-touch', 'touch-block'), ('asm-tt-motor', 'tt-motor-block')]]
if '--hub' in A:
    BUILDS.insert(0, (HUB, 'build_hub.py'))        # lau nhat -> vao hang doi truoc
    YAMLS.append('maker/stlab-goedu/hub/print/print-hub.yaml')
    ASMS.append(('maker/stlab-goedu/hub/solidcraft/asm-hub', 'hub'))
MODE = 'fast' if FAST else ('release' if RELEASE else 'normal')
RL = RunLog(os.path.join(GOEDU, 'metrics'), 'stlab-goedu/level-1' + ('+hub' if '--hub' in A else ''), mode=MODE, cwd=HERE)


def _md5(path, h):
    h.update(os.path.basename(path).encode())
    with open(path, 'rb') as f:
        h.update(f.read())


def build_key(d, b):
    """Khoa cache: script + brick_lib + brick-system.json + file cung thu muc ma script nhac ten (params .json, module .py)
    + STL ngoai ghi trong params (khoa 'stl') + ban CLI (kich thuoc + mtime exe) + che do."""
    h = hashlib.md5()
    src = open(os.path.join(d, b), encoding='utf-8').read()
    deps = {os.path.join(d, b), os.path.join(HERE, 'brick_lib.py'), os.path.join(HERE, 'brick-system.json')}
    for f in os.listdir(d):
        stem = f[:-3] if f.endswith('.py') else f
        if f != b and (f.endswith('.json') or f.endswith('.py')) and re.search(r'\b%s\b' % re.escape(stem), src):
            deps.add(os.path.join(d, f))
    stls = set()

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == 'stl' and isinstance(v, str):
                    stls.add(os.path.join(WS, v))
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    for p in sorted(deps):
        if p.endswith('.json'):
            try:
                walk(json.load(open(p, encoding='utf-8')))
            except ValueError:
                pass
    for p in sorted(deps) + sorted(s for s in stls if os.path.exists(s)):
        _md5(p, h)
    st = os.stat(CLI)
    h.update(('%s|%d|%d' % (MODE == 'fast', st.st_size, int(st.st_mtime))).encode())
    return h.hexdigest()


def run(cmd, cwd, step, cache=None):
    r = RL.run(step, cmd, cwd=cwd, cache_fn=(lambda out: cache) if cache else None)
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()


def build(job):
    d, b = job
    cf = os.path.join(d, 'build', b[:-3] + '.buildhash')
    key = build_key(d, b)
    if not FORCE and os.path.exists(cf):
        old = json.load(open(cf, encoding='utf-8'))
        if old.get('key') == key:
            RL.add(b, 0.0, 0, cache='hit')
            return b, 0, ['(cache) ' + old.get('last', '')]
    rc, lines = run([PY, b] + (['--fast'] if FAST else []), d, b, cache='miss')
    if rc == 0:
        os.makedirs(os.path.dirname(cf), exist_ok=True)
        json.dump({'key': key, 'last': lines[-1] if lines else ''}, open(cf, 'w', encoding='utf-8'))
    elif os.path.exists(cf):
        os.remove(cf)
    return b, rc, lines


def free_gb():
    class MS(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in
                    ("tot", "avail", "totPF", "availPF", "totV", "availV", "availExt")]
    ms = MS(); ms.dwLength = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(ms))
    return ms.avail / 2 ** 30


with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(build, BUILDS))
bad = 0
for b, rc, lines in res:
    fails = [l for l in lines if 'FAIL' in l or 'LOI' in l]
    print('%-24s %s' % (b, lines[-1] if lines else '?'))
    for l in fails:
        print('   ', l)
    bad += rc != 0
if bad:
    RL.finish()
    sys.exit('DUNG LOI -> sua roi chay lai')

# Cat lop 2 ban cung luc: moi memjob chi duoc nua RAM trong (tong <= RAM trong - 10 % du phong, Tuan 2026-12-12)
reserve = '%.1f' % max(3.0, free_gb() / 2)
if '--no-slice' not in A:
    def sl(y):
        return y, run([PY, 'tools/print/scripts/memjob.py', reserve, '--', PY, 'tools/print/scripts/slice.py', y], WS,
                      'slice ' + os.path.basename(y))
    with ThreadPoolExecutor(2) as ex:
        for y, (rc, lines) in ex.map(sl, YAMLS):
            print('SLICE %s' % os.path.basename(y))
            for l in lines:
                if any(k in l for k in ('PASS', 'WARN', 'FAIL', 'KET LUAN', 'LOI')):
                    print('   ', l.strip())
            bad += rc != 0


def cad(job):
    d, name = job
    args = [PY, 'tools/cad-export/export_cad.py', d, name] + ([] if RELEASE else ['--fast'])
    return name, run(args, WS, 'cad ' + name)


with ThreadPoolExecutor(2) as ex:
    for name, (rc, lines) in ex.map(cad, ASMS):
        print('CAD %s: %s' % (name, ' | '.join(lines[-4:])))
        bad += rc != 0
for w in RL.finish() or []:
    print(w)
print('TONG %.0f s (%s)%s' % (time.time() - T0, MODE, '' if not bad else ' - CO LOI'))
sys.exit(1 if bad else 0)
