// edit4.js - thao tac chuong trinh v4 (thuan, khong DOM): them / xoa / doi cho / sua tham so, moi buoc kiem lai bang validate4.
// state = { prog: [khoi...], on: [when_*...] } - khoi la khoi giao thuc v4 (co id, tham so day du); ham tra ket qua moi, khong sua state cu.
import { validate4, defaults4 } from './proto4.js';

export const DEFAULT_PORTS4 = { A: 'none', B: 'none', C: 'none', D: 'none' };
const E4_WHEN = ['when_btn', 'when_touch'];
const E4_DEV = { motor_on: 'motor', motor_off: 'motor', servo: 'servo', light: 'light', wait_touch: 'button', when_touch: 'button' };

export function emptyState4() { return { prog: [], on: [] }; }
export function cloneState4(st) { return JSON.parse(JSON.stringify(st)); }
export function toDoc4(st) { return { v: 4, prog: st.prog, on: st.on }; }
export function fromDoc4(doc) {
  const n = defaults4(doc);
  return n ? { prog: n.prog, on: n.on } : null;
}
export function maxId4(st) {
  let m = -1;
  const walk = list => { for (const b of list) { if (b.id > m) m = b.id; if (b.body) walk(b.body); } };
  walk(st.prog); walk(st.on);
  return m;
}
export function countBlocks4(st) {
  let n = 0;
  const walk = list => { for (const b of list) { n++; if (b.body) walk(b.body); } };
  walk(st.prog); walk(st.on);
  return n;
}
// {block, list, index, root: 'prog'|'on', parent: khoi cha | null}
export function find4(st, id) {
  function search(list, parent, root) {
    for (let i = 0; i < list.length; i++) {
      if (list[i].id === id) return { block: list[i], list, index: i, parent, root };
      if (list[i].body) { const r = search(list[i].body, list[i], root); if (r) return r; }
    }
    return null;
  }
  return search(st.prog, null, 'prog') || search(st.on, null, 'on');
}
export function pickPort4(op, ports) {
  const want = E4_DEV[op];
  if (!want) return 'A';
  const p = ['A', 'B', 'C', 'D'].find(k => ports && ports[k] === want);
  if (p) return p;
  return { motor_on: 'A', motor_off: 'A', servo: 'B', light: 'B', wait_touch: 'C', when_touch: 'C' }[op];
}
// khoi moi voi mac dinh giao thuc (muc 13); opts: { dir: -1 (motor quay nguoc), ports }
export function newBlock4(op, id, opts) {
  const o = opts || {};
  const b = { id, op };
  const port = () => pickPort4(op, o.ports);
  switch (op) {
    case 'motor_on': Object.assign(b, { port: port(), dir: o.dir === -1 ? -1 : 1, speed: 50, secs: 1 }); break;
    case 'motor_off': case 'wait_touch': case 'when_touch': b.port = port(); break;
    case 'drive': Object.assign(b, { dir: 'fwd', secs: 1, speed: 50 }); break;
    case 'servo': Object.assign(b, { port: port(), angle: 90 }); break;
    case 'light': Object.assign(b, { port: port(), color: 0 }); break;
    case 'matrix': Object.assign(b, { img: '0101000000100011000101110', color: 3 }); break;
    case 'sound': Object.assign(b, { note: 0, secs: 0.5 }); break;
    case 'wait': b.secs = 1; break;
    case 'repeat': Object.assign(b, { n: 2, body: [] }); break;
    case 'wait_btn': case 'when_btn': b.btn = 'sel'; break;
    default: break;
  }
  if (op === 'when_touch' || op === 'when_btn' || op === 'repeat') b.body = b.body || [];
  return b;
}
// validate4 yeu cau repeat / when_* co body khong rong; khi dang soan cho phep body rong -> gan khoi tam de kiem
function withPlaceholders4(st) {
  const c = cloneState4(st);
  const fill = list => { for (const b of list) { if (b.body) { if (!b.body.length) b.body.push({ id: 100000 + b.id, op: 'wait', secs: 1 }); else fill(b.body); } } };
  fill(c.prog); fill(c.on);
  return c;
}
function check4(st, extra) {
  const v = validate4(toDoc4(withPlaceholders4(st)));
  if (!v.ok && v.err !== 'empty') return { ok: false, err: v.err };
  return Object.assign({ ok: true, state: st }, extra || {});
}
// them khoi: op; opts { ports, into: id repeat/when de them vao body, dir }
export function add4(st, op, opts) {
  const o = opts || {};
  const c = cloneState4(st);
  const id = maxId4(c) + 1;
  const b = newBlock4(op, id, o);
  if (E4_WHEN.includes(op)) c.on.push(b);
  else if (o.into !== undefined && o.into !== null) {
    const f = find4(c, o.into);
    if (f && f.block.body) f.block.body.push(b); else c.prog.push(b);
  } else c.prog.push(b);
  const r = check4(c, { id });
  return r;
}
export function remove4(st, id) {
  const c = cloneState4(st);
  const f = find4(c, id);
  if (!f) return { ok: false, err: 'not_found' };
  f.list.splice(f.index, 1);
  return check4(c);
}
// target: { before: id } | { into: id } (cuoi body cua repeat / when_*) | { end: true } (cuoi chuoi chinh)
export function move4(st, id, target) {
  const c = cloneState4(st);
  const f = find4(c, id);
  if (!f) return { ok: false, err: 'not_found' };
  if (E4_WHEN.includes(f.block.op)) return { ok: false, err: 'bad_event' };       // khoi su kien khong doi cho
  const b = f.block;
  const inside = x => !!find4({ prog: b.body || [], on: [] }, x);
  if (target.before === id || (target.before !== undefined && inside(target.before)) || (target.into !== undefined && (target.into === id || inside(target.into))))
    return { ok: false, err: 'bad_target' };
  f.list.splice(f.index, 1);
  if (target.before !== undefined) {
    const t = find4(c, target.before);
    if (!t) return { ok: false, err: 'not_found' };
    if (t.root === 'on' && !t.parent) return { ok: false, err: 'bad_target' };
    t.list.splice(t.index, 0, b);
  } else if (target.into !== undefined) {
    const t = find4(c, target.into);
    if (!t || !t.block.body) return { ok: false, err: 'bad_target' };
    t.block.body.push(b);
  } else c.prog.push(b);
  return check4(c);
}
export function setParam4(st, id, key, val) {
  const c = cloneState4(st);
  const f = find4(c, id);
  if (!f) return { ok: false, err: 'not_found' };
  f.block[key] = val;
  return check4(c);
}
// cac cong sai: id khoi dung cong sai loai (hop le ca khi body rong)
export function blockOps4(st) {
  const s = new Set();
  const walk = list => { for (const b of list) { s.add(b.op); if (b.body) walk(b.body); } };
  walk(st.prog); walk(st.on);
  return s;
}
