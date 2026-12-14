// ui2.js - giao diện cấp 2 (hub chung, giao thức v4), bố cục B "Hub ở giữa" (level-2-essential/design/app-design-spec.md).
// Man hinh: chon cap · Soan (Hinh / Chu) · Thiet bi · Bai hoc (danh sach + 1 bai) · Ma tran 5x5.
// Dung chung voi ui.js (cung 1 <script>): toast/warn/tone/send/store/load/openTeacher/showScreen/S.link.
import { validate4, mismatches4 } from './proto4.js';
import { createSim } from './sim4.js';
import { lessonList, lessonById, lessonMeta, lessonDone } from './lessons.js';
import { emptyState4, cloneState4, toDoc4, fromDoc4, find4, newBlock4, add4, remove4, move4, setParam4, countBlocks4 } from './edit4.js';
import { msgRun, msgStop } from './link.js';

// ---------- bảng tra ----------
const L2_PORTS = ['A', 'B', 'C', 'D'];
const L2_SYM = { A: '▲', B: '★', C: '●', D: '■' };
const L2_SHAPE = { A: 'p-tri', B: 'p-star', C: 'p-circle', D: 'p-square' };
const L2_PCOL = { A: '#E5484D', B: '#8E44AD', C: '#2E9E57', D: '#2E88E8' };
const L2_DEVS = ['none', 'motor', 'servo', 'light', 'button'];
const L2_DEV_NAME = { none: 'Chưa cắm', motor: 'Motor', servo: 'Servo', light: 'Đèn', button: 'Chạm' };
const L2_DEV_ICON = { motor: 'i-spin', servo: 'i-wave', light: 'i-bulb', button: 'i-touch', none: 'i-plus' };
const L2_COLORS = ['#E5484D', '#2E9E57', '#2E6FD8', '#F5C400', '#8E44AD', '#CBD5D0'];
const L2_COLOR_NAMES = ['đỏ', 'xanh lá', 'xanh dương', 'vàng', 'tím', 'tắt'];
const L2_NOTE_NAMES = ['Đô', 'Rê', 'Mi', 'Fa', 'Sol', 'La', 'Si', 'Đô cao', 'Rê cao', 'Mi cao', 'Fa cao', 'Sol cao', 'La cao', 'Si cao', 'Đô cao nhất'];
const L2_SEMI = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19, 21, 23, 24];
const L2_GROUP = { motor_on: 'move', motor_off: 'move', drive: 'move', servo: 'move', light: 'snd', matrix: 'snd', matrix_off: 'snd', sound: 'snd',
  wait: 'ctrl', repeat: 'ctrl', wait_touch: 'ctrl', wait_btn: 'ctrl', when_btn: 'evt', when_touch: 'evt' };
const L2_ICON = { motor_on: 'i-spin', motor_off: 'i-stop', drive: 'i-drive', servo: 'i-wave', light: 'i-bulb', matrix: 'i-matrix', matrix_off: 'i-matrix',
  sound: 'i-sound', wait: 'i-wait', repeat: 'i-repeat', wait_touch: 'i-touch', wait_btn: 'i-button', when_btn: 'i-button', when_touch: 'i-touch' };
const L2_KIT = [
  { g: 'move', op: 'motor_on', label: 'Motor quay' }, { g: 'move', op: 'motor_on', dir: -1, label: 'Quay ngược' },
  { g: 'move', op: 'drive', label: 'Hai motor chạy' }, { g: 'move', op: 'motor_off', label: 'Motor dừng' }, { g: 'move', op: 'servo', label: 'Servo' },
  { g: 'snd', op: 'light', label: 'Đèn' }, { g: 'snd', op: 'matrix', label: 'Ma trận' }, { g: 'snd', op: 'matrix_off', label: 'Tắt ma trận' },
  { g: 'snd', op: 'sound', label: 'Nốt nhạc' },
  { g: 'ctrl', op: 'wait', label: 'Chờ' }, { g: 'ctrl', op: 'repeat', label: 'Lặp' }, { g: 'ctrl', op: 'wait_touch', label: 'Chờ chạm' },
  { g: 'ctrl', op: 'wait_btn', label: 'Chờ nút Chọn' },
  { g: 'evt', op: 'when_btn', label: 'Khi nhấn nút Chọn' }, { g: 'evt', op: 'when_touch', label: 'Khi chạm' }
];
const L2_GROUPS = [{ g: 'move', icon: 'i-spin', name: 'Chuyển động' }, { g: 'snd', icon: 'i-bulb', name: 'Đèn và âm' },
  { g: 'ctrl', icon: 'i-repeat', name: 'Điều khiển' }, { g: 'evt', icon: 'i-button', name: 'Sự kiện' }];
const L2_ERR = { too_many_blocks: 'Nhiều khối quá rồi (tối đa 40).', too_deep: 'Chỉ lặp trong lặp được 2 tầng.', dup_event: 'Khối sự kiện này có rồi.',
  too_many_events: 'Chỉ có tối đa 3 khối sự kiện.', bad_arg: 'Số này không dùng được.', bad_target: 'Không thả vào chỗ này được.',
  bad_event: 'Khối sự kiện không kéo đi được.', not_found: 'Không tìm thấy khối.', empty: 'Khối Lặp / Khi còn trống, hãy thêm khối vào trong.',
  empty_event: 'Khối Khi còn trống, hãy thêm khối vào trong.', bad_port: 'Chưa chọn cổng.' };
const L2_PRESETS = [
  { name: 'Mặt cười', img: ['01010', '01010', '00000', '10001', '01110'].join('') },
  { name: 'Tim', img: ['01010', '11111', '11111', '01110', '00100'].join('') },
  { name: 'Mũi tên', img: ['00100', '01110', '10101', '00100', '00100'].join('') },
  { name: 'Số 1', img: ['00100', '01100', '00100', '00100', '01110'].join('') },
  { name: 'Số 2', img: ['01110', '10001', '00110', '01000', '11111'].join('') },
  { name: 'Số 3', img: ['11110', '00001', '01110', '00001', '11110'].join('') }
];
const L2_NUM_LISTS = {
  speed: [10, 20, 30, 40, 50, 60, 70, 80, 90, 100],
  secs0: [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5, 8, 8.5, 9, 9.5, 10],
  secs: [0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5, 8, 8.5, 9, 9.5, 10],
  angle: [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 130, 140, 150, 160, 170, 180],
  n: [2, 3, 4, 5, 6, 7, 8, 9, 10, 0]
};
const L2_PRIMARY = { motor_on: ['secs', 'secs0', 'giây'], drive: ['secs', 'secs', 'giây'], servo: ['angle', 'angle', 'độ'], wait: ['secs', 'secs', 'giây'], repeat: ['n', 'n', 'lần'] };

const L2 = {
  view: 'edit', mode: 'shape', cur: emptyState4(), slots: {}, slot: 'free', sel: null, into: null, kitGroup: 'move',
  ports: { A: 'none', B: 'none', C: 'none', D: 'none' }, sim: null, real: false, actId: null, bad: [], teacher: false,
  lessonId: null, matrix: null, plug: null, flash: {}, mAng: { A: 0, B: 0, C: 0, D: 0 }, raf: 0, last: 0, drag: null, dragFired: false, hold: null
};
L2.slots.free = L2.cur;

function l2$(id) { return document.getElementById(id); }
function l2el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}
function l2fmt(n) { return String(n).replace('.', ','); }
function l2color(i) { return L2_COLORS[i]; }
function l2noteName(n) { const nn = lessonMeta().notes; return (nn && nn[n]) || L2_NOTE_NAMES[n]; }
function l2colorName(i) { const cc = lessonMeta().colors; return (cc && cc[i]) || L2_COLOR_NAMES[i]; }
function l2err(code) { return L2_ERR[code] || ('Lỗi: ' + code); }

// ---------- thiết bị / cổng ----------
function l2IsRealHub() {
  const h = S.link.hello;
  return S.link.conn === 'on' && !!h && h.kind === 'hub' && Array.isArray(h.proto) && h.proto.indexOf(4) >= 0;
}
function l2Ports() {
  if (!l2IsRealHub()) return L2.ports;
  const m = { A: 'none', B: 'none', C: 'none', D: 'none' };
  for (const p of S.link.ports || []) if (p && m[p.p] !== undefined) m[p.p] = p.dev || 'none';
  return m;
}
function l2BattPct() {
  const h = S.link.hello;
  if (!l2IsRealHub() || !h || typeof h.batt_mv !== 'number') return null;
  return Math.max(0, Math.min(100, Math.round((h.batt_mv - 6000) / 24)));   // 2S: 6,0 V (0 %) ... 8,4 V (100 %), TODO hiệu chỉnh theo pin thật
}
function l2Badge(port, cls) {
  const d = l2el('span', 'l2pb' + (cls ? ' ' + cls : ''));
  d.style.background = L2_PCOL[port];
  d.appendChild(svgUse(L2_SHAPE[port]));
  return d;
}

