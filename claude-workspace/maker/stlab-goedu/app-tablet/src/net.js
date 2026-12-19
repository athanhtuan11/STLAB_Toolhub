// net.js - Cài mạng hub (PROTOCOL.md mục 16). Thuần logic, không DOM; hợp lệ khớp protocol/make_golden_net.py.
// Độ dài tính theo byte UTF-8.

const NET_CODES = ['confirm_timeout', 'confirm_cancel', 'bad_net', 'bad_name', 'busy'];
const NET_BAD_CODES = ['bad_net', 'bad_name'];

// 6 màu hub: tên hiển thị, mã màu, tên hub gợi ý (đúng bảng trong spec)
export const NET_COLORS = [
  { label: 'Xanh', color: '#2E86DE', name: 'hub-xanh' },
  { label: 'Đỏ', color: '#E0453A', name: 'hub-do' },
  { label: 'Lá', color: '#27AE60', name: 'hub-la' },
  { label: 'Vàng', color: '#F1C40F', name: 'hub-vang' },
  { label: 'Tím', color: '#8E44AD', name: 'hub-tim' },
  { label: 'Cam', color: '#E67E22', name: 'hub-cam' },
];

function utf8Bytes(s) {
  return Array.from(new TextEncoder().encode(s));
}

// Tên mạng: 1–32 byte, không ký tự điều khiển (< 0x20, 0x7F).
export function ssidOk(s) {
  if (typeof s !== 'string') return false;
  const b = utf8Bytes(s);
  return b.length >= 1 && b.length <= 32 && b.every(c => c >= 32 && c !== 127);
}

// Mật khẩu: rỗng (mạng mở) hoặc 8–63 ký tự ASCII in được.
export function passOk(s) {
  if (typeof s !== 'string') return false;
  if (s === '') return true;
  const b = utf8Bytes(s);
  return b.length >= 8 && b.length <= 63 && b.every(c => c >= 32 && c <= 126);
}

// Tên hub: a–z 0–9 '-', 1–24 ký tự.
export function nameOk(s) {
  return typeof s === 'string' && s.length >= 1 && s.length <= 24 && /^[a-z0-9-]+$/.test(s);
}

export function colorOk(s) {
  return typeof s === 'string' && /^#[0-9a-fA-F]{6}$/.test(s);
}

// Số vạch sóng 1–4 theo RSSI (dBm).
export function bars(rssi) {
  if (rssi >= -55) return 4;
  if (rssi >= -67) return 3;
  if (rssi >= -75) return 2;
  return 1;
}

// ---------- thông điệp app -> hub ----------
const netJson = obj => JSON.stringify(obj);
export const msgNetGet = () => netJson({ t: 'net_get' });
export const msgNetScan = () => netJson({ t: 'net_scan' });
export const msgNetSet = (ssid, pass) => netJson({ t: 'net_set', ssid, pass });
export const msgNameSet = (name, color) => netJson({ t: 'name_set', name, color });
export const msgNetCancel = () => netJson({ t: 'net_cancel' });

// ---------- trạng thái ----------
export function initialNet() {
  return { info: null, aps: [], scanning: false, phase: 'idle', what: null, secs: 0, err: null };
}

function netInfoFrom(msg) {
  const info = Object.assign({}, msg);
  delete info.t;
  delete info.pass; // không bao giờ giữ mật khẩu
  return info;
}

export function reduceNet(s, msg) {
  if (!msg || !msg.t) return s;
  switch (msg.t) {
    case 'net': {
      const joined = s.phase === 'saved' && !!msg.sta && !!msg.ip;
      return Object.assign({}, s, { info: netInfoFrom(msg), phase: joined ? 'joined' : s.phase, err: joined ? null : s.err });
    }
    case 'net_scan_start':
      return Object.assign({}, s, { scanning: true });
    case 'net_scan': {
      const aps = (Array.isArray(msg.aps) ? msg.aps : []).slice().sort((a, b) => b.rssi - a.rssi);
      return Object.assign({}, s, { aps, scanning: false });
    }
    case 'confirm':
      return Object.assign({}, s, { phase: 'confirm', what: msg.what, secs: msg.secs, err: null });
    case 'net_ok':
      return Object.assign({}, s, { phase: 'saved', what: msg.what || s.what, err: null });
    case 'err': {
      if (NET_CODES.indexOf(msg.code) < 0) return s;
      const waiting = s.phase === 'confirm';
      const badWhileIdle = s.phase === 'idle' && NET_BAD_CODES.indexOf(msg.code) >= 0;
      if (!waiting && !badWhileIdle) return s;
      return Object.assign({}, s, { phase: 'failed', err: msg.code });
    }
    default:
      return s;
  }
}
