// Gate (KHONG SUA): src/proto2.js dung PROTOCOL.md muc 6-8, so voi golden-v2.json (make_golden_v2.py).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { expand2, duration, mismatches, SHAPES } from '../src/proto2.js';

const G = JSON.parse(readFileSync(new URL('../../protocol/golden-v2.json', import.meta.url), 'utf8'));

test('SHAPES dung muc 6', () => assert.deepEqual(SHAPES, G.shapes));
for (const c of G.cases) {
  test(`golden ${c.name}`, () => {
    const before = JSON.stringify(c.doc);
    const r = expand2(structuredClone(c.doc));
    if (c.ok) {
      assert.equal(r.ok, true, JSON.stringify(r));
      assert.deepEqual(r.steps, c.steps);
      assert.deepEqual(r.steps.map(duration), c.ms);
      assert.deepEqual(mismatches(r.steps, c.ports), c.mismatch);
    } else {
      assert.deepEqual(r, { ok: false, code: c.code });
    }
    assert.equal(JSON.stringify(c.doc), before);
  });
}
test('expand2 khong sua doc dau vao', () => {
  const doc = { v: 2, prog: [{ id: 0, op: 'wave', port: 'A' }] };
  const s = JSON.stringify(doc); expand2(doc); assert.equal(JSON.stringify(doc), s);
});
test('JSON hong / khong phai object', () => {
  assert.deepEqual(expand2(null), { ok: false, code: 'bad_json' });
  assert.deepEqual(expand2('x'), { ok: false, code: 'bad_json' });
});
