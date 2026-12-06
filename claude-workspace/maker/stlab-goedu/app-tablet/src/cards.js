// cards.js - m5 paper cards: A4 pages of 45 x 45 mm blocks for the whole group
// to lay out before coding. Pure SVG, no external images.
import { palette } from './models.js';

export const CARDS_PER_PAGE = 20;

const CARD_GROUP = { fwd: 'move', back: 'move', left: 'move', right: 'move', wave: 'move', spin: 'move', light: 'snd', sound: 'snd', eye: 'snd', wait: 'ctrl', repeat: 'ctrl', when_touch: 'event' };
const CARD_BG = { move: '#DCE8FA', ctrl: '#FFF1D0', snd: '#EDE2FA', event: '#FDE6D2', start: '#DFF3E6' };
const CARD_FG = { move: '#2F7BE0', ctrl: '#F2B01E', snd: '#8E55D6', event: '#F28C28', start: '#1F9A47' };

function icon(op, cx, cy) {
  const c = CARD_FG[CARD_GROUP[op] || 'ctrl'];
  let body = '';
  if (op === 'fwd') body = `<path d="M0 -9 L9 2 H4 V10 H-4 V2 H-9 Z" fill="${c}"/>`;
  else if (op === 'back') body = `<path d="M0 9 L9 -2 H4 V-10 H-4 V-2 H-9 Z" fill="${c}"/>`;
  else if (op === 'left') body = `<path d="M-9 0 L2 -9 V-4 H10 V4 H2 V9 Z" fill="${c}"/>`;
  else if (op === 'right') body = `<path d="M9 0 L-2 -9 V-4 H-10 V4 H-2 V9 Z" fill="${c}"/>`;
  else if (op === 'wave') body = `<path d="M-9 4 A9 9 0 0 1 9 4" fill="none" stroke="${c}" stroke-width="2.4" stroke-linecap="round"/><path d="M-1 10 L2 -8" stroke="${c}" stroke-width="2.6" stroke-linecap="round"/><circle cx="-4" cy="10" r="2.4" fill="${c}"/>`;
  else if (op === 'spin') body = `<g fill="${c}"><circle r="3"/><ellipse rx="3" ry="8" cy="-4"/><ellipse rx="3" ry="8" cy="-4" transform="rotate(120)"/><ellipse rx="3" ry="8" cy="-4" transform="rotate(240)"/></g>`;
  else if (op === 'light') body = `<path d="M0 -9 A8 8 0 0 0 -5 6 V8 H5 V6 A8 8 0 0 0 0 -9 Z" fill="${c}"/><rect x="-4" y="9" width="8" height="3" rx="1.5" fill="${c}"/>`;
  else if (op === 'sound') body = `<path d="M-9 -4 H-4 L3 -9 V9 L-4 4 H-9 Z" fill="${c}"/><path d="M6 -5 C9 -2 9 2 6 5" fill="none" stroke="${c}" stroke-width="2" stroke-linecap="round"/>`;
  else if (op === 'eye') body = `<path d="M-10 0 C-5 -7 5 -7 10 0 C5 7 -5 7 -10 0 Z" fill="${c}"/><circle r="3.2" fill="#fff"/>`;
  else if (op === 'wait') body = `<path d="M-6 -9 H6 V-6 L0 0 L6 6 V9 H-6 V6 L0 0 L-6 -6 Z" fill="${c}"/>`;
  else if (op === 'when_touch') body = `<circle r="8.4" fill="none" stroke="${c}" stroke-width="2.6"/><circle r="3.4" fill="${c}"/>`;
  else if (op === 'start') body = `<path d="M-6 10 V-10" stroke="${c}" stroke-width="2.6" stroke-linecap="round"/><path d="M-5 -9 H8 L4 -4 L8 1 H-5 Z" fill="${c}"/>`;
  return `<g transform="translate(${cx} ${cy})">${body}</g>`;
}

function portShape(port, px, py) {
  let s = '';
  if (port === 'A') s = '<path d="M0 -3.4 L3.4 2.6 H-3.4 Z" fill="#16231D"/>';
  else if (port === 'B') s = '<path d="M0 -3.6 L1 0.2 L4 0.6 L1.8 2.4 L2.5 5 L0 3.6 L-2.5 5 L-1.8 2.4 L-4 0.6 L-1 0.2 Z" fill="#16231D"/>';
  else if (port === 'C') s = '<circle r="3" fill="#16231D"/>';
  else s = '<rect x="-2.8" y="-2.8" width="5.6" height="5.6" rx="0.8" fill="#16231D"/>';
  return `<g transform="translate(${px} ${py})">${s}</g>`;
}

function dots(n, cx, cy) {
  let s = '';
  const k = Math.min(6, n);
  const step = 2.6, start = -(k - 1) * step / 2;
  for (let i = 0; i < k; i++) s += `<circle cx="${cx + start + i * step}" cy="${cy}" r="0.9" fill="#16231D"/>`;
  return s;
}

function cardSvg(item, x, y) {
  const op = item.op;
  const grp = op === 'start' ? 'start' : (CARD_GROUP[op] || 'ctrl');
  let s = `<g class="card" data-op="${op}">`;
  s += `<rect x="${x}" y="${y}" width="45" height="45" rx="5" fill="${CARD_BG[grp]}"/>`;
  if (op === 'repeat') {
    const c = CARD_FG.ctrl;
    s += `<g transform="translate(${x} ${y})">`;
    s += `<path d="M9 5 V35 a5 5 0 0 0 5 5 H31 a5 5 0 0 0 5 -5 V5" fill="none" stroke="${c}" stroke-width="4.6" stroke-linecap="round"/>`;
    s += `<path d="M31 9 L35 5 L39 9" fill="none" stroke="${c}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></g>`;
  } else {
    s += icon(op, x + 22.5, y + 21);
  }
  if (item.port) s += portShape(item.port, x + 45 - 6.5, y + 6.5);
  if (item.n !== undefined && item.n > 0) s += dots(item.n, x + 22.5, y + 45 - 4);
  s += `<rect class="card-edge" x="${x}" y="${y}" width="45" height="45" fill="none" stroke="#9AA8A1" stroke-width="0.35" stroke-dasharray="1.1 1.1"/>`;
  s += '</g>';
  return s;
}

function pageSvg(items) {
  let s = '<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">';
  s += '<rect width="210" height="297" fill="#FFFFFF"/>';
  items.forEach((it, i) => {
    const col = i % 4, row = Math.floor(i / 4);
    s += cardSvg(it, 15 + col * 45, 10 + row * 45);
  });
  s += '</svg>';
  return s;
}

export function cardPages(id, level, copies) {
  const c = copies === undefined ? 2 : copies;
  const items = [];
  for (let i = 0; i < c; i++) items.push({ op: 'start' });
  for (const b of palette(id, level)) {
    for (let i = 0; i < c; i++) items.push({ op: b.op, port: b.port, n: b.n });
  }
  const pages = [];
  for (let i = 0; i < items.length; i += CARDS_PER_PAGE) pages.push(pageSvg(items.slice(i, i + CARDS_PER_PAGE)));
  return pages;
}
