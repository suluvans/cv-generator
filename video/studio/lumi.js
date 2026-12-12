// Ana karakter v2: tüylü lila uzaylı (galaksi gözler, kıvrık parlayan antenler, gözlük, yanardöner mont)
import * as THREE from 'three';

let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const S = (r, w = 64, h = 48) => new THREE.SphereGeometry(r, w, h);
function add(geo, mat, parent, p = [0, 0, 0], s = [1, 1, 1], r = [0, 0, 0]) {
  const m = new THREE.Mesh(geo, mat); m.position.set(...p); m.scale.set(...s); m.rotation.set(...r);
  m.castShadow = true; m.receiveShadow = true; parent.add(m); return m;
}
const grp = (parent, p = [0, 0, 0]) => { const g = new THREE.Group(); g.position.set(...p); parent.add(g); return g; };
const ctex = (c, srgb = true) => { const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };

// --- dokular ---
function noiseTex() {           // tüy kabukları için rastgele nokta haritası
  const [c, x] = canvas(1024, 1024); const im = x.createImageData(1024, 1024);
  for (let i = 0; i < 1024 * 1024; i++) { const v = Math.floor(rnd() * 255); im.data.set([v, v, v, 255], i * 4); }
  x.putImageData(im, 0, 0); const t = ctex(c, false); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(4, 3);
  t.magFilter = t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; return t;
}
function galaxy(x, cx, cy, R, stars = 120) {
  const g = x.createRadialGradient(cx, cy - R * .15, R * .05, cx, cy, R);
  g.addColorStop(0, '#2a0a55'); g.addColorStop(.45, '#5a1fb0'); g.addColorStop(.8, '#9b5cff'); g.addColorStop(1, '#2b0d55');
  x.fillStyle = g; x.beginPath(); x.arc(cx, cy, R, 0, Math.PI * 2); x.fill();
  x.save(); x.beginPath(); x.arc(cx, cy, R, 0, Math.PI * 2); x.clip();
  for (let i = 0; i < 10; i++) { const a = rnd() * 6.28, d = rnd() * R * .8, r = R * (.15 + rnd() * .3);
    const n = x.createRadialGradient(cx + Math.cos(a) * d, cy + Math.sin(a) * d, 0, cx + Math.cos(a) * d, cy + Math.sin(a) * d, r);
    n.addColorStop(0, ['rgba(255,110,220,.45)', 'rgba(110,170,255,.4)', 'rgba(190,120,255,.45)'][i % 3]); n.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = n; x.fillRect(cx - R, cy - R, R * 2, R * 2); }
  for (let i = 0; i < stars; i++) { const a = rnd() * 6.28, d = Math.sqrt(rnd()) * R, s = rnd() < .1 ? 2.6 : 1 + rnd();
    x.fillStyle = `rgba(255,255,255,${.4 + rnd() * .6})`; x.beginPath(); x.arc(cx + Math.cos(a) * d, cy + Math.sin(a) * d, s, 0, 6.28); x.fill(); }
  x.restore();
}
function eyeTex() {             // göz küresi: önde (u=.25) galaksi iris + göz bebeği
  const [c, x] = canvas(2048, 1024);
  x.fillStyle = '#f6f2ff'; x.fillRect(0, 0, 2048, 1024);
  const cx = 512, cy = 560, R = 270;
  x.fillStyle = '#1a0838'; x.beginPath(); x.arc(cx, cy, R + 14, 0, 6.28); x.fill();
  galaxy(x, cx, cy, R, 220);
  const p = x.createRadialGradient(cx, cy, 0, cx, cy, 110); p.addColorStop(0, '#05010d'); p.addColorStop(.8, '#0d0322'); p.addColorStop(1, 'rgba(13,3,34,0)');
  x.fillStyle = p; x.beginPath(); x.arc(cx, cy, 110, 0, 6.28); x.fill();
  return ctex(c);
}
function lensTex() { const [c, x] = canvas(512, 512); galaxy(x, 256, 256, 256, 90); return ctex(c); }
function glitterTex() { const [c, x] = canvas(512, 512); x.fillStyle = '#000'; x.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 900; i++) { x.fillStyle = `rgba(255,${200 + rnd() * 55},255,${rnd()})`; x.fillRect(rnd() * 512, rnd() * 512, 1.5, 1.5); }
  const t = ctex(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 2); return t; }
