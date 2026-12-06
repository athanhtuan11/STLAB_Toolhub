"""1 LENH cho he gach STLab ban mau giao: dung moi chi tiet (song song) -> cat lop + xuat CAD.
  python run_all.py            dung + cat lop + CAD nhanh (.3mf)
  python run_all.py --release  + .sc/.step/.blend lap rap (truoc khi bao Tuan do)
  python run_all.py --no-slice chi dung + kiem hinh hoc
Doi so chung -> sua brick-system.json roi chay lenh nay. Skill: stlab-brick-block."""
import subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
PY = sys.executable
BUILDS = ['build_bricks.py', 'build_light_block.py', 'build_servo_block.py', 'build_motor_block.py', 'build_brain_block.py', 'build_touch_block.py', 'build_tt_motor_block.py']   # them khoi moi vao day
YAMLS = ['print-preschool-bricks.yaml', 'print-preschool-light.yaml', 'print-preschool-servo.yaml', 'print-preschool-motor.yaml', 'print-preschool-brain.yaml', 'print-preschool-touch.yaml', 'print-preschool-tt-motor.yaml']
ASMS = [('asm-light', 'light-block'), ('asm-servo', 'servo-block'), ('asm-motor', 'motor-block'), ('asm-brain', 'brain-block'), ('asm-touch', 'touch-block'), ('asm-tt-motor', 'tt-motor-block')]


def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    lines = (r.stdout + r.stderr).strip().splitlines()
    return r.returncode, lines


with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(lambda b: (b, run([PY, b], HERE)), BUILDS))
bad = 0
for b, (rc, lines) in res:
    fails = [l for l in lines if 'FAIL' in l or 'LOI' in l]
    print('%-24s %s' % (b, lines[-1] if lines else '?'))
    for l in fails:
        print('   ', l)
    bad += rc != 0
if bad:
    sys.exit('DUNG LOI -> sua roi chay lai')
if '--no-slice' not in sys.argv:
    for y in YAMLS:
        rc, lines = run([PY, 'tools/print/scripts/memjob.py', '3', '--', PY, 'tools/print/scripts/slice.py',
                         'maker/stlab-goedu/level-1-preschool/print/' + y], WS)
        for l in lines:
            if any(k in l for k in ('PASS', 'WARN', 'FAIL', 'KET LUAN', 'LOI')):
                print('   ', l.strip())
for d, name in ASMS:
    args = [PY, 'tools/cad-export/export_cad.py', os.path.join('maker/stlab-goedu/level-1-preschool/solidcraft', d), name]
    if '--release' not in sys.argv:
        args.append('--fast')
    rc, lines = run(args, WS)
    print('CAD %s: %s' % (name, ' | '.join(lines[-4:])))
