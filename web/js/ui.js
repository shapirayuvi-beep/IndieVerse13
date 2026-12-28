// Store state, panels, Game Match and the places on every planet.
import rough from '../vendor/rough.esm.js';
import { GAMES, GENRES, SHELVES, SHOP_STALLS, SHOP_ITEMS, TIERS, DEV_TOOLS, QUESTS, PLANETS } from './data.js';
import * as D from './doodle.js';

const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const gameById = Object.fromEntries(GAMES.map(g => [g.id, g]));
const money = p => p === 0 ? 'Free' : '$' + p.toFixed(2);
const fmt = n => n.toLocaleString('en-US');

// ---------- state (kept in this browser only) ----------
const KEY = 'cozyrings-galaxy-v1';
const fresh = () => ({ points: 2340, owned: [], wish: [], items: [], taste: {}, swipes: 0, seen: [], passed: [], visited: ['home'], claimed: [], lastLiked: null });
export let state = fresh();
export function loadState(data) {
  let saved = data && data.points !== undefined ? data : null;
  if (!saved) { try { saved = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch { saved = null; } }
  if (saved) state = Object.assign(fresh(), saved);
}
function save() {
  try { localStorage.setItem(KEY, JSON.stringify(state)); } catch { /* storage may be off */ }
  hud();
}
window.claude?.hot?.snapshot?.(() => state);

// ---------- art ----------
const covers = {}, stickers = {};
export function prepareArt() {
  GAMES.forEach(g => { const r = D.gameSticker(g, GENRES[g.genre].colors); covers[g.id] = r.cover.toDataURL('image/jpeg', 0.86); stickers[g.id] = r.sticker; });
}
const iconUrls = {};
function iconUrl(kind, col) { const k = kind + (col || ''); return iconUrls[k] || (iconUrls[k] = D.iconCanvas(kind, 168, col).toDataURL()); }
const images = {};
export function setImages(imgs) { Object.assign(images, imgs); }

// ---------- hud ----------
function tierOf(p) { let t = TIERS[0]; TIERS.forEach(x => { if (p >= x.at) t = x; }); return t; }
const TIER_COLORS = { Bronze: '#cd7f32', Silver: '#c9ced6', Gold: '#f2c14e', Platinum: '#b8f0ff' };
export function hud() {
  $('pts').textContent = fmt(state.points);
  $('lib-count').textContent = state.owned.length; $('wish-count').textContent = state.wish.length;
  $('tier-dot').style.background = TIER_COLORS[tierOf(state.points).name];
}
let toastT;
export function toast(msg) { const t = $('toast'); t.textContent = msg; t.classList.add('show'); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('show'), 2600); }

function addPoints(n, why) { state.points += n; save(); toast(`+${n} points · ${why}`); }
function questProgress(id) {
  return { swipe5: state.swipes, visit4: state.visited.length, firstgame: state.owned.length, firstitem: state.items.length }[id] || 0;
}
export function visit(id) { if (!state.visited.includes(id)) { state.visited.push(id); save(); } }

// ---------- panel ----------
let onPanelClose = null;
export function openPanel(html, mount) {
  const p = $('panel'); $('panel-body').innerHTML = html; p.hidden = false; p.scrollTop = 0;
  mount?.($('panel-body'));
  setTimeout(() => $('panel-close').focus({ preventScroll: true }), 30);
}
export function closePanel() { if ($('panel').hidden) return false; $('panel').hidden = true; onPanelClose?.(); return true; }
export const panelOpen = () => !$('panel').hidden;
$('panel-close').addEventListener('click', closePanel);

function tiles(list) {
  return `<div class="grid">${list.map(g => `<button class="tile" data-game="${g.id}"><img src="${covers[g.id]}" alt=""><b>${esc(g.title)}</b><small>${esc(GENRES[g.genre].short)} · ${money(g.price)}</small></button>`).join('')}</div>`;
}
function wireTiles(root) { root.querySelectorAll('[data-game]').forEach(b => b.addEventListener('click', () => gamePage(b.dataset.game))); }