function logoTex(kind) { const [c, x] = canvas(256, 256); x.fillStyle = '#2a1050'; x.fillRect(0, 0, 256, 256);
  x.strokeStyle = x.fillStyle = '#e9d6ff'; x.lineWidth = 12; x.shadowColor = '#c98bff'; x.shadowBlur = 20;
  if (kind === 'planet') { x.beginPath(); x.arc(128, 128, 52, 0, 6.28); x.stroke(); x.beginPath(); x.ellipse(128, 128, 105, 30, -.35, 0, 6.28); x.stroke(); }
  else { x.beginPath(); x.ellipse(128, 120, 62, 80, 0, 0, 6.28); x.fill(); x.fillStyle = '#2a1050';
    x.beginPath(); x.ellipse(100, 125, 22, 12, .5, 0, 6.28); x.fill(); x.beginPath(); x.ellipse(156, 125, 22, 12, -.5, 0, 6.28); x.fill(); }
  return ctex(c); }

// --- tüylü kabuk (shell fur) ---
let FUR_GROUPS = [];
function furry(geo, parent, p, s, r, base, tip, shells = 14, len = .07, rough = .9) {
  const g = grp(parent, p); g.scale.set(...s); g.rotation.set(...r);
  const baseMat = new THREE.MeshPhysicalMaterial({ color: base, roughness: rough, sheen: .5, sheenColor: new THREE.Color(tip), sheenRoughness: .5 });
  add(geo, baseMat, g);
  const nt = noiseTex(), cb = new THREE.Color(base), ct = new THREE.Color(tip);
  g.userData.shells = []; g.userData.len = len; FUR_GROUPS.push(g);
  for (let i = 1; i <= shells; i++) {
    const k = i / shells;
    const m = new THREE.MeshStandardMaterial({ color: cb.clone().lerp(ct, k * .35), roughness: 1, alphaMap: nt, alphaTest: .45 + k * .5, transparent: false });
    const sh = new THREE.Mesh(geo, m); sh.scale.setScalar(1 + k * len); sh.castShadow = false; sh.receiveShadow = true; g.add(sh); g.userData.shells.push([sh, k]);
  }
  return g;
}

