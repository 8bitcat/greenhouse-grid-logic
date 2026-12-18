// Greenhouse Grid Logic – start. En canvas i enhetens egna pixlar; allt ritas i spelpixlar med HELTALSSKALA
// (aldrig bråkskala, aldrig suddigt). Stående skärm: ca 206–264 spelpixlar bred (en rabatt med 7 kolumner och skyltar är 205) och minst 330 hög. På breda skärmar
// (dator, liggande) ritas spelet i en mittkolumn.
// Scenerna: start → kartan → pusslet, och det egna växthuset. Ovanpå ligger rutorna i menus.js.
import { ui, C, text, tw, nine } from './ui.js';
import { loadAssets } from './assets.js';
import { unlockAudio, play, loop } from './sound.js';
import { t, LANG } from './i18n.js';
import { save, persist, ROOMS, levelCount, levelStars, levelOpen, nextLevel, dayNo, dailyDone, tickHints, totalStars, roomMaster, smallLevels } from './state.js';
import { makePlay } from './play.js';
import { makeMenus } from './menus.js';
import { makeStart, makeMap } from './scenes.js';
import { makeHouse, roomOpen, pendingItems, pendingFirst } from './house.js';
import { VERSION, STATS_APP, APP_STORE_ID, BUNDLE } from './config.js';
import { startaAppuppdatering } from './appupdate.js';
import { happyMoment } from './rate.js';
import { startShop } from './shop.js';
import { startNotify, canAsk } from './notify.js';
import { sendDaily, V, nameText } from './vanner.js';
import { weekClaim, WEEK_TIPS, WEEK_GROW } from './vecka.js';
import { hasKey } from './kop.js';
import { MORE, moreUrl } from './more.js';
import { fmtTime } from './ui.js';
import { KIND_ID } from './puzzle.js';
import { RULES } from './texts.js';
import { addHerb, initHerb, PINS } from './samling.js';
import { checkDiplom, resendGC, DIPLOM_TIPS } from './diplom.js';
import { evWin, hamtaHandelse } from './handelse.js';
import { offerStart } from './erbjudande.js';
import { startGC, gcReady } from './gamecenter.js';

startaAppuppdatering();   // tidigt: Capgo vill ha notifyAppReady inom 15 s

const canvas = document.getElementById('game');
const ctx = canvas.getContext('2d', { alpha: false });
let S = 4, dpr = 1, OX = 0;
const probe = document.createElement('div');
probe.style.cssText = 'position:fixed;left:0;top:0;width:0;height:0;visibility:hidden;padding-top:env(safe-area-inset-top);padding-bottom:env(safe-area-inset-bottom)';
document.body.appendChild(probe);
let lastSafe = '';
function safe() {
  const cs = getComputedStyle(probe);
  let top = parseFloat(cs.paddingTop) || 0, bot = parseFloat(cs.paddingBottom) || 0;
  // WKWebView ger ibland 0 de första bildrutorna: på en hög, smal iPhone i appen antas kameraön och hemstrecket
  const native = !!window.Capacitor?.isNativePlatform?.();
  if (native && !top && window.innerHeight / window.innerWidth > 1.9) { top = 50; bot = 30; }
  try { const q = new URLSearchParams(location.search); if (q.has('safe')) { top = 59; bot = 34; } } catch { /* ok */ }
  return [top, bot];
}
function resize() {
  dpr = window.devicePixelRatio || 1;
  const cw = Math.round(window.innerWidth * dpr), ch = Math.round(window.innerHeight * dpr);
  canvas.width = cw; canvas.height = ch;
  canvas.style.width = window.innerWidth + 'px'; canvas.style.height = window.innerHeight + 'px';
  S = Math.max(1, Math.floor(Math.min(cw / 206, ch / 330)));
  ui.S = S; ui.H = Math.ceil(ch / S);
  const fullW = Math.floor(cw / S);
  ui.W = Math.min(fullW, 264);
  OX = Math.floor((cw - ui.W * S) / 2);
  const [st, sb] = safe();
  lastSafe = st + '/' + sb;
  ui.safeT = Math.ceil(st * dpr / S); ui.safeB = Math.ceil(sb * dpr / S);
}
setInterval(() => { const [a, b] = safe(); if (a + '/' + b !== lastSafe) resize(); }, 500);