export function genreShelf(genre) {
  const g = GENRES[genre]; const list = GAMES.filter(x => x.genre === genre);
  openPanel(`<h2 id="panel-title">${esc(g.name)}</h2><p class="sub">${esc(g.tagline)} Every game here was checked by a real person.</p>${tiles(list)}
    <p class="note">Sample games for the prototype.</p>`, wireTiles);
}

export function gamePage(id) {
  const g = gameById[id]; const owned = state.owned.includes(id), wished = state.wish.includes(id);
  const items = SHOP_ITEMS.filter(i => i.from === id);
  const stars = '★★★★★'.slice(0, Math.round(g.rating)) + '☆☆☆☆☆'.slice(0, 5 - Math.round(g.rating));
  openPanel(`<img class="gp-cover" src="${covers[id]}" alt="Cover of ${esc(g.title)}">
    <h2 id="panel-title">${esc(g.title)}</h2><p class="sub">by ${esc(g.dev)} · <span class="tag">${esc(GENRES[g.genre].short)}</span></p>
    <p>${esc(g.blurb)}</p>
    <p><span aria-label="Rated ${g.rating} of 5">${stars}</span> ${g.rating} from players · <span class="checked">✓ Checked by a real person</span></p>
    <div class="row"><span class="price">${money(g.price)}</span>
      ${owned ? `<button class="btn primary" id="gp-play">Play</button>` : `<button class="btn primary" id="gp-get">${g.price ? 'Buy' : 'Get it free'}</button>`}
      <button class="btn" id="gp-wish" aria-pressed="${wished}">${wished ? '♥ On your wishlist' : '♡ Wishlist'}</button></div>
    <p class="note">Buying earns supporter points. ${g.price ? '85% of the price is planned for the developer.' : ''}</p>
    ${items.length ? `<h3>From this game in the Points Shop</h3><div class="items">${items.map(itemCard).join('')}</div>` : ''}
    <p class="note">Prototype: buying adds the game to your library here, no payment is taken.</p>`, root => {
    root.querySelector('#gp-get')?.addEventListener('click', () => {
      state.owned.push(id); state.wish = state.wish.filter(x => x !== id); save();
      addPoints(g.price ? 150 : 50, `${g.title} added to your library`); gamePage(id);
    });
    root.querySelector('#gp-play')?.addEventListener('click', () => toast(`Launching ${g.title}… (the app would start it here)`));
    root.querySelector('#gp-wish').addEventListener('click', () => { toggleWish(id); gamePage(id); });
    wireItems(root);
  });
}
function toggleWish(id) {
  if (state.wish.includes(id)) state.wish = state.wish.filter(x => x !== id); else state.wish.push(id);
  save();
}

function itemCard(it) {
  const owned = state.items.includes(it.id); const from = gameById[it.from];
  const can = state.points >= it.pts;
  return `<div class="item"><img src="${iconUrl(it.icon, it.tint)}" alt=""><b>${esc(it.name)}</b><small>from ${esc(from.title)}${it.season ? ' · ' + esc(it.season) : ''}</small>
    <button class="btn ${owned ? '' : 'primary'}" data-item="${it.id}" ${owned || !can ? 'disabled' : ''}>${owned ? 'In your room' : fmt(it.pts) + ' pts'}</button></div>`;
}
function wireItems(root, refresh) {
  root.querySelectorAll('[data-item]').forEach(b => b.addEventListener('click', () => {
    const it = SHOP_ITEMS.find(x => x.id === b.dataset.item); if (state.points < it.pts || state.items.includes(it.id)) return;
    state.points -= it.pts; state.items.push(it.id); save(); toast(`${it.name} is now in your room`);
    (refresh || (() => b.outerHTML = itemCard(it)))();
  }));
}
export function stall(id) {
  const s = SHOP_STALLS[id]; const list = SHOP_ITEMS.filter(i => i.stall === id);
  const draw = () => openPanel(`<h2 id="panel-title">${esc(s.name)}</h2><p class="sub">${esc(s.note)}</p>
    <p><b>You have ${fmt(state.points)} points.</b> Points are earned by buying and playing games, never bought.</p>
    <div class="items">${list.map(itemCard).join('')}</div>`, root => wireItems(root, draw));
  draw();
}

