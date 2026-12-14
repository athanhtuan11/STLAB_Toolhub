// Gate v4 (Claude 2026-12-14, KHONG SUA): 9 bai hoc cap 2 - chuong trinh mau hop le, required_ops co that, cong dung, du noi dung.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { validate4, defaults4 } from '../src/proto4.js';
import { setLessons, lessonList, lessonDone, opsUsed } from '../src/lessons.js';

const RAW = JSON.parse(readFileSync(new URL('../../level-2-essential/lessons/lessons.json', import.meta.url), 'utf8'));
setLessons(RAW);
const L = lessonList();
const DEVS = ['servo', 'light', 'motor', 'button', 'none'];

test('co 9 bai, id khong trung, so phut > 0', () => {
  assert.equal(L.length, 9);
  assert.equal(new Set(L.map(l => l.id)).size, 9);
  for (const l of L) assert.ok(l.title && l.minutes > 0, l.id);
});
for (const l of L) {
  test('bai ' + l.id, () => {
    assert.deepEqual(validate4(l.program), { ok: true }, 'chuong trinh mau phai hop le v4');
    const used = opsUsed(defaults4(l.program));
    assert.ok(l.required_ops.length > 0);
    for (const op of l.required_ops) assert.ok(used.has(op), `required_ops ${op} khong co trong chuong trinh`);
    for (const [p, d] of Object.entries(l.ports)) {
      assert.ok('ABCD'.includes(p) && p.length === 1, 'cong ' + p);
      assert.ok(DEVS.includes(d), 'dev ' + d);
    }
    for (const k of ['build', 'connect', 'program_steps', 'check']) assert.ok(Array.isArray(l[k]) && l[k].length > 0, `${k} rong`);
    assert.ok(l.goal && l.challenge);
    assert.equal(lessonDone(l, l.program), true, 'chuong trinh mau phai lam bai xong');
  });
}
test('lessonDone: thieu op -> chua xong; chuong trinh rong -> chua xong', () => {
  const gate = L.find(l => l.id === 'l2-04-railway-gate');
  assert.equal(lessonDone(gate, { v: 4, prog: [{ id: 0, op: 'servo', port: 'B' }], on: [] }), false);
  assert.equal(lessonDone(gate, { v: 4, prog: [], on: [] }), false);
  assert.equal(lessonDone(gate, { v: 4, prog: [{ id: 0, op: 'servo', port: 'B' }, { id: 1, op: 'repeat', n: 2, body: [{ id: 2, op: 'wait_touch', port: 'C' }] }] }), true);
  assert.equal(lessonDone(gate, null), false);
});
test('lessonDone khong cham diem: chi tra boolean', () => {
  for (const l of L) assert.equal(typeof lessonDone(l, l.program), 'boolean');
});