const st8 = (h) => { try { window.stats8?.h(h); } catch { /* ingen statistik */ } };
const G = {
  scene: null, menus: null, sceneName: null, moreIcons: {}, moreList: [],
  st8,
  // statistikhändelser som bara ska räknas en gång per installation
  st8Once(h) { const f = (save.sent ||= {}); if (f[h]) return; f[h] = 1; persist(); st8(h); },
  goto(name, arg) {
    if (G.menus?.open !== 'reward') G.menus?.hide();   // en belöningsruta (nytt rum, köp) följer med till nästa scen
    if (G.scene) G.fadeT = 0.22;                          // den nya scenen tonas in (annars byts skärmen i ett hårt klipp)
    G.sceneName = name;
    if (name === 'play') { if (arg && arg.daily === undefined && !arg.snabb && arg.room && save.playRoom !== arg.room) { save.playRoom = arg.room; persist(); } G.scene = makePlay(G, arg); }
    else if (name === 'map') G.scene = makeMap(G, arg);
    else if (name === 'house') G.scene = makeHouse(G, arg);
    else G.scene = makeStart(G);
    window.__gh.scene = name;
    // startpaketet: en gång, tidigast i tredje sessionen och efter första lösta rabatten
    if (name === 'start' && !G.menus?.open && offerStart()) G.menus.show('offer');
    if (name === 'start' && G.menus) G.masterKoll();   // den som redan hade tre stjärnor överallt i ett rum får sitt märke
  },
  // nästa olösta bana: första öppna rummet som har en
  nextSpec() {
    // rummet man senast spelade i går först, sedan första öppna rummet som har en olöst bana
    const sist = ROOMS.find((r) => r.id === save.playRoom);
    for (const r of [...(sist ? [sist] : []), ...ROOMS]) { if (!roomOpen(r)) continue; const i = nextLevel(r.id); if (i >= 0 && levelOpen(r.id, i)) return { room: r.id, index: i }; }
    return null;
  },
  playNext() { const s = G.nextSpec(); if (s) G.goto('play', s); else G.goto('map'); },
  nextAfter(spec) {
    if (!spec || spec.daily !== undefined) return null;
    if (!roomOpen(ROOMS.find((r) => r.id === spec.room))) return null;   // provbanan i ett låst rum: tillbaka till rummets skylt, där det står hur det öppnas
    for (let i = spec.index + 1; i < levelCount(spec.room); i++) if (!levelStars(spec.room, i) && levelOpen(spec.room, i)) return { room: spec.room, index: i };
    return G.nextSpec();
  },
  pendingItems, pendingFirst,
  onWin(r) {
    if (save.wins === 1) st8('forsta_vinst');
    if (save.wins === 5) G.st8Once('fem_banor');
    if ([2, 3, 10, 25, 50].includes(save.wins)) G.st8Once('bana_' + save.wins);   // var mellan första vinsten och fem banor spelarna faller av
    // 1.2: herbariet, händelsens uppdrag och diplomen
    if (r.daily && r.secs < 60) save.fast = 1;
    evWin(r, [...r.P.sol].filter((ch) => ch !== '.').length);
    for (const x of addHerb(r.P.sol)) {
      if (x.typ === 'card') G.menus.reward({ sprite: 'icon_' + KIND_ID[x.k], title: t('Herbariekort: {0}', t(RULES[x.k].name)), text: t('Kortet sitter i herbariet. Du får ett tips.'), go: () => G.menus.show('album', 0) });
      else if (x.typ === 'pin') G.menus.reward({ sprite: 'mark_' + x.id, title: t(PINS.find((p) => p.id === x.id).name), text: t('En ny märkpinne! Byt pinne under Samlingar.'), go: () => G.menus.show('album', 2) });
      else G.menus.reward({ icon: 'album', title: t('Herbariet är fullt!'), text: t('Du får guldpinnen, 10 tips och 15 tillväxt.') });
    }
    persist();
    G.diplomKoll();
    if (r.daily) {
      G.st8Once('dagens_lost');
      // bara dagens egen rabatt går till vännernas lista: en dag som spelas ikapp i veckan räknas inte där
      if (r.spec.daily === dayNo()) sendDaily(r.spec.daily, r.secs, r.hints, r.stars).then((x) => { if (x?.ok && x.plats) r.plats = x.plats; }); else st8('vecka_ikapp');
      const vk = weekClaim(r.spec.daily);
      if (vk) { G.st8Once('vecka_klar'); G.menus.reward(vk.pot ? { sprite: 'rare_' + vk.pot, title: t('Veckans trädgård är klar!'), text: t('Du får en sällsynt kruka. Den står i orangeriet.'), goLabel: t('Gå dit'), go: () => G.goto('house', 'orangery') } : { icon: 'calendar', title: t('Veckans trädgård är klar!'), text: t('Du får {0} tips och {1} tillväxt.', WEEK_TIPS, WEEK_GROW) }); }
    }
    // nya rum som öppnades av stjärnorna
    const opened = (save.opened ||= { orangery: 1 });
    for (const room of ROOMS) if (!room.paid && totalStars() >= room.need && !opened[room.id]) { /* stjärnorna räknas, inte nyckeln: annars fem rutor på en gång */ opened[room.id] = 1; persist(); play('room', { delay: 1.2 }); G.menus.reward({ icon: 'key', sprite: 'thumb_' + room.id, title: t('Nytt rum: {0}', t(room.name)), text: t('En ny växt väntar där inne.'), goLabel: t('Gå dit'), go: () => G.goto('map', room.id) }); G.st8Once('rum_' + room.id); }
    G.masterKoll();
    G.menus.show('win', r);
  },
  // SNABBRABATTEN: tre minuter, så många små rabatter som möjligt. Banorna tas ur de öppna rummens små banor.
  snabbStart() { G.snabb = { left: 180, count: 0, used: {}, slut: false }; st8('snabb_start'); G.snabbNasta(); },
  snabbNasta() {
    let kand = [];
    for (let varv = 0; varv < 2 && !kand.length; varv++) { for (const r of ROOMS) if (roomOpen(r)) for (const i of smallLevels(r.id)) if (!G.snabb.used[r.id + ':' + i]) kand.push({ room: r.id, index: i }); if (!kand.length) G.snabb.used = {}; }
    const s = kand[Math.floor(Math.random() * kand.length)] || { room: 'orangery', index: 1 };
    G.snabb.used[s.room + ':' + s.index] = 1;
    G.goto('play', { ...s, snabb: true });
  },
  snabbVunnen() { G.snabb.count++; G.snabbNasta(); },
  snabbSlut() {
    const sn = (save.snabb ||= { best: 0, n: 0 }), n = G.snabb.count, rek = n > sn.best, grow = Math.floor(n / 2);
    G.snabb.slut = true; if (rek) sn.best = n; sn.n++; save.growth += grow * (hasKey() ? 2 : 1); persist();
    st8('snabb_slut'); if (rek && n >= 5) G.st8Once('snabb_5');
    play('solved'); G.menus.show('snabb', { n, rek, best: sn.best, grow: grow * (hasKey() ? 2 : 1) });
  },
  // rummets mästarmärke: alla vanliga banor med tre stjärnor → ett guldmärke på kartan och en rosett i orangeriet
  masterKoll() {
    const m = (save.mast ||= {});
    for (const room of ROOMS) if (!m[room.id] && roomMaster(room.id)) { m[room.id] = 1; persist(); G.st8Once('mastare_' + room.id); G.menus.reward({ sprite: 'master_badge', title: t('Mästare i {0}!', t(room.name)), text: t('Alla banor med tre stjärnor. Guldrosetten hänger i orangeriet.'), goLabel: t('Gå dit'), go: () => G.goto('house', 'orangery') }); }
  },
  // efter «Löst!»: först frågan om notiser (efter andra lösta banan), sedan betygsfrågan i ett glatt ögonblick
  afterWin(r, where) {
    const go = () => { if (where === 'next') { const n = G.nextAfter(r.spec); n ? G.goto('play', n) : G.goto('map'); } else G.goto(where, where === 'map' ? r.spec.room : undefined); };
    go();
    if (save.wins >= 2 && canAsk()) { G.menus.show('notis'); return; }
    if (r.stars === 3 && (save.wins === 8 || save.wins % 25 === 0 || r.daily)) happyMoment(r.daily ? 'dagens' : 'bana', save.days.length);
  },
  // diplom som blev klara nu: en ruta var (och till Game Center, tyst)
  diplomKoll() { for (const d of checkDiplom()) G.menus.reward({ icon: 'medal', title: t(d.name), text: t(d.desc) + '. ' + t('Du får {0} extra tips.', DIPLOM_TIPS), go: () => G.menus.show('album', 1) }); },
  onBought(k) { if (k === 'garden') G.menus.reward({ icon: 'pumpkin_i', title: t('Tack!'), text: t('De tre nya rummen är öppna. 10 tips och pumpapinnen är dina.'), go: () => G.goto('map', 'rockery') }); else if (k === 'start') G.menus.reward({ sprite: 'mark_flamingo', title: t('Tack!'), text: t('12 tips och flamingopinnen är dina.') }); else if (k === 'cactus' || k === 'key') G.menus.reward({ icon: 'key', title: t('Tack!'), text: k === 'key' ? t('Alla rum är öppna, tipsen tar aldrig slut och växthuset växer dubbelt så fort.') : t('Kaktushörnan är öppen: 60 nya banor.'), go: () => G.goto('map', 'cactus') }); else if (k === 'can') G.menus.reward({ icon: 'can', title: t('Vattenkannan är full'), text: t('Du fick 15 tips.') }); },
  // delningstexten för dagens rabatt: tid, tips och stjärnor, men bara sol och skugga av rabatten (ingen lösning)
  shareDaily(r) {
    const P = r.P; let grid = '';
    for (let y = 0; y < P.h; y++) { for (let x = 0; x < P.w; x++) { const c = P.t[y * P.w + x]; grid += c === 's' ? '🟨' : c === 'h' ? '🟦' : c === 'p' ? '💧' : c === 'l' ? '🪵' : '🪨'; } grid += '\n'; }
    const s = `Greenhouse Grid Logic #${r.spec.daily + 1}\n${'⭐'.repeat(r.stars)} ${fmtTime(r.secs)} · ${r.hints ? t('{0} tips', r.hints) : t('utan tips')}\n${grid}`;
    G.share(s); G.st8Once('dagens_delad');
  },
  shareInvite() { G.share(t('Lös dagens rabatt med mig i Greenhouse Grid Logic! Min vänkod: {0}', V.kod) + '\n'); G.st8Once('van_inbjudan'); },
  // Allt som delas går genom flerspel8.dela: texten (slutar med radbrytning) och spelets riktiga App Store-länk.
  async share(textS) {
    window.__gh.shared = textS + `https://apps.apple.com/app/id${APP_STORE_ID}`;
    let r = 'avbruten';
    try { r = await window.flerspel8.dela({ id: APP_STORE_ID, text: textS.trimEnd(), titel: 'Greenhouse Grid Logic' }); } catch { /* ok */ }
    if (r === 'kopierad') G.flash = { s: t('Kopierat!'), life: 2 };
  },
  deepLink(o) {
    if (o === 'gava') { G.goto('start'); G.menus.show('gift'); } else if (o === 'vanner') { G.goto('start'); G.menus.show('friends'); } else if ((save.wins | 0) < 5 && !dailyDone()) G.goto('start'); else G.goto('play', { daily: dayNo() });
  },
};
window.__gh = { G, scene: null, save, ui };
G.menus = makeMenus(G);
resize();
window.addEventListener('resize', resize);
window.addEventListener('orientationchange', () => setTimeout(resize, 200));