export function catalog() {
  let genre = 'all', q = '';
  const draw = () => {
    const match = g => (genre === 'all' || g.genre === genre) && (!q || (g.title + g.dev + g.blurb).toLowerCase().includes(q));
    const body = q || genre !== 'all'
      ? tiles(GAMES.filter(match)) || ''
      : Object.entries(SHELVES).map(([k, s]) => `<h3>${esc(s.name)}</h3><p class="sub">${esc(s.note)}</p>${tiles(GAMES.filter(g => g.shelf.includes(k)))}`).join('');
    $('cat-body').innerHTML = body || '<p>No games match that yet.</p>'; wireTiles($('cat-body'));
    document.querySelectorAll('[data-genre]').forEach(b => b.classList.toggle('on', b.dataset.genre === genre));
  };
  openPanel(`<h2 id="panel-title">Catalog</h2><p class="sub">Every game in the galaxy, on shelves.</p>
    <label for="cat-q" class="sub">Search</label><input id="cat-q" class="search" type="search" placeholder="Title, studio or idea" autocomplete="off">
    <div class="chiprow"><button class="tag on" data-genre="all">All</button>${Object.entries(GENRES).map(([k, g]) => `<button class="tag" data-genre="${k}">${esc(g.short)}</button>`).join('')}</div>
    <div id="cat-body"></div><p class="note">Sample games for the prototype.</p>`, root => {
    root.querySelector('#cat-q').addEventListener('input', e => { q = e.target.value.trim().toLowerCase(); draw(); });
    root.querySelectorAll('[data-genre]').forEach(b => b.addEventListener('click', () => { genre = b.dataset.genre; draw(); }));
    draw();
  });
}

function gems() {
  openPanel(`<h2 id="panel-title">Hidden Gems</h2><p class="sub">${esc(SHELVES.gems.note)}</p>${tiles(GAMES.filter(g => g.shelf.includes('gems')))}`, wireTiles);
}
function mystery() {
  const pool = GAMES.filter(g => !state.owned.includes(g.id)); const g = pool[Math.floor(Math.random() * pool.length)] || GAMES[0];
  openPanel(`<h2 id="panel-title">Mystery Comet</h2><p class="sub">The comet brought you something you haven't played.</p>
    <img src="${iconUrl('comet')}" alt="" style="width:120px;display:block;margin:8px auto">
    ${tiles([g])}<div class="row"><button class="btn" id="again">Catch another comet</button></div>`, root => { wireTiles(root); root.querySelector('#again').addEventListener('click', mystery); });
}
function tasteBars() {
  const max = Math.max(3, ...Object.values(state.taste).map(Math.abs));
  return `<div class="bars">${Object.entries(GENRES).map(([k, g]) => { const v = state.taste[k] || 0; return `<div>${esc(g.short)}<span><i style="width:${Math.max(0, v) / max * 100}%"></i></span>${v > 0 ? '+' + v : v}</div>`; }).join('')}</div>`;
}
function recommendations() {
  const ranked = Object.entries(state.taste).filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]).map(([k]) => k);
  return GAMES.filter(g => ranked.includes(g.genre) && !state.owned.includes(g.id) && !state.passed.includes(g.id))
    .sort((a, b) => ranked.indexOf(a.genre) - ranked.indexOf(b.genre) || b.rating - a.rating).slice(0, 6);
}
function telescope() {
  const recs = recommendations(); const liked = state.lastLiked && gameById[state.lastLiked];
  openPanel(`<h2 id="panel-title">Taste Telescope</h2><p class="sub">Every swipe in Game Match teaches CozyRings your taste.</p>
    <h3>Your taste meter</h3>${tasteBars()}
    <h3>${liked ? `Because you liked ${esc(liked.title)}` : 'Picks for you'}</h3>
    ${recs.length ? tiles(recs) : '<p>Swipe a few games in Game Match and your picks show up here.</p><div class="row"><button class="btn primary" id="to-match">Open Game Match</button></div>'}`, root => {
    wireTiles(root); root.querySelector('#to-match')?.addEventListener('click', () => { closePanel(); openMatch(); });
  });
}

