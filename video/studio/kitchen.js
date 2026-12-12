// Mutfak seti + retro kahve makinesi (tekrar kullanılabilir set)
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const add = (geo, mat, parent, p = [0, 0, 0], s = [1, 1, 1], r = [0, 0, 0]) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(...p); m.scale.set(...s); m.rotation.set(...r);
  m.castShadow = true; m.receiveShadow = true; parent.add(m); return m;
};
const grp = (parent, p = [0, 0, 0]) => { const g = new THREE.Group(); g.position.set(...p); parent.add(g); return g; };
const std = (c, o = {}) => new THREE.MeshStandardMaterial(Object.assign({ color: c, roughness: .6 }, o));
const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const tex = (c, rep) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); } return t; };

function tileTex() { const [c, x] = cv(256, 256); x.fillStyle = '#e9f6ef'; x.fillRect(0, 0, 256, 256);
  x.fillStyle = '#bfe3d3'; for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) { x.beginPath(); x.roundRect(i * 128 + 5, j * 128 + 5, 118, 118, 10); x.fill(); }
  x.fillStyle = 'rgba(255,255,255,.5)'; for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) x.fillRect(i * 128 + 16, j * 128 + 14, 40, 6); return tex(c, [10, 5]); }
function woodTex() { const [c, x] = cv(512, 128); x.fillStyle = '#e2c39a'; x.fillRect(0, 0, 512, 128);
  for (let i = 0; i < 60; i++) { x.strokeStyle = `rgba(150,100,55,${.05 + Math.random() * .12})`; x.lineWidth = 1 + Math.random() * 2; x.beginPath(); const y = Math.random() * 128; x.moveTo(0, y); x.bezierCurveTo(170, y + 6, 340, y - 6, 512, y + 3); x.stroke(); }
  return tex(c, [3, 1]); }
function skyTex() { const [c, x] = cv(256, 512); const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, '#6cc4ff'); g.addColorStop(1, '#d8f1ff'); x.fillStyle = g; x.fillRect(0, 0, 256, 512);
  x.fillStyle = '#fff'; [[60, 140, 40], [100, 130, 50], [140, 145, 36], [170, 330, 30], [200, 320, 40]].forEach(([a, b, r]) => { x.beginPath(); x.arc(a, b, r, 0, 6.28); x.fill(); }); return tex(c); }

