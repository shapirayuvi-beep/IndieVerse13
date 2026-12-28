// Hand-drawn drawing helpers: every texture, cover, icon and sign in the galaxy
// is drawn here with rough.js, so the whole world looks sketched by hand.
import rough from '../vendor/rough.esm.js';

export const INK = '#221830';
export const PAPER = '#f6f1e6';
export const CHALK = '#f3ead8';

let seed = 7;
const nextSeed = () => (seed = (seed * 9301 + 49297) % 233280) || 1;
export function rand(s) { // deterministic random generator
  let t = s >>> 0;
  return () => { t += 0x6D2B79F5; let r = Math.imul(t ^ t >>> 15, 1 | t); r ^= r + Math.imul(r ^ r >>> 7, 61 | r); return ((r ^ r >>> 14) >>> 0) / 4294967296; };
}
export function hashStr(s) { let h = 2166136261; for (const c of s) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return h >>> 0; }

export function makeCanvas(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }

function o(extra) { return Object.assign({ roughness: 1.6, stroke: INK, strokeWidth: 3, seed: nextSeed() }, extra); }

// ---------- text helpers ----------
export const HAND = '"Kalam", "Comic Sans MS", cursive';
function wrap(ctx, text, maxW) {
  const words = text.split(' '); const lines = []; let line = '';
  for (const w of words) { const t = line ? line + ' ' + w : w; if (ctx.measureText(t).width > maxW && line) { lines.push(line); line = w; } else line = t; }
  if (line) lines.push(line); return lines;
}

// ---------- paper sticker base ----------
function paperBlob(rc, ctx, x, y, w, h, color = PAPER) {
  ctx.save();
  ctx.shadowColor = 'rgba(0,0,0,.35)'; ctx.shadowBlur = 14; ctx.shadowOffsetY = 6;
  const r = Math.min(w, h) * 0.18;
  const pts = [];
  const R = rand(hashStr(String(x + w * 3 + h)));
  const n = 28;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    const cx = x + w / 2 + Math.cos(a) * (w / 2) * (0.96 + R() * 0.04);
    const cy = y + h / 2 + Math.sin(a) * (h / 2) * (0.96 + R() * 0.04);
    // squircle-ish
    const sx = Math.sign(Math.cos(a)) * Math.pow(Math.abs(Math.cos(a)), 0.45);
    const sy = Math.sign(Math.sin(a)) * Math.pow(Math.abs(Math.sin(a)), 0.45);
    pts.push([x + w / 2 + sx * (w / 2 - 4) * (0.97 + R() * 0.03), y + h / 2 + sy * (h / 2 - 4) * (0.97 + R() * 0.03)]);
    void cx; void cy; void r;
  }
  ctx.beginPath(); pts.forEach((p, i) => i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])); ctx.closePath();
  ctx.fillStyle = color; ctx.fill();
  ctx.restore();
  rc.polygon(pts, o({ roughness: 1.2, strokeWidth: 2, stroke: 'rgba(34,24,48,.55)' }));
}