// ---------- home ----------
export function library() {
  const list = state.owned.map(id => gameById[id]);
  openPanel(`<h2 id="panel-title">Library</h2><p class="sub">Your games, one click to play.</p>
    ${list.length ? `<ul class="list">${list.map(g => `<li><img src="${covers[g.id]}" alt=""><div><b>${esc(g.title)}</b><br><small>${esc(g.dev)}</small></div><button class="btn primary" data-play="${g.id}">Play</button></li>`).join('')}</ul>`
      : '<p>No games yet. Fly to a genre planet or Discovery and pick one up.</p>'}`, root => {
    root.querySelectorAll('[data-play]').forEach(b => b.addEventListener('click', () => toast(`Launching ${gameById[b.dataset.play].title}… (the app would start it here)`)));
  });
}
export function wishlist() {
  const list = state.wish.map(id => gameById[id]);
  openPanel(`<h2 id="panel-title">Wishlist</h2><p class="sub">Games you liked. You'd get a note when one drops in price.</p>
    ${list.length ? tiles(list) : '<p>Empty for now. Swipe right in Game Match or tap ♡ on a game.</p>'}`, wireTiles);
}
export function profile() {
  const t = tierOf(state.points); const next = TIERS[TIERS.indexOf(t) + 1];
  const pct = next ? Math.min(100, (state.points - t.at) / (next.at - t.at) * 100) : 100;
  openPanel(`<h2 id="panel-title">You</h2><p class="sub">Rank, points and weekly quests.</p>
    <div class="row"><img src="${iconUrl('medal')}" alt="" style="width:90px"><div><div class="price">${esc(t.name)}</div><div>${fmt(state.points)} points${next ? ` · ${fmt(next.at - state.points)} to ${next.name}` : ''}</div></div></div>
    <div class="bars"><div>Rank<span><i style="width:${pct}%;background:var(--gold)"></i></span>${Math.round(pct)}%</div></div>
    <h3>Quests</h3>${QUESTS.map(q => { const p = questProgress(q.id), done = p >= q.goal, claimed = state.claimed.includes(q.id);
      return `<div class="quest"><div><b>${esc(q.text)}</b><br><small>${Math.min(p, q.goal)} / ${q.goal} · +${q.pts} pts</small></div><button class="btn ${done && !claimed ? 'primary' : ''}" data-claim="${q.id}" ${!done || claimed ? 'disabled' : ''}>${claimed ? 'Claimed' : 'Claim'}</button></div>`; }).join('')}
    <p class="note">Points can't be bought, only earned. Bronze, Silver, Gold, Platinum.</p>`, root => {
    root.querySelectorAll('[data-claim]').forEach(b => b.addEventListener('click', () => { const q = QUESTS.find(x => x.id === b.dataset.claim); state.claimed.push(q.id); addPoints(q.pts, q.text); profile(); }));
  });
}
export function room() {
  openPanel(`<h2 id="panel-title">My Room</h2><p class="sub">Your games on the shelf, Points Shop items around the room, and day or night from your clock.</p>
    <canvas id="room-c" class="room" width="900" height="600" role="img" aria-label="Your room"></canvas>
    <p>${state.items.length ? `In your room: ${state.items.map(i => esc(SHOP_ITEMS.find(x => x.id === i).name)).join(', ')}.` : 'Your room is waiting for its first item from the Points Shop.'}</p>`, root => drawRoom(root.querySelector('#room-c')));
}
function drawRoom(c) {
  const x = c.getContext('2d'); const rc = rough.canvas(c); const h = new Date().getHours(); const night = h < 7 || h >= 19;
  const o = e => Object.assign({ stroke: D.INK, strokeWidth: 3, roughness: 1.4 }, e);
  x.fillStyle = night ? '#2a1f45' : '#f1d9bd'; x.fillRect(0, 0, 900, 600);
  x.fillStyle = night ? '#3a2a24' : '#b77b4e'; x.fillRect(0, 440, 900, 160);
  for (let i = 0; i < 9; i++) rc.line(i * 110, 440, i * 110 - 60, 600, o({ strokeWidth: 1.5, stroke: 'rgba(34,24,48,.4)' }));
  // window
  rc.rectangle(560, 70, 240, 200, o({ fill: night ? '#140a26' : '#9fd0ff', fillStyle: 'solid' }));
  if (night) { for (let i = 0; i < 14; i++) { x.fillStyle = '#f3ead8'; x.fillRect(575 + (i * 53) % 210, 85 + (i * 37) % 170, 3, 3); } rc.circle(740, 120, 50, o({ fill: '#f3ead8', fillStyle: 'solid' })); }
  else { rc.circle(740, 120, 60, o({ fill: '#f2d34b', fillStyle: 'solid' })); rc.ellipse(620, 200, 90, 30, o({ fill: '#fff', fillStyle: 'solid' })); }
  rc.line(680, 70, 680, 270, o()); rc.line(560, 170, 800, 170, o());
  // shelf with owned games
  rc.rectangle(80, 110, 360, 16, o({ fill: '#9a5a1a', fillStyle: 'solid' })); rc.rectangle(80, 250, 360, 16, o({ fill: '#9a5a1a', fillStyle: 'solid' }));
  const owned = state.owned.map(id => gameById[id]);
  owned.slice(0, 16).forEach((g, i) => { const row = i < 8 ? 0 : 1, col = i % 8; const col1 = GENRES[g.genre].colors[0];
    rc.rectangle(92 + col * 43, (row ? 250 : 110) - 92, 34, 90, o({ fill: col1, fillStyle: 'solid', strokeWidth: 2 })); });
  if (!owned.length) { x.font = `700 26px ${D.HAND}`; x.fillStyle = night ? '#cbbfe6' : '#6a5d7a'; x.fillText('Your games go here', 120, 80); }
  // desk + computer
  rc.rectangle(90, 330, 300, 22, o({ fill: '#7a4a2a', fillStyle: 'solid' })); rc.line(110, 352, 110, 450, o({ strokeWidth: 5 })); rc.line(370, 352, 370, 450, o({ strokeWidth: 5 }));
  rc.rectangle(170, 250, 140, 80, o({ fill: '#3b2f4a', fillStyle: 'solid' })); rc.rectangle(180, 260, 120, 60, o({ fill: '#8f76e8', fillStyle: 'hachure', hachureGap: 5 }));
  // sleeping cat
  rc.ellipse(520, 480, 120, 56, o({ fill: '#e8a25a', fillStyle: 'hachure', hachureGap: 6 })); rc.polygon([[470, 470], [478, 446], [490, 464]], o({ fill: '#e8a25a', fillStyle: 'solid' })); rc.polygon([[492, 462], [502, 440], [510, 460]], o({ fill: '#e8a25a', fillStyle: 'solid' }));
  x.font = `700 28px ${D.HAND}`; x.fillStyle = night ? '#f3ead8' : D.INK; x.fillText('z z', 470, 420);
  // items in slots
  const slots = [[620, 300, 110], [760, 330, 100], [420, 380, 110], [40, 470, 110], [250, 470, 100], [650, 470, 110], [780, 470, 100], [300, 150, 80], [460, 160, 80], [40, 330, 90], [780, 220, 80], [470, 280, 80]];
  state.items.forEach((id, i) => { const it = SHOP_ITEMS.find(s => s.id === id); const s = slots[i % slots.length]; if (it) D.drawIcon(x, it.icon, s[0], s[1], s[2], it.tint); });
}

