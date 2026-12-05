// Sadaka Taşı — Ottoman charity stones: the giver leaves coins in the hollow top of a stone by a mosque wall at night,
// the one in need takes only what he needs, and neither ever sees the other.
// Sets: STREET (x≈0, night → dawn at the end) and BAKERY (x≈200, day, "askıda ekmek").
// Every event is pinned to a word of voice/words.json (W('word', n) = start of the n-th match).
// Light: street = the lantern on the wall by the stone (warm key, real shadows) against moonlight (cool) and blue night;
//        dawn = a low warm sun from the east, the lantern goes out; bakery = the oven fire against cool tiles and daylight.
import * as THREE from 'three';
import { stoneTex, woodTex, ciniTex, frizTex, roundelTex, painted, flat, rng } from '/engine/src/paint.js';
import { Toon, Arm3D, flap, blinkAt } from '/engine/src/toon.js';
import { CamPath, smoother } from '/engine/src/camera.js';
import { Smoke, beam, glow } from '/engine/src/fx.js';
import { kandil, voussoirArch } from '/engine/src/props.js';

export const NAME = 'sadaka-tasi';
export const FPS = 30;
export let DUR = 33.3;
export const CUES = [];

const S = smoother;
const ramp = (t, a, b) => S((t - a) / (b - a));
const lerpN = (a, b, k) => a + (b - a) * k;
const V = (...a) => new THREE.Vector3(...a);
const HDR = (r, g, b) => new THREE.Color().setRGB(r, g, b);
const STONE = V(0, 0, -2.55), TOP = 1.425;          // the charity stone and the floor of its hollow
const HOLLOW = V(0, TOP + .02, -2.55);
let C, W;
const sets = {}, dyn = {}, cast = {};

function wordTimes(words) {
  const norm = s => s.toLocaleLowerCase('tr-TR').replace(/[^\p{L}\p{N}]/gu, '');
  return (w, n = 1) => { let k = 0; for (const x of words) if (norm(x.word) === norm(w) && ++k === n) return x.start; throw new Error('word not found: ' + w); };
}
function shadows(g) {
  g.traverse(o => {
    if (!o.isMesh || o.isInstancedMesh) return;
    if (o.material.isMeshLambertMaterial) o.receiveShadow = true;
    if (/Box|Cylinder|Extrude|Lathe|Torus|Sphere/.test(o.geometry.type) && !o.userData.noShadow) o.castShadow = true;
  });
}
function keySpot(color, intensity, pos, target, angle, { size = 2048, near = 1, far = 80, penumbra = .35 } = {}) {
  const l = new THREE.SpotLight(color, intensity, 0, angle, penumbra, 0);
  l.position.set(...pos); l.target.position.set(...target); l.castShadow = true;
  l.shadow.mapSize.set(size, size); l.shadow.camera.near = near; l.shadow.camera.far = far; l.shadow.bias = -.0006; l.shadow.normalBias = .03; l.shadow.radius = 3;
  return l;
}
const box = (g, sx, sy, sz, x, y, z, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), m); b.position.set(x, y, z); g.add(b); return b; };

// ---------------------------------------------------------------- the charity stone
function charityStone(g, x, z, s = 1) {
  const st = painted(stoneTex({ base: '#ece3d3', seam: '#b8ad9c', bw: 96, bh: 64, rep: [1, 1], seed: 12 }));
  const root = new THREE.Group(); root.position.set(x, 0, z); root.scale.setScalar(s); g.add(root);
  box(root, .62, .26, .62, 0, .13, 0, st);
  box(root, .5, .06, .5, 0, .29, 0, flat('#d9cdb8'));
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(.19, .215, 1.06, 28), st); shaft.position.y = .85; root.add(shaft);
  for (const y of [.37, 1.3]) { const r = new THREE.Mesh(new THREE.TorusGeometry(y > 1 ? .2 : .218, .022, 8, 32), flat('#d6c8ae')); r.rotation.x = Math.PI / 2; r.position.y = y; root.add(r); }
  // the cup on top: a lathe profile (outer wall, rim, hollow) — the hollow's floor sits at TOP
  const pts = [[.19, 1.36], [.265, 1.42], [.285, 1.5], [.27, 1.53], [.17, 1.53], [.15, 1.47], [.1, 1.44], [0, TOP]].map(([r, y]) => new THREE.Vector2(r, y));
  const cup = new THREE.Mesh(new THREE.LatheGeometry(pts, 40), painted(stoneTex({ base: '#e7ddcb', seam: '#b3a794', bw: 64, bh: 64, seed: 13 }), { side: THREE.DoubleSide })); root.add(cup);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(.1, 24), flat('#a89e90')); floor.rotation.x = -Math.PI / 2; floor.position.y = TOP + .002; root.add(floor);
  return root;
}