// ---------- icons (also used for places on planets) ----------
// Each draws inside a box at (x,y) with size s.
const ICONS = {
  cauldron(rc, c, x, y, s) {
    rc.ellipse(x + s * .5, y + s * .62, s * .7, s * .55, o({ fill: '#3b2f4a', fillStyle: 'solid' }));
    rc.ellipse(x + s * .5, y + s * .4, s * .72, s * .16, o({ fill: '#7bd37a', fillStyle: 'solid' }));
    [[.38, .26, .1], [.55, .2, .08], [.64, .3, .06]].forEach(([a, b, d]) => rc.circle(x + s * a, y + s * b, s * d, o({ fill: '#b8f2a8', fillStyle: 'solid', strokeWidth: 2 })));
    rc.line(x + s * .25, y + s * .9, x + s * .3, y + s * .82, o()); rc.line(x + s * .75, y + s * .9, x + s * .7, y + s * .82, o());
  },
  crystal(rc, c, x, y, s) {
    rc.circle(x + s * .5, y + s * .42, s * .6, o({ fill: '#b9a4ff', fillStyle: 'hachure', hachureGap: 6 }));
    rc.polygon([[x + s * .28, y + s * .88], [x + s * .72, y + s * .88], [x + s * .62, y + s * .7], [x + s * .38, y + s * .7]], o({ fill: '#9a5a1a', fillStyle: 'solid' }));
    rc.arc(x + s * .42, y + s * .34, s * .2, s * .2, Math.PI, Math.PI * 1.5, false, o({ stroke: '#fff', strokeWidth: 3 }));
  },
  ghost(rc, c, x, y, s) {
    rc.path(`M${x + s * .22} ${y + s * .88} L${x + s * .22} ${y + s * .42} Q${x + s * .5} ${y - s * .05} ${x + s * .78} ${y + s * .42} L${x + s * .78} ${y + s * .88} L${x + s * .65} ${y + s * .78} L${x + s * .5} ${y + s * .9} L${x + s * .36} ${y + s * .78} Z`, o({ fill: '#fff', fillStyle: 'solid' }));
    rc.circle(x + s * .4, y + s * .45, s * .08, o({ fill: INK, fillStyle: 'solid' })); rc.circle(x + s * .6, y + s * .45, s * .08, o({ fill: INK, fillStyle: 'solid' }));
  },
  candy(rc, c, x, y, s) {
    ['#e06a3b', '#f2c14e', '#b9a4ff', '#7bd37a'].forEach((col, i) => rc.circle(x + s * (.32 + i * .12), y + s * (.42 - (i % 2) * .08), s * .16, o({ fill: col, fillStyle: 'solid', strokeWidth: 2 })));
    rc.path(`M${x + s * .12} ${y + s * .48} Q${x + s * .5} ${y + s * 1.05} ${x + s * .88} ${y + s * .48} Z`, o({ fill: '#c8323c', fillStyle: 'hachure', hachureGap: 5 }));
  },
  globe(rc, c, x, y, s) {
    rc.circle(x + s * .5, y + s * .42, s * .62, o({ fill: 'rgba(150,200,255,.35)', fillStyle: 'solid' }));
    rc.polygon([[x + s * .5, y + s * .24], [x + s * .38, y + s * .56], [x + s * .62, y + s * .56]], o({ fill: '#4f8a3c', fillStyle: 'solid', strokeWidth: 2 }));
    rc.rectangle(x + s * .26, y + s * .72, s * .48, s * .16, o({ fill: '#9a5a1a', fillStyle: 'solid' }));
    for (let i = 0; i < 7; i++) rc.circle(x + s * (.3 + (i * .37) % .4), y + s * (.2 + (i * .23) % .35), s * .04, o({ fill: '#fff', fillStyle: 'solid', strokeWidth: 1 }));
  },
  cocoa(rc, c, x, y, s) {
    rc.rectangle(x + s * .22, y + s * .4, s * .46, s * .48, o({ fill: '#e8a25a', fillStyle: 'hachure', hachureGap: 6 }));
    rc.arc(x + s * .7, y + s * .62, s * .26, s * .26, -Math.PI / 2, Math.PI / 2, false, o());
    [.32, .45, .58].forEach(a => rc.curve([[x + s * a, y + s * .34], [x + s * (a + .05), y + s * .24], [x + s * a, y + s * .14], [x + s * (a + .04), y + s * .05]], o({ strokeWidth: 2, stroke: '#8a7a9a' })));
  },
  lamp(rc, c, x, y, s) {
    { const pts = []; const cx = x + s * .5, cy = y + s * .36, R1 = s * .26;
      for (let k = 0; k <= 20; k++) { const a = Math.PI * .35 + k / 20 * Math.PI * 1.3; pts.push([cx + Math.cos(a) * R1, cy - Math.sin(a) * R1]); }
      for (let k = 20; k >= 0; k--) { const a = Math.PI * .35 + k / 20 * Math.PI * 1.3; pts.push([cx + s * .1 + Math.cos(a) * R1 * .78, cy - Math.sin(a) * R1 * .86]); }
      rc.polygon(pts, o({ fill: '#f2d34b', fillStyle: 'solid' })); }
    rc.line(x + s * .5, y + s * .62, x + s * .5, y + s * .86, o()); rc.ellipse(x + s * .5, y + s * .88, s * .4, s * .1, o({ fill: INK, fillStyle: 'solid' }));
  },
  plant(rc, c, x, y, s) {
    rc.polygon([[x + s * .3, y + s * .62], [x + s * .7, y + s * .62], [x + s * .62, y + s * .92], [x + s * .38, y + s * .92]], o({ fill: '#c96a3a', fillStyle: 'solid' }));
    [[-.25, .2], [-.1, .1], [.08, .08], [.22, .22]].forEach(([dx, dy]) => rc.curve([[x + s * .5, y + s * .62], [x + s * (.5 + dx * .6), y + s * (.4 + dy)], [x + s * (.5 + dx), y + s * dy]], o({ stroke: '#4f8a3c', strokeWidth: 5 })));
  },
  rug(rc, c, x, y, s) {
    rc.ellipse(x + s * .5, y + s * .6, s * .9, s * .45, o({ fill: '#b9a4ff', fillStyle: 'zigzag', hachureGap: 7 }));
    rc.circle(x + s * .5, y + s * .58, s * .22, o({ fill: '#8f76e8', fillStyle: 'solid' })); rc.ellipse(x + s * .5, y + s * .6, s * .42, s * .1, o({ stroke: '#f2c14e', strokeWidth: 3 }));
  },
  record(rc, c, x, y, s) {
    rc.rectangle(x + s * .14, y + s * .55, s * .72, s * .32, o({ fill: '#9a5a1a', fillStyle: 'hachure' }));
    rc.ellipse(x + s * .46, y + s * .55, s * .55, s * .2, o({ fill: INK, fillStyle: 'solid' }));
    rc.line(x + s * .7, y + s * .5, x + s * .82, y + s * .2, o()); rc.path(`M${x + s * .82} ${y + s * .2} L${x + s * .98} ${y + s * .08} L${x + s * .96} ${y + s * .34} Z`, o({ fill: '#f2c14e', fillStyle: 'solid' }));
  },
  wallpaper(rc, c, x, y, s, col = '#5b8def') {
    rc.rectangle(x + s * .12, y + s * .18, s * .76, s * .62, o({ fill: col, fillStyle: 'solid' }));
    rc.path(`M${x + s * .12} ${y + s * .7} Q${x + s * .35} ${y + s * .45} ${x + s * .55} ${y + s * .66} Q${x + s * .72} ${y + s * .5} ${x + s * .88} ${y + s * .62} L${x + s * .88} ${y + s * .8} L${x + s * .12} ${y + s * .8} Z`, o({ fill: 'rgba(34,24,48,.55)', fillStyle: 'hachure', hachureGap: 5 }));
    rc.circle(x + s * .7, y + s * .34, s * .14, o({ fill: '#fff4c2', fillStyle: 'solid' }));
  },
  key(rc, c, x, y, s) {
    rc.circle(x + s * .3, y + s * .5, s * .32, o({ fill: '#f2c14e', fillStyle: 'hachure' })); rc.circle(x + s * .3, y + s * .5, s * .1, o());
    rc.line(x + s * .46, y + s * .5, x + s * .9, y + s * .5, o({ strokeWidth: 5 }));
    rc.line(x + s * .78, y + s * .5, x + s * .78, y + s * .64, o({ strokeWidth: 4 })); rc.line(x + s * .88, y + s * .5, x + s * .88, y + s * .6, o({ strokeWidth: 4 }));
  },
  book(rc, c, x, y, s, col = '#c8323c') {
    rc.rectangle(x + s * .2, y + s * .14, s * .58, s * .72, o({ fill: col, fillStyle: 'hachure', hachureGap: 6 }));
    rc.line(x + s * .3, y + s * .14, x + s * .3, y + s * .86, o()); rc.rectangle(x + s * .4, y + s * .3, s * .3, s * .14, o({ fill: PAPER, fillStyle: 'solid', strokeWidth: 2 }));
  },
  fire(rc, c, x, y, s) {
    rc.line(x + s * .2, y + s * .88, x + s * .8, y + s * .72, o({ strokeWidth: 7, stroke: '#7a4a2a' })); rc.line(x + s * .2, y + s * .72, x + s * .8, y + s * .88, o({ strokeWidth: 7, stroke: '#7a4a2a' }));
    rc.path(`M${x + s * .5} ${y + s * .1} Q${x + s * .82} ${y + s * .45} ${x + s * .62} ${y + s * .76} Q${x + s * .5} ${y + s * .82} ${x + s * .38} ${y + s * .76} Q${x + s * .2} ${y + s * .48} ${x + s * .5} ${y + s * .1} Z`, o({ fill: '#f08a4b', fillStyle: 'solid' }));
    rc.path(`M${x + s * .5} ${y + s * .38} Q${x + s * .64} ${y + s * .58} ${x + s * .5} ${y + s * .74} Q${x + s * .38} ${y + s * .6} ${x + s * .5} ${y + s * .38} Z`, o({ fill: '#f2d34b', fillStyle: 'solid', strokeWidth: 2 }));
  },
  cap(rc, c, x, y, s) {
    rc.polygon([[x + s * .5, y + s * .2], [x + s * .95, y + s * .4], [x + s * .5, y + s * .6], [x + s * .05, y + s * .4]], o({ fill: INK, fillStyle: 'solid' }));
    rc.path(`M${x + s * .25} ${y + s * .5} L${x + s * .25} ${y + s * .74} Q${x + s * .5} ${y + s * .9} ${x + s * .75} ${y + s * .74} L${x + s * .75} ${y + s * .5}`, o({ fill: '#3b2f4a', fillStyle: 'solid' }));
    rc.line(x + s * .9, y + s * .42, x + s * .9, y + s * .7, o({ stroke: '#f2c14e' }));
  },
  gear(rc, c, x, y, s) {
    for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; rc.line(x + s * .5 + Math.cos(a) * s * .26, y + s * .5 + Math.sin(a) * s * .26, x + s * .5 + Math.cos(a) * s * .42, y + s * .5 + Math.sin(a) * s * .42, o({ strokeWidth: 9, stroke: '#4a5d70' })); }
    rc.circle(x + s * .5, y + s * .5, s * .56, o({ fill: '#9fb4c7', fillStyle: 'solid' })); rc.circle(x + s * .5, y + s * .5, s * .18, o({ fill: PAPER, fillStyle: 'solid' }));
  },
  coin(rc, c, x, y, s) {
    [.72, .6, .48].forEach(b => rc.ellipse(x + s * .5, y + s * b, s * .6, s * .2, o({ fill: '#f2c14e', fillStyle: 'solid' })));
    rc.circle(x + s * .5, y + s * .28, s * .36, o({ fill: '#f2c14e', fillStyle: 'hachure' }));
  },
  brush(rc, c, x, y, s) {
    rc.line(x + s * .8, y + s * .12, x + s * .38, y + s * .6, o({ strokeWidth: 8, stroke: '#9a5a1a' }));
    rc.path(`M${x + s * .38} ${y + s * .56} Q${x + s * .18} ${y + s * .66} ${x + s * .14} ${y + s * .9} Q${x + s * .4} ${y + s * .86} ${x + s * .46} ${y + s * .66} Z`, o({ fill: '#ec92c4', fillStyle: 'solid' }));
  },
  note(rc, c, x, y, s) {
    rc.ellipse(x + s * .32, y + s * .76, s * .26, s * .18, o({ fill: INK, fillStyle: 'solid' })); rc.ellipse(x + s * .72, y + s * .66, s * .26, s * .18, o({ fill: INK, fillStyle: 'solid' }));
    rc.line(x + s * .44, y + s * .74, x + s * .44, y + s * .18, o({ strokeWidth: 4 })); rc.line(x + s * .84, y + s * .64, x + s * .84, y + s * .1, o({ strokeWidth: 4 }));
    rc.line(x + s * .44, y + s * .18, x + s * .84, y + s * .1, o({ strokeWidth: 8 }));
  },
  bulb(rc, c, x, y, s) {
    rc.circle(x + s * .5, y + s * .4, s * .5, o({ fill: '#f2d34b', fillStyle: 'solid' }));
    rc.rectangle(x + s * .4, y + s * .64, s * .2, s * .18, o({ fill: '#9fb4c7', fillStyle: 'cross-hatch', hachureGap: 4 }));
    [[0, -1], [.8, -.6], [-.8, -.6], [1, .1], [-1, .1]].forEach(([dx, dy]) => rc.line(x + s * (.5 + dx * .32), y + s * (.4 + dy * .32), x + s * (.5 + dx * .44), y + s * (.4 + dy * .44), o({ strokeWidth: 2 })));
  },
  drop(rc, c, x, y, s) {
    rc.path(`M${x + s * .5} ${y + s * .1} Q${x + s * .86} ${y + s * .55} ${x + s * .7} ${y + s * .78} Q${x + s * .5} ${y + s * .96} ${x + s * .3} ${y + s * .78} Q${x + s * .14} ${y + s * .55} ${x + s * .5} ${y + s * .1} Z`, o({ fill: '#ec92c4', fillStyle: 'hachure', hachureGap: 5 }));
  },
  chart(rc, c, x, y, s) {
    [[.18, .5], [.4, .32], [.62, .14]].forEach(([a, b], i) => rc.rectangle(x + s * a, y + s * b + s * .1, s * .16, s * (.76 - b), o({ fill: ['#3fb7b0', '#f2c14e', '#c8323c'][i], fillStyle: 'solid' })));
    rc.line(x + s * .1, y + s * .88, x + s * .9, y + s * .88, o());
  },
  chat(rc, c, x, y, s) {
    rc.path(`M${x + s * .12} ${y + s * .2} L${x + s * .88} ${y + s * .2} L${x + s * .88} ${y + s * .66} L${x + s * .44} ${y + s * .66} L${x + s * .26} ${y + s * .86} L${x + s * .28} ${y + s * .66} L${x + s * .12} ${y + s * .66} Z`, o({ fill: '#8f76e8', fillStyle: 'solid' }));
    [.34, .5, .66].forEach(a => rc.circle(x + s * a, y + s * .43, s * .07, o({ fill: PAPER, fillStyle: 'solid', strokeWidth: 1 })));
  },
  house(rc, c, x, y, s) {
    rc.rectangle(x + s * .2, y + s * .45, s * .6, s * .45, o({ fill: '#e8a25a', fillStyle: 'hachure', hachureGap: 6 }));
    rc.polygon([[x + s * .12, y + s * .48], [x + s * .5, y + s * .12], [x + s * .88, y + s * .48]], o({ fill: '#9b5a33', fillStyle: 'solid' }));
    rc.rectangle(x + s * .43, y + s * .64, s * .14, s * .26, o({ fill: INK, fillStyle: 'solid' })); rc.rectangle(x + s * .26, y + s * .55, s * .12, s * .1, o({ fill: '#ffe08a', fillStyle: 'solid', strokeWidth: 2 }));
    rc.curve([[x + s * .7, y + s * .3], [x + s * .74, y + s * .16], [x + s * .7, y + s * .04]], o({ strokeWidth: 2, stroke: '#8a7a9a' }));
  },
  blocks(rc, c, x, y, s) {
    rc.rectangle(x + s * .14, y + s * .52, s * .34, s * .34, o({ fill: '#3fb7b0', fillStyle: 'solid' }));
    rc.rectangle(x + s * .48, y + s * .52, s * .34, s * .34, o({ fill: '#f5e6a3', fillStyle: 'hachure' }));
    rc.rectangle(x + s * .31, y + s * .18, s * .34, s * .34, o({ fill: '#1d5f6b', fillStyle: 'cross-hatch', hachureGap: 6 }));
  },
  clouds(rc, c, x, y, s) {
    rc.rectangle(x + s * .1, y + s * .72, s * .5, s * .12, o({ fill: '#ffd36b', fillStyle: 'solid' })); rc.rectangle(x + s * .5, y + s * .48, s * .38, s * .12, o({ fill: '#ffd36b', fillStyle: 'solid' }));
    [[.3, .3, .3], [.48, .24, .34], [.66, .3, .28]].forEach(([a, b, d]) => rc.circle(x + s * a, y + s * b, s * d, o({ fill: '#fff', fillStyle: 'solid' })));
    rc.circle(x + s * .3, y + s * .62, s * .14, o({ fill: '#ec92c4', fillStyle: 'solid' }));
  },
  comet(rc, c, x, y, s) {
    [[.2, 3], [.32, 5], [.44, 7]].forEach(([d, w], i) => rc.line(x + s * .1, y + s * (.18 + i * .12), x + s * .6, y + s * .58, o({ strokeWidth: w, stroke: ['#b9a4ff', '#ec92c4', '#f2d34b'][i] })));
    rc.circle(x + s * .66, y + s * .64, s * .3, o({ fill: '#ffd36b', fillStyle: 'solid' }));
  },
  cave(rc, c, x, y, s) {
    rc.path(`M${x + s * .06} ${y + s * .9} Q${x + s * .1} ${y + s * .2} ${x + s * .5} ${y + s * .14} Q${x + s * .9} ${y + s * .2} ${x + s * .94} ${y + s * .9} Z`, o({ fill: '#6b6a7a', fillStyle: 'hachure', hachureGap: 6 }));
    rc.path(`M${x + s * .28} ${y + s * .9} Q${x + s * .3} ${y + s * .46} ${x + s * .5} ${y + s * .44} Q${x + s * .7} ${y + s * .46} ${x + s * .72} ${y + s * .9} Z`, o({ fill: INK, fillStyle: 'solid' }));
    [['#3fb7b0', .42, .78], ['#ec92c4', .56, .72], ['#f2d34b', .5, .84]].forEach(([col, a, b]) => rc.polygon([[x + s * a, y + s * (b - .08)], [x + s * (a + .05), y + s * b], [x + s * a, y + s * (b + .06)], [x + s * (a - .05), y + s * b]], o({ fill: col, fillStyle: 'solid', strokeWidth: 1.5 })));
  },
  telescope(rc, c, x, y, s) {
    rc.polygon([[x + s * .14, y + s * .48], [x + s * .76, y + s * .18], [x + s * .84, y + s * .34], [x + s * .2, y + s * .62]], o({ fill: '#6b5bd6', fillStyle: 'hachure', hachureGap: 5 }));
    rc.line(x + s * .48, y + s * .44, x + s * .3, y + s * .92, o({ strokeWidth: 4 })); rc.line(x + s * .48, y + s * .44, x + s * .66, y + s * .92, o({ strokeWidth: 4 }));
    rc.circle(x + s * .88, y + s * .12, s * .1, o({ fill: '#ffd36b', fillStyle: 'solid', strokeWidth: 2 }));
  },
  stall(rc, c, x, y, s, col = '#c8323c') {
    rc.rectangle(x + s * .16, y + s * .46, s * .68, s * .44, o({ fill: '#c9925a', fillStyle: 'hachure', hachureGap: 7 }));
    for (let i = 0; i < 4; i++) rc.polygon([[x + s * (.1 + i * .2), y + s * .26], [x + s * (.3 + i * .2), y + s * .26], [x + s * (.3 + i * .2), y + s * .44], [x + s * (.2 + i * .2), y + s * .5], [x + s * (.1 + i * .2), y + s * .44]], o({ fill: i % 2 ? PAPER : col, fillStyle: 'solid', strokeWidth: 2 }));
    rc.line(x + s * .16, y + s * .26, x + s * .16, y + s * .9, o()); rc.line(x + s * .84, y + s * .26, x + s * .84, y + s * .9, o());
    rc.rectangle(x + s * .3, y + s * .08, s * .4, s * .14, o({ fill: PAPER, fillStyle: 'solid', strokeWidth: 2 }));
  },
  heartjar(rc, c, x, y, s) {
    rc.rectangle(x + s * .24, y + s * .28, s * .52, s * .62, o({ fill: 'rgba(180,220,255,.4)', fillStyle: 'solid' })); rc.rectangle(x + s * .28, y + s * .16, s * .44, s * .12, o({ fill: '#9a5a1a', fillStyle: 'solid' }));
    rc.path(`M${x + s * .5} ${y + s * .78} C${x + s * .2} ${y + s * .58} ${x + s * .32} ${y + s * .36} ${x + s * .5} ${y + s * .5} C${x + s * .68} ${y + s * .36} ${x + s * .8} ${y + s * .58} ${x + s * .5} ${y + s * .78} Z`, o({ fill: '#ec4f7a', fillStyle: 'solid' }));
  },
  medal(rc, c, x, y, s) {
    rc.polygon([[x + s * .3, y + s * .06], [x + s * .44, y + s * .06], [x + s * .56, y + s * .44], [x + s * .42, y + s * .44]], o({ fill: '#c8323c', fillStyle: 'solid' }));
    rc.polygon([[x + s * .7, y + s * .06], [x + s * .56, y + s * .06], [x + s * .44, y + s * .44], [x + s * .58, y + s * .44]], o({ fill: '#5b8def', fillStyle: 'solid' }));
    rc.circle(x + s * .5, y + s * .64, s * .44, o({ fill: '#f2c14e', fillStyle: 'solid' })); rc.circle(x + s * .5, y + s * .64, s * .26, o({ fill: '#f2c14e', fillStyle: 'hachure', hachureGap: 4 }));
  },
  shelf(rc, c, x, y, s) {
    rc.rectangle(x + s * .1, y + s * .1, s * .8, s * .8, o({ fill: '#9a5a1a', fillStyle: 'hachure', hachureGap: 8 }));
    ['#c8323c', '#5b8def', '#f2c14e', '#3fb7b0', '#ec92c4', '#8f76e8'].forEach((col, i) => rc.rectangle(x + s * (.16 + i * .11), y + s * (i % 2 ? .22 : .18), s * .09, s * (i % 2 ? .26 : .3), o({ fill: col, fillStyle: 'solid', strokeWidth: 2 })));
    rc.line(x + s * .1, y + s * .5, x + s * .9, y + s * .5, o()); ['#f2c14e', '#4f8a3c', '#e06a3b'].forEach((col, i) => rc.rectangle(x + s * (.2 + i * .2), y + s * .6, s * .14, s * .24, o({ fill: col, fillStyle: 'solid', strokeWidth: 2 })));
  },
  swords(rc, c, x, y, s) {
    rc.line(x + s * .15, y + s * .85, x + s * .85, y + s * .15, o({ strokeWidth: 6, stroke: '#cfd6e0' })); rc.line(x + s * .85, y + s * .85, x + s * .15, y + s * .15, o({ strokeWidth: 6, stroke: '#cfd6e0' }));
    rc.line(x + s * .22, y + s * .62, x + s * .38, y + s * .78, o({ strokeWidth: 5 })); rc.line(x + s * .78, y + s * .62, x + s * .62, y + s * .78, o({ strokeWidth: 5 }));
  },
  card(rc, c, x, y, s) {
    rc.rectangle(x + s * .26, y + s * .1, s * .48, s * .7, o({ fill: '#ffd36b', fillStyle: 'hachure', hachureGap: 6 }));
    rc.path(`M${x + s * .5} ${y + s * .58} C${x + s * .32} ${y + s * .44} ${x + s * .38} ${y + s * .28} ${x + s * .5} ${y + s * .38} C${x + s * .62} ${y + s * .28} ${x + s * .68} ${y + s * .44} ${x + s * .5} ${y + s * .58} Z`, o({ fill: '#ec4f7a', fillStyle: 'solid', strokeWidth: 2 }));
  },
  question(rc, c, x, y, s) {
    rc.circle(x + s * .5, y + s * .5, s * .8, o({ fill: '#6b5bd6', fillStyle: 'hachure', hachureGap: 7 }));
    c.font = `700 ${s * .6}px ${HAND}`; c.fillStyle = PAPER; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('?', x + s * .5, y + s * .54);
  },
  ship(rc, c, x, y, s) {
    rc.path(`M${x + s * .06} ${y + s * .55} Q${x + s * .3} ${y + s * .38} ${x + s * .8} ${y + s * .48} L${x + s * .8} ${y + s * .6} Q${x + s * .3} ${y + s * .66} ${x + s * .06} ${y + s * .55} Z`, o({ fill: PAPER, fillStyle: 'solid' }));
    rc.path(`M${x + s * .6} ${y + s * .48} Q${x + s * .64} ${y + s * .2} ${x + s * .56} ${y + s * .12} Q${x + s * .74} ${y + s * .24} ${x + s * .74} ${y + s * .48} Z`, o({ fill: '#8f76e8', fillStyle: 'solid', strokeWidth: 2 }));
  },
};

