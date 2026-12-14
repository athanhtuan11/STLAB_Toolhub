// proto4.js - giao thuc v4 (hub chung), gương cua PROTOCOL.md muc 12-14 va protocol/make_golden_v4.py.
// validate4(doc) -> {ok:true} | {ok:false, err}; defaults4(doc) -> doc dien mac dinh | null;
// expand4(doc) -> [[id, op, ms], ...] | null; mismatches4(doc, ports) -> [id sai cong].
const P4_PORTS = ['A', 'B', 'C', 'D'];
const P4_MAX_BODY = 10, P4_MAX_EVENTS = 3, P4_MAX_BLOCKS = 40, P4_MAX_DEPTH = 2, P4_EPS = 1e-9;
const P4_DRIVE_DIRS = ['fwd', 'back', 'left', 'right'];
const P4_SOUND_SECS = [0.25, 0.5, 1, 2];
const P4_OPS = ['motor_on', 'motor_off', 'drive', 'servo', 'light', 'matrix', 'matrix_off', 'sound', 'wait', 'repeat', 'wait_touch', 'wait_btn'];
const P4_WHEN = ['when_btn', 'when_touch'];
const P4_DEV_OF = { motor_on: 'motor', motor_off: 'motor', servo: 'servo', light: 'light', wait_touch: 'button', when_touch: 'button' };

const p4has = (o, k) => Object.prototype.hasOwnProperty.call(o, k);
const p4obj = o => !!o && typeof o === 'object' && !Array.isArray(o);
const p4num = v => typeof v === 'number' && isFinite(v);
const p4int = v => p4num(v) && Number.isInteger(v);
const p4get = (b, k, d) => (p4has(b, k) ? b[k] : d);

function p4fail(code) {
  const e = new Error(code);
  e.code = code;
  throw e;
}
function p4step(v, lo, hi, step) {
  if (!p4num(v)) return false;
  if (v < lo - P4_EPS || v > hi + P4_EPS) return false;
  const k = (v - lo) / step;
  return Math.abs(k - Math.round(k)) < P4_EPS;
}
function p4numParam(b, key, d, lo, hi, step) {
  const v = p4get(b, key, d);
  if (!p4step(v, lo, hi, step)) p4fail('bad_arg');
  return v;
}
function p4secs(b, d, allowZero) {
  const v = p4get(b, 'secs', d);
  if (allowZero && p4num(v) && Math.abs(v) < P4_EPS) return 0;
  if (!p4step(v, 0.5, 10, 0.5)) p4fail('bad_arg');
  return v;
}
function p4port(b) {
  const p = b.port;
  if (typeof p !== 'string' || !P4_PORTS.includes(p)) p4fail('bad_port');
  return p;
}
function p4params(op, b) {
  switch (op) {
    case 'motor_on': {
      const port = p4port(b);
      const dir = p4get(b, 'dir', 1);
      if (!p4num(dir) || (dir !== 1 && dir !== -1)) p4fail('bad_arg');
      const speed = p4numParam(b, 'speed', 50, 10, 100, 10);
      const secs = p4secs(b, 1, true);
      return { port, dir, speed, secs };
    }
    case 'motor_off': case 'wait_touch': return { port: p4port(b) };
    case 'drive': {
      const dir = p4get(b, 'dir', 'fwd');
      if (typeof dir !== 'string' || !P4_DRIVE_DIRS.includes(dir)) p4fail('bad_arg');
      const secs = p4secs(b, 1, false);
      const speed = p4numParam(b, 'speed', 50, 10, 100, 10);
      return { dir, secs, speed };
    }
    case 'servo': {
      const port = p4port(b);
      return { port, angle: p4numParam(b, 'angle', 90, 0, 180, 10) };
    }
    case 'light': {
      const port = p4port(b);
      const c = p4get(b, 'color', 0);
      if (!p4int(c) || c < 0 || c > 5) p4fail('bad_arg');
      return { port, color: c };
    }
    case 'matrix': {
      const img = p4get(b, 'img', '0'.repeat(25));
      if (typeof img !== 'string' || !/^[01]{25}$/.test(img)) p4fail('bad_arg');
      const c = p4get(b, 'color', 3);
      if (!p4int(c) || c < 0 || c > 4) p4fail('bad_arg');
      return { img, color: c };
    }
    case 'matrix_off': return {};
    case 'sound': {
      const n = p4get(b, 'note', 0);
      if (!p4int(n) || n < 0 || n > 14) p4fail('bad_arg');
      const s = p4get(b, 'secs', 0.5);
      if (!p4num(s) || !P4_SOUND_SECS.some(x => Math.abs(s - x) < P4_EPS)) p4fail('bad_arg');
      return { note: n, secs: s };
    }
    case 'wait': return { secs: p4secs(b, 1, false) };
    case 'wait_btn': {
      if (p4get(b, 'btn', 'sel') !== 'sel') p4fail('bad_arg');
      return { btn: 'sel' };
    }
    default: return p4fail('bad_op');
  }
}

