#!/usr/bin/env python3
"""Ban tham chieu PROTOCOL.md muc 12-14 (v4: hub chung) -> golden-v4.json.

python make_golden_v4.py          # ghi golden-v4.json + kiem moi program trong lessons.json
python make_golden_v4.py --check  # exit 1 neu golden-v4.json cu (hoac bai hoc sai)
Ham: validate(doc) -> {"ok":True}|{"ok":False,"err":ma}; expand4(doc) -> [[id,op,ms],...]|None;
     normalize(doc) -> doc da dien mac dinh (defaults4 ben JS); mismatches4(doc, ports) -> [id sai cong].
v1-v3 KHONG doi. App (src/proto4.js) va firmware phai cho cung ket qua tung ca.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LESSONS = HERE.parent / "level-2-essential" / "lessons" / "lessons.json"

PORTS = ["A", "B", "C", "D"]
MAX_BODY, MAX_EVENTS, MAX_BLOCKS, MAX_DEPTH = 10, 3, 40, 2
EPS = 1e-9
DRIVE_DIRS = ["fwd", "back", "left", "right"]
SOUND_SECS = [0.25, 0.5, 1, 2]

# op -> (nhom, [thong so theo thu tu kiem])
OPS = {
    "motor_on": "move", "motor_off": "move", "drive": "move", "servo": "move",
    "light": "snd", "matrix": "snd", "matrix_off": "snd", "sound": "snd",
    "wait": "ctrl", "repeat": "ctrl", "wait_touch": "ctrl", "wait_btn": "ctrl",
}
WHEN = ["when_btn", "when_touch"]
DEV_OF = {"motor_on": "motor", "motor_off": "motor", "servo": "servo", "light": "light",
          "wait_touch": "button", "when_touch": "button"}


class ProgError(Exception):
    pass


def _is_int(v):
    if isinstance(v, bool):
        return False
    return isinstance(v, int) or (isinstance(v, float) and v.is_integer())


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _on_step(v, lo, hi, step):
    """v la so, lo <= v <= hi, (v-lo)/step nguyen (sai so 1e-9)."""
    if not _is_num(v):
        return False
    if v < lo - EPS or v > hi + EPS:
        return False
    k = (v - lo) / step
    return abs(k - round(k)) < EPS


def _get(blk, key, dflt):
    return blk[key] if key in blk else dflt


def _num_param(blk, key, dflt, lo, hi, step):
    v = _get(blk, key, dflt)
    if not _on_step(v, lo, hi, step):
        raise ProgError("bad_arg")
    return v


def _secs_param(blk, dflt, allow_zero):
    v = _get(blk, "secs", dflt)
    if allow_zero and _is_num(v) and abs(v) < EPS:
        return 0
    if not _on_step(v, 0.5, 10, 0.5):
        raise ProgError("bad_arg")
    return v


def _port_param(blk):
    p = blk.get("port")
    if not isinstance(p, str) or p not in PORTS:
        raise ProgError("bad_port")
    return p


def _params(op, blk):
    """Kiem + dien mac dinh tham so (thu tu cot 'Tham so'); tra dict tham so da chuan hoa."""
    if op == "motor_on":
        port = _port_param(blk)
        d = _get(blk, "dir", 1)
        if not _is_num(d) or d not in (1, -1):
            raise ProgError("bad_arg")
        speed = _num_param(blk, "speed", 50, 10, 100, 10)
        secs = _secs_param(blk, 1, True)
        return {"port": port, "dir": d, "speed": speed, "secs": secs}
    if op == "motor_off" or op == "wait_touch":
        return {"port": _port_param(blk)}
    if op == "drive":
        d = _get(blk, "dir", "fwd")
        if not isinstance(d, str) or d not in DRIVE_DIRS:
            raise ProgError("bad_arg")
        secs = _secs_param(blk, 1, False)
        speed = _num_param(blk, "speed", 50, 10, 100, 10)
        return {"dir": d, "secs": secs, "speed": speed}
    if op == "servo":
        port = _port_param(blk)
        return {"port": port, "angle": _num_param(blk, "angle", 90, 0, 180, 10)}
    if op == "light":
        port = _port_param(blk)
        c = _get(blk, "color", 0)
        if not _is_int(c) or not 0 <= c <= 5:
            raise ProgError("bad_arg")
        return {"port": port, "color": c}
    if op == "matrix":
        img = _get(blk, "img", "0" * 25)
        if not isinstance(img, str) or len(img) != 25 or any(ch not in "01" for ch in img):
            raise ProgError("bad_arg")
        c = _get(blk, "color", 3)
        if not _is_int(c) or not 0 <= c <= 4:
            raise ProgError("bad_arg")
        return {"img": img, "color": c}
    if op == "matrix_off":
        return {}
    if op == "sound":
        n = _get(blk, "note", 0)
        if not _is_int(n) or not 0 <= n <= 14:
            raise ProgError("bad_arg")
        s = _get(blk, "secs", 0.5)
        if not _is_num(s) or not any(abs(s - x) < EPS for x in SOUND_SECS):
            raise ProgError("bad_arg")
        return {"note": n, "secs": s}
    if op == "wait":
        return {"secs": _secs_param(blk, 1, False)}
    if op == "wait_btn":
        b = _get(blk, "btn", "sel")
        if b != "sel":
            raise ProgError("bad_arg")
        return {"btn": "sel"}
    raise ProgError("bad_op")


def _run(doc, normalize=False):
    """Kiem doc; loi -> ProgError(code). normalize=True tra doc dien mac dinh."""
    if not isinstance(doc, dict):
        raise ProgError("bad_json")
    if doc.get("v") != 4 or isinstance(doc.get("v"), bool):
        raise ProgError("bad_version")
    if "prog" not in doc or not isinstance(doc["prog"], list):
        raise ProgError("bad_json")
    prog = doc["prog"]
    on = doc.get("on", [])
    if not isinstance(on, list):
        raise ProgError("bad_json")
    if not prog and not on:
        raise ProgError("empty")
    if len(on) > MAX_EVENTS:
        raise ProgError("too_many_events")
    ids, count = set(), [0]

    def take_id(blk):
        bid = blk.get("id")
        if not _is_int(bid) or bid < 0:
            raise ProgError("bad_arg")
        bid = int(bid)
        if bid in ids:
            raise ProgError("dup_id")
        ids.add(bid)
        count[0] += 1
        return bid

    def check(blk, depth):
        if not isinstance(blk, dict):
            raise ProgError("bad_json")
        op = blk.get("op")
        if not isinstance(op, str) or op not in OPS:   # when_* trong prog/body -> bad_op
            raise ProgError("bad_op")
        bid = take_id(blk)
        out = {"id": bid, "op": op}
        if op == "repeat":
            n = _get(blk, "n", 2)
            if not _is_int(n) or not (n == 0 or 2 <= n <= 10):
                raise ProgError("bad_arg")
            if depth + 1 > MAX_DEPTH:
                raise ProgError("too_deep")
            body = blk.get("body")
            if not isinstance(body, list) or not body:
                raise ProgError("empty")
            if len(body) > MAX_BODY:
                raise ProgError("too_many_blocks")
            out["n"] = int(n)
            out["body"] = [check(b, depth + 1) for b in body]
            return out
        out.update(_params(op, blk))
        return out

    main = [check(b, 0) for b in prog]
    chains, seen = [], set()
    for ev in on:
        if not isinstance(ev, dict):
            raise ProgError("bad_json")
        op = ev.get("op")
        if not isinstance(op, str) or (op not in WHEN and op not in OPS):
            raise ProgError("bad_op")
        if op not in WHEN:
            raise ProgError("bad_event")
        bid = take_id(ev)
        if op == "when_touch":
            key = ("touch", _port_param(ev))
            extra = {"port": key[1]}
        else:
            b = _get(ev, "btn", "sel")
            if b != "sel":
                raise ProgError("bad_arg")
            key = ("btn", "sel")
            extra = {"btn": "sel"}
        if key in seen:
            raise ProgError("dup_event")
        seen.add(key)
        body = ev.get("body")
        if not isinstance(body, list) or not body:
            raise ProgError("empty_event")
        if len(body) > MAX_BODY:
            raise ProgError("too_many_blocks")
        item = {"id": bid, "op": op}
        item.update(extra)
        item["body"] = [check(b, 0) for b in body]
        chains.append(item)
    if count[0] > MAX_BLOCKS:
        raise ProgError("too_many_blocks")
    return {"v": 4, "prog": main, "on": chains}


def validate(doc):
    try:
        _run(doc)
    except ProgError as e:
        return {"ok": False, "err": str(e)}
    return {"ok": True}


def normalize(doc):
    """doc hop le -> doc da dien mac dinh (defaults4)."""
    return _run(doc)


def duration(blk):
    op = blk["op"]
    if op in ("motor_on", "drive", "sound", "wait"):
        return int(round(blk["secs"] * 1000))
    return {"servo": 500, "light": 300, "matrix": 200}.get(op, 0)


def expand4(doc):
    """Chuoi chinh (prog) -> [[id, op, ms], ...] theo thu tu chay; None neu doc sai hoac co repeat 0 / wait_touch / wait_btn."""
    try:
        norm = _run(doc)
    except ProgError:
        return None
    out = []

    def walk(blks):
        for b in blks:
            if b["op"] in ("wait_touch", "wait_btn"):
                return False
            if b["op"] == "repeat":
                if b["n"] == 0:
                    return False
                sub = []
                saved = out[:]
                del out[:]
                if not walk(b["body"]):
                    return False
                sub = out[:]
                out[:] = saved + sub * b["n"]
            else:
                out.append([b["id"], b["op"], duration(b)])
        return True

    return out if walk(norm["prog"]) else None


def mismatches4(doc, ports):
    """id khoi dung cong sai loai (doc hop le; ports = {"A": dev,...}); thu tu: prog roi on, theo chieu sau."""
    norm = _run(doc)
    bad = []

    def flag(bid):
        if bid not in bad:
            bad.append(bid)

    def walk(blks):
        for b in blks:
            op = b["op"]
            if op == "repeat" or op in WHEN:
                if op == "when_touch" and ports.get(b["port"]) != "button":
                    flag(b["id"])
                walk(b["body"])
            elif op == "drive":
                if ports.get("A") != "motor" or ports.get("B") != "motor":
                    flag(b["id"])
            elif op in DEV_OF and ports.get(b["port"]) != DEV_OF[op]:
                flag(b["id"])

    walk(norm["prog"])
    walk(norm["on"])
    return bad


# ---------------------------------------------------------------- ca thu
def B(i, op, **kw):
    d = {"id": i, "op": op}
    d.update(kw)
    return d


def D(prog=None, on=None, v=4):
    d = {"v": v, "prog": prog if prog is not None else []}
    if on is not None:
        d["on"] = on
    return d


HUB = {"A": "motor", "B": "motor", "C": "button", "D": "servo"}
HUB2 = {"A": "light", "B": "servo", "C": "motor", "D": "none"}
IMG = "0101000000100011000101110"

VALID = [
    # moi op, du tham so
    ("motor-on-day-du", D([B(0, "motor_on", port="A", dir=-1, speed=100, secs=2.5)]), HUB),
    ("motor-on-mac-dinh", D([B(0, "motor_on", port="B")]), HUB),
    ("motor-on-secs-0-quay-mai", D([B(0, "motor_on", port="A", secs=0), B(1, "wait", secs=1)]), HUB),
    ("motor-on-sai-cong", D([B(0, "motor_on", port="D")]), HUB),
    ("motor-off", D([B(0, "motor_off", port="A")]), HUB),
    ("drive-mac-dinh", D([B(0, "drive")]), HUB),
    ("drive-quay-trai", D([B(0, "drive", dir="left", secs=0.5, speed=30)]), HUB),
    ("drive-thieu-motor", D([B(0, "drive", dir="back", secs=10, speed=10)]), HUB2),
    ("servo-mac-dinh", D([B(0, "servo", port="D")]), HUB),
    ("servo-0-va-180", D([B(0, "servo", port="D", angle=0), B(1, "servo", port="D", angle=180)]), HUB),
    ("light-mac-dinh", D([B(0, "light", port="A")]), HUB2),
    ("light-tat", D([B(0, "light", port="A", color=5)]), HUB2),
    ("matrix-day-du", D([B(0, "matrix", img=IMG, color=3)]), HUB),
    ("matrix-mac-dinh", D([B(0, "matrix")]), HUB),
    ("matrix-off", D([B(0, "matrix_off")]), HUB),
    ("sound-mac-dinh", D([B(0, "sound")]), HUB),
    ("sound-14-secs-2", D([B(0, "sound", note=14, secs=2)]), HUB),
    ("sound-secs-0.25", D([B(0, "sound", note=7, secs=0.25)]), HUB),
    ("wait-mac-dinh", D([B(0, "wait")]), HUB),
    ("wait-10", D([B(0, "wait", secs=10)]), HUB),
    ("repeat-mac-dinh", D([B(0, "repeat", body=[B(1, "sound")])]), HUB),
    ("repeat-10-lan", D([B(0, "repeat", n=10, body=[B(1, "servo", port="D", angle=0), B(2, "servo", port="D", angle=180)])]), HUB),
    ("repeat-long-2-muc", D([B(0, "repeat", n=2, body=[B(1, "repeat", n=3, body=[B(2, "sound", secs=0.25)]), B(3, "wait")])]), HUB),
    ("repeat-mai-mai", D([B(0, "repeat", n=0, body=[B(1, "light", port="A", color=0), B(2, "wait", secs=0.5)])]), HUB2),
    ("wait-touch", D([B(0, "wait_touch", port="C"), B(1, "sound")]), HUB),
    ("wait-btn-mac-dinh", D([B(0, "wait_btn"), B(1, "sound")]), HUB),
    ("wait-touch-sai-cong", D([B(0, "wait_touch", port="A")]), HUB),
    # on: when_btn / when_touch
    ("when-btn", D([], [B(0, "when_btn", btn="sel", body=[B(1, "matrix", img=IMG)])]), HUB),
    ("when-btn-mac-dinh", D([], [B(0, "when_btn", body=[B(1, "sound")])]), HUB),
    ("when-touch", D([], [B(0, "when_touch", port="C", body=[B(1, "servo", port="D", angle=150)])]), HUB),
    ("when-touch-sai-cong", D([], [B(0, "when_touch", port="A", body=[B(1, "sound")])]), HUB),
    ("vi-du-muc-13", D(
        [B(0, "matrix", img=IMG, color=3),
         B(1, "repeat", n=3, body=[B(2, "motor_on", port="A", dir=1, speed=50, secs=1), B(3, "sound", note=4, secs=0.5)])],
        [B(10, "when_btn", btn="sel", body=[B(11, "light", port="B", color=1)]),
         B(12, "when_touch", port="C", body=[B(13, "servo", port="D", angle=150)])]), {"A": "motor", "B": "light", "C": "button", "D": "servo"}),
    ("3-chuoi-su-kien", D([], [B(0, "when_btn", body=[B(1, "sound")]), B(2, "when_touch", port="C", body=[B(3, "sound")]),
                                B(4, "when_touch", port="D", body=[B(5, "sound")])]), HUB),
    ("su-kien-co-repeat", D([], [B(0, "when_btn", body=[B(1, "repeat", n=2, body=[B(2, "repeat", n=2, body=[B(3, "wait")])])])]), HUB),
    ("khong-co-on", D([B(0, "wait", secs=0.5)]), HUB),
    ("id-lon", D([B(1000, "wait")]), HUB),
    ("40-khoi", D([B(i, "wait") for i in range(10)] + [B(10 + i, "wait") for i in range(10)] + [B(20 + i, "wait") for i in range(10)],
                  [B(30, "when_btn", body=[B(31 + i, "wait") for i in range(9)])]), HUB),
    ("matrix-off-bung-0ms", D([B(0, "matrix_off"), B(1, "motor_off", port="A")]), HUB),
]


def E(prog=None, on=None, v=4):
    return D(prog, on, v)


def many(n, start=0):
    return [B(start + i, "wait") for i in range(n)]


INVALID = [
    ("v3-gui-v4", E([B(0, "wait")], v=3), "bad_version"),
    ("thieu-v", {"prog": [B(0, "wait")]}, "bad_version"),
    ("prog-khong-mang", {"v": 4, "prog": {}}, "bad_json"),
    ("khong-phai-object", [], "bad_json"),
    ("on-khong-mang", {"v": 4, "prog": [B(0, "wait")], "on": {}}, "bad_json"),
    ("khoi-khong-phai-object", E([5]), "bad_json"),
    ("op-la", E([B(0, "fly")]), "bad_op"),
    ("op-cu-v2", E([B(0, "wave", port="A")]), "bad_op"),
    ("when-trong-prog", E([B(0, "when_btn", btn="sel", body=[B(1, "wait")])]), "bad_op"),
    ("when-trong-body", E([B(0, "repeat", body=[B(1, "when_btn", body=[B(2, "wait")])])]), "bad_op"),
    ("on-khong-phai-when", E([], [B(0, "wait")]), "bad_event"),
    ("on-op-la", E([], [B(0, "fly", body=[B(1, "wait")])]), "bad_op"),
    ("id-am", E([B(-1, "wait")]), "bad_arg"),
    ("id-chuoi", E([B("a", "wait")]), "bad_arg"),
    ("id-thieu", E([{"op": "wait"}]), "bad_arg"),
    ("id-trung", E([B(0, "wait"), B(0, "wait")]), "dup_id"),
    ("id-trung-giua-chuoi", E([B(0, "wait")], [B(1, "when_btn", body=[B(0, "wait")])]), "dup_id"),
    ("port-thieu", E([B(0, "servo")]), "bad_port"),
    ("port-E", E([B(0, "motor_on", port="E")]), "bad_port"),
    ("port-thuong", E([B(0, "light", port="a")]), "bad_port"),
    ("wait-touch-thieu-cong", E([B(0, "wait_touch")]), "bad_port"),
    ("when-touch-thieu-cong", E([], [B(0, "when_touch", body=[B(1, "wait")])]), "bad_port"),
    ("speed-5", E([B(0, "motor_on", port="A", speed=5)]), "bad_arg"),
    ("speed-105", E([B(0, "motor_on", port="A", speed=105)]), "bad_arg"),
    ("speed-55", E([B(0, "motor_on", port="A", speed=55)]), "bad_arg"),
    ("dir-0", E([B(0, "motor_on", port="A", dir=0)]), "bad_arg"),
    ("secs-0.25-motor", E([B(0, "motor_on", port="A", secs=0.25)]), "bad_arg"),
    ("secs-10.5", E([B(0, "motor_on", port="A", secs=10.5)]), "bad_arg"),
    ("secs-chuoi", E([B(0, "wait", secs="1")]), "bad_arg"),
    ("wait-secs-0", E([B(0, "wait", secs=0)]), "bad_arg"),
    ("drive-secs-0", E([B(0, "drive", secs=0)]), "bad_arg"),
    ("drive-dir-la", E([B(0, "drive", dir="up")]), "bad_arg"),
    ("servo-185", E([B(0, "servo", port="D", angle=185)]), "bad_arg"),
    ("servo-95", E([B(0, "servo", port="D", angle=95)]), "bad_arg"),
    ("servo-am", E([B(0, "servo", port="D", angle=-10)]), "bad_arg"),
    ("light-6", E([B(0, "light", port="A", color=6)]), "bad_arg"),
    ("matrix-color-5", E([B(0, "matrix", color=5)]), "bad_arg"),
    ("matrix-24-ky-tu", E([B(0, "matrix", img="0" * 24)]), "bad_arg"),
    ("matrix-26-ky-tu", E([B(0, "matrix", img="0" * 26)]), "bad_arg"),
    ("matrix-ky-tu-la", E([B(0, "matrix", img="2" + "0" * 24)]), "bad_arg"),
    ("sound-note-15", E([B(0, "sound", note=15)]), "bad_arg"),
    ("sound-note-am", E([B(0, "sound", note=-1)]), "bad_arg"),
    ("sound-secs-3", E([B(0, "sound", secs=3)]), "bad_arg"),
    ("repeat-1", E([B(0, "repeat", n=1, body=[B(1, "wait")])]), "bad_arg"),
    ("repeat-11", E([B(0, "repeat", n=11, body=[B(1, "wait")])]), "bad_arg"),
    ("wait-btn-sai", E([B(0, "wait_btn", btn="run")]), "bad_arg"),
    ("when-btn-sai", E([], [B(0, "when_btn", btn="run", body=[B(1, "wait")])]), "bad_arg"),
    ("prog-va-on-rong", E([], []), "empty"),
    ("prog-rong-khong-on", {"v": 4, "prog": []}, "empty"),
    ("repeat-rong", E([B(0, "repeat", body=[])]), "empty"),
    ("repeat-thieu-body", E([B(0, "repeat")]), "empty"),
    ("on-rong-body", E([], [B(0, "when_btn", body=[])]), "empty_event"),
    ("on-thieu-body", E([], [B(0, "when_touch", port="C")]), "empty_event"),
    ("repeat-11-khoi", E([B(0, "repeat", body=many(11, 1))]), "too_many_blocks"),
    ("on-11-khoi", E([], [B(0, "when_btn", body=many(11, 1))]), "too_many_blocks"),
    ("41-khoi", E(many(10) + many(10, 10) + many(10, 20), [B(30, "when_btn", body=many(10, 31))]), "too_many_blocks"),
    ("lap-long-3-muc", E([B(0, "repeat", body=[B(1, "repeat", body=[B(2, "repeat", body=[B(3, "wait")])])])]), "too_deep"),
    ("lap-long-3-muc-trong-on", E([], [B(0, "when_btn", body=[B(1, "repeat", body=[B(2, "repeat", body=[B(3, "repeat", body=[B(4, "wait")])])])])]), "too_deep"),
    ("4-su-kien", E([], [B(0, "when_btn", body=[B(1, "wait")]), B(2, "when_touch", port="A", body=[B(3, "wait")]),
                         B(4, "when_touch", port="B", body=[B(5, "wait")]), B(6, "when_touch", port="C", body=[B(7, "wait")])]),
     "too_many_events"),
    ("when-btn-trung", E([], [B(0, "when_btn", body=[B(1, "wait")]), B(2, "when_btn", btn="sel", body=[B(3, "wait")])]), "dup_event"),
    ("when-touch-trung", E([], [B(0, "when_touch", port="C", body=[B(1, "wait")]), B(2, "when_touch", port="C", body=[B(3, "wait")])]), "dup_event"),
]


def build():
    cases = []
    for name, doc, ports in VALID:
        res = validate(doc)
        assert res == {"ok": True}, (name, res)
        cases.append({"name": name, "doc": doc, "ok": True, "norm": normalize(doc), "expand": expand4(doc),
                      "ports": ports, "mismatch": mismatches4(doc, ports)})
    for name, doc, code in INVALID:
        res = validate(doc)
        assert res == {"ok": False, "err": code}, (name, res, code)
        assert expand4(doc) is None, name
        cases.append({"name": name, "doc": doc, "ok": False, "err": code})
    return {"_note": "Sinh tu make_golden_v4.py theo PROTOCOL.md muc 12-14 - KHONG sua tay.",
            "limits": {"max_body": MAX_BODY, "max_events": MAX_EVENTS, "max_blocks": MAX_BLOCKS, "max_depth": MAX_DEPTH},
            "cases": cases}


def check_lessons():
    """Moi program trong lessons.json phai hop le v4 va chua du required_ops. Tra list loi."""
    errs = []
    data = json.loads(LESSONS.read_text(encoding="utf-8"))
    for les in data["lessons"]:
        res = validate(les["program"])
        if not res["ok"]:
            errs.append(f'{les["id"]}: program loi {res["err"]}')
            continue
        used = set()

        def walk(blks):
            for b in blks:
                used.add(b["op"])
                walk(b.get("body", []))

        norm = normalize(les["program"])
        walk(norm["prog"])
        walk(norm["on"])
        for op in les.get("required_ops", []):
            if op not in used:
                errs.append(f'{les["id"]}: required_ops "{op}" khong co trong chuong trinh')
    return errs


def main():
    data = build()
    assert len(data["cases"]) >= 40, len(data["cases"])
    errs = check_lessons()
    if errs:
        print("\n".join(errs))
        sys.exit(1)
    text = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    out = HERE / "golden-v4.json"
    if "--check" in sys.argv:
        ok = out.exists() and out.read_text(encoding="utf-8") == text
        print("golden-v4.json", "OK" if ok else "CU - chay lai make_golden_v4.py")
        sys.exit(0 if ok else 1)
    out.write_text(text, encoding="utf-8")
    print(f"golden-v4.json: {len(data['cases'])} ca; bai hoc: OK")


if __name__ == "__main__":
    main()
