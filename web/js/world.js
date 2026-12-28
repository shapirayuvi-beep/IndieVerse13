// The 3D galaxy: hub with planets and the ship, plus the surface of a planet once you land.
import * as THREE from 'three';
import { PLANETS } from './data.js';
import * as D from './doodle.js';

const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;

// ---------- shared materials ----------
function toonGradient() {
  const data = new Uint8Array([90, 160, 225, 255]);
  const t = new THREE.DataTexture(data, 4, 1, THREE.RedFormat);
  t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t;
}
const GRAD = toonGradient();
const outlineUniforms = { uTime: { value: 0 } };

function outlineMaterial(thick, color = D.CHALK) {
  return new THREE.ShaderMaterial({
    side: THREE.BackSide,
    uniforms: { uTime: outlineUniforms.uTime, uThick: { value: thick }, uColor: { value: new THREE.Color(color) } },
    vertexShader: `
      uniform float uTime; uniform float uThick;
      void main(){
        float st = floor(uTime * ${REDUCED ? '0.0' : '6.0'});
        float n = sin(position.x*5.1 + st*1.7) * sin(position.y*6.3 - st*1.1) * sin(position.z*4.7 + st*2.3);
        vec3 p = position + normal * uThick * (0.8 + 0.7 * n);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0);
      }`,
    fragmentShader: `uniform vec3 uColor; void main(){ gl_FragColor = vec4(uColor, 1.0); }`,
  });
}
function addOutline(mesh, thick, color) {
  const o = new THREE.Mesh(mesh.geometry, outlineMaterial(thick, color));
  o.renderOrder = -1; mesh.add(o); return o;
}
function toon(color, map) {
  const m = new THREE.MeshToonMaterial({ color, gradientMap: GRAD });
  if (map) { m.map = map; }
  return m;
}
function canvasTex(c) { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }

// A flat paper cutout standing on its bottom edge.
function cutout(tex, height, aspect) {
  const g = new THREE.PlaneGeometry(height * aspect, height); g.translate(0, height / 2, 0);
  const m = new THREE.MeshBasicMaterial({ map: tex, transparent: true, alphaTest: 0.08, side: THREE.DoubleSide });
  return new THREE.Mesh(g, m);
}
function spriteFrom(tex, height, aspect) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false }));
  s.scale.set(height * aspect, height, 1); return s;
}

