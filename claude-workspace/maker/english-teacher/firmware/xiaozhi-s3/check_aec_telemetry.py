# Gate gui so lieu AEC ve may chu (Claude viet 2026-11-30, executor KHONG sua). Spec: spec-aec-telemetry.md
# Chay: python check_aec_telemetry.py   (sau sync.ps1 + build.ps1)
import re, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
H = Path(__file__).resolve().parent
B = H / "boards" / "stlab-s3"
fails = []
def need(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
def read(p):
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""

cfg = read(B / "config.h")
code = "\n".join(read(p) for p in sorted(B.glob("*.cc")) + sorted(B.glob("*.h")))
pat = "\n".join(read(p) for p in sorted((H / "patches").glob("*.patch")))
need(re.search(r"#define\s+STLAB_AEC_TELEM_MS\s+2000\b", cfg) is not None, "STLAB_AEC_TELEM_MS 2000")
need(re.search(r"#define\s+STLAB_AEC_TELEM\s+1\b", cfg) is not None, "STLAB_AEC_TELEM 1")
need("notifications/stlab_aec" in code, "gui notifications/stlab_aec")
for k in ("up", "st", "delay", "mic", "ref", "out", "clip", "vad", "lag", "corr", "heap", "psram"):
    need(re.search(r'\\"%s\\":' % k, code) is not None, 'truong "%s" trong JSON' % k)
need("STLAB_AEC_TELEM_MS" in code, "chu ky dung macro")
need(re.search(r"SendMcpMessage\s*\(", code) is not None, "dung SendMcpMessage")
need("vad_state" in code + pat, "lay vad_state cua AFE")
need(re.search(r"\[AEC\] delay=%d ms rms mic=%d ref=%d afe_out=%d clip=%u", code) is not None, "log serial [AEC] cu giu nguyen")
# hook am thanh khong goi mang/JSON
hook = re.search(r'stlab_afe_out_hook\([^)]*\)\s*\{([\s\S]*?)\n\}', code)
need(hook is not None and "SendMcpMessage" not in hook.group(1) and "snprintf" not in hook.group(1),
     "hook AFE khong goi SendMcpMessage/snprintf (task am thanh)")
old = {"0001", "0002", "0003", "0004"}
r = subprocess.run(["git", "diff", "--name-only", "HEAD", "--", "patches"], cwd=H, capture_output=True, text=True)
changed = [l for l in r.stdout.split() if any(o in l for o in old)]
need(not changed, "khong sua patch 0001-0004 (%s)" % changed)
need(re.search(r"\)\s*(const\s*)?(override\s*)?\{\s*\}", code) is None, "khong co khoi lenh rong")

_v = tuple(int(x) for x in read(H / "VERSION").strip().split(".")) if (H / "VERSION").exists() else ()
need(_v == (2, 5, 2, 17), "VERSION = 2.5.2.17")
bin_ = H / "build-src" / "build" / "xiaozhi.bin"
srcs = [p for p in list(B.glob("*.cc")) + list(B.glob("*.h"))] + [H / "VERSION"]
need(bin_.exists() and all(bin_.stat().st_mtime > s.stat().st_mtime for s in srcs), "xiaozhi.bin moi hon ma nguon")
blog = read(H / "build.log")
need(bool(blog) and "error:" not in blog, "build.log khong loi")
need(bin_.exists() and b"notifications/stlab_aec" in bin_.read_bytes(), "chuoi notifications/stlab_aec co trong xiaozhi.bin")

for g in ("check_s3.py", "check_logo.py"):
    r = subprocess.run([sys.executable, str(H / g)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    need(r.returncode == 0, g + " PASS" + ("" if r.returncode == 0 else ": " + " | ".join(l for l in r.stdout.splitlines() if l.startswith("FAIL"))[:400]))

print("\nKET QUA:", "PASS" if not fails else "FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