export function drawIcon(ctx, kind, x, y, s, col) {
  const rc = rough.canvas(ctx.canvas);
  (ICONS[kind] || ICONS.question)(rc, ctx, x, y, s, col);
}

export function iconCanvas(kind, size = 160, col) {
  const c = makeCanvas(size, size); drawIcon(c.getContext('2d'), kind, size * .06, size * .06, size * .88, col); return c;
}

// A paper sticker with a doodle and a hand-written label, used for places on planets.
export function placeSticker(kind, label, col) {
  const W = 420, H = 470; const c = makeCanvas(W, H); const ctx = c.getContext('2d'); const rc = rough.canvas(c);
  paperBlob(rc, ctx, 16, 16, W - 32, H - 32);
  drawIcon(ctx, kind, 70, 46, 280, col);
  ctx.fillStyle = INK; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  let fs = 46; ctx.font = `700 ${fs}px ${HAND}`;
  while (ctx.measureText(label).width > W - 70 && fs > 26) { fs -= 2; ctx.font = `700 ${fs}px ${HAND}`; }
  const lines = wrap(ctx, label, W - 70).slice(0, 2);
  lines.forEach((l, i) => ctx.fillText(l, W / 2, 370 + (i - (lines.length - 1) / 2) * fs * 1.0));
  rc.line(W * .25, 412, W * .75, 410, o({ strokeWidth: 2 }));
  return c;
}