// ---------------------------------------------------------------- STREET (x = 0)
function buildStreet(scene) {
  const g = new THREE.Group(); scene.add(g);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), painted(stoneTex({ base: '#9a94ac', seam: '#5e5872', bw: 48, bh: 40, rep: [30, 30], seed: 3 })));
  ground.rotation.x = -Math.PI / 2; g.add(ground);
  // the mosque's courtyard wall, with a tile dado, a painted band, a coping and a striped gate
  const wallM = painted(stoneTex({ base: '#e4d3b2', seam: '#b9a684', bw: 128, bh: 64, rep: [10, 1.8], seed: 5 }));
  box(g, 28, 4.4, .5, 0, 2.2, -3.45, wallM);
  const cini = ciniTex({ kind: 'lale', rep: [28 / .5, 1] }), friz = frizTex({ rep: [7, 1] });
  const panel = (tex, w, h, x, y, z) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), painted(tex)); m.position.set(x, y, z); g.add(m); return m; };
  panel(cini, 28, .82, 0, .44, -3.15);
  box(g, 28, .07, .14, 0, .88, -3.15, flat('#d9a441'));
  panel(friz, 28, .7, 0, 3.15, -3.15);
  for (const y of [2.77, 3.53]) box(g, 28, .07, .16, 0, y, -3.15, flat('#d9a441'));
  box(g, 28.6, .26, .9, 0, 4.5, -3.45, flat('#c9b28a'));
  for (let x = -13.5; x <= 13.5; x += .9) { const c = new THREE.Mesh(new THREE.ConeGeometry(.2, .32, 4), flat('#c9b28a')); c.position.set(x, 4.79, -3.45); c.rotation.y = Math.PI / 4; g.add(c); }
  // gate (left of the stone): recess, wooden leaves, striped arch, a roundel above
  box(g, 2.6, 2.7, .3, -5.5, 1.35, -3.2, flat('#2c2644'));
  const doorM = painted(woodTex({ base: '#7a4a2a', rep: [1, 2], vertical: true }));
  for (const s of [-1, 1]) box(g, 1.2, 2.6, .12, -5.5 + s * .62, 1.3, -3.06, doorM);
  for (const s of [-1, 1]) for (const y of [.7, 1.9]) box(g, .7, .8, .05, -5.5 + s * .62, y, -2.98, doorM);
  const arch = voussoirArch({ span: 2.7, rise: 1.2, thick: .42, depth: .5, n: 11, bevel: .025 }); arch.position.set(-5.5, 2.7, -3.15); g.add(arch);
  const rd = new THREE.Mesh(new THREE.CircleGeometry(.42, 40), new THREE.MeshBasicMaterial({ map: roundelTex() })); rd.position.set(-5.5, 3.15, -3.12); g.add(rd);
  // beyond the wall: the dome and a minaret against the night sky
  const lead = flat('#7d8cbc');
  const dome = new THREE.Mesh(new THREE.SphereGeometry(5.2, 48, 20, 0, Math.PI * 2, 0, Math.PI / 2), lead); dome.position.set(-1.5, 6.3, -12); g.add(dome);
  const drum = new THREE.Mesh(new THREE.CylinderGeometry(5.3, 5.5, 1.8, 48), painted(stoneTex({ base: '#d9c7a6', rep: [12, 1] }))); drum.position.set(-1.5, 5.4, -12); g.add(drum);
  const fin = new THREE.Mesh(new THREE.ConeGeometry(.18, 1.4, 12), flat('#e8b84a')); fin.position.set(-1.5, 12.2, -12); g.add(fin);
  for (const [x, z] of [[-8.5, -9], [6.5, -9]]) { const sd = new THREE.Mesh(new THREE.SphereGeometry(2, 24, 10, 0, Math.PI * 2, 0, Math.PI / 2), lead); sd.position.set(x, 4.6, z); g.add(sd);
    const sdr = new THREE.Mesh(new THREE.CylinderGeometry(2.05, 2.1, 1, 24), painted(stoneTex({ base: '#d9c7a6', rep: [6, 1] }))); sdr.position.set(x, 4.2, z); g.add(sdr); }
  const minM = painted(stoneTex({ base: '#e8dcc4', rep: [3, 8] }));
  const mn = new THREE.Mesh(new THREE.CylinderGeometry(.48, .55, 15, 20), minM); mn.position.set(8.5, 7.5, -10); g.add(mn);
  const bal = new THREE.Mesh(new THREE.CylinderGeometry(.85, .6, .35, 20), flat('#d9c7a6')); bal.position.set(8.5, 11.5, -10); g.add(bal);
  const cap = new THREE.Mesh(new THREE.ConeGeometry(.5, 2.8, 20), lead); cap.position.set(8.5, 16.4, -10); g.add(cap);
  // wooden houses on both sides of the street, with lit lattice windows (small warm light sources)
  const plank = painted(woodTex({ base: '#8a5636', plank: 48, rep: [6, 2], vertical: true }));
  const winM = new THREE.MeshBasicMaterial({ color: HDR(1.55, 1.05, .45) }), latM = flat('#3a2630');
  for (const [x, ry] of [[7.2, -Math.PI / 2], [-9.2, Math.PI / 2]]) {
    const hg = new THREE.Group(); hg.position.set(x, 0, 1); hg.rotation.y = ry; g.add(hg);
    const f = new THREE.Mesh(new THREE.PlaneGeometry(10, 6.5), plank); f.position.y = 3.25; hg.add(f);
    box(hg, 10, .3, .8, 0, 6.5, .3, flat('#6a3a2a'));
    const bay = box(hg, 3.2, 2.2, .9, -1.2, 3.9, .45, plank);
    for (const [wx, wy, wz] of [[-1.9, 3.9, .91], [-.5, 3.9, .91], [2.6, 1.5, .02]]) {
      const w = new THREE.Mesh(new THREE.PlaneGeometry(.9, 1.2), winM); w.position.set(wx, wy, wz + .002); hg.add(w);
      for (let k = -1; k <= 1; k++) { const b = box(hg, .04, 1.2, .04, wx + k * .3, wy, wz + .03, latM); b.userData.noShadow = true; }
      for (const k of [-.3, .3]) { const b = box(hg, .9, .04, .04, wx, wy + k, wz + .03, latM); b.userData.noShadow = true; }
    }
    void bay;
  }
  // the stones: ours, and a second one along the wall beyond the gate
  charityStone(g, STONE.x, STONE.z);
  charityStone(g, -8.6, -2.6, .97);
  // the coins in the hollow: fixed slots, the story decides how many show
  const coinGeo = new THREE.CylinderGeometry(.03, .03, .007, 20), coinM = new THREE.MeshLambertMaterial({ color: '#ffe07a', emissive: '#9a7414' });
  const R = rng(9); dyn.slots = []; dyn.coins = [];
  for (let i = 0; i < 8; i++) {
    const a = i * 2.4 + R(), r = i === 0 ? 0 : .03 + (i % 3) * .022;
    dyn.slots.push(V(STONE.x + Math.cos(a) * r, TOP + .006 + (i % 4) * .004, STONE.z + Math.sin(a) * r));
    const c = new THREE.Mesh(coinGeo, coinM); c.rotation.set((R() - .5) * .3, R() * 3, (R() - .5) * .3); c.userData.noShadow = true; g.add(c); dyn.coins.push(c);
  }
  dyn.fall = [];                                       // coins in the air (dropped from a hand)
  for (let i = 0; i < 4; i++) { const c = new THREE.Mesh(coinGeo, coinM); c.userData.noShadow = true; scene.add(c); dyn.fall.push(c); }
  // the lantern: an iron bracket on the wall, a glass lamp hanging from it (the key light of the street)
  const iron = flat('#2a2433');
  box(g, .05, .05, .62, .95, 2.72, -2.9, iron); box(g, .05, .42, .05, .95, 2.52, -3.18, iron);
  const diag = box(g, .035, .5, .035, .95, 2.52, -3.0, iron); diag.rotation.x = .9;
  dyn.lantern = kandil({ chain: .22, s: 1.7, light: 3.4, range: 8, decay: 1.5, halo: .3 }); dyn.lantern.position.set(.95, 2.7, -2.62); g.add(dyn.lantern);
  const ll = dyn.lantern.light; ll.castShadow = true; ll.shadow.mapSize.set(1024, 1024); ll.shadow.camera.near = .1; ll.shadow.camera.far = 14; ll.shadow.bias = -.003; ll.shadow.normalBias = .04; ll.shadow.radius = 4;
  dyn.lantern.traverse(o => { if (o.isMesh) o.castShadow = false; });
  // the moon in the sky
  const moonDisc = new THREE.Mesh(new THREE.CircleGeometry(2.4, 40), new THREE.MeshBasicMaterial({ color: HDR(1.45, 1.5, 1.7) })); moonDisc.position.set(-20, 24, -60); moonDisc.lookAt(0, 2, 0); moonDisc.layers.set(1); g.add(moonDisc);
  // lights
  const L = new THREE.Group();
  dyn.hemi = new THREE.HemisphereLight('#7f88e0', '#4a3e72', 1.6); L.add(dyn.hemi);
  dyn.moon = keySpot('#a3b8ff', 2.4, [-16, 20, 14], [0, 0, -2.5], .42, { near: 8, far: 70 }); L.add(dyn.moon); L.add(dyn.moon.target);
  for (const [x, z] of [[6.6, 1.5], [-8.6, 1.5]]) { const pl = new THREE.PointLight('#ffc070', 3, 6, 1.6); pl.position.set(x, 2.2, z); L.add(pl); }
  // dawn: a low sun from the east (right), off until the payoff
  dyn.sun = keySpot('#ffb070', 0, [18, 4.5, 9], [0, 1, -2.5], .35, { near: 5, far: 60 }); L.add(dyn.sun); L.add(dyn.sun.target);
  scene.add(L); sets.street = { g, L };
  shadows(g);
}