// ---------- chương trình: dựng khối ----------
function l2Matrix5(img, color, cls) {
  const g = l2el('div', 'l2m5' + (cls ? ' ' + cls : ''));
  for (let i = 0; i < 25; i++) {
    const c = l2el('i');
    if (img[i] === '1') c.style.background = l2color(color);
    g.appendChild(c);
  }
  return g;
}
function l2Primary(b) {
  const pr = L2_PRIMARY[b.op];
  if (!pr) return null;
  const v = b[pr[0]];
  return { key: pr[0], list: L2_NUM_LISTS[pr[1]], unit: pr[2], text: b.op === 'repeat' && v === 0 ? '∞' : (b.op === 'motor_on' && v === 0 ? 'mãi' : l2fmt(v)) };
}
function l2Card(b) {
  const grp = L2_GROUP[b.op];
  const c = l2el('div', 'l2blk ' + grp);
  c.dataset.uid = b.id;
  if (L2.sel === b.id) c.classList.add('sel');
  if (L2.bad.indexOf(b.id) >= 0) c.classList.add('bad');
  if (L2.actId === b.id) c.classList.add('act');
  const ic = svgUse(L2_ICON[b.op], 'l2ic' + (b.op === 'motor_on' && b.dir === -1 ? ' flip' : '') + (b.op === 'matrix_off' ? ' dim' : ''));
  c.appendChild(ic);
  if (b.port) c.appendChild(l2Badge(b.port, 'corner'));
  else if (b.op === 'drive') { c.appendChild(l2Badge('A', 'corner')); c.appendChild(l2Badge('B', 'corner c2')); }
  const pill = l2el('div', 'l2pill');
  const pr = l2Primary(b);
  if (pr) {
    const val = l2el('div', 'l2val');
    val.appendChild(l2el('b', '', pr.text));
    val.appendChild(l2el('small', '', pr.unit));
    const m = l2el('button', 'stp', '−'); m.dataset.key = pr.key; m.dataset.d = '-1'; m.setAttribute('aria-label', 'Giảm');
    const p = l2el('button', 'stp', '+'); p.dataset.key = pr.key; p.dataset.d = '1'; p.setAttribute('aria-label', 'Tăng');
    pill.appendChild(m); pill.appendChild(val); pill.appendChild(p);
  } else if (b.op === 'light') {
    const dot = l2el('i', 'l2dot'); dot.style.background = l2color(b.color); pill.appendChild(dot); pill.appendChild(l2el('small', '', l2colorName(b.color)));
  } else if (b.op === 'matrix') {
    pill.appendChild(l2Matrix5(b.img, b.color, 'mini'));
  } else if (b.op === 'sound') {
    pill.appendChild(l2el('b', 'l2nt', l2noteName(b.note)));
  } else if (b.op === 'drive') {
    pill.appendChild(l2el('b', 'l2nt', { fwd: 'Tới', back: 'Lùi', left: 'Trái', right: 'Phải' }[b.dir]));
  } else if (b.op === 'motor_on') {
    pill.appendChild(l2el('small', '', b.speed + ' %'));
  } else pill.classList.add('empty');
  if (pr || b.op === 'light' || b.op === 'matrix' || b.op === 'sound' || b.op === 'drive') c.appendChild(pill);
  else if (b.op === 'when_btn') c.appendChild(l2el('small', 'l2cap', 'nút Chọn'));
  else if (b.op === 'wait_btn') c.appendChild(l2el('small', 'l2cap', 'nút Chọn'));
  else if (b.op === 'motor_off') c.appendChild(l2el('small', 'l2cap', 'dừng'));
  else if (b.op === 'matrix_off') c.appendChild(l2el('small', 'l2cap', 'tắt'));
  else if (b.op === 'wait_touch' || b.op === 'when_touch') c.appendChild(l2el('small', 'l2cap', 'chạm'));
  if (b.op === 'motor_on' && pr) { /* tốc độ hiện ở ô chỉnh */ }
  return c;
}
function l2Frame(b, depth) {
  const f = l2el('div', 'l2frame ' + L2_GROUP[b.op] + ' d' + depth);
  f.dataset.frame = b.id;
  if (L2.into === b.id) f.classList.add('target');
  f.appendChild(l2Card(b));
  for (const c of b.body) f.appendChild(c.body ? l2Frame(c, depth + 1) : l2Card(c));
  if (!b.body.length) f.appendChild(l2el('div', 'l2drop', 'thả khối vào đây'));
  return f;
}
// ---------- chế độ Chữ ----------
function l2Say(b) {
  const P = k => ({ p: b.port, k });
  switch (b.op) {
    case 'motor_on': return ['Motor ', P(), ' quay ', b.dir === 1 ? 'chiều kim đồng hồ' : 'ngược chiều kim đồng hồ', ' ' + b.speed + ' %', b.secs > 0 ? ' trong ' + l2fmt(b.secs) + ' giây' : ' mãi (chương trình chạy tiếp)'];
    case 'motor_off': return ['Motor ', P(), ' dừng'];
    case 'drive': return ['Xe hai motor ', { p: 'A' }, { p: 'B' }, ' ' + { fwd: 'đi tới', back: 'đi lùi', left: 'rẽ trái', right: 'rẽ phải' }[b.dir] + ' ' + b.speed + ' % trong ' + l2fmt(b.secs) + ' giây'];
    case 'servo': return ['Servo ', P(), ' quay tới ' + b.angle + '°'];
    case 'light': return ['Đèn ', P(), b.color === 5 ? ' tắt' : ' sáng màu ' + l2colorName(b.color)];
    case 'matrix': return ['Ma trận hiện hình ', { mat: b }, ' màu ' + l2colorName(b.color)];
    case 'matrix_off': return ['Tắt ma trận'];
    case 'sound': return ['Phát nốt ' + l2noteName(b.note) + ' trong ' + l2fmt(b.secs) + ' giây'];
    case 'wait': return ['Chờ ' + l2fmt(b.secs) + ' giây'];
    case 'repeat': return [b.n === 0 ? 'Lặp mãi mãi:' : 'Lặp lại ' + b.n + ' lần:'];
    case 'wait_touch': return ['Chờ chạm khối ', P()];
    case 'wait_btn': return ['Chờ nhấn nút Chọn'];
    case 'when_btn': return ['Khi nhấn nút Chọn:'];
    case 'when_touch': return ['Khi chạm khối ', P(), ':'];
    default: return [b.op];
  }
}
function l2SayText(b) {
  return l2Say(b).map(x => (typeof x === 'string' ? x : x.p ? L2_SYM[x.p] : x.mat ? '[hình]' : '')).join('');
}
function l2Line(b, depth) {
  const grp = L2_GROUP[b.op];
  const wrap = l2el('div', 'l2lw ' + grp);
  const ln = l2el('div', 'l2line ' + grp);
  ln.dataset.uid = b.id;
  if (L2.sel === b.id) ln.classList.add('sel');
  if (L2.bad.indexOf(b.id) >= 0) ln.classList.add('bad');
  if (L2.actId === b.id) ln.classList.add('act');
  const ic = l2el('span', 'l2lic');
  ic.appendChild(svgUse(L2_ICON[b.op], 'l2ic' + (b.op === 'motor_on' && b.dir === -1 ? ' flip' : '')));
  ln.appendChild(ic);
  const tx = l2el('span', 'l2ltx');
  for (const part of l2Say(b)) {
    if (typeof part === 'string') tx.appendChild(document.createTextNode(part));
    else if (part.mat) tx.appendChild(l2Matrix5(part.mat.img, part.mat.color, 'tiny'));
    else { const s = l2el('b', 'l2sym', L2_SYM[part.p]); s.style.color = L2_PCOL[part.p]; tx.appendChild(s); }
  }
  ln.appendChild(tx);
  wrap.appendChild(ln);
  if (b.body) {
    const kids = l2el('div', 'l2kids');
    kids.dataset.frame = b.id;
    if (L2.into === b.id) kids.classList.add('target');
    for (const c of b.body) kids.appendChild(l2Line(c, depth + 1));
    if (!b.body.length) kids.appendChild(l2el('div', 'l2drop', 'thả khối vào đây'));
    wrap.appendChild(kids);
  }
  return wrap;
}

