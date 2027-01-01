"""Keo "Nhật ký lỗi" cua may bom tu RainMaker cloud ve may tinh (chi DOC, khong gui lenh toi thiet bi).

Chay qua pull-log.bat (tu tao .venv-log + dang nhap). Ghi noi vao logs/pump-<ngay>.txt, dong moi moi 20 s.
  python pull_log.py [--once] [--node <id>] [--every 20]
"""
import argparse
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")  # cmd Windows mac dinh cp1252

HERE = Path(__file__).resolve().parent
LOGS = HERE / "logs"
DEVICE = "Nhật ký"  # trung ten thiet bi / param trong main/app_main.c
P_LOG, P_BOOT, P_PANIC, P_HEALTH = "Nhật ký thô", "Lần khởi động", "Lỗi gần nhất", "Sức khỏe"


def split_lines(text):
    # Thiet bi ghep dong bang " | "; moi dong bat dau "<lan khoi dong>|<gio> "
    return [s for s in re.split(r" \| (?=\d+\|)", text or "") if re.match(r"\d+\|", s)]


def new_lines(old, new):
    """Dong chua co trong lan doc truoc. Tra (danh sach, bi_dut): bi_dut = 2 cua so khong noi duoc -> co the mat dong."""
    if not old:
        return new, False
    for i in range(len(old)):
        tail = old[i:]
        if new[: len(tail)] == tail:
            return new[len(tail):], False
    return new, bool(new)


class Writer:
    def __init__(self, folder):
        self.folder, self.lines, self.seen = folder, [], {}

    def put(self, text):
        now = datetime.now()
        line = f"[{now:%H:%M:%S}] {text}"
        print(line, flush=True)
        self.folder.mkdir(exist_ok=True)
        with open(self.folder / f"pump-{now:%Y%m%d}.txt", "a", encoding="utf-8") as f:
            f.write(line + "\n")

    def update(self, dev):
        """dev = dict param cua thiet bi Nhat ky. Chi ghi phan moi."""
        for key in (P_BOOT, P_PANIC, P_HEALTH):
            v = dev.get(key)
            if v and v != "…" and v != self.seen.get(key):
                self.seen[key] = v
                self.put(f"## {key}: {v}")
                if key == P_PANIC and " bt 0x" in v:
                    self.put(decode(v))
        lines = split_lines(dev.get(P_LOG) or dev.get("Nhật ký"))  # ten cu: truoc 1.6.2
        fresh, gap = new_lines(self.lines, lines)
        if gap:
            self.put("-- (co the mat vai dong giua 2 lan doc) --")
        for s in fresh:
            self.put(s)
        if lines:
            self.lines = lines


def decode(text):
    r = subprocess.run(["powershell", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "decode.ps1"), text],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return "giai ma:\n" + (r.stdout or r.stderr).strip()


def find_node(node_id):
    from rmaker_lib import session
    nodes = session.Session().get_nodes() or {}
    if node_id:
        if node_id not in nodes:
            sys.exit(f"Tai khoan nay khong co node {node_id}")
        return nodes[node_id]
    for n in nodes.values():
        if DEVICE in (n.get_node_params() or {}):
            return n
    sys.exit(f"Tai khoan co {len(nodes)} thiet bi, khong thiet bi nao co muc '{DEVICE}'. "
             "May bom da cap nhat len 1.5.2 chua? Dang nhap dung tai khoan dieu khien may bom chua?")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true", help="doc 1 lan roi thoat")
    ap.add_argument("--node")
    ap.add_argument("--every", type=int, default=20)
    a = ap.parse_args()
    w = Writer(LOGS)
    node, online = None, None
    while True:
        try:
            if node is None:
                node = find_node(a.node)
                a.node = node.get_nodeid()
                w.put(f"== Bat dau, luu vao {LOGS} ==")
            st = ((node.get_node_status() or {}).get("connectivity") or {}).get("connected")
            if st is not None and st != online:
                online = st
                w.put("== THIET BI ONLINE ==" if st else "== THIET BI MAT KET NOI ==")
            w.update((node.get_node_params() or {}).get(DEVICE, {}))
        except Exception as e:  # mang chap chon / token het han -> dang nhap lai phien o vong sau
            if a.once:
                sys.exit(f"LOI: {type(e).__name__}: {e}")
            print(f"(chua doc duoc: {type(e).__name__}: {e})", flush=True)
            node = None
        if a.once:
            return
        time.sleep(max(a.every, 10))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
