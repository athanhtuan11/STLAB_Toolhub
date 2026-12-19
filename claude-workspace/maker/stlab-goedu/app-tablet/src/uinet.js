// uinet.js - màn "Cài mạng hub" (PROTOCOL.md mục 16). Logic thuần nằm ở net.js.
// Mật khẩu: chỉ nằm trong ô nhập, gửi xong xóa ngay; không lưu, không console, không log.
import { NET_COLORS, ssidOk, passOk, nameOk, colorOk, bars, msgNetGet, msgNetScan, msgNetSet, msgNameSet, msgNetCancel, reduceNet } from './net.js';

const NET_SVG = 'http://www.w3.org/2000/svg';

const NET_FAIL_TEXT = {
  confirm_timeout: 'Hết 30 giây chưa nhấn nút Chọn',
  confirm_cancel: 'Đã hủy',
  busy: 'Hub đang chạy chương trình – bấm Dừng trước',
  bad_net: 'Hub báo dữ liệu sai',
  bad_name: 'Hub báo dữ liệu sai',
};

const NET_ERR_SSID = 'Tên mạng 1–32 byte, không có ký tự điều khiển';
const NET_ERR_PASS = 'Mật khẩu 8–63 ký tự, không dấu';
const NET_ERR_PASS_NEED = 'Mạng này có mật khẩu: nhập 8–63 ký tự, không dấu';
const NET_ERR_NAME = 'Tên hub: chữ a–z không dấu, số, dấu gạch ngang, 1–24 ký tự';
const NET_ERR_COLOR = 'Chọn một màu cho hub';