// ---------- the ship (modelled after the hand sketch: pointy nose, bubble cockpit, swept wings, tall tail fin) ----------
function buildShip() {
  const ship = new THREE.Group();
  const cream = toon('#f3ead8'), violet = toon('#8f76e8'), gold = toon('#f2c14e'), dark = toon('#3b2f4a');
  const prof = [[0, 1.7], [0.16, 1.4], [0.3, 0.9], [0.36, 0.3], [0.35, -0.4], [0.28, -0.95], [0.18, -1.05], [0, -1.05]].reverse().map(([x, y]) => new THREE.Vector2(x, y));
  const bodyG = new THREE.LatheGeometry(prof, 24); bodyG.rotateX(Math.PI / 2); // +Y -> +Z nose forward
  const body = new THREE.Mesh(bodyG, cream); ship.add(body); addOutline(body, 0.035, D.INK);
  const cockpit = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 14), violet);
  cockpit.scale.set(0.2, 0.17, 0.46); cockpit.position.set(0, 0.26, 0.45); ship.add(cockpit); addOutline(cockpit, 0.05, D.INK);
  // swept wings
  const ws = new THREE.Shape(); ws.moveTo(0, 0.35); ws.lineTo(1.35, -0.45); ws.quadraticCurveTo(1.38, -0.72, 1.15, -0.72); ws.lineTo(0, -0.55); ws.closePath();
  const wg = new THREE.ExtrudeGeometry(ws, { depth: 0.07, bevelEnabled: false }); wg.rotateX(-Math.PI / 2); wg.translate(0, -0.03, 0);
  for (const sx of [1, -1]) {
    const w = new THREE.Mesh(wg, violet); w.scale.x = sx; w.position.set(sx * 0.2, -0.06, -0.1); if (sx < 0) w.material = violet; ship.add(w); addOutline(w, 0.03, D.INK);
  }
  // tall curved tail fin (like the sketch)
  const fs = new THREE.Shape(); fs.moveTo(0, 0); fs.quadraticCurveTo(-0.05, 0.75, 0.25, 1.15); fs.quadraticCurveTo(0.55, 1.1, 0.62, 0.95); fs.quadraticCurveTo(0.35, 0.55, 0.62, 0); fs.closePath();
  const fg = new THREE.ExtrudeGeometry(fs, { depth: 0.06, bevelEnabled: false }); fg.translate(0, 0, -0.03); fg.rotateY(Math.PI / 2);
  const fin = new THREE.Mesh(fg, gold); fin.position.set(0, 0.22, -0.35); ship.add(fin); addOutline(fin, 0.03, D.INK);
  // small rear stabilisers
  const sg = new THREE.BoxGeometry(0.9, 0.05, 0.28);
  const stab = new THREE.Mesh(sg, gold); stab.position.set(0, 0.05, -0.92); ship.add(stab); addOutline(stab, 0.03, D.INK);
  // golden ring around the ship: CozyRings
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.62, 0.035, 8, 48), gold); ring.position.z = -0.25; ship.add(ring);
  ring.rotation.x = 0.12;
  // engine
  const noz = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.22, 0.18, 16), dark); noz.rotation.x = Math.PI / 2; noz.position.z = -1.12; ship.add(noz);
  const glow = spriteFrom(canvasTex(D.dotSprite()), 0.9, 1); glow.material.color = new THREE.Color('#ffb36b'); glow.material.blending = THREE.AdditiveBlending; glow.position.z = -1.35; ship.add(glow);
  ship.userData.glow = glow;
  // "INDIE" written on the side, as in the sketch
  const lc = D.makeCanvas(256, 64); const lx = lc.getContext('2d'); lx.font = `700 46px ${D.HAND}`; lx.fillStyle = D.INK; lx.textAlign = 'center'; lx.textBaseline = 'middle'; lx.fillText('INDIE', 128, 36);
  const lt = canvasTex(lc);
  for (const sx of [1, -1]) {
    const p = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.15), new THREE.MeshBasicMaterial({ map: lt, transparent: true }));
    p.position.set(sx * 0.352, 0.02, -0.25); p.rotation.y = sx * Math.PI / 2; ship.add(p);
  }
  ship.scale.setScalar(0.62);
  return ship;
}

// ---------- planets ----------
function radialRing(inner, outer, tex) {
  const g = new THREE.RingGeometry(inner, outer, 120, 1);
  const pos = g.attributes.position, uv = g.attributes.uv; const v = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) { v.fromBufferAttribute(pos, i); uv.setXY(i, (v.length() - inner) / (outer - inner), 0.5); }
  const m = new THREE.MeshBasicMaterial({ map: tex, transparent: true, side: THREE.DoubleSide, depthWrite: false, opacity: 0.95 });
  return new THREE.Mesh(g, m);
}

function buildBeanie(r) {
  const g = new THREE.Group();
  const c = D.makeCanvas(256, 256); const x = c.getContext('2d');
  for (let i = 0; i < 8; i++) { x.fillStyle = i % 2 ? '#f3ead8' : '#c8323c'; x.fillRect(0, i * 32, 256, 32); }
  x.strokeStyle = 'rgba(34,24,48,.35)'; x.lineWidth = 2; for (let i = 0; i < 40; i++) { x.beginPath(); x.moveTo(i * 7, 0); x.lineTo(i * 7 + 4, 256); x.stroke(); }
  const t = canvasTex(c);
  const cap = new THREE.Mesh(new THREE.SphereGeometry(r * 1.03, 40, 20, 0, Math.PI * 2, 0, Math.PI * 0.36), toon('#ffffff', t));
  g.add(cap); addOutline(cap, 0.05, D.CHALK);
  const cuff = new THREE.Mesh(new THREE.TorusGeometry(r * 0.94, r * 0.09, 10, 48), toon('#f3ead8'));
  cuff.rotation.x = Math.PI / 2; cuff.position.y = r * 0.42; g.add(cuff); addOutline(cuff, 0.04, D.INK);
  const pom = new THREE.Mesh(new THREE.IcosahedronGeometry(r * 0.22, 1), toon('#f3ead8'));
  pom.position.y = r * 1.08; g.add(pom); addOutline(pom, 0.05, D.INK);
  g.rotation.z = 0.25;
  return g;
}

