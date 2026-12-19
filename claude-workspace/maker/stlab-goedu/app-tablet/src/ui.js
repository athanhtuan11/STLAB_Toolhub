// ui.js - giao diện thật của STLab Robot (máy tính bảng, khổ ngang): 4 màn m1 chọn robot, m2 xe lập trình,
// m3 mô hình có bộ não, m4 làm theo hình. Logic nằm ở proto2.js / models.js / link.js; xe ảo dùng sim.js + program.js của app v0.1.
// Mỗi import nằm trên 1 dòng để build.py gộp thành 1 file.
import { simulate, expand } from '../../../block-coding-car/app/src/sim.js';
import { buildDoc } from '../../../block-coding-car/app/src/program.js';
import { SHAPES, expand2, duration, mismatches } from './proto2.js';
import { expand3, mismatches3 } from './proto3.js';
import { LEVEL_MAX, MODELS, allModels, palette, buildDoc2, buildDoc3, countBlocks2, canAdd2, checkBeforeRun, moveBlock, modelStatus, CHALLENGES, checkChallenge } from './models.js';
import { initialState, reduce, msgHello, msgStop, msgRun } from './link.js';
import { cardPages } from './cards.js';
import { initialNet, reduceNet } from './net.js';
import { installNetUI } from './uinet.js';

const $ = id => document.getElementById(id);
const NS = 'http://www.w3.org/2000/svg';
const VERSION = '0.3.0';

// ---------- bảng tra: nhóm màu, biểu tượng, tên đọc, màu đèn, khoảng n ----------
const GROUP = { fwd: 'move', back: 'move', left: 'move', right: 'move', wave: 'move', spin: 'move', light: 'snd', eye: 'snd', sound: 'snd', wait: 'ctrl', repeat: 'ctrl', when_touch: 'event' };
const ICON = { fwd: 'i-fwd', back: 'i-back', left: 'i-left', right: 'i-right', repeat: 'i-repeat', wait: 'i-wait', sound: 'i-sound', eye: 'i-eye', light: 'i-bulb', wave: 'i-wave', spin: 'i-spin', when_touch: 'i-touch' };
const SAY = { fwd: 'đi tới', back: 'đi lùi', left: 'rẽ trái', right: 'rẽ phải', repeat: 'lặp lại', wait: 'chờ', sound: 'âm thanh', eye: 'đèn mắt', light: 'bật đèn', wave: 'vẫy', spin: 'quay', when_touch: 'khi chạm' };
const COLORS = ['#E0453A', '#1F9A47', '#2F7BE0', '#F2B01E', '#8E55D6', '#CBD5D0'];
const RANGE_CAR = { fwd: [1, 4], back: [1, 4], sound: [0, 2], eye: [0, 5], repeat: [2, 4] };
const RANGE_BRAIN = { wave: [1, 3], spin: [1, 3], fwd: [1, 3], back: [1, 3], wait: [1, 3], light: [0, 5], repeat: [2, 4] };
const DEV_GROUP = { servo: 'move', motor: 'move', light: 'snd' };
const GOAL = [3, 2];
const START = [0, 5, 'N'];
const HEADS = ['N', 'E', 'S', 'W'];

// ---------- trạng thái ----------
const S = {
  screen: 'home', modelId: 'car', level: 1, strips: {}, evs: {}, sel: null, uid: 0,
  link: initialState(), net: initialNet(), running: false, token: 0, idMap: {}, realRun: false,
  chIdx: 0, chDone: false, chStage: null, lpFired: false, addr: '',
  active: 'main', armed: false, eventRunning: false, cardsBack: 'home', dragFired: false,
  drag: null
};
let netUI = null;
let ws = null, wsHost = '', wsRetry = null, toastTimer = null, carAng = 0, carHead = 'N', modelStage = null, touchWaiter = null;

function store(k, v) { try { localStorage.setItem('stlab.' + k, String(v)); } catch (e) { /* không lưu được thì thôi */ } }
function load(k, d) { try { const v = localStorage.getItem('stlab.' + k); return v === null ? d : v; } catch (e) { return d; } }

function curModel() { return allModels().find(m => m.id === S.modelId) || MODELS[0]; }
function curKey() { return S.screen === 'challenge' ? 'ch' : S.modelId; }
function curStrip() { const k = curKey(); if (!S.strips[k]) S.strips[k] = []; return S.strips[k]; }
function isEvModel(m) { return !!m && m.proto === 3; }
function curEvents() {
  const m = curModel();
  if (!isEvModel(m)) return [];
  if (!S.evs[m.id]) S.evs[m.id] = Object.keys(m.ports || {}).filter(p => m.ports[p] === 'button').map(p => ({ port: p, body: [] }));
  return S.evs[m.id];
}
function evOf(port) { return curEvents().find(e => e.port === port) || null; }
function currentChallenge() { const list = CHALLENGES[S.modelId]; return list[S.chIdx % list.length]; }
function rangeOf(op) { return (curModel().kind === 'car' ? RANGE_CAR : RANGE_BRAIN)[op] || null; }
function nOf(b) { if (b.n !== undefined) return b.n; const r = rangeOf(b.op); return r ? r[0] : 0; }

function findBlock(uid) {
  for (const b of curStrip()) {
    if (b.uid === uid) return b;
    if (b.op === 'repeat') for (const c of b.body || []) if (c.uid === uid) return c;
  }
  for (const ev of curEvents()) for (const c of ev.body || []) if (c.uid === uid) return c;
  return null;
}
function findEventBlock(uid) {
  for (const ev of curEvents()) { for (const c of ev.body || []) if (c.uid === uid) return c; }
  return null;
}
// id gửi cho thiết bị = thứ tự duyệt trước (khối rồi tới body), khớp buildDoc / buildDoc2
function walkIds(strip) {
  const map = {}; let id = 0;
  for (const b of strip) {
    map[id++] = b.uid;
    if (b.op === 'repeat') for (const c of b.body || []) map[id++] = c.uid;
  }
  return map;
}

// ---------- dựng phần tử ----------
function svgUse(id, cls) {
  const s = document.createElementNS(NS, 'svg');
  if (cls) s.setAttribute('class', cls);
  const u = document.createElementNS(NS, 'use');
  u.setAttribute('href', '#' + id);
  s.appendChild(u);
  return s;
}
function div(cls) { const d = document.createElement('div'); if (cls) d.className = cls; return d; }
function portBadge(port) {
  const d = document.createElement('span');
  d.className = 'pb';
  d.appendChild(svgUse('p-' + SHAPES[port]));
  return d;
}
// khối lệnh: nền theo nhóm, biểu tượng, hình cổng ở góc trên phải, chấm n (cấp 3) / chấm màu đèn
function blockEl(b, o) {
  o = o || {};
  const g = GROUP[b.op];
  const el = div('blk' + (g === 'move' ? '' : g === 'event' ? ' evt' : ' ' + g));
  el.appendChild(svgUse(ICON[b.op], 'ic'));
  if (b.port) el.appendChild(portBadge(b.port));
  if (o.strip) {
    if (b.op === 'light' || b.op === 'eye') {
      const c = document.createElement('i');
      c.className = 'colr';
      c.style.setProperty('--c', COLORS[nOf(b)]);
      el.appendChild(c);
    } else if (rangeOf(b.op) && (b.op === 'repeat' || S.level === 3)) {
      const cnt = b.op === 'sound' ? nOf(b) + 1 : nOf(b);
      const d = div('dots');
      for (let i = 0; i < cnt; i++) d.appendChild(document.createElement('i'));
      el.appendChild(d);
    }
  }
  if (o.uid !== undefined) el.dataset.uid = String(o.uid);
  return el;
}
function flagEl(tick) {
  const el = div('blk ctrl');
  el.appendChild(svgUse('i-flag', 'ic'));
  if (tick) { const t1 = div('tick'); t1.appendChild(svgUse('i-check')); el.appendChild(t1); }
  return el;
}
function slotEl(plus) {
  const s = div('slot');
  if (plus) s.appendChild(svgUse('i-plus'));
  return s;
}
function delBtn() {
  const d = document.createElement('button');
  d.className = 'del';
  d.setAttribute('aria-label', 'Xóa khối');
  d.appendChild(svgUse('i-x'));
  return d;
}
function tickEl() { const t1 = div('tick'); t1.appendChild(svgUse('i-check')); return t1; }