// ---------- developers' moon ----------
export function devTool(id) {
  const t = DEV_TOOLS.find(x => x.id === id);
  openPanel(`<img src="${iconUrl(t.icon)}" alt="" style="width:110px;display:block;margin:0 auto 6px"><h2 id="panel-title">${esc(t.name)}</h2><p class="sub">${esc(t.group)}</p>
    <p>${esc(t.text)}</p>
    <a class="btn primary ext" href="${esc(t.url)}" target="_blank" rel="noopener">Open ${esc(t.name)}</a>
    <p class="note">Opens the current page on ${t.url.includes('discord') ? 'Discord' : 'cozyrings.com'}. Every tool there is free.</p>`);
}

// ---------- Game Match: swing the sword to swipe ----------
let mcur = null, mbusy = false;
function nextMatchGame() {
  const pool = GAMES.filter(g => !state.seen.slice(-12).includes(g.id) && !state.owned.includes(g.id));
  const list = pool.length ? pool : GAMES;
  const w = list.map(g => 1 + Math.max(0, state.taste[g.genre] || 0) * 0.7);
  let r = Math.random() * w.reduce((a, b) => a + b, 0);
  for (let i = 0; i < list.length; i++) { r -= w[i]; if (r <= 0) return list[i]; }
  return list[0];
}
function renderMeter() {
  const vals = Object.keys(GENRES).map(k => state.taste[k] || 0); const max = Math.max(3, ...vals);
  $('match-meter').innerHTML = Object.entries(GENRES).map(([k, g]) => `<i data-l="${esc(g.short)}" style="height:${10 + Math.max(0, state.taste[k] || 0) / max * 90}%"></i>`).join('');
}
function showCard() {
  mcur = nextMatchGame(); const g = mcur; const c = $('mcard');
  c.className = 'mcard in';
  c.innerHTML = `<img src="${covers[g.id]}" alt="Cover of ${esc(g.title)}"><h3>${esc(g.title)}</h3><span class="tag">${esc(GENRES[g.genre].short)}</span> <span class="tag">${money(g.price)}</span><p>${esc(g.blurb)}</p>`;
}
export function openMatch() {
  closePanel(); $('match').hidden = false; renderMeter(); showCard(); sizeSlash(); setTimeout(() => $('m-right').focus(), 50);
}
export function closeMatch() { if ($('match').hidden) return false; $('match').hidden = true; return true; }
export const matchOpen = () => !$('match').hidden;
export function swipe(dir) {
  if (mbusy || !mcur) return; mbusy = true;
  const g = mcur; const like = dir > 0;
  state.seen.push(g.id); state.swipes++;
  state.taste[g.genre] = Math.max(-3, (state.taste[g.genre] || 0) + (like ? 1 : -0.5));
  if (like) { if (!state.wish.includes(g.id)) state.wish.push(g.id); state.lastLiked = g.id; } else state.passed.push(g.id);
  save(); renderMeter();
  const sw = $('sword'); sw.style.transform = `translateX(-50%) rotate(${like ? 38 : -38}deg)`;
  const st = $('stamp'); st.hidden = false; st.className = 'stamp ' + (like ? 'like' : 'pass'); st.textContent = like ? '♥ Wishlisted' : 'Not for me';
  $('mcard').className = 'mcard ' + (like ? 'out-right' : 'out-left');
  if (state.swipes === 5) toast('Quest done: swipe 5 games. Claim it on Home.');
  setTimeout(() => { st.hidden = true; sw.style.transform = 'translateX(-50%)'; showCard(); mbusy = false; }, 520);
}
// sword follows the pointer; a fast sideways swing across the card counts as a swipe
const slashPts = [];
function sizeSlash() { const c = $('slash'); c.width = c.clientWidth * devicePixelRatio; c.height = c.clientHeight * devicePixelRatio; }
addEventListener('resize', () => { if (matchOpen()) sizeSlash(); });
(() => {
  const arena = $('arena'); const sw = $('sword'); let down = null;
  arena.addEventListener('pointermove', e => {
    const r = arena.getBoundingClientRect(); const x = e.clientX - r.left;
    if (!mbusy) { const tilt = ((x / r.width) - 0.5) * 50; sw.style.transform = `translateX(calc(-50% + ${(x - r.width / 2) * 0.5}px)) rotate(${tilt}deg)`; }
    if (down) {
      slashPts.push({ x, y: e.clientY - r.top, t: performance.now() });
      const old = slashPts.find(p => performance.now() - p.t < 380) || slashPts[0];
      const dx = x - old.x;
      const cr = $('mcard').getBoundingClientRect(); const mid = cr.left + cr.width / 2 - r.left;
      if (Math.abs(dx) > Math.min(170, r.width * 0.28) && ((old.x - mid) * (x - mid) < 0)) { swipe(Math.sign(dx)); down = null; }
    }
  });
  arena.addEventListener('pointerdown', e => { down = true; slashPts.length = 0; arena.setPointerCapture(e.pointerId); });
  addEventListener('pointerup', () => { down = null; });
  const c = $('slash'), x = c.getContext('2d');
  (function loop() {
    if (matchOpen()) {
      x.setTransform(devicePixelRatio, 0, 0, devicePixelRatio, 0, 0); x.clearRect(0, 0, c.width, c.height);
      const now = performance.now(); while (slashPts.length && now - slashPts[0].t > 260) slashPts.shift();
      if (slashPts.length > 1) { x.lineCap = 'round'; x.lineJoin = 'round';
        for (let i = 1; i < slashPts.length; i++) { const a = slashPts[i - 1], b = slashPts[i]; const k = 1 - (now - b.t) / 260;
          x.strokeStyle = `rgba(243,234,216,${k})`; x.lineWidth = 2 + k * 10; x.beginPath(); x.moveTo(a.x, a.y); x.lineTo(b.x, b.y); x.stroke(); } }
    }
    requestAnimationFrame(loop);
  })();
  $('m-left').addEventListener('click', () => swipe(-1)); $('m-right').addEventListener('click', () => swipe(1));
  $('match-close').addEventListener('click', closeMatch);
})();

