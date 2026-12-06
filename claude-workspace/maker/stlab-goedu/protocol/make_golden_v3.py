#!/usr/bin/env python3
"""Ban tham chieu PROTOCOL.md muc 10-11 (v3 DE XUAT: su kien cam bien cham) -> golden-v3.json.

python make_golden_v3.py          # ghi golden-v3.json
python make_golden_v3.py --check  # exit 1 neu golden-v3.json cu
v1 (golden.json) va v2 (golden-v2.json) KHONG doi.
"""
import json
import sys
from pathlib import Path

from make_golden import ProgError, _is_int, MAX_BLOCKS, MAX_BODY
from make_golden_v2 import OPS2, PORT_OPS, PORTS, SHAPES, DEV_OF, duration, P

HERE = Path(__file__).resolve().parent
MAX_EVENTS = 2
DEV_OF3 = dict(DEV_OF, when_touch="button")


def expand3(doc):
    """doc v3 -> {"main": [...], "on": {port: [...]}}; loi -> ProgError(code). Thu tu kiem: muc 10."""
    if not isinstance(doc, dict) or "prog" not in doc:
        raise ProgError("bad_json")
    if doc.get("v") != 3:
        raise ProgError("bad_version")
    prog, on = doc["prog"], doc.get("on", [])
    if not isinstance(prog, list) or not isinstance(on, list):
        raise ProgError("bad_json")
    if not prog and not on:
        raise ProgError("empty")
    if len(on) > MAX_EVENTS:
        raise ProgError("too_many_events")
    ids, count = set(), [0]

    def take_id(blk):
        bid = blk.get("id")
        if not _is_int(bid) or not 0 <= bid <= 999:
            raise ProgError("bad_arg")
        if bid in ids:
            raise ProgError("dup_id")
        ids.add(bid)
        count[0] += 1
        return bid

    def check(blk, inside):
        if not isinstance(blk, dict):
            raise ProgError("bad_json")
        op = blk.get("op")
        if op not in OPS2:                      # when_touch o day -> bad_op
            raise ProgError("bad_op")
        bid = take_id(blk)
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

    main = []
    for b in prog:
        main += check(b, False)
    chains = {}
    for ev in on:
        if not isinstance(ev, dict):
            raise ProgError("bad_json")
        if ev.get("op") != "when_touch":
            raise ProgError("bad_event")
        take_id(ev)
        port = ev.get("port")
        if port not in PORTS:
            raise ProgError("bad_port")
        if port in chains:
            raise ProgError("dup_event")
        body = ev.get("body")
        if not isinstance(body, list) or not body:
            raise ProgError("empty_event")
        if len(body) > MAX_BODY:
            raise ProgError("too_many_blocks")
        steps = []
        for b in body:
            steps += check(b, False)
        chains[port] = steps
    if count[0] > MAX_BLOCKS:
        raise ProgError("too_many_blocks")
    return {"main": main, "on": chains}


def mismatches3(doc, res, ports):
    """id khoi dung cong sai loai (gom when_touch can 'button')."""
    bad = []
    for bid, op, port, _ in res["main"] + [s for v in res["on"].values() for s in v]:
        if op in DEV_OF3 and ports.get(port) != DEV_OF3[op] and bid not in bad:
            bad.append(bid)
    for ev in doc.get("on", []):
        if ports.get(ev["port"]) != "button" and ev["id"] not in bad:
            bad.append(ev["id"])
    return bad


def T(i, port, body):
    return {"id": i, "op": "when_touch", "port": port, "body": body}


