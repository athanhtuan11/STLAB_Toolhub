// Gate (KHONG SUA): chong ma gia - giao dien that phai co trong src/ui.js va ban build; chu tieng Viet dung UTF-8.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const appDir = fileURLToPath(new URL('..', import.meta.url));
const src = f => readFileSync(join(appDir, 'src', f), 'utf8');

test('src/ui.js that su (khong phai khung rong)', () => {
  assert.ok(existsSync(join(appDir, 'src', 'ui.js')), 'thieu src/ui.js');
  const ui = src('ui.js');
  assert.ok(ui.length > 20000, `ui.js qua ngan (${ui.length}) - nghi ma gia`);
  const n = (re) => (ui.match(re) || []).length;
  assert.ok(n(/addEventListener\(/g) >= 15, 'it xu ly su kien');
  assert.ok(n(/pointerdown|pointerup|touchstart/g) >= 2, 'chua xu ly cham');
  for (const k of ['new WebSocket', 'speechSynthesis', 'AudioContext', 'localStorage', 'simulate(', 'expand2(', 'duration(', 'mismatches(',
    'modelStatus(', 'checkChallenge(', 'buildDoc2(', 'buildDoc(', 'canAdd2(', 'palette(', 'msgRun(', 'msgStop(', 'reduce('])
    assert.ok(ui.includes(k), `ui.js khong dung ${k}`);
  assert.match(ui, /setTimeout|requestAnimationFrame/, 'khong co hoat anh / mo phong theo thoi gian');
});
test('khong con file thua', () => assert.ok(!existsSync(join(appDir, 'src', 'test.js')), 'xoa src/test.js'));
test('chu tieng Viet dung ma hoa', () => {
  for (const f of ['index.html', 'ui.js', 'models.js']) {
    const s = src(f);
    assert.doesNotMatch(s, /�/, `${f}: ky tu loi`);
    assert.doesNotMatch(s, /[A-Za-z]\?[a-z]{1,3}\b/, `${f}: nghi chu Viet thanh dau ?`);
  }
  const all = src('index.html') + src('ui.js');
  for (const w of ['Chọn bạn robot', 'sẵn sàng', 'Thử thách', 'Cấp 1', 'Nối']) assert.ok(all.includes(w), `thieu chu "${w}"`);
  const out = mkdtempSync(join(tmpdir(), 'bcct-ui-'));
  execFileSync('python', [join(appDir, 'build.py'), '--out', out], { cwd: appDir, stdio: 'pipe' });
  const html = readFileSync(join(out, 'index.html'), 'utf8');
  assert.ok(html.includes('Chọn bạn robot') && html.includes('Cún vẫy đuôi'), 'ban build mat chu tieng Viet');
  assert.ok(html.length - (html.match(/base64,[A-Za-z0-9+/=]+/g) || []).join('').length > 40000, 'ban build (tru anh) qua ngan');
});
