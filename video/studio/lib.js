// Mini stüdyo: ortak yardımcılar + karakterler (THREE global olarak yüklenmiş olmalı)
(function () {
  const L = {};
  L.clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  L.prog = (t, a, b) => L.clamp((t - a) / (b - a));
  L.lerp = (a, b, k) => a + (b - a) * k;
  L.easeOut = x => 1 - Math.pow(1 - x, 3);
  L.easeInOut = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
  L.easeBack = x => { const c = 2.2, c3 = c + 1; return 1 + c3 * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };

  const grad = new THREE.DataTexture(new Uint8Array([110, 110, 110, 255, 190, 190, 190, 255, 255, 255, 255, 255]), 3, 1);
  grad.minFilter = grad.magFilter = THREE.NearestFilter; grad.needsUpdate = true;
  L.toon = (c, extra = {}) => new THREE.MeshToonMaterial(Object.assign({ color: c, gradientMap: grad }, extra));
  L.S = (r, d = 32) => new THREE.SphereGeometry(r, d, Math.round(d / 2) + 4);
  L.mesh = (geo, mat, parent, p = [0, 0, 0], s = [1, 1, 1], r = [0, 0, 0]) => {
    const m = new THREE.Mesh(geo, mat); m.position.set(...p); m.scale.set(...s); m.rotation.set(...r);
    m.castShadow = true; m.receiveShadow = true; parent.add(m); return m;
  };
  L.group = (parent, p = [0, 0, 0]) => { const g = new THREE.Group(); g.position.set(...p); parent.add(g); return g; };
  const BLACK = L.toon(0x1d1a2b), WHITE = new THREE.MeshBasicMaterial({ color: 0xffffff });

  // parlak, sevimli siyah göz (içinde iki ışık noktası)
  L.cuteEye = (parent, p, r, mat = BLACK) => {
    const e = L.group(parent, p);
    L.mesh(L.S(r, 32), mat, e, [0, 0, 0], [1, 1.22, .55]);
    L.mesh(L.S(r * .34, 12), WHITE, e, [r * .32, r * .42, r * .42]);
    L.mesh(L.S(r * .15, 8), WHITE, e, [-r * .3, -r * .38, r * .48]);
    return e;
  };
  L.smile = (parent, p, r, mat = BLACK, thick = .025) => {
    const m = L.mesh(new THREE.TorusGeometry(r, thick, 8, 24, Math.PI), mat, parent, p); m.rotation.z = Math.PI; return m;
  };

  // ---------------- UZAYLI TASARIMLARI ----------------
  // Hepsi aynı "rig" yapısını döndürür: root > body(squash) > parçalar
  L.makeAlien = function (variant, scene) {
    const A = { variant };
    A.root = L.group(scene); A.body = L.group(A.root);
    const b = A.body;

    if (variant === 1) {          // ZİBO — nane yeşili fasulye, tek anten
      const skin = L.toon(0x7eeec0), light = L.toon(0xc9fbe6), dark = L.toon(0x52cfa0);
      L.mesh(L.S(.8, 64), skin, b, [0, 1.0, 0], [1, 1.22, .95]);
      L.mesh(L.S(.52, 32), light, b, [0, .78, .42], [1, 1.05, .5]);
      [[-.42, 1.72, .35, .07], [.5, 1.6, .4, .05], [-.6, 1.35, .45, .045]].forEach(([x, y, z, r]) => L.mesh(L.S(r, 12), dark, b, [x, y, z], [1, 1, .4]));
      A.eyes = [L.cuteEye(b, [-.3, 1.3, .66], .17), L.cuteEye(b, [.3, 1.3, .66], .17)];
      [-.52, .52].forEach(x => L.mesh(L.S(.11, 16), L.toon(0xff9ec4), b, [x, 1.08, .6], [1, .6, .3]));
      A.mouth = L.smile(b, [0, 1.06, .76], .08);
      A.antenna = L.group(b, [0, 1.92, 0]);
      L.mesh(new THREE.CylinderGeometry(.025, .035, .5, 8), dark, A.antenna, [0, .25, 0]);
      A.bulb = L.mesh(L.S(.11, 24), L.toon(0xff5fa2, { emissive: 0xff3d8b, emissiveIntensity: .7 }), A.antenna, [0, .55, 0]);
      A.arms = [-1, 1].map(s => { const a = L.group(b, [s * .74, 1.0, .1]); L.mesh(L.S(.15, 16), skin, a, [s * .1, -.12, 0], [.8, 1.5, .8]); return a; });
      A.feet = [-.3, .3].map(x => L.mesh(L.S(.2, 16), dark, b, [x, .08, .15], [1, .55, 1.3]));
    }

    if (variant === 2) {          // OKO — lavanta, tek dev göz, iki anten
      const skin = L.toon(0xb59bff), light = L.toon(0xe3d8ff), dark = L.toon(0x8a6ee6);
      L.mesh(L.S(.85, 64), skin, b, [0, .95, 0], [1, 1.05, .95]);
      L.mesh(L.S(.5, 32), light, b, [0, .62, .48], [1, .9, .45]);
      const eye = L.group(b, [0, 1.2, .62]); A.eyes = [eye];
      L.mesh(L.S(.4, 48), L.toon(0xffffff), eye, [0, 0, 0], [1, 1, .5]);
      L.mesh(L.S(.24, 32), L.toon(0x3ee0d0), eye, [0, 0, .12], [1, 1, .5]);
      L.mesh(L.S(.13, 24), BLACK, eye, [0, 0, .2], [1, 1, .4]);
      L.mesh(L.S(.06, 12), WHITE, eye, [.08, .09, .25]);
      A.lid = L.mesh(L.S(.42, 48, ), skin, eye, [0, .02, -.02], [1.02, 1.02, .55]); A.lid.visible = false;
      A.mouth = L.smile(b, [0, .68, .8], .1);
      A.antenna = L.group(b, [0, 1.8, 0]);
      [-1, 1].forEach(s => { const g = L.group(A.antenna, [s * .25, 0, 0]); g.rotation.z = -s * .35;
        L.mesh(new THREE.CylinderGeometry(.025, .035, .45, 8), dark, g, [0, .22, 0]); L.mesh(L.S(.09, 16), L.toon(0xffd84a, { emissive: 0xffb000, emissiveIntensity: .5 }), g, [0, .48, 0]); });
      [-1, 1].forEach(s => { const f = L.mesh(new THREE.ConeGeometry(.15, .4, 12), dark, b, [s * .82, 1.25, 0], [1, 1, .4]); f.rotation.z = -s * 1.1; });
      A.arms = [-1, 1].map(s => { const a = L.group(b, [s * .8, .85, .1]); L.mesh(L.S(.14, 16), skin, a, [s * .1, -.1, 0], [.8, 1.5, .8]); return a; });
      A.feet = [-.32, .32].map(x => L.mesh(L.S(.2, 16), dark, b, [x, .08, .15], [1, .55, 1.3]));
    }

    if (variant === 3) {          // BİP — cam kasklı mini astronot
      const skin = L.toon(0x8ce86a), suit = L.toon(0xff8c3a), suitD = L.toon(0xd9641e), grey = L.toon(0xdfe6f0);
      L.mesh(L.S(.55, 48), suit, b, [0, .62, 0], [1, 1.05, .95]);
      L.mesh(new THREE.CircleGeometry(.12, 24), L.toon(0x3a7bff), b, [-.2, .82, .53], [1, 1, 1], [0, -.35, 0]);
      L.mesh(new THREE.TorusGeometry(.42, .07, 12, 40), grey, b, [0, 1.12, 0], [1, 1, 1], [Math.PI / 2, 0, 0]);
      L.mesh(new THREE.BoxGeometry(.6, .62, .3), grey, b, [0, .75, -.55]);
      const head = L.group(b, [0, 1.55, 0]);
      L.mesh(L.S(.45, 48), skin, head, [0, 0, 0], [1.1, 1, 1]);
      [-1, 1].forEach(s => { const f = L.mesh(new THREE.ConeGeometry(.12, .35, 12), skin, head, [s * .5, .05, 0], [1, 1, .4]); f.rotation.z = -s * 1.3; });
      A.eyes = [L.cuteEye(head, [-.18, .05, .38], .12, L.toon(0x14284a)), L.cuteEye(head, [.18, .05, .38], .12, L.toon(0x14284a))];
      A.mouth = L.smile(head, [0, -.17, .43], .06);
      const glass = new THREE.MeshPhysicalMaterial({ color: 0xbfe8ff, transparent: true, opacity: .22, roughness: .05, metalness: 0, depthWrite: false });
      const helm = new THREE.Mesh(L.S(.72, 64), glass); helm.position.y = .05; head.add(helm);
      L.mesh(L.S(.1, 12), WHITE, head, [-.35, .4, .5], [1, 1.6, .5]);
      A.antenna = L.group(head, [0, .7, 0]);
      L.mesh(new THREE.CylinderGeometry(.02, .02, .25, 8), grey, A.antenna, [0, .12, 0]);
      A.bulb = L.mesh(L.S(.07, 16), L.toon(0xff4f6d, { emissive: 0xff2040, emissiveIntensity: .8 }), A.antenna, [0, .27, 0]);
      A.arms = [-1, 1].map(s => { const a = L.group(b, [s * .55, .78, .05]); L.mesh(new THREE.CapsuleGeometry(.11, .22, 6, 12), suit, a, [s * .08, -.12, 0], [1, 1, 1], [0, 0, s * .5]); L.mesh(L.S(.1, 12), grey, a, [s * .17, -.3, 0]); return a; });
      A.feet = [-.22, .22].map(x => L.mesh(L.S(.17, 16), suitD, b, [x, .08, .12], [1, .6, 1.35]));
    }

    A.blink = k => { A.eyes.forEach(e => e.scale.y = k); if (A.lid) A.lid.visible = k < .5; };
    return A;
  };

  // standart stüdyo ışığı
  L.lights = function (scene) {
    scene.add(new THREE.HemisphereLight(0xffffff, 0xa0b4d0, 1.0));
    const key = new THREE.DirectionalLight(0xfff4e0, 2.2); key.position.set(4, 8, 6); key.castShadow = true;
    key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 1, far: 30 }); key.shadow.bias = -.0005; key.shadow.normalBias = .03;
    scene.add(key);
    const rim = new THREE.DirectionalLight(0xb8d8ff, 1.2); rim.position.set(-5, 4, -5); scene.add(rim);
    return { key, rim };
  };
  window.STUDIO = L;
})();
