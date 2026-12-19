// Gate Claude viet TRUOC (2026-12-19) - PROTOCOL.md muc 16 "Cai mang hub tu app". Khong sua file nay.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {
  ssidOk, passOk, nameOk, colorOk, bars,
  msgNetGet, msgNetScan, msgNetSet, msgNameSet, msgNetCancel,
  initialNet, reduceNet,
} from '../src/net.js';

const G = JSON.parse(readFileSync(new URL('../../protocol/golden-net.json', import.meta.url), 'utf8'));
const FN = { ssid: ssidOk, pass: passOk, name: nameOk, color: colorOk, bars };

for (const k of Object.keys(FN)) {
  test(`golden-net ${k}: ${G[k].length} ca`, () => {
    assert.ok(G[k].length >= 8);
    for (const [v, want] of G[k]) assert.equal(FN[k](v), want, `${k}(${JSON.stringify(v)})`);
  });
}

test('thong diep app -> hub dung muc 16', () => {
  assert.deepEqual(JSON.parse(msgNetGet()), { t: 'net_get' });
  assert.deepEqual(JSON.parse(msgNetScan()), { t: 'net_scan' });
  assert.deepEqual(JSON.parse(msgNetSet('Trường Cây Nho', '12345678')), { t: 'net_set', ssid: 'Trường Cây Nho', pass: '12345678' });
  assert.deepEqual(JSON.parse(msgNameSet('hub-do', '#E0453A')), { t: 'name_set', name: 'hub-do', color: '#E0453A' });
  assert.deepEqual(JSON.parse(msgNetCancel()), { t: 'net_cancel' });
});

test('reduceNet: net, quet, xac nhan, ok, loi', () => {
  let s = initialNet();
  assert.equal(s.info, null);
  assert.equal(s.phase, 'idle');
  assert.deepEqual(s.aps, []);
  s = reduceNet(s, { t: 'net', name: 'hub-xanh', color: '#2E86DE', ssid: '', sta: false, ip: '', ap: true, ap_ssid: 'hub-xanh' });
  assert.equal(s.info.ap_ssid, 'hub-xanh');
  assert.equal(s.info.pass, undefined, 'khong bao gio giu mat khau');
  s = reduceNet(s, { t: 'net_scan_start' });           // app tu phat khi bam Quet
  assert.equal(s.scanning, true);
  s = reduceNet(s, { t: 'net_scan', aps: [{ ssid: 'A', rssi: -80, lock: true }, { ssid: 'B', rssi: -50, lock: false }] });
  assert.equal(s.scanning, false);
  assert.deepEqual(s.aps.map(a => a.ssid), ['B', 'A'], 'manh truoc');
  s = reduceNet(s, { t: 'confirm', what: 'wifi', secs: 30 });
  assert.equal(s.phase, 'confirm');
  assert.equal(s.what, 'wifi');
  assert.equal(s.secs, 30);
  s = reduceNet(s, { t: 'net_ok', what: 'wifi' });
  assert.equal(s.phase, 'saved');
  s = reduceNet(s, { t: 'net', name: 'hub-xanh', color: '#2E86DE', ssid: 'STLab', sta: true, ip: '192.168.1.23', ap: true, ap_ssid: 'hub-xanh' });
  assert.equal(s.phase, 'joined', 'sau saved + sta co ip -> joined');
  assert.equal(s.info.ip, '192.168.1.23');
  let e = reduceNet({ ...initialNet(), phase: 'confirm', what: 'wifi' }, { t: 'err', code: 'confirm_timeout' });
  assert.equal(e.phase, 'failed');
  assert.equal(e.err, 'confirm_timeout');
  e = reduceNet({ ...initialNet(), phase: 'confirm', what: 'name' }, { t: 'err', code: 'confirm_cancel' });
  assert.equal(e.phase, 'failed');
  const same = reduceNet(s, { t: 'step', id: 3 });
  assert.equal(same, s, 'thong diep khac -> tra nguyen state');
  const other = reduceNet(initialNet(), { t: 'err', code: 'busy' });
  assert.equal(other.phase, 'idle', 'err ngoai luc cho xac nhan khong doi phase');
});

test('giao dien that co man Cai mang hub', () => {
  const html = readFileSync(new URL('../src/index.html', import.meta.url), 'utf8');
  assert.match(html, /id="screen-net"/);
  assert.match(html, /id="btn-tm-net"/);
  const ui = readFileSync(new URL('../src/ui.js', import.meta.url), 'utf8') + readFileSync(new URL('../src/ui2.js', import.meta.url), 'utf8')
    + (() => { try { return readFileSync(new URL('../src/uinet.js', import.meta.url), 'utf8'); } catch { return ''; } })();
  for (const f of ['msgNetSet', 'msgNameSet', 'msgNetScan', 'reduceNet']) assert.ok(ui.includes(f), `UI phai goi ${f}`);
  assert.ok(/type=["']?password|\.type\s*=\s*['"]password/.test(html + ui), 'o mat khau type=password');
});