function stripBlock(b, tick) {
  const el = blockEl(b, { strip: true, uid: b.uid });
  if (S.sel === b.uid) { el.classList.add('sel'); el.appendChild(delBtn()); }
  if (tick) el.appendChild(tickEl());
  return el;
}
function repEl(b, tick) {
  const wrap = div('rep' + (S.sel === b.uid ? ' insel' : ''));
  wrap.appendChild(stripBlock(b, tick));
  for (const c of b.body || []) wrap.appendChild(stripBlock(c, false));
  if (!(b.body || []).length) {
    const h = div('empty-hint');
    h.textContent = 'đặt khối vào đây';
    wrap.appendChild(h);
  }
  if (S.sel === b.uid && (b.body || []).length < 6) wrap.appendChild(slotEl(true));
  return wrap;
}

// ---------- vẽ dải lệnh + kho khối ----------
function renderStrip() {
  const el = $('strip');
  el.textContent = '';
  const strip = curStrip();
  const inCh = S.screen === 'challenge';
  const ch = inCh ? currentChallenge() : null;
  const res = ch ? checkChallenge(strip, ch.target) : null;
  el.appendChild(flagEl(inCh));
  strip.forEach((b, i) => {
    const tick = !!res && res.marks[i];
    el.appendChild(b.op === 'repeat' ? repEl(b, tick) : stripBlock(b, tick));
  });
  if (inCh) {
    // ô chưa đúng: bóng mờ khối đích
    for (let i = strip.length; i < ch.target.length; i++) {
      const g = blockEl(ch.target[i], {});
      g.classList.add('ghost');
      el.appendChild(g);
    }
  } else {
    const left = LEVEL_MAX[S.level] - countBlocks2(strip);
    for (let i = 0; i < left; i++) el.appendChild(slotEl(i === 0));
  }
}
function renderPalette() {
  const el = $('palette');
  el.textContent = '';
  for (const b of palette(S.modelId, S.level)) {
    const bl = blockEl(b, {});
    bl.dataset.op = b.op;
    if (b.port) bl.dataset.port = b.port;
    el.appendChild(bl);
  }
  el.classList.toggle('full', countBlocks2(curStrip()) >= LEVEL_MAX[S.level]);
}
function renderEventStrip() {
  const box = $('strip-event'), slot = $('strip-event-slot');
  if (!box || !slot) return;
  box.textContent = '';
  const evs = curEvents();
  if (!evs.length) { slot.hidden = true; return; }
  slot.hidden = false;
  box.classList.toggle('active', S.active === 'event');
  if ($('strip-main-slot')) $('strip-main-slot').classList.toggle('active', S.active === 'main' && isEvModel(curModel()));
  for (const ev of evs) {
    const head = div('ev-head');
    head.dataset.port = ev.port;
    head.appendChild(svgUse('i-touch'));
    const lab = document.createElement('span');
    lab.textContent = 'Khi chạm';
    head.appendChild(lab);
    head.appendChild(portBadge(ev.port));
    box.appendChild(head);
    const body = ev.body || [];
    for (const c of body) box.appendChild(c.op === 'repeat' ? repEl(c) : stripBlock(c));
    if (!body.length) {
      const h = div('empty-hint');
      h.textContent = 'đặt khối vào đây';
      box.appendChild(h);
    } else if (body.length < 6) box.appendChild(slotEl(true));
  }
}
function renderWork() {
  renderStrip();
  renderPalette();
  if (isEvModel(curModel()) && S.screen === 'model') renderEventStrip();
  else if ($('strip-event-slot')) { $('strip-event-slot').hidden = true; if ($('strip-main-slot')) $('strip-main-slot').classList.remove('active'); }
  if (S.screen === 'challenge') renderChallengeTop();
}

// ---------- m1: chọn robot ----------
function miniBlocks(m) {
  if (m.kind === 'car' || m.id === 'car2') return [{ op: 'fwd' }, { op: 'left' }, { op: 'right' }];
  const own1 = palette(m.id, 1).filter(b => b.op !== 'wait');
  return own1.concat([{ op: 'repeat' }]).slice(0, 3);
}
function renderHome() {
  const box = $('model-cards');
  box.textContent = '';
  for (const m of allModels()) {
    const st = modelStatus(m, S.link.hello);
    const card = div('card' + (m.id === S.modelId ? ' sel' : ''));
    card.dataset.id = m.id;
    const chk = div('chk');
    chk.appendChild(svgUse('i-check'));
    card.appendChild(chk);
    const img = document.createElement('img');
    img.alt = m.name;
    img.src = m.img;
    card.appendChild(img);
    if (isEvModel(m)) {
      const tb = div('touch-badge');
      tb.appendChild(svgUse('i-touch'));
      card.appendChild(tb);
    }
    const h = document.createElement('h3');
    h.textContent = m.name;
    card.appendChild(h);
    const line = div('stat ' + st.state);
    line.appendChild(div('d'));
    const w = svgUse('i-wifi', 'w');
    line.appendChild(w);
    const txt = document.createElement('span');
    txt.textContent = st.state === 'ready' ? 'sẵn sàng' : st.state === 'wrong' ? 'kiểm tra cổng' : 'tắt';
    line.appendChild(txt);
    if (st.missing.length) {
      const ms = div('miss');
      st.missing.forEach(p => ms.appendChild(portBadge(p)));
      line.appendChild(ms);
    }
    card.appendChild(line);
    const mini = div('minis');
    miniBlocks(m).forEach(b => mini.appendChild(blockEl(b, {})));
    card.appendChild(mini);
    box.appendChild(card);
  }
}

// ---------- thanh trên ----------
function renderConn() {
  const l = S.link;
  $('conn').className = l.conn;
  $('conn-name').textContent = l.hello && l.hello.name ? l.hello.name : '';
  $('conn-img').src = curModel().img;
  const noWork = S.screen === 'home' || S.screen === 'levels' || S.screen === 'l2';
  $('btn-home').hidden = noWork;
  $('btn-clear').hidden = noWork || S.screen === 'cards' || S.screen === 'net';
  $('app').classList.toggle('home', noWork);
  $('app').classList.toggle('cards', S.screen === 'cards');
  document.body.dataset.screen = S.screen;
  $('btn-run').classList.toggle('busy', S.running);
}
function renderLevels() {
  for (let i = 1; i <= 3; i++) $('level-' + i).classList.toggle('on', S.level === i);
}
function renderTeacherStatus() {
  const l = S.link;
  const names = { off: 'chưa nối', connecting: 'đang nối...', on: 'đã nối' };
  let t1 = 'Thiết bị: ' + names[l.conn];
  if (l.hello) t1 += ' · ' + (l.hello.kind || 'car') + ' ' + (l.hello.name || '') + (l.hello.fw ? ' · fw ' + l.hello.fw : '');
  if (l.err) t1 += ' · lỗi ' + l.err.code;
  $('tm-status').textContent = t1;
}

