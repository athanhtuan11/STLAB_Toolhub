// Gate v0.3 (Claude viet 2026-12-04, KHONG SUA): giao thuc v3 (khi cham), chan Lap rong, the giay m5, doi cho khoi.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { MODELS, allModels, palette, buildDoc3, checkBeforeRun, moveBlock } from '../src/models.js';
import { expand3, mismatches3 } from '../src/proto3.js';
import { duration } from '../src/proto2.js';
import { initialState, reduce, msgRun } from '../src/link.js';
import { cardPages, CARDS_PER_PAGE } from '../src/cards.js';

const G3 = JSON.parse(readFileSync(new URL('../../protocol/golden-v3.json', import.meta.url), 'utf8'));
const ops = (id, lv) => palette(id, lv).map(b => b.op + (b.port ? ':' + b.port : '')).sort();

for (const c of G3.cases) {
  test('golden-v3: ' + c.name, () => {
    const r = expand3(c.doc);
    if (!c.ok) { assert.deepEqual(r, { ok: false, code: c.code }); return; }
    assert.equal(r.ok, true);
    assert.deepEqual(r.main, c.main);
    assert.deepEqual(r.on, c.on);
    assert.deepEqual(r.main.map(duration), c.ms.main);
    for (const [p, steps] of Object.entries(r.on)) assert.deepEqual(steps.map(duration), c.ms.on[p]);
    assert.deepEqual(mismatches3(c.doc, r, c.ports), c.mismatch);
  });
}

test('mo hinh v3: 4 the cu giu nguyen, them cun cham la vay o cuoi', () => {
  assert.equal(MODELS.length, 4);
  const all = allModels();
  assert.deepEqual(all.slice(0, 4), MODELS);
  const d = all.find(m => m.id === 'dog2');
  assert.ok(d, 'thieu dog2');
  assert.equal(all.at(-1).id, 'dog2');
  assert.equal(d.kind, 'brain');
  assert.equal(d.proto, 3);
  assert.deepEqual(d.ports, { A: 'servo', B: 'light', C: 'button' });
  assert.match(d.img, /^model-(car|car2|dog|fan)\.jpg$/);
});

test('bang khoi dog2 co Khi cham', () => {
  assert.deepEqual(ops('dog2', 1), ['light:B', 'wait', 'wave:A', 'when_touch:C']);
  assert.deepEqual(ops('dog2', 2), ['light:B', 'repeat', 'wait', 'wave:A', 'when_touch:C']);
  assert.deepEqual(ops('dog', 2), ['light:B', 'repeat', 'wait', 'wave:A'], 'dog cu khong doi');
});

test('buildDoc3: id duyet truoc (prog roi tung su kien), hop le v3', () => {
  const strip = [{ op: 'light', port: 'B', n: 1 }];
  const events = [{ port: 'C', body: [{ op: 'wave', port: 'A', n: 2 }, { op: 'repeat', n: 2, body: [{ op: 'wait' }] }] }];
  const doc = buildDoc3(strip, events);
  assert.deepEqual(doc, { v: 3, prog: [{ id: 0, op: 'light', port: 'B', n: 1 }], on: [
    { id: 1, op: 'when_touch', port: 'C', body: [{ id: 2, op: 'wave', port: 'A', n: 2 }, { id: 3, op: 'repeat', n: 2, body: [{ id: 4, op: 'wait' }] }] }] });
  const r = expand3(doc);
  assert.equal(r.ok, true);
  assert.deepEqual(Object.keys(r.on), ['C']);
  assert.deepEqual(buildDoc3([], [{ port: 'C', body: [{ op: 'wave', port: 'A' }] }]).prog, []);
  assert.deepEqual(strip, [{ op: 'light', port: 'B', n: 1 }], 'khong sua dau vao');
});

