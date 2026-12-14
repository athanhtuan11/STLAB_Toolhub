import { defaults4, validate4 } from './proto4.js';
// sim4.js - mo phong hub v4 thuan (khong DOM), thong dich cay theo PROTOCOL.md muc 14.
// const sim = createSim(doc, onMsg?)  (doc phai hop le v4, neu khong -> throw Error(ma))
// sim.start() · sim.tick(ms) · sim.stop() · sim.touch(port) · sim.press('sel')
// sim.state = { running, armed, now, matrix:{img,color}|null, motors:{A:{dir,speed}|null,..}, servos:{A:90,..}, lights:{A:color|null,..},
//               note:{note,secs,until}|null, stepId, waiting:[...] }
// sim.log = [[t_ms, id, op], ...] (moi khoi bat dau). onMsg nhan {t:'started'|'step'|'note'|'event'|'done'|'stopped', ...} nhu giao thuc.
const SIM_IDLE_MS = 300000;   // armed toi da 5 phut khong su kien (TODO chinh khi co hub that)
const SIM_MIN_LOOP_MS = 10;   // vong lap mai mai khong ton thoi gian: moi vong toi thieu 10 ms (TODO theo firmware)
const SIM_PORTS = ['A', 'B', 'C', 'D'];

export function createSim(doc, onMsg) {
  const norm = defaults4(doc);
  if (!norm) throw new Error(validate4(doc).err);
  const st = {
    running: false, armed: false, busy: false, now: 0, matrix: null, motors: {}, servos: {}, lights: {}, note: null, stepId: null, waiting: []
  };
  const log = [];
  let chains = [];          // { name, gen, wakeAt, wait: null|{kind,port}, done }
  let lastActivity = 0;
  const emit = m => { if (onMsg) onMsg(m); };

  function resetOutputs(hard) {
    st.motors = {}; st.note = null;
    if (hard) { st.matrix = null; st.lights = {}; }
    for (const p of SIM_PORTS) { st.motors[p] = null; if (hard) st.lights[p] = null; if (st.servos[p] === undefined) st.servos[p] = 90; }
  }
  resetOutputs(true);

  function setMotor(p, dir, speed) { const cmd = { dir, speed }; st.motors[p] = cmd; return cmd; }
  function release(p, cmd) { if (st.motors[p] === cmd) st.motors[p] = null; }

  function* runBlocks(blks, chain) {
    for (const b of blks) yield* runBlock(b, chain);
  }
  function* runBlock(b, chain) {
    if (b.op === 'repeat') {
      if (b.n === 0) {
        for (;;) {
          const t0 = st.now;
          yield* runBlocks(b.body, chain);
          if (st.now === t0) yield { ms: SIM_MIN_LOOP_MS };
        }
      }
      for (let i = 0; i < b.n; i++) yield* runBlocks(b.body, chain);
      return;
    }
    st.stepId = b.id;
    chain.cur = b.id;
    log.push([st.now, b.id, b.op]);
    emit({ t: 'step', id: b.id });
    switch (b.op) {
      case 'motor_on': {
        const cmd = setMotor(b.port, b.dir, b.speed);
        if (b.secs > 0) { yield { ms: b.secs * 1000 }; release(b.port, cmd); }
        return;
      }
      case 'motor_off': st.motors[b.port] = null; return;
      case 'drive': {
        const d = { fwd: [1, 1], back: [-1, -1], left: [-1, 1], right: [1, -1] }[b.dir];
        const ca = setMotor('A', d[0], b.speed), cb = setMotor('B', d[1], b.speed);
        yield { ms: b.secs * 1000 };
        release('A', ca); release('B', cb);
        return;
      }
      case 'servo': st.servos[b.port] = b.angle; yield { ms: 500 }; return;
      case 'light': st.lights[b.port] = b.color === 5 ? null : b.color; yield { ms: 300 }; return;
      case 'matrix': st.matrix = { img: b.img, color: b.color }; yield { ms: 200 }; return;
      case 'matrix_off': st.matrix = null; return;
      case 'sound': {
        const ms = b.secs * 1000;
        st.note = { note: b.note, secs: b.secs, until: st.now + ms };
        emit({ t: 'note', note: b.note, secs: b.secs });
        yield { ms };
        st.note = null;
        return;
      }
      case 'wait': yield { ms: b.secs * 1000 }; return;
      case 'wait_touch': yield { kind: 'touch', port: b.port }; return;
      case 'wait_btn': yield { kind: 'btn', port: 'sel' }; return;
      default: return;
    }
  }

  function addChain(name, blocks) {
    const chain = { name, wakeAt: st.now, wait: null, done: false, cur: null, gen: null };
    chain.gen = runBlocks(blocks, chain);
    chains.push(chain);
    return chain;
  }
  const busy = () => chains.some(c => !c.done);
  function syncWaiting() {
    st.waiting = chains.filter(c => !c.done && c.wait).map(c => c.wait.kind + ':' + c.wait.port);
    st.busy = chains.some(c => !c.done);
  }

  // chay chuoi toi khi gap cho cho
  function advance(c) {
    for (let guard = 0; guard < 100000; guard++) {
      const r = c.gen.next();
      if (r.done) { c.done = true; c.wait = null; return; }
      const w = r.value;
      if (w.ms !== undefined) { c.wakeAt = st.now + w.ms; c.wait = null; if (w.ms > 0) return; continue; }
      c.wait = w; c.wakeAt = Infinity;
      return;
    }
    throw new Error('vong lap vo han khong ton thoi gian');
  }
  function finishChain(c) {
    if (c.name === 'main') {
      // het prog: con chuoi su kien -> armed; khong thi dung het motor
      if (norm.on.length) { st.armed = true; lastActivity = st.now; }
      else { resetOutputs(false); st.running = false; st.stepId = null; emit({ t: 'done', armed: false }); return; }
      st.stepId = null;
      emit({ t: 'done', armed: true });
    } else {
      st.stepId = null;
      lastActivity = st.now;
      emit({ t: 'done', chain: c.name, armed: true });
    }
  }
  function pump() {
    for (let guard = 0; guard < 100000; guard++) {
      const ready = chains.find(x => !x.done && !x.wait && x.wakeAt <= st.now);
      if (!ready) break;
      advance(ready);
      if (ready.done) finishChain(ready);
    }
    chains = chains.filter(x => !x.done);
    syncWaiting();
  }

  const sim = {
    state: st, log,
    start() {
      sim.stop(true);
      st.running = true; st.armed = false; lastActivity = st.now;
      emit({ t: 'started' });
      addChain('main', norm.prog);
      pump();
    },
    stop(silent) {
      const was = st.running || st.armed || busy();
      chains = [];
      resetOutputs(true);
      st.running = false; st.armed = false; st.stepId = null; st.waiting = [];
      if (was && !silent) emit({ t: 'stopped' });
    },
    tick(ms) {
      const target = st.now + ms;
      for (let guard = 0; guard < 200000; guard++) {
        pump();
        const live = chains.filter(c => !c.done && !c.wait);
        let next = Infinity;
        for (const c of live) next = Math.min(next, c.wakeAt);
        if (st.armed && !busy()) next = Math.min(next, lastActivity + SIM_IDLE_MS);
        if (next > target) { st.now = target; break; }
        st.now = Math.max(st.now, next);
        if (st.armed && !busy() && st.now >= lastActivity + SIM_IDLE_MS) {
          const w = st.now; sim.stop(true); st.now = w; emit({ t: 'stopped', why: 'idle' }); return;
        }
      }
      if (st.note && st.now >= st.note.until) st.note = null;
      pump();
    },
    // su kien: tra {run} nhu thong diep event cua hub; consumed = da giai phong wait_touch / wait_btn
    touch(port) { return dispatch('touch', port); },
    press(btn) { return dispatch('btn', btn || 'sel'); }
  };

  function dispatch(kind, key) {
    if (!st.running && !st.armed) return { run: false, consumed: false };
    let consumed = false;
    for (const c of chains) {
      if (!c.done && c.wait && c.wait.kind === kind && c.wait.port === key) { c.wait = null; c.wakeAt = st.now; consumed = true; }
    }
    let run = false;
    if (consumed) { lastActivity = st.now; }
    else if (!busy()) {
      const ev = norm.on.find(e => (kind === 'touch' ? e.op === 'when_touch' && e.port === key : e.op === 'when_btn'));
      if (ev) { run = true; lastActivity = st.now; addChain(kind + ':' + key, ev.body); }
    }
    emit(kind === 'touch' ? { t: 'event', ev: 'touch', port: key, run } : { t: 'event', ev: 'btn', btn: key, run });
    pump();
    return { run, consumed };
  }
  return sim;
}