// ---------------------------------------------------------------- BAKERY (x = 200)
function buildBakery(scene) {
  const g = new THREE.Group(); g.position.x = 200; scene.add(g);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(8, 8), painted(woodTex({ base: '#a8743e', rep: [3, 3] }))); fl.rotation.x = -Math.PI / 2; g.add(fl);
  const back = new THREE.Mesh(new THREE.PlaneGeometry(8, 3.4), painted(ciniTex({ kind: 'yildiz', a: '#3f7fd6', b: '#35b3aa', c: '#e0604a', rep: [14, 6] }))); back.position.set(0, 1.7, -2.4); g.add(back);
  const side = new THREE.Mesh(new THREE.PlaneGeometry(8, 3.4), painted(stoneTex({ base: '#b8cbe0', rep: [3, 1.2] }))); side.position.set(-2.6, 1.7, 0); side.rotation.y = Math.PI / 2; g.add(side);
  const top = new THREE.Mesh(new THREE.PlaneGeometry(8, 8), painted(woodTex({ base: '#7e5a50', plank: 128, rep: [1, 3] }))); top.rotation.x = Math.PI / 2; top.position.y = 3.4; g.add(top);
  // the oven: a brick mass with an arched mouth and a live fire (the warm key)
  const brick = painted(stoneTex({ base: '#c06a40', seam: '#6a3020', bw: 64, bh: 32, rep: [3, 3] }));
  box(g, 1.9, 2.0, .9, -1.35, 1.0, -1.95, brick);
  const sh = new THREE.Shape(); sh.moveTo(-.45, 0); sh.lineTo(.45, 0); sh.lineTo(.45, .35); sh.quadraticCurveTo(.45, .72, 0, .76); sh.quadraticCurveTo(-.45, .72, -.45, .35); sh.closePath();
  const mouth = new THREE.Mesh(new THREE.ShapeGeometry(sh, 12), new THREE.MeshBasicMaterial({ color: HDR(2.4, 1.15, .35) })); mouth.position.set(-1.35, .55, -1.49); g.add(mouth); dyn.ovenMouth = mouth;
  box(g, 1.2, .1, .3, -1.35, .52, -1.4, flat('#8a4a2a'));
  // a shelf of loaves on the back wall
  const shelfM = painted(woodTex({ base: '#7a4a2a' }));
  for (const y of [1.25, 1.95]) {
    box(g, 2.4, .06, .4, .9, y, -2.18, shelfM);
    for (let k = 0; k < 5; k++) { const lf = new THREE.Mesh(new THREE.SphereGeometry(.17, 18, 12), flat(k % 2 ? '#d99a4e' : '#c98840')); lf.scale.set(1.15, .62, 1); lf.position.set(.05 + k * .42, y + .1, -2.15); g.add(lf); }
  }
  // the hook rail by the door: "askıda ekmek" — bags of bread hanging for whoever needs one
  const rail = new THREE.Mesh(new THREE.CylinderGeometry(.03, .03, 1.6, 10), painted(woodTex({ base: '#6e4c30' }))); rail.rotation.z = Math.PI / 2; rail.position.set(1.25, 2.05, -.75); g.add(rail);
  for (const s of [-1, 1]) box(g, .05, .5, .05, 1.25 + s * .8, 2.27, -.75, flat('#3a2a30'));
  dyn.hooks = [];
  const bagM = flat('#d9c59c'), loafM = flat('#d99a4e');
  const bag = () => { const b = new THREE.Group(); const sack = new THREE.Mesh(new THREE.CylinderGeometry(.075, .095, .22, 16), bagM); sack.position.y = -.2; b.add(sack);
    const lf = new THREE.Mesh(new THREE.SphereGeometry(.065, 14, 10), loafM); lf.scale.set(1.1, .75, 1); lf.position.y = -.075; b.add(lf);
    const str = new THREE.Mesh(new THREE.CylinderGeometry(.006, .006, .14, 5), flat('#5a4030')); str.position.y = -.05; b.add(str); return b; };
  for (const [i, x] of [.7, 1.1, 1.5, 1.85].entries()) {
    const hk = new THREE.Mesh(new THREE.TorusGeometry(.03, .007, 6, 12, Math.PI * 1.4), flat('#3a2a30')); hk.position.set(x, 2.0, -.75); g.add(hk);
    dyn.hooks.push(V(200 + x, 1.98, -.75));
    if (i !== 1) { const b = bag(); b.position.set(x, 1.98, -.75); g.add(b); }
  }
  dyn.bag = bag(); scene.add(dyn.bag);                 // the bag the baker hangs (follows his hand, then stays on hook 1)
  // a window on the left wall: a patch of day
  const win = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.0), new THREE.MeshBasicMaterial({ color: HDR(1.05, 1.25, 1.6) })); win.position.set(-2.58, 2.0, -.4); win.rotation.y = Math.PI / 2; g.add(win);
  for (const k of [-.3, 0, .3]) { const b = box(g, .04, 1.0, .04, -2.56, 2.0, -.4 + k, flat('#3a2a30')); b.userData.noShadow = true; }
  // a near loaf basket at the lens edge (the lens blurs it)
  const bsk = new THREE.Mesh(new THREE.CylinderGeometry(.3, .22, .2, 20), painted(woodTex({ base: '#b88a4e', plank: 16 }))); bsk.position.set(-.9, 1.05, 1.25); bsk.userData.noShadow = true; g.add(bsk);
  for (let k = 0; k < 3; k++) { const lf = new THREE.Mesh(new THREE.SphereGeometry(.12, 14, 10), loafM); lf.scale.set(1.2, .7, 1); lf.position.set(-.98 + k * .1, 1.18, 1.22 + (k % 2) * .08); lf.userData.noShadow = true; g.add(lf); }
  box(g, 1.6, .9, .7, -.9, .5, 1.25, painted(woodTex({ base: '#8f6444' })));
  const L = new THREE.Group();
  L.add(new THREE.HemisphereLight('#d0dcff', '#9a8ab0', 2.2));
  dyn.fire = new THREE.PointLight('#ff9a4a', 9, 6, 1.4); dyn.fire.position.set(198.65, .85, -1.25); dyn.fire.castShadow = true; dyn.fire.shadow.mapSize.set(1024, 1024); dyn.fire.shadow.bias = -.003; dyn.fire.shadow.radius = 4; L.add(dyn.fire);
  const day = keySpot('#e6eeff', 1.6, [196.2, 2.6, -.4], [200.5, .2, -1.2], .5, { near: .5, far: 14 }); L.add(day); L.add(day.target);
  scene.add(L); sets.bakery = { g, L };
  shadows(g);
  dyn.bBeam = beam(scene, [197.42, 2.0, -.4], [200.6, .1, -1.0], { r0: .45, r1: .8, color: '#d8e6ff', strength: .12 });
}

