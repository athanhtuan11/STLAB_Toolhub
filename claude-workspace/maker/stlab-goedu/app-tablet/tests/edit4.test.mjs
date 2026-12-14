// Gate v4 (Claude 2026-12-14, KHONG SUA): thao tac soan chuong trinh (them / xoa / doi cho / sua) luon giu chuong trinh hop le v4.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { emptyState4, add4, remove4, move4, setParam4, find4, toDoc4, fromDoc4, countBlocks4, newBlock4 } from '../src/edit4.js';
import { validate4 } from '../src/proto4.js';

const PORTS = { A: 'motor', B: 'servo', C: 'button', D: 'light' };
const add = (st, op, o) => { const r = add4(st, op, Object.assign({ ports: PORTS }, o)); assert.equal(r.ok, true, op + ' ' + r.err); return r; };

test('them khoi: chon cong theo thiet bi dang cam, mac dinh giao thuc', () => {
  let r = add(emptyState4(), 'motor_on'); assert.equal(r.state.prog[0].port, 'A');
  r = add(r.state, 'servo'); assert.equal(r.state.prog[1].port, 'B');
  r = add(r.state, 'light'); assert.equal(r.state.prog[2].port, 'D');
  r = add(r.state, 'wait_touch'); assert.equal(r.state.prog[3].port, 'C');
  assert.deepEqual(r.state.prog[0], { id: 0, op: 'motor_on', port: 'A', dir: 1, speed: 50, secs: 1 });
  assert.equal(validate4(toDoc4(r.state)).ok, true);
});
test('them vao repeat (into), repeat long toi da 2 muc', () => {
  let r = add(emptyState4(), 'repeat'); const rid = r.id;
  r = add(r.state, 'sound', { into: rid });
  r = add(r.state, 'repeat', { into: rid }); const r2 = r.id;
  r = add(r.state, 'wait', { into: r2 });
  assert.equal(find4(r.state, r2).parent.id, rid);
});
test('muc 3 -> too_deep, bi tu choi', () => {
  let r = add(emptyState4(), 'repeat'); const a = r.id;
  r = add(r.state, 'repeat', { into: a }); const b = r.id;
  r = add(r.state, 'wait', { into: b });
  const bad = add4(r.state, 'repeat', { ports: PORTS, into: b });
  assert.deepEqual([bad.ok, bad.err], [false, 'too_deep']);
});
test('khoi su kien: toi da 3, trung -> dup_event', () => {
  let r = add(emptyState4(), 'when_btn');
  const dup = add4(r.state, 'when_btn', { ports: PORTS });
  assert.deepEqual([dup.ok, dup.err], [false, 'dup_event']);
  r = add(r.state, 'when_touch'); assert.equal(r.state.on[1].port, 'C');
  assert.equal(add4(r.state, 'when_touch', { ports: PORTS }).err, 'dup_event');
  assert.equal(r.state.on.length, 2);
});
test('quá 40 khối -> too_many_blocks', () => {
  let st = emptyState4();
  for (let i = 0; i < 40; i++) st = add(st, 'wait').state;
  assert.equal(countBlocks4(st), 40);
  assert.equal(add4(st, 'wait', { ports: PORTS }).err, 'too_many_blocks');
});
test('xoa khoi, xoa repeat xoa luon khoi con', () => {
  let r = add(emptyState4(), 'repeat'); const rid = r.id;
  r = add(r.state, 'wait', { into: rid });
  r = add(r.state, 'servo');
  const d = remove4(r.state, rid);
  assert.equal(d.ok, true); assert.equal(countBlocks4(d.state), 1);
  assert.equal(remove4(r.state, 999).err, 'not_found');
});
test('doi cho: before / into / end; khong tha vao chinh no', () => {
  let r = add(emptyState4(), 'wait'); const w = r.id;
  r = add(r.state, 'repeat'); const rep = r.id;
  r = add(r.state, 'servo'); const sv = r.id;
  let m = move4(r.state, sv, { before: w });
  assert.deepEqual(m.state.prog.map(b => b.id), [sv, w, rep]);
  m = move4(r.state, w, { into: rep });
  assert.equal(m.state.prog.length, 2); assert.equal(find4(m.state, w).parent.id, rep);
  assert.equal(move4(r.state, rep, { into: rep }).err, 'bad_target');
  m = move4(m.state, w, { end: true });
  assert.equal(m.state.prog.at(-1).id, w);
});
test('khong cho keo khoi su kien, khong tha truoc khoi su kien', () => {
  let r = add(emptyState4(), 'when_btn'); const ev = r.id;
  r = add(r.state, 'wait'); const w = r.id;
  assert.equal(move4(r.state, ev, { end: true }).ok, false);
  assert.equal(move4(r.state, w, { before: ev }).ok, false);
});
test('sua tham so hop le / bi tu choi', () => {
  let r = add(emptyState4(), 'motor_on');
  let s = setParam4(r.state, 0, 'speed', 80); assert.equal(s.state.prog[0].speed, 80);
  assert.equal(setParam4(r.state, 0, 'speed', 85).err, 'bad_arg');
  r = add(r.state, 'when_touch');
  r = add(r.state, 'when_btn');
  assert.equal(setParam4(r.state, r.state.on[0].id, 'port', 'C').ok, true);
});
test('fromDoc/toDoc khu hoi, khoi rong khi soan van chap nhan', () => {
  const st = fromDoc4({ v: 4, prog: [{ id: 3, op: 'wait' }], on: [] });
  assert.equal(st.prog[0].secs, 1);
  assert.equal(fromDoc4({ v: 3 }), null);
  const e = add(emptyState4(), 'repeat');        // body rong tam thoi duoc phep
  assert.equal(e.state.prog[0].body.length, 0);
  assert.equal(newBlock4('motor_on', 5, { dir: -1 }).dir, -1);
});