// ---------- vẽ nền chương trình / kho / ô chỉnh ----------
function l2RenderWork() {
  const w = l2$('l2-work');
  w.innerHTML = '';
  w.classList.toggle('text', L2.mode === 'text');
  const st = L2.cur;
  if (!st.prog.length && !st.on.length) {
    w.appendChild(l2el('p', 'l2empty', 'Chạm khối ở kho bên dưới để thêm vào chương trình.'));
  }
  const rows = [];
  if (st.prog.length) rows.push({ cls: 'main', list: st.prog });
  for (const ev of st.on) rows.push({ cls: 'evt', ev });
  if (L2.mode === 'text') {
    for (const r of rows) {
      const box = l2el('div', 'l2lines ' + r.cls);
      if (r.ev) box.appendChild(l2Line(r.ev, 0));
      else for (const b of r.list) box.appendChild(l2Line(b, 0));
      w.appendChild(box);
    }
  } else {
    for (const r of rows) {
      const row = l2el('div', 'l2row ' + r.cls);
      if (r.ev) row.appendChild(l2Frame(r.ev, 0));
      else for (const b of r.list) row.appendChild(b.body ? l2Frame(b, 0) : l2Card(b));
      w.appendChild(row);
    }
  }
  l2RenderEditor();
  l2RenderSlot();
}
function l2RenderSlot() {
  const s = l2$('l2-slot');
  if (L2.slot === 'free') { s.hidden = true; return; }
  const les = lessonById(L2.slot);
  s.hidden = false;
  s.innerHTML = '';
  s.appendChild(l2el('span', '', 'Bài: ' + (les ? les.title : L2.slot)));
  const star = l2el('span', 'l2star' + (les && lessonDone(les, toDoc4(L2.cur)) ? ' on' : ''));
  star.appendChild(svgUse('i-star'));
  s.appendChild(star);
  const back = l2el('button', 'l2btn', 'Soạn tự do');
  back.addEventListener('click', () => { l2UseSlot('free'); l2Render(); });
  s.appendChild(back);
}
function l2RenderKit() {
  const k = l2$('l2-kit');
  k.innerHTML = '';
  const chips = l2el('div', 'l2chips');
  for (const g of L2_GROUPS) {
    const c = l2el('button', 'l2chip ' + g.g + (L2.kitGroup === g.g ? ' on' : ''));
    c.dataset.g = g.g;
    c.setAttribute('aria-label', g.name);
    c.appendChild(svgUse(g.icon));
    chips.appendChild(c);
  }
  k.appendChild(chips);
  const list = l2el('div', 'l2kitlist');
  const ports = l2Ports();
  L2_KIT.filter(x => x.g === L2.kitGroup).forEach((x, i) => {
    const c = l2el('button', 'l2kb ' + x.g);
    c.dataset.op = x.op;
    if (x.dir) c.dataset.dir = x.dir;
    c.appendChild(svgUse(L2_ICON[x.op], 'l2ic' + (x.dir === -1 ? ' flip' : '')));
    c.appendChild(l2el('span', '', x.label));
    const pp = newBlock4(x.op, 0, { ports });
    if (pp.port) c.appendChild(l2Badge(pp.port, 'corner'));
    list.appendChild(c);
    void i;
  });
  k.appendChild(list);
}
function l2Stepper(label, key, listName, b, unit) {
  const row = l2el('div', 'l2ctl');
  row.appendChild(l2el('span', 'l2lab', label));
  const m = l2el('button', 'stp', '−'); m.dataset.key = key; m.dataset.d = '-1'; m.dataset.list = listName;
  const p = l2el('button', 'stp', '+'); p.dataset.key = key; p.dataset.d = '1'; p.dataset.list = listName;
  const v = b[key];
  row.appendChild(m);
  row.appendChild(l2el('b', 'l2num', (key === 'n' && v === 0 ? '∞' : (key === 'secs' && b.op === 'motor_on' && v === 0 ? 'mãi' : l2fmt(v))) + (unit ? ' ' + unit : '')));
  row.appendChild(p);
  return row;
}
function l2RenderEditor() {
  const ed = l2$('l2-editor');
  const f = L2.sel === null ? null : find4(L2.cur, L2.sel);
  if (!f) { ed.hidden = true; L2.sel = null; return; }
  const b = f.block;
  ed.hidden = false;
  ed.innerHTML = '';
  const head = l2el('div', 'l2edhead ' + L2_GROUP[b.op]);
  head.appendChild(l2el('b', '', l2SayText(b)));
  const del = l2el('button', 'l2btn danger', 'Xóa khối');
  del.dataset.act = 'del';
  head.appendChild(del);
  const close = l2el('button', 'l2btn', 'Xong');
  close.dataset.act = 'close';
  head.appendChild(close);
  ed.appendChild(head);
  const body = l2el('div', 'l2edbody');
  if (b.port !== undefined && b.op !== 'drive') {
    const row = l2el('div', 'l2ctl');
    row.appendChild(l2el('span', 'l2lab', 'Cổng'));
    const ports = l2Ports();
    for (const p of L2_PORTS) {
      const c = l2el('button', 'l2pchip' + (b.port === p ? ' on' : ''));
      c.dataset.port = p;
      c.appendChild(l2Badge(p));
      if (ports[p] && ports[p] !== 'none') c.appendChild(l2el('small', '', L2_DEV_NAME[ports[p]]));
      row.appendChild(c);
    }
    body.appendChild(row);
  }
  if (b.op === 'motor_on') {
    const row = l2el('div', 'l2ctl');
    row.appendChild(l2el('span', 'l2lab', 'Chiều'));
    for (const d of [1, -1]) {
      const c = l2el('button', 'l2tog' + (b.dir === d ? ' on' : ''));
      c.dataset.setkey = 'dir'; c.dataset.val = String(d);
      c.appendChild(svgUse(d === 1 ? 'i-cw' : 'i-ccw'));
      c.appendChild(l2el('span', '', d === 1 ? 'Kim đồng hồ' : 'Ngược lại'));
      row.appendChild(c);
    }
    body.appendChild(row);
    body.appendChild(l2Stepper('Tốc độ', 'speed', 'speed', b, '%'));
    body.appendChild(l2Stepper('Thời gian', 'secs', 'secs0', b, 'giây'));
  } else if (b.op === 'drive') {
    const row = l2el('div', 'l2ctl');
    row.appendChild(l2el('span', 'l2lab', 'Hướng'));
    for (const d of ['fwd', 'back', 'left', 'right']) {
      const c = l2el('button', 'l2tog' + (b.dir === d ? ' on' : ''));
      c.dataset.setkey = 'dir'; c.dataset.val = d;
      c.appendChild(svgUse({ fwd: 'i-fwd', back: 'i-back', left: 'i-left', right: 'i-right' }[d]));
      c.appendChild(l2el('span', '', { fwd: 'Tới', back: 'Lùi', left: 'Trái', right: 'Phải' }[d]));
      row.appendChild(c);
    }
    body.appendChild(row);
    body.appendChild(l2Stepper('Tốc độ', 'speed', 'speed', b, '%'));
    body.appendChild(l2Stepper('Thời gian', 'secs', 'secs', b, 'giây'));
    body.appendChild(l2el('p', 'l2note', 'Cần motor ở cổng ▲ (bánh trái) và ★ (bánh phải).'));
  } else if (b.op === 'servo') {
    body.appendChild(l2Stepper('Góc', 'angle', 'angle', b, '°'));
  } else if (b.op === 'wait') {
    body.appendChild(l2Stepper('Thời gian', 'secs', 'secs', b, 'giây'));
  } else if (b.op === 'repeat') {
    body.appendChild(l2Stepper('Số lần', 'n', 'n', b, 'lần'));
  } else if (b.op === 'light' || b.op === 'matrix') {
    const row = l2el('div', 'l2ctl');
    row.appendChild(l2el('span', 'l2lab', 'Màu'));
    const n = b.op === 'light' ? 6 : 5;
    for (let i = 0; i < n; i++) {
      const c = l2el('button', 'l2cdot' + (b.color === i ? ' on' : ''));
      c.style.background = l2color(i);
      c.dataset.setkey = 'color'; c.dataset.val = String(i);
      c.setAttribute('aria-label', l2colorName(i));
      row.appendChild(c);
    }
    row.appendChild(l2el('small', 'l2cname', l2colorName(b.color)));
    body.appendChild(row);
    if (b.op === 'matrix') {
      const open = l2el('button', 'l2btn primary', 'Vẽ hình trên ma trận');
      open.dataset.act = 'matrix';
      body.appendChild(open);
    }
  } else if (b.op === 'sound') {
    const row = l2el('div', 'l2ctl wrap');
    row.appendChild(l2el('span', 'l2lab', 'Nốt'));
    for (let i = 0; i < 15; i++) {
      const c = l2el('button', 'l2ntn' + (b.note === i ? ' on' : ''), l2noteName(i));
      c.dataset.setkey = 'note'; c.dataset.val = String(i);
      row.appendChild(c);
    }
    body.appendChild(row);
    const r2 = l2el('div', 'l2ctl');
    r2.appendChild(l2el('span', 'l2lab', 'Dài'));
    for (const s of [0.25, 0.5, 1, 2]) {
      const c = l2el('button', 'l2ntn' + (b.secs === s ? ' on' : ''), l2fmt(s) + ' giây');
      c.dataset.setkey = 'secs'; c.dataset.val = String(s);
      r2.appendChild(c);
    }
    body.appendChild(r2);
  } else if (b.op === 'when_btn' || b.op === 'wait_btn') {
    body.appendChild(l2el('p', 'l2note', 'Nút Chọn nằm trên hub (hình trên cùng).'));
  }
  ed.appendChild(body);
}

