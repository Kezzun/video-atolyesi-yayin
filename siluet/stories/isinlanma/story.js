// Işınlanma : "Peki ya ışınlanabilseydin?" Silüet What-If, dikey 1080x1920, 24 fps (Video Atölyesi, 8 Aralık 2026).
// Hook: güç iş başında (trafik -> göz kapanır -> ofis) -> tanık (patron kahvesini döker) -> sayı (100+ saat / 0)
//       -> başlık -> bedel (her hücrenin bilgisi, evrenin yaşı x 350.000) -> soru.
import * as THREE from 'three';
import { card, lerp, clamp01, smoother, ramp, rng, mix, vgrad } from '/engine/src/layer.js';
import { Stick, walk } from '/engine/src/stick.js';
import { CamPath } from '/engine/src/camera.js';
import { BARS, tightAt, barCues, tightColor } from '/engine/src/bars.js';
import { groupWords, drawCaption } from '/engine/src/captions.js';
import * as P from './paint.js';
import * as Rm from './room.js';
import { drawHeld, mugPose } from './props.js';

export const NAME = 'isinlanma'; export const FPS = 24; export const DUR = 42; export const VERTICAL = true;
const V0 = .4;                                   // the voice starts here
export const LINES = [['L01', V0]];
const SH = [[0, 'trafik'], [4.8, 'yuz'], [7.5, 'ofis'], [8.75, 'patron'], [11.75, 'kart'], [17.05, 'kart2'], [18.95, 'baslik'],
  [21.7, 'sorun'], [28.2, 'evren'], [33.75, 'yolda'], [37.1, 'son']];
const SETA = ['trafik', 'yuz', 'baslik', 'son'], SETB = ['ofis', 'patron'], SETC = ['kart', 'kart2', 'sorun', 'yolda'], SETD = ['evren'];
const TIGHT = [[4.85, 7.9], [23.2, 27.9]];
export const CUES = [];
const shotAt = t => { let i = 0; while (i + 1 < SH.length && SH[i + 1][0] <= t) i++; return i; };
const W = {};
const MORNING = new THREE.Color('#e2c6b4'), OFFICE = new THREE.Color('#f0e2d2');
const tintGroup = (grp, col) => grp.traverse(o => { if (o.isMesh && !o.userData.keep && !o.userData.person && o.material.color) o.material.color.copy(col); });
const HF = "'Inter', 'Fira Sans', sans-serif";