function p4run(doc) {
  if (!p4obj(doc)) p4fail('bad_json');
  if (doc.v !== 4) p4fail('bad_version');
  if (!p4has(doc, 'prog') || !Array.isArray(doc.prog)) p4fail('bad_json');
  const prog = doc.prog;
  const on = p4has(doc, 'on') ? doc.on : [];
  if (!Array.isArray(on)) p4fail('bad_json');
  if (!prog.length && !on.length) p4fail('empty');
  if (on.length > P4_MAX_EVENTS) p4fail('too_many_events');
  const ids = new Set();
  let count = 0;

  function takeId(b) {
    const id = b.id;
    if (!p4int(id) || id < 0) p4fail('bad_arg');
    if (ids.has(id)) p4fail('dup_id');
    ids.add(id);
    count++;
    return id;
  }
  function check(b, depth) {
    if (!p4obj(b)) p4fail('bad_json');
    const op = b.op;
    if (typeof op !== 'string' || !P4_OPS.includes(op)) p4fail('bad_op');
    const id = takeId(b);
    const out = { id, op };
    if (op === 'repeat') {
      const n = p4get(b, 'n', 2);
      if (!p4int(n) || !(n === 0 || (n >= 2 && n <= 10))) p4fail('bad_arg');
      if (depth + 1 > P4_MAX_DEPTH) p4fail('too_deep');
      const body = b.body;
      if (!Array.isArray(body) || !body.length) p4fail('empty');
      if (body.length > P4_MAX_BODY) p4fail('too_many_blocks');
      out.n = n;
      out.body = body.map(x => check(x, depth + 1));
      return out;
    }
    return Object.assign(out, p4params(op, b));
  }

  const main = prog.map(b => check(b, 0));
  const chains = [];
  const seen = new Set();
  for (const ev of on) {
    if (!p4obj(ev)) p4fail('bad_json');
    const op = ev.op;
    if (typeof op !== 'string' || (!P4_WHEN.includes(op) && !P4_OPS.includes(op))) p4fail('bad_op');
    if (!P4_WHEN.includes(op)) p4fail('bad_event');
    const id = takeId(ev);
    let key, extra;
    if (op === 'when_touch') { const port = p4port(ev); key = 'touch:' + port; extra = { port }; }
    else {
      if (p4get(ev, 'btn', 'sel') !== 'sel') p4fail('bad_arg');
      key = 'btn:sel'; extra = { btn: 'sel' };
    }
    if (seen.has(key)) p4fail('dup_event');
    seen.add(key);
    const body = ev.body;
    if (!Array.isArray(body) || !body.length) p4fail('empty_event');
    if (body.length > P4_MAX_BODY) p4fail('too_many_blocks');
    chains.push(Object.assign({ id, op }, extra, { body: body.map(x => check(x, 0)) }));
  }
  if (count > P4_MAX_BLOCKS) p4fail('too_many_blocks');
  return { v: 4, prog: main, on: chains };
}

export function validate4(doc) {
  try { p4run(doc); } catch (e) { if (e && e.code) return { ok: false, err: e.code }; throw e; }
  return { ok: true };
}
export function defaults4(doc) {
  try { return p4run(doc); } catch (e) { if (e && e.code) return null; throw e; }
}
export function duration4(b) {
  const op = b.op;
  if (op === 'motor_on' || op === 'drive' || op === 'sound' || op === 'wait') return Math.round(b.secs * 1000);
  if (op === 'servo') return 500;
  if (op === 'light') return 300;
  if (op === 'matrix') return 200;
  return 0;
}
export function expand4(doc) {
  const norm = defaults4(doc);
  if (!norm) return null;
  function walk(blks) {
    let out = [];
    for (const b of blks) {
      if (b.op === 'wait_touch' || b.op === 'wait_btn') return null;
      if (b.op === 'repeat') {
        if (b.n === 0) return null;
        const sub = walk(b.body);
        if (!sub) return null;
        for (let i = 0; i < b.n; i++) out = out.concat(sub);
      } else out.push([b.id, b.op, duration4(b)]);
    }
    return out;
  }
  return walk(norm.prog);
}
export function mismatches4(doc, ports) {
  const norm = defaults4(doc);
  const bad = [];
  if (!norm) return bad;
  const flag = id => { if (!bad.includes(id)) bad.push(id); };
  function walk(blks) {
    for (const b of blks) {
      const op = b.op;
      if (op === 'repeat' || P4_WHEN.includes(op)) {
        if (op === 'when_touch' && ports[b.port] !== 'button') flag(b.id);
        walk(b.body);
      } else if (op === 'drive') {
        if (ports.A !== 'motor' || ports.B !== 'motor') flag(b.id);
      } else if (p4has(P4_DEV_OF, op) && ports[b.port] !== P4_DEV_OF[op]) flag(b.id);
    }
  }
  walk(norm.prog);
  walk(norm.on);
  return bad;
}
