"""Test pull_log.py khong can mang: python test/test_pull_log.py"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pull_log as p

A = "1|+0s BOOT 1.5.2: MAT NGUON / cap dien lai (mat log cu) | 1|+6s phao CAN | 1|10:00:01 BOM=1 VBON=1 VTUOI=0"
L = p.split_lines(A)
assert len(L) == 3 and L[0].endswith("(mat log cu)"), L
assert p.split_lines("…") == [] and p.split_lines(None) == []
assert p.new_lines([], L) == (L, False)
assert p.new_lines(L, L) == ([], False)
assert p.new_lines(L, L[1:] + ["2|+0s BOOT"]) == (["2|+0s BOOT"], False)
assert p.new_lines(L, ["9|x"]) == (["9|x"], True)
# dong trung chu (BOM=1 lap lai) khong bi nuot
assert p.new_lines(["1|a", "1|b"], ["1|a", "1|b", "1|b"]) == (["1|b"], False)

with tempfile.TemporaryDirectory() as d:
    w = p.Writer(Path(d))
    dev = {p.P_LOG: A, p.P_BOOT: "MAT NGUON", p.P_PANIC: "Chưa có", p.P_HEALTH: "…"}
    w.update(dev)
    w.update(dev)  # khong doi -> khong ghi them
    dev[p.P_LOG] = A + " | 2|+0s BOOT 1.5.2: LOI PHAN MEM (panic)"
    dev[p.P_PANIC] = "lan 1 ban 1.5.2 task esp_timer: abort() bt 0x400d9d7c"
    w.update(dev)
    out = next(Path(d).glob("pump-*.txt")).read_text(encoding="utf-8")
assert out.count("BOM=1") == 1 and out.count("MAT NGUON\n") == 1 and "2|+0s BOOT" in out
if (p.HERE / "elf/pump_control-1.5.2.elf").exists():
    assert "water_tick_cb at" in out and "app_main.c" in out, out
print("test_pull_log: PASS")
