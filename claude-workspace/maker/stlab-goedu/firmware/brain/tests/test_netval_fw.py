"""Gate firmware hub: main/netval.c (thuan C) dung tung ca protocol/golden-net.json (PROTOCOL muc 16).

Bo qua ca `bars` (chi app) va gia tri khong phai chuoi (so/None: firmware kiem cJSON_IsString truoc khi goi netval).
Bien dich bang zig nhu test_golden_v4_fw.py.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

BRAIN = Path(__file__).resolve().parents[1]
PROTO = BRAIN.parents[1] / "protocol"
OUT = BRAIN / ".host-build"
EXE = OUT / "run_netval.exe"
GOLDEN = json.loads((PROTO / "golden-net.json").read_text(encoding="utf-8"))
KINDS = ("ssid", "pass", "name", "color")
CASES = [(k, v, ok) for k in KINDS for v, ok in GOLDEN[k] if isinstance(v, str)]


@pytest.fixture(scope="module")
def exe():
    OUT.mkdir(exist_ok=True)
    if EXE.exists():
        EXE.unlink()
    cmd = [sys.executable, "-m", "ziglang", "cc", "-std=c11", "-O1", "-Wall", "-Werror", f"-I{BRAIN / 'main'}",
           str(BRAIN / "tests" / "run_netval.c"), str(BRAIN / "main" / "netval.c"), "-o", str(EXE)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode == 0, "bien dich loi:\n" + r.stderr[-3000:]
    return EXE


def run_lines(exe, items, tmp_path):
    f = tmp_path / "in.txt"
    f.write_text("".join(f"{k} {s.encode('utf-8').hex()}\n" for k, s in items), encoding="ascii")
    r = subprocess.run([str(exe), str(f)], capture_output=True, text=True, timeout=20)
    assert r.returncode == 0, r.stderr
    return [ln == "1" for ln in r.stdout.split()]


def test_golden_net_has_enough_cases():
    assert len(CASES) >= 40
    assert not any("\x00" in v for _, v, _ in CASES)


def test_golden_net_all(exe, tmp_path):
    got = run_lines(exe, [(k, v) for k, v, _ in CASES], tmp_path)
    assert len(got) == len(CASES)
    bad = [(k, v, ok, g) for (k, v, ok), g in zip(CASES, got) if ok != g]
    assert not bad, f"lech golden: {bad[:5]}"


@pytest.mark.parametrize("kind,val,ok", CASES, ids=lambda x: None)
def test_golden_net_each(exe, kind, val, ok, tmp_path):
    assert run_lines(exe, [(kind, val)], tmp_path) == [ok]


def test_utf8_filter(exe, tmp_path):
    items = [("utf8", "Trường Cây Nho"), ("utf8", "abc"), ("utf8", "😀")]
    assert run_lines(exe, items, tmp_path) == [True, True, True]
    f = tmp_path / "bad.txt"
    f.write_text("utf8 c328\nutf8 ff\nutf8 e282\nutf8 c080\n", encoding="ascii")   # sai: lead c3 + '(' ; ff ; cut ; overlong
    r = subprocess.run([str(exe), str(f)], capture_output=True, text=True, timeout=20)
    assert r.stdout.split() == ["0", "0", "0", "0"]