export function createWorld(canvas, hooks) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(50, 1, 0.1, 1200);
  const loader = new THREE.TextureLoader();
  const art = {};
  function artTex(name) {
    if (!art[name]) { art[name] = loader.load(`art/${name}.webp`, t => { t.userData.ready = true; }); art[name].colorSpace = THREE.SRGBColorSpace; art[name].anisotropy = 4; }
    return art[name];
  }
  const ART_ASPECT = { 'pvp-sword': 452 / 860, 'horror-gate': 465 / 860, 'horror-planet': 761 / 860, 'traveller': 224 / 223, 'nature-arch': 860 / 550, 'open-world': 730 / 860,
    'catalog-word': 860 / 175, 'ship': 440 / 286, 'catalog-grid': 396 / 380, 'arrow-left': 128 / 115, 'arrow-right': 123 / 108 };

  // ---------- hub ----------
  const hub = new THREE.Group(); scene.add(hub);
  const sky = new THREE.Mesh(new THREE.SphereGeometry(500, 48, 24), new THREE.MeshBasicMaterial({ map: canvasTex(D.nebulaTexture()), side: THREE.BackSide, depthWrite: false }));
  hub.add(sky);
  hub.add(new THREE.HemisphereLight('#c9b8ff', '#2a1640', 1.1));
  const sun = new THREE.DirectionalLight('#fff1d6', 2.2); sun.position.set(-20, 30, 25); hub.add(sun);

  // spiral galaxy of soft dots
  const galaxy = (() => {
    const N = REDUCED ? 3000 : 7000, pos = new Float32Array(N * 3), col = new Float32Array(N * 3);
    const R = D.rand(11); const palette = ['#b9a4ff', '#ec92c4', '#8fb4ff', '#f3ead8', '#ffd36b'].map(c => new THREE.Color(c));
    for (let i = 0; i < N; i++) {
      const arm = i % 3, rr = 6 + Math.pow(R(), 0.7) * 70, a = arm * (Math.PI * 2 / 3) + rr * 0.09 + (R() - 0.5) * 0.5;
      pos.set([Math.cos(a) * rr + (R() - .5) * 4, (R() - 0.5) * (3 + rr * 0.05) - 9, Math.sin(a) * rr + (R() - .5) * 4], i * 3);
      const c = palette[Math.floor(R() * palette.length)]; col.set([c.r, c.g, c.b], i * 3);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    const m = new THREE.PointsMaterial({ size: 0.55, map: canvasTex(D.dotSprite()), vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.8 });
    const p = new THREE.Points(g, m); hub.add(p); return p;
  })();
  // hand-drawn sparkles
  (() => {
    const N = 260, pos = new Float32Array(N * 3); const R = D.rand(5);
    for (let i = 0; i < N; i++) { const v = new THREE.Vector3(R() - .5, R() - .5, R() - .5).normalize().multiplyScalar(90 + R() * 160); pos.set([v.x, v.y, v.z], i * 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    hub.add(new THREE.Points(g, new THREE.PointsMaterial({ size: 3.2, map: canvasTex(D.starSprite()), transparent: true, depthWrite: false, alphaTest: 0.1 })));
  })();

  const planets = PLANETS.map(p => {
    const g = new THREE.Group(); g.position.fromArray(p.pos); hub.add(g);
    const tex = canvasTex(D.planetTexture(p));
    const mesh = new THREE.Mesh(new THREE.SphereGeometry(p.radius, 56, 40), toon('#ffffff', tex));
    mesh.userData.planet = p; g.add(mesh); addOutline(mesh, p.radius * 0.035);
    if (p.ring) { const ring = radialRing(p.radius * 1.35, p.radius * 2.05, canvasTex(D.ringTexture(p.colors))); ring.rotation.x = -Math.PI / 2 + 0.35; ring.rotation.y = 0.2; g.add(ring); }
    if (p.beanie) { const b = buildBeanie(p.radius); g.add(b); }
    // hand-written sign under the planet
    const sc = D.signCanvas(p.name, { size: 54 });
    const sign = spriteFrom(canvasTex(sc), 0.95, sc.width / sc.height); sign.position.y = -p.radius - 1.05; g.add(sign);
    // a paper sticker over the planet: the sketch, or a doodle drawn for it
    let st;
    if (p.sticker) st = spriteFrom(artTex(p.sticker), p.radius * 1.5, ART_ASPECT[p.sticker]);
    else {
      const kind = p.doodle || { discovery: 'card', shop: 'stall', home: 'house', dev: 'gear' }[p.kind];
      const c = D.iconCanvas(kind, 256, p.colors[0]);
      const pc = D.makeCanvas(300, 300); const px = pc.getContext('2d'); px.fillStyle = D.PAPER; px.beginPath(); px.arc(150, 150, 140, 0, Math.PI * 2); px.fill(); px.drawImage(c, 22, 22);
      st = spriteFrom(canvasTex(pc), p.radius * 1.1, 1);
    }
    if (p.id !== 'home') { st.position.y = p.radius + st.scale.y / 2 + 0.35; g.add(st); }
    else { st = spriteFrom(artTex('traveller'), 1.5, 1); st.position.set(p.radius * 1.2, p.radius * 0.95, 0); g.add(st); }
    return { p, g, mesh, tex, sticker: st, bob: Math.random() * 6 };
  });
  const byId = Object.fromEntries(planets.map(x => [x.p.id, x]));

  const ship = buildShip(); hub.add(ship);
  // chalk trail
  const TRAIL = 90; const trailPos = new Float32Array(TRAIL * 3);
  const trailG = new THREE.BufferGeometry(); trailG.setAttribute('position', new THREE.BufferAttribute(trailPos, 3));
  const trail = new THREE.Line(trailG, new THREE.LineDashedMaterial({ color: D.CHALK, dashSize: 0.35, gapSize: 0.25, transparent: true, opacity: 0.7 }));
  trail.frustumCulled = false; hub.add(trail);
  const trailPts = [];

  // ---------- camera rig ----------
  const rig = { target: new THREE.Vector3(), theta: 0.6, phi: 1.15, dist: 34, tTheta: 0.6, tPhi: 1.15, tDist: 14, tTarget: new THREE.Vector3() };
  function placeCamera(dt) {
    const k = 1 - Math.exp(-dt * 3.2);
    rig.target.lerp(rig.tTarget, k);
    let d = rig.tTheta - rig.theta; d = Math.atan2(Math.sin(d), Math.cos(d)); rig.theta += d * k;
    rig.phi += (rig.tPhi - rig.phi) * k; rig.dist += (rig.tDist - rig.dist) * k;
    camera.position.set(
      rig.target.x + rig.dist * Math.sin(rig.phi) * Math.sin(rig.theta),
      rig.target.y + rig.dist * Math.cos(rig.phi),
      rig.target.z + rig.dist * Math.sin(rig.phi) * Math.cos(rig.theta));
    camera.lookAt(rig.target);
  }

  // ---------- state ----------
  const S = { mode: 'orbit', at: 'home', flight: null, orbitA: 0, dive: null, surface: null, hover: null };
  function orbitPoint(pl, a, out = new THREE.Vector3()) {
    const r = pl.p.radius + 1.9;
    return out.set(Math.cos(a) * r, Math.sin(a * 2) * 0.35 + 0.4, Math.sin(a) * r).add(pl.g.position);
  }
  ship.position.copy(orbitPoint(byId.home, 0));
  rig.tTarget.copy(byId.home.g.position); rig.target.copy(rig.tTarget);

  function flyTo(id) {
    const pl = byId[id]; if (!pl || S.mode === 'surface' || S.mode === 'dive') return;
    if (S.mode === 'orbit' && S.at === id) return;
    const from = ship.position.clone();
    const dir = from.clone().sub(pl.g.position).normalize();
    const endA = Math.atan2(dir.z, dir.x);
    const to = orbitPoint(pl, endA);
    const mid = from.clone().lerp(to, 0.5); mid.y += from.distanceTo(to) * 0.22 + 2;
    const side = new THREE.Vector3().subVectors(to, from).cross(new THREE.Vector3(0, 1, 0)).normalize().multiplyScalar(from.distanceTo(to) * 0.12);
    mid.add(side);
    const curve = new THREE.CatmullRomCurve3([from, mid, to]);
    const dur = REDUCED ? 0.6 : Math.min(3.4, 1.2 + from.distanceTo(to) * 0.07);
    S.flight = { curve, t: 0, dur, id, endA };
    S.mode = 'flight'; S.at = null;
    hooks.onDepart?.(pl.p);
  }

  function enter() {
    if (S.mode !== 'orbit') return;
    const pl = byId[S.at];
    S.mode = 'dive'; S.dive = { t: 0, from: ship.position.clone(), pl, wiped: false };
    hooks.onDiveStart?.(pl.p);
  }

  // ---------- surface ----------
  const surf = new THREE.Group(); surf.visible = false; scene.add(surf);
  const SR = 10;
  const surfCam = { sway: new THREE.Vector2(), target: new THREE.Vector2() };
  function disposeGroup(g) { g.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material) { (Array.isArray(o.material) ? o.material : [o.material]).forEach(m => { if (m.map && !m.map.userData.keep && !Object.values(art).includes(m.map)) m.map.dispose(); m.dispose(); }); } }); g.clear(); }

  function buildSurface(planetObj, places) {
    disposeGroup(surf);
    const p = planetObj.p;
    const skyM = new THREE.Mesh(new THREE.SphereGeometry(160, 40, 20), new THREE.MeshBasicMaterial({ map: canvasTex(D.skyTexture(p.sky)), side: THREE.BackSide, depthWrite: false }));
    surf.add(skyM);
    surf.add(new THREE.HemisphereLight(new THREE.Color(p.colors[2]).lerp(new THREE.Color('#ffffff'), .6), new THREE.Color(p.sky[0]), 1.2));
    const dl = new THREE.DirectionalLight('#fff4e0', 2.0); dl.position.set(-8, 20, 14); surf.add(dl);
    const ground = new THREE.Group(); surf.add(ground);
    planetObj.tex.userData.keep = true;
    const mesh = new THREE.Mesh(new THREE.SphereGeometry(SR, 96, 64), toon('#ffffff', planetObj.tex));
    ground.add(mesh); addOutline(mesh, 0.16);
    // places on a wheel around the planet
    const n = places.length; const spacing = Math.min(0.62, (Math.PI * 2) / n);
    const items = places.map((pl, i) => {
      const a = i * spacing;
      const pivot = new THREE.Group(); pivot.rotation.z = -a; ground.add(pivot);
      let tex, aspect;
      if (pl.art) { tex = artTex(pl.art); aspect = ART_ASPECT[pl.art]; }
      else { tex = canvasTex(pl.canvas); aspect = pl.canvas.width / pl.canvas.height; }
      const h = pl.height || 3;
      const m = cutout(tex, h, aspect); m.position.y = SR - 0.12; m.userData.place = i; pivot.add(m);
      const shadow = new THREE.Mesh(new THREE.CircleGeometry(h * aspect * 0.42, 24), new THREE.MeshBasicMaterial({ color: '#000', transparent: true, opacity: 0.25, depthWrite: false }));
      shadow.rotation.x = -Math.PI / 2; shadow.scale.y = 0.45; shadow.position.y = SR + 0.02; pivot.add(shadow);
      return { pivot, mesh: m, a, h };
    });
    // decorative props around
    const R = D.rand(D.hashStr(p.id + 'props'));
    const propKinds = p.props || ['tree'];
    const propTex = propKinds.map(k => canvasTex(D.propSprite(k, p.colors)));
    for (let i = 0; i < 46; i++) {
      const a = R() * Math.PI * 2, b = (R() - 0.5) * 1.1;
      if (Math.abs(b) < 0.12 && items.some(it => Math.abs(Math.atan2(Math.sin(a - it.a), Math.cos(a - it.a))) < 0.22)) continue;
      const nrm = new THREE.Vector3(Math.sin(a) * Math.cos(b), Math.cos(a) * Math.cos(b), Math.sin(b));
      const pv = new THREE.Group(); pv.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), nrm); ground.add(pv);
      const s = 0.7 + R() * 0.9; const pm = cutout(propTex[i % propTex.length], s, 1); pm.position.y = SR - 0.06; pv.add(pm);
    }
    // floating marker over the selected place
    const mc = D.makeCanvas(128, 128); const mx = mc.getContext('2d');
    mx.fillStyle = p.colors[2]; mx.strokeStyle = D.INK; mx.lineWidth = 6; mx.beginPath(); mx.moveTo(24, 30); mx.lineTo(104, 30); mx.lineTo(64, 104); mx.closePath(); mx.fill(); mx.stroke();
    const marker = spriteFrom(canvasTex(mc), 0.7, 1); surf.add(marker);
    // drifting particles
    const N = 140, pos = new Float32Array(N * 3);
    for (let i = 0; i < N; i++) pos.set([(R() - .5) * 40, SR - 4 + R() * 18, (R() - .5) * 20 - 4], i * 3);
    const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    const particles = new THREE.Points(pg, new THREE.PointsMaterial({ size: 0.35, color: p.colors[2], map: canvasTex(p.kind === 'shop' || p.kind === 'discovery' ? D.starSprite('#ffffff') : D.dotSprite()), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: .9 }));
    surf.add(particles);
    // landed ship, parked at the edge
    const parked = buildShip(); parked.scale.setScalar(0.9); parked.position.set(-5.2, SR + 2.2, 3.5); parked.rotation.set(0.1, 0.9, 0.15); surf.add(parked);
    S.surface = { planetObj, ground, items, marker, particles, sel: 0, rot: 0, parked };
    selectPlace(0, true);
  }

  function selectPlace(i, instant) {
    const s = S.surface; if (!s) return;
    const n = s.items.length; s.sel = ((i % n) + n) % n;
    if (instant) s.rot = s.items[s.sel].a;
    hooks.onPlace?.(s.sel);
  }

  function leave() {
    if (S.mode !== 'surface') return;
    const pl = S.surface.planetObj;
    hooks.wipe(pl.p.colors[0]).then(() => {
      surf.visible = false; hub.visible = true; disposeGroup(surf); S.surface = null;
      S.mode = 'orbit'; S.at = pl.p.id; S.orbitA = Math.atan2(ship.position.z - pl.g.position.z, ship.position.x - pl.g.position.x);
      ship.scale.setScalar(0.62); ship.position.copy(orbitPoint(pl, S.orbitA));
      rig.tTarget.copy(pl.g.position); rig.target.copy(pl.g.position); rig.tDist = 11 + pl.p.radius * 1.5; rig.dist = rig.tDist * 0.6;
      trailPts.length = 0;
      hooks.unwipe(); hooks.onLeft?.(pl.p);
    });
  }

  // ---------- input ----------
  const ray = new THREE.Raycaster(); const ndc = new THREE.Vector2();
  let drag = null;
  function pick(e) {
    const r = canvas.getBoundingClientRect(); ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    if (S.mode === 'surface') {
      const hit = ray.intersectObjects(S.surface.items.map(it => it.mesh), false)[0];
      return hit ? { place: hit.object.userData.place } : null;
    }
    const hits = ray.intersectObjects(planets.flatMap(x => [x.mesh, x.sticker]), false);
    if (!hits.length) return null;
    const o = hits[0].object; const pl = planets.find(x => x.mesh === o || x.sticker === o);
    return pl ? { planet: pl.p.id } : null;
  }
  canvas.addEventListener('pointerdown', e => { drag = { x: e.clientX, y: e.clientY, moved: 0, id: e.pointerId }; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener('pointermove', e => {
    if (S.mode === 'surface') { const r = canvas.getBoundingClientRect(); surfCam.target.set((e.clientX - r.left) / r.width - .5, (e.clientY - r.top) / r.height - .5); }
    if (drag && drag.id === e.pointerId) {
      const dx = e.clientX - drag.x, dy = e.clientY - drag.y; drag.moved += Math.abs(dx) + Math.abs(dy); drag.x = e.clientX; drag.y = e.clientY;
      if (S.mode !== 'surface' && drag.moved > 4) { rig.tTheta -= dx * 0.006; rig.tPhi = Math.min(2.2, Math.max(0.35, rig.tPhi - dy * 0.005)); }
      if (S.mode === 'surface' && drag.moved > 10) { drag.swipe = (drag.swipe || 0) + dx; }
      return;
    }
    const h = pick(e);
    const id = h ? (h.planet ?? ('p' + h.place)) : null;
    canvas.style.cursor = h ? 'pointer' : 'grab';
    if (id !== S.hover) { S.hover = id; hooks.onHover?.(h && h.planet ? byId[h.planet].p : null, e); }
    else if (h && h.planet) hooks.onHoverMove?.(e);
  });
  canvas.addEventListener('pointerup', e => {
    if (!drag) return; const d = drag; drag = null;
    if (S.mode === 'surface' && d.swipe && Math.abs(d.swipe) > 60) { selectPlace(S.surface.sel + (d.swipe < 0 ? 1 : -1)); return; }
    if (d.moved > 8) return;
    const h = pick(e); if (!h) return;
    if (h.planet) { if (S.mode === 'orbit' && S.at === h.planet) enter(); else flyTo(h.planet); }
    else if (h.place !== undefined) { if (S.surface.sel === h.place) hooks.onOpenPlace?.(h.place); else selectPlace(h.place); }
  });
  canvas.addEventListener('pointerleave', () => { if (S.hover) { S.hover = null; hooks.onHover?.(null); } });
  canvas.addEventListener('wheel', e => { if (S.mode === 'surface') return; e.preventDefault(); rig.tDist = Math.min(60, Math.max(6, rig.tDist * (1 + Math.sign(e.deltaY) * 0.1))); }, { passive: false });

  // ---------- loop ----------
  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
  }
  addEventListener('resize', resize); resize();

  const clock = new THREE.Clock(); const tmp = new THREE.Vector3(), tmp2 = new THREE.Vector3();
  let time = 0;
  function frame() {
    const dt = Math.min(clock.getDelta(), 0.05); time += dt; outlineUniforms.uTime.value = time;
    if (hub.visible) {
      galaxy.rotation.y += dt * 0.006;
      planets.forEach(x => { x.mesh.rotation.y += dt * 0.12; x.g.position.y = x.p.pos[1] + Math.sin(time * 0.6 + x.bob) * 0.18; });
      ship.userData.glow.scale.setScalar(0.8 + Math.sin(time * 20) * 0.08 + (S.mode === 'flight' ? 0.5 : 0));
      if (S.mode === 'orbit') {
        const pl = byId[S.at]; S.orbitA += dt * 0.35;
        orbitPoint(pl, S.orbitA, tmp); ship.position.lerp(tmp, 1 - Math.exp(-dt * 4));
        orbitPoint(pl, S.orbitA + 0.25, tmp2); ship.lookAt(tmp2);
        rig.tTarget.copy(pl.g.position).lerp(ship.position, 0.25);
      } else if (S.mode === 'flight') {
        const f = S.flight; f.t = Math.min(1, f.t + dt / f.dur);
        const e = f.t < 0.5 ? 2 * f.t * f.t : 1 - Math.pow(-2 * f.t + 2, 2) / 2;
        f.curve.getPointAt(e, ship.position);
        f.curve.getPointAt(Math.min(1, e + 0.02), tmp); if (tmp.distanceToSquared(ship.position) > 1e-6) ship.lookAt(tmp);
        ship.rotateZ(Math.sin(e * Math.PI) * 0.5);
        rig.tTarget.copy(ship.position);
        const fwd = tmp.sub(ship.position).normalize();
        if (!REDUCED) { rig.tTheta = Math.atan2(-fwd.x, -fwd.z); rig.tPhi = 1.18; }
        rig.tDist = 9;
        if (f.t >= 1) { S.mode = 'orbit'; S.at = f.id; S.orbitA = f.endA; rig.tDist = 10 + byId[f.id].p.radius * 1.6; hooks.onArrive?.(byId[f.id].p); }
      } else if (S.mode === 'dive') {
        const dv = S.dive; dv.t = Math.min(1, dv.t + dt / (REDUCED ? 0.5 : 1.4));
        const e = dv.t * dv.t;
        ship.position.lerpVectors(dv.from, dv.pl.g.position, e); ship.lookAt(dv.pl.g.position);
        ship.scale.setScalar(0.62 * (1 - e * 0.8));
        rig.tTarget.copy(dv.pl.g.position); rig.tDist = dv.pl.p.radius * 2.6;
        if (dv.t > 0.72 && !dv.wiped) {
          dv.wiped = true;
          hooks.wipe(dv.pl.p.colors[0]).then(() => {
            hub.visible = false; surf.visible = true; S.mode = 'surface';
            buildSurface(dv.pl, hooks.placesFor(dv.pl.p));
            hooks.unwipe(); hooks.onLanded?.(dv.pl.p);
          });
        }
      }
      // trail
      if (S.mode === 'flight' || S.mode === 'orbit') {
        trailPts.unshift(ship.position.clone().add(tmp2.set(0, 0, -0.75).applyQuaternion(ship.quaternion)));
        if (trailPts.length > TRAIL) trailPts.pop();
        for (let i = 0; i < TRAIL; i++) { const v = trailPts[Math.min(i, trailPts.length - 1)] || ship.position; trailPos.set([v.x, v.y, v.z], i * 3); }
        trailG.attributes.position.needsUpdate = true; trail.computeLineDistances();
        trail.material.opacity = S.mode === 'flight' ? 0.75 : 0.35;
      }
      placeCamera(dt);
    }
    if (surf.visible && S.surface) {
      const s = S.surface; const target = s.items[s.sel].a;
      let d = target - s.rot; s.rot += d * (1 - Math.exp(-dt * (REDUCED ? 30 : 5)));
      s.ground.rotation.z = s.rot;
      s.items.forEach((it, i) => { const k = i === s.sel ? 1.1 : 1; it.mesh.scale.lerp(tmp.set(k, k, k), 1 - Math.exp(-dt * 8)); });
      const it = s.items[s.sel];
      s.marker.position.set(0, SR + it.h * 1.1 + 0.6 + Math.sin(time * 3) * 0.15, 0);
      const pa = s.particles.geometry.attributes.position;
      for (let i = 0; i < pa.count; i++) { let y = pa.getY(i) + dt * (0.3 + (i % 5) * 0.08); if (y > SR + 14) y = SR - 3; pa.setY(i, y); pa.setX(i, pa.getX(i) + Math.sin(time + i) * dt * 0.1); }
      pa.needsUpdate = true;
      s.parked.position.y = SR + 2.2 + Math.sin(time * 1.4) * 0.12;
      surfCam.sway.lerp(surfCam.target, 1 - Math.exp(-dt * 2));
      const asp = camera.aspect; const z = asp < 0.8 ? 15.5 / Math.max(asp, 0.45) * 0.62 : 13;
      camera.position.set(surfCam.sway.x * 1.4, SR + 3.6 - surfCam.sway.y * 0.6 + (asp < 0.8 ? 1.5 : 0), z);
      camera.lookAt(0, SR + 1.7, 0);
    }
    renderer.render(scene, camera);
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);

  return {
    flyTo, enter, leave,
    selectPlace: i => selectPlace(i),
    cyclePlace: d => S.surface && selectPlace(S.surface.sel + d),
    cyclePlanet(d) {
      const ids = PLANETS.map(p => p.id); const cur = S.at || S.flight?.id || 'home';
      flyTo(ids[(ids.indexOf(cur) + d + ids.length) % ids.length]);
    },
    state: () => ({ mode: S.mode, at: S.at, flying: S.flight?.id, sel: S.surface?.sel, planet: S.surface?.planetObj.p.id }),
    zoom: f => { rig.tDist = Math.min(60, Math.max(6, rig.tDist * f)); },
    planetScreen(id) { const pl = byId[id]; if (!pl) return null; const v = pl.g.position.clone().project(camera); return { x: (v.x + 1) / 2, y: (1 - v.y) / 2, front: v.z < 1 }; },
  };
}
