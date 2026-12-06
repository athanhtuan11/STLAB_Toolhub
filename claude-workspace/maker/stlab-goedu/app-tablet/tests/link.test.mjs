// Gate (KHONG SUA): src/link.js - trang thai ket noi bo nao/xe (PROTOCOL muc 4 + 9), khong DOM.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { initialState, reduce, msgRun, msgStop, msgHello } from '../src/link.js';

test('trang thai dau', () => assert.deepEqual(initialState(), { conn: 'off', hello: null, ports: [], running: false, stepId: null, err: null }));
test('hello car mac dinh kind', () => {
  let s = reduce(initialState(), { t: 'open' }); assert.equal(s.conn, 'connecting');
  s = reduce(s, { t: 'hello', name: 'robot-do', busy: false });
  assert.equal(s.conn, 'on'); assert.equal(s.hello.kind, 'car'); assert.deepEqual(s.ports, []);
});
test('hello brain + cap nhat ports', () => {
  const p1 = [{ p: 'A', shape: 'tri', dev: 'servo' }];
  let s = reduce(initialState(), { t: 'hello', kind: 'brain', name: 'nao-xanh', ports: p1, busy: false });
  assert.deepEqual(s.ports, p1);
  const p2 = [{ p: 'A', shape: 'tri', dev: 'none' }, { p: 'B', shape: 'star', dev: 'light' }];
  s = reduce(s, { t: 'ports', ports: p2 }); assert.deepEqual(s.ports, p2); assert.deepEqual(s.hello.ports, p2);
});
test('chay - buoc - xong / dung / loi / mat ket noi', () => {
  let s = reduce(initialState(), { t: 'hello', kind: 'brain', ports: [] });
  s = reduce(s, { t: 'started', n: 3 }); assert.equal(s.running, true);
  s = reduce(s, { t: 'step', i: 0, id: 4 }); assert.equal(s.stepId, 4);
  const d = reduce(s, { t: 'done' }); assert.equal(d.running, false); assert.equal(d.stepId, null);
  const st = reduce(s, { t: 'stopped', why: 'button' }); assert.equal(st.running, false);
  const e = reduce(s, { t: 'err', code: 'port_mismatch', msg: 'Cổng A' }); assert.deepEqual(e.err, { code: 'port_mismatch', msg: 'Cổng A' }); assert.equal(e.running, false);
  const c = reduce(s, { t: 'close' }); assert.equal(c.conn, 'off'); assert.equal(c.running, false);
  assert.equal(reduce(s, { t: 'la-hoac' }), s, 'thong diep la -> giu nguyen trang thai');
});
test('thong diep gui', () => {
  assert.deepEqual(JSON.parse(msgHello()), { t: 'hello' });
  assert.deepEqual(JSON.parse(msgStop()), { t: 'stop' });
  const doc = { v: 2, prog: [{ id: 0, op: 'wait' }] };
  assert.deepEqual(JSON.parse(msgRun(doc)), { t: 'run', v: 2, prog: doc.prog });
});