// ------------------------------------------------------------------ painters for this story
function car(g, w, h, col, seed = 1) {
  const R = rng(seed), y0 = h * .28;
  g.fillStyle = col; g.beginPath(); g.roundRect(w * .02, h * .42, w * .96, h * .38, h * .1); g.fill();              // body
  g.beginPath(); g.moveTo(w * .2, h * .44); g.quadraticCurveTo(w * .27, y0 - h * .02, w * .36, y0); g.lineTo(w * .66, y0);
  g.quadraticCurveTo(w * .74, y0, w * .8, h * .44); g.closePath(); g.fill();                                          // cabin
  g.fillStyle = '#2b3550'; g.beginPath(); g.moveTo(w * .25, h * .43); g.quadraticCurveTo(w * .3, y0 + h * .05, w * .37, y0 + h * .05); g.lineTo(w * .49, y0 + h * .05); g.lineTo(w * .49, h * .43); g.closePath(); g.fill();
  g.beginPath(); g.moveTo(w * .52, h * .43); g.lineTo(w * .52, y0 + h * .05); g.lineTo(w * .65, y0 + h * .05); g.quadraticCurveTo(w * .72, y0 + h * .06, w * .76, h * .43); g.closePath(); g.fill();
  if (R() < .7) { g.fillStyle = '#0d0a12'; g.beginPath(); g.arc(w * (.4 + R() * .05), h * .38, h * .06, 0, 7); g.fill(); }   // driver
  g.fillStyle = 'rgba(0,0,0,.25)'; g.fillRect(w * .02, h * .66, w * .96, h * .05);
  g.fillStyle = '#ff5a3c'; g.fillRect(w * .015, h * .48, w * .035, h * .08);                                          // brake light
  g.fillStyle = '#ffe7b0'; g.fillRect(w * .95, h * .5, w * .03, h * .06);
  for (const x of [.22, .78]) { g.fillStyle = '#0d0a12'; g.beginPath(); g.arc(w * x, h * .8, h * .14, 0, 7); g.fill(); g.fillStyle = '#5a5266'; g.beginPath(); g.arc(w * x, h * .8, h * .06, 0, 7); g.fill(); }
}
function bus(g, w, h) {
  g.fillStyle = '#c9603e'; g.beginPath(); g.roundRect(w * .01, h * .08, w * .98, h * .78, h * .08); g.fill();
  g.fillStyle = '#e8d9bf'; g.fillRect(w * .01, h * .58, w * .98, h * .07);
  g.fillStyle = '#2b3550'; for (let i = 0; i < 7; i++) g.fillRect(w * (.05 + i * .13), h * .18, w * .11, h * .3);
  g.fillStyle = '#0d0a12'; for (let i = 0; i < 9; i++) { g.beginPath(); g.arc(w * (.09 + i * .1), h * .38, h * .045, 0, 7); g.fill(); }
  for (const x of [.15, .82]) { g.fillStyle = '#0d0a12'; g.beginPath(); g.arc(w * x, h * .86, h * .12, 0, 7); g.fill(); }
  g.fillStyle = '#ff5a3c'; g.fillRect(w * .01, h * .62, w * .015, h * .12);
}
function ground(g, w, h) {           // canvas top = far edge (z -20), bottom = near (z +10)
  g.fillStyle = '#4b3f55'; g.fillRect(0, 0, w, h * .36);
  g.fillStyle = '#2c2433'; g.fillRect(0, h * .36, w, h * .26);
  g.fillStyle = 'rgba(240,220,190,.35)'; for (let x = 0; x < w; x += w / 18) g.fillRect(x, h * .49, w / 36, h * .006);
  g.fillStyle = '#5c4d63'; g.fillRect(0, h * .62, w, h * .38);
  g.fillStyle = '#6d5c72'; g.fillRect(0, h * .615, w, h * .012);
  g.strokeStyle = 'rgba(0,0,0,.18)'; g.lineWidth = 2; for (let x = 0; x < w; x += w / 50) { g.beginPath(); g.moveTo(x, h * .63); g.lineTo(x, h); g.stroke(); }
}
function shelter(g, w, h) {
  g.fillStyle = '#1b1526'; g.fillRect(w * .03, h * .06, w * .04, h * .94); g.fillRect(w * .93, h * .06, w * .04, h * .94);
  g.fillRect(0, 0, w, h * .08);
  g.fillStyle = 'rgba(170,190,230,.18)'; g.fillRect(w * .07, h * .1, w * .86, h * .6);
  g.fillStyle = '#b98a4a'; g.fillRect(w * .62, h * .14, w * .26, h * .42);                     // a lit ad panel (no brand)
  g.fillStyle = '#f6e3bc'; g.beginPath(); g.arc(w * .75, h * .3, w * .07, 0, 7); g.fill();
  g.fillStyle = '#1b1526'; g.fillRect(w * .12, h * .64, w * .46, h * .05);                     // bench
  g.fillStyle = '#f2c27e'; g.font = `900 ${h * .07}px ${HF}`; g.fillText('DURAK', w * .14, h * .055 + h * .0);
}
function buildings(g, w, h) {
  const R = rng(21); let x = 0;
  while (x < w) {
    const bw = w * (.07 + R() * .06), bh = h * (.45 + R() * .5), col = mix('#3a3152', '#4a3a5c', R());
    g.fillStyle = col; g.fillRect(x, h - bh, bw + 2, bh);
    g.fillStyle = 'rgba(0,0,0,.18)'; g.fillRect(x + bw * .9, h - bh, bw * .1, bh);
    const cs = 3 + Math.floor(R() * 2), rs = Math.floor(bh / (h * .07));
    for (let r = 1; r < rs; r++) for (let c = 0; c < cs; c++) {
      const lit = R() < .22; g.fillStyle = lit ? '#f3c98a' : '#262036'; g.globalAlpha = lit ? .85 : 1;
      g.fillRect(x + (c + .25) * bw / cs, h - bh + r * h * .07 - h * .035, bw / cs * .5, h * .04);
    }
    g.globalAlpha = 1;
    if (R() < .3) { g.fillStyle = '#c96a4a'; g.fillRect(x + bw * .1, h - h * .09, bw * .8, h * .09); g.fillStyle = '#f6d39a'; g.fillRect(x + bw * .15, h - h * .075, bw * .7, h * .05); }   // a shop
    x += bw + w * .004;
  }
}
function starfield(g, w, h) {
  g.fillStyle = vgrad(g, 0, 0, h, [[0, '#04050f'], [.5, '#0b0d26'], [1, '#160f2c']]); g.fillRect(0, 0, w, h);
  const R = rng(9);
  for (let i = 0; i < 1500; i++) { g.globalAlpha = .2 + R() * .8; g.fillStyle = R() < .2 ? '#ffd9b0' : '#dfe6ff'; g.beginPath(); g.arc(R() * w, R() * h, (.5 + R() * R() * 2.2) * w / 2000, 0, 7); g.fill(); }
  g.globalAlpha = 1;
  for (let i = 0; i < 5; i++) { const gr = g.createRadialGradient(R() * w, R() * h, 0, R() * w, R() * h, w * .25); gr.addColorStop(0, 'rgba(120,80,170,.18)'); gr.addColorStop(1, 'rgba(120,80,170,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); }
}
function galaxy(g, w, h) {
  const cx = w / 2, cy = h / 2, R = rng(4);
  for (let i = 0; i < 2600; i++) {
    const arm = i % 2, r = Math.pow(R(), .7) * w * .48, a = r / (w * .1) + arm * Math.PI + (R() - .5) * .6;
    g.globalAlpha = .15 + R() * .5; g.fillStyle = R() < .5 ? '#ffe0b8' : '#b8c4ff';
    g.beginPath(); g.arc(cx + Math.cos(a) * r, cy + Math.sin(a) * r * .42, (1 + R() * 2.5) * w / 1500, 0, 7); g.fill();
  }
  g.globalAlpha = 1;
}
function cardBg(g, w, h) {
  const gr = g.createRadialGradient(w / 2, h * .5, 0, w / 2, h * .5, h * .6); gr.addColorStop(0, '#2a3460'); gr.addColorStop(.55, '#151b38'); gr.addColorStop(1, '#070a18');
  g.fillStyle = gr; g.fillRect(0, 0, w, h);
}

// ------------------------------------------------------------------ setup
let GROUPS = [];
export async function setup(ctx) {
  const { scene } = ctx;
  await document.fonts.load(`900 64px Inter`); await document.fonts.load(`700 64px 'Fira Sans'`);
  const words = (await (await fetch(ctx.base + 'voice/words.json')).json()).words.map(w => ({ ...w, start: w.start + V0, end: w.end + V0 }));
  GROUPS = groupWords(words);

  // ---------------- SET A: morning street, bus stop, traffic jam (x = 0)
  const A = new THREE.Group(); scene.add(A); W.A = A;
  W.sky = card(A, 260, 160, (g, w, h) => P.sky(g, w, h, 'dawn'), { pos: [0, 40, -120], px: 8, order: 0 }); W.sky.userData.keep = true;
  W.sun = card(A, 26, 26, (g, w, h) => P.glow(g, w, h, '255,236,200', .22), { pos: [9, 26, -100], px: 20, add: true, order: 2, opacity: .9 }); W.sun.userData.keep = true; W.sun.material.color.setScalar(1.5);
  W.rays = card(A, 120, 120, (g, w, h) => P.rays(g, w, h), { pos: [9, 26, -99], px: 8, add: true, order: 3, opacity: .25 }); W.rays.userData.keep = true;
  card(A, 220, 40, (g, w, h) => P.skyline(g, w, h, { seed: 3, col: '#3b3358', lit: .02, minH: .3, maxH: .9 }), { pos: [0, 17, -60], px: 10, order: 4 });
  card(A, 70, 26, buildings, { pos: [0, 12.5, -11], px: 40, order: 5 });
  card(A, 60, 30, ground, { pos: [0, 0, -5], rot: [-Math.PI / 2, 0, 0], px: 40, order: 4 });
  // the jam: far lane (bus + cars) and near lane
  W.cars = [];
  const cols = ['#7a5a8a', '#3f6f8a', '#b8735a', '#5d7d6a', '#8d4a5a', '#c9a15a', '#4c5c9a'];
  card(A, 10, 3.2, bus, { pos: [2.5, 1.65, -7.2], px: 60, order: 6 });
  for (let i = 0; i < 7; i++) { const c = card(A, 4.2, 1.6, (g, w, h) => car(g, w, h, cols[i], i + 3), { pos: [-14 + i * 4.6, .8, -7.0], px: 70, order: 6 }); W.cars.push({ m: c, x0: c.position.x }); }
  for (let i = 0; i < 9; i++) { const c = card(A, 4.2, 1.6, (g, w, h) => car(g, w, h, cols[(i + 3) % 7], i + 11), { pos: [-17 + i * 4.5, .8, -3.4], px: 80, order: 7 }); W.cars.push({ m: c, x0: c.position.x }); }
  W.shelter = card(A, 4.2, 2.8, shelter, { pos: [-.4, 1.4, -.9], px: 120, order: 8 });
  card(A, 3.2, 9, P.lampPost, { pos: [-3.4, 4.5, 2.6], px: 50, order: 30 });
  card(A, 5, 7, (g, w, h) => P.tree(g, w, h, 5), { pos: [4.2, 3.5, -1.4], px: 50, order: 9 });
  W.sunPool = card(A, 12, 8, (g, w, h) => P.glow(g, w, h, '255,200,140', .05), { pos: [1, 3, -10.9], px: 20, add: true, order: 6, opacity: .5 }); W.sunPool.userData.keep = true;
  // people waiting
  const person = (o, x, z, flip) => { const s = new Stick(A, { order: 12, rimDir: [-1, -.3], px: 220, ...o }); s.mesh.userData.person = true; s.at(x, 0, z, flip); return s; };
  W.me = person({ height: 1.74, hood: '#36b39b', hoodDark: '#21806f', px: 420 }, .45, .3, false);
  W.crowd = [
    person({ height: 1.8, hood: '#e3a23c', hoodDark: '#b07a26', hat: 'beanie', hatColor: '#d0464f' }, -1.55, .1, false),
    person({ height: 1.66, hood: '#8a6fc9', hoodDark: '#5e4a96' }, -.7, -.25, true),
    person({ height: 1.78, hood: '#d0605a', hoodDark: '#984540', hat: 'cap', hatColor: '#3a6f86' }, 1.45, -.1, true),
    person({ height: 1.7, hood: '#5aa66e', hoodDark: '#3d7a4e' }, 2.35, .25, true),
  ];
  // sparkle for the vanishing (A) and the arrival (B)
  W.sparkA = card(A, 2.4, 3.4, (g, w, h) => P.glow(g, w, h, '170,220,255', .12), { pos: [.45, 1.1, .35], px: 60, add: true, order: 20, opacity: 0 }); W.sparkA.userData.keep = true;

  // ---------------- SET B: the office (x = 1000)
  const B = new THREE.Group(); B.position.set(1000, 0, 0); scene.add(B); W.B = B;
  card(B, 60, 30, (g, w, h) => P.sky(g, w, h, 'dawn'), { pos: [3, 8, -40], px: 12, order: 0 }).userData.keep = true;
  card(B, 70, 14, (g, w, h) => P.skyline(g, w, h, { seed: 31, col: '#3a3158', lit: .05, minH: .3, maxH: 1, bw: [.04, .09] }), { pos: [3, 2.5, -30], px: 14, order: 2 });
  card(B, Rm.ROOM.W, Rm.ROOM.H, Rm.wall, { pos: [0, Rm.ROOM.H / 2, -4], px: 160, order: 5 });
  card(B, 12, 8, Rm.floor, { pos: [0, 0, 0], rot: [-Math.PI / 2, 0, 0], px: 100, order: 4 });
  card(B, 2.6, 1.0, Rm.desk, { pos: [1.15, .5, -2.3], px: 300, order: 12 });
  card(B, 2.6, .62, Rm.deskTop, { pos: [1.15, .8, -2.61], rot: [-Math.PI / 2, 0, 0], px: 300, order: 12 });
  card(B, .55, .75, Rm.lamp, { pos: [2.05, 1.172, -2.7], px: 500, order: 13 });
  { const d = card(B, .56, .36, Rm.laptopDeck, { pos: [.9, .806, -2.55], px: 1300, order: 13 }); d.rotation.set(-Math.PI / 2, 0, 0);
    const s = card(B, .56, .37, (g, w, h) => Rm.laptopScreen(g, w, h, { on: true, kana: '✓', romaji: 'e-posta', prog: .7, count: '09:00' }), { pos: [.9, .99, -2.72], px: 1500, order: 14 }); s.rotation.set(-.2, 0, 0); }
  W.chair = card(B, Rm.CHAIR.w, Rm.CHAIR.h, Rm.chair, { pos: [-.3, Rm.CHAIR.h / 2, -2.5], px: 420, order: 8 });
  card(B, 1.6, 2.4, (g, w, h) => P.tree(g, w, h, 8, '#2e5a4c'), { pos: [-3.0, 1.2, -3.2], px: 120, order: 9 });
  W.boss = new Stick(B, { order: 16, height: 1.8, hood: '#3a4a7a', hoodDark: '#26325a', hoodBack: false, strings: false, apron: null, rimDir: [1, -.3], px: 420, extra: (g, J, tx, ty, px, sil, when) => drawHeld(W.held, g, J, tx, ty, px, sil, when) });
  W.boss.mesh.userData.person = true; W.boss.at(1.05, 0, -1.3, true);
  W.me2 = new Stick(B, { order: 15, height: 1.74, hood: '#36b39b', hoodDark: '#21806f', rimDir: [1, -.3], px: 420 }); W.me2.mesh.userData.person = true; W.me2.at(-.7, 0, -1.0);
  W.sparkB = card(B, 2.6, 3.6, (g, w, h) => P.glow(g, w, h, '170,220,255', .12), { pos: [-.7, 1.1, -.95], px: 60, add: true, order: 20, opacity: 0 }); W.sparkB.userData.keep = true;
  W.ring = card(B, 2.2, 2.2, (g, w, h) => { g.strokeStyle = 'rgba(190,230,255,.9)'; g.lineWidth = w * .03; g.beginPath(); g.arc(w / 2, h / 2, w * .44, 0, 7); g.stroke(); }, { pos: [-.7, .02, -1.0], rot: [-Math.PI / 2, 0, 0], px: 200, add: true, order: 19, opacity: 0 }); W.ring.userData.keep = true;
  W.drops = [];
  for (let i = 0; i < 14; i++) { const m = card(B, .05, .07, (g, w, h) => { g.fillStyle = '#6b3a24'; g.beginPath(); g.ellipse(w / 2, h / 2, w / 2, h / 2, 0, 0, 7); g.fill(); }, { px: 600, order: 17 }); m.userData.person = true; W.drops.push(m); }
  W.puddle = card(B, .7, .3, (g, w, h) => { g.fillStyle = '#4a2a1c'; g.beginPath(); g.ellipse(w / 2, h / 2, w / 2, h / 2, 0, 0, 7); g.fill(); }, { pos: [.7, .01, -1.05], rot: [-Math.PI / 2, 0, 0], px: 300, order: 6, opacity: 0 });

  // ---------------- SET C: the dark card (x = 2000)
  const C = new THREE.Group(); C.position.set(2000, 0, 0); scene.add(C); W.C = C;
  card(C, 22, 34, cardBg, { pos: [0, 0, -12], px: 50, order: 0 });
  W.lines = card(C, 26, 40, null, { pos: [0, 0, -11], px: 40, order: 1, noDepth: true });
  W.grid = card(C, 8, 10, null, { pos: [0, -.6, -6], px: 130, order: 2 });
  W.me3 = new Stick(C, { order: 6, height: 1.74, hood: '#36b39b', hoodDark: '#21806f', rim: '#9fd8ff', rimDir: [0, -1], rimW: .06, px: 420 }); W.me3.mesh.userData.person = true; W.me3.at(0, -1.6, -4);
  W.glowC = card(C, 3.4, 4.4, (g, w, h) => P.glow(g, w, h, '150,210,255', .1), { pos: [0, -.7, -4.05], px: 50, add: true, order: 5, opacity: 0 }); W.glowC.userData.keep = true;
  { const n = 1600, pos = new Float32Array(n * 3), R = rng(17), seeds = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { seeds[i * 3] = (R() - .5) * .55; seeds[i * 3 + 1] = R(); seeds[i * 3 + 2] = R(); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    W.bits = new THREE.Points(geo, new THREE.PointsMaterial({ color: '#bfe6ff', size: .035, transparent: true, opacity: .9, depthWrite: false, blending: THREE.AdditiveBlending }));
    W.bits.renderOrder = 7; C.add(W.bits); W.bitSeeds = seeds; }

  // ---------------- SET D: the universe (x = 3000)
  const Dg = new THREE.Group(); Dg.position.set(3000, 0, 0); scene.add(Dg); W.D = Dg;
  card(Dg, 60, 90, starfield, { pos: [0, 0, -40], px: 30, order: 0 });
  W.gal = card(Dg, 14, 14, galaxy, { pos: [-1.5, 3.5, -16], px: 110, add: true, order: 2 });
  W.gal2 = card(Dg, 6, 6, galaxy, { pos: [3, -4, -20], px: 110, add: true, order: 2, opacity: .6 }); W.gal2.rotation.z = 1.2;
  card(Dg, 10, 10, (g, w, h) => P.glow(g, w, h, '255,210,170', .08), { pos: [-1.5, 3.5, -15.9], px: 30, add: true, order: 3, opacity: .7 });
  W.planet = card(Dg, 3, 3, (g, w, h) => { const gr = g.createRadialGradient(w * .35, h * .35, 0, w / 2, h / 2, w / 2); gr.addColorStop(0, '#9ab4ff'); gr.addColorStop(1, '#1d2552'); g.fillStyle = gr; g.beginPath(); g.arc(w / 2, h / 2, w / 2 - 2, 0, 7); g.fill(); }, { pos: [2.2, -2.4, -9], px: 160, order: 4 });

  // ---------------- cameras
  const a = (x, y, z) => [x, y, z], b = (x, y, z) => [x + 1000, y, z], c = (x, y, z) => [x + 2000, y, z], d = (x, y, z) => [x + 3000, y, z];
  W.path = new CamPath([
    { t: 0, pos: a(.5, 1.7, 7.2), look: a(.3, 2.3, -6), fov: 58, push: 1.2, drift: [-.05, 0, 0] },
    { t: 4.8, move: 'cut', pos: a(1.05, 1.62, 2.55), look: a(.42, 1.48, .3), fov: 40, push: 1.6 },
    { t: 7.5, move: 'cut', pos: b(.25, 1.6, 4.4), look: b(.1, 1.35, -2), fov: 58, push: 1.0 },
    { t: 8.75, move: 'cut', pos: b(-.15, 1.55, 1.7), look: b(.9, 1.4, -1.3), fov: 44, push: 1.2 },
    { t: 11.75, move: 'cut', pos: c(0, 0, 9), look: c(0, -.2, -8), fov: 60, push: .8 },
    { t: 17.05, move: 'cut', pos: c(0, 0, 7.6), look: c(0, -.2, -8), fov: 60, push: 1.4 },
    { t: 18.95, move: 'cut', pos: a(.2, 2.2, 15), look: a(0, 9.5, -20), fov: 66, push: -1.1, drift: [.05, .03, 0] },
    { t: 21.7, move: 'cut', pos: c(0, -.2, 4.6), look: c(0, -.5, -4), fov: 50, push: 1.3 },
    { t: 28.2, move: 'cut', pos: d(0, 0, 8), look: d(0, .5, -16), fov: 62, push: 1.5, drift: [0, .03, 0] },
    { t: 33.75, move: 'cut', pos: c(.3, -.3, 4.2), look: c(0, -.6, -4), fov: 50, push: -1.0 },
    { t: 37.1, move: 'cut', pos: a(.95, 1.55, 3.6), look: a(.35, 1.3, .2), fov: 46, push: 1.1 },
  ], { fps: FPS });

  // ---------------- sound cues
  CUES.push({ t: 1.0, s: 'horn' }, { t: 3.1, s: 'horn2' }, { t: 4.8, s: 'cut' }, { t: 7.2, s: 'zap' }, { t: 7.62, s: 'arrive' },
    { t: 8.75, s: 'cut' }, { t: 9.95, s: 'spill' }, { t: 11.75, s: 'whoosh' }, { t: 12.2, s: 'tick' }, { t: 17.05, s: 'sting' }, { t: 18.08, s: 'hit' },
    { t: 18.95, s: 'whoosh2' }, { t: 19.2, s: 'boom' }, { t: 21.7, s: 'cut' }, { t: 23.25, s: 'data' }, { t: 28.2, s: 'whoosh' }, { t: 32.4, s: 'hit' },
    { t: 33.75, s: 'whoosh2' }, { t: 37.1, s: 'cut' }, { t: 37.3, s: 'horn' });
  CUES.push(...barCues(TIGHT));
  ctx.W = W;
}

const blinkAt = (t, seed) => { const p = 2.6 + (seed % 3) * .7, x = (t + seed * .37) % p; return x < .12 ? 1 - Math.abs(x - .06) / .06 : 0; };
const focusOn = (cam, p) => Math.max(.8, new THREE.Vector3(...p).sub(cam.position).dot(cam.getWorldDirection(new THREE.Vector3())));

// ------------------------------------------------------------------ frame
export function frame(t, ctx) {
  const { cam } = ctx, name = SH[shotAt(t)][1];
  W.A.visible = SETA.includes(name); W.B.visible = SETB.includes(name); W.C.visible = SETC.includes(name); W.D.visible = SETD.includes(name);
  const look = { bars: BARS.rest, tight: tightAt(t, TIGHT, FPS), vignette: .58, grain: .022, bloom: .6, bloomAt: .8, sat: .88, contrast: 1, lift: [.045, .038, .062] };
  W.path.apply(cam, t);

  if (W.A.visible) {
    tintGroup(W.A, MORNING);
    // the jam creeps: cars move a few centimetres, then stop
    for (const [i, c] of W.cars.entries()) c.m.position.x = c.x0 + Math.max(0, Math.sin(t * .7 + i)) * .15;
    const vanish = name === 'yuz' ? smoother(ramp(t, 7.0, 7.45)) : 0;
    const back = name === 'son';
    // HERO
    if (name === 'yuz') {
      const closed = smoother(ramp(t, 6.15, 6.45));
      W.me.set({ arms: [[6, 6], [-6, -4]], head: 6 * closed }, { look: .25, expr: closed > .5 ? 'happy' : 'neutral', blink: closed > .5 ? 1 : blinkAt(t, 1) });
      W.me.mesh.material.opacity = 1 - vanish;
      W.sparkA.material.opacity = Math.sin(Math.PI * clamp01((t - 6.9) / .7)) * 1.2;
    } else if (back) {
      const open = smoother(ramp(t, 37.4, 37.6)), shrug = Math.exp(-Math.pow((t - 38.6) / .35, 2));
      W.me.set({ arms: [[10 + 60 * shrug, 70 * shrug], [-10 - 60 * shrug, -70 * shrug]], head: -4 }, { look: .5, expr: open < .5 ? 'happy' : t > 38.2 ? 'smug' : 'smile', blink: open < .5 ? 1 : blinkAt(t, 2) });
      W.me.mesh.material.opacity = 1; W.sparkA.material.opacity = Math.sin(Math.PI * clamp01((t - 37.1) / .5)) * .8;
    } else {
      W.me.set({ arms: [[6, 6], [-6, -4]], head: 2 }, { look: name === 'trafik' && t > 2.6 ? -.4 : .3, expr: t > 2.6 && t < 4.8 ? 'tired' : 'neutral', blink: blinkAt(t, 1) });
      W.me.mesh.material.opacity = name === 'baslik' ? 0 : 1; W.sparkA.material.opacity = 0;
    }
    // crowd: phone, watch, sighs
    const crowdFaces = ['tired', 'neutral', 'tired', 'neutral'];
    W.crowd.forEach((s, i) => {
      const watch = i === 1 ? Math.exp(-Math.pow(((t + .5) % 3.2 - 1.6) / .4, 2)) : 0;
      const phone = i === 0 ? 1 : 0;
      const arms = phone ? [[40, 95], [-6, -4]] : i === 1 ? [[20 + 60 * watch, 80 * watch], [-6, -4]] : [[6 + Math.sin(t + i) * 3, 6], [-6, -4]];
      s.set({ arms, head: phone ? -12 : 0, lean: i === 2 ? -3 : 0 }, { look: phone ? .5 : .3, expr: crowdFaces[i], blink: blinkAt(t, i + 4) });
    });
    const L = { trafik: { focus: focusOn(cam, [.4, 1.4, .2]), coc: 9, range: 5, nearK: 1.4 }, yuz: { focus: focusOn(cam, [.42, 1.5, .3]), coc: 16, range: 1.3, nearK: 2 },
      baslik: { focus: 20, coc: 6, range: 16, nearK: 1.2, sat: .92, tint: [1.03, .99, .95] }, son: { focus: focusOn(cam, [.42, 1.4, .3]), coc: 14, range: 1.8, nearK: 2 } };
    Object.assign(look, L[name]);
    if (name === 'yuz') look.flash = .85 * Math.exp(-Math.pow((t - 7.45) / .1, 2));
    if (name === 'son') look.fade = ramp(t, 41.3, 42);
  }

  if (W.B.visible) {
    tintGroup(W.B, OFFICE);
    // arrival: sparkle + ring, then the hero stands there, a little smug
    const arr = ramp(t, 7.5, 7.95);
    W.sparkB.material.opacity = Math.sin(Math.PI * clamp01((t - 7.5) / .9)) * 1.3;
    W.ring.material.opacity = (1 - arr) * (t > 7.5 ? 1 : 0); W.ring.scale.setScalar(.6 + arr * 1.4);
    W.me2.mesh.material.opacity = smoother(ramp(t, 7.55, 7.85));
    W.me2.set({ arms: [[8, 6], [-8, -6]], head: 0 }, { look: name === 'patron' ? .5 : .3, expr: t > 9.95 ? 'grin' : 'smile', blink: blinkAt(t, 3) });
    // boss: holds his mug, looks up, flinches at 9.9, coffee goes everywhere
    const flinch = smoother(ramp(t, 9.85, 10.05));
    const base = { lean: -6 * flinch, head: 0, hipY: .04 * flinch };
    const m = mugPose(base, .4, t, null, { steam: 1 });
    const spill = flinch * (1.6 - .4 * smoother(ramp(t, 10.6, 11.2)));
    W.held = { ...m.held, tilt: spill };
    const mouthO = t > 10.5 && t < 11.7 && Math.sin(t * 30) > -.3;
    W.boss.set({ ...m.pose, arms: [m.pose.arms[0], [-20 - 40 * flinch, -30]] }, { look: .55, expr: t > 9.8 ? (mouthO ? 'surprised' : 'o') : 'neutral', blink: t > 9.8 ? 0 : blinkAt(t, 5) });
    // the drops leave the mug's lip (boss faces left: the mug is on his left)
    W.drops.forEach((dm, i) => {
      const tf = t - 9.95 - i * .025, R = rng(i + 1), vx = -(.4 + R() * .9), vy = .4 + R() * .8;
      if (tf < 0) { dm.visible = false; return; }
      dm.visible = true; const y = 1.12 + vy * tf - 4.9 * tf * tf;
      dm.position.set(.72 + vx * tf, Math.max(.02, y), -1.1 + (R() - .5) * .2);
    });
    W.puddle.material.opacity = smoother(ramp(t, 10.3, 10.8));
    W.puddle.scale.setScalar(.5 + .5 * smoother(ramp(t, 10.3, 11)));
    const L = { ofis: { focus: focusOn(cam, [0, 1.3, -1.1]), coc: 10, range: 2.6 }, patron: { focus: focusOn(cam, [1.0, 1.4, -1.3]), coc: 14, range: 1.4, nearK: 2 } };
    Object.assign(look, L[name]);
    look.flash = .6 * Math.exp(-Math.pow((t - 7.55) / .09, 2));
  }

  if (W.C.visible) {
    drawLines(t);
    drawGrid(t, name);
    const hero = name === 'sorun' || name === 'yolda';
    W.me3.mesh.visible = hero; W.bits.visible = hero; W.glowC.material.opacity = 0;
    if (name === 'sorun') {
      const dis = smoother(ramp(t, 23.3, 27.6));
      W.me3.set({ arms: [[30 + 20 * dis, 20], [-30 - 20 * dis, -20]], head: -6 }, { look: 0, expr: t < 23.2 ? 'neutral' : 'surprised', blink: 0 });
      W.me3.mesh.material.opacity = 1 - dis * .85;
      W.glowC.material.opacity = .25 + .6 * dis;
      streamBits(t - 23.25, dis, 1);
    } else if (name === 'yolda') {
      const sh = .5 + .5 * Math.sin(t * 9);
      W.me3.set({ arms: [[14, 10], [-14, -10]], head: 0 }, { look: .2, expr: t > 36 ? 'tired' : 'smile', blink: blinkAt(t, 6) });
      W.me3.mesh.material.opacity = .22 + .12 * sh;
      W.glowC.material.opacity = .45;
      streamBits(t - 33.75 + 3, .35, .4);
    }
    Object.assign(look, { coc: hero ? 6 : 0, focus: 8.6, range: 3, vignette: .7, bloomAt: .7, bloom: .85, sat: .95 });
  }

  if (W.D.visible) {
    W.gal.rotation.z = -t * .03; W.gal2.rotation.z = 1.2 + t * .02;
    Object.assign(look, { coc: 4, focus: 24, range: 12, vignette: .75, bloomAt: .6, bloom: 1.0, sat: 1 });
  }
  return look;
}

// the hero turns into a stream of light that rises out of the frame
function streamBits(tt, k, rate) {
  const p = W.bits.geometry.attributes.position.array, S = W.bitSeeds, n = p.length / 3;
  for (let i = 0; i < n; i++) {
    const on = S[i * 3 + 2] < k;
    if (!on || tt < 0) { p[i * 3 + 1] = -99; continue; }
    const ph = (S[i * 3 + 1] + tt * rate * (.25 + S[i * 3 + 2] * .5)) % 1;
    const y0 = -1.6 + S[i * 3 + 1] * 1.74;
    p[i * 3] = S[i * 3] + Math.sin(ph * 20 + i) * .04 * ph;
    p[i * 3 + 1] = y0 + ph * ph * 9;
    p[i * 3 + 2] = -3.9;
  }
  W.bits.geometry.attributes.position.needsUpdate = true;
}
function drawLines(t) {
  const P2 = W.lines.userData.paint, g = P2.g, w = P2.w, h = P2.h; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, w, h);
  const R = rng(6); g.strokeStyle = 'rgba(170,185,230,.3)'; g.lineWidth = 2;
  for (let i = 0; i < 60; i++) { const x = R() * w, sp = 50 + R() * 100, L = 60 + R() * 90, y = h - (((R() * h + t * sp) % (h + L))); g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + L); g.stroke(); }
  P2.tex.needsUpdate = true;
}
// the number card: little cars stuck on a road, one per few hours, filling the year; all gone at "Sıfır"
function drawGrid(t, name) {
  const P2 = W.grid.userData.paint, g = P2.g, w = P2.w, h = P2.h; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, w, h);
  if (name !== 'kart' && name !== 'kart2') { P2.tex.needsUpdate = true; return; }
  const cols = 6, rows = 9, cw = w / cols, ch = h * .085, y0 = h * .14;
  const fill = smoother(ramp(t, 12.3, 16.3)), gone = smoother(ramp(t, 18.0, 18.35));
  const N = Math.round(cols * rows * fill);
  for (let i = 0; i < cols * rows; i++) {
    const r = Math.floor(i / cols), c = i % cols, x = c * cw + cw * .12, y = y0 + r * ch * 1.08;
    g.fillStyle = 'rgba(200,190,230,.12)'; g.beginPath(); g.roundRect(x, y, cw * .76, ch * .8, ch * .2); g.fill();
    if (i < N) {
      const pop = Math.exp(-Math.pow((t - (12.3 + i / (cols * rows) * 4)) / .08, 2));
      g.save(); g.globalAlpha = 1 - gone; g.translate(x + cw * .38, y + ch * .4); g.scale(1 + pop * .25, 1 + pop * .25);
      g.translate(-cw * .34, -ch * .32); car(g, cw * .68, ch * .66, ['#e0602f', '#f2c27e', '#c94a5a'][i % 3], i); g.restore();
    }
  }
  P2.tex.needsUpdate = true;
}

