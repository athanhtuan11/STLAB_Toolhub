#!/usr/bin/env python3
"""Ban tham chieu PROTOCOL.md muc 16 (cai mang hub tu app) -> golden-net.json.

python make_golden_net.py          # ghi golden-net.json
python make_golden_net.py --check  # exit 1 neu golden-net.json cu
Ham: ssid_ok(s), pass_ok(s), name_ok(s), color_ok(s), bars(rssi). App (src/net.js) va firmware (netcfg.c) phai cho cung ket qua tung ca.
Do dai tinh theo BYTE UTF-8 (firmware luu NVS bang byte).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "golden-net.json"


def ssid_ok(s):
    """1-32 byte UTF-8, khong ky tu dieu khien (< 0x20, 0x7F). Cho phep dau tieng Viet, dau cach."""
    if not isinstance(s, str):
        return False
    b = s.encode("utf-8")
    return 1 <= len(b) <= 32 and all(c >= 0x20 and c != 0x7F for c in b)


def pass_ok(s):
    """'' = mang mo; hoac 8-63 ky tu ASCII in duoc 0x20-0x7E (WPA2-PSK). Khong nhan PSK hex 64."""
    if not isinstance(s, str):
        return False
    if s == "":
        return True
    b = s.encode("utf-8")
    return 8 <= len(b) <= 63 and all(0x20 <= c <= 0x7E for c in b)


def name_ok(s):
    """Nhu lenh UART NAME: a-z 0-9 '-', 1-24 ky tu."""
    if not isinstance(s, str) or not 1 <= len(s) <= 24:
        return False
    return all(c in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in s)


def color_ok(s):
    """#RRGGBB (hex hoa/thuong)."""
    return isinstance(s, str) and len(s) == 7 and s[0] == "#" and all(c in "0123456789abcdefABCDEF" for c in s[1:])


def bars(rssi):
    """Vach song 1-4 tu RSSI dBm: >= -55 -> 4, >= -67 -> 3, >= -75 -> 2, con lai 1."""
    return 4 if rssi >= -55 else 3 if rssi >= -67 else 2 if rssi >= -75 else 1


CASES = {
    "ssid": ["STLab", "mamnoncaynho", "Trường Cây Nho", "a", "x" * 32, "x" * 33, "", "Ạ" * 10, "Ạ" * 11,
             "tab\tin", "nl\n", "del\x7f", "co cach", 123, None],
    "pass": ["", "12345678", "1234567", "x" * 63, "x" * 64, "mat khau 8", "mậtkhẩu12", "abc\tdefgh", "~!@#$%^&*()", 12345678, None],
    "name": ["hub-xanh", "hub-do", "a", "x" * 24, "x" * 25, "", "Hub-Xanh", "hub_xanh", "hub xanh", "hub-đỏ", "123", None],
    "color": ["#E0453A", "#e0453a", "#000000", "E0453A", "#E0453", "#E0453AA", "#GG0000", "", None],
    "bars": [-30, -55, -56, -67, -68, -75, -76, -95],
}
FN = {"ssid": ssid_ok, "pass": pass_ok, "name": name_ok, "color": color_ok, "bars": bars}


def build():
    return {"_about": "PROTOCOL.md muc 16 - [gia tri, ket qua]; tao bang make_golden_net.py, khong sua tay",
            **{k: [[v, FN[k](v)] for v in vs] for k, vs in CASES.items()}}


def main():
    txt = json.dumps(build(), ensure_ascii=False, indent=1) + "\n"
    if "--check" in sys.argv:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == txt
        print("golden-net:", "OK" if ok else "CU - chay lai make_golden_net.py")
        sys.exit(0 if ok else 1)
    OUT.write_text(txt, encoding="utf-8")
    n = sum(len(v) for v in CASES.values())
    print(f"golden-net.json: {n} ca")


if __name__ == "__main__":
    main()