// ---------- hub (hình + 4 cổng) ----------
const L2_NS = 'http://www.w3.org/2000/svg';
function l2SvgEl(tag, attrs, parent) {
  const e = document.createElementNS(L2_NS, tag);
  for (const k of Object.keys(attrs || {})) e.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(e);
  return e;
}
function l2HubSvg(big) {
  const s = l2SvgEl('svg', { viewBox: '0 0 300 170', class: 'l2hubsvg' + (big ? ' big' : '') });
  l2SvgEl('rect', { x: 4, y: 4, width: 292, height: 162, rx: 26, fill: '#EFEBDD', stroke: '#C9C2A8', 'stroke-width': 3 }, s);
  l2SvgEl('rect', { x: 4, y: 112, width: 292, height: 54, rx: 24, fill: '#F5C400' }, s);
  l2SvgEl('rect', { x: 78, y: 14, width: 144, height: 98, rx: 14, fill: '#2B2F36' }, s);
  for (let i = 0; i < 25; i++) l2SvgEl('circle', { cx: 100 + (i % 5) * 25, cy: 34 + Math.floor(i / 5) * 19, r: 7, fill: '#3C414B', class: 'l2led', 'data-i': i }, s);
  l2SvgEl('circle', { cx: 40, cy: 62, r: 22, fill: '#1F9A47', stroke: '#14702F', 'stroke-width': 3 }, s);
  l2SvgEl('path', { d: 'M33 50v24l20-12z', fill: '#fff' }, s);
  l2SvgEl('circle', { cx: 260, cy: 62, r: 22, fill: '#D8D4C4', stroke: '#9C967C', 'stroke-width': 3, class: 'l2hselv' }, s);
  l2SvgEl('circle', { cx: 260, cy: 62, r: 8, fill: '#9C967C' }, s);
  l2SvgEl('circle', { cx: 40, cy: 62, r: 34, fill: 'transparent', class: 'l2hrun' }, s);       // vùng chạm >= 48 px
  l2SvgEl('circle', { cx: 260, cy: 62, r: 34, fill: 'transparent', class: 'l2hsel' }, s);
  L2_PORTS.forEach((p, i) => {
    const g = l2SvgEl('g', { transform: 'translate(' + (20 + i * 70) + ' 124)' }, s);
    l2SvgEl('rect', { width: 56, height: 34, rx: 8, fill: '#fff', stroke: L2_PCOL[p], 'stroke-width': 5 }, g);
    l2SvgEl('rect', { x: 12, y: 8, width: 32, height: 18, rx: 3, fill: '#4A4F58' }, g);
  });
  return s;
}
function l2PortChip(p, opts) {
  const o = opts || {};
  const dev = l2Ports()[p];
  const c = l2el('div', 'l2port' + (dev === 'none' ? ' empty' : ''));
  c.dataset.port = p;
  c.appendChild(l2Badge(p));
  const ic = l2el('span', 'l2pdev');
  ic.dataset.port = p;
  ic.dataset.dev = dev;
  ic.appendChild(svgUse(L2_DEV_ICON[dev], 'l2pdevic'));
  c.appendChild(ic);
  c.appendChild(l2el('b', '', L2_DEV_NAME[dev]));
  if (dev === 'button' && !l2IsRealHub()) {
    const t = l2el('button', 'l2btn touchbtn', 'Chạm');
    t.dataset.touch = p;
    c.appendChild(t);
  }
  void o;
  return c;
}
function l2RenderHub() {
  const h = l2$('l2-hub');
  h.innerHTML = '';
  const left = l2el('div', 'l2hubbox');
  left.appendChild(l2el('small', 'l2hubcap', (l2IsRealHub() ? (S.link.hello.name || 'Hub') + ' · đang nối' : 'Hub mô phỏng')));
  left.appendChild(l2HubSvg(false));
  h.appendChild(left);
  const ports = l2el('div', 'l2ports');
  for (const p of L2_PORTS) ports.appendChild(l2PortChip(p));
  h.appendChild(ports);
  const pin = l2el('div', 'l2pin');
  const pct = l2BattPct();
  pin.appendChild(l2el('small', '', 'Pin'));
  pin.appendChild(l2el('b', '', pct === null ? '—' : pct + ' %'));
  h.appendChild(pin);
  l2PaintHub();
}
function l2StatusBar() {
  const real = l2IsRealHub();
  l2$('l2-hubname').textContent = real ? (S.link.hello.name || 'Hub') : 'Hub mô phỏng';
  l2$('l2-dot').className = real ? 'on' : (S.link.conn === 'connecting' ? 'mid' : '');
  const pct = l2BattPct();
  l2$('l2-batt').textContent = pct === null ? '' : pct + ' %';
  l2$('l2-lock').firstChild.firstChild.setAttribute('href', L2.teacher ? '#i-unlock' : '#i-lock');
}

// ---------- mô phỏng: vẽ lại hub, cổng, phát nốt ----------
function l2PaintHub() {
  const st = L2.sim ? L2.sim.state : null;
  const img = st && st.matrix ? st.matrix : (L2.matrix && L2.view === 'matrix' ? { img: L2.matrix.img, color: L2.matrix.color } : null);
  document.querySelectorAll('.l2hubsvg').forEach(svg => {
    svg.querySelectorAll('.l2led').forEach(c => {
      const i = Number(c.getAttribute('data-i'));
      c.setAttribute('fill', img && img.img[i] === '1' ? l2color(img.color) : '#3C414B');
    });
  });
  const ports = l2Ports();
  document.querySelectorAll('.l2pdev').forEach(el => {
    const p = el.dataset.port, ic = el.firstChild;
    const dev = ports[p];
    let tf = '', bg = '';
    if (dev === 'motor' && st && st.motors[p]) tf = 'rotate(' + Math.round(L2.mAng[p]) + 'deg)';
    else if (dev === 'motor') tf = 'rotate(' + Math.round(L2.mAng[p]) + 'deg)';
    if (dev === 'servo') tf = 'rotate(' + (st ? (st.servos[p] - 90) : 0) + 'deg)';
    if (dev === 'light') bg = st && st.lights[p] !== null && st.lights[p] !== undefined ? l2color(st.lights[p]) : '';
    if (dev === 'button') bg = L2.flash[p] && Date.now() - L2.flash[p] < 400 ? '#FFD84D' : '';
    ic.style.transform = tf;
    el.style.background = bg;
  });
  const sel = document.querySelectorAll('.l2hselv');
  sel.forEach(e => e.setAttribute('fill', L2.flash.sel && Date.now() - L2.flash.sel < 400 ? '#FFD84D' : '#D8D4C4'));
}
function l2Frame1(ts) {
  const dt = L2.last ? Math.min(100, ts - L2.last) : 16;
  L2.last = ts;
  if (L2.sim) {
    const was = L2.sim.state.running;
    L2.sim.tick(dt);
    for (const p of L2_PORTS) {
      const m = L2.sim.state.motors[p];
      if (m) L2.mAng[p] += m.dir * (m.speed * 3.6) * dt / 1000;     // 100 % = 360 độ / giây
    }
    if (was && !L2.sim.state.running) { L2.real = false; L2.actId = null; l2MarkAct(); l2RenderRun(); }
  }
  if (document.body.dataset.screen === 'l2') {
    l2PaintHub();
    L2.raf = requestAnimationFrame(l2Frame1);
  } else L2.raf = 0;
}
function l2StartLoop() {
  if (!L2.raf) { L2.last = 0; L2.raf = requestAnimationFrame(l2Frame1); }
}
function l2PlayNote(note, secs) {
  const f = 261.63 * Math.pow(2, L2_SEMI[note] / 12);
  tone(f, 0, Math.max(0.2, secs), 'square', 0.12);
}
function l2SimMsg(m) {
  if (m.t === 'step') { L2.actId = m.id; l2MarkAct(); }
  else if (m.t === 'note') l2PlayNote(m.note, m.secs);
  else if (m.t === 'event' && m.ev === 'touch') L2.flash[m.port] = Date.now();
  else if (m.t === 'event' && m.ev === 'btn') L2.flash.sel = Date.now();
  else if (m.t === 'done' && !m.armed) { L2.actId = null; l2MarkAct(); l2RenderRun(); }
  else if (m.t === 'stopped') { L2.actId = null; l2MarkAct(); l2RenderRun(); }
}
function l2MarkAct() {
  document.querySelectorAll('#l2-work .act').forEach(e => e.classList.remove('act'));
  if (L2.actId !== null) document.querySelectorAll('#l2-work [data-uid="' + L2.actId + '"]').forEach(e => e.classList.add('act'));
}
function l2RenderRun() {
  const running = L2.real ? true : !!(L2.sim && L2.sim.state.running);
  l2$('l2-run').classList.toggle('busy', running);
  l2$('l2-stop').classList.toggle('busy', running);
}

