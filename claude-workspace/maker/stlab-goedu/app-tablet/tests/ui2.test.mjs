// Gate UI cap 2 (Claude 2026-12-14, KHONG SUA): ban build co man chon cap, 5 man cap 2, nhung 9 bai, khong loi console khi mo tung hash (Chrome headless).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync, mkdtempSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const appDir = fileURLToPath(new URL('..', import.meta.url));
const out = mkdtempSync(join(tmpdir(), 'l2-ui-'));
execFileSync('python', [join(appDir, 'build.py'), '--out', out], { cwd: appDir, stdio: 'pipe' });
const html = readFileSync(join(out, 'index.html'), 'utf8');
const LES = JSON.parse(readFileSync(new URL('../../level-2-essential/lessons/lessons.json', import.meta.url), 'utf8')).lessons;
const ui2 = readFileSync(join(appDir, 'src', 'ui2.js'), 'utf8');

test('src/ui2.js that su, khong phai khung rong', () => {
  assert.ok(ui2.length > 25000, 'ui2.js qua ngan ' + ui2.length);
  const n = re => (ui2.match(re) || []).length;
  assert.ok(n(/addEventListener\(/g) >= 15);
  assert.ok(n(/pointerdown|pointerup/g) >= 2);
  for (const k of ['createSim(', 'validate4(', 'defaults4(', 'mismatches4(', 'lessonDone(', 'lessonList(', 'new WebSocket', 'AudioContext', 'localStorage', 'requestAnimationFrame'])
    assert.ok(ui2.includes(k) || html.includes(k), `khong dung ${k}`);
});
test('ban build: man chon cap + 5 man cap 2 + khong con module', () => {
  for (const id of ['screen-levels', 'level-pick-1', 'level-pick-2', 'level-pick-3', 'screen-l2', 'l2-top', 'l2-hub', 'l2-work', 'l2-kit', 'l2-run', 'l2-stop',
    'l2-view-edit', 'l2-view-device', 'l2-view-lessons', 'l2-view-lesson', 'l2-view-matrix', 'btn-switch-level'])
    assert.match(html, new RegExp(`id="${id}"`), `thieu #${id}`);
  for (const fn of ['validate4', 'expand4', 'defaults4', 'mismatches4', 'createSim', 'lessonList', 'lessonDone'])
    assert.match(html, new RegExp('function\\s+' + fn + '\\b'), `thieu ham ${fn}`);
  assert.doesNotMatch(html, /^\s*(import|export)\s/m);
  assert.doesNotMatch(html, /<script[^>]+src=/i);
  for (const w of ['Cấp 1', 'Cấp 2', 'Cấp 3', 'sắp có', 'Mẫu giáo', 'Soạn', 'Thiết bị', 'Bài học', 'Tôi đã cắm xong', 'Mở chương trình mẫu', 'Ảnh lắp – TODO'])
    assert.ok(html.includes(w), `thieu chu "${w}"`);
  assert.doesNotMatch(html, /�/);
});
test('nhung du 9 bai hoc tu lessons.json', () => {
  assert.equal(LES.length, 9);
  const m = html.match(/const LESSONS_JSON = (\{.*\});/);
  assert.ok(m, 'khong thay LESSONS_JSON');
  const emb = JSON.parse(m[1]);
  assert.deepEqual(emb, JSON.parse(readFileSync(new URL('../../level-2-essential/lessons/lessons.json', import.meta.url), 'utf8')));
  for (const l of LES) assert.ok(html.includes(l.title), 'thieu bai ' + l.title);
});
test('khong cham diem / luu diem / so sanh', () => {
  assert.doesNotMatch(ui2, /leaderboard|xếp hạng|điểm số|bảng xếp/i);
  assert.doesNotMatch(ui2, /localStorage\.setItem\([^)]*(done|star|score)/i);
});

const CHROME = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
  '/usr/bin/google-chrome', '/usr/bin/chromium'].find(p => existsSync(p));
const HASHES = [
  ['', 'levels'], ['#levels', 'levels'], ['#home', 'home'], ['#l2', 'l2', 'edit'], ['#l2,demo', 'l2', 'edit'], ['#l2-text,demo', 'l2', 'text'], ['#l2,demo,run', 'l2', 'edit'], ['#l2-text,demo,run', 'l2', 'text'],
  ['#l2-device', 'l2', 'device'], ['#l2-device,demo', 'l2', 'device'], ['#l2-lessons', 'l2', 'lessons'], ['#l2-lessons,demo', 'l2', 'lessons'],
  ['#l2-matrix', 'l2', 'matrix'], ['#l2-lesson-l2-04-railway-gate', 'l2', 'lesson'], ['#l2-lesson-l2-04-railway-gate,demo', 'l2', 'lesson'],
  ['#l2-lesson-l2-09-my-robot,demo', 'l2', 'lesson'], ['#model-dog2,demo', 'model']
];
for (const [hash, screen, view] of HASHES) {
  test('Chrome mo ' + (hash || '(khong hash)') + ': khong loi console', { skip: CHROME ? false : 'khong co Chrome/Edge' }, () => {
    const prof = mkdtempSync(join(tmpdir(), 'l2-chrome-'));
    const url = pathToFileURL(join(out, 'index.html')).href + hash;
    const dom = execFileSync(CHROME, ['--headless=new', '--disable-gpu', '--no-first-run', '--user-data-dir=' + prof, '--window-size=1180,820',
      '--virtual-time-budget=4000', '--dump-dom', url], { encoding: 'utf8', timeout: 60000, stdio: ['ignore', 'pipe', 'pipe'] });
    const attr = (re) => (dom.match(re) || [])[1];
    assert.equal(attr(/<html[^>]*data-ready="([^"]*)"/), '1', 'trang khong chay toi cuoi');
    assert.equal(attr(/<html[^>]*data-errs="([^"]*)"/), '', 'loi console: ' + attr(/<html[^>]*data-errs="([^"]*)"/));
    assert.equal(attr(/<body[^>]*data-screen="([^"]*)"/), screen);
    if (view) assert.equal(attr(/<body[^>]*data-l2="([^"]*)"/), view);
  });
}