// ---------------------------------------------------------------- CAST
export const LOOK = {
  veren: { hat: 'sarik', cloth: '#355c9e', body: 'robe', trim: '#e0aa3e', sash: '#b8323a', mustache: '#4a3028', hair: '#3a2a24', height: 1.74 },
  yabanci: { hat: 'sapka', hatColor: '#3f3550', bandColor: '#c23a40', cloth: '#7a3b5e', buttons: '#e0b050', mustache: true, hair: '#c8924a', height: 1.78 },
  fakir: { hat: 'kulah', hatColor: '#6a5a4a', cloth: '#8a7a5a', patches: true, height: 1.64, hair: '#3a2a24' },
  firinci: { hat: 'cook', cloth: '#c8643a', apron: true, mustache: true, hair: '#4a3020', height: 1.68 },
};

// ---------------------------------------------------------------- CAMERA
function cameraPath() {
  const t = W;
  const keys = [
    // hook: the giver with his purse -> the street and the mosque -> the coins fall into the hollow -> he walks off
    { t: 0, pos: [-.2, 1.42, .15], look: [-.62, 1.36, -2.4], fov: 46, creep: .28, drift: .05 },
    { t: t('insanlar') + .15, dur: .75, pos: [2.6, 2.25, 5.6], look: [-.6, 2.5, -3.2], fov: 58, creep: .28 },
    { t: t('sokaktaki') + .15, dur: .6, pos: [.62, 2.2, -1.62], look: [0, 1.44, -2.55], fov: 46, creep: .3, drift: .03 },
    { t: t('arkalarına') + .1, dur: .6, pos: [1.7, 1.45, 1.1], look: [-2.3, 1.3, -2.3], fov: 50, creep: .26 },
    // "Bakın": the wall, two stones -> over the hollow -> the stone from the front
    { t: t('Bakın') + .2, dur: .32, move: 'whip', pos: [7.6, 2.0, 2.4], look: [-3.2, 1.7, -3.2], fov: 54, creep: .26 },
    { t: t('tepesi') + .15, dur: 1.0, pos: [.58, 2.28, -1.55], look: [0, 1.44, -2.55], fov: 44, creep: .3, drift: .03 },
    { t: t('sadaka') + .2, dur: .7, pos: [-.35, 1.38, .9], look: [.1, 1.25, -2.55], fov: 46, creep: .27 },
    // the stranger laughs
    { t: t('yabancı'), dur: .5, pos: [1.7, 1.5, .75], look: [.55, 1.42, -2.1], fov: 48, creep: .26 },
    { t: t('Sabaha') + .1, dur: .8, pos: [1.35, 1.58, .0], look: [.8, 1.5, -2.0], fov: 46, creep: .3 },
    // the giver comes in the dark
    { t: t('Ama') + .12, dur: .3, move: 'whip', pos: [-3.0, 1.85, 1.7], look: [-.45, 1.3, -2.35], fov: 52, creep: .25 },
    // the one in need
    { t: t('İhtiyacı') + .12, dur: .6, pos: [2.1, 1.85, 1.75], look: [.55, 1.3, -2.25], fov: 52, creep: .25 },
    { t: t('sonrakine') + .15, dur: .7, pos: [.36, 2.02, -1.62], look: [0, 1.44, -2.55], fov: 40, creep: .3, drift: .03 },
    // analogy: today's "askıda ekmek" (the one hard cut)
    { t: t('Tıpkı'), move: 'cut', pos: [199.75, 1.5, 2.3], look: [200.35, 1.38, -1.0], fov: 48, creep: .3 },
    // back to the street: the two walk apart, each never seeing the other
    { t: t('Veren', 2) + .15, dur: .32, move: 'whip', pos: [0, 1.6, 3.6], look: [0, 1.25, -2.3], fov: 52, creep: .22, drift: .04 },
    { t: t('Böylece') + .12, dur: .55, pos: [1.75, 1.5, .4], look: [1.15, 1.5, -1.95], fov: 40, creep: .28 },
    { t: t('kimse', 2) + .05, dur: .5, pos: [-1.75, 1.5, .4], look: [-1.15, 1.5, -1.95], fov: 40, creep: .28 },
    // dawn: the stone alone, then into the hollow
    { t: t('Yani') + .25, dur: 1.0, pos: [1.9, 1.65, 1.4], look: [0, 1.3, -2.55], fov: 46, creep: .24 },
    { t: t('İki') + .15, dur: 1.3, pos: [.18, 2.08, -1.78], look: [0, 1.43, -2.55], fov: 38, creep: .3, drift: .02 },
  ];
  const cp = new CamPath(keys, { fps: FPS });
  cp.kick(t('bırakıp') + .3, .5); cp.kick(t('Ama') + .12, .4);
  return cp;
}

