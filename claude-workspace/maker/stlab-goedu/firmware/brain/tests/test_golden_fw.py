"""Gate: thong dich bo nao (main/prog.c) cho dung ket qua protocol/golden-v2.json + golden-v3.json.

Bien dich prog.c + tests/run_golden.c + cJSON cua ESP-IDF tren may tinh bang zig (pip ziglang trong ../.venv-host).
run_golden.exe <2|3|run> <file>, file = {"doc":..., "ports":{...}} -> 1 dong JSON (xem run_golden.c).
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
EXE = OUT / "run_golden.exe"


def load(name):
    return json.loads((PROTO / name).read_text(encoding="utf-8"))["cases"]


V2, V3 = load("golden-v2.json"), load("golden-v3.json")


@pytest.fixture(scope="module")
def runner():
    OUT.mkdir(exist_ok=True)
    if EXE.exists():
        EXE.unlink()
    src = [BRAIN / "main" / "prog.c", BRAIN / "tests" / "run_golden.c", CJSON / "cJSON.c"]
    for s in src:
        assert s.exists(), f"thieu {s}"
    cmd = [sys.executable, "-m", "ziglang", "cc", "-std=c11", "-O1", "-Wall", "-Werror",
           "-Wno-unused-function", "-DPROG_HOST_TEST=1",
           f"-I{BRAIN / 'main'}", f"-I{CJSON}", *map(str, src), "-o", str(EXE)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode == 0, "bien dich loi:\n" + r.stderr[-3000:]
    return EXE


def run(runner, mode, wrap, tmp_path):
    f = tmp_path / "case.json"
    f.write_text(json.dumps(wrap), encoding="utf-8")
    r = subprocess.run([str(runner), mode, str(f)], capture_output=True, text=True, timeout=10)
    assert r.returncode == 0, r.stderr
    lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
    assert len(lines) == 1, f"can dung 1 dong JSON, nhan: {r.stdout!r}"
    return json.loads(lines[0])


def norm(steps):
    return [[s[0], s[1], s[2].strip(), s[3]] for s in steps]


def wrap_of(case):
    return {"doc": case["doc"], "ports": case.get("ports", {})}


def check_v2(case, got):
    if not case["ok"]:
        assert got == {"ok": False, "code": case["code"]}
        return
    assert got["ok"] is True
    assert norm(got["steps"]) == case["steps"]
    assert got["ms"] == case["ms"]
    assert sum(got["ms"]) == case["total_ms"]
    assert got["mismatch"] == case["mismatch"]


def check_v3(case, got):
    if not case["ok"]:
        assert got == {"ok": False, "code": case["code"]}
        return
    assert got["ok"] is True
    assert norm(got["main"]) == case["main"]
    assert {k: norm(v) for k, v in got["on"].items()} == case["on"]
    assert got["ms"] == case["ms"]
    assert got["armed"] == case["armed"]
    assert got["mismatch"] == case["mismatch"]


@pytest.mark.parametrize("case", V2, ids=lambda c: "v2-" + c["name"])
def test_golden_v2(runner, case, tmp_path):
    check_v2(case, run(runner, "2", wrap_of(case), tmp_path))


@pytest.mark.parametrize("case", V3, ids=lambda c: "v3-" + c["name"])
def test_golden_v3(runner, case, tmp_path):
    check_v3(case, run(runner, "3", wrap_of(case), tmp_path))


@pytest.mark.parametrize("case", [c for c in V2 if c["ok"]], ids=lambda c: "run-v2-" + c["name"])
def test_run_dispatch_v2(runner, case, tmp_path):
    check_v2(case, run(runner, "run", wrap_of(case), tmp_path))


@pytest.mark.parametrize("case", [c for c in V3 if c["ok"]], ids=lambda c: "run-v3-" + c["name"])
def test_run_dispatch_v3(runner, case, tmp_path):
    check_v3(case, run(runner, "run", wrap_of(case), tmp_path))


@pytest.mark.parametrize("doc", [
    {"v": 1, "prog": [{"id": 0, "op": "wait"}]},
    {"v": 4, "prog": [{"id": 0, "op": "wait"}]},
    {"v": "2", "prog": [{"id": 0, "op": "wait"}]},
    {"prog": [{"id": 0, "op": "wait"}]},
], ids=["v1", "v4", "v-chuoi", "thieu-v"])
def test_run_bad_version(runner, doc, tmp_path):
    assert run(runner, "run", {"doc": doc}, tmp_path) == {"ok": False, "code": "bad_version"}


def test_run_not_object(runner, tmp_path):
    assert run(runner, "run", {"doc": [1, 2]}, tmp_path) == {"ok": False, "code": "bad_json"}


def test_v2_parser_rejects_v3_and_back(runner, tmp_path):
    v3 = {"v": 3, "prog": [{"id": 0, "op": "wait"}]}
    v2 = {"v": 2, "prog": [{"id": 0, "op": "wait"}]}
    assert run(runner, "2", {"doc": v3}, tmp_path) == {"ok": False, "code": "bad_version"}
    assert run(runner, "3", {"doc": v2}, tmp_path) == {"ok": False, "code": "bad_version"}


def test_goldens_fresh():
    for script in ("make_golden_v2.py", "make_golden_v3.py"):
        r = subprocess.run([sys.executable, str(PROTO / script), "--check"], capture_output=True, text=True, cwd=PROTO)
        assert r.returncode == 0, f"{script} --check: {r.stdout[-500:]}{r.stderr[-500:]}"