// ---------- sân khấu mô hình (m3 + ảnh trong m4) ----------
function buildStage(m) {
  const st = div('stage');
  const img = document.createElement('img');
  img.alt = m.name;
  img.src = m.img;
  st.appendChild(img);
  const fx = {};
  if (m.kind === 'brain') {
    fx.glow = div('fx fx-glow');
    fx.servo = div('fx fx-servo');
    fx.servo.innerHTML = '<svg viewBox="0 0 100 100"><path d="M4 44A65 65 0 0 1 96 44" stroke="#2F7BE0" stroke-width="7" fill="none" stroke-linecap="round"/><g class="needle"><path d="M50 90V28" stroke="#E0453A" stroke-width="9" stroke-linecap="round"/></g><circle cx="50" cy="90" r="7" fill="#E0453A"/></svg>';
    fx.spin = div('fx fx-spin');
    fx.spin.innerHTML = '<svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="30" fill="#2F7BE0" opacity=".92"/><use href="#i-spin"/></svg>';
    fx.wait = div('fx fx-wait');
    fx.wait.innerHTML = '<svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="30" fill="#F2B01E" opacity=".95"/><use href="#i-wait"/></svg>';
    [fx.glow, fx.servo, fx.spin, fx.wait].forEach(e => st.appendChild(e));
    if (m.proto === 3) {
      fx.touch = div('fx-touch');
      fx.touch.dataset.port = Object.keys(m.ports || {}).find(p => m.ports[p] === 'button') || 'C';
      fx.touch.setAttribute('role', 'button');
      fx.touch.setAttribute('aria-label', 'Nút chạm');
      fx.touch.appendChild(svgUse('i-touch'));
      st.appendChild(fx.touch);
      fx.waiting = div('fx-waiting');
      fx.waiting.appendChild(svgUse('i-wait'));
      const wt = document.createElement('span');
      wt.textContent = 'đang chờ chạm';
      fx.waiting.appendChild(wt);
      st.appendChild(fx.waiting);
    }
  }
  st._fx = fx;
  return st;
}
function buildModelStage() {
  const m = curModel();
  const box = $('model-stage');
  box.textContent = '';
  modelStage = buildStage(m);
  box.appendChild(modelStage);
  const lg = div('legend');
  for (const [p, dev] of Object.entries(m.ports || {})) {
    const t1 = div('lt' + (DEV_GROUP[dev] === 'snd' ? ' snd' : dev === 'button' ? ' evt' : ''));
    const sock = div('sock');
    sock.appendChild(svgUse('p-' + SHAPES[p]));
    t1.appendChild(sock);
    lg.appendChild(t1);
  }
  const lab = document.createElement('span');
  lab.textContent = 'ổ cùng màu';
  lg.appendChild(lab);
  box.appendChild(lg);
}
function activeStage() { return S.screen === 'challenge' ? S.chStage : modelStage; }
function clearFx(st, keepGlow) {
  if (!st || !st._fx) return;
  const fx = st._fx;
  [fx.servo, fx.spin, fx.wait].forEach(e => { if (e) e.classList.remove('go'); });
  const img = st.querySelector('img');
  img.classList.remove('mv-f', 'mv-b', 'rot-l', 'rot-r');
  if (!keepGlow && fx.glow) fx.glow.style.opacity = '0';
  void st.offsetWidth; // cho hoạt ảnh chạy lại từ đầu ở bước kế
}
function stageFx(st, step) {
  if (!st || !st._fx) return;
  const fx = st._fx, op = step[1], n = step[3], ms = duration(step);
  const img = st.querySelector('img');
  clearFx(st, true);
  if (op === 'wave') {
    fx.servo.style.setProperty('--d', Math.round(ms / n) + 'ms');
    fx.servo.style.setProperty('--k', String(n));
    fx.servo.classList.add('go');
  } else if (op === 'spin') {
    fx.spin.classList.add('go');
  } else if (op === 'wait') {
    fx.wait.classList.add('go');
  } else if (op === 'light') {
    if (n === 5) fx.glow.style.opacity = '0';
    else { fx.glow.style.setProperty('--gc', COLORS[n]); fx.glow.style.opacity = '0.85'; }
  } else {
    img.style.setProperty('--d', ms + 'ms');
    img.classList.add(op === 'fwd' ? 'mv-f' : op === 'back' ? 'mv-b' : op === 'left' ? 'rot-l' : 'rot-r');
  }
}

// ---------- lưới + xe ảo (m2) ----------
function buildGrid() {
  const g = $('grid');
  g.textContent = '';
  for (let y = 0; y < 6; y++) {
    for (let x = 0; x < 6; x++) {
      const c = document.createElement('i');
      if ((x + y) % 2 === 1) c.className = 'd';
      if (x === GOAL[0] && y === GOAL[1]) { c.classList.add('goal'); c.appendChild(svgUse('i-star')); }
      c.dataset.x = String(x);
      c.dataset.y = String(y);
      g.appendChild(c);
    }
  }
  const car = div('car');
  car.id = 'car';
  car.appendChild(svgUse('i-car'));
  g.appendChild(car);
  resetCar(true);
}
function cellAt(x, y) { return $('grid').children[y * 6 + x]; }
function placeCar(x, y) {
  const car = $('car');
  car.style.left = (x * 100 / 6) + '%';
  car.style.top = (y * 100 / 6) + '%';
}
function resetCar(clearTrail) {
  if (clearTrail) $('grid').querySelectorAll('i.vis, i.edge').forEach(c => c.classList.remove('vis', 'edge'));
  const car = $('car');
  car.classList.remove('eye');
  car.style.transition = 'none';
  placeCar(START[0], START[1]);
  carAng = 0; carHead = 'N';
  car.firstChild.style.transform = 'rotate(0deg)';
  void car.offsetWidth;
  car.style.transition = '';
  cellAt(START[0], START[1]).classList.add('vis');
}
function turnCar(newHead) {
  const d = (HEADS.indexOf(newHead) - HEADS.indexOf(carHead) + 4) % 4;
  if (d === 1) carAng += 90; else if (d === 3) carAng -= 90; else if (d === 2) carAng += 180;
  carHead = newHead;
  $('car').firstChild.style.transform = 'rotate(' + carAng + 'deg)';
}