// ---------- rita ----------
let last = performance.now(), ambT = 8;
function frame(now) {
  const dt = Math.min(0.1, (now - last) / 1000); last = now;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = '#16281f'; ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.setTransform(S, 0, 0, S, OX, 0);
  ctx.imageSmoothingEnabled = false;
  ctx.save(); ctx.beginPath(); ctx.rect(0, 0, ui.W, ui.H); ctx.clip();
  ui.ctx = ctx; ui.begin(); ui.markScrolls();
  G.scene?.draw(ctx, dt);
  if (G.fadeT > 0) { ctx.fillStyle = `rgba(22,40,31,${Math.min(1, G.fadeT / 0.22).toFixed(3)})`; ctx.fillRect(0, 0, ui.W, ui.H); G.fadeT -= dt; }
  G.menus.draw(ctx, dt);
  if (G.flash) {
    G.flash.life -= dt;
    if (G.flash.life <= 0) G.flash = null;
    else { const w0 = tw(G.flash.s) + 16; nine(ctx, 'panel_dark', (ui.W - w0) >> 1, ui.H - ui.safeB - 26, w0, 17); text(ctx, G.flash.s, ui.W >> 1, ui.H - ui.safeB - 21, { align: 'center', color: C.cream }); }
  }
  ctx.restore();
  // växthusets småljud: en fågel eller en droppe då och då
  ambT -= dt; if (ambT <= 0) { ambT = 9 + Math.random() * 14; play(Math.random() < 0.6 ? 'bird' : 'drip'); }
  requestAnimationFrame(frame);
}

