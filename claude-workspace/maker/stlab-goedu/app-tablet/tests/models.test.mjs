// Gate (KHONG SUA): src/models.js - danh muc mo hinh (m1), bang khoi theo cap, dung chuong trinh v2, trang thai ket noi, thu thach (m4).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { MODELS, palette, buildDoc2, canAdd2, countBlocks2, modelStatus, CHALLENGES, checkChallenge, LEVEL_MAX } from '../src/models.js';
import { expand2, mismatches } from '../src/proto2.js';

const byId = Object.fromEntries(MODELS.map(m => [m.id, m]));
const ops = (id, lv) => palette(id, lv).map(b => b.op + (b.port ? ':' + b.port : '')).sort();

test('4 mo hinh dung thu tu m1', () => {
  assert.deepEqual(MODELS.map(m => m.id), ['car', 'car2', 'dog', 'fan']);
  assert.deepEqual(MODELS.map(m => m.name), ['Xe lập trình', 'Xe lắp ghép', 'Cún vẫy đuôi', 'Quạt và đèn']);
  assert.equal(byId.car.kind, 'car'); assert.equal(byId.car.ports, null);
  assert.deepEqual(byId.car2.ports, { A: 'motor', B: 'motor' });
  assert.deepEqual(byId.dog.ports, { A: 'servo', B: 'light' });
  assert.deepEqual(byId.fan.ports, { A: 'motor', B: 'light' });
  for (const m of MODELS) { assert.match(m.img, /^model-(car|car2|dog|fan)\.jpg$/); if (m.id !== 'car') assert.equal(m.kind, 'brain'); }
});
test('gioi han khoi theo cap', () => assert.deepEqual(LEVEL_MAX, { 1: 8, 2: 8, 3: 12 }));
test('bang khoi xe lap trinh (v1)', () => {
  assert.deepEqual(ops('car', 1), ['back', 'fwd', 'left', 'right']);
  assert.deepEqual(ops('car', 2), ['back', 'eye', 'fwd', 'left', 'repeat', 'right', 'sound']);
  assert.deepEqual(ops('car', 3), ops('car', 2));
});
test('bang khoi bo nao (v2) theo cong', () => {
  assert.deepEqual(ops('dog', 1), ['light:B', 'wait', 'wave:A']);
  assert.deepEqual(ops('dog', 2), ['light:B', 'repeat', 'wait', 'wave:A']);
  assert.deepEqual(ops('fan', 1), ['light:B', 'spin:A', 'wait']);
  assert.deepEqual(ops('car2', 1), ['back', 'fwd', 'left', 'right']);
  assert.deepEqual(ops('car2', 2), ['back', 'fwd', 'left', 'repeat', 'right', 'wait']);
  for (const id of ['dog', 'fan', 'car2']) assert.deepEqual(ops(id, 3), ops(id, 2));
});
test('buildDoc2: id duyet truoc, port chi cho khoi co cong, khong n cho left/right', () => {
  const strip = [{ op: 'wave', port: 'A' }, { op: 'repeat', n: 3, body: [{ op: 'light', port: 'B', n: 2 }, { op: 'wait' }] }, { op: 'left', n: 2 }, { op: 'fwd', port: 'A', n: 2 }];
  const doc = buildDoc2(strip);
  assert.deepEqual(doc, { v: 2, prog: [
    { id: 0, op: 'wave', port: 'A' },
    { id: 1, op: 'repeat', n: 3, body: [{ id: 2, op: 'light', port: 'B', n: 2 }, { id: 3, op: 'wait' }] },
    { id: 4, op: 'left' }, { id: 5, op: 'fwd', n: 2 }] });
  assert.equal(expand2(doc).ok, true);
  assert.equal(countBlocks2(strip), 6);
  assert.deepEqual(strip[2], { op: 'left', n: 2 }, 'khong sua dau vao');
});
test('canAdd2', () => {
  const w = { op: 'wave', port: 'A' };
  assert.equal(canAdd2([], w, 'dog', 1), true);
  assert.equal(canAdd2([], { op: 'repeat' }, 'dog', 1), false, 'repeat chua co o cap 1');
  assert.equal(canAdd2([], { op: 'spin', port: 'A' }, 'dog', 2), false, 'khoi khong thuoc mo hinh');
  assert.equal(canAdd2([], { op: 'wave', port: 'B' }, 'dog', 2), false, 'sai cong');
  assert.equal(canAdd2(Array(8).fill(w), w, 'dog', 2), false, 'cap 2 toi da 8');
  assert.equal(canAdd2(Array(8).fill(w), w, 'dog', 3), true);
  assert.equal(canAdd2(Array(12).fill(w), w, 'dog', 3), false);
  const rep = { op: 'repeat', n: 2, body: Array(6).fill(w) };
  assert.equal(canAdd2([rep], w, 'dog', 3, true), false, 'body toi da 6');
  assert.equal(canAdd2([{ op: 'repeat', n: 2, body: [w] }], { op: 'repeat' }, 'dog', 3, true), false, 'khong long repeat');
  assert.equal(canAdd2([], { op: 'fwd' }, 'car', 1), true);
  assert.equal(canAdd2([], { op: 'wait' }, 'car', 2), false, 'xe v1 khong co wait');
});
test('modelStatus', () => {
  assert.deepEqual(modelStatus(byId.dog, null), { state: 'off', missing: [] });
  assert.deepEqual(modelStatus(byId.car, { t: 'hello', name: 'robot-do' }), { state: 'ready', missing: [] });
  assert.deepEqual(modelStatus(byId.car, { kind: 'brain', ports: [] }), { state: 'wrong', missing: [] });
  const ports = [{ p: 'A', shape: 'tri', dev: 'servo' }, { p: 'B', shape: 'star', dev: 'none' }];
  assert.deepEqual(modelStatus(byId.dog, { kind: 'brain', ports }), { state: 'wrong', missing: ['B'] });
  ports[1].dev = 'light';
  assert.deepEqual(modelStatus(byId.dog, { kind: 'brain', ports }), { state: 'ready', missing: [] });
  assert.deepEqual(modelStatus(byId.fan, { kind: 'brain', ports }), { state: 'wrong', missing: ['A'] });
  assert.deepEqual(modelStatus(byId.dog, { kind: 'car' }), { state: 'wrong', missing: [] });
});
test('thu thach m4: moi mo hinh >= 2, hop le voi bang khoi cap 1-2', () => {
  for (const m of MODELS) {
    const list = CHALLENGES[m.id]; assert.ok(Array.isArray(list) && list.length >= 2, m.id);
    for (const c of list) {
      assert.ok(c.id && c.title && c.target.length >= 2 && c.target.length <= 8, c.id);
      let s = []; for (const b of c.target) { assert.ok(canAdd2(s, b, m.id, c.level || 1), `${c.id} ${b.op}`); s = [...s, b]; }
      if (m.kind === 'brain') { const r = expand2(buildDoc2(c.target)); assert.equal(r.ok, true); assert.deepEqual(mismatches(r.steps, m.ports), []); }
    }
  }
});
test('checkChallenge', () => {
  const t = [{ op: 'wave', port: 'A' }, { op: 'light', port: 'B', n: 3 }, { op: 'wave', port: 'A' }];
  assert.deepEqual(checkChallenge([], t), { marks: [false, false, false], done: false });
  assert.deepEqual(checkChallenge([{ op: 'wave', port: 'A', n: 1 }, { op: 'light', port: 'B' }], t), { marks: [true, false, false], done: false }, 'n mac dinh so nhu nhau, mau phai dung');
  assert.deepEqual(checkChallenge([...t], t), { marks: [true, true, true], done: true });
  assert.deepEqual(checkChallenge([...t, { op: 'wait' }], t), { marks: [true, true, true], done: false }, 'thua khoi chua xong');
});