test('checkBeforeRun: chan Lap rong (loi hay gap nhat cua tre)', () => {
  const w = { op: 'wave', port: 'A' };
  assert.deepEqual(checkBeforeRun([w]), { ok: true });
  assert.deepEqual(checkBeforeRun([]), { ok: false, why: 'empty' });
  assert.deepEqual(checkBeforeRun([w, { op: 'repeat', n: 2, body: [] }]), { ok: false, why: 'empty_repeat', where: 'main', index: 1 });
  assert.deepEqual(checkBeforeRun([{ op: 'repeat', n: 2 }]), { ok: false, why: 'empty_repeat', where: 'main', index: 0 });
  assert.deepEqual(checkBeforeRun([], [{ port: 'C', body: [w] }]), { ok: true }, 'chi co chuoi cham van chay duoc');
  assert.deepEqual(checkBeforeRun([w], [{ port: 'C', body: [] }]), { ok: false, why: 'empty_event', where: 'C', index: -1 });
  assert.deepEqual(checkBeforeRun([w], [{ port: 'C', body: [{ op: 'repeat', n: 2, body: [] }] }]), { ok: false, why: 'empty_repeat', where: 'C', index: 0 });
});

test('moveBlock: doi cho khoi trong dai, thuan', () => {
  const s = [{ op: 'fwd' }, { op: 'left' }, { op: 'back' }];
  assert.deepEqual(moveBlock(s, 0, 2), [{ op: 'left' }, { op: 'back' }, { op: 'fwd' }]);
  assert.deepEqual(moveBlock(s, 2, 0), [{ op: 'back' }, { op: 'fwd' }, { op: 'left' }]);
  assert.deepEqual(moveBlock(s, 1, 1), s);
  assert.deepEqual(moveBlock(s, 5, 0), s, 'ngoai pham vi -> giu nguyen');
  assert.deepEqual(s, [{ op: 'fwd' }, { op: 'left' }, { op: 'back' }], 'khong sua dau vao');
  assert.notEqual(moveBlock(s, 0, 1), s);
});

test('link v3: event, armed, proto', () => {
  let st = initialState();
  assert.deepEqual(st, { conn: 'off', hello: null, ports: [], running: false, stepId: null, err: null }, 'initialState cu giu nguyen');
  st = reduce(st, { t: 'hello', kind: 'brain', proto: [2, 3], ports: [] });
  assert.deepEqual(st.hello.proto, [2, 3]);
  st = reduce(st, { t: 'started', n: 1 });
  st = reduce(st, { t: 'done', armed: true });
  assert.equal(st.running, false); assert.equal(st.armed, true);
  st = reduce(st, { t: 'event', ev: 'touch', port: 'C', run: true });
  assert.equal(st.lastEvent.port, 'C'); assert.equal(st.lastEvent.run, true); assert.equal(typeof st.lastEvent.at, 'number');
  st = reduce(st, { t: 'stopped', why: 'idle' });
  assert.equal(st.armed, false);
  const doc = buildDoc3([], [{ port: 'C', body: [{ op: 'wave', port: 'A' }] }]);
  assert.deepEqual(JSON.parse(msgRun(doc)), { t: 'run', v: 3, prog: [], on: doc.on });
  assert.deepEqual(JSON.parse(msgRun({ v: 2, prog: [] })), { t: 'run', v: 2, prog: [] }, 'v2 khong co khoa on');
});

test('the giay m5: trang A4 SVG, the 45 mm, du moi khoi', () => {
  assert.equal(CARDS_PER_PAGE, 20);
  for (const [id, lv] of [['dog', 2], ['car', 2], ['dog2', 2], ['fan', 1]]) {
    const pages = cardPages(id, lv, 2);
    const n = (palette(id, lv).length + 1) * 2;               // + the Bat dau
    assert.equal(pages.length, Math.ceil(n / 20), id);
    let total = 0;
    for (const svg of pages) {
      assert.match(svg, /^<svg[^>]*width="210mm"[^>]*height="297mm"/);
      assert.match(svg, /viewBox="0 0 210 297"/);
      const k = (svg.match(/class="card"/g) || []).length;
      assert.ok(k >= 1 && k <= 20);
      assert.equal((svg.match(/<rect[^>]*class="card-edge"[^>]*width="45"[^>]*height="45"/g) || []).length, k);
      total += k;
    }
    assert.equal(total, n, id);
    const all = pages.join('');
    for (const b of palette(id, lv)) assert.ok(all.includes(`data-op="${b.op}"`), `${id} thieu ${b.op}`);
    assert.ok(all.includes('data-op="start"'));
  }
});

test('dist co man the giay + khoi Khi cham', () => {
  const html = readFileSync(new URL('../dist/index.html', import.meta.url), 'utf8');
  for (const s of ['id="screen-cards"', 'when_touch', 'empty_repeat', '@media print']) assert.ok(html.includes(s), s);
});