// ---------- chạy / dừng ----------
function l2Run(doc, markBad) {
  const v = validate4(doc);
  if (!v.ok) {
    if (v.err === 'empty') toast('Hãy thêm khối vào chương trình');
    else toast(l2err(v.err));
    return false;
  }
  const bad = mismatches4(doc, l2Ports());
  if (markBad) { L2.bad = bad; l2RenderWork(); }
  if (bad.length) { warn('Kiểm tra lại cổng: khối màu đỏ không đúng khối cắm'); return false; }
  if (L2.sim) L2.sim.stop(true);
  if (l2IsRealHub()) {
    if (!send(msgRun(doc))) { toast('Mất kết nối hub'); return false; }
    L2.real = true;
    L2.sim = null;
  } else {
    L2.real = false;
    L2.sim = createSim(doc, l2SimMsg);
    L2.sim.start();
  }
  l2RenderRun();
  l2StartLoop();
  return true;
}
function l2RunMain() { L2.bad = []; l2Run(toDoc4(L2.cur), true); }
function l2Stop() {
  if (L2.real) send(msgStop());
  L2.real = false;
  if (L2.sim) L2.sim.stop();
  L2.actId = null;
  l2MarkAct();
  l2RenderRun();
}
// chạy thử 1 chương trình nhỏ (màn Thiết bị): list khối; id tự đánh số
function l2RunTest(blocks) {
  const prog = blocks.map((b, i) => Object.assign({ id: i }, b));
  l2Run({ v: 4, prog, on: [] }, false);
}
function l2Touch(port) {
  L2.flash[port] = Date.now();
  if (L2.sim && !l2IsRealHub()) L2.sim.touch(port);
}
function l2PressSel() {
  L2.flash.sel = Date.now();
  if (L2.sim && !l2IsRealHub()) L2.sim.press('sel');
}

// ---------- link thật ----------
function l2LinkMsg(msg) {
  if (!L2.inited) return;
  if (msg.t === 'step') { L2.actId = msg.id; l2MarkAct(); }
  else if (msg.t === 'event') { if (msg.ev === 'touch') L2.flash[msg.port] = Date.now(); else if (msg.ev === 'btn') L2.flash.sel = Date.now(); }
  else if (msg.t === 'done') { if (!msg.armed) { L2.real = false; L2.actId = null; l2MarkAct(); } }
  else if (msg.t === 'stopped' || msg.t === 'close') { L2.real = false; L2.actId = null; l2MarkAct(); }
  else if (msg.t === 'err') {
    L2.real = false; L2.actId = null; l2MarkAct();
    if (msg.code === 'port_mismatch') warn('Kiểm tra lại cổng');
  }
  if (document.body.dataset.screen === 'l2') { l2RenderRun(); l2StatusBar(); if (msg.t === 'hello' || msg.t === 'ports' || msg.t === 'close') l2Render(); }
}

// ---------- màn Thiết bị ----------
function l2RenderDevice() {
  const v = l2$('l2-view-device');
  v.innerHTML = '';
  const hub = l2el('div', 'l2devhub');
  hub.appendChild(l2HubSvg(true));
  const hc = l2el('div', 'l2devcard hubcard');
  hc.appendChild(l2el('h3', '', l2IsRealHub() ? (S.link.hello.name || 'Hub') : 'Hub mô phỏng'));
  const pct = l2BattPct();
  const bar = l2el('div', 'l2bar'); const fill = l2el('i'); fill.style.width = (pct === null ? 0 : pct) + '%'; bar.appendChild(fill);
  hc.appendChild(l2el('p', '', 'Pin: ' + (pct === null ? 'chưa biết (chưa nối hub)' : pct + ' %')));
  hc.appendChild(bar);
  const r = l2el('div', 'l2testrow');
  const bm = l2el('button', 'l2btn primary', 'Thử ma trận'); bm.dataset.test = 'matrix'; r.appendChild(bm);
  const bs = l2el('button', 'l2btn primary', 'Thử loa'); bs.dataset.test = 'sound'; r.appendChild(bs);
  hc.appendChild(r);
  hub.appendChild(hc);
  v.appendChild(hub);
  const cards = l2el('div', 'l2devcards');
  for (const p of L2_PORTS) {
    const dev = l2Ports()[p];
    const c = l2el('div', 'l2devcard');
    c.dataset.port = p;
    const hd = l2el('div', 'l2devhd');
    hd.appendChild(l2Badge(p));
    hd.appendChild(l2el('h3', '', 'Cổng ' + L2_SYM[p]));
    hd.appendChild(l2el('span', 'sp'));
    hd.appendChild(l2el('p', 'l2devname', L2_DEV_NAME[dev]));
    const pd = l2el('span', 'l2pdev big'); pd.dataset.port = p; pd.dataset.dev = dev;
    pd.appendChild(svgUse(L2_DEV_ICON[dev], 'l2pdevic'));
    hd.appendChild(pd);
    c.appendChild(hd);
    if (!l2IsRealHub()) {
      const sel = l2el('div', 'l2devsel');
      for (const d of L2_DEVS) {
        const b = l2el('button', 'l2chipdev' + (dev === d ? ' on' : ''), d === 'none' ? '∅' : L2_DEV_NAME[d]);
        b.dataset.setdev = d; b.dataset.port = p;
        sel.appendChild(b);
      }
      c.appendChild(sel);
    }
    const t = l2el('div', 'l2testrow');
    if (dev === 'motor') {
      for (const d of [-1, 1]) {
        const b = l2el('button', 'l2btn', d === -1 ? '↺ Thử' : 'Thử ↻'); b.dataset.test = 'motor'; b.dataset.dir = String(d); t.appendChild(b);
      }
    } else if (dev === 'servo') {
      for (const a of [0, 90, 180]) { const b = l2el('button', 'l2btn', a + '°'); b.dataset.test = 'servo'; b.dataset.angle = String(a); t.appendChild(b); }
    } else if (dev === 'light') {
      for (let i = 0; i < 6; i++) { const b = l2el('button', 'l2cdot'); b.style.background = l2color(i); b.dataset.test = 'light'; b.dataset.color = String(i); b.setAttribute('aria-label', l2colorName(i)); t.appendChild(b); }
    } else if (dev === 'button') {
      t.appendChild(l2el('span', 'l2sense', 'Chạm khối → sáng'));
      if (!l2IsRealHub()) { const b = l2el('button', 'l2btn', 'Chạm'); b.dataset.touch = p; t.appendChild(b); }
    } else t.appendChild(l2el('span', 'l2sense', 'Cắm khối vào cổng này'));
    c.appendChild(t);
    cards.appendChild(c);
  }
  v.appendChild(cards);
  l2PaintHub();
}
function l2DeviceTest(btn) {
  const p = btn.closest('.l2devcard') ? btn.closest('.l2devcard').dataset.port : null;
  const t = btn.dataset.test;
  if (t === 'motor') l2RunTest([{ op: 'motor_on', port: p, dir: Number(btn.dataset.dir), speed: 50, secs: 1 }]);
  else if (t === 'servo') l2RunTest([{ op: 'servo', port: p, angle: Number(btn.dataset.angle) }]);
  else if (t === 'light') l2RunTest([{ op: 'light', port: p, color: Number(btn.dataset.color) }]);
  else if (t === 'matrix') l2RunTest([{ op: 'matrix', img: L2_PRESETS[0].img, color: 3 }, { op: 'wait', secs: 1.5 }, { op: 'matrix_off' }]);
  else if (t === 'sound') l2RunTest([{ op: 'sound', note: 7, secs: 0.5 }]);
}

