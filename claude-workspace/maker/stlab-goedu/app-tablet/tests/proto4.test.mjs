// Gate v4 (Claude 2026-12-14, KHONG SUA): proto4.js khop tung ca golden-v4.json (sinh tu protocol/make_golden_v4.py).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { validate4, expand4, defaults4, mismatches4 } from '../src/proto4.js';

const G = JSON.parse(readFileSync(new URL('../../protocol/golden-v4.json', import.meta.url), 'utf8'));

test('golden-v4 co >= 40 ca, du ma loi', () => {
  assert.ok(G.cases.length >= 40, 'so ca ' + G.cases.length);
  const codes = new Set(G.cases.filter(c => !c.ok).map(c => c.err));
  for (const k of ['bad_version', 'bad_json', 'bad_op', 'bad_event', 'bad_arg', 'dup_id', 'bad_port', 'empty', 'empty_event',
    'too_many_blocks', 'too_deep', 'too_many_events', 'dup_event'])
    assert.ok(codes.has(k), 'golden thieu ma ' + k);
});

for (const c of G.cases) {
  test('golden-v4: ' + c.name, () => {
    if (!c.ok) {
      assert.deepEqual(validate4(c.doc), { ok: false, err: c.err });
      assert.equal(expand4(c.doc), null);
      assert.equal(defaults4(c.doc), null);
      return;
    }
    assert.deepEqual(validate4(c.doc), { ok: true });
    assert.deepEqual(defaults4(c.doc), c.norm);
    assert.deepEqual(expand4(c.doc), c.expand);
    assert.deepEqual(mismatches4(c.doc, c.ports), c.mismatch);
  });
}

test('defaults4 khong sua doc goc', () => {
  const doc = { v: 4, prog: [{ id: 0, op: 'motor_on', port: 'A' }] };
  const copy = JSON.stringify(doc);
  defaults4(doc);
  assert.equal(JSON.stringify(doc), copy);
});
test('bien mien: 0,5 va 0,25 chi dung cho dung op', () => {
  assert.equal(validate4({ v: 4, prog: [{ id: 0, op: 'wait', secs: 0.5 }] }).ok, true);
  assert.equal(validate4({ v: 4, prog: [{ id: 0, op: 'sound', secs: 0.25 }] }).ok, true);
  assert.equal(validate4({ v: 4, prog: [{ id: 0, op: 'wait', secs: 0.25 }] }).err, 'bad_arg');
});