export function makeLumi(scene) {
  const C = {}; FUR_GROUPS = [];
  C.root = grp(scene); C.body = grp(C.root);
  const FUR = 0x9d7fe0, FUR_TIP = 0xcfbcff, PINK = 0xffa8d8;
  const lilacSkin = new THREE.MeshPhysicalMaterial({ color: 0xc9b6ff, roughness: .75, sheen: 1, sheenColor: new THREE.Color(0xfff0ff) });
  const metal = new THREE.MeshStandardMaterial({ color: 0xd6cfe0, metalness: 1, roughness: .22 });
  const leather = new THREE.MeshStandardMaterial({ color: 0x3b2a38, roughness: .55 });
  const jacket = new THREE.MeshPhysicalMaterial({ color: 0xf4f0ff, roughness: .3, iridescence: 1, iridescenceIOR: 1.6, iridescenceThicknessRange: [150, 900], clearcoat: .6, clearcoatRoughness: .2, sheen: .6, sheenColor: new THREE.Color(0xc8a8ff) });
  const cuff = new THREE.MeshPhysicalMaterial({ color: 0xf2ecdf, roughness: .95, sheen: 1, sheenColor: new THREE.Color(0xffffff) });
  const pants = new THREE.MeshPhysicalMaterial({ color: 0x6b2f8e, roughness: .9, sheen: 1, sheenColor: new THREE.Color(0xb070d0) });
  const glow = (c, i = 1.6) => new THREE.MeshPhysicalMaterial({ color: c, emissive: c, emissiveIntensity: i, roughness: .15, transmission: .2, clearcoat: 1 });

  // ---- gövde (küçük, chibi) ----
  const b = C.body;
  add(S(.55), jacket, b, [0, 1.0, 0], [1, 1.08, .88]);
  add(new THREE.TorusGeometry(.42, .2, 20, 48), jacket, b, [0, 1.48, -.05], [1, 1, .8], [Math.PI / 2 - .15, 0, 0]);      // kapüşon yakası
  add(new THREE.CircleGeometry(.12, 32), new THREE.MeshBasicMaterial({ map: logoTex('planet') }), b, [-.42, 1.08, .38], [1, 1, 1], [0, -.75, 0]);
  [-.18, .18].forEach(x => add(new THREE.CylinderGeometry(.008, .008, .45, 6), new THREE.MeshStandardMaterial({ color: 0x9b6ad8 }), b, [x * .5, 1.12, .5], [1, 1, 1], [.15, 0, 0]));
  // kulaklık (boyunda)
  add(new THREE.TorusGeometry(.5, .05, 12, 48, Math.PI * 1.2), leather, b, [0, 1.5, -.08], [1, 1, 1], [Math.PI / 2 - .3, 0, Math.PI * -.1 - Math.PI * .5]);
  [-1, 1].forEach(s => { const cup = grp(b, [s * .5, 1.42, .2]); cup.rotation.set(0, s * .9, 0);
    add(new THREE.CylinderGeometry(.22, .22, .14, 40), metal, cup, [0, 0, 0], [1, 1, 1], [Math.PI / 2, 0, 0]);
    add(new THREE.TorusGeometry(.2, .05, 12, 40), leather, cup, [0, 0, -.08]);
    add(new THREE.CircleGeometry(.15, 40), new THREE.MeshBasicMaterial({ map: logoTex('alien') }), cup, [0, 0, .075]); });
  // kollar
  C.arms = [-1, 1].map(s => { const a = grp(b, [s * .5, 1.25, 0]);
    add(new THREE.CapsuleGeometry(.16, .32, 8, 20), jacket, a, [s * .05, -.25, 0]);
    add(new THREE.CylinderGeometry(.15, .15, .1, 24), cuff, a, [s * .05, -.5, 0]);
    C[s < 0 ? 'handL' : 'handR'] = furry(S(.15, 32, 24), a, [s * .05, -.63, 0], [1, 1.1, 1], [0, 0, 0], 0xcdb9ff, FUR_TIP, 8, .08);
    return a; });
  // bacaklar
  C.legs = [-.22, .22].map(x => { const l = grp(b, [x, .5, 0]);
    add(S(.24, 32, 24), pants, l, [0, 0, 0], [1, 1.1, 1]); add(S(.2, 32, 24), new THREE.MeshPhysicalMaterial({ color: 0xece6f5, roughness: .5 }), l, [0, -.38, .08], [1, .6, 1.35]); return l; });
  // sırt çantası + UFO anahtarlık
  const bag = grp(b, [0, 1.05, -.5]);
  add(new THREE.BoxGeometry(.75, .7, .32, 4, 4, 4), new THREE.MeshStandardMaterial({ color: 0xa9a2b8, metalness: .6, roughness: .35 }), bag);
  add(new THREE.BoxGeometry(.55, .3, .12), leather, bag, [0, -.12, -.2]);
  const ufo = grp(bag, [-.42, -.25, -.05]);
  add(new THREE.TorusGeometry(.09, .025, 10, 32), glow(0xd27bff, 2), ufo, [0, 0, 0], [1, 1, 1], [Math.PI / 2, 0, 0]);
  add(S(.05, 16, 12), glow(0xf0c8ff, 1.5), ufo, [0, .03, 0]);

  // ---- KAFA (büyük) ----
  const H = C.head = grp(b, [0, 2.15, 0]);
  furry(S(1, 96, 64), H, [0, 0, 0], [1.12, .98, 1], [0, 0, 0], FUR, FUR_TIP, 12, .045);
  // yanaklar / burun bölgesi
  furry(S(.5, 48, 32), H, [0, -.38, .7], [1.25, .75, .55], [0, 0, 0], 0xd2c2ff, 0xf7f0ff, 8, .07);
  add(S(.07, 24, 16), new THREE.MeshPhysicalMaterial({ color: 0xf7a6d4, roughness: .35, clearcoat: 1 }), H, [0, -.24, 1.05], [1.3, .8, .9]);
  C.smile = add(new THREE.TorusGeometry(.1, .016, 8, 24, Math.PI * .8), new THREE.MeshStandardMaterial({ color: 0x5a2a6a }), H, [0, -.4, 1.02], [1, .6, 1], [0, 0, Math.PI * 1.1]);
  C.mouthO = add(S(.15, 32, 24), new THREE.MeshStandardMaterial({ color: 0x3a1238, roughness: .6 }), H, [0, -.45, 1.06], [1, 1, .4]);
  add(S(.08, 24, 16), new THREE.MeshStandardMaterial({ color: 0xff7fb0 }), C.mouthO, [0, -.07, .1], [1.2, .6, .5]);
  C.mouthO.scale.setScalar(.001);
  const glit = glitterTex();
  [-1, 1].forEach(s => add(S(.2, 32, 24), new THREE.MeshPhysicalMaterial({ color: PINK, transparent: true, opacity: .75, roughness: .4, emissive: 0xff9ad8, emissiveMap: glit, emissiveIntensity: 1.4 }), H, [s * .66, -.32, .8], [1.2, .7, .4], [0, s * .6, 0]));
  // gözler
  const et = eyeTex();
  C.eyes = [-1, 1].map(s => { const e = grp(H, [s * .4, -.02, .8]); e.rotation.set(0, s * .3, 0);
    const ball = e.userData.ball = add(S(.38, 64, 48), new THREE.MeshPhysicalMaterial({ map: et, roughness: .05, clearcoat: 1, clearcoatRoughness: 0 }), e, [0, 0, 0], [1, 1.12, .75]);
    const hl = new THREE.MeshBasicMaterial({ color: 0xffffff });
    add(S(.075, 16, 12), hl, e, [.1, .15, .29], [1, 1.2, .5]); add(S(.035, 12, 8), hl, e, [-.11, -.12, .29]);
    add(new THREE.TorusGeometry(.38, .03, 8, 48, Math.PI * .85), new THREE.MeshStandardMaterial({ color: 0x241033 }), e, [0, .03, .08], [1, 1.12, .75], [0, 0, Math.PI * .08]);
    const lidP = grp(e); lidP.scale.set(1, 1.12, .78);
    const lid = add(new THREE.SphereGeometry(.4, 48, 24, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshPhysicalMaterial({ color: 0xa98ae6, roughness: .8, sheen: 1, sheenColor: new THREE.Color(FUR_TIP), side: THREE.DoubleSide }), lidP);
    add(new THREE.TorusGeometry(.4, .03, 8, 48, Math.PI), new THREE.MeshStandardMaterial({ color: 0x241033 }), lid, [0, 0, 0], [1, 1, 1], [Math.PI / 2, 0, 0]);
    e.userData.lid = lidP;
    return e; });
  // kulaklar (büyük, yana doğru)
  C.ears = [-1, 1].map(s => { const ear = grp(H, [s * .95, .05, -.15]); ear.scale.setScalar(.85); ear.rotation.set(0, s * .4, -s * (Math.PI / 2 + .3));
    furry(new THREE.SphereGeometry(.42, 48, 32), ear, [0, .62, 0], [1, 1.95, .36], [0, 0, 0], FUR, FUR_TIP, 10, .06);
    add(new THREE.SphereGeometry(.3, 48, 32), new THREE.MeshPhysicalMaterial({ color: 0xffb0d6, roughness: .5, emissive: 0xff8ccc, emissiveMap: glit, emissiveIntensity: .8 }), ear, [0, .64, .1], [1, 1.85, .2]);
    return ear; });
  // antenler (kıvrık, ucu parlayan küre)
  const antMat = new THREE.MeshPhysicalMaterial({ color: 0xb79af0, emissive: 0xb784ff, emissiveMap: glit, emissiveIntensity: .6, roughness: .3, clearcoat: 1 });
  C.antennae = [-1, 1].map(s => { const a = grp(H, [s * .32, .85, -.05]);
    const curve = new THREE.CatmullRomCurve3([[0, 0, 0], [s * .1, .45, -.05], [s * .3, .85, 0], [s * .55, 1.05, .2], [s * .66, .9, .42], [s * .5, .78, .5]].map(v => new THREE.Vector3(...v)));
    add(new THREE.TubeGeometry(curve, 64, .055, 16), antMat, a);
    a.userData.bulb = add(S(.2, 48, 32), glow(0xc59cff, .8), a, [s * .44, .82, .56]);
    add(S(.06, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffffff }), a, [s * .44 + .06, .92, .72]);
    return a; });
  // gözlük (alında) + kayış
  const gog = grp(H, [0, .62, .5]); gog.rotation.x = -.55;
  const lt = lensTex();
  [-1, 1].forEach(s => { const l = grp(gog, [s * .34, 0, .18]); l.rotation.y = s * .22;
    add(new THREE.CylinderGeometry(.27, .29, .16, 48, 1, true), metal, l, [0, 0, 0], [1, 1, 1], [Math.PI / 2, 0, 0]);
    add(new THREE.TorusGeometry(.27, .05, 16, 48), metal, l, [0, 0, .08]);
    add(new THREE.CircleGeometry(.25, 48), new THREE.MeshPhysicalMaterial({ map: lt, emissive: 0xffffff, emissiveMap: lt, emissiveIntensity: .9, roughness: .05, clearcoat: 1 }), l, [0, 0, .06]); });
  add(new THREE.BoxGeometry(.18, .07, .1), metal, gog, [0, .02, .22]);

  C.fur = FUR_GROUPS;
  // ---- kontroller ----
  C.lids = k => C.eyes.forEach(e => e.userData.lid.rotation.x = -Math.PI / 2 - .25 + k * (Math.PI + .25));   // 0 açık, 1 kapalı
  C.look = (x, y) => C.eyes.forEach(e => e.userData.ball.rotation.set(-y * .45, x * .55, 0));
  C.eyeScale = k => C.eyes.forEach(e => e.scale.setScalar(k));
  C.mouth = (o, smile = 1) => { C.mouthO.scale.set(Math.max(.001, o), Math.max(.001, o * 1.2), .4 * Math.max(.001, o)); C.smile.visible = o < .25 && smile > 0; };
  C.glow = k => C.antennae.forEach(a => a.userData.bulb.material.emissiveIntensity = k);
  C.puff = k => C.fur.forEach(g => g.userData.shells.forEach(([m, kk]) => m.scale.setScalar(1 + kk * (g.userData.len + k * .55))));
  C.lids(0); C.look(0, 0);
  return C;
}

