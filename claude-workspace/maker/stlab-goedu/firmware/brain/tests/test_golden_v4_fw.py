"""Gate firmware hub v4: thong dich C (main/prog4.c) cho dung tung ca golden-v4.json + mo phong thoi gian chay (main/run4.c).

Bien dich bang zig (pip ziglang trong ../.venv-host), nhu test_golden_fw.py:
  run_golden4.exe <file>  -> {"ok","norm","expand","mismatch"} | {"ok":false,"err"}   (validate + expand + mismatches4)
  run_sim4.exe <file>     -> nhat ky chay voi dong ho ao (motor/servo/den/ma tran/loa/su kien/nut)
  run_sim4.exe id <mV>... -> loai khoi theo nguong ADC
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

BRAIN = Path(__file__).resolve().parents[1]
PROTO = BRAIN.parents[1] / "protocol"
CJSON = Path(r"C:\Espressif\frameworks\esp-idf-v5.5.4\components\json\cJSON")
OUT = BRAIN / ".host-build"
EXE_G = OUT / "run_golden4.exe"
EXE_S = OUT / "run_sim4.exe"
CASES = json.loads((PROTO / "golden-v4.json").read_text(encoding="utf-8"))["cases"]


def build(exe, mains):
    OUT.mkdir(exist_ok=True)
    if exe.exists():
        exe.unlink()
    src = [BRAIN / "tests" / mains, BRAIN / "main" / "prog4.c", BRAIN / "main" / "prog.c", CJSON / "cJSON.c"]
    if mains == "run_sim4.c":
        src.append(BRAIN / "main" / "run4.c")
    cmd = [sys.executable, "-m", "ziglang", "cc", "-std=c11", "-O1", "-Wall", "-Werror", "-Wno-unused-function",
           f"-I{BRAIN / 'main'}", f"-I{CJSON}", *map(str, src), "-o", str(exe)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode == 0, "bien dich loi:\n" + r.stderr[-3000:]
    return exe


@pytest.fixture(scope="module")
def golden():
    return build(EXE_G, "run_golden4.c")


@pytest.fixture(scope="module")
def sim():
    return build(EXE_S, "run_sim4.c")


def run_json(exe, wrap, tmp_path):
    f = tmp_path / "case.json"
    f.write_text(json.dumps(wrap), encoding="utf-8")
    r = subprocess.run([str(exe), str(f)], capture_output=True, text=True, timeout=20)
    assert r.returncode == 0, r.stderr
    lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
    assert len(lines) == 1, f"can 1 dong JSON, nhan {r.stdout[:300]!r}"
    return json.loads(lines[0])


def test_golden_v4_has_enough_cases():
    assert len(CASES) >= 90


@pytest.mark.parametrize("case", CASES, ids=lambda c: "v4-" + c["name"])
def test_golden_v4(golden, case, tmp_path):
    got = run_json(golden, {"doc": case["doc"], "ports": case.get("ports", {})}, tmp_path)
    if not case["ok"]:
        assert got == {"ok": False, "err": case["err"]}
        return
    assert got["ok"] is True
    assert got["norm"] == case["norm"]
    assert got["expand"] == case["expand"]
    assert got["mismatch"] == case["mismatch"]


def test_goldens_v4_fresh():
    r = subprocess.run([sys.executable, str(PROTO / "make_golden_v4.py"), "--check"], capture_output=True, text=True, cwd=PROTO)
    assert r.returncode == 0, f"make_golden_v4.py --check: {r.stdout[-500:]}{r.stderr[-500:]}"


# ---------------------------------------------------------------- mo phong thoi gian chay
HUB = {"A": "motor", "B": "motor", "C": "button", "D": "servo"}


def B(i, op, **kw):
    d = {"id": i, "op": op}
    d.update(kw)
    return d


def simulate(sim, tmp_path, prog, on=None, script=None, ports=None):
    doc = {"v": 4, "prog": prog}
    if on is not None:
        doc["on"] = on
    return run_json(sim, {"doc": doc, "ports": ports or HUB, "script": script or []}, tmp_path)


def kinds(res, kind):
    return [e for e in res["log"] if e[1] == kind]


def steps(res):
    return [(e[0], e[2]) for e in kinds(res, "step")]


def test_sim_motor_secs_0_does_not_wait(sim, tmp_path):
    res = simulate(sim, tmp_path, [B(0, "motor_on", port="A", secs=0), B(1, "wait", secs=1)])
    assert steps(res) == [(0, 0), (0, 1)]                      # khoi sau bat dau ngay tai t=0
    motors = kinds(res, "motor")
    assert motors[0][2:] == ["A", 1, 50] and motors[0][0] == 0
    assert all(m[3] != 0 for m in motors[:1]) and len(motors) == 1   # quay mai: khong tu dung
    assert res["end"] == 1000 and kinds(res, "done")[0][2] == 0
    assert kinds(res, "alloff")                                # het prog, khong co on -> dung het


def test_sim_motor_timed_stops_after_secs(sim, tmp_path):
    res = simulate(sim, tmp_path, [B(0, "motor_on", port="B", dir=-1, speed=80, secs=2.5)])
    assert [m for m in kinds(res, "motor")] == [[0, "motor", "B", -1, 80], [2500, "motor", "B", 0, 0]]
    assert res["end"] == 2500


def test_sim_drive_left_then_stop(sim, tmp_path):
    res = simulate(sim, tmp_path, [B(0, "drive", dir="left", secs=1, speed=30)])
    ms = [(m[0], m[2], m[3], m[4]) for m in kinds(res, "motor")]
    assert ms[:2] == [(0, "A", -1, 30), (0, "B", 1, 30)]       # trai: A lui, B tien
    assert ms[2:] == [(1000, "A", 0, 0), (1000, "B", 0, 0)]


def test_sim_durations_servo_light_matrix_sound(sim, tmp_path):
    prog = [B(0, "servo", port="D", angle=150), B(1, "matrix", color=2),
            B(2, "sound", note=7, secs=0.25), B(3, "matrix_off")]
    res = simulate(sim, tmp_path, prog)
    assert steps(res) == [(0, 0), (500, 1), (700, 2), (950, 3)]
    assert [(e[0], e[2]) for e in kinds(res, "sound")] == [(700, 7), (950, -1)]
    assert res["end"] == 950


def test_sim_wait_touch_blocks_until_touch(sim, tmp_path):
    res = simulate(sim, tmp_path, [B(0, "wait_touch", port="C"), B(1, "sound")], script=[{"t": 700, "ev": "touch", "port": "C"}])
    assert steps(res) == [(0, 0), (700, 1)]
    assert kinds(res, "event")[0][2:] == ["touch", "C", 0]     # giai phong wait: run:false


def test_sim_wait_touch_wrong_port_keeps_waiting(sim, tmp_path):
    res = simulate(sim, tmp_path, [B(0, "wait_touch", port="C"), B(1, "sound")],
                   script=[{"t": 100, "ev": "touch", "port": "A"}, {"t": 900, "ev": "touch", "port": "C"}])
    assert steps(res) == [(0, 0), (900, 1)]


def test_sim_wait_btn(sim, tmp_path):
    res = simulate(sim, tmp_path, [B(0, "wait_btn"), B(1, "motor_off", port="A")], script=[{"t": 250, "ev": "btn"}])
    assert steps(res) == [(0, 0), (250, 1)]


def test_sim_when_btn_idle_runs_chain(sim, tmp_path):
    on = [B(10, "when_btn", btn="sel", body=[B(11, "sound", note=0, secs=0.5)])]
    res = simulate(sim, tmp_path, [B(0, "wait", secs=0.5)], on, [{"t": 1000, "ev": "btn"}])
    assert kinds(res, "event")[0][2:] == ["btn", " ", 1]
    assert steps(res) == [(0, 0), (1000, 11)]
    assert [e[2] for e in kinds(res, "done")] == [1, 1]        # xong chinh (armed) roi xong chuoi su kien (armed)


def test_sim_when_btn_busy_is_ignored(sim, tmp_path):
    on = [B(10, "when_btn", btn="sel", body=[B(11, "sound")])]
    res = simulate(sim, tmp_path, [B(0, "wait", secs=2)], on, [{"t": 1000, "ev": "btn"}])
    assert kinds(res, "event")[0][2:] == ["btn", " ", 0]       # dang chay chinh -> run:false
    assert steps(res) == [(0, 0)]                              # khong xep hang, khong chay chuoi su kien


def test_sim_when_touch_busy_in_event_chain(sim, tmp_path):
    on = [B(10, "when_touch", port="C", body=[B(11, "wait", secs=2)])]
    res = simulate(sim, tmp_path, [B(0, "wait")], on,
                   [{"t": 1500, "ev": "touch", "port": "C"}, {"t": 2000, "ev": "touch", "port": "C"}, {"t": 4000, "ev": "touch", "port": "C"}])
    assert [e[4] for e in kinds(res, "event")] == [1, 0, 1]    # lan 2 roi vao luc chuoi dang chay


def test_sim_stop_from_client_while_waiting(sim, tmp_path):
    res = simulate(sim, tmp_path, [B(0, "motor_on", port="A", secs=0), B(1, "wait", secs=10)], script=[{"t": 300, "ev": "stop"}])
    assert kinds(res, "stopped")[0][2] == "client" and kinds(res, "stopped")[0][0] == 300
    assert kinds(res, "alloff") and not kinds(res, "done")


def test_sim_run_button_stops_when_running(sim, tmp_path):
    res = simulate(sim, tmp_path, [B(0, "wait", secs=10)], script=[{"t": 400, "ev": "run"}])
    assert kinds(res, "stopped")[0][2] == "button" and kinds(res, "stopped")[0][0] == 400


def test_sim_run_button_reruns_when_idle(sim, tmp_path):
    on = [B(10, "when_btn", body=[B(11, "wait")])]
    res = simulate(sim, tmp_path, [B(0, "wait", secs=0.5)], on, [{"t": 2000, "ev": "run"}])
    assert len(kinds(res, "started")) == 2
    assert steps(res)[:2] == [(0, 0), (2000, 0)]               # chay lai chuong trinh gan nhat


def test_sim_repeat_forever_min_10ms_per_loop(sim, tmp_path):
    res = simulate(sim, tmp_path, [B(0, "repeat", n=0, body=[B(1, "matrix_off")])], script=[{"t": 100, "ev": "stop"}])
    assert not res.get("runaway")
    body = [t for t, i in steps(res) if i == 1]
    assert 9 <= len(body) <= 11                                # 100 ms / 10 ms
    assert all(b - a == 10 for a, b in zip(body, body[1:]))
    assert kinds(res, "stopped")[0][2] == "client"


def test_sim_repeat_forever_with_waits_uses_real_time(sim, tmp_path):
    res = simulate(sim, tmp_path, [B(0, "repeat", n=0, body=[B(1, "wait", secs=0.5)])], script=[{"t": 2250, "ev": "stop"}])
    assert [t for t, i in steps(res) if i == 1] == [0, 500, 1000, 1500, 2000]


def test_sim_repeat_nested_counts(sim, tmp_path):
    prog = [B(0, "repeat", n=2, body=[B(1, "repeat", n=3, body=[B(2, "matrix_off")]), B(3, "wait", secs=0.5)])]
    res = simulate(sim, tmp_path, prog)
    assert [i for _, i in steps(res)] == [2, 2, 2, 3, 2, 2, 2, 3]
    assert res["end"] == 1000


def test_sim_armed_idle_expires_after_5_min(sim, tmp_path):
    on = [B(10, "when_btn", body=[B(11, "wait")])]
    res = simulate(sim, tmp_path, [B(0, "wait", secs=1)], on)
    st = kinds(res, "stopped")
    assert st and st[0][2] == "idle" and st[0][0] == 1000 + 5 * 60 * 1000 + 1


def test_sim_armed_touch_refreshes_idle_timer(sim, tmp_path):
    on = [B(10, "when_btn", body=[B(11, "wait")])]
    res = simulate(sim, tmp_path, [B(0, "wait", secs=1)], on, [{"t": 200000, "ev": "btn"}])
    st = kinds(res, "stopped")[0]
    assert st[2] == "idle" and st[0] > 200000 + 4 * 60 * 1000


def test_sim_port_mismatch_does_not_run(sim, tmp_path):
    res = simulate(sim, tmp_path, [B(0, "servo", port="A")])   # A la motor
    assert res["log"] == [[0, "err", "port_mismatch"]]


def test_sim_event_without_chain_reports_run_false(sim, tmp_path):
    res = simulate(sim, tmp_path, [B(0, "wait", secs=0.5)], None, [{"t": 800, "ev": "btn"}])
    assert kinds(res, "event")[0][4] == 0


def test_sim_motor_off_block(sim, tmp_path):
    res = simulate(sim, tmp_path, [B(0, "motor_on", port="A", secs=0), B(1, "wait", secs=0.5), B(2, "motor_off", port="A")])
    assert [(m[0], m[3]) for m in kinds(res, "motor")] == [(0, 1), (500, 0)]


# ---------------------------------------------------------------- nhan dang ID 4 cong (nguong ADC)
PULLUP = 10_000.0
VCC_MV = 3300.0


def divider_mv(r_ohm):
    return round(VCC_MV * r_ohm / (r_ohm + PULLUP)) if r_ohm is not None else 3300


def ids(sim, mvs):
    r = subprocess.run([str(sim), "id", *map(str, mvs)], capture_output=True, text=True, timeout=10)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


@pytest.mark.parametrize("port,pin,ch", [("A", 36, 0), ("B", 39, 3), ("C", 34, 6), ("D", 35, 7)])
def test_id_pins_are_adc1_channels(port, pin, ch):
    import re
    pins = (BRAIN / "main" / "pins.h").read_text(encoding="utf-8")
    m = re.search(rf"#define\s+PIN_PORT_{port}_ID\s+(\d+)", pins)
    ESP32_ADC1 = {36: 0, 37: 1, 38: 2, 39: 3, 32: 4, 33: 5, 34: 6, 35: 7}   # GPIO -> ADC1_CH (ESP32 classic)
    assert m and int(m.group(1)) == pin and ESP32_ADC1[pin] == ch


def test_id_resistors_classify_nominal(sim):
    table = [(1_000, "servo"), (2_200, "button"), (4_700, "light"), (10_000, "motor"), (None, "none")]
    assert ids(sim, [divider_mv(r) for r, _ in table]) == [d for _, d in table]


def test_id_resistors_classify_with_5_percent_tolerance(sim):
    table = [(1_000, "servo"), (2_200, "button"), (4_700, "light"), (10_000, "motor")]
    for r, dev in table:
        for k in (0.95, 1.05):
            assert ids(sim, [divider_mv(r * k)]) == [dev], (r, k)


def test_id_thresholds_and_edges(sim):
    # nguong = trung diem: 447 / 825 / 1352 / 2475 mV; duoi nguong thuoc loai thap, tren thuoc loai cao
    assert ids(sim, [0, 446, 447, 824, 825, 1351, 1352, 2474, 2475, 3300, -1]) == [
        "servo", "servo", "button", "button", "light", "light", "motor", "motor", "none", "none", "none"]