export function makeKitchen(scene) {
  const K = {};
  // tezgâh
  add(new THREE.BoxGeometry(14, .3, 4.2), std(0xffffff, { map: woodTex(), roughness: .45 }), scene, [0, -.15, -.1]);
  add(new THREE.BoxGeometry(14, 3.5, 3.9), std(0xf3c6cf, { roughness: .7 }), scene, [0, -2.05, -.2]);
  for (let i = -3; i <= 3; i++) { add(new THREE.BoxGeometry(1.9, 3.0, .06), std(0xf7d3da, { roughness: .6 }), scene, [i * 2, -2.0, 1.78]);
    add(new THREE.CapsuleGeometry(.05, .4, 4, 8), std(0xd9b46a, { metalness: .8, roughness: .3 }), scene, [i * 2 + .7, -.95, 1.85], [1, 1, 1], [0, 0, Math.PI / 2]); }
  // duvar
  add(new THREE.PlaneGeometry(30, 16), std(0xffffff, { map: tileTex(), roughness: .5 }), scene, [0, 4, -2.2]);
  // pencere
  const win = grp(scene, [-2.6, 3.4, -2.15]);
  add(new THREE.PlaneGeometry(2.4, 2.8), new THREE.MeshBasicMaterial({ map: skyTex() }), win);
  const frame = std(0xffffff, { roughness: .4 });
  [[0, 1.45, 2.6, .14], [0, -1.45, 2.6, .14], [0, 0, 2.5, .08]].forEach(([x, y, w, h]) => add(new THREE.BoxGeometry(w, h, .14), frame, win, [x, y, .05]));
  [[-1.25, 0], [1.25, 0], [0, 0]].forEach(([x], i) => add(new THREE.BoxGeometry(i < 2 ? .14 : .08, 3, .14), frame, win, [x, 0, .05]));
  // üst dolaplar
  for (let i = 0; i < 3; i++) { add(new RoundedBoxGeometry(1.9, 1.8, .8, 3, .06), std(0xfff6ea), scene, [.6 + i * 2, 6.2, -1.8]); add(new THREE.SphereGeometry(.07, 12, 8), std(0xd9b46a, { metalness: .8, roughness: .3 }), scene, [.6 + i * 2 + .7, 5.6, -1.38]); }
  // saksı bitkisi
  const plant = grp(scene, [-3.2, 0, -1.2]);
  add(new THREE.CylinderGeometry(.42, .32, .7, 32), std(0xff8f5a), plant, [0, .35, 0]);
  const leaf = std(0x49b86b, { roughness: .5 });
  for (let i = 0; i < 9; i++) { const a = i / 9 * 6.28; const l = add(new THREE.SphereGeometry(.22, 16, 12), leaf, plant, [Math.cos(a) * .25, .95 + (i % 3) * .25, Math.sin(a) * .25], [.6, 1.6, .35]); l.rotation.set(Math.sin(a) * .5, a, Math.cos(a) * .5); }
  // kavanoz
  const jar = grp(scene, [3.4, 0, -1.3]);
  add(new THREE.CylinderGeometry(.35, .35, .9, 32), new THREE.MeshPhysicalMaterial({ color: 0xffffff, transmission: .6, roughness: .1, transparent: true, opacity: .5 }), jar, [0, .45, 0]);
  add(new THREE.CylinderGeometry(.37, .37, .14, 32), std(0xff6b6b), jar, [0, .95, 0]);
  for (let i = 0; i < 7; i++) add(new THREE.SphereGeometry(.1, 10, 8), std([0xffd23f, 0xff6fa8, 0x5ad1ff][i % 3]), jar, [(i % 3 - 1) * .15, .15 + Math.floor(i / 3) * .2, (i % 2) * .1 - .05]);

  // ---------------- KAHVE MAKİNESİ ----------------
  const M = K.machine = grp(scene, [1.35, 0, -.25]);
  const red = new THREE.MeshPhysicalMaterial({ color: 0xe8483f, roughness: .25, clearcoat: 1, clearcoatRoughness: .1 });
  const chrome = new THREE.MeshStandardMaterial({ color: 0xe8e8f0, metalness: 1, roughness: .15 });
  const blackM = std(0x1d1b22, { roughness: .35 });
  K.metals = [chrome, red];
  add(new RoundedBoxGeometry(2.0, .35, 1.6, 4, .08), chrome, M, [0, .18, 0]);                 // taban
  add(new RoundedBoxGeometry(2.0, 1.5, 1.6, 4, .15), red, M, [0, 2.55, 0]);                    // üst gövde
  add(new RoundedBoxGeometry(.6, 2.3, 1.6, 4, .12), red, M, [-.7, 1.4, 0]);                    // sol kolon
  add(new RoundedBoxGeometry(.6, 2.3, 1.6, 4, .12), red, M, [.7, 1.4, 0]);                     // sağ kolon
  add(new RoundedBoxGeometry(2.05, .12, 1.65, 3, .05), chrome, M, [0, 3.33, 0]);              // üst plaka
  add(new THREE.BoxGeometry(.8, .06, 1.1), chrome, M, [0, .4, .1]);                             // damlama tepsisi
  // grup başlığı + portafiltre
  add(new THREE.CylinderGeometry(.3, .3, .3, 32), chrome, M, [0, 1.65, .55]);
  add(new THREE.CylinderGeometry(.32, .26, .22, 32), chrome, M, [0, 1.42, .55]);
  add(new THREE.CapsuleGeometry(.07, .7, 6, 12), blackM, M, [0, 1.42, 1.1], [1, 1, 1], [Math.PI / 2 - .2, 0, 0]);
  K.spout = new THREE.Vector3(0, 1.28, .55);
  // ekran
  const [dc, dx] = cv(256, 128); K.dispTex = tex(dc); K.dispCtx = dx; K.dispState = null;
  K.display = add(new THREE.PlaneGeometry(.9, .45), new THREE.MeshBasicMaterial({ map: K.dispTex, toneMapped: false }), M, [0, 2.6, .81]);
  add(new THREE.TorusGeometry(.5, .04, 8, 4), chrome, M, [0, 2.6, .81], [1, .55, 1], [0, 0, Math.PI / 4]);
  // basınç saati
  add(new THREE.CylinderGeometry(.22, .22, .08, 32), chrome, M, [.62, 2.65, .82], [1, 1, 1], [Math.PI / 2, 0, 0]);
  add(new THREE.CircleGeometry(.18, 32), std(0xfffbe8), M, [.62, 2.65, .865]);
  K.needle = add(new THREE.BoxGeometry(.02, .15, .01), std(0xd02020), M, [.62, 2.65, .875]); K.needle.geometry.translate(0, .07, 0);
  // büyük düğme (sol yanda, Oko'ya bakıyor)
  K.buttonG = grp(M, [-1.01, .78, .35]);
  add(new THREE.CylinderGeometry(.28, .3, .08, 32), chrome, K.buttonG, [0, 0, 0], [1, 1, 1], [0, 0, Math.PI / 2]);
  K.button = add(new THREE.CylinderGeometry(.21, .21, .14, 32), new THREE.MeshPhysicalMaterial({ color: 0xff2a2a, emissive: 0xff1010, emissiveIntensity: .4, clearcoat: 1, roughness: .2 }), K.buttonG, [-.08, 0, 0], [1, 1, 1], [0, 0, Math.PI / 2]);
  // buhar çubuğu (sol)
  const wand = new THREE.CatmullRomCurve3([[-.7, 2.1, .75], [-.78, 2.1, 1.1], [-.92, 1.85, 1.25], [-.95, 1.55, 1.25]].map(v => new THREE.Vector3(...v)));
  add(new THREE.TubeGeometry(wand, 32, .05, 12), chrome, M);
  add(new THREE.CylinderGeometry(.09, .06, .14, 16), chrome, M, [-.95, 1.5, 1.25]);
  K.nozzle = new THREE.Vector3(-.95, 1.42, 1.25);
  // üstteki fincanlar
  for (let i = 0; i < 3; i++) add(new THREE.CylinderGeometry(.16, .12, .25, 24), std(0xffffff, { roughness: .3 }), M, [-.55 + i * .55, 3.52, 0], [1, 1, 1], [Math.PI, 0, 0]);
  // tepsideki fincan
  K.cup = makeCup(); K.cup.position.set(0, .43, .1); M.add(K.cup);
  return K;
}