// ------------------------------------------------------------------ 2D overlay (logical 1080 x 1920)
const glowText = (g, txt, x, y, size, col = '#ffb45a', blur = 26, weight = 900, font = HF, a = 1) => {
  g.save(); g.globalAlpha = a; g.font = `${weight} ${size}px ${font}`; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
  g.shadowColor = col; g.shadowBlur = blur; g.fillStyle = col; g.lineJoin = 'round'; g.lineWidth = size * .07; g.strokeStyle = col;
  g.strokeText(txt, x, y); g.fillText(txt, x, y); g.shadowBlur = 0; g.fillStyle = mix(col, '#ffffff', .3); g.fillText(txt, x, y); g.restore();
};
export function overlay(g, t, ctx, look) {
  const name = SH[shotAt(t)][1], k = look?.tight ?? 0, dy = (BARS.tight - BARS.rest) * k, TC = c => tightColor(c, k);
  // HUD clock: 08:00 on the street, 08:00 in the office too
  if (name === 'trafik' || name === 'yuz' || name === 'ofis' || name === 'son') {
    const a = ramp(t, .3, .8);
    glowText(g, '08:00', 900, 190 + dy, 64, TC('#ffb45a'), 22, 900, HF, a);
    g.save(); g.globalAlpha = a * .85; g.font = `700 30px 'Fira Sans'`; g.textAlign = 'center'; g.fillStyle = TC('#f2c27e');
    g.fillText(name === 'ofis' ? 'OFİS' : 'DURAK', 900, 232 + dy); g.restore();
  }
  if (name === 'kart' || name === 'kart2') {
    const a1 = ramp(t, 11.9, 12.3);
    glowText(g, 'İSTANBUL · ORTALAMA SÜRÜCÜ', 540, 300, 44, '#e9d9b0', 12, 900, HF, a1);
    const n = Math.round(100 * smoother(ramp(t, 12.3, 15.1)));
    const zero = ramp(t, 18.05, 18.2);
    if (zero <= 0) glowText(g, `${n}${t > 15.1 ? '+' : ''} SAAT`, 540, 1630, 130, '#ffb45a', 36, 900, HF, ramp(t, 12.2, 12.5));
    if (zero <= 0) glowText(g, 'TRAFİKTE / YIL', 540, 1710, 50, '#e9d9b0', 12, 900, HF, ramp(t, 12.2, 12.5));
    if (name === 'kart2') glowText(g, 'SENİN İÇİN?', 540, 420, 76, '#9fd8ff', 24, 900, HF, ramp(t, 17.15, 17.4));
    if (zero > 0) { const sc = 1 + .3 * (1 - zero); g.save(); g.translate(540, 960); g.scale(sc, sc); glowText(g, '0', 0, 120, 380, '#ffb45a', 60, 900, HF, zero); g.restore();
      glowText(g, 'SAAT', 540, 1190, 70, '#e9d9b0', 14, 900, HF, zero); }
  }
  if (name === 'baslik') {
    const a = smoother(ramp(t, 19.3, 19.9)) * (1 - ramp(t, 21.35, 21.7)), sp = 1 - smoother(ramp(t, 19.3, 20.4));
    if (a > 0) {
      g.save(); g.globalAlpha = a; g.letterSpacing = `${6 + sp * 16}px`;
      glowText(g, 'PEKİ YA', 540, 560, 74, '#f6e7cf', 16);
      g.letterSpacing = `${2 + sp * 10}px`;
      glowText(g, 'IŞINLANA-', 540, 720, 140, '#ffb04f', 36);
      glowText(g, 'BİLSEYDİN?', 540, 870, 140, '#ffb04f', 36);
      g.globalAlpha = a * .8; g.fillStyle = '#f6e7cf'; g.fillRect(540 - 300 * a, 912, 600 * a, 4);
      g.letterSpacing = '8px'; g.font = `700 32px 'Fira Sans'`; g.textAlign = 'center'; g.fillText('BİR ÇÖP ADAM HİKÂYESİ', 540, 965);
      g.restore();
    }
  }
  if (name === 'sorun') {
    const a = ramp(t, 23.3, 23.7);
    glowText(g, 'VERİ AKTARIMI', 540, 300 + dy, 52, TC('#9fd8ff'), 16, 900, HF, a);
    const bits = Math.min(42, Math.floor(ramp(t, 23.4, 27.4) * 42));
    glowText(g, `2,6 × 10${String(bits).split('').map(c => '⁰¹²³⁴⁵⁶⁷⁸⁹'[c]).join('')} BİT`, 540, 390 + dy, 60, TC('#ffb45a'), 20, 900, HF, a);
    g.save(); g.globalAlpha = a; g.font = `700 32px 'Fira Sans'`; g.textAlign = 'center'; g.fillStyle = TC('#e9d9b0');
    g.fillText('HER HÜCRE · HER BAĞLANTI', 540, 440 + dy); g.restore();
  }
  if (name === 'evren') {
    const a = ramp(t, 28.4, 28.9);
    glowText(g, 'EVRENİN YAŞI', 540, 360, 60, '#e9d9b0', 14, 900, HF, a);
    glowText(g, '13,8 MİLYAR YIL', 540, 460, 84, '#9fd8ff', 24, 900, HF, a);
    const n = Math.round(350000 * Math.pow(smoother(ramp(t, 31.5, 32.6)), 3));
    const b = ramp(t, 31.4, 31.7);
    if (b > 0) { glowText(g, `× ${n.toLocaleString('tr-TR')}`, 540, 1660, 140, '#ffb45a', 44, 900, HF, b); glowText(g, 'ŞU KADAR SÜRER', 540, 1745, 48, '#e9d9b0', 12, 900, HF, b); }
  }
  if (name === 'yolda') {
    const a = ramp(t, 33.9, 34.3);
    glowText(g, 'IŞINLANIYOR…', 540, 330, 60, '#9fd8ff', 18, 900, HF, a);
    const bx = 160, bw = 760, by = 1520;
    g.save(); g.globalAlpha = a; g.strokeStyle = '#e9d9b0'; g.lineWidth = 4; g.beginPath(); g.roundRect(bx, by, bw, 46, 23); g.stroke();
    g.fillStyle = '#ffb45a'; g.beginPath(); g.roundRect(bx + 6, by + 6, 10 + Math.sin(t * 2) * 2, 34, 17); g.fill();
    g.font = `700 36px 'Fira Sans'`; g.textAlign = 'center'; g.fillStyle = '#e9d9b0'; g.fillText('%0,0000000001', 540, by + 100);
    g.fillText('KALAN: 4,85 KATRİLYON YIL', 540, by + 150); g.restore();
  }
  if (name === 'son') {
    const a = ramp(t, 37.5, 37.9) * (1 - ramp(t, 41.3, 42));
    glowText(g, 'SEN İSTER MİYDİN?', 540, 470, 82, '#ffb04f', 30, 900, HF, a);
  }
  // one-word captions (hidden under the title)
  if (!(name === 'baslik' && t > 19.2)) {
    g.save(); g.globalAlpha = 1;
    drawCaption(g, GROUPS, t, 1080, 1920, { font: HF, size: 80, y: .73 });
    g.restore();
  }
}
