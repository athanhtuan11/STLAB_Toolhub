#!/usr/bin/env python3
"""Ban tham chieu PROTOCOL.md muc 6-8 (v2: bo nao co cong) -> sinh golden-v2.json cho gate app-tablet (+ firmware bo nao sau nay).

python make_golden_v2.py          # ghi golden-v2.json
python make_golden_v2.py --check  # exit 1 neu golden-v2.json cu
golden.json (v1, xe) KHONG doi - do make_golden.py sinh.
"""
import json
import sys
from pathlib import Path

from make_golden import ProgError, _is_int, B, MAX_BLOCKS, MAX_BODY

HERE = Path(__file__).resolve().parent
# op: (lo, hi, mac dinh) cho n; None = bo qua n. PORT_OPS: op can cong.
OPS2 = {"wave": (1, 3, 1), "spin": (1, 3, 1), "fwd": (1, 3, 1), "back": (1, 3, 1), "left": None, "right": None,
        "light": (0, 5, 0), "wait": (1, 3, 1), "repeat": (2, 4, 2)}
PORT_OPS = {"wave", "spin", "light"}
PORTS = ("A", "B", "C", "D")
SHAPES = {"A": "tri", "B": "star", "C": "circle", "D": "square"}
DEV_OF = {"wave": "servo", "spin": "motor", "light": "light"}


def expand2(doc):
    """doc v2 -> list buoc [id, op, port, arg]; loi -> ProgError(code). Thu tu kiem: muc 7."""
    if not isinstance(doc, dict) or "prog" not in doc:
        raise ProgError("bad_json")
    if doc.get("v") != 2:
        raise ProgError("bad_version")
    prog = doc["prog"]
    if not isinstance(prog, list):
        raise ProgError("bad_json")
    if not prog:
        raise ProgError("empty")
    ids, count = set(), [0]

    def check(blk, inside):
        if not isinstance(blk, dict):
            raise ProgError("bad_json")
        op = blk.get("op")
        if op not in OPS2:
            raise ProgError("bad_op")
        bid = blk.get("id")
        if not _is_int(bid) or not 0 <= bid <= 999:
            raise ProgError("bad_arg")
        if bid in ids:
            raise ProgError("dup_id")
        ids.add(bid)
        count[0] += 1
        port = ""
        if op in PORT_OPS:
            port = blk.get("port")
            if port not in PORTS:
                raise ProgError("bad_port")
        rng = OPS2[op]
        arg = 0
        if rng:
            lo, hi, dflt = rng
            n = blk.get("n", dflt)
            if not _is_int(n) or not lo <= n <= hi:
                raise ProgError("bad_arg")
            arg = n
        if op == "repeat":
            if inside:
                raise ProgError("nested_repeat")
            body = blk.get("body")
            if not isinstance(body, list) or not body:
                raise ProgError("empty_repeat")
            if len(body) > MAX_BODY:
                raise ProgError("too_many_blocks")
            out = []
            for b in body:
                out += check(b, True)
            return out * arg
        return [[bid, op, port, arg]]

    steps = []
    for b in prog:
        steps += check(b, False)
    if count[0] > MAX_BLOCKS:
        raise ProgError("too_many_blocks")
    return steps


def duration(step):
    """ms cua 1 buoc (muc 8)."""
    _, op, _, arg = step
    if op in ("left", "right"):
        return 600
    if op == "light":
        return 300
    return 1000 * arg


def mismatches(steps, ports):
    """Cac id buoc dung cong khong khop loai khoi dang cam. ports = {"A": "servo", ...} (app kiem truoc khi chay that)."""
    bad = []
    for bid, op, port, _ in steps:
        if op in DEV_OF and ports.get(port) != DEV_OF[op] and bid not in bad:
            bad.append(bid)
    return bad


def P(i, op, port=None, n=None, body=None):
    d = B(i, op, n, body)
    if port is not None:
        d["port"] = port
    return d