export function makeCup(full = false) {
  const g = new THREE.Group();
  add(new THREE.CylinderGeometry(.19, .14, .3, 32, 1, true), std(0xffffff, { roughness: .25, side: THREE.DoubleSide }), g, [0, .15, 0]);
  add(new THREE.CircleGeometry(.14, 24), std(0xffffff), g, [0, .005, 0], [1, 1, 1], [-Math.PI / 2, 0, 0]);
  add(new THREE.TorusGeometry(.08, .025, 8, 20), std(0xffffff, { roughness: .25 }), g, [.21, .16, 0]);
  const coffee = add(new THREE.CircleGeometry(.18, 24), std(0x6b3a1e, { roughness: .2 }), g, [0, .26, 0], [1, 1, 1], [-Math.PI / 2, 0, 0]);
  const foam = add(new THREE.CircleGeometry(.07, 24), std(0xf3e2c8), coffee, [0, 0, .002]);
  g.userData.coffee = coffee; coffee.visible = full; return g;
}

export function setDisplay(K, state, t) {
  if (K.dispState === state) return; K.dispState = state;
  const x = K.dispCtx; x.fillStyle = '#061a12'; x.fillRect(0, 0, 256, 128);
  const glowTxt = (txt, col, size = 54) => { x.font = `bold ${size}px DejaVu Sans Mono`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.shadowColor = col; x.shadowBlur = 18; x.fillStyle = col; x.fillText(txt, 128, 66); x.shadowBlur = 0; };
  if (state === 'ready') glowTxt('READY', '#5dff9d');
  if (state === 'beep') { x.fillStyle = '#1f6b44'; x.fillRect(0, 0, 256, 128); glowTxt('BEEP!', '#c8ffd9'); }
  if (state === 'happy') glowTxt('^_^', '#5dff9d', 70);
  if (state === 'grind') glowTxt('▓▓▓░░', '#ffd25d');
  if (state === 'err1') { x.fillStyle = '#5a0000'; x.fillRect(0, 0, 256, 128); glowTxt('ERROR', '#ff6b6b'); }
  if (state === 'err2') glowTxt('#$%&!', '#ff6b6b');
  if (state === 'off') {}
  K.dispTex.needsUpdate = true;
}