// ---------- âm thanh, giọng đọc, thông báo ----------
let actx = null;
function audio() {
  if (!actx) {
    const C = window.AudioContext || window.webkitAudioContext;
    if (!C) return null;
    try { actx = new C(); } catch (e) { return null; }
  }
  if (actx.state === 'suspended') actx.resume();
  return actx;
}
function tone(freq, start, dur, type, gain) {
  const c = audio();
  if (!c) return;
  const t0 = c.currentTime + start;
  const o = c.createOscillator(), g = c.createGain();
  const peak = Math.min(0.3, gain || 0.2); // âm lượng tối đa 0,3
  o.type = type || 'sine';
  o.frequency.value = freq;
  g.gain.setValueAtTime(0.0001, t0);
  g.gain.exponentialRampToValueAtTime(peak, t0 + 0.02);
  g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  o.connect(g);
  g.connect(c.destination);
  o.start(t0);
  o.stop(t0 + dur + 0.05);
}
function celebrate() { [523, 659, 784, 1047].forEach((f, i) => tone(f, i * 0.13, 0.22, 'triangle', 0.25)); }
function playOp(op, n) {
  if (op === 'fwd') tone(440, 0, 0.12, 'sine', 0.18);
  else if (op === 'back') tone(330, 0, 0.12, 'sine', 0.18);
  else if (op === 'left' || op === 'right') tone(op === 'left' ? 520 : 620, 0, 0.1, 'sine', 0.18);
  else if (op === 'wave') tone(600, 0, 0.15, 'triangle', 0.2);
  else if (op === 'spin') tone(260, 0, 0.3, 'sawtooth', 0.12);
  else if (op === 'light' || op === 'eye') tone(880, 0, 0.1, 'sine', 0.18);
  else if (op === 'sound') { if (n === 0) tone(700, 0, 0.12, 'square', 0.12); else if (n === 1) { tone(300, 0, 0.2, 'square', 0.12); tone(400, 0.22, 0.2, 'square', 0.12); } else celebrate(); }
  else tone(200, 0, 0.08, 'sine', 0.15);
}
function speak(text) {
  try {
    const ss = window.speechSynthesis;
    if (!ss) return;
    const vs = ss.getVoices ? ss.getVoices() : [];
    const vi = vs.find(v => /^vi/i.test(v.lang));
    if (vs.length && !vi) return; // máy không có giọng Việt thì im lặng
    ss.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = 'vi-VN';
    if (vi) u.voice = vi;
    u.rate = 0.9;
    ss.speak(u);
  } catch (e) { /* bỏ qua */ }
}
function toast(text, ms) {
  const el = $('toast');
  el.textContent = text;
  el.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { el.hidden = true; }, ms || 2400);
}
function warn(text) { toast(text); speak(text); tone(180, 0, 0.18, 'square', 0.14); }
function wait(ms) { return new Promise(r => setTimeout(r, ms)); }

// ---------- sáng khối đang chạy / tô đỏ ----------
function setActive(uid) {
  document.querySelectorAll('#strip .blk.run').forEach(e => e.classList.remove('run'));
  if (uid === null || uid === undefined) return;
  const e = document.querySelector('#strip .blk[data-uid="' + uid + '"]');
  if (e) e.classList.add('run');
}
function markBad(uids) {
  uids.forEach(uid => {
    const e = document.querySelector('#strip .blk[data-uid="' + uid + '"]');
    if (e) { e.classList.add('bad'); setTimeout(() => e.classList.remove('bad'), 2600); }
  });
}
function showError(code) {
  const msg = {
    empty: 'Thêm khối trước nhé', empty_repeat: 'Khung lặp còn trống', too_many_blocks: 'Nhiều khối quá',
    bad_port: 'Kiểm tra lại cổng', nested_repeat: 'Không lặp trong lặp', bad_event: 'Khối Khi chạm chưa đúng',
    dup_event: 'Hai khối Khi chạm cùng cổng', empty_event: 'Khung Khi chạm còn trống', too_many_events: 'Nhiều Khi chạm quá'
  };
  warn(msg[code] || ('Chương trình chưa đúng (' + code + ')'));
}
// Lặp rỗng (hay khối Khi chạm rỗng): khối rung + viền đỏ nhấp nháy 1,5 giây, đọc lời nhắc.
function showBeforeRun(chk) {
  if (chk.why === 'empty') { warn('Thêm khối trước nhé'); return; }
  let target = null;
  if (chk.why === 'empty_event') {
    const ev = curEvents().find(e => e.port === chk.where);
    if (ev) target = document.querySelector('#strip-event .ev-head[data-port="' + chk.where + '"]');
  } else if (chk.where === 'main') {
    const b = curStrip()[chk.index];
    if (b) target = document.querySelector('#strip .blk[data-uid="' + b.uid + '"]');
  } else {
    const ev = curEvents().find(e => e.port === chk.where);
    const b = ev && (ev.body || [])[chk.index];
    if (b) target = document.querySelector('#strip-event .blk[data-uid="' + b.uid + '"]');
  }
  if (target) {
    target.classList.add('bad', 'blink');
    setTimeout(() => target.classList.remove('bad', 'blink'), 1500);
  }
  const text = chk.why === 'empty_event' ? 'Khung Khi chạm còn trống' : 'Khung lặp còn trống';
  warn(text);
}