// ---------- places on each planet ----------
function composite(parts, W, H) { // parts: [img|canvas, x, y, w, h]
  const c = D.makeCanvas(W, H); const x = c.getContext('2d');
  parts.forEach(([im, a, b, w, h]) => im && x.drawImage(im, a, b, w, h)); return c;
}
export function placesFor(p) {
  const S = (kind, label, col) => D.placeSticker(kind, label, col);
  if (p.kind === 'genre') {
    const gate = { pvp: { art: 'pvp-sword', height: 4 }, horror: { art: 'horror-gate', height: 4 }, open: { art: 'nature-arch', height: 3 } }[p.genre]
      || { canvas: S(p.doodle, 'Enter ' + p.name, p.colors[0]), height: 3.2 };
    return [
      { ...gate, label: `Enter ${p.name}`, hint: `All ${GENRES[p.genre].short.toLowerCase()} games, hand-checked.`, open: () => genreShelf(p.genre) },
      ...GAMES.filter(g => g.genre === p.genre).map(g => ({ canvas: stickers[g.id], height: 2.7, label: g.title, hint: `${g.dev} · ${money(g.price)}`, open: () => gamePage(g.id) })),
    ];
  }
  if (p.kind === 'discovery') {
    const matchSign = composite([[images['arrow-left'], 0, 150, 110, 99], [S('card', 'Game Match'), 105, 0, 300, 336], [images['arrow-right'], 400, 160, 110, 97]], 512, 340);
    const cat = composite([[images['catalog-word'], 0, 0, 440, 90], [images['catalog-grid'], 70, 96, 300, 288]], 440, 390);
    return [
      { canvas: matchSign, height: 2.8, label: 'Game Match', hint: 'Swing the sword: right if it looks fun, left if not.', open: openMatch },
      { canvas: cat, height: 3.2, label: 'Catalog', hint: 'Every game on shelves: Fresh worlds, Hidden gems, Easy on the wallet.', open: catalog },
      { canvas: S('comet', 'Mystery Comet'), height: 2.8, label: 'Mystery Comet', hint: 'A random game you have not played yet.', open: mystery },
      { canvas: S('cave', 'Hidden Gems'), height: 2.8, label: 'Hidden Gems', hint: 'Small games with big hearts.', open: gems },
      { canvas: S('telescope', 'Taste Telescope'), height: 2.8, label: 'Taste Telescope', hint: 'Your taste meter and "Because you liked…" picks.', open: telescope },
    ];
  }
  if (p.kind === 'shop') return Object.entries(SHOP_STALLS).map(([id, s]) => ({ canvas: S('stall', s.name, s.color), height: 2.9, label: s.name, hint: s.note, open: () => stall(id) }));
  if (p.kind === 'home') return [
    { art: 'traveller', height: 2.4, label: 'You: rank & quests', hint: 'Your rank, points and weekly quests.', open: profile },
    { canvas: S('house', 'My Room'), height: 3, label: 'My Room', hint: 'Your cozy room with items from the Points Shop.', open: room },
    { canvas: S('shelf', 'Library'), height: 2.8, label: 'Library', hint: 'Your games, one click to play.', open: library },
    { canvas: S('heartjar', 'Wishlist'), height: 2.8, label: 'Wishlist', hint: 'Games you liked.', open: wishlist },
  ];
  if (p.kind === 'dev') return DEV_TOOLS.map(t => ({ canvas: S(t.icon, t.name), height: 2.7, label: t.name, hint: t.text, open: () => devTool(t.id) }));
  return [];
}

