// Gate (KHONG SUA): build.py -> dist/ cai duoc nhu app tren iPad (Safari) va Android (Chrome), chay offline, khong CDN.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, existsSync, statSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const appDir = fileURLToPath(new URL('..', import.meta.url));
const out = mkdtempSync(join(tmpdir(), 'bcct-'));
execFileSync('python', [join(appDir, 'build.py'), '--out', out], { cwd: appDir, stdio: 'pipe' });
const html = readFileSync(join(out, 'index.html'), 'utf8');

test('du file trong dist', () => {
  for (const f of ['index.html', 'index.html.gz', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png'])
    assert.ok(existsSync(join(out, f)), `thieu ${f}`);
  assert.equal(gunzipSync(readFileSync(join(out, 'index.html.gz'))).toString('utf8'), html);
  const gz = statSync(join(out, 'index.html.gz')).size;
  assert.ok(gz < 300 * 1024, `gz = ${gz} B (nhung flash)`); assert.ok(html.length > 15000, 'html qua ngan - nghi ma gia');
});
test('manifest cai nhu app', () => {
  const m = JSON.parse(readFileSync(join(out, 'manifest.webmanifest'), 'utf8'));
  assert.equal(m.display, 'standalone'); assert.equal(m.orientation, 'landscape'); assert.equal(m.lang, 'vi');
  assert.ok(m.name && m.short_name && m.short_name.length <= 12 && m.start_url && m.background_color && m.theme_color);
  const sizes = m.icons.map(i => i.sizes); assert.ok(sizes.includes('192x192') && sizes.includes('512x512'));
  for (const i of m.icons) assert.ok(existsSync(join(out, i.src)), i.src);
});
test('the head cho iOS + Android', () => {
  assert.match(html, /<html lang="vi">/); assert.match(html, /<meta charset="utf-8">/i);
  assert.match(html, /<link rel="manifest" href="manifest\.webmanifest">/);
  assert.match(html, /<link rel="apple-touch-icon" href="apple-touch-icon\.png">/);
  assert.match(html, /<meta name="apple-mobile-web-app-capable" content="yes">/);
  assert.match(html, /<meta name="mobile-web-app-capable" content="yes">/);
  assert.match(html, /<meta name="viewport" content="[^"]*width=device-width[^"]*viewport-fit=cover/);
  assert.match(html, /<meta name="theme-color" content="#[0-9A-Fa-f]{6}">/);
});
test('1 file, khong tai ngoai, khong con module', () => {
  assert.doesNotMatch(html, /\b(src|href)\s*=\s*["']https?:/i);
  assert.doesNotMatch(html, /@import|url\(\s*["']?https?:/i);
  assert.doesNotMatch(html, /<script[^>]+src=/i);
  assert.doesNotMatch(html, /<link[^>]+stylesheet/i);
  assert.doesNotMatch(html, /^\s*(import|export)\s/m);
  const imgs = html.match(/data:image\/jpeg;base64,/g) || []; assert.ok(imgs.length >= 4, 'anh 4 mo hinh nhung san');
});
test('du man hinh va nut (m1-m4)', () => {
  for (const id of ['screen-home', 'screen-car', 'screen-model', 'screen-challenge', 'model-cards', 'grid', 'model-stage', 'strip', 'palette',
    'btn-run', 'btn-stop', 'btn-home', 'btn-clear', 'btn-teacher', 'teacher-menu', 'conn', 'level-1', 'level-2', 'level-3', 'addr', 'challenge-target'])
    assert.match(html, new RegExp(`id="${id}"`), `thieu #${id}`);
  assert.match(html, /Chọn bạn robot/);
  for (const fn of ['expand2', 'duration', 'mismatches', 'buildDoc2', 'canAdd2', 'modelStatus', 'checkChallenge', 'reduce', 'msgRun', 'expand', 'simulate'])
    assert.match(html, new RegExp(`function\\s+${fn}\\b`), `thieu ham ${fn}`);
  assert.match(html, /touch-action:\s*manipulation/);
  assert.match(html, /isSecureContext/, 'chi dang ky service worker khi https/localhost');
});