// ---------- chạy: mô phỏng trên màn + gửi thật nếu thiết bị sẵn sàng ----------
function send(text) {
  if (ws && ws.readyState === 1) { ws.send(text); return true; }
  return false;
}
function realPorts() {
  const map = {};
  for (const p of S.link.ports || []) map[p.p] = p.dev;
  return map;
}
async function runCar(m, strip, tok) {
  const doc = buildDoc(strip);
  const ex = expand(doc);
  if (!ex.ok) { showError(ex.code); return; }
  const sim = simulate(ex.steps, START, 6);
  const ready = S.link.conn === 'on' && modelStatus(m, S.link.hello).state === 'ready';
  resetCar(true);
  if (ready) {
    if (sim.edge === null) S.realRun = send(msgRun(doc));
    else toast('Xe sẽ chạm mép thảm, chưa gửi cho xe thật');
  }
  let prev = START;
  for (let i = 0; i < sim.trace.length; i++) {
    if (tok !== S.token) return;
    const s = ex.steps[i], pos = sim.trace[i];
    if (!S.realRun) setActive(S.idMap[s[0]]);
    const dist = Math.abs(pos[0] - prev[0]) + Math.abs(pos[1] - prev[1]);
    let ms = 520;
    if (s[1] === 'fwd' || s[1] === 'back') {
      ms = 350 * Math.max(1, dist) + 100;
      const dx = Math.sign(pos[0] - prev[0]), dy = Math.sign(pos[1] - prev[1]);
      let x = prev[0], y = prev[1];
      while (x !== pos[0] || y !== pos[1]) { x += dx; y += dy; cellAt(x, y).classList.add('vis'); }
      placeCar(pos[0], pos[1]);
    } else if (s[1] === 'left' || s[1] === 'right') {
      turnCar(pos[2]);
    } else if (s[1] === 'eye') {
      const car = $('car');
      if (s[2] === 5) car.classList.remove('eye');
      else { car.style.setProperty('--ec', COLORS[s[2]]); car.classList.add('eye'); }
      ms = 450;
    } else {
      ms = 750;
    }
    playOp(s[1], s[2]);
    prev = pos;
    await wait(ms);
  }
  if (tok !== S.token) return;
  if (sim.edge !== null) {
    markBad([S.idMap[sim.edge]]);
    const last = sim.final;
    cellAt(last[0], last[1]).classList.add('edge');
    warn('Hết đường rồi');
  } else if (sim.final[0] === GOAL[0] && sim.final[1] === GOAL[1]) {
    celebrate();
    toast('Tới ngôi sao rồi!');
  }
}
function buildIdMap3(strip, events) {
  const map = {}; let id = 0;
  function walkList(list) { for (const b of list) { map[id++] = b.uid; if (b.op === 'repeat') walkList(b.body || []); } }
  walkList(strip || []);
  for (const ev of events || []) { id++; walkList(ev.body || []); }
  return map;
}
function flashTouch(port) {
  const head = document.querySelector('#strip-event .ev-head[data-port="' + port + '"]');
  if (head) { head.classList.add('bad'); setTimeout(() => head.classList.remove('bad'), 600); }
  const st = activeStage();
  if (st && st._fx && st._fx.touch) {
    st._fx.touch.classList.add('press');
    setTimeout(() => st._fx.touch.classList.remove('press'), 600);
  }
}
function simTouch(port) {
  flashTouch(port);
  if (S.eventRunning) return; // dang chay chuoi su kien -> bo qua (PROTOCOL 11)
  if (!S.armed || !touchWaiter || touchWaiter.tok !== S.token) return;
  const r = touchWaiter.resolve;
  touchWaiter = null;
  r(port);
}
function waitForTouch(tok) { return new Promise(resolve => { touchWaiter = { tok, resolve }; }); }
function setWaiting(on) {
  S.armed = !!on;
  const st = activeStage();
  if (st && st._fx && st._fx.waiting) st._fx.waiting.classList.toggle('on', !!on);
}
async function playSteps(st, steps, tok) {
  for (const s of steps) {
    if (tok !== S.token) return;
    if (!S.realRun) setActive(S.idMap[s[0]]);
    stageFx(st, s);
    playOp(s[1], s[3]);
    await wait(duration(s));
    clearFx(st, true);
  }
}
async function runBrain(m, strip, tok) {
  const v3 = isEvModel(m);
  const events = v3 ? curEvents() : [];
  if (v3) {
    const chk = checkBeforeRun(strip, events);
    if (!chk.ok) { showBeforeRun(chk); return; }
  }
  const doc = v3 ? buildDoc3(strip, events) : buildDoc2(strip);
  const ex = v3 ? expand3(doc) : expand2(doc);
  if (!ex.ok) { showError(ex.code); return; }
  const steps = v3 ? ex.main : ex.steps;
  S.idMap = v3 ? buildIdMap3(strip, events) : walkIds(strip);
  const h = S.link.hello;
  if (S.link.conn === 'on' && h && h.kind === 'brain') {
    const bad = v3 ? mismatches3(doc, ex, realPorts()) : mismatches(steps, realPorts());
    if (bad.length) {
      markBad(bad.map(id => S.idMap[id]));
      warn('Kiểm tra lại cổng');
      return;
    }
    if (modelStatus(m, h).state === 'ready') S.realRun = send(msgRun(doc));
  }
  const st = activeStage();
  clearFx(st, false);
  await playSteps(st, steps, tok);
  if (tok !== S.token || !v3) return;
  const chains = ex.on || {};
  const ports = Object.keys(chains);
  if (!ports.length) return;
  while (tok === S.token) {
    setWaiting(true);
    const port = await waitForTouch(tok);
    if (tok !== S.token) return;
    setWaiting(false);
    if (port === null || port === undefined) return;
    if (!S.realRun) {
      S.eventRunning = true;
      await playSteps(st, chains[port] || [], tok);
      S.eventRunning = false;
    }
    if (tok !== S.token) return;
  }
}
async function onRun() {
  if (S.running) return;
  audio();
  const m = curModel();
  const strip = curStrip();
  const evs = isEvModel(m) ? curEvents() : [];
  const chk = checkBeforeRun(strip, evs);
  if (!chk.ok) { showBeforeRun(chk); return; }
  S.sel = null;
  renderWork();
  const tok = ++S.token;
  S.running = true;
  S.realRun = false;
  S.idMap = walkIds(strip);
  renderConn();
  try {
    if (m.kind === 'car') await runCar(m, strip, tok);
    else await runBrain(m, strip, tok);
  } finally {
    if (tok === S.token) {
      S.running = false;
      S.armed = false;
      S.eventRunning = false;
      setWaiting(false);
      setActive(null);
      clearFx(activeStage(), true);
      renderConn();
      if (S.screen === 'challenge') renderChallengeTop();
    }
  }
}
function onStop() {
  S.token++;
  S.running = false;
  S.realRun = false;
  S.armed = false;
  S.eventRunning = false;
  if (touchWaiter) { const r = touchWaiter.resolve; touchWaiter = null; r(null); }
  setWaiting(false);
  setActive(null);
  clearFx(activeStage(), false);
  send(msgStop());
  renderConn();
}

// ---------- thêm / xóa / đổi khối ----------
function shakePalette(op, port) {
  const sel = '#palette .blk[data-op="' + op + '"]' + (port ? '[data-port="' + port + '"]' : '');
  const e = document.querySelector(sel);
  if (!e) return;
  e.classList.add('shake');
  setTimeout(() => e.classList.remove('shake'), 450);
}
function addBlock(op, port) {
  if (S.running) return;
  const m = curModel();
  if (op === 'when_touch') {
    S.active = 'event';
    S.sel = null;
    speak(SAY[op]);
    playOp('wait', 0);
    renderWork();
    return;
  }
  const blk = { uid: ++S.uid, op };
  if (port) blk.port = port;
  if (op === 'repeat') blk.body = [];
  if (isEvModel(m) && S.active === 'event' && S.screen === 'model') {
    const ev = curEvents()[0];
    if (!ev) return;
    const body = ev.body;
    const sel = S.sel === null ? null : findEventBlock(S.sel);
    const into = !!sel && sel.op === 'repeat' && body[body.length - 1] === sel && op !== 'repeat';
    const dupRepeat = op === 'repeat' && body.some(b => b.op === 'repeat');
    if (dupRepeat || (!into && body.length >= 6) || !canAdd2(body, blk, m.id, S.level, into)) {
      shakePalette(op, port);
      tone(180, 0, 0.15, 'square', 0.12);
      return;
    }
    if (into) sel.body.push(blk); else body.push(blk);
    S.sel = op === 'repeat' ? blk.uid : (into ? S.sel : null);
    clearFx(activeStage(), false);
    speak(SAY[op]);
    playOp(op, 0);
    renderWork();
    return;
  }
  const strip = curStrip();
  const sel = S.sel === null ? null : findBlock(S.sel);
  const into = !!sel && sel.op === 'repeat' && strip[strip.length - 1] === sel && op !== 'repeat';
  if (!canAdd2(strip, blk, S.modelId, S.level, into)) {
    shakePalette(op, port);
    tone(180, 0, 0.15, 'square', 0.12);
    return;
  }
  if (into) sel.body.push(blk); else strip.push(blk);
  S.sel = op === 'repeat' ? blk.uid : (into ? S.sel : null);
  clearFx(activeStage(), false);
  speak(SAY[op]);
  playOp(op, 0);
  renderWork();
}
function removeBlock(uid) {
  const strip = curStrip();
  const i = strip.findIndex(b => b.uid === uid);
  if (i >= 0) strip.splice(i, 1);
  else {
    let done = false;
    for (const b of strip) if (b.op === 'repeat') { const j = b.body.findIndex(c => c.uid === uid); if (j >= 0) { b.body.splice(j, 1); done = true; } }
    if (!done) for (const ev of curEvents()) { const j = ev.body.findIndex(c => c.uid === uid); if (j >= 0) ev.body.splice(j, 1); }
  }
  S.sel = null;
  tone(260, 0, 0.1, 'sine', 0.15);
  renderWork();
}
function cycleN(b) {
  const r = rangeOf(b.op);
  if (!r) return;
  let n = nOf(b) + 1;
  if (n > r[1]) n = r[0];
  b.n = n;
  tone(500 + 80 * n, 0, 0.1, 'sine', 0.18);
  renderWork();
}
function openColorPop(b, anchor) {
  const pop = $('color-pop');
  pop.textContent = '';
  COLORS.forEach((c, i) => {
    const bt = document.createElement('button');
    bt.style.setProperty('--c', c);
    bt.setAttribute('aria-label', 'Màu ' + (i + 1));
    if (nOf(b) === i) bt.className = 'on';
    bt.addEventListener('click', ev => {
      ev.stopPropagation();
      b.n = i;
      pop.hidden = true;
      tone(700 + i * 90, 0, 0.1, 'sine', 0.18);
      renderWork();
    });
    pop.appendChild(bt);
  });
  pop.hidden = false;
  const r = anchor.getBoundingClientRect();
  const pw = pop.offsetWidth;
  pop.style.left = Math.max(8, Math.min(window.innerWidth - pw - 8, r.left + r.width / 2 - pw / 2)) + 'px';
  pop.style.top = Math.max(8, r.top - pop.offsetHeight - 10) + 'px';
}
function fitStrip(modelId, strip, lv) {
  const allowed = palette(modelId, lv), max = LEVEL_MAX[lv];
  const ok = b => allowed.some(p => p.op === b.op && p.port === b.port);
  const out = [];
  let cnt = 0;
  for (const b of strip) {
    if (!ok(b) || cnt + 1 > max) continue;
    cnt++;
    if (b.op === 'repeat') {
      b.body = (b.body || []).filter(c => c.op !== 'repeat' && ok(c)).slice(0, Math.min(6, max - cnt));
      cnt += b.body.length;
    }
    out.push(b);
  }
  return out;
}
function setLevel(lv) {
  S.level = lv;
  store('level', lv);
  for (const k of Object.keys(S.strips)) S.strips[k] = fitStrip(k === 'ch' ? S.modelId : k, S.strips[k], lv);
  S.sel = null;
  renderLevels();
  if (S.screen !== 'home') renderWork();
}