CUN = {"A": "servo", "B": "light"}          # cun vay duoi: servo A + den B
QUAT = {"A": "motor", "B": "light"}         # quat va den
XE2 = {"A": "motor", "B": "motor"}          # xe lap ghep 2 motor
VALID = [
    ("cun-vay-1", [P(0, "wave", "A")], CUN),
    ("cun-vay-den", [P(0, "wave", "A"), P(1, "light", "B", 3), P(2, "wave", "A", 2)], CUN),
    ("cun-lap-vay", [P(0, "repeat", None, 3, [P(1, "wave", "A"), P(2, "wait")])], CUN),
    ("den-doi-mau", [P(0, "light", "B"), P(1, "wait"), P(2, "light", "B", 1), P(3, "wait", None, 2), P(4, "light", "B", 5)], CUN),
    ("quat-quay-den", [P(0, "light", "B", 2), P(1, "spin", "A", 3), P(2, "light", "B", 5)], QUAT),
    ("xe2-hinh-chu-L", [P(0, "fwd"), P(1, "fwd", None, 2), P(2, "right"), P(3, "fwd")], XE2),
    ("xe2-lui-quay", [P(0, "back", None, 3), P(1, "left"), P(2, "left")], XE2),
    ("bo-qua-port-khong-dung", [P(0, "wait", "C"), P(1, "fwd", "D", 1)], XE2),
    ("sai-cong-van-hop-le", [P(0, "wave", "B"), P(1, "light", "A")], CUN),      # hop le cu phap, mismatch [0, 1]
    ("12-khoi", [P(i, "light", "B", i % 6) for i in range(12)], CUN),
    ("lap-4-body-6", [P(0, "repeat", None, 4, [P(i, "wave" if i % 2 else "wait", "A") for i in range(1, 7)])], CUN),
]
INVALID = [
    ("v1", {"v": 1, "prog": [P(0, "wave", "A")]}, "bad_version"),
    ("thieu-prog", {"v": 2}, "bad_json"),
    ("rong", {"v": 2, "prog": []}, "empty"),
    ("op-sound-v2", {"v": 2, "prog": [P(0, "sound")]}, "bad_op"),
    ("op-eye-v2", {"v": 2, "prog": [P(0, "eye", None, 1)]}, "bad_op"),
    ("thieu-cong", {"v": 2, "prog": [P(0, "wave")]}, "bad_port"),
    ("cong-E", {"v": 2, "prog": [P(0, "light", "E")]}, "bad_port"),
    ("cong-chu-thuong", {"v": 2, "prog": [P(0, "spin", "a")]}, "bad_port"),
    ("wave-4", {"v": 2, "prog": [P(0, "wave", "A", 4)]}, "bad_arg"),
    ("light-6", {"v": 2, "prog": [P(0, "light", "B", 6)]}, "bad_arg"),
    ("wait-0", {"v": 2, "prog": [P(0, "wait", None, 0)]}, "bad_arg"),
    ("cong-truoc-n", {"v": 2, "prog": [P(0, "wave", "X", 9)]}, "bad_port"),
    ("id-trung", {"v": 2, "prog": [P(0, "wait"), P(0, "wait")]}, "dup_id"),
    ("lap-long", {"v": 2, "prog": [P(0, "repeat", None, 2, [P(1, "repeat", None, 2, [P(2, "wait")])])]}, "nested_repeat"),
    ("lap-rong", {"v": 2, "prog": [P(0, "repeat", None, 2, [])]}, "empty_repeat"),
    ("13-khoi", {"v": 2, "prog": [P(i, "wait") for i in range(13)]}, "too_many_blocks"),
]


def build():
    cases = []
    for name, prog, ports in VALID:
        doc = {"v": 2, "prog": prog}
        steps = expand2(doc)
        cases.append({"name": name, "doc": doc, "ok": True, "steps": steps, "ms": [duration(s) for s in steps],
                      "total_ms": sum(duration(s) for s in steps), "ports": ports, "mismatch": mismatches(steps, ports)})
    for name, doc, code in INVALID:
        try:
            expand2(doc)
        except ProgError as e:
            assert str(e) == code, (name, str(e), code)
            cases.append({"name": name, "doc": doc, "ok": False, "code": code})
            continue
        raise AssertionError(f"{name}: khong loi, can {code}")
    return {"_note": "Sinh tu make_golden_v2.py theo PROTOCOL.md muc 6-8 - KHONG sua tay.", "shapes": SHAPES, "cases": cases}


def main():
    data = build()
    text = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    out = HERE / "golden-v2.json"
    if "--check" in sys.argv:
        ok = out.exists() and out.read_text(encoding="utf-8") == text
        print("golden-v2.json", "OK" if ok else "CU - chay lai make_golden_v2.py")
        sys.exit(0 if ok else 1)
    out.write_text(text, encoding="utf-8")
    print(f"golden-v2.json: {len(data['cases'])} ca")


if __name__ == "__main__":
    main()