// ---------- inmatning ----------
const pts = new Map();
const toUi = (e) => [Math.floor((e.clientX * dpr - OX) / S), Math.floor(e.clientY * dpr / S)];
canvas.addEventListener('pointerdown', (e) => {
  unlockAudio(); loop('amb', 1);
  canvas.setPointerCapture?.(e.pointerId);
  const [x, y] = toUi(e);
  const p = { x, y, sx: x, sy: y };
  pts.set(e.pointerId, p);
  if (pts.size > 1) return;
  const r = ui.pointerDown(x, y);
  p.ui = !!r;
  p.scroll = ui.scrollAt(x, y);
  if (p.scroll) p.sy0 = p.scroll.y;
  if (!r && !G.menus.open) G.scene?.pointerDown?.(x, y);
});
canvas.addEventListener('pointermove', (e) => {
  const p = pts.get(e.pointerId); if (!p) return;
  const [x, y] = toUi(e); p.x = x; p.y = y;
  if (p.scroll) { if (Math.abs(y - p.sy) > 3) p.scrolled = true; if (p.scrolled) p.scroll.y = Math.max(0, Math.min(p.scroll.max, p.sy0 - (y - p.sy))); return; }
  if (!p.ui && !G.menus.open) G.scene?.pointerMove?.(x, y);
});
function up(e) {
  const p = pts.get(e.pointerId); if (!p) return;
  pts.delete(e.pointerId);
  const [x, y] = toUi(e);
  const moved = Math.abs(x - p.sx) + Math.abs(y - p.sy) > 6;
  // ett tydligt svep i sidled (kartan: byt rum)
  if (!G.menus.open && G.scene?.swipe && Math.abs(x - p.sx) > 28 && Math.abs(x - p.sx) > 2 * Math.abs(y - p.sy)) { ui.pointerDown(-1, -1); G.scene.swipe(x < p.sx ? 1 : -1); return; }
  if (p.scroll && p.scrolled) { ui.pointerDown(-1, -1); return; }
  if (p.ui) { if (!moved) ui.tap(p.sx, p.sy); ui.pointerDown(-1, -1); return; }
  if (!G.menus.open) G.scene?.pointerUp?.(x, y);
  ui.pointerDown(-1, -1);
}
canvas.addEventListener('pointerup', up);
canvas.addEventListener('pointercancel', (e) => { pts.delete(e.pointerId); ui.pointerDown(-1, -1); G.scene?.pointerUp?.(); });
canvas.addEventListener('wheel', (e) => { e.preventDefault(); const [x, y] = toUi(e); const s = ui.scrollAt(x, y); if (s) s.y = Math.max(0, Math.min(s.max, s.y + e.deltaY * 0.3)); }, { passive: false });
window.addEventListener('keydown', (e) => { if (e.key === 'Escape') { if (G.menus.open) G.menus.hide(); else if (G.sceneName === 'play') G.menus.show('pause'); else if (G.sceneName !== 'start') G.goto('start'); } });