// planet props per kind
const PROPS = { pvp: ['sword', 'banner'], horror: ['grave', 'deadtree', 'lamp'], open: ['flower', 'tree', 'mushroom'], cozy: ['tree', 'lamp', 'mushroom'],
  puzzle: ['cube', 'gearprop', 'crystal'], platformer: ['platform', 'cloud'], discovery: ['crystal', 'antenna'], shop: ['coin', 'lamp', 'banner'], home: ['tree', 'flower', 'lamp'], dev: ['antenna', 'gearprop'] };
PLANETS.forEach(p => { p.props = PROPS[p.genre || p.kind]; });

export function help() {
  openPanel(`<h2 id="panel-title">How it works</h2><p class="sub">CozyRings is a galaxy now. Every planet is a part of the store.</p>
    <h3>In the galaxy</h3><ul><li>Click a planet, or a planet button at the bottom, and your ship flies there.</li><li>Click it again, or press Land, to fly down to the surface.</li><li>Drag to look around, scroll to zoom. Arrow keys hop between planets.</li></ul>
    <h3>On a planet</h3><ul><li>The planet turns to show each place. Use the arrows, swipe, or click a place.</li><li>Click the place on top, or press Enter, to go in.</li><li>Back to the galaxy, or Esc, takes off again.</li></ul>
    <h3>Planets</h3><ul><li><b>Home:</b> your room, library, wishlist and quests.</li><li><b>Discovery:</b> Game Match with a sword, the catalog, the mystery comet.</li><li><b>Points Shop:</b> stalls with items developers made.</li><li><b>Genre planets:</b> PvP, Horror, Open World, Cozy, Puzzle and Platform.</li><li><b>Developers' Moon:</b> all the free tools from the website.</li></ul>
    <div class="row"><button class="btn" id="reset">Start over</button></div><p class="note">Your points and items are saved in this browser only.</p>`, root => {
    root.querySelector('#reset').addEventListener('click', () => { state = fresh(); save(); toast('Fresh start: 2,340 points'); closePanel(); });
  });
}