// ---------------------------------------------------------------- SETUP
export async function setup(ctx) {
  C = ctx; W = wordTimes(ctx.words);
  DUR = Math.ceil((ctx.words[ctx.words.length - 1].end + .6) * FPS) / FPS;
  const { scene } = ctx;
  scene.background = new THREE.Color('#1c2148');
  buildStreet(scene); buildBakery(scene);
  for (const [k, l] of Object.entries(LOOK)) cast[k] = new Toon(l, scene);
  dyn.armV = new Arm3D(scene, cast.veren); dyn.armF = new Arm3D(scene, cast.fakir); dyn.armB = new Arm3D(scene, cast.firinci);
  dyn.cam = cameraPath();
  // the drops: [time the coins leave the hand, how many]
  dyn.drops = [[W('bırakıp') - .1, 4], [W('bırakıyor') - .05, 4]];
  dyn.take = W('alıyor') + .2;
  // night specks of dust in the lantern's light, sparkles on the coins at the end
  dyn.motes = new Smoke(scene, { color: '#ffe6b8', maxPoints: 400, H: ctx.H, additive: true, near: 1.2 });
  const hash = (i, k) => { const x = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return x - Math.floor(x); };
  dyn.motes.wisps.push({ n: 120, size: .01, alpha: .45, speed: .04, on: t => t < W('Tıpkı') || t > W('Veren', 2),
    path: (u, t, i) => [.95 + (hash(i, 1) - .5) * 3, 1.2 + (hash(i, 2)) * 1.8 + (u - .5) * .3, -2.4 + (hash(i, 3) - .5) * 2.4] });
  dyn.motes.wisps.push({ n: 60, size: .006, alpha: .8, speed: .3, on: t => t > W('İki') - .2,
    path: (u, t, i) => { const a = hash(i, 4) * 6.28; return [HOLLOW.x + Math.cos(a) * .09 * hash(i, 5), HOLLOW.y + .01 + u * .12, HOLLOW.z + Math.sin(a) * .09 * hash(i, 5)]; } });
  dyn.motes.wisps.push({ n: 90, size: .012, alpha: .5, speed: .05, on: t => t >= W('Tıpkı') && t < W('Veren', 2),
    path: (u, t, i) => [198 + hash(i, 1) * 3.4, .4 + hash(i, 2) * 2.2 + (u - .5) * .4, -1.8 + hash(i, 3) * 2.2] });
  // sound cues for audio/mix_sadaka.py (all pinned to words)
  const cue = (t, type, extra = {}) => CUES.push({ t: +t.toFixed(3), type, ...extra });
  cue(W('Bakın') - .12, 'whoosh'); cue(W('Ama') - .1, 'whoosh'); cue(W('Veren', 2) - .1, 'whoosh');
  cue(W('insanlar') + .05, 'rise', { dur: .75 });
  for (const [t0, n] of dyn.drops) cue(t0 + .3, 'coins', { n });
  cue(dyn.take - .1, 'pick');
  cue(W('arkalarına'), 'steps', { dur: W('Bakın') - W('arkalarına') });
  cue(W('karanlıkta'), 'steps', { dur: W('gelip') + .3 - W('karanlıkta') }); cue(W('gidiyor') - .1, 'steps', { dur: W('İhtiyacı') - W('gidiyor') + .1 });
  cue(W('İhtiyacı'), 'steps', { dur: W('geliyor') + .3 - W('İhtiyacı') }); cue(W('sonrakine'), 'steps', { dur: W('Tıpkı') - W('sonrakine') });
  cue(W('Veren', 2) + .2, 'steps', { dur: W('Böylece') - W('Veren', 2) });
  cue(W('Tıpkı'), 'cut'); cue(W('Tıpkı'), 'oven', { dur: W('Veren', 2) - W('Tıpkı') }); cue(W('askıda') + .25, 'hook');
  cue(W('Yani') - .2, 'birds', { dur: DUR - W('Yani') }); cue(W('sakladı', 1) + .2, 'shimmer');
  cue(0, 'night', { dur: W('Yani') });
}

