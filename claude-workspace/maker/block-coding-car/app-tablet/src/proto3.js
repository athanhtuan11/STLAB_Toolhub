// proto3.js - v3 protocol (touch events), mirror of PROTOCOL.md sections 10-11
// and protocol/make_golden_v3.py. Reuses the op tables from proto2.js so there
// is a single source for ranges, ports and devices.
import { OPS2, PORT_OPS, PORTS, DEV_OF } from './proto2.js';

const MAX_EVENTS = 2, MAX_BLOCKS = 12, MAX_BODY = 6;
const DEV_OF3 = Object.assign({}, DEV_OF, { when_touch: 'button' });
const own3 = (o, k) => Object.prototype.hasOwnProperty.call(o, k);

function fail(code) {
  const e = new Error(code);
  e.code = code;
  throw e;
}

export function expand3(doc) {
  try {
    if (!doc || typeof doc !== 'object' || Array.isArray(doc) || !own3(doc, 'prog')) return { ok: false, code: 'bad_json' };
    if (doc.v !== 3) return { ok: false, code: 'bad_version' };
    const prog = doc.prog;
    const on = own3(doc, 'on') ? doc.on : [];
    if (!Array.isArray(prog) || !Array.isArray(on)) return { ok: false, code: 'bad_json' };
    if (!prog.length && !on.length) return { ok: false, code: 'empty' };
    if (on.length > MAX_EVENTS) return { ok: false, code: 'too_many_events' };

    const ids = new Set();
    let count = 0;

    function takeId(blk) {
      const bid = blk.id;
      if (!Number.isInteger(bid) || bid < 0 || bid > 999) fail('bad_arg');
      if (ids.has(bid)) fail('dup_id');
      ids.add(bid);
      count++;
      return bid;
    }

    function check(blk, inside) {
      if (!blk || typeof blk !== 'object' || Array.isArray(blk)) fail('bad_json');
      const op = blk.op;
      if (!own3(OPS2, op)) fail('bad_op');
      const bid = takeId(blk);
      let port = '';
      if (PORT_OPS.includes(op)) {
        port = blk.port;
        if (!PORTS.includes(port)) fail('bad_port');
      }
      const rng = OPS2[op];
      let arg = 0;
      if (rng) {
        const lo = rng[0], hi = rng[1], dflt = rng[2];
        const n = own3(blk, 'n') ? blk.n : dflt;
        if (!Number.isInteger(n) || n < lo || n > hi) fail('bad_arg');
        arg = n;
      }
      if (op === 'repeat') {
        if (inside) fail('nested_repeat');
        const body = blk.body;
        if (!Array.isArray(body) || !body.length) fail('empty_repeat');
        if (body.length > MAX_BODY) fail('too_many_blocks');
        let out = [];
        for (const b of body) out = out.concat(check(b, true));
        const rep = [];
        for (let i = 0; i < arg; i++) rep.push.apply(rep, out);
        return rep;
      }
      return [[bid, op, port, arg]];
    }

    let main = [];
    for (const b of prog) main = main.concat(check(b, false));

    const chains = {};
    for (const ev of on) {
      if (!ev || typeof ev !== 'object' || Array.isArray(ev)) fail('bad_json');
      if (ev.op !== 'when_touch') fail('bad_event');
      takeId(ev);
      const port = ev.port;
      if (!PORTS.includes(port)) fail('bad_port');
      if (own3(chains, port)) fail('dup_event');
      const body = ev.body;
      if (!Array.isArray(body) || !body.length) fail('empty_event');
      if (body.length > MAX_BODY) fail('too_many_blocks');
      const steps = [];
      for (const b of body) steps.push.apply(steps, check(b, false));
      chains[port] = steps;
    }
    if (count > MAX_BLOCKS) fail('too_many_blocks');
    return { ok: true, main, on: chains };
  } catch (e) {
    if (e && e.code) return { ok: false, code: e.code };
    throw e;
  }
}

export function mismatches3(doc, res, ports) {
  const bad = [];
  const all = res.main.concat.apply(res.main, Object.keys(res.on).map(k => res.on[k]));
  for (const s of all) {
    const bid = s[0], op = s[1], port = s[2];
    if (own3(DEV_OF3, op) && ports[port] !== DEV_OF3[op] && !bad.includes(bid)) bad.push(bid);
  }
  const on = doc && Array.isArray(doc.on) ? doc.on : [];
  for (const ev of on) {
    if (ports[ev.port] !== 'button' && !bad.includes(ev.id)) bad.push(ev.id);
  }
  return bad;
}

