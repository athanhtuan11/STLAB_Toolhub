// Gate v4 (Claude 2026-12-14, KHONG SUA): mo phong hub v4 (PROTOCOL.md muc 14) chay bang dong ho gia tick(ms).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createSim } from '../src/sim4.js';
import { setLessons, lessonList } from '../src/lessons.js';

const G = JSON.parse(readFileSync(new URL('../../protocol/golden-v4.json', import.meta.url), 'utf8'));
setLessons(JSON.parse(readFileSync(new URL('../../level-2-essential/lessons/lessons.json', import.meta.url), 'utf8')));
const B = (id, op, o) => Object.assign({ id, op }, o);
const D = (prog, on) => ({ v: 4, prog, on: on || [] });
const mk = (prog, on) => { const msgs = []; const s = createSim(D(prog, on), m => msgs.push(m)); return { s, msgs }; };

test('thu tu step + thoi gian theo bang (motor 1 s, servo 500, den 300, ma tran 200, not 0,5 s, cho 1 s)', () => {
  const { s, msgs } = mk([B(0, 'motor_on', { port: 'A', secs: 1 }), B(1, 'servo', { port: 'D' }), B(2, 'light', { port: 'B' }),
    B(3, 'matrix'), B(4, 'sound', { note: 4 }), B(5, 'wait', { secs: 1 })]);
  s.start();
  s.tick(10000);
  assert.deepEqual(s.log, [[0, 0, 'motor_on'], [1000, 1, 'servo'], [1500, 2, 'light'], [1800, 3, 'matrix'], [2000, 4, 'sound'], [2500, 5, 'wait']]);
  assert.deepEqual(msgs.filter(m => m.t === 'step').map(m => m.id), [0, 1, 2, 3, 4, 5]);
  assert.deepEqual(msgs.filter(m => m.t === 'done'), [{ t: 'done', armed: false }]);
  assert.equal(s.state.running, false);
});
test('motor_on: quay dung dir/speed, dung sau secs', () => {
  const { s } = mk([B(0, 'motor_on', { port: 'A', dir: -1, speed: 80, secs: 1 })]);
  s.start(); s.tick(500);
  assert.deepEqual(s.state.motors.A, { dir: -1, speed: 80 });
  assert.equal(s.state.stepId, 0);
  s.tick(500);
  assert.equal(s.state.motors.A, null);
});
test('motor_on secs 0: chay tiep, chuong trinh di tiep ngay', () => {
  const { s } = mk([B(0, 'motor_on', { port: 'A', secs: 0 }), B(1, 'servo', { port: 'D', angle: 0 })], [B(9, 'when_btn', { body: [B(10, 'wait')] })]);
  s.start(); s.tick(0);
  assert.deepEqual(s.log.map(l => l[0]), [0, 0], 'khoi 1 bat dau cung luc');
  s.tick(5000);
  assert.ok(s.state.motors.A, 'co chuoi su kien (armed): motor van quay');
  assert.equal(s.state.armed, true);
});
test('het prog khong co chuoi su kien: motor dang quay bi dung', () => {
  const { s } = mk([B(0, 'motor_on', { port: 'A', secs: 0 }), B(1, 'wait', { secs: 1 })]);
  s.start(); s.tick(500);
  assert.ok(s.state.motors.A);
  s.tick(600);
  assert.equal(s.state.motors.A, null);
  assert.equal(s.state.running, false);
});
test('drive: A trai, B phai; trai = A lui B tien; het secs thi dung', () => {
  const { s } = mk([B(0, 'drive', { dir: 'left', secs: 1, speed: 60 }), B(1, 'drive', { dir: 'fwd', secs: 1 })]);
  s.start(); s.tick(100);
  assert.deepEqual(s.state.motors.A, { dir: -1, speed: 60 }); assert.deepEqual(s.state.motors.B, { dir: 1, speed: 60 });
  s.tick(1000);
  assert.deepEqual(s.state.motors.A, { dir: 1, speed: 50 }); assert.deepEqual(s.state.motors.B, { dir: 1, speed: 50 });
  s.tick(1000);
  assert.equal(s.state.motors.A, null); assert.equal(s.state.motors.B, null);
});
test('ma tran, den, servo, not: trang thai + phat not', () => {
  const img = '1'.repeat(25);
  const { s, msgs } = mk([B(0, 'matrix', { img, color: 2 }), B(1, 'light', { port: 'B', color: 1 }), B(2, 'servo', { port: 'C', angle: 150 }),
    B(3, 'sound', { note: 7, secs: 2 }), B(4, 'matrix_off'), B(5, 'light', { port: 'B', color: 5 })], [B(9, 'when_btn', { body: [B(10, 'wait')] })]);
  s.start(); s.tick(100);
  assert.deepEqual(s.state.matrix, { img, color: 2 });
  s.tick(300);
  assert.equal(s.state.lights.B, 1);
  s.tick(400);
  assert.equal(s.state.servos.C, 150);
  s.tick(500); // t=1300: dang phat not
  assert.equal(s.state.note.note, 7);
  assert.deepEqual(msgs.filter(m => m.t === 'note'), [{ t: 'note', note: 7, secs: 2 }]);
  s.tick(3000);
  assert.equal(s.state.matrix, null);
  assert.equal(s.state.lights.B, null);
  assert.equal(s.state.servos.C, 150, 'servo giu goc');
  assert.equal(s.state.note, null);
});
test('repeat n: lap dung so lan va thoi gian', () => {
  const { s } = mk([B(0, 'repeat', { n: 3, body: [B(1, 'wait', { secs: 1 }), B(2, 'matrix_off')] })]);
  s.start(); s.tick(10000);
  assert.deepEqual(s.log.map(l => l[1]), [1, 2, 1, 2, 1, 2]);
  assert.deepEqual(s.log.filter(l => l[1] === 1).map(l => l[0]), [0, 1000, 2000]);
});
test('repeat mai mai: chay toi khi Dung', () => {
  const { s, msgs } = mk([B(0, 'repeat', { n: 0, body: [B(1, 'sound', { note: 0, secs: 0.5 })] })]);
  s.start(); s.tick(9999);
  assert.equal(msgs.filter(m => m.t === 'note').length, 20);
  assert.equal(s.state.running, true);
  s.stop();
  assert.equal(s.state.running, false);
  const n = s.log.length; s.tick(5000);
  assert.equal(s.log.length, n, 'khong chay them sau Dung');
  assert.equal(msgs.at(-1).t, 'stopped');
});
test('repeat mai mai khong ton thoi gian khong treo may', () => {
  const { s } = mk([B(0, 'repeat', { n: 0, body: [B(1, 'motor_off', { port: 'A' })] })]);
  s.start(); s.tick(1000);
  assert.equal(s.state.running, true);
  assert.ok(s.log.length > 10 && s.log.length < 1000);
});
test('wait_touch cho toi khi cham dung cong', () => {
  const { s } = mk([B(0, 'wait_touch', { port: 'C' }), B(1, 'servo', { port: 'D', angle: 0 })]);
  s.start(); s.tick(5000);
  assert.deepEqual(s.state.waiting, ['touch:C']);
  assert.equal(s.log.length, 1);
  assert.equal(s.touch('A').consumed, false);
  s.tick(100);
  assert.equal(s.log.length, 1, 'cham cong khac khong giai phong');
  assert.equal(s.touch('C').consumed, true);
  s.tick(0);
  assert.deepEqual(s.log.map(l => [l[0], l[1]]), [[0, 0], [5100, 1]]);
});
test('wait_btn cho nut Chon', () => {
  const { s } = mk([B(0, 'wait_btn'), B(1, 'wait', { secs: 0.5 })]);
  s.start(); s.tick(3000);
  assert.equal(s.log.length, 1);
  s.press('sel'); s.tick(0);
  assert.equal(s.log.length, 2);
});
test('when_btn: dang ranh thi chay, dang ban thi bo qua (khong xep hang)', () => {
  const { s, msgs } = mk([B(0, 'wait', { secs: 5 })], [B(9, 'when_btn', { body: [B(10, 'sound', { note: 1, secs: 1 }), B(11, 'matrix_off')] })]);
  s.start(); s.tick(1000);
  assert.deepEqual(s.press('sel'), { run: false, consumed: false }, 'chuoi chinh dang chay');
  assert.deepEqual(msgs.at(-1), { t: 'event', ev: 'btn', btn: 'sel', run: false });
  s.tick(10000);
  assert.equal(s.state.armed, true);
  assert.equal(s.log.filter(l => l[1] === 10).length, 0, 'khong xep hang');
  assert.deepEqual(s.press('sel'), { run: true, consumed: false });
  assert.deepEqual(msgs.filter(m => m.t === 'event').at(-1), { t: 'event', ev: 'btn', btn: 'sel', run: true });
  s.tick(500);
  assert.deepEqual(s.press('sel'), { run: false, consumed: false }, 'chuoi su kien dang chay');
  s.tick(2000);
  assert.deepEqual(s.log.filter(l => l[1] >= 10).map(l => l[1]), [10, 11]);
  assert.equal(s.press('sel').run, true, 'xong lai nhan duoc');
});
test('when_touch chay chuoi cua dung cong, cong khong co chuoi chi nhay', () => {
  const { s } = mk([], [B(9, 'when_touch', { port: 'C', body: [B(10, 'servo', { port: 'D', angle: 150 })] })]);
  s.start(); s.tick(10);
  assert.equal(s.state.armed, true);
  assert.equal(s.touch('A').run, false);
  assert.equal(s.touch('C').run, true);
  s.tick(600);
  assert.equal(s.state.servos.D, 150);
});
test('Dung: tat motor, den, ma tran; servo giu; stopped', () => {
  const { s, msgs } = mk([B(0, 'motor_on', { port: 'A', secs: 0 }), B(1, 'servo', { port: 'D', angle: 30 }), B(2, 'matrix'), B(3, 'light', { port: 'B', color: 0 }),
    B(4, 'wait', { secs: 10 })]);
  s.start(); s.tick(3000);
  assert.ok(s.state.motors.A && s.state.matrix && s.state.lights.B === 0);
  s.stop();
  assert.equal(s.state.motors.A, null); assert.equal(s.state.matrix, null); assert.equal(s.state.lights.B, null);
  assert.equal(s.state.servos.D, 30);
  assert.equal(s.state.running, false); assert.equal(s.state.armed, false);
  assert.deepEqual(msgs.at(-1), { t: 'stopped' });
});
test('armed qua 5 phut khong su kien -> stopped why idle', () => {
  const { s, msgs } = mk([], [B(9, 'when_btn', { body: [B(10, 'wait')] })]);
  s.start(); s.tick(299000);
  assert.equal(s.state.armed, true);
  s.tick(2000);
  assert.equal(s.state.armed, false);
  assert.deepEqual(msgs.at(-1), { t: 'stopped', why: 'idle' });
});
test('chay lai tu dau khi start lan 2', () => {
  const { s } = mk([B(0, 'wait', { secs: 1 })]);
  s.start(); s.tick(300); s.start(); s.tick(10);
  assert.equal(s.log.filter(l => l[1] === 0).length, 2);
});
test('chuong trinh sai -> throw ma loi', () => {
  assert.throws(() => createSim({ v: 4, prog: [{ id: 0, op: 'fly' }] }), /bad_op/);
});
test('khop expand4: sim chay moi ca golden khong co cho/mai mai dung thu tu + thoi gian', () => {
  let n = 0;
  for (const c of G.cases.filter(c => c.ok && c.expand && c.norm.on.length === 0)) {
    const s = createSim(c.doc); s.start();
    const total = c.expand.reduce((a, e) => a + e[2], 0);
    s.tick(total + 1);
    let t = 0;
    const want = c.expand.map(e => { const r = [t, e[0], e[1]]; t += e[2]; return r; });
    assert.deepEqual(s.log, want, c.name);
    n++;
  }
  assert.ok(n >= 20, 'chi ' + n + ' ca');
});
test('bai 4 Thanh chan duong tau: cho cham -> mo -> 3 s -> ha', () => {
  const les = lessonList().find(l => l.id === 'l2-04-railway-gate');
  const s = createSim(les.program); s.start(); s.tick(1000);
  assert.equal(s.state.servos.B, 0);
  assert.deepEqual(s.state.waiting, ['touch:C']);
  s.touch('C'); s.tick(100);
  assert.equal(s.state.servos.B, 90);
  s.tick(4000);
  assert.equal(s.state.servos.B, 0, 'sau 3 giay ha xuong');
  s.tick(500);
  assert.deepEqual(s.state.waiting, ['touch:C'], 'lap mai mai cho cham tiep');
});
test('moi bai hoc chay duoc 20 s khong loi', () => {
  for (const les of lessonList()) {
    const s = createSim(les.program); s.start();
    s.tick(20000); s.touch('C'); s.press('sel'); s.tick(20000); s.stop();
    assert.ok(s.log.length > 0, les.id);
  }
});