CUN_NUT = {"A": "servo", "B": "light", "C": "button"}
XE_NUT = {"A": "motor", "B": "motor", "C": "button"}
VALID = [
    ("cham-thi-vay", [], [T(0, "C", [P(1, "wave", "A")])], CUN_NUT),
    ("den-roi-cham-vay", [P(0, "light", "B", 1)], [T(10, "C", [P(11, "wave", "A", 2)])], CUN_NUT),
    ("cham-lap-vay", [], [T(0, "C", [P(1, "repeat", None, 2, [P(2, "wave", "A"), P(3, "light", "B", 3)])])], CUN_NUT),
    ("2-nut", [P(0, "light", "B", 2)], [T(1, "C", [P(2, "wave", "A")]), T(3, "D", [P(4, "light", "B", 5)])],
     {"A": "servo", "B": "light", "C": "button", "D": "button"}),
    ("xe-cham-thi-chay", [], [T(0, "C", [P(1, "fwd", None, 2), P(2, "left")])], XE_NUT),
    ("khong-co-on-van-v3", [P(0, "wave", "A")], None, CUN_NUT),
    ("cham-sai-cong", [], [T(0, "B", [P(1, "wave", "A")])], CUN_NUT),          # hop le cu phap, mismatch [0]
    ("12-khoi-tong", [P(i, "light", "B", i % 6) for i in range(5)],
     [T(5, "C", [P(i, "wave", "A") for i in range(6, 12)])], CUN_NUT),
]
INVALID = [
    ("v2-gui-v3", {"v": 2, "prog": [P(0, "wave", "A")], "on": []}, "bad_version"),
    ("ca-hai-rong", {"v": 3, "prog": [], "on": []}, "empty"),
    ("on-khong-mang", {"v": 3, "prog": [P(0, "wave", "A")], "on": {}}, "bad_json"),
    ("3-su-kien", {"v": 3, "prog": [], "on": [T(0, "A", [P(1, "wait")]), T(2, "B", [P(3, "wait")]),
                                              T(4, "C", [P(5, "wait")])]}, "too_many_events"),
    ("su-kien-op-sai", {"v": 3, "prog": [], "on": [{"id": 0, "op": "wave", "port": "A", "body": [P(1, "wait")]}]}, "bad_event"),
    ("when-touch-trong-prog", {"v": 3, "prog": [T(0, "C", [P(1, "wait")])]}, "bad_op"),
    ("when-touch-trong-body", {"v": 3, "prog": [], "on": [T(0, "C", [T(1, "D", [P(2, "wait")])])]}, "bad_op"),
    ("cham-thieu-cong", {"v": 3, "prog": [], "on": [{"id": 0, "op": "when_touch", "body": [P(1, "wait")]}]}, "bad_port"),
    ("cham-trung-cong", {"v": 3, "prog": [], "on": [T(0, "C", [P(1, "wait")]), T(2, "C", [P(3, "wait")])]}, "dup_event"),
    ("cham-rong", {"v": 3, "prog": [], "on": [T(0, "C", [])]}, "empty_event"),
    ("cham-7-khoi", {"v": 3, "prog": [], "on": [T(0, "C", [P(i, "wait") for i in range(1, 8)])]}, "too_many_blocks"),
    ("id-trung-giua-chuoi", {"v": 3, "prog": [P(0, "wait")], "on": [T(0, "C", [P(1, "wait")])]}, "dup_id"),
    ("13-khoi-tong", {"v": 3, "prog": [P(i, "wait") for i in range(6)],
                      "on": [T(6, "C", [P(i, "wait") for i in range(7, 13)])]}, "too_many_blocks"),
    ("lap-long-trong-cham", {"v": 3, "prog": [], "on": [T(0, "C", [P(1, "repeat", None, 2,
                                                         [P(2, "repeat", None, 2, [P(3, "wait")])])])]}, "nested_repeat"),
]


def build():
    cases = []
    for name, prog, on, ports in VALID:
        doc = {"v": 3, "prog": prog}
        if on is not None:
            doc["on"] = on
        res = expand3(doc)
        ms = {"main": [duration(s) for s in res["main"]], "on": {k: [duration(s) for s in v] for k, v in res["on"].items()}}
        cases.append({"name": name, "doc": doc, "ok": True, "main": res["main"], "on": res["on"], "ms": ms,
                      "armed": bool(res["on"]), "ports": ports, "mismatch": mismatches3(doc, res, ports)})
    for name, doc, code in INVALID:
        try:
            expand3(doc)
        except ProgError as e:
            assert str(e) == code, (name, str(e), code)
            cases.append({"name": name, "doc": doc, "ok": False, "code": code})
            continue
        raise AssertionError(f"{name}: khong loi, can {code}")
    return {"_note": "Sinh tu make_golden_v3.py theo PROTOCOL.md muc 10-11 (DE XUAT) - KHONG sua tay.",
            "shapes": SHAPES, "max_events": MAX_EVENTS, "cases": cases}


def main():
    data = build()
    text = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    out = HERE / "golden-v3.json"
    if "--check" in sys.argv:
        ok = out.exists() and out.read_text(encoding="utf-8") == text
        print("golden-v3.json", "OK" if ok else "CU - chay lai make_golden_v3.py")
        sys.exit(0 if ok else 1)
    out.write_text(text, encoding="utf-8")
    print(f"golden-v3.json: {len(data['cases'])} ca")


if __name__ == "__main__":
    main()
