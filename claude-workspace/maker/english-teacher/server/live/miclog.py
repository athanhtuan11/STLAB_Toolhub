"""Log muc mic moi 1 s ([MIC]) + tong ket phien ([MIC-SUM]) + runtime/mic.jsonl (cho voice-tuner doc may).
Chi dung numpy; dong ho theo SO MAU mic (16 kHz) nen kiem thu duoc. Khong dung toi vong am thanh ngoai 1 phep tinh/khung.

Luong do: mic = PCM s16le 16 kHz sau giai ma Opus, TRUOC VAD/AGC (giong dump wav). tts = muc PCM 24 kHz Cu gui xuong bo, do luc khung
Opus THAT SU duoc gui (pacer), TRUOC chinh am luong cua bo (bo chinh am luong trong firmware; chi ghi them tts_vol = muc may chu biet)."""
import json, time
from pathlib import Path
import numpy as np

CLIP = 32000
FLOOR = 1e-9


def dbfs(lin):
    """lin: bien do tuyen tinh 0..1 (1 = 32768) -> dBFS."""
    return 20.0 * float(np.log10(lin + FLOOR))


def lin_rms(pcm):
    """RMS tuyen tinh 0..1 cua 1 khung PCM s16le (dung cho khung TTS)."""
    a = np.frombuffer(pcm, dtype=np.int16).astype(np.float64)
    return float(np.sqrt(np.dot(a, a) / a.size)) / 32768.0 if a.size else 0.0


def _med(v):
    return float(np.median(v)) if v else None


