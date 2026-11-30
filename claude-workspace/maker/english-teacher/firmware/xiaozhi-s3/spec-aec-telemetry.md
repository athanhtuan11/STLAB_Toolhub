# Spec: gửi số liệu khử vọng (AEC) từ bo về máy chủ – firmware 2.5.2.17

Claude viết 2026-11-30, giao `coder`. Gate: `python check_aec_telemetry.py` (Claude viết, KHÔNG sửa) – chạy sau `sync.ps1` + `build.ps1`.

## Vì sao
Tuan: "nói rất to nhưng mic hình như thu không tốt". voice-tuner (log 2026-11-30 16:31–18:18): mức mic đủ (giọng −8…−12 dBFS),
nhưng sau ~35 phút chạy liên tục lượt bé gần như không lên (VAD median 0,12 → 0,01) – cùng firmware, cùng ngưỡng. Nghi AEC/AFE trên
bo nuốt giọng hoặc hội tụ sai, NHƯNG số liệu AEC chỉ in ra serial (`[AEC]`, `[AEC-LAG]` trong `stlab_s3.cc`, `stlab_loopback_codec.cc`)
→ máy chủ không thấy. Việc này CHỈ thêm đo + gửi, KHÔNG đổi xử lý âm thanh.

## Yêu cầu
1. `config.h`: `#define STLAB_AEC_TELEM_MS 2000` (chu kỳ gửi), `#define STLAB_AEC_TELEM 1` (0 = tắt hẳn).
2. Mỗi `STLAB_AEC_TELEM_MS` khi có phiên (DeviceState Listening hoặc Speaking) – **kể cả khi loa im** (log serial cũ chỉ in khi loa phát;
   giữ log serial như cũ) – gửi 1 MCP notification qua `Application::GetInstance().SendMcpMessage(...)` (cùng cách `notifications/stlab_touch`):
   ```
   {"jsonrpc":"2.0","method":"notifications/stlab_aec","params":{
     "up":<uptime s>,"st":"listen|speak","delay":<ms tre ref hien tai>,
     "mic":<rms mic tho truoc AFE>,"ref":<rms tham chieu loa>,"out":<rms sau AFE>,"clip":<so mau clip trong cua so>,
     "vad":<so khung AFE bao giong / tong khung trong cua so, 0..1, 2 chu so>,
     "lag":<best ms AEC-LAG gan nhat hoac -1>,"corr":<corr AEC-LAG gan nhat 2 chu so hoac -1>,
     "heap":<free heap noi KB>,"psram":<free PSRAM KB>}}
   ```
   - Thống kê RMS tách riêng khỏi bộ đếm của log serial (không làm log cũ sai), cửa sổ = chu kỳ gửi, reset sau mỗi lần gửi.
   - `vad`: lấy trạng thái VAD của AFE (`afe_fetch_result_t::vad_state`) – nếu cần, thêm patch MỚI `patches/0005-afe-vad-hook.patch`
     (hook weak giống 0002, gọi mỗi khung với vad_state), `sync.ps1` áp mọi `*.patch` như cũ. Không sửa patch 0001–0004.
   - Không gọi mạng/JSON từ task âm thanh (AFE/I2S): task âm thanh chỉ cộng số nguyên/atomic; đóng gói + `SendMcpMessage` ở timer/task
     thấp hoặc qua `Application::Schedule`. Không cấp phát lớn mỗi lần (buffer tĩnh ≤ 320 byte).
   - Không có kết nối (chưa mở kênh) → bỏ qua, không lỗi, không reset.
3. `VERSION` = `2.5.2.17`.

## Không làm
Không đổi AEC/AFE/NS/AGC, delay, mic shift, âm lượng, VAD ngưỡng, giao thức khác, màn hình. Không sửa `check_*.py`, `community/`,
`server/`. Không nạp, không chạy `release.ps1`.

## PASS
`python check_aec_telemetry.py` PASS (gồm check_s3, check_logo và build thật).
