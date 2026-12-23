// Före- och efterbilder till omritningen (390×844): node tools/omritning.mjs fore|efter [--only a,b]
//   → tools/out/omritning/<scen>-fore.png / -efter.png. Samma scener, samma sparfil och frusen klocka varje gång.
import { chromium } from 'playwright';
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { startServer } from './serve.mjs';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), OUT = path.join(ROOT, 'tools', 'out', 'omritning');
fs.mkdirSync(OUT, { recursive: true });
const steg = process.argv[2], a = (n) => (process.argv.includes('--' + n) ? process.argv[process.argv.indexOf('--' + n) + 1] : null);
if (!['fore', 'efter'].includes(steg)) { console.log('fore|efter'); process.exit(1); }
const only = a('only')?.split(',');
const TUT = "'orangery:0':1,'orangery:1':1,'orangery:5':1,'orangery:13':1,'pond:0':1,'orchid:0':1,'cactus:0':1,'meadow:0':1,'rockery:0':1,'patch:0':1,'maze:0':1,'winter:0':1,'*pin':1,'*err':1";
const ALLA = ['orangery', 'pond', 'orchid', 'cactus', 'meadow', 'nursery', 'winter', 'palm', 'rooftop', 'rockery', 'patch', 'maze'];
const MITT = `save.stars.orangery = Array.from({length: 22}, (_, i) => (i % 4 === 2 ? 2 : 3)); save.wins = 22; save.growth = 63; save.seenItems = 99; save.tut = {${TUT}}; save.seenK={S:1,F:1,M:1,L:1,O:1,C:1,T:1,I:1,P:1}; save.days=['a','b','c','d']; save.placed=null; save.opened=${JSON.stringify(Object.fromEntries(ALLA.map((r) => [r, 1])))}; save.cur=null;`;
const LANGT = MITT + `for (const r of ${JSON.stringify(ALLA)}) save.stars[r] = Array.from({length: 60}, () => 3); save.wins = 570; save.growth = 2000; save.rare=[1,2,3,4,5,6]; save.mastare=${JSON.stringify(Object.fromEntries(ALLA.map((r) => [r, 1])))};`;
const play = (room, index, frac = 0.6) => async (p) => { await p.evaluate(([r, i, f]) => { const G = window.__gh.G; G.goto('play', { room: r, index: i }); const sc = G.scene, P = sc.P, T = sc._t; T.skipTut?.(); const idx = [...P.sol].map((c, i) => [c, i]).filter(([c, i]) => c !== '.' && !P.given[i]); idx.slice(0, Math.ceil(idx.length * f)).forEach(([c, i]) => { T.tool = c; if (T.cells[i] !== c) T.tap(i); }); }, [room, index, frac]); await p.waitForTimeout(1500); };
const meny = (id, arg, bas = 'start') => async (p) => { await p.evaluate(([i, x, b]) => { const G = window.__gh.G; G.menus.hide(); if (G.sceneName !== b) G.goto(b); G.menus.show(i, x); }, [id, arg, bas]); await p.waitForTimeout(700); };
const hus = (r) => async (p) => { await p.evaluate(async (r) => { const h = await import('/js/house.js'), m = await import('/js/state.js'); m.save.placed = Object.fromEntries(h.allItems().map((it) => [it.key, 1])); window.__gh.G.menus.hide(); window.__gh.G.goto('house', r); }, r); await p.waitForTimeout(1500); };
const goto = (s, x) => async (p) => { await p.evaluate(([s, x]) => { window.__gh.G.menus.hide(); window.__gh.G.goto(s, x); }, [s, x]); await p.waitForTimeout(700); };
const pinnar = async (p) => { await play('orangery', 30, 0.4)(p); await p.evaluate(() => { const T = window.__gh.G.scene._t, P = window.__gh.G.scene.P; T.tool = 'x'; let n = 0; for (let i = 0; i < P.t.length && n < 5; i++) if (P.plantable[i] && T.cells[i] === '.' && P.sol[i] === '.') { T.tap(i); n++; } }); await p.waitForTimeout(700); };
const S = [
  ['ny', 'bana1-guide', async (p) => p.waitForTimeout(900)],
  ['mitt', 'start', async (p) => p.waitForTimeout(700)],
  ['mitt', 'pussel-orangeriet', play('orangery', 22)], ['mitt', 'pussel-pinnar', pinnar],
  ['mitt', 'pussel-fel', async (p) => { await p.evaluate(() => { const G = window.__gh.G; G.goto('play', { room: 'orangery', index: 18 }); const P = G.scene.P, T = G.scene._t; let a = -1; for (let i = 0; i < P.t.length; i++) if (P.t[i] === 's' && P.t[i + 1] === 's' && (i % P.w) < P.w - 1) { a = i; break; } T.tool = 'S'; T.tap(a); T.tap(a + 1); }); await p.waitForTimeout(1200); }],
  ['mitt', 'blomning', async (p) => { await play('orangery', 22, 1)(p); }],
  ['mitt', 'vinst', async (p) => p.waitForTimeout(3000)],
  ['langt', 'pussel-dammen', play('pond', 40)], ['langt', 'pussel-orkide', play('orchid', 55)], ['langt', 'pussel-kaktus', play('cactus', 40)],
  ['langt', 'pussel-tulpan', play('meadow', 40)], ['langt', 'pussel-sten', play('rockery', 40)], ['langt', 'pussel-pumpa', play('patch', 40)],
  ['langt', 'pussel-labyrint', play('maze', 70)], ['langt', 'pussel-tak', play('rooftop', 83)], ['langt', 'pussel-vinter', play('winter', 40)],
  ['langt', 'karta', goto('map', 'orangery')], ['langt', 'karta-damm', goto('map', 'pond')], ['mitt', 'karta-last', goto('map', 'maze')],
  ['langt', 'hus-orangeriet', hus('orangery')], ['langt', 'hus-dammen', hus('pond')], ['langt', 'hus-orkide', hus('orchid')], ['langt', 'hus-kaktus', hus('cactus')],
  ['mitt', 'hus-borjan', goto('house', 'orangery')],
  ['mitt', 'meny-paus', meny('pause', null, 'start')],
  ...['S', 'F', 'M'].map((k) => ['mitt', 'regel-' + k, async (p) => { await play('orangery', 22, 0)(p); await p.evaluate((k) => window.__gh.G.menus.show('rules', k), k); await p.waitForTimeout(500); }]),
  ['mitt', 'meny-butik', meny('shop')], ['mitt', 'meny-butik-tradgard', meny('shop', 'garden')], ['mitt', 'meny-startpaket', meny('offer')],
  ['mitt', 'meny-gava', meny('gift')], ['mitt', 'meny-tips', meny('nohints')], ['mitt', 'meny-vecka', meny('week')], ['mitt', 'meny-handelse', meny('event')],
  ['mitt', 'meny-installningar', meny('settings')], ['mitt', 'meny-sprak', meny('lang')], ['mitt', 'meny-fler', meny('more')], ['mitt', 'meny-vanner', meny('friends')],
  ['langt', 'meny-herbarium', async (p) => { await p.evaluate(async () => { const m = await import('/js/samling.js'); m.initHerb(); const G = window.__gh.G; G.goto('house'); G.menus.show('album', 0); }); await p.waitForTimeout(700); }],
  ['langt', 'meny-pinnar', async (p) => { await p.evaluate(() => { window.__gh.G.menus.hide(); window.__gh.G.menus.show('album', 1); }); await p.waitForTimeout(700); }],
  ['langt', 'meny-notis', meny('notis')], ['langt', 'meny-snabb', meny('snabb')],
  ['langt', 'start-vinter', async (p) => {}, 'handelse=1'],
];
// --del 1/4: en fjärdedel av scenerna. Utan --del och --only startas fyra delar samtidigt.
if (!a('del') && !only) {
  const { spawn } = await import('node:child_process');
  const r = await Promise.all([1, 2, 3, 4].map((k) => new Promise((ok) => { const c = spawn(process.execPath, [fileURLToPath(import.meta.url), steg, '--del', k + '/4'], { stdio: 'inherit' }); c.on('exit', ok); })));
  process.exit(Math.max(...r));
}
const [del, delar] = (a('del') || '1/1').split('/').map(Number);
const grupper = []; for (const s of S) { if (s[1] === 'vinst' || s[1] === 'meny-pinnar') grupper.at(-1).push(s); else grupper.push([s]); }   // de här bygger på scenen före
const valda = grupper.filter((_, i) => i % delar === del - 1).flat();
const PORT = 9500 + Math.floor(Math.random() * 300) * 4 + del, srv = await startServer(PORT), b = await chromium.launch(), fel = [];
let forra = null, ctx, p;
for (const [spar, namn, f, q] of valda) {
  if (only && !only.includes(namn)) continue;
  const id = spar + (q || '');
  if (id !== forra) {
    await ctx?.close(); ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true, bypassCSP: true }); p = await ctx.newPage(); forra = id;
    p.on('pageerror', (e) => fel.push(namn + ': ' + e.message));
    await p.addInitScript(() => { let s = 7; Math.random = () => (s = (s * 16807) % 2147483647) / 2147483647; });
    for (const h of ['stats.8bitcat.io', '8bitcat.github.io', 'appar.8bitcat.io']) await p.route(`**/${h}/**`, (r) => r.fulfill({ status: 204, body: '' }));
    await p.route('**/greenhouse.8bitcat.io/**', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ ok: true, kod: 'KLM4PQ', namn: { a: 0, v: 0, n: 42 }, vanner: [{ kod: 'ABC234', namn: { a: 2, v: 1, n: 17 }, inne: true, dagens: { t: 102, h: 0, s: 3 }, svit: 9 }] }) }));
    const url = `http://127.0.0.1:${PORT}/?safe=1&lang=sv&${q || 'handelse=0'}`;
    await p.goto(url); await p.waitForFunction(() => window.__gh?.ready);
    if (spar !== 'ny') { await p.evaluate(async (src) => { const m = await import('/js/state.js'); new Function('save', src)(m.save); m.persist(); }, spar === 'mitt' ? MITT : LANGT); await p.goto(url); await p.waitForFunction(() => window.__gh?.ready); }
  }
  try { await f(p); await p.screenshot({ path: path.join(OUT, `${namn}-${steg}.png`) });  } catch (e) { fel.push(namn + ' ' + e.message.split('\n')[0]); }
}
await b.close(); srv.close(); console.log(fel.length ? 'FEL\n' + fel.join('\n') : `del ${del}: inga fel`); process.exit(fel.length ? 1 : 0);
