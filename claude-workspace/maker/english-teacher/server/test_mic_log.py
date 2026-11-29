# Gate log mic ([MIC]/[MIC-SUM]/runtime mic.jsonl). Chay: runtime\.venv\Scripts\python.exe -X utf8 test_mic_log.py
import json, sys, tempfile
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "live"))
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

from miclog import MicLog, lin_rms, dbfs   # noqa: E402

FR = 1000                                    # 62,5 ms @16 kHz: 16 khung = dung 1 s (cua so giay thang hang)
def pcm(amp, n=FR, clip_frac=0.0):
    a = np.full(n, amp, dtype=np.int16)
    a[1::2] = -amp
    k = int(n * clip_frac)
    if k:
        a[:k] = 32767
    return a.tobytes()

lines = []
tmp = Path(tempfile.mkdtemp()) / "mic.jsonl"
ml = MicLog(tmp, "abcdef0123", lines.append)
# 4 s: Cu dang phat (mic bao hoa 10 % clip, tts -20 dBFS), 3 s im (be noi nho ~ -30 dBFS, vad cao)
tts_amp = int(0.1 * 32768)                   # -20 dBFS
n = 0
for sec in range(4):                         # phat
    for _ in range(16):                      # ~1.02 s
        ml.route(FR * 2, True, "barge", True, True)
        ml.tts_sent(lin_rms(pcm(tts_amp)), vol=30)
        ml.mic(pcm(20000, clip_frac=0.1), prob=0.2)
for sec in range(3):                         # im / be noi
    for _ in range(16):
        ml.route(FR * 2, False, "vad", False, True)
        ml.mic(pcm(1000), prob=0.9)
ml.turn(True); ml.turn(False); ml.turn(False)
sm = ml.summary(nudges=2)
secs = [json.loads(x) for x in tmp.read_text(encoding="utf-8").splitlines()]
rows = [r for r in secs if r["k"] == "sec"]
ok(len(rows) == 7 and secs[-1]["k"] == "sum", "7 dong giay + 1 dong tong ket trong jsonl")
r0, r6 = rows[0], rows[-1]
ok(r0["dang_phat"] is True and r6["dang_phat"] is False, "dang_phat dung (phat / im)")
ok(abs(r0["tts_rms"] - (-20.0)) < 0.3 and r6["tts_rms"] is None, f"tts_rms ~ -20 dBFS ({r0['tts_rms']})")
ok(abs(r6["mic_rms"] - dbfs(1000 / 32768)) < 0.2, f"mic_rms im dung ({r6['mic_rms']})")
ok(abs(r0["clip_pct"] - 10.0) < 0.5 and r6["clip_pct"] == 0.0, f"clip% dung ({r0['clip_pct']})")
ok(r0["mic_peak"] > -0.1 and r0["tts_vol"] == 30, "peak ~0 dBFS, tts_vol ghi")
ok(r6["vad_avg"] == 0.9 and r0["vad_max"] == 0.2, "vad avg/max dung")
ok(r0["zero_ms"] > 950 and r0["sent_ms"] == 0 and r0["gate"] == "barge" and r0["tts_on"], "luc phat: toan zero_ms, gate=barge")
ok(r6["sent_ms"] > 950 and r6["zero_ms"] == 0 and r6["gate"] == "vad", "luc im: sent_ms that, gate=vad")
ok(sm["sec_phat"] == 4 and sm["sec_im"] == 3 and sm["rms_phat_med"] > sm["rms_im_med"], "tong ket: trung vi phat > im")
ok(sm["clip_phat_pct"] > 9 and sm["clip_im_pct"] == 0, "tong ket clip phat vs im")
ok(sm["luot_be"] == 3 and sm["nhac_be"] == 2 and abs(sm["user_rong_pct"] - 33.3) < 0.1, "luot be / nhac be / user rong 33,3 %")
ok(sm["giong_sent_ms"] >= 2900 and sm["giong_zero_ms"] == 0, "tong ket giong be: sent vs zero")
ok(any(l.startswith("[MIC] ") for l in lines) and any(l.startswith("[MIC-SUM]") for l in lines), "co dong [MIC] va [MIC-SUM]")

# chi phi
ml2 = MicLog(None, "x")
fr = pcm(3000)
for _ in range(3000):
    ml2.mic(fr, 0.5)
    ml2.route(FR * 2, False, "vad", False, True)
    ml2.tts_sent(0.1)
per = ml2.tot_ms / ml2.n_frames
print(f"chi phi MicLog.mic: {per:.4f} ms/khung (route+tts_sent gan nhu 0)")
ok(per < 0.2, "chi phi < 0,2 ms/khung")

# VadGate: giong luc phat tach khoi giong be (neu co model Silero)
try:
    from vad_gate import VadGate
    g = VadGate(HERE, 0.5, log=lines.append)
    g.simple = True
    g.playing = True
    rng = np.random.default_rng(1)
    t = np.arange(FR) / 16000.0
    for i in range(30):
        x = (8000 * np.sin(2 * np.pi * 180 * t) * (1 + np.sin(2 * np.pi * 4 * (t + i * 0.06))) * 0.5
             + rng.normal(0, 500, FR)).astype(np.int16).tobytes()
        g.process(x)
    for _ in range(20):
        g.process(bytes(FR * 2))
    ll = [l for l in lines if l.startswith("[LIVE-LEVEL]")]
    ok(not ll or ("giong=n/a" in ll[-1] and "giong_phat=" in ll[-1]), "LIVE-LEVEL: luc phat -> giong_phat, giong=n/a")
except FileNotFoundError:
    print("SKIP VadGate (khong co model)")
print("\nTONG: " + ("PASS" if not fails else f"FAIL {len(fails)}"))
sys.exit(1 if fails else 0)