// ---------- màn Ma trận ----------
function l2OpenMatrix(blockId) {
  const f = blockId === undefined || blockId === null ? null : find4(L2.cur, blockId);
  const src = f && f.block.op === 'matrix' ? f.block : null;
  L2.matrix = { target: src ? src.id : null, img: src ? src.img : L2_PRESETS[0].img, color: src ? src.color : 3 };
  l2SetView('matrix');
}
function l2RenderMatrix() {
  const v = l2$('l2-view-matrix');
  v.innerHTML = '';
  const m = L2.matrix || { img: '0'.repeat(25), color: 3, target: null };
  const left = l2el('div', 'l2mgrid');
  for (let i = 0; i < 25; i++) {
    const c = l2el('button', 'l2mcell' + (m.img[i] === '1' ? ' on' : ''));
    c.dataset.i = i;
    if (m.img[i] === '1') c.style.background = l2color(m.color);
    left.appendChild(c);
  }
  v.appendChild(left);
  const right = l2el('div', 'l2mside');
  right.appendChild(l2el('h3', '', 'Hình có sẵn'));
  const pre = l2el('div', 'l2presets');
  L2_PRESETS.forEach((p, i) => {
    const b = l2el('button', 'l2preset');
    b.dataset.preset = i;
    b.appendChild(l2Matrix5(p.img, m.color, 'mini'));
    b.appendChild(l2el('span', '', p.name));
    pre.appendChild(b);
  });
  right.appendChild(pre);
  right.appendChild(l2el('h3', '', 'Màu'));
  const cr = l2el('div', 'l2ctl');
  for (let i = 0; i < 5; i++) {
    const c = l2el('button', 'l2cdot' + (m.color === i ? ' on' : ''));
    c.style.background = l2color(i); c.dataset.mcolor = i; c.setAttribute('aria-label', l2colorName(i));
    cr.appendChild(c);
  }
  right.appendChild(cr);
  const act = l2el('div', 'l2testrow');
  const clr = l2el('button', 'l2btn', 'Xóa hết'); clr.dataset.mact = 'clear'; act.appendChild(clr);
  const done = l2el('button', 'l2btn primary big', 'Xong'); done.dataset.mact = 'done'; act.appendChild(done);
  right.appendChild(act);
  const hubp = l2el('div', 'l2mhub');
  hubp.appendChild(l2HubSvg(true));
  right.appendChild(hubp);
  v.appendChild(right);
  l2PaintHub();
}
function l2MatrixDone() {
  const m = L2.matrix;
  if (!m) { l2SetView('edit'); return; }
  if (m.target !== null) {
    let r = setParam4(L2.cur, m.target, 'img', m.img);
    if (r.ok) r = setParam4(r.state, m.target, 'color', m.color);
    if (r.ok) { L2.cur = r.state; l2StoreSlot(); } else toast(l2err(r.err));
  } else {
    const r = add4(L2.cur, 'matrix', { ports: l2Ports() });
    if (r.ok) {
      let s = setParam4(r.state, r.id, 'img', m.img);
      if (s.ok) s = setParam4(s.state, r.id, 'color', m.color);
      L2.cur = s.ok ? s.state : r.state; l2StoreSlot(); L2.sel = r.id;
    } else toast(l2err(r.err));
  }
  L2.matrix = null;
  l2SetView('edit');
}

// ---------- màn Bài học ----------
function l2SlotDone(les) {
  const s = L2.slots[les.id];
  return !!s && lessonDone(les, toDoc4(s));
}
function l2RenderLessons() {
  const v = l2$('l2-view-lessons');
  v.innerHTML = '';
  const list = lessonList();
  v.appendChild(l2el('h2', 'l2h', 'Bài học cấp 2'));
  const grid = l2el('div', 'l2lgrid');
  list.forEach((les, i) => {
    const c = l2el('button', 'l2lcard');
    c.dataset.lesson = les.id;
    c.appendChild(l2el('span', 'l2lno', String(i + 1)));
    c.appendChild(l2el('b', '', les.title));
    c.appendChild(l2el('small', '', les.minutes + ' phút'));
    const star = l2el('span', 'l2star' + (l2SlotDone(les) ? ' on' : ''));
    star.appendChild(svgUse('i-star'));
    c.appendChild(star);
    grid.appendChild(c);
  });
  v.appendChild(grid);
}
function l2List(items, cls) {
  const ol = l2el('ol', cls || 'l2steps');
  for (const t of items) ol.appendChild(l2el('li', '', t));
  return ol;
}
function l2CheckPlug(les) {
  const have = l2Ports();
  const lines = [];
  for (const p of L2_PORTS) {
    const need = les.ports[p];
    if (need && have[p] !== need) lines.push({ p, need, have: have[p] });
  }
  L2.plug = { ok: lines.length === 0, lines };
}
function l2RenderLesson() {
  const v = l2$('l2-view-lesson');
  v.innerHTML = '';
  const les = lessonById(L2.lessonId);
  if (!les) { l2SetView('lessons'); return; }
  const top = l2el('div', 'l2lhead');
  const back = l2el('button', 'l2btn', '‹ Các bài'); back.dataset.lact = 'back'; top.appendChild(back);
  top.appendChild(l2el('h2', 'l2h', les.title));
  top.appendChild(l2el('span', 'l2min', les.minutes + ' phút'));
  const star = l2el('span', 'l2star big' + (l2SlotDone(les) ? ' on' : '')); star.appendChild(svgUse('i-star')); top.appendChild(star);
  v.appendChild(top);
  const body = l2el('div', 'l2lbody');
  const colA = l2el('div', 'l2lcol');
  const goal = l2el('div', 'l2sec'); goal.appendChild(l2el('h3', '', 'Mục tiêu')); goal.appendChild(l2el('p', '', les.goal));
  const chips = l2el('div', 'l2cchips'); for (const c of les.concepts) chips.appendChild(l2el('span', 'l2cc', c));
  goal.appendChild(chips); colA.appendChild(goal);
  const parts = l2el('div', 'l2sec'); parts.appendChild(l2el('h3', '', 'Cần lấy'));
  const ul = l2el('ul', 'l2parts');
  for (const p of les.parts) ul.appendChild(l2el('li', '', p.qty + ' × ' + p.name + ' (' + p.src + ')'));
  parts.appendChild(ul); colA.appendChild(parts);
  const img = l2el('div', 'l2imgph', 'Ảnh lắp – TODO');
  colA.appendChild(img);
  body.appendChild(colA);
  const colB = l2el('div', 'l2lcol');
  const s1 = l2el('div', 'l2sec'); s1.appendChild(l2el('h3', '', '1 · Lắp')); s1.appendChild(l2List(les.build)); colB.appendChild(s1);
  const s2 = l2el('div', 'l2sec'); s2.appendChild(l2el('h3', '', '2 · Cắm cổng')); s2.appendChild(l2List(les.connect));
  const pr = l2el('div', 'l2ports mini');
  for (const p of L2_PORTS) pr.appendChild(l2PortChip(p));
  s2.appendChild(pr);
  const ok = l2el('button', 'l2btn primary', 'Tôi đã cắm xong'); ok.dataset.lact = 'plug'; s2.appendChild(ok);
  const res = l2el('div', 'l2plug' + (L2.plug ? (L2.plug.ok ? ' ok' : ' bad') : ''));
  if (L2.plug) {
    if (L2.plug.ok) res.textContent = 'Đúng rồi! Các cổng đã cắm đúng.';
    else for (const ln of L2.plug.lines) {
      const d = l2el('div', 'l2plugline');
      d.appendChild(l2Badge(ln.p));
      d.appendChild(l2el('span', '', ' cần khối ' + L2_DEV_NAME[ln.need].toLowerCase() + ', đang ' + (ln.have === 'none' ? 'chưa cắm' : 'cắm ' + L2_DEV_NAME[ln.have].toLowerCase())));
      res.appendChild(d);
    }
  }
  s2.appendChild(res); colB.appendChild(s2);
  const s3 = l2el('div', 'l2sec'); s3.appendChild(l2el('h3', '', '3 · Lập trình')); s3.appendChild(l2List(les.program_steps));
  const rowp = l2el('div', 'l2testrow');
  const go = l2el('button', 'l2btn primary', 'Lập trình bài này'); go.dataset.lact = 'code'; rowp.appendChild(go);
  if (L2.teacher) { const t = l2el('button', 'l2btn', 'Mở chương trình mẫu'); t.dataset.lact = 'sample'; rowp.appendChild(t); }
  s3.appendChild(rowp); colB.appendChild(s3);
  body.appendChild(colB);
  const colC = l2el('div', 'l2lcol');
  const s4 = l2el('div', 'l2sec'); s4.appendChild(l2el('h3', '', '4 · Kiểm tra')); s4.appendChild(l2List(les.check)); colC.appendChild(s4);
  const s5 = l2el('div', 'l2sec'); s5.appendChild(l2el('h3', '', '5 · Thử thách')); s5.appendChild(l2el('p', '', les.challenge)); colC.appendChild(s5);
  const s6 = l2el('div', 'l2sec safety'); s6.appendChild(l2el('h3', '', 'An toàn'));
  s6.appendChild(l2List(lessonMeta().safety_common || [], 'l2steps small'));
  if (L2.teacher && les.teacher) { s6.appendChild(l2el('h3', '', 'Dành cho cô')); s6.appendChild(l2el('p', '', les.teacher)); }
  colC.appendChild(s6);
  body.appendChild(colC);
  v.appendChild(body);
}
function l2OpenLesson(id) { L2.lessonId = id; L2.plug = null; l2SetView('lesson'); }
function l2UseSlot(id) {
  L2.slot = id;
  if (!L2.slots[id]) L2.slots[id] = emptyState4();
  L2.cur = L2.slots[id];
  L2.sel = null; L2.bad = [];
}
function l2StoreSlot() { L2.slots[L2.slot] = L2.cur; }