// ---------- màn hình ----------
function mount() {
  const scr = $('screen-' + S.screen);
  const pl = scr.querySelector('.s-pal');
  if (S.screen === 'model') {
    const slot = $('strip-main-slot');
    if (slot) slot.appendChild($('strip'));
  } else {
    const sl = scr.querySelector('.s-strip');
    if (sl) sl.appendChild($('strip'));
  }
  if (pl) pl.appendChild($('palette'));
}
function showScreen(name) {
  if (S.running) onStop();
  S.screen = name;
  S.sel = null;
  ['home', 'car', 'model', 'challenge', 'cards', 'levels', 'l2', 'net'].forEach(n => $('screen-' + n).classList.toggle('on', n === name));
  if (name === 'levels' || name === 'l2') { /* ui2.js tự vẽ (openL2) */ }
  else if (name === 'net') { /* uinet.js tự vẽ */ }
  else if (name === 'cards') renderCards();
  else if (name !== 'home') { mount(); renderWork(); }
  else renderHome();
  renderConn();
}
function openModel(id) {
  S.modelId = id;
  S.active = 'main';
  S.armed = false;
  speak(curModel().name);
  tone(660, 0, 0.12, 'sine', 0.2);
  if (curModel().kind === 'car') { resetCar(true); showScreen('car'); }
  else { buildModelStage(); showScreen('model'); }
}
function renderChallengeTop() {
  const ch = currentChallenge(), m = curModel();
  const box = $('challenge-target');
  box.textContent = '';
  const res = checkChallenge(curStrip(), ch.target);
  box.appendChild(S.chStage);
  box.appendChild(svgUse('i-arr', 'arrow'));
  const tg = div('tg');
  tg.appendChild(flagEl(false));
  for (const b of ch.target) {
    if (b.op === 'repeat') {
      const wrap = div('rep');
      wrap.appendChild(blockEl(b, { strip: true }));
      for (const c of b.body || []) wrap.appendChild(blockEl(c, { strip: true }));
      tg.appendChild(wrap);
    } else tg.appendChild(blockEl(b, { strip: true }));
  }
  box.appendChild(tg);
  const stars = div('stars');
  for (let i = 0; i < 3; i++) stars.appendChild(svgUse('i-star', res.done ? 'lit' : ''));
  box.appendChild(stars);
  const ttl = div('ttl');
  ttl.textContent = m.name + ' · ' + ch.title;
  box.appendChild(ttl);
  if (res.done) {
    const nx = document.createElement('button');
    nx.id = 'btn-next';
    nx.setAttribute('aria-label', 'Thử thách kế');
    nx.appendChild(svgUse('i-arr'));
    nx.addEventListener('click', nextChallenge);
    box.appendChild(nx);
    if (!S.chDone) { S.chDone = true; celebrate(); speak('Giỏi quá'); }
  } else S.chDone = false;
}
function loadChallenge() {
  const ch = currentChallenge();
  if (S.level < ch.level) setLevel(ch.level);
  S.strips.ch = [];
  S.sel = null;
  S.chDone = false;
  S.chStage = buildStage(curModel());
  showScreen('challenge');
}
function startChallenge(idx) {
  if (!CHALLENGES[S.modelId] || !CHALLENGES[S.modelId].length) { toast('Mô hình này chưa có thử thách'); return; }
  $('teacher-menu').hidden = true;
  S.chIdx = idx || 0;
  loadChallenge();
}
function nextChallenge() {
  S.chIdx = (S.chIdx + 1) % CHALLENGES[S.modelId].length;
  loadChallenge();
}

