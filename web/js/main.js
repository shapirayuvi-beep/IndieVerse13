// Glue: loading, the world, the HUD and the keyboard.
import { PLANETS } from './data.js';
import * as UI from './ui.js';

const $ = id => document.getElementById(id);
const bar = $('load-bar'), msg = $('load-msg');
const step = (pct, text) => { bar.style.width = pct + '%'; if (text) msg.textContent = text; };

function boot(data) {
  UI.loadState(data);
  start().catch(err => { console.error(err); msg.textContent = 'This galaxy needs WebGL, which this browser could not start. Try a recent Chrome, Edge, Firefox or Safari.'; });
}
const hot = window.claude?.hot;
hot?.ready ? hot.ready(boot) : boot(hot?.data ?? {});

async function start() {
  step(10, 'Sharpening pencils…');
  await Promise.race([Promise.all([document.fonts.load('700 40px Kalam'), document.fonts.load('400 20px Kalam'), document.fonts.load('400 16px "Atkinson Hyperlegible"')]), new Promise(r => setTimeout(r, 2500))]);
  step(25, 'Cutting out your sketches…');
  const names = ['arrow-left', 'arrow-right', 'catalog-word', 'catalog-grid'];
  const imgs = {};
  await Promise.all(names.map(n => new Promise(res => { const im = new Image(); im.onload = () => { imgs[n] = im; res(); }; im.onerror = res; im.src = `art/${n}.webp`; })));
  UI.setImages(imgs);
  step(45, 'Drawing game covers…');
  await new Promise(r => setTimeout(r, 20));
  UI.prepareArt();
  step(65, 'Drawing planets and the ship…');
  await new Promise(r => setTimeout(r, 20));
  const { createWorld } = await import('./world.js');
  const world = createWorld($('world'), hooks);
  window.__world = world;
  step(100, 'Ready for take-off');
  UI.hud(); buildChips(world); wire(world); arrive(PLANETS[0]);
  setTimeout(() => { $('loading').classList.add('done'); UI.toast('Drag to look around. Click a planet to fly there.'); }, 350);
}

let current = PLANETS[0];
let places = [];
const hooks = {
  placesFor: p => (places = UI.placesFor(p)),
  wipe(color) { const w = $('wipe'); w.style.backgroundColor = color; w.classList.add('on'); return new Promise(r => setTimeout(r, matchMedia('(prefers-reduced-motion: reduce)').matches ? 30 : 580)); },
  unwipe() { setTimeout(() => $('wipe').classList.remove('on'), 120); },
  onDepart(p) { $('planet-card').hidden = true; setCurrentChip(p.id); $('where').textContent = 'Flying to ' + p.name; },
  onArrive: p => arrive(p),
  onDiveStart() { $('planet-card').hidden = true; $('hub-ui').hidden = true; tooltip(null); },
  onLanded(p) {
    UI.visit(p.id);
    $('where').textContent = p.name; $('surf-ui').hidden = false; $('back-btn').hidden = false;
    $('sp-planet').textContent = p.name; $('sp-tag').textContent = p.tagline;
  },
  onLeft(p) { $('surf-ui').hidden = true; $('back-btn').hidden = true; UI.closePanel(); $('hub-ui').hidden = false; arrive(p); },
  onPlace(i) { const pl = places[i]; if (!pl) return; $('place-name').textContent = pl.label; $('place-hint').textContent = pl.hint || ''; },
  onOpenPlace(i) { places[i]?.open(); },
  onHover(p, e) { tooltip(p, e); },
  onHoverMove(e) { moveTip(e); },
};

function arrive(p) {
  current = p; setCurrentChip(p.id);
  $('where').textContent = p.id === 'home' ? 'Galaxy · Home' : 'Galaxy · ' + p.name;
  $('pc-name').textContent = p.name; $('pc-tag').textContent = p.tagline;
  $('land-btn').firstChild.textContent = `Land on ${p.name} `;
  $('planet-card').hidden = false;
}

function buildChips(world) {
  $('chips').innerHTML = PLANETS.map(p => `<button class="chip" data-p="${p.id}"><i style="background:${p.colors[0]}"></i>${p.name}</button>`).join('');
  $('chips').querySelectorAll('[data-p]').forEach(b => b.addEventListener('click', () => {
    const s = world.state(); if (s.mode === 'orbit' && s.at === b.dataset.p) world.enter(); else world.flyTo(b.dataset.p);
  }));
}
function setCurrentChip(id) { document.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-current', c.dataset.p === id)); document.querySelector(`.chip[data-p="${id}"]`)?.scrollIntoView({ inline: 'center', block: 'nearest', behavior: 'smooth' }); }

function tooltip(p, e) {
  const t = $('tooltip'); if (!p) { t.hidden = true; return; }
  t.innerHTML = ''; const b = document.createElement('b'); b.textContent = p.name; t.append(b, document.createTextNode(p.tagline)); t.hidden = false; if (e) moveTip(e);
}
function moveTip(e) { const t = $('tooltip'); t.style.left = Math.min(innerWidth - 280, e.clientX + 16) + 'px'; t.style.top = (e.clientY + 18) + 'px'; }

function wire(world) {
  $('land-btn').addEventListener('click', () => world.enter());
  $('back-btn').addEventListener('click', () => { UI.closePanel(); world.leave(); });
  $('prev-place').addEventListener('click', () => world.cyclePlace(-1));
  $('next-place').addEventListener('click', () => world.cyclePlace(1));
  $('open-place').addEventListener('click', () => { const s = world.state(); if (s.sel !== undefined) places[s.sel]?.open(); });
  $('home-btn').addEventListener('click', () => { const s = world.state(); if (s.mode === 'surface') { UI.closePanel(); world.leave(); setTimeout(() => world.flyTo('home'), 900); } else world.flyTo('home'); });
  $('pts-btn').addEventListener('click', UI.profile);
  $('lib-btn').addEventListener('click', UI.library);
  $('wish-btn').addEventListener('click', UI.wishlist);
  $('help-btn').addEventListener('click', UI.help);

  addEventListener('keydown', e => {
    if (e.target.matches('input, textarea')) { if (e.key === 'Escape') e.target.blur(); return; }
    const s = world.state();
    if (UI.matchOpen()) {
      if (e.key === 'ArrowLeft') UI.swipe(-1); else if (e.key === 'ArrowRight') UI.swipe(1); else if (e.key === 'Escape') UI.closeMatch(); else return;
      e.preventDefault(); return;
    }
    if (e.key === 'Escape') { if (UI.closePanel()) return; if (s.mode === 'surface') world.leave(); return; }
    if (UI.panelOpen() && e.target.closest?.('#panel')) return;
    if (s.mode === 'surface') {
      if (e.key === 'ArrowLeft') world.cyclePlace(-1); else if (e.key === 'ArrowRight') world.cyclePlace(1);
      else if ((e.key === 'Enter' || e.key === ' ') && !e.target.closest?.('button')) places[s.sel]?.open();
      else if (e.key === 'Backspace') world.leave(); else return;
      e.preventDefault();
    } else {
      if (e.key === 'ArrowLeft') world.cyclePlanet(-1); else if (e.key === 'ArrowRight') world.cyclePlanet(1);
      else if (e.key === 'Enter' && !e.target.closest?.('button')) world.enter();
      else if (e.key === '+' || e.key === '=') world.zoom(0.88); else if (e.key === '-') world.zoom(1.12); else return;
      e.preventDefault();
    }
  });
}