// ---------- khung màn hình ----------
function l2SetView(view) {
  L2.view = view === 'text' ? 'edit' : view;
  if (view === 'text') L2.mode = 'text';
  if (view === 'edit' && L2.mode === 'text') view = 'text';
  l2Render();
}
function l2Render() {
  const v = L2.view;
  for (const id of ['edit', 'device', 'lessons', 'lesson', 'matrix']) l2$('l2-view-' + id).hidden = id !== v;
  document.body.dataset.l2 = v === 'edit' ? (L2.mode === 'text' ? 'text' : 'edit') : v;
  const tab = v === 'edit' || v === 'matrix' ? 'edit' : (v === 'lesson' ? 'lessons' : v);
  document.querySelectorAll('#l2-tabs button').forEach(b => b.classList.toggle('on', b.dataset.view === tab));
  document.querySelectorAll('#l2-mode button').forEach(b => b.classList.toggle('on', b.dataset.mode === L2.mode));
  l2$('l2-mode').style.visibility = v === 'edit' ? 'visible' : 'hidden';
  l2StatusBar();
  if (v === 'edit') { l2RenderHub(); l2RenderWork(); l2RenderKit(); l2RenderRun(); }
  else if (v === 'device') l2RenderDevice();
  else if (v === 'lessons') l2RenderLessons();
  else if (v === 'lesson') l2RenderLesson();
  else if (v === 'matrix') l2RenderMatrix();
}
function l2Open(view) {
  if (S.screen !== 'l2') showScreen('l2');
  l2StartLoop();
  l2SetView(view || 'edit');
}
function l2StartByLevel() {
  const cap = load('cap', '');
  if (cap === '2') l2Open('edit');
  else if (cap === '1') showScreen('home');
  else showScreen('levels');
}
function l2DemoPorts(map) { L2.ports = Object.assign({ A: 'none', B: 'none', C: 'none', D: 'none' }, map); }
function l2LoadSample(les) {
  const st = fromDoc4(les.program);
  if (!st) return false;
  L2.slots[les.id] = st;
  return st;
}
function l2OpenFromHash(head, demo, parts) {
  if (parts && parts.indexOf('run') >= 0) setTimeout(l2RunMain, 200);   // #l2,demo,run: chạy thử mô phỏng ngay (xem thử / chụp ảnh)
  store('cap', 2);
  const m = head.match(/^l2(?:-(text|device|lessons|matrix|lesson-(.+)))?$/);
  const kind = m ? (m[2] ? 'lesson' : (m[1] || 'edit')) : 'edit';
  if (demo) {
    const les4 = lessonById('l2-04-railway-gate');
    if (les4) {
      l2DemoPorts({ A: 'motor', B: 'servo', C: 'button', D: 'light' });
      const st = fromDoc4(les4.program);
      if (st) { L2.slots['l2-04-railway-gate'] = st; l2UseSlot('l2-04-railway-gate'); }
    }
  }
  if (kind === 'lesson') {
    const id = m[2];
    if (lessonById(id)) {
      if (demo) {
        const les = lessonById(id);
        l2DemoPorts(Object.assign({ A: 'none', B: 'light', C: 'button', D: 'none' }, les.ports));
        if (id === 'l2-04-railway-gate') { L2.ports.B = 'light'; }
        l2CheckPlug(les);
      }
      L2.lessonId = id;
      l2Open('lesson');
      return;
    }
  }
  if (kind === 'matrix') { l2Open('edit'); l2OpenMatrix(null); return; }
  if (demo && (kind === 'edit' || kind === 'text')) { l2StoreSlot(); }
  l2Open(kind === 'lesson' ? 'lessons' : kind);
}