// A sticker that wraps a sketch image (already a paper cutout) with an optional label sign under it.
export function signCanvas(text, { color = PAPER, ink = INK, size = 56 } = {}) {
  const ctx0 = makeCanvas(10, 10).getContext('2d'); ctx0.font = `700 ${size}px ${HAND}`;
  const tw = Math.ceil(ctx0.measureText(text).width);
  const W = tw + size * 1.4, H = size * 1.9; const c = makeCanvas(W, H); const ctx = c.getContext('2d'); const rc = rough.canvas(c);
  ctx.fillStyle = color;
  rc.rectangle(8, 8, W - 16, H - 16, o({ fill: color, fillStyle: 'solid', strokeWidth: 3, stroke: ink, roughness: 1.4 }));
  ctx.fillStyle = ink; ctx.font = `700 ${size}px ${HAND}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText(text, W / 2, H / 2 + size * .08);
  return c;
}

// Game cover art, drawn per game from its motif and genre colours.
const MOTIFS = {
  swords: 'swords', waves: null, ball: null, tower: null, lantern: null, moon: null, eye: null, skull: null, hills: null, boat: null, sun: null, moth: null,
  cup: 'cocoa', letter: null, house: 'house', snow: 'globe', fold: null, blocks: 'blocks', gear: 'gear', mirror: null, moonhop: null, comet: 'comet', city: null, clouds: 'clouds',
};
function motifDraw(rc, c, m, x, y, s, col) {
  const R = rand(hashStr(m));
  switch (m) {
    case 'waves': for (let i = 0; i < 4; i++) rc.curve([[x, y + s * (.45 + i * .12)], [x + s * .25, y + s * (.38 + i * .12)], [x + s * .5, y + s * (.47 + i * .12)], [x + s * .75, y + s * (.38 + i * .12)], [x + s, y + s * (.46 + i * .12)]], o({ stroke: CHALK, strokeWidth: 4 }));
      rc.line(x + s * .35, y + s * .1, x + s * .62, y + s * .42, o({ stroke: '#cfd6e0', strokeWidth: 5 })); rc.line(x + s * .66, y + s * .1, x + s * .4, y + s * .42, o({ stroke: '#cfd6e0', strokeWidth: 5 })); break;
    case 'ball': rc.circle(x + s * .5, y + s * .5, s * .56, o({ fill: '#cfe9ff', fillStyle: 'cross-hatch', hachureGap: 8 }));
      for (let i = 0; i < 5; i++) rc.line(x + s * .5, y + s * .5, x + s * (.5 + Math.cos(i * 1.3) * .46), y + s * (.5 + Math.sin(i * 1.3) * .46), o({ stroke: CHALK, strokeWidth: 2 })); break;
    case 'tower': rc.rectangle(x + s * .36, y + s * .3, s * .28, s * .6, o({ fill: CHALK, fillStyle: 'hachure', hachureGap: 6 }));
      for (let i = 0; i < 3; i++) rc.rectangle(x + s * (.34 + i * .12), y + s * .2, s * .08, s * .1, o({ fill: CHALK, fillStyle: 'solid' }));
      rc.line(x + s * .2, y + s * .9, x + s * .8, y + s * .9, o({ stroke: CHALK })); rc.line(x + s * .5, y + s * .5, x + s * .6, y + s * .7, o({ stroke: INK })); break;
    case 'lantern': rc.rectangle(x + s * .36, y + s * .32, s * .28, s * .4, o({ fill: '#ffd36b', fillStyle: 'solid' })); rc.arc(x + s * .5, y + s * .32, s * .2, s * .2, Math.PI, 0, false, o({ stroke: CHALK }));
      rc.circle(x + s * .5, y + s * .52, s * .9, o({ stroke: 'rgba(255,211,107,.35)', strokeWidth: 3 })); break;
    case 'moon': rc.circle(x + s * .66, y + s * .3, s * .3, o({ fill: '#efe7c8', fillStyle: 'solid' }));
      for (let i = 0; i < 5; i++) { const tx = x + s * (.1 + i * .2); rc.polygon([[tx, y + s * .92], [tx + s * .08, y + s * (.5 + R() * .1)], [tx + s * .16, y + s * .92]], o({ fill: '#0f1712', fillStyle: 'solid', stroke: CHALK, strokeWidth: 2 })); } break;
    case 'eye': rc.ellipse(x + s * .5, y + s * .5, s * .8, s * .4, o({ fill: CHALK, fillStyle: 'solid' })); rc.circle(x + s * .5, y + s * .5, s * .26, o({ fill: '#3b6b4f', fillStyle: 'solid' })); rc.circle(x + s * .5, y + s * .5, s * .1, o({ fill: INK, fillStyle: 'solid' })); break;
    case 'skull': rc.circle(x + s * .5, y + s * .42, s * .5, o({ fill: CHALK, fillStyle: 'solid' })); rc.rectangle(x + s * .38, y + s * .58, s * .24, s * .18, o({ fill: CHALK, fillStyle: 'solid' }));
      rc.circle(x + s * .41, y + s * .42, s * .12, o({ fill: INK, fillStyle: 'solid' })); rc.circle(x + s * .59, y + s * .42, s * .12, o({ fill: INK, fillStyle: 'solid' })); break;
    case 'hills': rc.circle(x + s * .7, y + s * .25, s * .2, o({ fill: '#f2d34b', fillStyle: 'solid' }));
      rc.path(`M${x} ${y + s * .9} Q${x + s * .25} ${y + s * .4} ${x + s * .55} ${y + s * .75} Q${x + s * .78} ${y + s * .5} ${x + s} ${y + s * .7} L${x + s} ${y + s} L${x} ${y + s} Z`, o({ fill: '#4f8a3c', fillStyle: 'hachure', hachureGap: 6, stroke: CHALK })); break;
    case 'boat': rc.path(`M${x + s * .2} ${y + s * .62} L${x + s * .8} ${y + s * .62} L${x + s * .7} ${y + s * .76} L${x + s * .3} ${y + s * .76} Z`, o({ fill: '#9a5a1a', fillStyle: 'solid', stroke: CHALK }));
      rc.polygon([[x + s * .5, y + s * .14], [x + s * .5, y + s * .58], [x + s * .78, y + s * .58]], o({ fill: CHALK, fillStyle: 'solid' })); rc.curve([[x, y + s * .82], [x + s * .5, y + s * .78], [x + s, y + s * .84]], o({ stroke: CHALK })); break;
    case 'sun': rc.circle(x + s * .5, y + s * .45, s * .4, o({ fill: '#f2d34b', fillStyle: 'hachure', hachureGap: 5 }));
      for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2; rc.line(x + s * .5 + Math.cos(a) * s * .26, y + s * .45 + Math.sin(a) * s * .26, x + s * .5 + Math.cos(a) * s * .38, y + s * .45 + Math.sin(a) * s * .38, o({ stroke: CHALK, strokeWidth: 3 })); } break;
    case 'moth': rc.ellipse(x + s * .34, y + s * .45, s * .36, s * .5, o({ fill: '#efe0c0', fillStyle: 'hachure', hachureGap: 5 })); rc.ellipse(x + s * .66, y + s * .45, s * .36, s * .5, o({ fill: '#efe0c0', fillStyle: 'hachure', hachureGap: 5 }));
      rc.ellipse(x + s * .5, y + s * .5, s * .1, s * .4, o({ fill: INK, fillStyle: 'solid' })); break;
    case 'letter': rc.rectangle(x + s * .16, y + s * .3, s * .68, s * .44, o({ fill: CHALK, fillStyle: 'solid' })); rc.linearPath([[x + s * .16, y + s * .3], [x + s * .5, y + s * .56], [x + s * .84, y + s * .3]], o()); break;
    case 'fold': rc.polygon([[x + s * .2, y + s * .2], [x + s * .8, y + s * .2], [x + s * .8, y + s * .8], [x + s * .2, y + s * .8]], o({ fill: CHALK, fillStyle: 'solid' })); rc.polygon([[x + s * .5, y + s * .2], [x + s * .8, y + s * .2], [x + s * .5, y + s * .5]], o({ fill: '#3fb7b0', fillStyle: 'solid' }));
      rc.line(x + s * .2, y + s * .5, x + s * .95, y + s * .35, o({ stroke: '#ffd36b', strokeWidth: 5 })); break;
    case 'mirror': rc.ellipse(x + s * .5, y + s * .45, s * .5, s * .66, o({ fill: '#cfe9ff', fillStyle: 'hachure', hachureGap: 6, stroke: CHALK })); rc.line(x + s * .5, y + s * .78, x + s * .5, y + s * .95, o({ stroke: CHALK, strokeWidth: 5 })); break;
    case 'moonhop': rc.circle(x + s * .62, y + s * .3, s * .36, o({ fill: '#efe7c8', fillStyle: 'cross-hatch', hachureGap: 7 })); rc.rectangle(x + s * .1, y + s * .78, s * .3, s * .08, o({ fill: CHALK, fillStyle: 'solid' }));
      rc.rectangle(x + s * .2, y + s * .62, s * .1, s * .14, o({ fill: '#ec92c4', fillStyle: 'solid' })); break;
    case 'city': for (let i = 0; i < 6; i++) { const h = .3 + R() * .45; rc.rectangle(x + s * (.05 + i * .15), y + s * (1 - h), s * .13, s * h, o({ fill: i % 2 ? '#28408f' : '#3557b0', fillStyle: 'hachure', hachureGap: 5, stroke: CHALK })); }
      rc.circle(x + s * .8, y + s * .22, s * .18, o({ fill: '#ffd36b', fillStyle: 'solid' })); break;
    default: { const k = MOTIFS[m]; if (k) ICONS[k](rc, c, x, y, s, col); else rc.circle(x + s * .5, y + s * .5, s * .5, o({ fill: col, fillStyle: 'hachure' })); }
  }
}

export function coverCanvas(game, colors) {
  const W = 360, H = 480; const c = makeCanvas(W, H); const ctx = c.getContext('2d'); const rc = rough.canvas(c);
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, colors[1]); g.addColorStop(1, colors[0]);
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  // paper grain + hatching
  const R = rand(hashStr(game.id));
  ctx.globalAlpha = .18;
  for (let i = 0; i < 26; i++) { const x = R() * W, y = R() * H * .7; rc.line(x, y, x + 30, y - 30, o({ stroke: CHALK, strokeWidth: 1.5, roughness: 2 })); }
  ctx.globalAlpha = 1;
  for (let i = 0; i < 18; i++) rc.circle(R() * W, R() * H * .5, 3 + R() * 4, o({ fill: CHALK, fillStyle: 'solid', strokeWidth: 0, stroke: 'transparent' }));
  motifDraw(rc, ctx, game.motif, 40, 40, 280, colors[2]);
  // title
  ctx.fillStyle = 'rgba(20,10,30,.55)'; ctx.fillRect(0, H - 128, W, 128);
  ctx.fillStyle = CHALK; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  let fs = 44; ctx.font = `700 ${fs}px ${HAND}`;
  let lines = wrap(ctx, game.title, W - 40);
  while (lines.length > 2 && fs > 28) { fs -= 3; ctx.font = `700 ${fs}px ${HAND}`; lines = wrap(ctx, game.title, W - 40); }
  lines.slice(0, 2).forEach((l, i) => ctx.fillText(l, W / 2, H - 78 + (i - (Math.min(lines.length, 2) - 1) / 2) * fs * 1.02));
  ctx.font = `400 22px ${HAND}`; ctx.globalAlpha = .8; ctx.fillText(game.dev, W / 2, H - 22); ctx.globalAlpha = 1;
  rc.rectangle(6, 6, W - 12, H - 12, o({ stroke: CHALK, strokeWidth: 3 }));
  return c;
}

// A game card standing on a planet: the cover on a paper sticker.
export function gameSticker(game, colors) {
  const cov = coverCanvas(game, colors);
  const W = 300, H = 380; const c = makeCanvas(W, H); const ctx = c.getContext('2d'); const rc = rough.canvas(c);
  paperBlob(rc, ctx, 8, 8, W - 16, H - 16);
  ctx.save(); ctx.translate(W / 2, H / 2); ctx.rotate((hashStr(game.id) % 7 - 3) * .01);
  ctx.drawImage(cov, -120, -160, 240, 320); ctx.restore();
  return { sticker: c, cover: cov };
}

// ---------- planet textures ----------
const SYMBOLS = {
  pvp: 'swords', horror: 'skull', open: 'flower', cozy: 'house', puzzle: 'square', platformer: 'platform',
  discovery: 'qmark', shop: 'coin', home: 'heart', dev: 'gear',
};
export function planetTexture(p) {
  const W = 1024, H = 512; const c = makeCanvas(W, H); const ctx = c.getContext('2d'); const rc = rough.canvas(c);
  const R = rand(hashStr(p.id));
  const [base, dark, accent] = p.colors;
  ctx.fillStyle = base; ctx.fillRect(0, 0, W, H);
  // big soft bands
  if (p.ring || p.kind === 'home') {
    for (let i = 0; i < 6; i++) { const y = 40 + i * 78 + R() * 20; ctx.globalAlpha = .35; rc.rectangle(-20, y, W + 40, 18 + R() * 26, o({ fill: i % 2 ? dark : accent, fillStyle: 'hachure', hachureGap: 7, hachureAngle: -20, stroke: 'transparent', strokeWidth: 0 })); }
    ctx.globalAlpha = 1;
  }
  // hatched continents
  for (let i = 0; i < 9; i++) {
    const x = R() * W, y = 60 + R() * (H - 120), w = 80 + R() * 220, h = 40 + R() * 110;
    ctx.globalAlpha = .55;
    rc.ellipse(x, y, w, h, o({ fill: dark, fillStyle: R() > .5 ? 'hachure' : 'cross-hatch', hachureGap: 6 + R() * 5, hachureAngle: -40 + R() * 80, stroke: 'transparent', strokeWidth: 0, fillWeight: 2 }));
    if (x + w / 2 > W) rc.ellipse(x - W, y, w, h, o({ fill: dark, fillStyle: 'hachure', hachureGap: 8, stroke: 'transparent', strokeWidth: 0, fillWeight: 2 }));
  }
  ctx.globalAlpha = 1;
  // craters and pencil marks
  for (let i = 0; i < 14; i++) { const x = R() * W, y = 70 + R() * (H - 140), d = 14 + R() * 46; rc.circle(x, y, d, o({ stroke: 'rgba(34,24,48,.55)', strokeWidth: 2, roughness: 2 })); rc.arc(x + d * .1, y + d * .1, d * .7, d * .7, 0, Math.PI * .8, false, o({ stroke: 'rgba(255,255,255,.35)', strokeWidth: 2 })); }
  // symbols
  const sym = SYMBOLS[p.genre || p.kind];
  for (let i = 0; i < 16; i++) {
    const x = R() * W, y = 90 + R() * (H - 180), s = 18 + R() * 16;
    ctx.globalAlpha = .75; const col = accent;
    switch (sym) {
      case 'swords': rc.line(x - s, y + s, x + s, y - s, o({ stroke: CHALK, strokeWidth: 3 })); rc.line(x - s * .4, y + s * .1, x + s * .1, y + s * .6, o({ stroke: CHALK, strokeWidth: 3 })); break;
      case 'skull': rc.circle(x, y, s * 1.2, o({ fill: col, fillStyle: 'solid', strokeWidth: 2 })); rc.circle(x - s * .25, y, s * .3, o({ fill: INK, fillStyle: 'solid', strokeWidth: 1 })); rc.circle(x + s * .25, y, s * .3, o({ fill: INK, fillStyle: 'solid', strokeWidth: 1 })); break;
      case 'flower': for (let k = 0; k < 5; k++) rc.circle(x + Math.cos(k * 1.26) * s * .5, y + Math.sin(k * 1.26) * s * .5, s * .6, o({ fill: k % 2 ? '#fff' : col, fillStyle: 'solid', strokeWidth: 1.5 })); rc.circle(x, y, s * .4, o({ fill: '#f2d34b', fillStyle: 'solid', strokeWidth: 1 })); break;
      case 'house': rc.rectangle(x - s * .5, y - s * .2, s, s * .7, o({ fill: col, fillStyle: 'solid', strokeWidth: 2 })); rc.polygon([[x - s * .7, y - s * .2], [x, y - s * .8], [x + s * .7, y - s * .2]], o({ fill: dark, fillStyle: 'solid', strokeWidth: 2 })); break;
      case 'square': rc.rectangle(x - s * .5, y - s * .5, s, s, o({ fill: col, fillStyle: 'hachure', strokeWidth: 2, hachureGap: 4 })); break;
      case 'platform': rc.rectangle(x - s, y, s * 2, s * .4, o({ fill: col, fillStyle: 'solid', strokeWidth: 2 })); break;
      case 'qmark': ctx.font = `700 ${s * 1.6}px ${HAND}`; ctx.fillStyle = col; ctx.fillText('?', x, y); break;
      case 'coin': rc.circle(x, y, s, o({ fill: col, fillStyle: 'solid', strokeWidth: 2 })); rc.circle(x, y, s * .5, o({ strokeWidth: 1.5 })); break;
      case 'heart': rc.path(`M${x} ${y + s * .5} C${x - s} ${y - s * .2} ${x - s * .4} ${y - s * .8} ${x} ${y - s * .2} C${x + s * .4} ${y - s * .8} ${x + s} ${y - s * .2} ${x} ${y + s * .5} Z`, o({ fill: col, fillStyle: 'solid', strokeWidth: 2 })); break;
      case 'gear': rc.circle(x, y, s, o({ fill: col, fillStyle: 'cross-hatch', strokeWidth: 2, hachureGap: 4 })); break;
    }
  }
  ctx.globalAlpha = 1;
  // pole shading so the seams vanish
  const gT = ctx.createLinearGradient(0, 0, 0, 70); gT.addColorStop(0, dark); gT.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = gT; ctx.fillRect(0, 0, W, 70);
  const gB = ctx.createLinearGradient(0, H - 70, 0, H); gB.addColorStop(0, 'rgba(0,0,0,0)'); gB.addColorStop(1, dark); ctx.fillStyle = gB; ctx.fillRect(0, H - 70, W, 70);
  return c;
}

export function ringTexture(colors) {
  const W = 512, H = 64; const c = makeCanvas(W, H); const ctx = c.getContext('2d'); const rc = rough.canvas(c);
  ctx.clearRect(0, 0, W, H);
  for (let i = 0; i < 5; i++) rc.rectangle(i * 6, 4 + i * 11, W, 8, o({ fill: i % 2 ? colors[2] : CHALK, fillStyle: 'hachure', hachureGap: 4, hachureAngle: 70, stroke: 'transparent', strokeWidth: 0, fillWeight: 2 }));
  return c;
}

// hand-drawn sparkle for stars
export function starSprite(color = CHALK) {
  const S = 64; const c = makeCanvas(S, S); const ctx = c.getContext('2d'); const rc = rough.canvas(c);
  rc.path(`M32 6 Q35 29 58 32 Q35 35 32 58 Q29 35 6 32 Q29 29 32 6 Z`, o({ fill: color, fillStyle: 'solid', stroke: color, strokeWidth: 1.5, roughness: 1.2 }));
  return c;
}
export function dotSprite() {
  const S = 64; const c = makeCanvas(S, S); const ctx = c.getContext('2d');
  const g = ctx.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.25, 'rgba(255,255,255,.6)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, S, S); return c;
}

// painted night sky with pencil hatching
export function nebulaTexture() {
  const W = 2048, H = 1024; const c = makeCanvas(W, H); const ctx = c.getContext('2d'); const rc = rough.canvas(c);
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#0c0618'); g.addColorStop(.5, '#170c2e'); g.addColorStop(1, '#0a0614'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  const R = rand(42);
  const blobs = ['rgba(143,118,232,.22)', 'rgba(236,146,196,.16)', 'rgba(91,141,239,.18)', 'rgba(63,183,176,.12)', 'rgba(242,193,78,.08)'];
  for (let i = 0; i < 22; i++) {
    const x = R() * W, y = H * .2 + R() * H * .6, r = 120 + R() * 320; const col = blobs[i % blobs.length];
    const rg = ctx.createRadialGradient(x, y, 0, x, y, r); rg.addColorStop(0, col); rg.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = rg; ctx.fillRect(x - r, y - r, r * 2, r * 2);
  }
  ctx.globalAlpha = .1;
  for (let i = 0; i < 40; i++) { const x = R() * W, y = H * .25 + R() * H * .5; rc.ellipse(x, y, 160 + R() * 300, 50 + R() * 120, o({ fill: CHALK, fillStyle: 'hachure', hachureGap: 9, hachureAngle: -25, stroke: 'transparent', strokeWidth: 0, fillWeight: 1 })); }
  ctx.globalAlpha = 1;
  for (let i = 0; i < 900; i++) { ctx.fillStyle = `rgba(243,234,216,${.15 + R() * .6})`; const s = R() < .97 ? 1.2 : 2.4; ctx.fillRect(R() * W, R() * H, s, s); }
  return c;
}

// a sky for planet surfaces
export function skyTexture(sky) {
  const W = 1024, H = 512; const c = makeCanvas(W, H); const ctx = c.getContext('2d'); const rc = rough.canvas(c);
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, sky[0]); g.addColorStop(.62, sky[1]); g.addColorStop(1, sky[0]); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  const R = rand(hashStr(sky.join()));
  ctx.globalAlpha = .12;
  for (let i = 0; i < 26; i++) rc.ellipse(R() * W, H * .3 + R() * H * .35, 120 + R() * 240, 30 + R() * 60, o({ fill: CHALK, fillStyle: 'hachure', hachureGap: 8, stroke: 'transparent', strokeWidth: 0 }));
  ctx.globalAlpha = 1;
  for (let i = 0; i < 260; i++) { ctx.fillStyle = `rgba(243,234,216,${.2 + R() * .6})`; ctx.fillRect(R() * W, R() * H * .55, 1.5, 1.5); }
  return c;
}

// little decoration props for planet surfaces
export function propSprite(kind, colors) {
  const S = 160; const c = makeCanvas(S, S); const ctx = c.getContext('2d'); const rc = rough.canvas(c);
  const [base, dark, accent] = colors;
  switch (kind) {
    case 'grave': rc.path(`M50 150 L50 70 Q80 30 110 70 L110 150 Z`, o({ fill: '#a9a79a', fillStyle: 'hachure', hachureGap: 6, stroke: CHALK })); rc.line(70, 90, 90, 90, o({ stroke: INK })); rc.line(80, 80, 80, 115, o({ stroke: INK })); break;
    case 'deadtree': rc.line(80, 155, 80, 60, o({ stroke: CHALK, strokeWidth: 6 })); rc.line(80, 90, 45, 55, o({ stroke: CHALK, strokeWidth: 4 })); rc.line(80, 80, 118, 40, o({ stroke: CHALK, strokeWidth: 4 })); rc.line(60, 70, 50, 40, o({ stroke: CHALK, strokeWidth: 3 })); break;
    case 'sword': rc.line(80, 150, 80, 40, o({ stroke: '#d9dee6', strokeWidth: 7 })); rc.line(55, 60, 105, 60, o({ stroke: CHALK, strokeWidth: 6 })); rc.ellipse(80, 150, 70, 20, o({ fill: '#6b6a7a', fillStyle: 'solid', stroke: CHALK })); break;
    case 'banner': rc.line(50, 155, 50, 20, o({ stroke: CHALK, strokeWidth: 4 })); rc.polygon([[52, 24], [130, 40], [52, 64]], o({ fill: base, fillStyle: 'solid', stroke: CHALK })); break;
    case 'flower': rc.curve([[80, 155], [72, 110], [80, 70]], o({ stroke: '#4f8a3c', strokeWidth: 5 })); for (let k = 0; k < 6; k++) rc.circle(80 + Math.cos(k) * 18, 60 + Math.sin(k) * 18, 28, o({ fill: k % 2 ? base : '#fff', fillStyle: 'solid', stroke: CHALK, strokeWidth: 2 })); rc.circle(80, 60, 20, o({ fill: '#f2d34b', fillStyle: 'solid', strokeWidth: 1 })); break;
    case 'tree': rc.line(80, 155, 80, 90, o({ stroke: '#7a4a2a', strokeWidth: 8 })); rc.circle(80, 70, 80, o({ fill: '#4f8a3c', fillStyle: 'hachure', hachureGap: 6, stroke: CHALK })); break;
    case 'lamp': rc.line(80, 155, 80, 50, o({ stroke: CHALK, strokeWidth: 4 })); rc.rectangle(66, 30, 28, 30, o({ fill: '#ffd36b', fillStyle: 'solid', stroke: CHALK })); break;
    case 'mushroom': rc.rectangle(70, 100, 20, 55, o({ fill: '#fbe3b8', fillStyle: 'solid', stroke: CHALK })); rc.path('M32 108 Q80 28 128 108 Z', o({ fill: accent === '#fbe3b8' ? '#c8323c' : base, fillStyle: 'solid', stroke: CHALK })); rc.circle(64, 84, 12, o({ fill: '#fff', fillStyle: 'solid', strokeWidth: 1 })); rc.circle(96, 92, 10, o({ fill: '#fff', fillStyle: 'solid', strokeWidth: 1 })); break;
    case 'cube': rc.rectangle(45, 75, 70, 70, o({ fill: base, fillStyle: 'cross-hatch', hachureGap: 7, stroke: CHALK })); break;
    case 'gearprop': ICONS.gear(rc, ctx, 20, 30, 120); break;
    case 'platform': rc.rectangle(25, 90, 110, 22, o({ fill: accent, fillStyle: 'solid', stroke: CHALK })); rc.line(80, 112, 80, 155, o({ stroke: CHALK, strokeWidth: 3 })); break;
    case 'cloud': [[55, 90, 50], [80, 78, 60], [105, 90, 48]].forEach(([x, y, d]) => rc.circle(x, y, d, o({ fill: '#fff', fillStyle: 'solid', stroke: CHALK }))); break;
    case 'crystal': rc.polygon([[80, 30], [105, 90], [80, 150], [55, 90]], o({ fill: base, fillStyle: 'hachure', hachureGap: 5, stroke: CHALK })); break;
    case 'coin': rc.circle(80, 100, 60, o({ fill: '#f2c14e', fillStyle: 'solid', stroke: CHALK })); rc.circle(80, 100, 30, o({ stroke: INK })); break;
    case 'antenna': rc.line(80, 155, 80, 40, o({ stroke: CHALK, strokeWidth: 4 })); rc.line(55, 155, 80, 90, o({ stroke: CHALK, strokeWidth: 3 })); rc.line(105, 155, 80, 90, o({ stroke: CHALK, strokeWidth: 3 })); rc.circle(80, 36, 18, o({ fill: '#ec4f7a', fillStyle: 'solid', stroke: CHALK })); break;
    default: rc.circle(80, 100, 50, o({ fill: base, fillStyle: 'hachure', stroke: CHALK }));
  }
  return c;
}