class MicLog:
    def __init__(self, path=None, sid="", log=None, rate=16000):
        self.path, self.sid, self.log, self.rate = path, sid, log, rate
        self.vol = None                       # muc am luong (0-50) may chu biet, bridge cap nhat
        self.n_frames, self.tot_ms = 0, 0.0
        self.turns, self.user_empty = 0, 0
        self.secs = []                        # moi giay: dict (giong dong jsonl)
        self.clip_n = {True: 0, False: 0}     # theo dang_phat
        self.samp_n = {True: 0, False: 0}
        self._fh = None
        self._reset_win()

    def _reset_win(self):
        self.w_n = 0
        self.w_sq = 0.0
        self.w_peak = 0
        self.w_clip = 0
        self.w_probs = []
        self.t_n = 0                          # so khung TTS da gui xuong bo trong cua so
        self.t_sq = 0.0
        self.sent_ms = self.zero_ms = self.buf_ms = 0.0   # PCM THAT / PCM so 0 / dem (Gemini chua san sang) day len Gemini trong cua so
        self.gates = {}                                    # ten cong -> so khung (barge | vad | music | pass)
        self.tts_on = self.fd = False

    def route(self, nbytes, zero, gate, tts_on, fd, buffered=False):
        """Moi khung PCM (sau cong) dua len Gemini: zero=True neu toan so 0 (cong chan). gate = cong da xu ly khung mic."""
        ms = nbytes / 32.0
        if buffered:
            self.buf_ms += ms
        elif zero:
            self.zero_ms += ms
        else:
            self.sent_ms += ms
        self.gates[gate] = self.gates.get(gate, 0) + 1
        self.tts_on = self.tts_on or tts_on
        self.fd = fd

    def tts_sent(self, rms_lin, vol=None):
        """Goi moi khung Opus gui xuong bo (rms_lin: muc PCM khung do, 0..1, hoac None neu khong biet)."""
        self.t_n += 1
        if rms_lin is not None:
            self.t_sq += rms_lin * rms_lin
        if vol is not None:
            self.vol = vol

    def turn(self, user_empty):
        self.turns += 1
        self.user_empty += 1 if user_empty else 0

    def mic(self, pcm, prob=None):
        t0 = time.perf_counter()
        a = np.frombuffer(pcm, dtype=np.int16)
        if a.size:
            af = a.astype(np.float64)          # float64: dot int32 se tran so (32767^2 * 960 > 2^31)
            self.w_n += a.size
            self.w_sq += float(np.dot(af, af)) / (32768.0 * 32768.0)
            ab = np.abs(a.astype(np.int32))
            self.w_peak = max(self.w_peak, int(ab.max()))
            self.w_clip += int(np.count_nonzero(ab >= CLIP))
        if prob is not None:
            self.w_probs.append(float(prob))
        if self.w_n >= self.rate:
            self._flush()
        self.n_frames += 1
        self.tot_ms += (time.perf_counter() - t0) * 1000.0

    def _write(self, rec):
        if not self.path:
            return
        try:
            if self._fh is None:
                Path(self.path).parent.mkdir(parents=True, exist_ok=True)
                self._fh = open(self.path, "a", encoding="utf-8")
            self._fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            self._fh.flush()
        except OSError:
            pass

    def _flush(self):
        n = self.w_n
        playing = self.t_n > 0
        rec = {
            "k": "sec", "t": round(time.time(), 2), "sid": self.sid[:8],
            "mic_rms": round(dbfs((self.w_sq / n) ** 0.5), 1),
            "mic_peak": round(dbfs(self.w_peak / 32768.0), 1),
            "clip_pct": round(100.0 * self.w_clip / n, 2),
            "dang_phat": playing,
            "tts_rms": round(dbfs((self.t_sq / self.t_n) ** 0.5), 1) if playing else None,
            "tts_frames": self.t_n,
            "tts_vol": self.vol,
            "vad_avg": round(sum(self.w_probs) / len(self.w_probs), 2) if self.w_probs else None,
            "vad_max": round(max(self.w_probs), 2) if self.w_probs else None,
            "sent_ms": round(self.sent_ms), "zero_ms": round(self.zero_ms), "buf_ms": round(self.buf_ms),
            "held_ms": max(0, round(n * 1000.0 / self.rate - self.sent_ms - self.zero_ms - self.buf_ms)),
            "tts_on": self.tts_on, "full_duplex": self.fd,
            "gate": max(self.gates, key=self.gates.get) if self.gates else None,
        }
        self.secs.append(rec)
        self.clip_n[playing] += self.w_clip
        self.samp_n[playing] += n
        if self.log:
            fv = lambda x: "n/a" if x is None else f"{x:g}"
            self.log(f"[MIC] rms={rec['mic_rms']}dBFS peak={rec['mic_peak']}dBFS clip={rec['clip_pct']}% phat={int(playing)}"
                     f" tts={fv(rec['tts_rms'])}dBFS vol={fv(rec['tts_vol'])} vad={fv(rec['vad_avg'])}/{fv(rec['vad_max'])}"
                     f" sent={rec['sent_ms']}ms zero={rec['zero_ms']}ms buf={rec['buf_ms']}ms held={rec['held_ms']}ms"
                     f" tts_on={int(rec['tts_on'])} fd={int(rec['full_duplex'])} gate={rec['gate']}")
        self._write(rec)
        self._reset_win()

    def summary(self, nudges=0):
        """Tong ket cuoi phien: [MIC-SUM] + 1 dong jsonl k=sum. Tra dict."""
        pl = [s["mic_rms"] for s in self.secs if s["dang_phat"]]
        im = [s["mic_rms"] for s in self.secs if not s["dang_phat"]]
        noi = [s for s in self.secs if (s["vad_max"] or 0) >= 0.5]       # giay co giong (Silero) tren mic
        cp = lambda p: round(100.0 * self.clip_n[p] / self.samp_n[p], 2) if self.samp_n[p] else None
        rec = {
            "k": "sum", "t": round(time.time(), 2), "sid": self.sid[:8],
            "sec_phat": len(pl), "sec_im": len(im),
            "rms_phat_med": _med(pl), "rms_im_med": _med(im),
            "clip_phat_pct": cp(True), "clip_im_pct": cp(False),
            "sec_giong": len(noi),
            "giong_sent_ms": sum(s["sent_ms"] for s in noi), "giong_zero_ms": sum(s["zero_ms"] for s in noi),
            "tong_sent_ms": sum(s["sent_ms"] for s in self.secs), "tong_zero_ms": sum(s["zero_ms"] for s in self.secs),
            "luot_be": self.turns, "nhac_be": nudges,
            "user_rong_pct": round(100.0 * self.user_empty / self.turns, 1) if self.turns else None,
            "ms_khung_tb": round(self.tot_ms / self.n_frames, 4) if self.n_frames else 0.0,
        }
        if self.log:
            fv = lambda x: "n/a" if x is None else f"{x:g}"
            self.log(f"[MIC-SUM] rms_phat={fv(rec['rms_phat_med'])}dBFS ({rec['sec_phat']} s) rms_im={fv(rec['rms_im_med'])}dBFS ({rec['sec_im']} s)"
                     f" clip_phat={fv(rec['clip_phat_pct'])}% clip_im={fv(rec['clip_im_pct'])}% luot_be={self.turns} nhac_be={nudges}"
                     f" giong:{rec['sec_giong']}s sent={rec['giong_sent_ms']}ms zero={rec['giong_zero_ms']}ms"
                     f" tong_sent={rec['tong_sent_ms']}ms tong_zero={rec['tong_zero_ms']}ms"
                     f" user_rong={fv(rec['user_rong_pct'])}% cost={rec['ms_khung_tb']}ms/khung")
        self._write(rec)
        if self._fh is not None:
            try:
                self._fh.close()
            except OSError:
                pass
            self._fh = None
        return rec