// ---------- appen kommer fram / går undan ----------
document.addEventListener('visibilitychange', () => { if (document.hidden) persist(); else tickHints(); });
window.addEventListener('pagehide', () => persist());
// speldagar (betygsfrågan kräver några)
{ const d = new Date(), k = `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; if (!save.days.includes(k)) { save.days.push(k); if (save.days.length > 90) save.days.shift(); persist(); } }

// ---------- start ----------
try { window.stats8?.start(STATS_APP, { version: VERSION, befintlig: false }); } catch { /* ingen statistik */ }
startNotify(G);
startShop((k) => { if (k) G.onBought(k); });
// 1.2: sessionerna räknas (startpaketet), det redan lösta räknas in i herbariet och diplomen (tyst), Game Center
// loggar in tyst och händelsens datum hämtas
save.sess = (save.sess | 0) + 1;
initHerb();
if (!save.dipInit) { save.dipInit = 1; checkDiplom(true); }
persist();
startGC();
setTimeout(() => { if (gcReady()) resendGC(); }, 9000);
hamtaHandelse();
// «Fler spel»: listan från appar.8bitcat.io (våra spel som är ute, utan det här); den inbyggda är reserv utan nät.
{
  const egna = new Set(MORE.map((m) => m.id));
  const ikoner = (l) => { for (const m of l) { if (G.moreIcons[m.id]) continue; const im = new Image(), lokal = `img/more/${m.id}.jpg`; im.onload = () => { G.moreIcons[m.id] = im; }; im.onerror = () => { if (egna.has(String(m.id)) && !im.src.endsWith(lokal)) im.src = lokal; }; im.src = /^https:/.test(m.ikon || '') ? m.ikon.replace(/\/\d+x\d+bb\./, '/120x120bb.') : lokal; } };
  const reserv = MORE.filter((m) => !m.only || m.only === LANG).map((m) => ({ id: m.id, bundle: '', namn: m[LANG] || m.en, ikon: '', url: moreUrl(m.id) }));
  G.moreList = reserv;
  const hamta = window.flerspel8?.hamta({ app: STATS_APP, bundle: BUNDLE, reserv });
  if (hamta) hamta.then((l) => { if (Array.isArray(l) && l.length) G.moreList = l.filter((m) => m && m.id && m.url && String(m.id) !== APP_STORE_ID); ikoner(G.moreList); }, () => ikoner(reserv));
  else ikoner(reserv);
}
tickHints();
loadAssets().then(() => {
  // första starten går rakt in i spelet (ingen meny, ingen fråga): bana 1 med fru Fernsbys genomgång
  if (!save.wins && (!save.cur || save.cur.key === 'orangery:0')) G.goto('play', { room: 'orangery', index: 0 }); else G.goto('start');
  requestAnimationFrame((n) => { last = n; frame(n); });
  window.__gh.ready = true;
});