// ---------- kết nối WebSocket (PROTOCOL mục 4 và 9) ----------
function linkMsg(msg) {
  S.link = reduce(S.link, msg);
  S.net = reduceNet(S.net, msg);
  l2LinkMsg(msg);
  if (netUI) netUI.update(msg);
  if (msg.t === 'step') { if (S.realRun) setActive(S.idMap[msg.id]); }
  else if (msg.t === 'event') {
    flashTouch(msg.port);
    if (msg.run && S.armed && !S.eventRunning && touchWaiter && touchWaiter.tok === S.token) {
      const r = touchWaiter.resolve; touchWaiter = null; r(msg.port);
    }
  }
  else if (msg.t === 'done') {
    S.realRun = false; setActive(null);
    if (msg.armed) setWaiting(true);
  }
  else if (msg.t === 'stopped') {
    S.realRun = false; setActive(null); setWaiting(false);
    if (touchWaiter) { const r = touchWaiter.resolve; touchWaiter = null; r(null); }
  }
  else if (msg.t === 'err') {
    S.realRun = false;
    setActive(null);
    if (msg.code === 'port_mismatch') warn('Kiểm tra lại cổng');
    else toast(msg.msg || ('Lỗi: ' + msg.code));
  } else if (msg.t === 'close') { S.realRun = false; setWaiting(false); }
  renderConn();
  if (S.screen === 'home') renderHome();
  if (!$('teacher-menu').hidden) renderTeacherStatus();
}
function scheduleRetry() {
  clearTimeout(wsRetry);
  if (!wsHost) return;
  wsRetry = setTimeout(openWs, 3000);
}
function openWs() {
  const url = (location.protocol === 'https:' ? 'wss://' : 'ws://') + wsHost + '/ws';
  let sock;
  try { sock = new WebSocket(url); } catch (e) { scheduleRetry(); return; }
  ws = sock;
  linkMsg({ t: 'open' });
  sock.addEventListener('open', () => { if (ws === sock) sock.send(msgHello()); });
  sock.addEventListener('message', ev => {
    if (ws !== sock) return;
    let m = null;
    try { m = JSON.parse(ev.data); } catch (e) { return; }
    if (m && typeof m === 'object') linkMsg(m);
  });
  sock.addEventListener('close', () => { if (ws === sock) { linkMsg({ t: 'close' }); scheduleRetry(); } });
  sock.addEventListener('error', () => { try { sock.close(); } catch (e) { /* đã đóng */ } });
}
function connectTo(host) {
  host = String(host || '').trim().replace(/^[a-z]+:\/\//i, '').replace(/\/.*$/, '');
  clearTimeout(wsRetry);
  const old = ws;
  ws = null;
  if (old) { try { old.close(); } catch (e) { /* bỏ qua */ } }
  wsHost = host;
  if (!host) { linkMsg({ t: 'close' }); return; }
  S.addr = host;
  store('addr', host);
  openWs();
}

// ---------- menu giáo viên ----------
function openTeacher() {
  $('addr').value = S.addr;
  renderLevels();
  renderTeacherStatus();
  $('teacher-menu').hidden = false;
}

// ---------- m5: thẻ giấy ----------
function renderCards() {
  const box = $('cards-pages');
  if (!box) return;
  box.innerHTML = cardPages(S.modelId, S.level, 2).join('');
}
function openCards() {
  S.cardsBack = S.screen === 'home' ? 'home' : S.screen;
  $('teacher-menu').hidden = true;
  showScreen('cards');
}

// ---------- gắn sự kiện ----------
function bindUI() {
  $('model-cards').addEventListener('click', ev => {
    const c = ev.target.closest('.card');
    if (c) openModel(c.dataset.id);
  });
  $('palette').addEventListener('click', ev => {
    const b = ev.target.closest('.blk');
    if (b) addBlock(b.dataset.op, b.dataset.port);
  });
  const stripEl = $('strip');
  stripEl.addEventListener('click', ev => {
    if (S.lpFired) { S.lpFired = false; return; }
    if (S.dragFired) { S.dragFired = false; return; }
    if (S.running) return;
    const d = ev.target.closest('.del');
    if (d) { removeBlock(Number(d.parentElement.dataset.uid)); return; }
    const be = ev.target.closest('.blk[data-uid]');
    if (!be) { S.active = 'main'; renderWork(); return; }
    const uid = Number(be.dataset.uid), b = findBlock(uid);
    if (!b) return;
    S.active = 'main';
    speak(SAY[b.op]);
    if (b.op === 'light' || b.op === 'eye') {
      S.sel = uid;
      renderWork();
      const fresh = document.querySelector('#strip .blk[data-uid="' + uid + '"]');
      openColorPop(b, fresh || be);
      return;
    }
    S.sel = S.sel === uid ? null : uid;
    renderWork();
  });
  // giữ 300 ms rồi kéo ngang để đổi chỗ (chạm nhanh vẫn chọn như cũ); giữ 600 ms ở cấp 3 để đổi n.
  function setupDrag(el, getList, setList) {
    let lpTimer = null, dragTimer = null, drag = null, dragReady = false;
    function endDrag(ev) {
      clearTimeout(dragTimer); dragTimer = null; dragReady = false;
      if (!drag) return;
      const d = drag; drag = null;
      if (d.el) { d.el.classList.remove('drag'); d.el.style.transform = ''; }
      el.classList.remove('drop-on');
      const r = el.getBoundingClientRect();
      const inside = ev.clientX >= r.left - 50 && ev.clientX <= r.right + 50 && ev.clientY >= r.top - 50 && ev.clientY <= r.bottom + 50;
      S.dragFired = true;
      const s = getList();
      if (!inside) { removeBlock(d.uid); return; }
      if (d.from >= 0 && d.from < s.length && d.to >= 0 && d.to < s.length && d.from !== d.to) {
        setList(moveBlock(s, d.from, d.to));
        clearFx(activeStage(), false);
      }
      renderWork();
    }
    el.addEventListener('pointerdown', ev => {
      S.lpFired = false; S.dragFired = false;
      clearTimeout(lpTimer); clearTimeout(dragTimer);
      if (S.running || ev.target.closest('.del') || ev.target.closest('.ev-head')) return;
      const be = ev.target.closest('.blk[data-uid]');
      if (!be) return;
      const list = getList();
      const uid = Number(be.dataset.uid);
      const idx = list.findIndex(b => b.uid === uid);
      if (idx < 0) return;
      if (S.level === 3) {
        const b = list[idx];
        if (b.op !== 'light' && b.op !== 'eye' && rangeOf(b.op)) lpTimer = setTimeout(() => { S.lpFired = true; dragReady = false; cycleN(b); }, 600);
      }
      const sx = ev.clientX, sy = ev.clientY;
      dragReady = false;
      dragTimer = setTimeout(() => { dragReady = true; tone(520, 0, 0.05, 'sine', 0.1); }, 300);
      function beginDrag() {
        dragReady = false;
        clearTimeout(lpTimer);
        drag = { uid, from: idx, el: be, to: idx };
        be.classList.add('drag');
        el.classList.add('drop-on');
      }
      function move(ev2) {
        const dist = Math.abs(ev2.clientX - sx) + Math.abs(ev2.clientY - sy);
        if (!drag) {
          if (dragReady && dist > 12) beginDrag();
          else if (!dragReady && dist > 14) { clearTimeout(dragTimer); dragTimer = null; clearTimeout(lpTimer); }
          if (!drag) return;
        }
        be.style.transform = 'translate(' + (ev2.clientX - sx) + 'px,' + (ev2.clientY - sy) + 'px)';
        let best = idx, bd = 1e9;
        getList().forEach((b, i) => {
          const e = el.querySelector('.blk[data-uid="' + b.uid + '"]');
          if (!e) return;
          const pr = e.getBoundingClientRect(), cx = pr.left + pr.width / 2, cy = pr.top + pr.height / 2;
          const dd = (ev2.clientX - cx) * (ev2.clientX - cx) + (ev2.clientY - cy) * (ev2.clientY - cy);
          if (dd < bd) { bd = dd; best = i; }
        });
        drag.to = best;
      }
      function up(ev2) {
        clearTimeout(dragTimer); dragTimer = null; clearTimeout(lpTimer); dragReady = false;
        document.removeEventListener('pointermove', move);
        document.removeEventListener('pointerup', up);
        document.removeEventListener('pointercancel', up);
        if (drag) endDrag(ev2);
      }
      document.addEventListener('pointermove', move);
      document.addEventListener('pointerup', up);
      document.addEventListener('pointercancel', up);
    });
    ['pointerup', 'pointercancel', 'pointerleave'].forEach(n => el.addEventListener(n, () => { clearTimeout(lpTimer); clearTimeout(dragTimer); dragReady = false; }));
  }
  setupDrag(stripEl, curStrip, arr => { S.strips[curKey()] = arr; });
  const evEl = $('strip-event');
  if (evEl) setupDrag(evEl, () => { const ev = evOf(S.modelId, 'C'); return ev ? ev.body : []; }, arr => { const ev = evOf(S.modelId, 'C'); if (ev) ev.body = arr; });
  if (evEl) evEl.addEventListener('click', ev => {
    if (S.lpFired) { S.lpFired = false; return; }
    if (S.dragFired) { S.dragFired = false; return; }
    const head = ev.target.closest('.ev-head');
    if (head) {
      S.active = 'event';
      simTouch(head.dataset.port);
      if (!S.running) renderWork();
      return;
    }
    if (S.running) return;
    const d = ev.target.closest('.del');
    if (d) { removeBlock(Number(d.parentElement.dataset.uid)); return; }
    const be = ev.target.closest('.blk[data-uid]');
    if (!be) { S.active = 'event'; renderWork(); return; }
    const uid = Number(be.dataset.uid), b = findEventBlock(uid);
    if (!b) return;
    S.active = 'event';
    speak(SAY[b.op]);
    S.sel = S.sel === uid ? null : uid;
    renderWork();
  });
  $('model-stage').addEventListener('click', ev => {
    const t = ev.target.closest('.fx-touch');
    if (t) { simTouch(t.dataset.port); return; }
    if (isEvModel(curModel()) && S.armed) simTouch('C');
  });

  $('btn-run').addEventListener('click', onRun);
  $('btn-stop').addEventListener('click', onStop);
  $('btn-home').addEventListener('click', () => showScreen('home'));
  $('btn-clear').addEventListener('click', () => {
    if (S.running) onStop();
    S.strips[curKey()] = [];
    S.sel = null;
    S.chDone = false;
    if (curModel().kind === 'car') resetCar(true);
    clearFx(activeStage(), false);
    tone(240, 0, 0.12, 'sine', 0.15);
    renderWork();
  });

  // menu giáo viên: chỉ mở khi nhấn giữ 1 giây
  const tb = $('btn-teacher');
  let holdT = null;
  tb.addEventListener('pointerdown', () => {
    tb.classList.add('holding');
    clearTimeout(holdT);
    holdT = setTimeout(() => { holdT = null; tb.classList.remove('holding'); openTeacher(); }, 1000);
  });
  ['pointerup', 'pointercancel', 'pointerleave'].forEach(n => tb.addEventListener(n, () => {
    clearTimeout(holdT);
    holdT = null;
    tb.classList.remove('holding');
  }));
  for (let i = 1; i <= 3; i++) $('level-' + i).addEventListener('click', () => setLevel(i));
  $('btn-connect').addEventListener('click', () => { connectTo($('addr').value); renderTeacherStatus(); });
  $('addr').addEventListener('keydown', ev => { if (ev.key === 'Enter') { connectTo($('addr').value); renderTeacherStatus(); } });
  $('btn-tm-net').addEventListener('click', () => { $('teacher-menu').hidden = true; netUI.open(false); });
  $('btn-challenge').addEventListener('click', () => startChallenge(0));
  if ($('btn-cards')) $('btn-cards').addEventListener('click', openCards);
  if ($('btn-cards-print')) $('btn-cards-print').addEventListener('click', () => window.print());
  if ($('btn-cards-back')) $('btn-cards-back').addEventListener('click', () => showScreen(S.cardsBack || 'home'));
  $('btn-tm-close').addEventListener('click', () => { $('teacher-menu').hidden = true; });
  $('teacher-menu').addEventListener('click', ev => { if (ev.target === $('teacher-menu')) $('teacher-menu').hidden = true; });
  document.addEventListener('click', ev => {
    if (!$('color-pop').hidden && !ev.target.closest('#color-pop')) $('color-pop').hidden = true;
  }, true);
  document.addEventListener('contextmenu', ev => ev.preventDefault());
  document.addEventListener('dragstart', ev => ev.preventDefault());
  window.addEventListener('resize', () => { $('color-pop').hidden = true; });
  if (window.speechSynthesis && window.speechSynthesis.addEventListener) window.speechSynthesis.addEventListener('voiceschanged', () => {});
}

// ---------- mở thẳng một màn bằng hash (xem thử / chụp ảnh): #home #car #model-dog #challenge-fan, thêm ,demo ----------
function demoStrip(id) {
  const u = () => ++S.uid;
  if (id === 'car') return [{ op: 'fwd' }, { op: 'fwd' }, { op: 'right' }, { op: 'fwd' }, { op: 'fwd' }].map(b => Object.assign({ uid: u() }, b));
  if (id === 'dog' || id === 'dog2') return [{ uid: u(), op: 'wave', port: 'A' }, { uid: u(), op: 'light', port: 'B', n: 1 }, { uid: u(), op: 'wave', port: 'A' },
    { uid: u(), op: 'repeat', n: 2, body: [{ uid: u(), op: 'wave', port: 'A' }] }];
  return [];
}
function demoHello(kind) {
  let s = reduce(S.link, { t: 'open' });
  if (kind === 'car') s = reduce(s, { t: 'hello', kind: 'car', name: 'Xe đỏ' });
  else if (kind === 'brain3') s = reduce(s, { t: 'hello', kind: 'brain', name: 'Cún', proto: [2, 3], ports: [{ p: 'A', shape: 'tri', dev: 'servo' }, { p: 'B', shape: 'star', dev: 'light' }, { p: 'C', shape: 'circle', dev: 'button' }] });
  else s = reduce(s, { t: 'hello', kind: 'brain', name: 'Cún', ports: [{ p: 'A', shape: 'tri', dev: 'servo' }, { p: 'B', shape: 'star', dev: 'light' }] });
  S.link = s;
}
function applyHash() {
  const parts = location.hash.replace('#', '').split(',').filter(Boolean);
  const head = parts[0] || 'home';
  const demo = parts.indexOf('demo') >= 0;
  if (!parts.length) { l2StartByLevel(); return; }
  if (head === 'levels') { showScreen('levels'); return; }
  if (head.indexOf('l2') === 0) { l2OpenFromHash(head, demo, parts); return; }
  if (head === 'car') {
    if (demo) { demoHello('car'); setLevel(2); S.strips.car = demoStrip('car'); }
    openModel('car');
  } else if (head.indexOf('model-') === 0) {
    const id = head.slice(6);
    if (allModels().some(m => m.id === id && m.kind === 'brain')) {
      if (demo) {
        demoHello(id === 'dog2' ? 'brain3' : 'brain');
        setLevel(2);
        S.strips[id] = (id === 'dog' || id === 'dog2') ? demoStrip(id) : [];
        if (id === 'dog2') S.evs.dog2 = [{ port: 'C', body: [{ uid: ++S.uid, op: 'wave', port: 'A' }, { uid: ++S.uid, op: 'wait' }] }];
      }
      openModel(id);
    }
  } else if (head.indexOf('cards') === 0) {
    const id = head.indexOf('-') > 0 ? head.slice(6) : 'dog2';
    if (allModels().some(m => m.id === id)) { S.modelId = id; openCards(); }
  } else if (head.indexOf('challenge') === 0) {
    const id = head.indexOf('-') > 0 ? head.slice(10) : 'dog';
    if (MODELS.some(m => m.id === id)) {
      S.modelId = id;
      if (demo) demoHello(id === 'car' ? 'car' : 'brain');
      startChallenge(0);
      if (demo) {
        const t0 = currentChallenge().target[0];
        S.strips.ch = [{ uid: ++S.uid, op: t0.op, port: t0.port }];
        renderWork();
      }
    }
  } else if (head === 'net') {
    netUI.open(demo, parts.indexOf('confirm') >= 0 ? 'confirm' : parts.indexOf('joined') >= 0 ? 'joined' : parts.indexOf('failed') >= 0 ? 'failed' : '');
  } else if (head === 'teacher') {
    openTeacher();
  } else if (demo) {
    demoHello('brain');
    renderHome();
    renderConn();
  }
}

function init() {
  const lv = Number(load('level', '1'));
  S.level = lv >= 1 && lv <= 3 ? lv : 1;
  S.addr = load('addr', '');
  netUI = installNetUI(S, {
    send,
    showScreen,
    useAddress: host => { S.addr = host; $('addr').value = host; store('addr', host); connectTo(host); }
  });
  buildGrid();
  bindUI();
  initL2();
  renderLevels();
  renderHome();
  renderConn();
  if (location.protocol === 'http:' || location.protocol === 'https:') connectTo(location.host);
  applyHash();
  // service worker chỉ đăng ký khi https/localhost; thiết bị phục vụ qua http nên bỏ qua êm
  if (window.isSecureContext && 'serviceWorker' in navigator && location.protocol !== 'file:') {
    fetch('sw.js', { method: 'HEAD' }).then(r => { if (r.ok) navigator.serviceWorker.register('sw.js'); }).catch(() => {});
  }
}
init();