// callbacks: { send(text) -> bool, showScreen(name), useAddress(host) }
export function installNetUI(S, cb) {
  const $ = id => document.getElementById(id);
  let demo = false;
  let lockSel = null;      // mạng đang chọn có mật khẩu? (null = gõ tay / chưa biết)
  let colorIdx = -1;       // ô màu đang chọn
  let deadline = 0;        // thời điểm hết hạn xác nhận (ms)
  let ticker = null;
  let lastPhase = 'idle';

  // ---------- phần tử nhỏ ----------
  function barsEl(rssi) {
    const box = document.createElement('span');
    box.className = 'net-bars';
    const n = bars(rssi);
    for (let i = 1; i <= 4; i++) {
      const b = document.createElement('i');
      b.style.height = (i * 25) + '%';
      if (i <= n) b.className = 'on';
      box.appendChild(b);
    }
    return box;
  }

  function lockEl() {
    const svg = document.createElementNS(NET_SVG, 'svg');
    svg.setAttribute('viewBox', '0 0 24 24');
    svg.setAttribute('class', 'net-lock');
    const body = document.createElementNS(NET_SVG, 'rect');
    body.setAttribute('x', '5'); body.setAttribute('y', '10'); body.setAttribute('width', '14'); body.setAttribute('height', '11'); body.setAttribute('rx', '2');
    body.setAttribute('fill', 'currentColor');
    const arc = document.createElementNS(NET_SVG, 'path');
    arc.setAttribute('d', 'M8 10V7a4 4 0 0 1 8 0v3');
    arc.setAttribute('fill', 'none'); arc.setAttribute('stroke', 'currentColor'); arc.setAttribute('stroke-width', '2.4'); arc.setAttribute('stroke-linecap', 'round');
    svg.appendChild(arc);
    svg.appendChild(body);
    return svg;
  }

  function setErr(id, text) { $(id).textContent = text; }
  function clearErrs() { setErr('net-err-ssid', ''); setErr('net-err-pass', ''); setErr('net-err-name', ''); }

  // ---------- vẽ từng vùng ----------
  function renderStatus() {
    const info = S.net.info;
    const connected = linked();
    $('net-guide').hidden = connected;
    const dot = $('net-dot');
    if (!info) {
      $('net-state').textContent = connected ? 'Đang hỏi hub…' : 'Chưa nối hub';
      $('net-details').textContent = '';
      dot.style.background = '#B4C0BA';
      return;
    }
    $('net-state').textContent = info.name || 'hub';
    dot.style.background = colorOk(info.color) ? info.color : '#B4C0BA';
    const lines = [];
    if (info.ap) lines.push('Đang ở điểm phát ' + (info.ap_ssid || ''));
    if (info.sta) lines.push('Đã vào mạng ' + (info.ssid || '') + ' – địa chỉ ' + (info.name || 'hub') + '.local hoặc ' + (info.ip || ''));
    if (!info.ssid) lines.push('Chưa có Wi-Fi');
    $('net-details').textContent = lines.join('\n');
  }

  function renderList() {
    $('net-scan-status').textContent = S.net.scanning ? 'Đang quét…' : (S.net.aps.length ? S.net.aps.length + ' mạng' : '');
    const box = $('net-list');
    box.textContent = '';
    S.net.aps.forEach(ap => {
      const b = document.createElement('button');
      b.className = 'net-ap';
      if ($('net-ssid').value === ap.ssid) b.classList.add('on');
      const name = document.createElement('span');
      name.className = 'net-ap-name';
      name.textContent = ap.ssid;
      b.appendChild(name);
      b.appendChild(barsEl(ap.rssi));
      if (ap.lock) b.appendChild(lockEl());
      b.addEventListener('click', () => pickAp(ap));
      box.appendChild(b);
    });
  }

  function renderColors() {
    const box = $('net-colors');
    box.textContent = '';
    NET_COLORS.forEach((c, i) => {
      const b = document.createElement('button');
      b.className = 'net-color' + (i === colorIdx ? ' on' : '');
      b.setAttribute('aria-label', c.label);
      const sw = document.createElement('i');
      sw.style.background = c.color;
      const lb = document.createElement('span');
      lb.textContent = c.label;
      b.appendChild(sw);
      b.appendChild(lb);
      b.addEventListener('click', () => pickColor(i));
      box.appendChild(b);
    });
  }

  function renderEnabled() {
    const ok = linked() && S.net.phase !== 'confirm';
    ['net-scan', 'net-save', 'net-name-save'].forEach(id => { $(id).disabled = !ok; });
    $('net-pass').disabled = lockSel === false;
    $('net-pass-toggle').disabled = lockSel === false;
  }

  function overlayText() {
    const s = S.net, info = s.info || {};
    switch (s.phase) {
      case 'saved':
        return s.what === 'name'
          ? { title: 'Đã lưu', text: 'Hub đang khởi động lại…', btn: ['net-close'] }
          : { title: 'Đã lưu', text: 'Đã lưu. Hub đang nối mạng ' + (info.ssid || '') + '…', btn: ['net-close'] };
      case 'joined':
        return {
          title: 'Hub đã vào mạng',
          text: 'Hub đã vào mạng ' + (info.ssid || '') + '. Chuyển máy tính bảng sang Wi-Fi ' + (info.ssid || '') + ', rồi bấm Dùng địa chỉ này',
          btn: ['net-use-address', 'net-close'],
        };
      case 'failed':
        return { title: 'Chưa xong', text: NET_FAIL_TEXT[s.err] || 'Có lỗi', btn: ['net-retry', 'net-close'], fail: true };
      default:
        return null;
    }
  }

  function renderOverlay() {
    const s = S.net;
    const ov = $('net-overlay');
    ['net-cancel', 'net-use-address', 'net-retry', 'net-close'].forEach(id => { $(id).hidden = true; });
    if (s.phase === 'confirm') {
      $('net-ov-title').textContent = s.what === 'name' ? 'Đổi tên hub' : 'Lưu Wi-Fi vào hub';
      $('net-ov-text').textContent = 'Nhấn nút Chọn (nút trái) trên hub để xác nhận';
      $('net-ov-text').className = 'net-big';
      $('net-cancel').hidden = false;
      $('net-ov-count').hidden = false;
      ov.hidden = false;
      startCountdown();
      return;
    }
    stopCountdown();
    const t = overlayText();
    if (!t) { ov.hidden = true; return; }
    $('net-ov-title').textContent = t.title;
    $('net-ov-text').textContent = t.text;
    $('net-ov-text').className = t.fail ? 'net-bad' : '';
    $('net-ov-count').hidden = true;
    t.btn.forEach(id => { $(id).hidden = false; });
    ov.hidden = false;
  }

  function startCountdown() {
    if (lastPhase !== 'confirm' || !deadline) deadline = Date.now() + Math.max(0, S.net.secs) * 1000;
    tickCountdown();
    if (!ticker) ticker = setInterval(tickCountdown, 250);
  }
  function tickCountdown() {
    const left = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
    $('net-ov-count').textContent = left + ' giây';
  }
  function stopCountdown() {
    if (ticker) { clearInterval(ticker); ticker = null; }
    deadline = 0;
  }

  function linked() { return demo || !!(S.link && S.link.hello); }

  function render() {
    renderStatus();
    renderList();
    renderColors();
    renderEnabled();
    renderOverlay();
    lastPhase = S.net.phase;
  }

  // ---------- thao tác ----------
  function pickAp(ap) {
    $('net-ssid').value = ap.ssid;
    lockSel = !!ap.lock;
    if (!ap.lock) $('net-pass').value = '';
    setErr('net-err-ssid', '');
    setErr('net-err-pass', '');
    render();
  }

  function pickColor(i) {
    colorIdx = i;
    $('net-name').value = NET_COLORS[i].name;
    setErr('net-err-name', '');
    renderColors();
  }

  function onScan() {
    if (demo) return;
    S.net = reduceNet(S.net, { t: 'net_scan_start' });
    cb.send(msgNetScan());
    render();
  }

  function onSave() {
    const ssid = $('net-ssid').value;
    const pass = lockSel === false ? '' : $('net-pass').value;
    clearErrs();
    let bad = false;
    if (!ssidOk(ssid)) { setErr('net-err-ssid', NET_ERR_SSID); bad = true; }
    if (!passOk(pass)) { setErr('net-err-pass', NET_ERR_PASS); bad = true; }
    else if (lockSel === true && pass === '') { setErr('net-err-pass', NET_ERR_PASS_NEED); bad = true; }
    if (bad) return;
    if (!demo) cb.send(msgNetSet(ssid, pass));
    $('net-pass').value = '';   // xóa ngay sau khi gửi
  }

  function onSaveName() {
    const name = $('net-name').value;
    clearErrs();
    if (!nameOk(name)) { setErr('net-err-name', NET_ERR_NAME); return; }
    if (colorIdx < 0) { setErr('net-err-name', NET_ERR_COLOR); return; }
    const color = NET_COLORS[colorIdx].color;
    if (!colorOk(color)) return;
    if (!demo) cb.send(msgNameSet(name, color));
  }

  // điền sẵn màu + tên hub hiện tại vào phần "Đổi tên"
  function syncFromInfo(info) {
    colorIdx = NET_COLORS.findIndex(c => c.color.toLowerCase() === String(info.color).toLowerCase());
    if (!$('net-name').value) $('net-name').value = info.name || '';
  }

  function resetPhase() {
    S.net = Object.assign({}, S.net, { phase: 'idle', err: null });
    render();
  }

  function onCancel() {
    if (!demo) cb.send(msgNetCancel());
    else resetPhase();
  }

  function onUseAddress() {
    const info = S.net.info || {};
    const host = info.ip || ((info.name || 'hub') + '.local');
    cb.useAddress(host);
    resetPhase();
  }

  function bind() {
    $('net-scan').addEventListener('click', onScan);
    $('net-save').addEventListener('click', onSave);
    $('net-name-save').addEventListener('click', onSaveName);
    $('net-cancel').addEventListener('click', onCancel);
    $('net-close').addEventListener('click', resetPhase);
    $('net-retry').addEventListener('click', resetPhase);
    $('net-use-address').addEventListener('click', onUseAddress);
    $('net-pass-toggle').addEventListener('click', () => {
      const p = $('net-pass');
      const show = p.type === 'password';
      p.type = show ? 'text' : 'password';
      $('net-pass-toggle').textContent = show ? 'Ẩn' : 'Hiện';
    });
    $('net-ssid').addEventListener('input', () => { lockSel = null; setErr('net-err-ssid', ''); renderEnabled(); });
    $('net-pass').addEventListener('input', () => setErr('net-err-pass', ''));
    $('net-name').addEventListener('input', () => setErr('net-err-name', ''));
  }
  bind();

  // ---------- dữ liệu giả cho #net,demo ----------
  function loadDemo(extra) {
    const demoNet = { t: 'net', name: 'hub-xanh', color: '#2E86DE', ssid: '', sta: false, ip: '', ap: true, ap_ssid: 'hub-xanh' };
    const demoAps = [
      { ssid: 'STLab-Hoc-Duong', rssi: -48, lock: true },
      { ssid: 'Trường Cây Nho', rssi: -62, lock: true },
      { ssid: 'Khach', rssi: -72, lock: false },
      { ssid: 'Quan-Cafe', rssi: -84, lock: true },
    ];
    S.net = reduceNet(S.net, demoNet);
    S.net = reduceNet(S.net, { t: 'net_scan', aps: demoAps });
    if (extra === 'confirm') S.net = reduceNet(S.net, { t: 'confirm', what: 'wifi', secs: 24 });
    if (extra === 'joined') {
      S.net = reduceNet(S.net, { t: 'net_ok', what: 'wifi' });
      S.net = reduceNet(S.net, { t: 'net', name: 'hub-xanh', color: '#2E86DE', ssid: 'Trường Cây Nho', sta: true, ip: '192.168.1.23', ap: true, ap_ssid: 'hub-xanh' });
    }
    if (extra === 'failed') {
      S.net = reduceNet(S.net, { t: 'confirm', what: 'wifi', secs: 30 });
      S.net = reduceNet(S.net, { t: 'err', code: 'confirm_timeout' });
    }
  }

  // ---------- giao diện công khai ----------
  return {
    // isDemo: giả dữ liệu, không gửi gì; extra: '', 'confirm', 'joined', 'failed'
    open(isDemo, extra) {
      demo = !!isDemo;
      lockSel = null;
      clearErrs();
      cb.showScreen('net');
      if (demo) {
        loadDemo(extra);
        syncFromInfo(S.net.info);
      } else {
        S.net = Object.assign({}, S.net, { phase: 'idle', err: null });
        cb.send(msgNetGet());
        if (S.net.info && colorIdx < 0) syncFromInfo(S.net.info);
      }
      render();
    },
    // gọi cho mọi thông điệp từ hub (S.net đã được ui.js cập nhật bằng reduceNet)
    update(msg) {
      if (msg && msg.t === 'confirm') deadline = 0;   // yêu cầu mới: đếm lại từ đầu
      if (msg && msg.t === 'net' && S.net.info && colorIdx < 0) syncFromInfo(S.net.info);
      if (S.screen === 'net') render();
    },
    render,
  };
}