export function spaceBackground(w, h) {
  const [c, x] = canvas(w, h);
  const g = x.createRadialGradient(w * .5, h * .35, 0, w * .5, h * .4, h * .9);
  g.addColorStop(0, '#2c1b63'); g.addColorStop(.5, '#140b35'); g.addColorStop(1, '#05030f');
  x.fillStyle = g; x.fillRect(0, 0, w, h);
  for (let i = 0; i < 12; i++) { const nx = rnd() * w, ny = rnd() * h; const n = x.createRadialGradient(nx, ny, 0, nx, ny, 200 + rnd() * 300);
    n.addColorStop(0, ['rgba(160,80,255,.18)', 'rgba(80,140,255,.15)', 'rgba(255,90,200,.12)'][i % 3]); n.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = n; x.fillRect(0, 0, w, h); }
  for (let i = 0; i < 700; i++) { x.fillStyle = `rgba(255,255,255,${rnd() * .9})`; x.beginPath(); x.arc(rnd() * w, rnd() * h, rnd() < .05 ? 2.2 : rnd() * 1.3, 0, 6.28); x.fill(); }
  // gezegen
  const px = w * .82, py = h * .16, pr = w * .3;
  const pg = x.createRadialGradient(px - pr * .4, py - pr * .3, pr * .1, px, py, pr);
  pg.addColorStop(0, '#9ad7ff'); pg.addColorStop(.6, '#3d63c9'); pg.addColorStop(1, '#151a4a');
  x.shadowColor = '#6aa8ff'; x.shadowBlur = 80; x.fillStyle = pg; x.beginPath(); x.arc(px, py, pr, 0, 6.28); x.fill();
  const t = ctex(c); return t;
}

export const makeOko = makeLumi;