// ---------- gắn sự kiện ----------
function l2DoStep(btn, b) {
  const pr = L2_PRIMARY[b.op];
  const list = btn.dataset.list ? L2_NUM_LISTS[btn.dataset.list] : (pr ? L2_NUM_LISTS[pr[1]] : null);
  const key = btn.dataset.key;
  if (!list || !key) return;
  const d = Number(btn.dataset.d);
  let i = list.indexOf(b[key]);
  if (i < 0) i = 0;
  const ni = Math.max(0, Math.min(list.length - 1, i + d));
  const r = setParam4(L2.cur, b.id, key, list[ni]);
  if (r.ok) { L2.cur = r.state; l2StoreSlot(); } else toast(l2err(r.err));
}
function l2AfterEdit() { L2.bad = []; l2RenderWork(); }
function l2Apply(r, okFn) {
  if (!r.ok) { toast(l2err(r.err)); return false; }
  L2.cur = r.state;
  l2StoreSlot();
  if (okFn) okFn(r);
  return true;
}
function l2BindWork() {
  const w = l2$('l2-work');
  w.addEventListener('click', ev => {
    if (L2.dragFired) { L2.dragFired = false; return; }
    const el = ev.target.closest('[data-uid]');
    if (!el) { L2.sel = null; L2.into = null; l2RenderWork(); return; }
    const id = Number(el.dataset.uid);
    const f = find4(L2.cur, id);
    if (!f) return;
    const stp = ev.target.closest('.stp');
    if (stp) { l2DoStep(stp, f.block); L2.sel = id; l2AfterEdit(); return; }
    L2.sel = L2.sel === id ? null : id;
    if (f.block.body && L2.sel === id) L2.into = id;
    else L2.into = f.parent && f.parent.body ? f.parent.id : null;
    l2RenderWork();
    l2MarkAct();
  });
  // kéo đổi chỗ / kéo ra ngoài để xóa
  w.addEventListener('pointerdown', ev => {
    if (L2.sim && L2.sim.state.running) return;
    const el = ev.target.closest('[data-uid]');
    if (!el || ev.target.closest('.stp')) return;
    L2.drag = { id: Number(el.dataset.uid), x: ev.clientX, y: ev.clientY, el, on: false, ghost: null };
  });
  window.addEventListener('pointermove', ev => {
    const d = L2.drag;
    if (!d) return;
    if (!d.on) {
      if (Math.hypot(ev.clientX - d.x, ev.clientY - d.y) < 14) return;
      d.on = true;
      d.ghost = d.el.cloneNode(true);
      d.ghost.classList.add('l2ghost');
      d.ghost.style.width = d.el.getBoundingClientRect().width + 'px';
      document.body.appendChild(d.ghost);
      d.el.classList.add('dragging');
    }
    d.ghost.style.left = (ev.clientX - 30) + 'px';
    d.ghost.style.top = (ev.clientY - 30) + 'px';
    const over = document.elementFromPoint(ev.clientX, ev.clientY);
    d.ghost.classList.toggle('out', !over || !over.closest('#l2-workwrap'));
  });
  const end = ev => {
    const d = L2.drag;
    L2.drag = null;
    if (!d || !d.on) return;
    L2.dragFired = true;
    setTimeout(() => { L2.dragFired = false; }, 120);
    d.ghost.remove();
    d.el.classList.remove('dragging');
    if (ev.type === 'pointercancel') return;
    const over = document.elementFromPoint(ev.clientX, ev.clientY);
    if (!over || !over.closest('#l2-workwrap')) { l2Apply(remove4(L2.cur, d.id), () => { L2.sel = null; l2AfterEdit(); }); return; }
    if (!over.closest('#l2-work')) return;
    const f = find4(L2.cur, d.id);
    if (!f || f.block.op === 'when_btn' || f.block.op === 'when_touch') return;
    const tb = over.closest('[data-uid]');
    let target = { end: true };
    if (tb) {
      const tid = Number(tb.dataset.uid), tf = find4(L2.cur, tid);
      if (tf && tf.block.op.indexOf('when_') === 0) target = { into: tid };
      else target = { before: tid };
    } else {
      const fr = over.closest('[data-frame]');
      if (fr) target = { into: Number(fr.dataset.frame) };
    }
    l2Apply(move4(L2.cur, d.id, target), l2AfterEdit);
  };
  window.addEventListener('pointerup', end);
  window.addEventListener('pointercancel', end);
}
function l2BindEditor() {
  l2$('l2-editor').addEventListener('click', ev => {
    const f = L2.sel === null ? null : find4(L2.cur, L2.sel);
    if (!f) return;
    const b = f.block, t = ev.target.closest('button');
    if (!t) return;
    if (t.classList.contains('stp')) { l2DoStep(t, b); l2AfterEdit(); return; }
    if (t.dataset.act === 'del') { l2Apply(remove4(L2.cur, b.id), () => { L2.sel = null; l2AfterEdit(); }); return; }
    if (t.dataset.act === 'close') { L2.sel = null; l2RenderWork(); return; }
    if (t.dataset.act === 'matrix') { l2OpenMatrix(b.id); return; }
    if (t.dataset.port) { l2Apply(setParam4(L2.cur, b.id, 'port', t.dataset.port), l2AfterEdit); return; }
    if (t.dataset.setkey) {
      const k = t.dataset.setkey;
      const val = (k === 'dir' && b.op === 'drive') ? t.dataset.val : Number(t.dataset.val);
      l2Apply(setParam4(L2.cur, b.id, k, val), l2AfterEdit);
      if (k === 'note') l2PlayNote(val, 0.4);
    }
  });
}
function l2BindKit() {
  l2$('l2-kit').addEventListener('click', ev => {
    const chip = ev.target.closest('.l2chip');
    if (chip) { L2.kitGroup = chip.dataset.g; l2RenderKit(); return; }
    const kb = ev.target.closest('.l2kb');
    if (!kb) return;
    const op = kb.dataset.op;
    const cur = L2.into !== null ? find4(L2.cur, L2.into) : null;
    const into = cur && cur.block.body && op.indexOf('when_') !== 0 ? cur.block.id : undefined;
    const r = add4(L2.cur, op, { ports: l2Ports(), dir: kb.dataset.dir ? Number(kb.dataset.dir) : undefined, into });
    if (!r.ok) { shakeKit(kb); toast(l2err(r.err)); return; }
    L2.cur = r.state;
    l2StoreSlot();
    L2.sel = r.id;
    if (op === 'repeat' || op.indexOf('when_') === 0) L2.into = r.id;
    L2.bad = [];
    l2RenderWork();
    const w = l2$('l2-work');
    w.scrollTop = w.scrollHeight;
  });
}
function shakeKit(el) { el.classList.add('shake'); setTimeout(() => el.classList.remove('shake'), 400); }
function l2BindHub() {
  const handler = ev => {
    const t = ev.target;
    if (t.closest('.l2hsel')) { l2PressSel(); return; }
    if (t.closest('.l2hrun')) { if (L2.real || (L2.sim && L2.sim.state.running)) l2Stop(); else l2RunMain(); return; }
    const tb = t.closest('[data-touch]');
    if (tb) { l2Touch(tb.dataset.touch); return; }
    const dv = t.closest('[data-setdev]');
    if (dv) { L2.ports[dv.dataset.port] = dv.dataset.setdev; L2.bad = []; l2Render(); return; }
    const chip = t.closest('.l2port');
    if (chip && !l2IsRealHub() && !t.closest('.touchbtn')) {
      const p = chip.dataset.port;
      const i = L2_DEVS.indexOf(L2.ports[p]);
      L2.ports[p] = L2_DEVS[(i + 1) % L2_DEVS.length];
      L2.bad = [];
      if (L2.view === 'lesson') { L2.plug = null; }
      l2Render();
    }
  };
  l2$('l2-hub').addEventListener('click', handler);
  l2$('l2-view-device').addEventListener('click', ev => {
    const tb = ev.target.closest('[data-test]');
    if (tb) { l2DeviceTest(tb); return; }
    handler(ev);
  });
  l2$('l2-view-lesson').addEventListener('click', ev => {
    const a = ev.target.closest('[data-lact]');
    const les = lessonById(L2.lessonId);
    if (a && a.dataset.lact === 'back') { l2SetView('lessons'); return; }
    if (a && a.dataset.lact === 'plug' && les) { l2CheckPlug(les); l2RenderLesson(); if (L2.plug.ok) tone(784, 0, 0.2, 'triangle', 0.2); else tone(180, 0, 0.2, 'square', 0.12); return; }
    if (a && a.dataset.lact === 'code' && les) { l2UseSlot(les.id); l2SetView('edit'); return; }
    if (a && a.dataset.lact === 'sample' && les && L2.teacher) {
      const st = l2LoadSample(les);
      if (st) { l2UseSlot(les.id); l2SetView('edit'); toast('Đã mở chương trình mẫu'); }
      return;
    }
    handler(ev);
  });
}
function l2BindOther() {
  l2$('l2-view-lessons').addEventListener('click', ev => {
    const c = ev.target.closest('[data-lesson]');
    if (c) l2OpenLesson(c.dataset.lesson);
  });
  l2$('l2-view-matrix').addEventListener('click', ev => {
    const m = L2.matrix;
    if (!m) return;
    const cell = ev.target.closest('.l2mcell');
    if (cell) {
      const i = Number(cell.dataset.i);
      m.img = m.img.slice(0, i) + (m.img[i] === '1' ? '0' : '1') + m.img.slice(i + 1);
      l2RenderMatrix(); return;
    }
    const pre = ev.target.closest('[data-preset]');
    if (pre) { m.img = L2_PRESETS[Number(pre.dataset.preset)].img; l2RenderMatrix(); return; }
    const mc = ev.target.closest('[data-mcolor]');
    if (mc) { m.color = Number(mc.dataset.mcolor); l2RenderMatrix(); return; }
    const a = ev.target.closest('[data-mact]');
    if (a && a.dataset.mact === 'clear') { m.img = '0'.repeat(25); l2RenderMatrix(); return; }
    if (a && a.dataset.mact === 'done') l2MatrixDone();
  });
  l2$('l2-tabs').addEventListener('click', ev => {
    const b = ev.target.closest('button');
    if (!b) return;
    if (b.dataset.view === 'edit') l2SetView('edit');
    else l2SetView(b.dataset.view);
  });
  l2$('l2-mode').addEventListener('click', ev => {
    const b = ev.target.closest('button');
    if (!b) return;
    L2.mode = b.dataset.mode;
    l2Render();
  });
  l2$('l2-home').addEventListener('click', () => { if (L2.slot !== 'free') l2UseSlot('free'); l2SetView('edit'); });
  l2$('l2-run').addEventListener('click', l2RunMain);
  l2$('l2-stop').addEventListener('click', l2Stop);
  const lock = l2$('l2-lock');
  const cancel = () => { clearTimeout(L2.hold); L2.hold = null; lock.classList.remove('holding'); };
  lock.addEventListener('pointerdown', () => {
    lock.classList.add('holding');
    L2.hold = setTimeout(() => { L2.hold = null; lock.classList.remove('holding'); L2.teacher = true; l2StatusBar(); openTeacher(); if (L2.view === 'lesson') l2RenderLesson(); }, 1000);
  });
  ['pointerup', 'pointercancel', 'pointerleave'].forEach(n => lock.addEventListener(n, cancel));
}
function l2BindLevels() {
  l2$('level-pick-1').addEventListener('click', () => { store('cap', 1); showScreen('home'); });
  l2$('level-pick-2').addEventListener('click', () => { store('cap', 2); l2Open('edit'); });
  l2$('level-pick-3').addEventListener('click', () => { toast('Cấp 3 sắp có'); });
  l2$('btn-switch-level').addEventListener('click', () => { l2$('teacher-menu').hidden = true; if (S.running) onStop(); l2Stop(); showScreen('levels'); });
  l2$('btn-tm-lock').addEventListener('click', () => { L2.teacher = false; l2StatusBar(); l2$('teacher-menu').hidden = true; if (L2.view === 'lesson') l2RenderLesson(); toast('Đã khóa giáo viên'); });
}
function initL2() {
  L2.inited = true;
  l2BindWork();
  l2BindEditor();
  l2BindKit();
  l2BindHub();
  l2BindOther();
  l2BindLevels();
}