// ---------------------------------------------------------------- PER FRAME
const vis = (set, on) => { sets[set].g.visible = on; sets[set].L.visible = on; };
const WARM = '#ffb45a', NIGHT = '#d6d1f2', DAY = '#e8e3f4';
// walk from x0 to x1 between t0 and t1 (returns x and a walk phase for the bob)
function walk(t, t0, t1, x0, x1) { const k = Math.max(0, Math.min(1, (t - t0) / (t1 - t0))); return { x: lerpN(x0, x1, k), on: k > 0 && k < 1 }; }
const bobOf = (t, on, f = 9) => on ? -Math.abs(Math.sin(t * f)) * 12 : 0;
function coinsShown(t) {
  if (t < W('Ama') - .2) return t < dyn.drops[0][0] + .45 ? 2 : 6;
  if (t < dyn.drops[1][0] + .45) return 1;
  if (t < dyn.take) return 5;
  return 3;
}
export function frame(t, ctx) {
  const { cam, env } = ctx;
  const cp = dyn.cam.apply(cam, t);
  const where = cam.position.x < 100 ? 'street' : 'bakery';
  vis('street', where === 'street'); vis('bakery', where === 'bakery');
  const T = W, A = (w, n) => W(w, n) - 2 / FPS;
  const bl = (seed, ...swaps) => blinkAt(t, seed, swaps, FPS);
  for (const c of Object.values(cast)) c.hide();
  dyn.armV.hide(); dyn.armF.hide(); dyn.armB.hide();
  const tint = FACE[where].map((v, i) => v / GRADE[where][i]);
  dyn.motes.update(t);
  // ---- dawn
  const dawn = ramp(t, T('Yani') - .3, T('İki') + .4);
  dyn.hemi.color.set('#7f88e0').lerp(new THREE.Color('#f4c6cf'), dawn); dyn.hemi.groundColor.set('#4a3e72').lerp(new THREE.Color('#8a6a8a'), dawn); dyn.hemi.intensity = lerpN(1.6, 2.4, dawn);
  dyn.sun.intensity = 4.2 * dawn; dyn.moon.intensity = 2.4 * (1 - dawn);
  ctx.scene.background.set('#1c2148').lerp(new THREE.Color('#e9a58e'), dawn);
  dyn.lantern.flicker(t); dyn.lantern.light.intensity *= (1 - .85 * dawn);
  // ---- coins
  const shown = coinsShown(t);
  dyn.coins.forEach((c, i) => { c.visible = where === 'street' && i < shown; c.position.copy(dyn.slots[i]); });
  dyn.fall.forEach(c => c.visible = false);
  let hand = null;                                      // where the giver's 3D hand is (for the falling coins)
  // ---- street cast
  if (where === 'street') {
    const hook = t < T('Bakın');
    // the giver: hook (purse, drop, walks off) / the dark (comes, drops, goes) / the two apart / close-up
    let vx = null, vz = -2.4, vOn = false, vLook = .4, vExpr = 'neutral', drop = null, brow = 0, lid = 0;
    if (hook) {
      const w = walk(t, A('arkalarına'), T('Bakın') + .1, -.6, -4.8); vx = w.x; vOn = w.on;
      vExpr = t < A('parayı') ? 'smile' : t < A('arkalarına') ? 'focused' : 'smile'; vLook = w.on ? -1 : t < A('parayı') ? -.2 : .75;
      drop = dyn.drops[0];
    } else if (t > A('Ama') - .1 && t < T('İhtiyacı')) {
      const a = walk(t, A('karanlıkta'), A('gelip') + .35, -3.0, -.6), b = walk(t, A('gidiyor'), T('İhtiyacı') + .2, -.6, -3.4);
      vx = t < A('gidiyor') ? a.x : b.x; vOn = a.on || b.on; vLook = a.on ? .9 : b.on ? -1 : .7; vExpr = a.on ? 'focused' : b.on ? 'smile' : 'focused';
      drop = dyn.drops[1];
    } else if (t >= T('Veren', 2) && t < T('Yani')) {
      const w = walk(t, T('Veren', 2) + .1, T('Böylece'), -.8, -1.15); vx = w.x; vOn = w.on; vz = -1.95; vLook = -.9;
      vExpr = 'smile'; lid = t > A('görmüyor') - .2 && t < A('Alan') ? .45 : 0;
      if (t > A('kimse', 2) - .1) { vExpr = 'proud'; vLook = .5; brow = .4; }
    }
    if (vx !== null) {
      cast.veren.show(); cast.veren.place(vx, 0, vz, cam, tint);
      let noArmR = false;
      if (drop) {
        const reach = ramp(t, drop[0] - .55, drop[0] - .15) * (1 - ramp(t, drop[0] + .35, drop[0] + .7));
        if (reach > .01) {
          noArmR = true;
          const sh = cast.veren.shoulder(1), over = V(HOLLOW.x - .02, HOLLOW.y + .16, HOLLOW.z + .03);
          hand = sh.clone().lerp(over, .35 + .65 * reach); hand.y += .05 * Math.sin(reach * Math.PI);
          dyn.armV.set(1, hand, { sag: .05, tint });
        }
      }
      cast.veren.draw({ expr: vExpr, look: vLook, lookY: drop && hand ? .7 : 0, brow, lid, blink: bl(1, A('parayı'), A('arkalarına'), A('kimse', 2) - .1), bob: bobOf(t, vOn), lean: vOn ? -3 * Math.sign(vLook) : 0,
        noArmR, armR: [16, 20], armL: [26, 64], propL: t < T('Bakın') || (t > T('Ama') && t < T('İhtiyacı')) ? 'kese' : null,
        lit: 1, shade: dawn > .5 ? DAY : NIGHT, rim: { color: WARM, a: .38 * (1 - dawn) } });
      cast.veren.castFrom(dyn.lantern.light.getWorldPosition(V()));
    }
    // falling coins: from the hand into the hollow, staggered
    if (drop) for (let i = 0; i < drop[1]; i++) {
      const u = (t - drop[0] - i * .07) / .32;
      if (u < 0 || u > 1) continue;
      const from = hand || V(HOLLOW.x, HOLLOW.y + .16, HOLLOW.z), to = dyn.slots[2 + i] || HOLLOW;
      const c = dyn.fall[i]; c.visible = true; c.position.copy(from).lerp(to, u); c.position.y += .06 * Math.sin(u * Math.PI) - .02 * u; c.rotation.set(u * 9 + i, u * 5, u * 3);
    }
    // the stranger laughs at the idea
    if (t > T('yabancı') - .3 && t < A('Ama')) {
      const talk = t > A('Sokakta') - .05 && t < T('Ama') - .15, laugh = t < A('Sokakta') - .05;
      cast.yabanci.show(); cast.yabanci.place(.86, 0, -1.95, cam, tint);
      cast.yabanci.draw({ mouth: talk ? flap(env, t) : laugh ? .5 + .5 * Math.abs(Math.sin(t * 13)) : 0, expr: laugh ? 'laugh' : t > A('Sabaha') ? 'smug' : 'grin',
        look: -.55, brow: talk ? .6 : 0, blink: bl(2, A('Sokakta'), A('Sabaha')), laughMarks: laugh ? .9 : 0,
        armL: talk ? [118 + Math.sin(t * 6) * 10, -30] : [30, 70], armR: laugh ? [60, 80] : [20, 40], lean: laugh ? -3 + Math.sin(t * 10) * 3 : talk ? 2 : 0, bob: laugh ? -Math.abs(Math.sin(t * 13)) * 10 : 0,
        lit: -1, shade: NIGHT, rim: { color: WARM, a: .4 } });
      cast.yabanci.castFrom(dyn.lantern.light.getWorldPosition(V()));
    }
    // the one in need: comes, looks around, takes two coins, leaves the rest
    if (t > T('İhtiyacı') - .1 && t < T('Tıpkı')) {
      const a = walk(t, A('İhtiyacı'), A('geliyor') + .3, 2.5, .8), b = walk(t, A('sonrakine'), T('Tıpkı') + .1, .8, 2.6);
      const fx = t < A('sonrakine') ? a.x : b.x, on = a.on || b.on;
      const reach = ramp(t, dyn.take - .45, dyn.take - .1) * (1 - ramp(t, dyn.take + .15, dyn.take + .5));
      const gotIt = t > dyn.take + .3;
      cast.fakir.show(); cast.fakir.place(fx, 0, -2.0, cam, tint);
      let noArmL = false;
      if (reach > .01) { noArmL = true; const sh = cast.fakir.shoulder(-1), into = V(HOLLOW.x + .02, HOLLOW.y + .04, HOLLOW.z + .02); dyn.armF.set(-1, sh.clone().lerp(into, .3 + .7 * reach), { sag: .05, tint }); }
      const looking = t > A('olan') && t < A('yalnızca');
      cast.fakir.draw({ expr: gotIt ? 'smile' : looking ? 'worried' : 'neutral', look: on ? (b.on ? 1 : -1) : looking ? Math.sin((t - A('olan')) * 5) * .9 : -.5,
        lookY: reach > .3 ? .6 : 0, blink: bl(3, A('olan'), dyn.take + .3), bob: bobOf(t, on, 8), lean: on ? (b.on ? 3 : -3) : 0,
        noArmL, armL: [18, 12], armR: gotIt ? [60, 70] : [14, 10], propR: gotIt ? 'coins' : null,
        lit: 1, shade: NIGHT, rim: { color: WARM, a: .4 } });
      cast.fakir.castFrom(dyn.lantern.light.getWorldPosition(V()));
    }
    // the two walk apart (and their close-ups)
    if (t >= T('Veren', 2) && t < T('Yani')) {
      const w = walk(t, T('Veren', 2) + .1, T('Böylece'), .8, 1.15);
      const shrug = t > A('Alan') && t < A('Böylece') + .1;
      cast.fakir.show(); cast.fakir.place(w.x, 0, -1.95, cam, tint);
      cast.fakir.draw({ expr: t > A('Böylece') ? 'proud' : shrug ? 'neutral' : 'smile', look: t > A('Böylece') ? -.5 : .9, lookY: t > A('Böylece') ? -.3 : 0, brow: shrug ? .9 : 0,
        blink: bl(3, A('Alan'), A('Böylece')), bob: bobOf(t, w.on, 8), lean: w.on ? 3 : 0,
        armL: shrug ? [70, -110] : [18, 12], armR: shrug ? [70, -110] : [60, 70], propR: shrug ? null : 'coins',
        lit: -1, shade: NIGHT, rim: { color: WARM, a: .3 } });
      cast.fakir.castFrom(dyn.lantern.light.getWorldPosition(V()));
    }
  } else {
    // ---- bakery: the baker hangs a bag of bread on the rail for whoever needs it
    const hang = ramp(t, A('bugünkü'), A('ekmek'));
    const on = V(200 + 1.1, 1.98, -.75), hold = V(200.58, 1.25, -.95);
    const p = hold.clone().lerp(on, hang); p.y += Math.sin(hang * Math.PI) * .12;
    cast.firinci.show(); cast.firinci.place(200.25, 0, -1.15, cam, tint);
    cast.firinci.draw({ expr: hang > .95 ? 'proud' : 'smile', look: hang > .95 ? -.2 : .8, lookY: -.3 * hang, blink: bl(4, A('ekmek')), noArmR: true, armL: [24, 40], propL: 'bread',
      lit: -1, shade: DAY, rim: { color: '#ffb070', a: .45 } });
    dyn.armB.set(1, p.clone().add(V(0, .03, 0)), { sag: .06, tint });
    dyn.bag.position.copy(p); dyn.bag.visible = true;
    cast.firinci.castFrom(dyn.fire.position);
    dyn.ovenMouth.material.color.copy(HDR(2.4, 1.15, .35)).multiplyScalar(1 + .1 * Math.sin(t * 23) * Math.sin(t * 9));
    dyn.fire.intensity = 9 * (1 + .12 * Math.sin(t * 19) * Math.sin(t * 7));
  }
  dyn.bag.visible = where === 'bakery'; dyn.bBeam.visible = where === 'bakery';
  // ---- look
  const focusOn = (p, coc, range) => ({ focus: cam.position.distanceTo(p), coc, range });
  let look;
  if (where === 'street') {
    let f;
    if (t < T('insanlar')) f = focusOn(V(-.6, 1.4, -2.4), 7, 2.5);
    else if (t < T('sokaktaki')) f = { focus: 9, coc: 2, range: 10 };
    else if (t < T('arkalarına') - .2) f = focusOn(HOLLOW, 8, .7);
    else if (t < T('Bakın') + .25) f = focusOn(V(-2.5, 1.3, -2.2), 5, 3);
    else if (t < T('tepesi')) f = { focus: 7, coc: 2, range: 8 };
    else if (t < T('sadaka')) f = focusOn(HOLLOW, 8, .7);
    else if (t < T('Ama')) f = focusOn(V(.6, 1.4, -2.1), 6, 2.5);
    else if (t < T('sonrakine') - .4) f = focusOn(V(0, 1.3, -2.1), 5, 3);
    else if (t < T('Veren', 2)) f = focusOn(HOLLOW, 8, .7);
    else if (t < T('Böylece')) f = { focus: 6.5, coc: 2, range: 6 };
    else if (t < T('Yani')) f = focusOn(V(t < T('kimse', 2) ? 1.15 : -1.15, 1.5, -1.95), 7, 2);
    else if (t < T('İki')) f = focusOn(STONE.clone().setY(1.2), 5, 3);
    else f = focusOn(HOLLOW, 8, .7);
    look = { ...f, sat: lerpN(1.2, 1.15, dawn), lift: [lerpN(.1, .12, dawn), lerpN(.09, .1, dawn), lerpN(.17, .14, dawn)], bloom: .85, vignette: .24 };
  } else look = { ...focusOn(V(200.3, 1.4, -1.0), 6, 2.5), sat: 1.45, lift: [.1, .09, .14], bloom: .75, vignette: .2 };
  look.tint = GRADE[where];
  look.blur = cp.moving > .15 ? 16 : 0;
  look.flash = t >= T('Tıpkı') && t < T('Tıpkı') + 2 / FPS ? .35 : 0;
  return look;
}
const GRADE = { street: [1, .98, 1.03], bakery: [1.03, 1.0, .95] };
const FACE = { street: [1, .985, .97], bakery: [1, 1, .985] };
