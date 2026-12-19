// Spelprov för Greenhouse Grid Logic (Playwright):
//   node tools/prov.mjs [--size iphone,mini,ipad] [--del 0,1,2,3,4,5,6,7,8] [--bilder]
// Exit 0 = allt gick. Annars skrivs en lista över felen. Utan --size körs alla tre storlekarna (samtidigt).
//   del 0  logiken (utan webbläsare): alla banor har exakt en lösning enligt REGLERNA (egen sökning, inte spelets
//          lösare), vinst avgörs av reglerna och inte av likhet med facit, tipsen leder alltid fram
//   del 1  första start: handledningen, bana 1–3 lösta med riktiga tryck, vinstpanelen, «Nästa», notisfrågan, kartan
//   del 2  fel, ångra, spade, märkpinne, automatisk kryssning, tips och väntetid, «Tipsen är slut»
//   del 3  alla 876 banor + 30 av dagens via krokarna (?las): stjärnor, rum, kaktuslåset, layouten för varje bana
//   del 4  växthuset: nya föremål ställs ut ett i taget, trösklarna, alla rum fulla, låst rum
//   del 5  dagens gåva, sviten, frysskyddet, milstolparna, dagens rabatt och delningen
//   del 6  pågående bana sparas över en omladdning
//   del 7  menyerna: paus, regler, butik, inställningar, språk, fler spel, vänner, «Börja om från början»
//   del 8  nytt i 1.2: «Hoppa över», händelsen, samlingarna, Odlarpaketet (?testkop), språkmenyn, «Visa guiden igen»
// Tiden styrs av provet: bildrutorna stegas fram (window.__step) och datumet förskjuts (window.__addOff).
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { startServer } from './serve.mjs';
import { BANOR, DAGENS } from '../js/banor.js';
import { MASTARE } from '../js/mastare.js';
import * as PZ from '../js/puzzle.js';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const arg = (n) => (process.argv.includes('--' + n) ? process.argv[process.argv.indexOf('--' + n) + 1] : null);
const SIZES = {
  iphone: { viewport: { width: 402, height: 874 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },
  mini: { viewport: { width: 375, height: 812 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },
  ipad: { viewport: { width: 1032, height: 1376 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
};
const sizes = (arg('size') || 'iphone,mini,ipad').split(',');
const parts = (arg('del') || '0,1,2,3,4,5,6,7,8').split(',').map(Number);
const BILDER = process.argv.includes('--bilder');
const DAY = 864e5;
const ROOM_NEED = { pond: 60, rockery: 120, orchid: 180, meadow: 300, patch: 400, nursery: 450, winter: 650, maze: 800, palm: 880, rooftop: 1120 };          // samma som ROOMS i state.js, men skrivet här för sig
const threshold = (g) => Math.round(2 + g * 3 + g * g * 0.12);

const fails = [], noAudio = new Set();
let checks = 0;
function mk(label) {
  const t = { label, log: [] };
  t.check = (ok, msg) => { checks++; if (!ok) { fails.push(`[${label}] ${msg}`); t.log.push('  ✗ ' + msg); } return !!ok; };
  t.eq = (a, b, msg) => t.check(JSON.stringify(a) === JSON.stringify(b), `${msg} (fick ${JSON.stringify(a)}, väntade ${JSON.stringify(b)})`);
  t.say = (s) => { t.log.push(s); if (sizes.length === 1 || label === 'logik') console.log(`[${label}] ${s}`); };
  return t;
}

// =====================================================================================================
// del 0: logiken, utan webbläsare
// =====================================================================================================
// egen sökning efter lösningar enligt reglerna i texts.js/puzzle.js (ingen utbredning, bara reglerna)
function countByRules(P, max = 2) {
  const { w, h, t } = P, n = w * h, cells = new Array(n).fill('.');
  const N4 = [], N8 = [];
  for (let i = 0; i < n; i++) {
    const x = i % w, y = (i / w) | 0, a = [], b = [];
    for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { if (!dx && !dy) continue; const xx = x + dx, yy = y + dy; if (xx < 0 || yy < 0 || xx >= w || yy >= h) continue; b.push(yy * w + xx); if (!dx || !dy) a.push(yy * w + xx); }
    N4.push(a); N8.push(b);
  }
  // pumpan: rutorna snett emot som kommer före i sökordningen
  const harP = P.kinds.includes('P'), NDF = N8.map((l, i) => l.filter((j) => j < i && !N4[i].includes(j)));
  const opts = [];
  for (let i = 0; i < n; i++) {
    const c = t[i], o = ['.'];
    if (c !== 'l' && c !== 'x') for (const k of P.kinds) {
      if (k === 'S' && c === 's') o.push(k);
      if ((k === 'F' || k === 'O') && c === 'h') o.push(k);
      if (k === 'L' && c === 'p') o.push(k);
      if (k === 'M' && c !== 'p' && N4[i].some((j) => t[j] === 'l')) o.push(k);
      if (k === 'C' && c === 's' && !N8[i].some((j) => t[j] === 'p')) o.push(k);
      if (k === 'T' && c !== 'p') o.push(k);
      if (k === 'I' && c !== 'p' && N4[i].some((j) => t[j] === 'x')) o.push(k);
      if (k === 'P' && c !== 'p') o.push(k);
    }
    if (P.given[i]) { if (!o.includes(P.given[i])) return { n: 0 }; opts.push([P.given[i]]); } else opts.push(o);
  }
  const rowC = new Array(h).fill(0), colC = new Array(w).fill(0), kc = {};
  for (const k of P.kinds) kc[k] = 0;
  let found = 0, first = null;
  const late = (i) => (cells[i] === 'F' ? N4[i].some((j) => cells[j] !== '.') : cells[i] === 'T' ? N4[i].filter((j) => cells[j] === 'T').length === 1 : true);
  const rec = (i) => {
    if (found >= max) return;
    if (i === n) {
      for (let x = 0; x < w; x++) if (colC[x] !== P.cols[x]) return;
      for (const k of P.kinds) if (kc[k] !== P.count[k]) return;
      for (let j = n - w; j < n; j++) if (!late(j)) return;
      found++; if (!first) first = cells.join(''); return;
    }
    const x = i % w, y = (i / w) | 0;
    for (const k of opts[i]) {
      if (k !== '.') {
        if (rowC[y] >= P.rows[y] || colC[x] >= P.cols[x] || kc[k] >= P.count[k]) continue;
        if (k === 'S' && N8[i].some((j) => j < i && cells[j] === 'S')) continue;
        if (k === 'L' && N4[i].some((j) => j < i && cells[j] === 'L')) continue;
        if (k === 'O') { let d = false; for (let j = y * w; j < i; j++) if (cells[j] === 'O') d = true; for (let j = x; j < i; j += w) if (cells[j] === 'O') d = true; if (d) continue; }
        if (k === 'C' && N4[i].some((j) => j < i && cells[j] !== '.')) continue;
        if (k !== 'C' && N4[i].some((j) => j < i && cells[j] === 'C')) continue;
        if (k === 'I' && N4[i].some((j) => j < i && cells[j] === 'I')) continue;
        if (harP && (k === 'P' ? NDF[i].some((j) => cells[j] !== '.') : NDF[i].some((j) => cells[j] === 'P'))) continue;
      }
      cells[i] = k; if (k !== '.') { rowC[y]++; colC[x]++; kc[k]++; }
      let ok = !(x === w - 1 && rowC[y] !== P.rows[y]) && colC[x] + (h - 1 - y) >= P.cols[x] && rowC[y] + (w - 1 - x) >= P.rows[y];
      if (ok && y > 0 && !late(i - w)) ok = false;
      if (ok) rec(i + 1);
      if (k !== '.') { rowC[y]--; colC[x]--; kc[k]--; }
      cells[i] = '.';
    }
  };
  rec(0);
  return { n: found, sol: first };
}
function del0() {
  const t = mk('logik'), rnd = PZ.mulberry(4711);
  const all = [...Object.entries(BANOR).flatMap(([r, l]) => l.map((s, i) => [`${r} ${i + 1}`, s])), ...Object.entries(MASTARE).flatMap(([r, l]) => l.map((s, i) => [`${r} M${i + 1}`, s])), ...DAGENS.map((s, i) => ['dagens ' + i, s])];
  let multi = 0, hintSteps = 0;
  for (const [nm, s] of all) {
    const P = PZ.unpack(s), n = P.w * P.h, sol = [...P.sol];
    const start = Array.from({ length: n }, (_, i) => P.given[i] || '.');
    // formatet
    const plants = sol.filter((c) => c !== '.').length;
    t.check(P.t.length === n && P.sol.length === n, `${nm}: fel längd på terräng eller facit`);
    t.check(P.rows.reduce((a, b) => a + b, 0) === plants && P.cols.reduce((a, b) => a + b, 0) === plants, `${nm}: ledtrådarnas summa stämmer inte med facit`);
    t.check(P.kinds.every((k) => P.count[k] === sol.filter((c) => c === k).length && P.count[k] > 0), `${nm}: frölådans antal stämmer inte`);
    t.check(Object.entries(P.given).every(([i, k]) => sol[+i] === k), `${nm}: en given växt står inte som i facit`);
    t.check(P.w <= 7 && P.h <= 8 && P.kinds.length <= 9, `${nm}: större än 7×8 eller fler än nio växter`);
    // exakt en lösning enligt reglerna (egen sökning)
    const c = countByRules(P);
    if (!t.check(c.n === 1 && c.sol === P.sol, `${nm}: ${c.n} lösningar enligt reglerna (facit ${P.sol}, hittade ${c.sol})`)) multi++;
    // spelets egna kontroller
    t.check(PZ.isSolved(P, sol), `${nm}: facit räknas inte som löst`);
    t.check(PZ.isSolved({ ...P, sol: '?'.repeat(n) }, sol), `${nm}: vinsten avgörs av likhet med facit, inte av reglerna`);
    t.check(PZ.isSolved(P, sol.map((ch, i) => (ch === '.' && P.plantable[i] && i % 2 ? 'x' : ch))), `${nm}: märkpinnar hindrar vinsten`);
    t.check(!PZ.isSolved(P, start), `${nm}: löst redan från start`);
    t.check(PZ.violations(P, sol).size === 0, `${nm}: facit bryter mot en regel`);
    const ls = PZ.lineState(P, sol);
    t.check(ls.r.every((v) => v === 0) && ls.c.every((v) => v === 0), `${nm}: facit stämmer inte med ledtrådarna`);
    t.check(sol.every((ch, i) => ch === '.' || PZ.canStand(P, i, ch)), `${nm}: en växt i facit får inte stå där`);
    const lg = PZ.logicSolve(P, 99);
    t.check(lg.ok && lg.sol === P.sol, `${nm}: går inte att lösa med logik`);
    // nästan-lösningar får aldrig räknas som lösta: flytta en växt, ta bort en, byt sort
    const free = [...Array(n).keys()].filter((i) => P.plantable[i] && !P.given[i]);
    for (let k = 0; k < 24; k++) {
      const a = free[(rnd() * free.length) | 0], b = free[(rnd() * free.length) | 0], cells = sol.slice();
      if (k % 3 === 0) { [cells[a], cells[b]] = [cells[b], cells[a]]; } else if (k % 3 === 1) cells[a] = cells[a] === '.' ? P.kinds[(rnd() * P.kinds.length) | 0] : '.'; else cells[a] = P.kinds[(rnd() * P.kinds.length) | 0];
      if (cells.join('') !== P.sol && PZ.isSolved(P, cells)) { t.check(false, `${nm}: en annan uppställning än facit räknas som löst: ${cells.join('')}`); break; }
    }
    // tipsen: bara tips ska leda hela vägen fram, och varje tips ska stämma med lösningen
    const cells = start.slice();
    let guard = 0, ok = true;
    while (!PZ.isSolved(P, cells) && guard++ < n * 2) {
      const hnt = PZ.hint(P, cells);
      if (!hnt) { ok = false; break; }
      if (hnt.v !== P.sol[hnt.i] || (hnt.v === '.' ? cells[hnt.i] === 'x' : cells[hnt.i] === hnt.v)) { ok = false; break; }
      cells[hnt.i] = hnt.v === '.' ? 'x' : hnt.v; hintSteps++;
    }
    t.check(ok && PZ.isSolved(P, cells), `${nm}: tipsen leder inte fram till lösningen`);
    // en felställd växt pekas ut först
    const wrongAt = free.find((i) => P.sol[i] === '.' && P.kinds.some((k) => PZ.canStand(P, i, k)));
    if (wrongAt !== undefined) { const cw = start.slice(); cw[wrongAt] = P.kinds.find((k) => PZ.canStand(P, wrongAt, k)); const hnt = PZ.hint(P, cw); t.check(hnt && hnt.wrong && hnt.i === wrongAt && hnt.v === '.', `${nm}: tipset pekar inte ut den felställda växten`); }
  }
  t.say(`del 0: ${all.length} banor (${all.length - DAGENS.length} + ${DAGENS.length} dagens), ${multi} utan entydig lösning, ${hintSteps} tips provade`);
}

// =====================================================================================================
// webbläsaren
// =====================================================================================================
// körs i sidan före spelets kod: provets klocka (bildrutor och datum) och några stubbar
const INIT = `(() => {
  const RD = Date, ss = sessionStorage;
  if (!ss.getItem('__provT0')) ss.setItem('__provT0', String(RD.now()));
  const BASE = new RD(2026, 11, 14, 10, 0, 0).getTime(), T0 = +ss.getItem('__provT0');
  const now = () => BASE + (RD.now() - T0) + (+ss.getItem('__provOff') || 0);
  class D extends RD { constructor(...a) { if (a.length) super(...a); else super(now()); } static now() { return now(); } }
  window.Date = D;
  window.__addOff = (ms) => ss.setItem('__provOff', String((+ss.getItem('__provOff') || 0) + ms));
  window.__setOff = (ms) => ss.setItem('__provOff', String(ms));
  const realRAF = window.requestAnimationFrame.bind(window), realNow = performance.now.bind(performance);
  let virt = 0, cbs = [], ticks = 0, waiters = [];
  performance.now = () => virt;
  window.requestAnimationFrame = (f) => { cbs.push(f); return cbs.length; };
  const run = (dt) => { virt += dt; const l = cbs; cbs = []; for (const f of l) f(virt); };
  let lastReal = realNow();
  const tick = () => { const n = realNow(); run(Math.min(100, n - lastReal)); lastReal = n; ticks++; waiters = waiters.filter((w) => (ticks >= w[0] ? (w[1](), false) : true)); realRAF(tick); };
  realRAF(tick);
  window.__step = (n, dt = 100) => { for (let i = 0; i < n; i++) run(dt); };
  window.__frames = (n) => new Promise((ok) => waiters.push([ticks + n, ok]));
  window.__opened = [];
  window.open = (u) => { window.__opened.push(String(u)); return null; };
  try { Object.defineProperty(navigator, 'share', { value: undefined, configurable: true }); } catch {}
  window.__rated = 0;
  window.__rateTest = { requestReview() { window.__rated++; return Promise.resolve(); } };
  // alla träffytor som syns just nu (översta ytan i varje punkt), med en punkt som går att trycka på
  window.__regs = () => {
    const ui = window.__gh.ui, m = new Map();
    for (let y = 0; y < ui.H; y++) for (let x = 0; x < ui.W; x++) {
      const r = ui.find(x, y); if (!r) continue;
      const k = [r.x, r.y, r.w, r.h, r.opt.block ? 1 : 0].join(',');
      let e = m.get(k); if (!e) m.set(k, e = { x: r.x, y: r.y, w: r.w, h: r.h, block: !!r.opt.block, pts: [] });
      e.pts.push([x, y]);
    }
    return [...m.values()].map((e) => {
      const cx = e.x + e.w / 2, cy = e.y + e.h / 2; let best = e.pts[0], bd = 1e9;
      for (const p of e.pts) { const d = (p[0] - cx) ** 2 + (p[1] - cy) ** 2; if (d < bd) { bd = d; best = p; } }
      return { x: e.x, y: e.y, w: e.w, h: e.h, block: e.block, px: best[0], py: best[1], vis: e.pts.length };
    });
  };
})();`;

const frames = (page, n = 2) => page.evaluate((k) => window.__frames(k), n);
const step = (page, n, dt = 100) => page.evaluate(([k, d]) => window.__step(k, d), [n, dt]);
const stepUntilMenu = (page, name, max = 150) => page.evaluate(([nm, mx]) => { for (let i = 0; i < mx && window.__gh.G.menus.open !== nm; i++) window.__step(1, 100); return window.__gh.G.menus.open === nm; }, [name, max]);

async function ready(page) {
  await page.waitForFunction(() => window.__gh?.ready, null, { timeout: 120000 });
  await page.evaluate(async () => {
    const m = {};
    for (const n of ['state', 'house', 'kop', 'gavor', 'puzzle', 'notify', 'vanner', 'ui', 'texts', 'i18n', 'assets', 'banor', 'shop', 'more', 'samling', 'diplom', 'handelse', 'erbjudande']) m[n] = await import('/js/' + n + '.js');
    window.__m = m;
    // alla träffytor som spelet registrerar, även de som hamnar utanför skärmen
    const ui = m.ui.ui; let depth = 0, cur = []; window.__raw = [];
    const b = ui.begin, h = ui.hit, c = ui.clip, u = ui.unclip;
    ui.begin = function () { window.__raw = cur; cur = []; depth = 0; return b.call(ui); };
    ui.hit = function (x, y, w, hh, f, o) { cur.push({ x, y, w, h: hh, clip: depth > 0 }); return h.call(ui, x, y, w, hh, f, o); };
    ui.clip = function (...a) { depth++; return c.apply(ui, a); };
    ui.unclip = function (...a) { depth--; return u.apply(ui, a); };
  });
  await frames(page, 3);
}
async function openCtx(browser, size, query, port, label) {
  const ctx = await browser.newContext({ ...SIZES[size], bypassCSP: true, locale: 'sv-SE', timezoneId: 'Europe/Stockholm' });
  await ctx.addInitScript(INIT);
  const page = await ctx.newPage();
  const t = mk(label);
  Object.assign(t, { ctx, page, size, errors: [], friends: [{ kod: 'ABC234', namn: { a: 2, v: 1, n: 17 }, inne: true, dagens: { t: 102, h: 0, s: 3 }, svit: 9 }, { kod: 'XYZ789', namn: { a: 5, v: 4, n: 63 }, inne: false, dagens: null, svit: 0 }], offline: false, srv: [] });
  page.on('pageerror', (e) => t.errors.push('pageerror: ' + String(e?.stack || e).split('\n').slice(0, 3).join(' | ')));
  page.on('console', (m) => { const u = m.location()?.url || ''; if (m.type() === 'error' && !(/net::ERR_FAILED/.test(m.text()) && /greenhouse\.8bitcat\.io/.test(u)) && !/\/audio\//.test(u)) t.errors.push('console.error: ' + m.text() + ' @ ' + (m.location()?.url || '')); });
  // ljudfilerna görs för sig (grafikkortets kö): en saknad ljudfil är en anmärkning, inte ett fel (spelet har syntljud i reserv)
  page.on('response', (r) => { if (r.status() < 400) return; if (/\/audio\//.test(r.url())) noAudio.add(r.url().split('/audio/')[1]); else t.errors.push(r.status() + ': ' + r.url()); });
  await page.route('**/stats.8bitcat.io/**', (r) => r.fulfill({ status: 204, body: '' }));
  await page.route('**/8bitcat.github.io/**', (r) => (/handelse\.json/.test(r.request().url()) ? r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: JSON.stringify({ id: 'provslut', start: '2000-01-01', end: '2000-01-02' }) }) : r.fulfill({ status: 404, body: '' })));
  // «Fler spel»: listan från appar.8bitcat.io (sju påhittade spel) och Apples ikoner (en lokal bild)
  await page.route('**/appar.8bitcat.io/**', (r) => { const u = new URL(r.request().url()); t.flerspel = u.search; r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: JSON.stringify({ appar: [1, 2, 3, 4, 5, 6, 7].map((i) => ({ id: '99000000' + i, bundle: 'io.eightbitcat.prov' + i, namn: 'Provspel ' + i, genre: 'Puzzle', ikon: `https://is1-ssl.mzstatic.com/image/thumb/prov${i}/512x512bb.jpg`, url: `https://apps.apple.com/se/app/id99000000${i}?pt=129555837&ct=greenhouse-flerspel&mt=8` })) }) }); });
  await page.route('**/*.mzstatic.com/**', (r) => r.fulfill({ status: 200, contentType: 'image/jpeg', body: fs.readFileSync(path.join(ROOT, 'img', 'more', '6818844405.jpg')) }));
  await page.route('**/greenhouse.8bitcat.io/**', (r) => {
    const p = new URL(r.request().url()).pathname; let d = {};
    try { d = JSON.parse(r.request().postData() || '{}'); } catch { /* tomt */ }
    t.srv.push(p);
    if (t.offline) return r.abort();
    const me = { kod: 'KLM4PQ', namn: { a: 0, v: 0, n: 42 } };
    let body = { ok: false, fel: 'okänd adress' };
    if (p === '/hej') body = { ok: true, ...me };
    else if (p === '/vanner') body = { ok: true, ...me, vanner: t.friends };
    else if (p === '/van') {
      if (d.kod === 'ABCDEF') { const van = { kod: 'ABCDEF', namn: { a: 1, v: 2, n: 7 } }; t.friends.push({ ...van, inne: false, dagens: null, svit: 0 }); body = { ok: true, van, ny: true }; }
      else body = { ok: false, fel: d.kod === me.kod ? 'egen_kod' : 'okand_kod' };
    } else if (p === '/bort') { t.friends = t.friends.filter((f) => f.kod !== d.kod); body = { ok: true }; }
    else if (p === '/dagens') body = { ok: true, plats: 2, ny: true };
    return r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': 'content-type' }, body: JSON.stringify(body) });
  });
  await page.goto(`http://127.0.0.1:${port}/index.html?${query}`);
  await ready(page);
  return t;
}

// läget just nu
const snap = (page) => page.evaluate(() => {
  const g = window.__gh, G = g.G, sc = G.scene, T = sc?._t, ui = g.ui, a = G.menus._.arg;
  return {
    scene: G.sceneName, menu: G.menus.open, spec: sc?.spec || null,
    // tips som diplomen (2 var) och herbariekorten (1 var, 10 för fullt herbarium) har gett: dras av i provets tipsräkning
    bonus: window.__m ? 2 * window.__m.diplom.dipCount() + window.__m.samling.herbCards() + (window.__m.samling.herbFull() ? 10 : 0) : 0,
    marg: a && typeof a === 'object' ? { title: a.title, text: a.text, stars: a.stars, daily: a.daily, gained: a.gained, sprite: a.sprite } : a,
    save: JSON.parse(JSON.stringify(g.save)), ui: { W: ui.W, H: ui.H, S: ui.S, safeT: ui.safeT, safeB: ui.safeB },
    play: T ? { cells: T.cells.join(''), tool: T.tool, solved: T.solved, tut: T.tut ? { i: T.tut.i, n: T.tut.steps.length, key: T.tut.key, at: T.tut.steps[T.tut.i]?.at || null } : null, L: { ...T.L }, bad: [...T.bad.keys()], hintsUsed: T.hintsUsed,
      w: sc.P.w, h: sc.P.h, sol: sc.P.sol, kinds: sc.P.kinds, given: Object.keys(sc.P.given).map(Number), t: sc.P.t, count: sc.P.count, rows: sc.P.rows, cols: sc.P.cols, xy: [...sc.P.sol].map((_, i) => T.cellXY(i)) } : null,
  };
});
// spelpixel → skärmpunkt (samma räkning som main.js: heltalsskala S, mittkolumnen börjar i OX enhetspixlar)
async function tapG(t, gx, gy, how = 'mouse') {
  await frames(t.page, 2);   // träffytorna är de som ritades i förra bildrutan
  const [sx, sy] = await t.page.evaluate(([x, y]) => { const ui = window.__gh.ui, d = window.devicePixelRatio, cw = Math.round(window.innerWidth * d), OX = Math.floor((cw - ui.W * ui.S) / 2); return [((x + 0.5) * ui.S + OX) / d, ((y + 0.5) * ui.S) / d]; }, [gx, gy]);
  if (how === 'touch') await t.page.touchscreen.tap(sx, sy); else await t.page.mouse.click(sx, sy);
  await frames(t.page, 2);
  return [sx, sy];
}
const toScreen = (page, gx, gy) => page.evaluate(([x, y]) => { const ui = window.__gh.ui, d = window.devicePixelRatio, cw = Math.round(window.innerWidth * d), OX = Math.floor((cw - ui.W * ui.S) / 2); return [((x + 0.5) * ui.S + OX) / d, ((y + 0.5) * ui.S) / d]; }, [gx, gy]);
// knapparna som syns, i läsordning
async function btns(t) { await frames(t.page, 2); return (await t.page.evaluate(() => window.__regs())).filter((r) => !r.block).sort((a, b) => a.y - b.y || a.x - b.x); }
async function clickBtn(t, list, i, what, how = 'mouse') {
  const r = list[i < 0 ? list.length + i : i];
  if (!t.check(!!r, `knappen «${what}» finns inte (${list.length} knappar)`)) return false;
  await tapG(t, r.px, r.py, how);
  return true;
}
// träffytor utanför skärmen eller under kameraön/hemstrecket
async function checkRegs(t, where) {
  await frames(t.page, 2);
  const bad = await t.page.evaluate(() => {
    const ui = window.__gh.ui, house = window.__gh.G.sceneName === 'house' && !window.__gh.G.menus.open;
    return window.__raw.filter((r) => !r.clip && !(house && !(r.w === r.h && r.w >= 24 && r.w <= 32))).filter((r) => { const cx = r.x + r.w / 2, cy = r.y + r.h / 2; return cx < 0 || cx > ui.W || cy < ui.safeT || cy > ui.H - ui.safeB || r.x < -3 || r.x + r.w > ui.W + 3; }).map((r) => `${r.x},${r.y} ${r.w}×${r.h}`).concat([`(${ui.W}×${ui.H}, kant ${ui.safeT}/${ui.safeB})`]);
  });
  t.check(bad.length === 1, `${where}: tryckytor utanför skärmen: ${bad.join('; ')}`);
  if (BILDER) await t.page.screenshot({ path: path.join(ROOT, 'shots', `prov-${t.label.replace("/", "-")}-${where.replace(/[^a-z0-9åäö]+/gi, '_')}.png`) });
}
// runda knappar (24 + träffmarginal) och kartans banknappar: storleken får ändras lite utan att provet går sönder
const isRound = (r) => r.w === r.h && r.w >= 24 && r.w <= 32;
const isLevel = (r) => r.w === 30 && r.h >= 26 && r.h <= 34;
const START = { svit: 0, karta: 1, spela: 2, dagens: 3, rum: 4, hus: 5, gava: 6, album: 7, butik: 8, vanner: 9, inst: 10 };
async function startBtn(t, name, how = 'mouse') {
  const s = await snap(t.page);
  if (s.scene !== 'start' || s.menu) { await t.page.evaluate(() => { const G = window.__gh.G; for (let i = 0; i < 40 && G.menus.open; i++) G.menus.hide(); G.goto('start'); for (let i = 0; i < 40 && G.menus.open; i++) G.menus.hide(); }); }
  const b = await btns(t);
  // under en händelse ligger händelseknappen ovanför «Spela» (plats 2)
  const fest = await t.page.evaluate(() => window.__m.handelse.evOn());
  t.check(b.length === 11 + (fest ? 1 : 0), `startskärmen har ${b.length} knappar, väntade ${11 + (fest ? 1 : 0)}`);
  return clickBtn(t, b, name === 'fest' ? 2 : START[name] + (fest && START[name] >= 2 ? 1 : 0), 'start/' + name, how);
}
const hudX = (s, name) => ({ pause: 16, book: s.ui.W - 68, undo: s.ui.W - 42, hint: s.ui.W - 16 })[name];
const hud = async (t, name, how = 'mouse') => { const s = await snap(t.page); await tapG(t, hudX(s, name), s.play.L.top + 12, how); };
function trayPos(s) {
  const tools = [...s.play.kinds, 'x', 'e'], sw = 30, gap = tools.length > 5 ? 0 : 2, total = tools.length * sw + (tools.length - 1) * gap, x0 = Math.round((s.ui.W - total) / 2);
  return Object.fromEntries(tools.map((k, i) => [k, [x0 + i * (sw + gap) + 15, s.play.L.trayY + 20]]));
}
async function pickTool(t, k, how = 'mouse') {
  let s = await snap(t.page);
  // regelkortet för en växt som spelaren möter första gången: stäng det (det väljer också växten)
  if (s.menu === 'rules') { await t.page.evaluate(() => window.__gh.G.menus.hide()); await frames(t.page, 2); s = await snap(t.page); }
  if (s.play.tool === k) return;
  const [x, y] = trayPos(s)[k];
  await tapG(t, x, y, how);
  const s2 = await snap(t.page);
  t.check(s2.play.tool === k && !s2.menu, `fröbrickan: «${k}» blev inte vald med ett tryck (vald: ${s2.play.tool}, meny: ${s2.menu})`);
}
const tapCell = async (t, s, i, how = 'mouse') => tapG(t, s.play.xy[i][0] + 12, s.play.xy[i][1] + 12, how);
// ett steg i guiden med ett riktigt tryck: pekar steget på frölådan, märkpinnen eller vattendroppen går det bara vidare
// med ett tryck på just den (grundregel 1c), annars räcker ett tryck var som helst
async function tutStep(t, how = 'mouse') {
  const q = await snap(t.page), at = q.play?.tut?.at;
  if (!q.play?.tut) return q;
  if (at === 'tray') { const [x, y] = trayPos(q)[q.play.kinds[0]]; await tapG(t, x, y, how); }
  else if (at === 'marker') { const [x, y] = trayPos(q).x; await tapG(t, x, y, how); }
  else if (at === 'drop') await tapG(t, hudX(q, 'hint'), q.play.L.top + 12, how);
  else await tapG(t, q.ui.W >> 1, q.ui.H >> 1, how);
  return snap(t.page);
}
async function passTut(t, how = 'mouse') { let q = await snap(t.page); for (let g = 0; q.play?.tut && g < 10; g++) q = await tutStep(t, how); return q; }
// belöningsrutorna som står på kö: tryck på knappen i var och en (ett diplom eller ett kort öppnar samlingarna, som stängs)
async function passRewards(t, how = 'mouse') {
  const out = [];
  for (let k = 0; k < 8; k++) {
    let s = await snap(t.page); if (s.menu !== 'reward') break;
    out.push(s.marg.title + (s.marg.sprite ? ' [' + s.marg.sprite + ']' : ''));
    await step(t.page, 5); await checkRegs(t, 'belöningsrutan');
    let b = await btns(t); t.check(b.length === 1 || b.length === 2, `belöningsrutan har ${b.length} knappar, väntade 1 eller 2 (Fint!, Visa)`);
    await clickBtn(t, b, -1, 'Fint!/Visa', how);
    s = await snap(t.page);
    if (s.menu === 'album') { await step(t.page, 3); await checkRegs(t, 'samlingarna från belöningsrutan'); b = await btns(t); await clickBtn(t, b, 0, 'stäng samlingar', how); }
  }
  return out;
}
const hideOne = (page) => page.evaluate(() => { window.__gh.G.menus.hide(); });
// rullar en lista (ui.scroll) till en andel av sin längd
const scrollTo = async (page, id, f) => { await page.evaluate(([i, fr]) => { const sc = window.__m.ui.ui.getScroll(i); if (sc) sc.y = Math.round(sc.max * fr); }, [id, f]); await frames(page, 3); };
// löser banan med riktiga tryck på fröbrickan och rutorna
async function solveReal(t, how = 'mouse') {
  const s = await snap(t.page);
  for (const k of s.play.kinds) {
    const nu = (await snap(t.page)).play.cells;   // guidens gratistips kan redan ha satt en växt
    const todo = [...s.play.sol].map((c, i) => [c, i]).filter(([c, i]) => c === k && !s.play.given.includes(i) && nu[i] !== k).map(([, i]) => i);
    if (!todo.length) continue;
    await pickTool(t, k, how);
    for (const i of todo) {
      await tapCell(t, s, i, how);
      // guiderna som kommer första gången (pinnarna, det röda märket): bläddra igenom dem med riktiga tryck
      let q = await snap(t.page);
      for (let g = 0; q.play?.tut && g < 8; g++) { if (BILDER && !(t.guides ||= new Set()).has(q.play.tut.key)) await t.page.screenshot({ path: path.join(ROOT, 'shots', `prov-${t.label.replace('/', '-')}-guide_${q.play.tut.key.replace('*', '')}.png`) }); (t.guides ||= new Set()).add(q.play.tut.key); q = await tutStep(t, how); }
    }
  }
  const e = await snap(t.page);
  t.check(e.play.solved, `${e.spec.daily !== undefined ? 'dagens ' + e.spec.daily : e.spec.room + ' ' + (e.spec.index + 1)}: inte löst efter riktiga tryck (rutor ${e.play.cells}, facit ${e.play.sol})`);
  return e;
}
// löser via krokarna (snabbt)
const solveHook = (page, spec) => page.evaluate((sp) => {
  const G = window.__gh.G;
  for (let i = 0; i < 40 && G.menus.open; i++) G.menus.hide();
  if (sp) G.goto('play', sp);
  for (let i = 0; i < 40 && G.menus.open; i++) G.menus.hide();
  const sc = G.scene, P = sc.P, T = sc._t; T.skipTut();
  [...P.sol].forEach((c, i) => { if (c !== '.' && !P.given[i] && T.cells[i] !== c) { T.tool = c; T.tap(i); } });
  return T.solved;
}, spec);
const hideAll = (page) => page.evaluate(() => { const G = window.__gh.G; for (let i = 0; i < 40 && G.menus.open; i++) G.menus.hide(); });

// ---------- del 1 ----------
async function del1(t) {
  const { page } = t;
  let s = await snap(page);
  t.check(s.scene === 'play' && s.spec?.room === 'orangery' && s.spec?.index === 0 && !s.menu, `första start går inte rakt in i Orangeriet 1 (scen ${s.scene})`);
  t.check(s.play?.tut?.n === 4 && s.play.tut.i === 0, 'handledningen i bana 1 visas inte');
  t.check(s.save.hints === 3 && s.save.wins === 0, 'ny sparfil: 3 tips och 0 vinster');
  await checkRegs(t, 'bana 1 handledning');
  // under handledningen planteras ingenting. Steg 1, 3 och 4 förklarar: ett tryck var som helst bläddrar. Steg 2 pekar på
  // frölådan: där går det bara vidare med ett tryck på frölådan (grundregel 1c)
  let q0 = await snap(page);
  await tapCell(t, s, 0, 'mouse'); q0 = await snap(page);
  t.check(q0.play.tut?.i === 1 && q0.play.tut.at === 'tray' && q0.play.cells === s.play.cells, `handledningen: tryck 1 bläddrade inte ett steg (steg ${q0.play.tut?.i}, rutor ${q0.play.cells})`);
  await tapCell(t, s, 0, 'touch'); await tapG(t, s.ui.W >> 1, s.play.L.top + 60, 'mouse'); q0 = await snap(page);
  t.check(q0.play.tut?.i === 1 && q0.play.cells === s.play.cells && !q0.menu, `handledningen: steget som pekar på frölådan gick vidare med ett tryck bredvid (steg ${q0.play.tut?.i}, rutor ${q0.play.cells})`);
  await checkRegs(t, 'bana 1 handledning frölådan');
  q0 = await tutStep(t, 'touch');
  t.check(q0.play.tut?.i === 2 && q0.play.tool === 'S' && !q0.menu && q0.play.cells === s.play.cells, `handledningen: trycket på frölådan gick inte vidare (steg ${q0.play.tut?.i}, verktyg ${q0.play.tool}, meny ${q0.menu})`);
  for (let k = 2; k < 4; k++) { await tapCell(t, s, 0, k % 2 ? 'touch' : 'mouse'); const q = await snap(page); t.check((q.play.tut?.i ?? 4) === k + 1 && q.play.cells === s.play.cells, `handledningen: tryck ${k + 1} bläddrade inte ett steg (steg ${q.play.tut?.i}, rutor ${q.play.cells})`); }
  s = await snap(page);
  t.check(!s.play.tut && s.save.tut['orangery:0'] === 1, 'handledningen stängs inte efter fyra steg');
  await checkRegs(t, 'bana 1');
  await solveReal(t, 'mouse');
  t.check(await stepUntilMenu(page, 'win'), 'bana 1: vinstpanelen kom inte');
  await step(page, 12);
  s = await snap(page);
  // första rabatten: inga pinnar sätts av sig själva, så guiden om dem kommer först på en senare bana
  t.check(!t.guides?.has('*marks') && !s.save.tut['*marks'], `guiden om pinnarna visades redan i bana 1 (${[...(t.guides || [])]}, ${JSON.stringify(s.save.tut)})`);
  t.check(s.save.stars.orangery?.[0] === 3 && s.save.wins === 1 && s.save.cur === null && s.marg?.stars === 3 && s.save.growth === 3, `bana 1: fel resultat (stjärnor ${s.save.stars.orangery}, vinster ${s.save.wins}, tillväxt ${s.save.growth})`);
  await checkRegs(t, 'vinstpanelen');
  let b = await btns(t);
  t.check(b.length === 3, `vinstpanelen efter bana 1 har ${b.length} knappar, väntade 3 (nytt i växthuset, tillbaka, nästa)`);
  await clickBtn(t, b, -1, 'Nästa bana');
  // första vinsten ger diplomet «Första blomman» (2 tips): rutan kommer efter vinstpanelen
  t.eq(await passRewards(t), ['Första blomman'], 'efter första vinsten: diplomrutan');
  s = await snap(page);
  t.check(s.save.dip?.first_bloom === 1 && s.save.hints === 5, `diplomet «Första blomman» ska ge 2 tips (tips ${s.save.hints}, diplom ${JSON.stringify(s.save.dip)})`);
  t.check(s.scene === 'play' && s.spec?.index === 1 && !s.menu && s.play?.tut?.n === 2, `«Nästa bana» gick inte till bana 2 med handledning (scen ${s.scene}, bana ${s.spec?.index}, meny ${s.menu})`);
  // bana 2: steget om märkpinnen går vidare med ett tryck på märkpinnen, steget om vattendroppen med ett tryck på droppen
  // (det tipset är gratis: inga tips dras och stjärnorna sänks inte)
  await tapG(t, s.ui.W >> 1, s.ui.H >> 1, 'touch');
  t.check((await snap(page)).play.tut?.i === 0, 'bana 2: steget om märkpinnen gick vidare med ett tryck bredvid');
  s = await tutStep(t, 'touch');
  t.check(s.play.tut?.i === 1 && s.play.tut.at === 'drop' && s.play.tool === 'x', `bana 2: trycket på märkpinnen gick inte vidare (steg ${s.play.tut?.i}, verktyg ${s.play.tool})`);
  s = await tutStep(t, 'touch');
  t.check(!s.play.tut && s.save.tut['orangery:1'] === 1, 'bana 2: handledningen stängs inte med ett tryck på vattendroppen');
  t.check(s.save.hints === 5 && s.play.hintsUsed === 0 && s.play.tool !== 'x' && [...s.play.cells].some((c, i) => c !== '.' && !s.play.given.includes(i)), `bana 2: guidens tips ska vara gratis och visa en ruta (tips ${s.save.hints}, använda ${s.play.hintsUsed}, verktyg ${s.play.tool}, rutor ${s.play.cells})`);
  await solveReal(t, 'touch');
  t.check(await stepUntilMenu(page, 'win'), 'bana 2: vinstpanelen kom inte');
  await step(page, 12);
  t.check((await snap(page)).save.stars.orangery?.[1] === 3, 'bana 2: guidens gratistips sänkte stjärnorna');
  b = await btns(t);
  await clickBtn(t, b, -1, 'Nästa bana', 'touch');
  s = await snap(page);
  t.check(s.menu === 'notis' && s.scene === 'play' && s.spec?.index === 2, `efter andra vinsten ska notisfrågan komma (meny ${s.menu}, bana ${s.spec?.index})`);
  await checkRegs(t, 'notisfrågan');
  b = await btns(t);
  t.check(b.length === 2, `notisfrågan har ${b.length} knappar`);
  await clickBtn(t, b, 1, 'Ja tack');
  await page.waitForFunction(() => !window.__m.notify.canAsk());
  s = await snap(page);
  t.check(!s.menu && (await page.evaluate(() => window.__m.notify.notisOn())), 'notisfrågan: «Ja tack» slog inte på notiserna');
  await solveReal(t, 'mouse');
  t.check(await stepUntilMenu(page, 'win'), 'bana 3: vinstpanelen kom inte');
  await step(page, 12);
  s = await snap(page);
  t.eq(s.save.stars.orangery, [3, 3, 3], 'stjärnorna efter tre banor');
  t.check(s.save.wins === 3 && s.save.growth === 9, `tre vinster ger tillväxt 9 (fick ${s.save.growth})`);
  b = await btns(t);
  await clickBtn(t, b, -2, 'tillbaka till kartan');
  s = await snap(page);
  t.check(s.scene === 'map' && !s.menu, `vinstpanelens tillbakaknapp går inte till kartan (scen ${s.scene}, meny ${s.menu})`);
  await checkRegs(t, 'kartan');
  // kartan: bana 7 är låst (tre lösta → 1–6 öppna), bana 4 går att välja
  b = (await btns(t)).filter(isLevel);
  t.check(b.length >= 10, `kartan visar bara ${b.length} banknappar`);
  await clickBtn(t, b, 6, 'bana 7 (låst)');
  t.check((await snap(page)).scene === 'map', 'en låst bana gick att öppna från kartan');
  await clickBtn(t, b, 3, 'bana 4');
  s = await snap(page);
  t.check(s.scene === 'play' && s.spec?.index === 3, 'bana 4 gick inte att öppna från kartan');
}

// ---------- del 2 ----------
async function del2(t) {
  const { page } = t;
  await page.evaluate(() => { const G = window.__gh.G; for (let i = 0; i < 40 && G.menus.open; i++) G.menus.hide(); window.__gh.save.tut['*marks'] = 1; delete window.__gh.save.tut['*err']; window.__gh.save.hints = 3; window.__gh.save.hintT = 0; G.goto('play', { room: 'orangery', index: 3 }); });
  await frames(page, 2);
  let s = await snap(page);
  const P = s.play, n = P.w * P.h, start = P.cells;
  const nb8 = (i) => { const o = []; for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { const x = (i % P.w) + dx, y = ((i / P.w) | 0) + dy; if ((dx || dy) && x >= 0 && y >= 0 && x < P.w && y < P.h) o.push(y * P.w + x); } return o; };
  // två solrosor intill varandra
  let a = -1, c = -1;
  for (let i = 0; i < n && a < 0; i++) if (P.t[i] === 's') { const j = nb8(i).find((q) => P.t[q] === 's'); if (j !== undefined) { a = i; c = j; } }
  await pickTool(t, 'S');
  await tapCell(t, s, a); await tapCell(t, s, c);
  s = await snap(page);
  t.check(s.play.cells[a] === 'S' && s.play.cells[c] === 'S', 'två solrosor intill varandra gick inte att sätta');
  t.check(s.play.bad.includes(a) && s.play.bad.includes(c), `två solrosor intill varandra markeras inte som fel (${s.play.bad})`);
  t.check(!s.play.solved, 'banan räknas som löst med ett regelbrott');
  // första regelbrottet: fru Fernsby förklarar det röda märket (tre bubblor), och inget planteras under tiden
  t.check(s.play.tut?.key === '*err' && s.play.tut.n === 3 && s.play.tut.i === 0, `guiden om det röda märket visades inte (${JSON.stringify(s.play.tut)})`);
  if (BILDER) await page.screenshot({ path: path.join(ROOT, 'shots', `prov-${t.label.replace('/', '-')}-guide_rött_märke.png`) });
  for (let k = 0; k < 3 && s.play.tut; k++) { const q = await tutStep(t, k % 2 ? 'touch' : 'mouse'); t.check(q.play.cells === s.play.cells, 'ett tryck under guiden ändrade rabatten'); s = q; }
  t.check(!s.play.tut && s.save.tut['*err'] === 1, 'guiden om det röda märket stängs inte efter tre tryck');
  t.check(s.save.cur?.key === 'orangery:3' && s.save.cur.cells === s.play.cells, 'pågående bana sparas inte i save.cur');
  await step(page, 8); await checkRegs(t, 'fel i banan');
  // ångra, två gånger, och en gång för mycket
  await hud(t, 'undo'); s = await snap(page);
  t.check(s.play.cells[c] !== 'S' && s.play.cells[a] === 'S' && !s.play.bad.length, 'ångra tog inte bort den senaste solrosen');
  await hud(t, 'undo'); s = await snap(page);
  t.check(s.play.cells === start, `ångra två gånger ger inte startläget (${s.play.cells})`);
  await hud(t, 'undo'); t.check((await snap(page)).play.cells === start, 'ångra utan historik ändrade något');
  // sol/skugga: en solros får inte stå i skugga
  const shade = [...P.t].findIndex((ch) => ch === 'h');
  if (shade >= 0) { await tapCell(t, s, shade); t.check((await snap(page)).play.cells[shade] === '.', 'en solros gick att sätta i skugga'); }
  // spaden
  await page.evaluate(() => { window.__gh.save.autoPinne = false; });
  await tapCell(t, s, a);
  await pickTool(t, 'e'); await tapCell(t, s, a);
  t.check((await snap(page)).play.cells === start, 'spaden tog inte bort solrosen');
  // märkpinnen: tryck, tryck igen, dra över tre rutor
  await pickTool(t, 'x'); await tapCell(t, s, a);
  t.check((await snap(page)).play.cells[a] === 'x', 'märkpinnen satte inget märke');
  await tapCell(t, s, a);
  t.check((await snap(page)).play.cells === start, 'ett andra tryck med märkpinnen tog inte bort märket');
  let run = -1;
  for (let i = 0; i + 2 < n && run < 0; i++) if ((i % P.w) + 2 < P.w && [i, i + 1, i + 2].every((q) => P.t[q] === 's' || P.t[q] === 'h')) run = i;
  const drag = async () => { const pts = []; for (const q of [run, run + 1, run + 2]) pts.push(await toScreen(page, s.play.xy[q][0] + 12, s.play.xy[q][1] + 12)); await page.mouse.move(...pts[0]); await page.mouse.down(); await frames(page, 2); for (const p of pts.slice(1)) { await page.mouse.move(...p, { steps: 4 }); await frames(page, 1); } await page.mouse.up(); await frames(page, 2); };
  await drag();
  let q = await snap(page);
  t.check([run, run + 1, run + 2].every((i) => q.play.cells[i] === 'x'), `att dra med märkpinnen märkte inte tre rutor (${q.play.cells})`);
  await drag();
  t.check((await snap(page)).play.cells === start, 'att dra en gång till tog inte bort märkena');
  // automatisk kryssning av en färdig rad
  await page.evaluate(() => { window.__gh.save.autoPinne = true; });
  const row1 = P.rows.findIndex((v, y) => v === 1 && [...P.sol.slice(y * P.w, y * P.w + P.w)].some((ch) => ch === 'S'));
  if (t.check(row1 >= 0, 'bana 4 har ingen rad med en enda växt (provet behöver en)')) {
    const i = row1 * P.w + P.sol.slice(row1 * P.w, row1 * P.w + P.w).indexOf('S');
    await pickTool(t, 'S'); await tapCell(t, s, i);
    q = await snap(page);
    const rest = [...Array(P.w).keys()].map((x) => row1 * P.w + x).filter((j) => j !== i);
    t.check(rest.every((j) => q.play.cells[j] === 'x'), `en färdig rad kryssas inte automatiskt (${q.play.cells})`);
    await hud(t, 'undo');
    t.check((await snap(page)).play.cells === start, 'ångra tog inte bort de automatiska kryssen');
    await page.evaluate(() => { window.__gh.save.autoPinne = false; });
    await tapCell(t, s, i);
    q = await snap(page);
    t.check(rest.every((j) => q.play.cells[j] === '.'), 'kryssningen går inte att stänga av');
    await page.evaluate(() => { window.__gh.save.autoPinne = true; window.__gh.G.scene.restart(); });
  }
  // fröna tar slut: alla solrosor utom en rätt, en fel → den sista går inte att sätta, och banan är inte löst
  const solI = [...P.sol].map((ch, i) => (ch === 'S' ? i : -1)).filter((i) => i >= 0), last = solI[solI.length - 1];
  const wrong = await page.evaluate(([list, lastI]) => {
    const sc = window.__gh.G.scene, T = sc._t, PP = sc.P; T.tool = 'S';
    for (const i of list) if (i !== lastI) T.tap(i);
    for (let i = 0; i < PP.sol.length; i++) { if (PP.sol[i] !== '.' || PP.t[i] !== 's') continue; const before = T.cells.join(''); T.tap(i); if (T.cells.join('') !== before && T.cells[i] === 'S') return i; }
    return -1;
  }, [solI, last]);
  if (t.check(wrong >= 0, 'provet hittade ingen ruta för en felställd solros')) {
    await pickTool(t, 'S'); await tapCell(t, s, last);
    q = await snap(page);
    t.check(q.play.cells[last] !== 'S' && !q.play.solved, 'en solros gick att sätta fast fröna var slut');
    // tips: pekar ut felet, kostar ett tips, startar väntetiden
    const mism = (cells) => [...cells].filter((ch, i) => (ch === 'x' ? '.' : ch) !== P.sol[i]).length;
    const m0 = mism(q.play.cells);
    await hud(t, 'hint'); q = await snap(page);
    t.check(q.save.hints === 2 && q.save.hintT > 0 && q.play.hintsUsed === 1, `tipset drog inte ett tips eller startade inte väntetiden (tips ${q.save.hints}, hintT ${q.save.hintT})`);
    t.check(mism(q.play.cells) === m0 - 1, `tipset rättade inte en felställd ruta (${q.play.cells})`);
    const w = await page.evaluate(() => window.__m.state.hintWait());
    t.check(w > 29 * 60000 && w <= 30 * 60000, `väntetiden för nästa tips är ${Math.round(w / 1000)} s, väntade strax under 30 min`);
    await page.evaluate(() => window.__gh.G.scene.restart());   // annars löser två tips till hela banan
    await hud(t, 'hint'); await hud(t, 'hint'); q = await snap(page);
    t.check(mism(q.play.cells) === solI.length - 2 && [...q.play.cells].every((ch, i) => ch !== 'S' || P.sol[i] === 'S'), `två tips på en tom rabatt ska ge två rätta solrosor (${q.play.cells})`);
    t.check(q.save.hints === 0 && q.play.hintsUsed === 3 && !q.menu, `tre tips ska ge 0 kvar (fick ${q.save.hints})`);
    const before = q.play.cells;
    await hud(t, 'hint'); q = await snap(page);
    t.check(q.menu === 'nohints' && q.play.cells === before && q.save.hints === 0, `utan tips ska rutan «Tipsen är slut» komma (meny ${q.menu})`);
    await checkRegs(t, 'tipsen är slut');
    let b = await btns(t);
    t.check(b.length === 2, `«Tipsen är slut» har ${b.length} knappar, väntade 2 (inget erbjudande före 15 vinster)`);
    await clickBtn(t, b, -1, 'Okej');
    t.check(!(await snap(page)).menu, '«Okej» stängde inte rutan');
    // väntetiden: 31 minuter ger ett tips, tre timmar till ger fullt (aldrig fler än tre)
    await page.evaluate(() => window.__addOff(31 * 60000)); await step(page, 2);
    t.check((await snap(page)).save.hints === 1, 'efter 31 minuter ska det finnas 1 tips');
    await page.evaluate(() => window.__addOff(3 * 3600000)); await step(page, 2);
    q = await snap(page);
    t.check(q.save.hints === 3 && q.save.hintT === 0, `efter tre timmar till ska tipsen vara 3 och klockan nollad (fick ${q.save.hints}, ${q.save.hintT})`);
  }
  // lös med tre använda tips → 1 stjärna; lös om utan tips → 3 stjärnor, +2 tillväxt
  const g0 = (await snap(page)).save.growth;
  await page.evaluate(() => window.__gh.G.scene.restart());
  await solveReal(t);
  t.check(await stepUntilMenu(page, 'win'), 'bana 4: vinstpanelen kom inte');
  q = await snap(page);
  t.check(q.save.stars.orangery[3] === 1 && q.save.growth === g0 + 1 && q.marg.stars === 1, `tre tips ska ge 1 stjärna (fick ${q.save.stars.orangery[3]}, tillväxt +${q.save.growth - g0})`);
  await solveHook(page, { room: 'orangery', index: 3 });
  t.check(await stepUntilMenu(page, 'win'), 'bana 4 igen: vinstpanelen kom inte');
  q = await snap(page);
  t.check(q.save.stars.orangery[3] === 3 && q.save.growth === g0 + 3 && q.save.wins === 5, `omspelning utan tips ska ge 3 stjärnor och +2 tillväxt (fick ${q.save.stars.orangery[3]}, +${q.save.growth - g0}, vinster ${q.save.wins})`);
  await hideAll(page);
}

// ---------- del 6 ----------
async function del6(t) {
  const { page } = t;
  await startBtn(t, 'spela');
  let s = await snap(page);
  const key = s.spec ? s.spec.room + ':' + s.spec.index : null;
  t.check(s.scene === 'play' && s.spec?.room === 'orangery' && s.spec.index === 4, `«Spela» öppnar inte nästa olösta bana (fick ${key})`);
  if (s.play.tut) await page.evaluate(() => window.__gh.G.scene._t.skipTut());
  const todo = [...s.play.sol].map((c, i) => [c, i]).filter(([c, i]) => c !== '.' && !s.play.given.includes(i)).slice(0, 2);
  for (const [c, i] of todo) { await pickTool(t, c); await tapCell(t, s, i); }
  const free = [...s.play.sol].findIndex((c, i) => c === '.' && (s.play.t[i] === 's' || s.play.t[i] === 'h'));
  await pickTool(t, 'x'); const cur0 = (await snap(page)).play.cells;
  if (cur0[free] === '.') await tapCell(t, s, free);
  await hud(t, 'hint');
  const before = await snap(page);
  t.check(before.save.cur?.key === key && before.play.cells !== s.play.cells, 'läget i banan sparas inte');
  await page.reload(); await ready(page);
  s = await snap(page);
  t.check(s.scene === 'start' && s.save.cur?.key === key && s.save.cur.cells === before.play.cells, `efter omladdning: startskärmen och den sparade banan (scen ${s.scene}, cur ${JSON.stringify(s.save.cur)})`);
  await checkRegs(t, 'startskärmen');
  await startBtn(t, 'spela', 'touch');
  s = await snap(page);
  t.check(s.scene === 'play' && s.spec?.index === 4 && s.play.cells === before.play.cells && s.play.hintsUsed === before.play.hintsUsed, `«Spela» fortsätter inte med samma läge (rutor ${s.play?.cells}, väntade ${before.play.cells}; tips ${s.play?.hintsUsed})`);
  // att titta in i en annan bana får inte ta bort det sparade läget
  await page.evaluate(() => { const G = window.__gh.G; G.goto('play', { room: 'orangery', index: 1 }); });
  await frames(page, 2);
  await page.evaluate(() => { window.__gh.G.goto('start'); });
  s = await snap(page);
  t.check(s.save.cur?.key === key && s.save.cur.cells === before.play.cells, `den pågående banan försvann när en annan bana öppnades utan att röras (cur ${JSON.stringify(s.save.cur)})`);
  await solveHook(page, { room: 'orangery', index: 4 });
  t.check(await stepUntilMenu(page, 'win'), 'bana 5: vinstpanelen kom inte');
  s = await snap(page);
  t.check(s.save.stars.orangery[4] === 2 && s.save.cur === null, `bana 5 med ett tips ska ge 2 stjärnor och nollställa save.cur (fick ${s.save.stars.orangery[4]})`);
  await hideAll(page);
}

// ---------- del 4 (det lilla växthuset i början) ----------
async function houseExpect(page) {
  return page.evaluate(() => { const m = window.__m, items = m.house.allItems(); return { items: items.map((it) => ({ key: it.key, room: it.room.id, th: it.th, open: m.house.roomOpen(it.room) })), growth: m.state.save.growth, placed: Object.keys(m.state.save.placed || {}), pending: m.house.pendingItems(), next: m.house.nextUnlock()?.item.key || null, open: Object.fromEntries(m.state.ROOMS.map((r) => [r.id, m.house.roomOpen(r)])) }; });
}
// stegar fram tills inget mer ställs ut i rummet; → hur många som kom, och kontroll att de kom en i taget
async function watchDrops(t, where) {
  const r = await t.page.evaluate(() => {
    const save = window.__gh.save, n = () => Object.keys(save.placed || {}).length; let last = n(), gaps = [], since = 0, idle = 0, multi = 0, got = 0;
    for (let k = 0; k < 600 && idle < 25; k++) { window.__step(1, 100); since++; const c = n(); if (c > last) { if (c - last > 1) multi++; got += c - last; gaps.push(since); since = 0; idle = 0; last = c; } else idle++; }
    return { got, gaps, multi };
  });
  t.check(r.multi === 0, `${where}: flera föremål ställdes ut i samma bildruta`);
  t.check(r.gaps.slice(1).every((g) => g >= 9), `${where}: föremålen ställs inte ut ett i taget med paus emellan (${r.gaps})`);
  return r.got;
}
async function del4a(t) {
  const { page } = t;
  const e0 = await houseExpect(page);
  e0.items.forEach((it, g) => t.check(it.th === threshold(g), `föremål ${g} (${it.key}) har tröskeln ${it.th}, väntade ${threshold(g)}`));
  const due = e0.items.filter((it) => it.open && it.th <= e0.growth && !e0.placed.includes(it.key));
  t.check(e0.pending === due.length && due.length >= 3, `väntande föremål: ${e0.pending}, väntade ${due.length} (tillväxt ${e0.growth})`);
  await startBtn(t, 'hus');
  let s = await snap(page);
  t.check(s.scene === 'house', 'växthusknappen på startskärmen öppnar inte växthuset');
  const got = await watchDrops(t, 'växthuset');
  const e1 = await houseExpect(page);
  t.check(got === due.length && e1.pending === 0, `växthuset ställde ut ${got} föremål, väntade ${due.length}`);
  t.eq(e1.placed.sort(), due.map((it) => it.key).sort(), 'rätt föremål står i växthuset');
  const nx = e0.items.find((it) => it.open && it.th > e0.growth);
  t.check(e1.next === (nx?.key || null), `nästa föremål är ${e1.next}, väntade ${nx?.key}`);
  await checkRegs(t, 'växthuset');
  // tryck på sakerna i rummet
  let b = (await btns(t)).filter((r) => !isRound(r) && r.y >= s.ui.safeT + 56 && r.y + r.h <= s.ui.safeT + 252);
  for (const r of b.slice(0, 6)) await tapG(t, r.px, r.py);
  // byt rum: Dammrummet är låst (under 60 stjärnor), inget ställs ut där
  const arrows = async () => (await btns(t)).filter((r) => isRound(r) && r.y > s.ui.safeT + 40 && (r.x <= 2 || r.x + r.w >= s.ui.W - 2));
  let ar = await arrows();
  t.check(ar.length === 1, `orangeriet ska bara ha pilen till höger (fick ${ar.length} pilar)`);
  await clickBtn(t, ar, -1, 'pil höger');
  t.check((await snap(page)).save.lastRoom === 'pond', 'pilen byter inte till Dammrummet');
  await step(page, 30);
  const e2 = await houseExpect(page);
  t.check(!e2.open.pond && e2.placed.length === e1.placed.length, 'ett låst rum ställde ut föremål');
  await checkRegs(t, 'låst rum i växthuset');
  for (const want of ['orchid', 'cactus']) { ar = await arrows(); await clickBtn(t, ar, -1, 'pil höger'); await step(page, 12); t.check((await snap(page)).save.lastRoom === want, `pilen byter inte till ${want}`); }
  ar = await arrows();
  t.check(ar.length === 1, 'sista rummet ska bara ha pilen till vänster');
  for (let k = 0; k < 3; k++) { ar = await arrows(); await clickBtn(t, ar, 0, 'pil vänster'); await step(page, 5); }
  t.check((await snap(page)).save.lastRoom === 'orangery', 'pilen till vänster går inte tillbaka till orangeriet');
  // rubrikradens knappar: spela (till kartan) och tillbaka
  b = (await btns(t)).filter((r) => isRound(r) && r.y < s.ui.safeT + 40);
  await clickBtn(t, b, -1, 'till kartan');
  t.check((await snap(page)).scene === 'map', 'växthusets knapp till kartan fungerar inte');
  b = await btns(t);
  await clickBtn(t, b, 0, 'tillbaka');
  t.check((await snap(page)).scene === 'start', 'kartans tillbakaknapp går inte till startskärmen');
}

// ---------- del 5 ----------
async function claimGift(t, how = 'mouse') {
  const { page } = t;
  await startBtn(t, 'gava', how);
  let s = await snap(page);
  t.check(s.menu === 'gift', 'gåvoknappen öppnar inte dagens gåva');
  await step(page, 3);
  let b = await btns(t);
  t.check(b.length === 2, `dagens gåva har ${b.length} knappar, väntade 2 (stäng, ta emot)`);
  await clickBtn(t, b, -1, 'Ta emot', how);
  b = await btns(t);
  t.check(b.length === 1, 'knappen «Ta emot» finns kvar efter att gåvan är hämtad');
  const again = await page.evaluate(() => window.__m.gavor.claim());
  t.check(again === null, 'gåvan gick att hämta två gånger samma dag');
  await clickBtn(t, b, 0, 'stäng');
  // belöningsrutorna som köats; diplomen (1.2) redovisas för sig
  const alla = await passRewards(t, how), dipNamn = await page.evaluate(() => window.__m.diplom.DIPLOM.map((d) => d.name));
  const rewards = alla.filter((x) => !dipNamn.includes(x)), diplom = alla.filter((x) => dipNamn.includes(x));
  s = await snap(page);
  t.check(!s.menu, 'en ruta ligger kvar efter gåvan');
  const g = await page.evaluate(() => ({ ...window.__m.gavor.gv }));
  return { rewards, diplom, gv: g, save: s.save, tips: s.save.hints - s.bonus };
}
async function newDay(t, days = 1) { await t.page.evaluate((d) => window.__addOff(d * 864e5), days); await t.page.reload(); await ready(t.page); }
async function del5(t) {
  const { page } = t;
  const day0 = await page.evaluate(() => window.__m.state.dayNo());
  await page.evaluate(() => { const st = window.__m.state; st.save.hints = 3; st.save.hintT = 0; st.persist(); });
  let s = await snap(page), hints = s.save.hints - s.bonus, growth = s.save.growth;   // tipsen räknas utan dem som diplom och herbariekort ger
  t.check(await page.evaluate(() => window.__m.gavor.giftReady() && window.__m.gavor.streakNow() === 0), 'ny spelare: gåvan ska vänta och sviten vara 0');
  // dag 1–8
  const plan = [
    { streak: 1, h: 1 }, { streak: 2, g: 3 }, { streak: 3, h: 3, rw: ['3 dagar i rad!'] }, { streak: 4, g: 5 }, { streak: 5, rare: 4, rw: ['En sällsynt kruka! [rare_4]'] }, { streak: 6, h: 2 },
    { streak: 7, h: 3, g: 10, rare: 1, freeze: 2, rw: ['7 dagar i rad!', 'En sällsynt kruka! [rare_1]'] }, { streak: 8, h: 1 },
  ];
  for (let d = 0; d < plan.length; d++) {
    if (d) await newDay(t);
    const p = plan[d], r = await claimGift(t, d % 2 ? 'touch' : 'mouse');
    hints += p.h || 0; growth += p.g || 0;
    t.check(r.gv.streak === p.streak && r.gv.ix === (d + 1) % 7, `gåvan dag ${d + 1}: svit ${r.gv.streak} och kort ${r.gv.ix}, väntade ${p.streak} och ${(d + 1) % 7}`);
    t.check(r.tips === hints && r.save.growth === growth, `gåvan dag ${d + 1}: tips ${r.tips} och tillväxt ${r.save.growth}, väntade ${hints} och ${growth}`);
    if (p.rare) t.check(r.save.rare.includes(p.rare), `gåvan dag ${d + 1}: den sällsynta krukan ${p.rare} saknas`);
    if (p.freeze) t.check(r.gv.freeze === p.freeze, `gåvan dag ${d + 1}: frysskydd ${r.gv.freeze}, väntade ${p.freeze}`);
    t.eq(r.rewards, p.rw || [], `gåvan dag ${d + 1}: belöningsrutorna`);
    // sju dagar i rad ger diplomet «En vecka i växthuset» (och två tips, som räknas bort ovan)
    t.eq(r.diplom, d === 6 ? ['En vecka i växthuset'] : [], `gåvan dag ${d + 1}: diplomrutorna`);
    if (d === 6) t.check(r.save.dip?.streak_7 === 1, `diplomet för sju dagar saknas (${JSON.stringify(r.save.dip)})`);
    if (d === 0) {
      // dagens rabatt är låst tills fem banor är lösta (en ny spelare kan inte växterna)
      const w0 = await page.evaluate(() => { const sv = window.__gh.save, w = sv.wins | 0; sv.wins = 2; return w; });
      await startBtn(t, 'dagens'); s = await snap(page);
      t.check(s.scene === 'start', `dagens rabatt gick att öppna med två lösta banor (scen ${s.scene})`);
      await page.evaluate((w) => { window.__gh.save.wins = Math.max(5, w); }, w0);
      // dagens rabatt, löst med riktiga tryck
      await startBtn(t, 'dagens');
      s = await snap(page);
      await page.evaluate((w) => { window.__gh.save.wins = w; }, w0);   // resten av provet räknar med det gamla antalet
      t.check(s.scene === 'play' && s.spec?.daily === day0 && day0 === 13, `«Dagens rabatt» öppnar inte dagens bana (dag ${s.spec?.daily}, väntade ${day0})`);
      await checkRegs(t, 'dagens rabatt');
      await solveReal(t);
      t.check(await stepUntilMenu(page, 'win'), 'dagens rabatt: vinstpanelen kom inte');
      await step(page, 12);
      s = await snap(page); growth += 3;
      t.check(s.save.daily[day0]?.stars === 3 && s.marg.daily && s.save.growth === growth, `dagens rabatt sparas inte som löst (${JSON.stringify(s.save.daily)})`);
      t.check(await page.evaluate(() => !!window.__m.state.dailyDone()), 'dailyDone är inte sann efter dagens rabatt');
      t.check(t.srv.includes('/dagens'), 'dagens resultat skickades inte till servern');
      await checkRegs(t, 'vinstpanelen dagens');
      let b = await btns(t);
      const nb = b.length;
      t.check(nb === 3 || nb === 4, `vinstpanelen för dagens har ${nb} knappar`);
      await clickBtn(t, b, nb - 3, 'Dela');
      await page.waitForFunction(() => !!window.__gh.shared);
      const sh = await page.evaluate(() => window.__gh.shared);
      t.check(sh.endsWith('\nhttps://apps.apple.com/app/id6846836410'), `delningen slutar inte med App Store-länken: ${sh}`);
      t.check(sh.includes('#' + (day0 + 1)) && sh.includes('⭐⭐⭐') && sh.split('\n').slice(2, -1).every((l) => /^(🟨|🟦|💧|🪵|🪨)+$/u.test(l)) && sh.split('\n').length === 3 + s.play.h, `delningstexten är fel: ${sh}`);
      b = await btns(t);
      await clickBtn(t, b, nb - 2, 'Vänner');
      s = await snap(page);
      t.check(s.menu === 'friends', 'vinstpanelens «Vänner» öppnar inte vänlistan');
      b = await btns(t); await clickBtn(t, b, 0, 'stäng vänner');
      await passRewards(t);   // «Snabba fingrar», om dagens gick på under en minut
      s = await snap(page);
      t.check(s.menu === 'win' || s.scene !== 'play', `efter «Vänner» i vinstpanelen står man kvar på den lösta banan utan ruta (scen ${s.scene}, meny ${s.menu})`);
      t.check(s.scene === 'start' && !s.menu, `efter vänlistan ska startskärmen visas (scen ${s.scene}, meny ${s.menu})`);
      // «Klar» provas på samma bana en gång till (resultatet får inte bli sämre eller räknas dubbelt)
      await solveHook(page, { daily: day0 });
      t.check(await stepUntilMenu(page, 'win'), 'dagens rabatt igen: vinstpanelen kom inte');
      await step(page, 12);
      b = await btns(t); await clickBtn(t, b, -1, 'Klar');
      s = await snap(page);
      t.check(s.scene === 'start' && !s.menu && s.save.growth === growth && s.save.daily[day0].stars === 3, `«Klar» går inte till startskärmen (scen ${s.scene}, meny ${s.menu}, tillväxt ${s.save.growth}/${growth})`);
    }
    if (d === 1) {
      const nd = await page.evaluate(() => ({ no: window.__m.state.dayNo(), done: window.__m.state.dailyDone(), a: window.__m.banor.DAGENS[window.__m.state.dayNo() % window.__m.banor.DAGENS.length], b: window.__m.banor.DAGENS[(window.__m.state.dayNo() - 1) % window.__m.banor.DAGENS.length] }));
      t.check(nd.no === day0 + 1 && nd.done === null && nd.a !== nd.b, 'nästa dag ska ha en ny, olöst dagens rabatt');
    }
    if (d === 3) {
      // betygsfrågan: tre stjärnor på dagens, minst tre speldagar → en gång
      await solveHook(page, { daily: day0 + 3 });
      t.check(await stepUntilMenu(page, 'win'), 'dagens rabatt dag 4: vinstpanelen kom inte');
      await step(page, 12); growth += 3;
      const b = await btns(t); await clickBtn(t, b, -1, 'Klar');
      await passRewards(t);   // belöningarna visas innan scenen byts, och betygsfrågan kommer efter dem
      await page.waitForFunction(() => window.__rated === 1, null, { timeout: 5000 }).catch(() => {});
      t.check((await page.evaluate(() => window.__rated)) === 1, 'betygsfrågan ställdes inte efter dagens rabatt med tre stjärnor på fjärde speldagen');
    }
  }
  // en missad dag: frysskyddet räddar sviten
  await newDay(t, 2);
  t.check((await page.evaluate(() => window.__m.gavor.streakNow())) === 8, 'sviten ska stå kvar (8) efter en missad dag med frysskydd');
  let r = await claimGift(t); growth += 3;
  t.check(r.gv.streak === 9 && r.gv.freeze === 1, `en missad dag: svit ${r.gv.streak} och frysskydd ${r.gv.freeze}, väntade 9 och 1`);
  t.eq(r.rewards, ['Frysskyddet räddade sviten'], 'en missad dag: belöningsrutan');
  // två missade dagar med ett frysskydd: sviten bryts
  await newDay(t, 3);
  t.check((await page.evaluate(() => window.__m.gavor.streakNow())) === 0, 'sviten ska vara bruten efter två missade dagar');
  r = await claimGift(t); hints += 1;
  t.check(r.gv.streak === 1 && r.gv.freeze === 1 && r.gv.best === 9, `två missade dagar: svit ${r.gv.streak}, frysskydd ${r.gv.freeze}, bäst ${r.gv.best}; väntade 1, 1, 9`);
  t.eq(r.rewards, [], 'bruten svit: inga belöningsrutor');
  t.check(r.tips === hints && r.save.growth === growth, `efter gåvorna: tips ${r.tips} och tillväxt ${r.save.growth}, väntade ${hints} och ${growth}`);
  // notisplanen: högst två per dag, inget mellan 21 och 08
  const pl = await page.evaluate(() => window.__m.notify._notis.plan().map((x) => ({ h: new Date(x.t).getHours(), d: new Date(x.t).toDateString(), body: x.body })));
  t.check(pl.length >= 3 && pl.every((x) => x.h >= 8 && x.h < 21 && x.body), `notisplanen är fel: ${JSON.stringify(pl)}`);
  const perDay = {}; pl.forEach((x) => { perDay[x.d] = (perDay[x.d] || 0) + 1; });
  t.check(Object.values(perDay).every((v) => v <= 2), 'notisplanen har fler än två notiser samma dag');
}

// ---------- del 7 ----------
async function sweepMenus(t, lang) {
  const { page } = t;
  for (const [nm, a] of [['shop', null], ['shop', 'can'], ['offer', null], ['album', 0], ['album', 1], ['album', 2], ['event', null], ['lang', null], ['gift', null], ['settings', null], ['more', null], ['friends', null], ['nohints', null], ['confirm', null], ['notis', null], ['pause', null], ['reward', { icon: 'key', title: 'Nytt rum: Dammrummet', text: 'En ny växt väntar där inne.' }]]) {
    await page.evaluate(([n, x]) => { const G = window.__gh.G; for (let i = 0; i < 40 && G.menus.open; i++) G.menus.hide(); G.menus.show(n, x); window.__step(6, 100); }, [nm, a]);
    await checkRegs(t, `${lang} ${nm}${a !== null && typeof a !== 'object' ? ' ' + a : ''}`);
  }
  await hideAll(page);
}
async function del7(t) {
  const { page } = t;
  // ---- i en bana: paus, regler ----
  await page.evaluate(() => { const G = window.__gh.G; for (let i = 0; i < 40 && G.menus.open; i++) G.menus.hide(); G.goto('play', { room: 'orangery', index: 16 }); G.scene._t.skipTut(); });
  await frames(page, 3);
  let s = await snap(page);
  const start = s.play.cells, hints0 = s.save.hints;
  await hud(t, 'pause'); s = await snap(page);
  t.check(s.menu === 'pause', 'pausknappen öppnar inte pausrutan');
  await checkRegs(t, 'paus');
  // ett tryck utanför rutan får inte gå igenom till knapparna under
  await tapG(t, hudX(s, 'hint'), s.play.L.top + 12);
  { const [mx, my] = trayPos(s).x; await tapG(t, mx, my); }   // märkpinnen i frölådan ligger alltid utanför rutan (rabatten kan ligga bakom den)
  let q = await snap(page);
  t.check(q.menu === 'pause' && q.save.hints === hints0 && q.play.cells === start && q.play.tool === s.play.tool, `ett tryck bredvid pausrutan gick igenom till banan (meny ${q.menu}, tips ${q.save.hints}/${hints0})`);
  await page.evaluate((h) => { window.__gh.save.hints = h; const G = window.__gh.G; if (G.menus.open !== 'pause') G.menus.show('pause'); }, hints0);
  let b = await btns(t);
  t.check(b.length === 6, `pausrutan har ${b.length} knappar, väntade 6`);
  await clickBtn(t, b, 1, 'Fortsätt'); t.check(!(await snap(page)).menu, '«Fortsätt» stänger inte pausrutan');
  const first = [...s.play.sol].findIndex((c, i) => c !== '.' && !s.play.given.includes(i));
  await page.evaluate(() => window.__gh.G.scene.restart());
  await pickTool(t, s.play.sol[first]); await tapCell(t, s, first);
  t.check((await snap(page)).play.cells[first] === s.play.sol[first], 'det gick inte att plantera efter pausen');
  await hud(t, 'pause', 'touch'); b = await btns(t); await clickBtn(t, b, 2, 'Börja om banan', 'touch');
  q = await snap(page);
  t.check(!q.menu && [...q.play.cells].every((c, i) => c === (s.play.given.includes(i) ? s.play.sol[i] : '.')), '«Börja om banan» tömmer inte rabatten');
  await hud(t, 'pause'); b = await btns(t); await clickBtn(t, b, 3, 'Inställningar');
  t.check((await snap(page)).menu === 'settings', 'pausrutans «Inställningar» öppnar inte inställningarna');
  b = await btns(t); await clickBtn(t, b, 0, 'stäng');
  q = await snap(page); t.check(!q.menu && q.scene === 'play', 'att stänga inställningarna från pausen lämnar inte kvar banan');
  await hud(t, 'pause'); b = await btns(t); await clickBtn(t, b, 0, 'stäng'); t.check(!(await snap(page)).menu, 'krysset stänger inte pausrutan');
  await page.keyboard.press('Escape'); await frames(page, 2); t.check((await snap(page)).menu === 'pause', 'Escape öppnar inte pausrutan');
  await page.keyboard.press('Escape'); await frames(page, 2); t.check(!(await snap(page)).menu, 'Escape stänger inte pausrutan');
  // regelboken: boken, fliken för varje växt, ett andra tryck på fröet, regelraden
  await hud(t, 'book'); q = await snap(page);
  t.check(q.menu === 'rules' && q.marg === q.play.tool, 'boken öppnar inte regelboken på den valda växten');
  await checkRegs(t, 'regelboken');
  b = await btns(t);
  t.check(b.length === 1 + s.play.kinds.length, `regelboken har ${b.length} knappar, väntade ${1 + s.play.kinds.length}`);
  for (let k = 0; k < s.play.kinds.length; k++) { await clickBtn(t, b, 1 + k, 'flik ' + s.play.kinds[k]); await step(page, 2); t.check((await snap(page)).marg === s.play.kinds[k], `regelbokens flik ${k + 1} visar inte ${s.play.kinds[k]}`); }
  await clickBtn(t, b, 0, 'stäng'); t.check(!(await snap(page)).menu, 'krysset stänger inte regelboken');
  q = await snap(page);
  const [tx, ty] = trayPos(q)[q.play.tool];
  await tapG(t, tx, ty); t.check((await snap(page)).menu === 'rules', 'ett andra tryck på det valda fröet öppnar inte regelboken');
  await hideAll(page);
  await tapG(t, q.ui.W >> 1, q.play.L.ruleY + 7); t.check((await snap(page)).menu === 'rules', 'ett tryck på regelraden öppnar inte regelboken');
  await hideAll(page);
  // regelboken för alla växter som finns i banorna
  const seen = await page.evaluate(() => {
    const G = window.__gh.G, m = window.__m, out = [];
    for (const [room, list] of Object.entries(m.banor.BANOR)) for (const k of 'SFMLOCTIP') { const i = list.findIndex((p) => p.split('|')[3].includes(k)); if (i < 0) continue; G.goto('play', { room, index: i }); G.scene._t.skipTut(); G.menus.show('rules', k); window.__step(4, 100); if (G.menus._.arg === k && !out.includes(k)) out.push(k); G.menus.hide(); }
    return out.sort().join('');
  });
  t.check(seen === 'CFILMOPST', `regelboken visades inte för alla växter (${seen})`);
  // regelraden får plats på skärmen för varje växt
  const wide = await page.evaluate(() => { const m = window.__m, W = window.__gh.ui.W, out = []; for (const [k, r] of Object.entries(m.texts.RULES)) { const w = r.icons.reduce((a, nm) => a + (m.assets.spr(nm)?.w || 10) + 2, 0) + m.ui.tw(m.i18n.t(r.short), 'small') + 12; if (w > W) out.push(k + ':' + w); } return out; });
  t.check(!wide.length, `regelraden är bredare än skärmen: ${wide}`);
  await page.evaluate(() => { const G = window.__gh.G; G.goto('play', { room: 'orangery', index: 16 }); G.scene._t.skipTut(); });
  await hud(t, 'pause'); b = await btns(t); await clickBtn(t, b, 4, 'Till växthuset');
  q = await snap(page); t.check(q.scene === 'map' && !q.menu, '«Till växthuset» går inte till kartan');

  // ---- butiken ----
  await startBtn(t, 'butik'); q = await snap(page);
  t.check(q.menu === 'shop', 'butiksknappen öppnar inte butiken');
  await step(page, 3); await checkRegs(t, 'butiken');
  await scrollTo(page, 'shop', 1);   // listan rullar på iPad
  b = await btns(t);
  // på iPad är skärmen lägre: längst ner i listan är nyckelns knapp utrullad
  t.check(b.length === 6 || b.length === 5, `butiken har ${b.length} knappar, väntade 6 eller 5 på iPad (stäng, nyckeln, Odlarpaketet, Kaktushörnan, vattenkannan, återställ köp)`);
  const hb = q.save.hints;
  await clickBtn(t, b, -2, 'köp vattenkanna'); await frames(page, 4);
  await clickBtn(t, b, 2, 'köp Odlarpaketet'); await frames(page, 4);
  await clickBtn(t, b, -1, 'Återställ köp'); await frames(page, 4);
  q = await snap(page);
  t.check(q.menu === 'shop' && q.save.hints === hb && !(await page.evaluate(() => window.__m.kop.owns('garden') || window.__m.samling.hasPin('pumpkin'))), 'på webben ska ett köp inte ge något');
  await clickBtn(t, b, 0, 'stäng'); t.check(!(await snap(page)).menu, 'krysset stänger inte butiken');

  // ---- vänner ----
  await startBtn(t, 'vanner');
  await page.waitForFunction(() => window.__m.vanner.V.lista.length === 2 && !window.__gh.G.menus._.fr.loading);
  await step(page, 3); await checkRegs(t, 'vänner');
  b = await btns(t);
  t.check(b.length === 5, `vänrutan har ${b.length} knappar, väntade 5 (stäng, två kryss, lägg till, bjud in)`);
  await clickBtn(t, b, 1, 'ta bort vän'); await frames(page, 4);
  t.check((await page.evaluate(() => window.__m.vanner.V.lista.length)) === 2, 'ett enda tryck på krysset tog bort vännen (ska kräva två)');
  await clickBtn(t, b, 1, 'ta bort vän (bekräfta)');
  await page.waitForFunction(() => window.__m.vanner.V.lista.length === 1 && !window.__gh.G.menus._.fr.loading);
  b = await btns(t);
  await clickBtn(t, b, -1, 'Bjud in');
  await page.waitForFunction(() => String(window.__gh.shared || '').includes('KLM4PQ'), null, { timeout: 5000 }).catch(() => {});
  t.check(String(await page.evaluate(() => window.__gh.shared)).includes('KLM4PQ'), 'inbjudan innehåller inte vänkoden');
  t.check(/KLM4PQ\nhttps:\/\/apps\.apple\.com\/app\/id6846836410$/.test(String(await page.evaluate(() => window.__gh.shared))), 'inbjudan slutar inte med App Store-länken');
  await clickBtn(t, b, -2, 'Lägg till');
  await step(page, 2); await checkRegs(t, 'vänkoden');
  b = await btns(t);
  t.check(b.length === 36, `vänkodens tangentbord har ${b.length} knappar, väntade 36`);
  for (let k = 0; k < 6; k++) await clickBtn(t, b, 1, 'A', k % 2 ? 'touch' : 'mouse');
  await clickBtn(t, b, 34, 'Lägg till');
  await frames(page, 6);
  q = await page.evaluate(() => ({ ...window.__gh.G.menus._.fr }));
  t.check(q.adding && q.code === 'AAAAAA', 'en okänd vänkod ska lämna tangentbordet kvar');
  for (let k = 0; k < 6; k++) await clickBtn(t, b, 33, 'sudda');
  t.check((await page.evaluate(() => window.__gh.G.menus._.fr.code)) === '', 'suddknappen tömmer inte koden');
  for (let k = 0; k < 6; k++) await clickBtn(t, b, 1 + k, 'ABCDEF'[k]);
  await clickBtn(t, b, 34, 'Lägg till');
  await page.waitForFunction(() => !window.__gh.G.menus._.fr.adding && window.__m.vanner.V.lista.length === 2 && !window.__gh.G.menus._.fr.loading, null, { timeout: 5000 }).catch(() => {});
  q = await page.evaluate(() => ({ adding: window.__gh.G.menus._.fr.adding, n: window.__m.vanner.V.lista.length }));
  t.check(!q.adding && q.n === 2, `vännen lades inte till (${JSON.stringify(q)})`);
  b = await btns(t); await clickBtn(t, b, -2, 'Lägg till'); b = await btns(t); await clickBtn(t, b, 35, 'avbryt');
  t.check(!(await page.evaluate(() => window.__gh.G.menus._.fr.adding)), 'avbryt stänger inte tangentbordet');
  b = await btns(t); await clickBtn(t, b, 0, 'stäng');
  // utan nät: rutan öppnas ändå
  t.offline = true;
  await startBtn(t, 'vanner');
  await page.waitForFunction(() => !window.__gh.G.menus._.fr.loading && window.__gh.G.menus._.fr.err, null, { timeout: 12000 }).catch(() => {});
  await step(page, 3);
  t.check(await page.evaluate(() => window.__gh.G.menus.open === 'friends' && window.__gh.G.menus._.fr.err), 'utan nät ska vänrutan visa att servern inte nås');
  t.offline = false;
  await hideAll(page);

  // ---- inställningarna ----
  await startBtn(t, 'inst'); await step(page, 2); await checkRegs(t, 'inställningar');
  b = await btns(t);
  // listan rullar när den inte får plats (iPad): då syns inte de nedersta knapparna förrän man rullat
  const helt = await page.evaluate(() => (window.__m.ui.ui.getScroll('settings')?.max || 0) === 0);
  t.check(helt ? b.length === 13 : b.length >= 11 && b.length <= 13, `inställningarna har ${b.length} knappar, väntade 13 (stäng, fem reglage, språk, guiden, fler spel, betyg, återställ köp, integritet, börja om)`);
  const snd = () => page.evaluate(() => ({ ...window.__ghSound.status(), notis: window.__m.notify.notisOn(), autoX: window.__gh.save.autoPinne, mus: localStorage.getItem('greenhouse.musik') ?? localStorage.getItem('greenhouse.music'), opened: window.__opened.slice() }));
  const a0 = await snd();
  await clickBtn(t, b, 1, 'Musik'); await clickBtn(t, b, 2, 'Miljöljud'); await clickBtn(t, b, 3, 'Ljud'); await clickBtn(t, b, 4, 'Notiser'); await clickBtn(t, b, 5, 'Märk färdiga rader');
  let a1 = await snd();
  t.check(a1.musicOff === !a0.musicOff && a1.ambOff === !a0.ambOff && a1.muted === !a0.muted && a1.notis === !a0.notis && a1.autoX === !a0.autoX, `reglagen slår inte om (${JSON.stringify([a0.musicOff, a1.musicOff, a0.muted, a1.muted, a0.notis, a1.notis, a0.autoX, a1.autoX])})`);
  await clickBtn(t, b, 1, 'Musik', 'touch'); await clickBtn(t, b, 2, 'Miljöljud', 'touch'); await clickBtn(t, b, 3, 'Ljud', 'touch'); await clickBtn(t, b, 4, 'Notiser', 'touch'); await clickBtn(t, b, 5, 'Märk färdiga rader', 'touch');
  a1 = await snd();
  t.check(a1.musicOff === a0.musicOff && a1.ambOff === a0.ambOff && a1.muted === a0.muted && a1.notis === a0.notis && a1.autoX === a0.autoX, 'reglagen slår inte tillbaka');
  await scrollTo(page, 'settings', 1); b = await btns(t);
  t.check(helt || (await page.evaluate(() => window.__m.ui.ui.getScroll('settings').y > 0)), 'inställningarna går inte att rulla');
  await clickBtn(t, b, -4, 'Betygsätt'); await clickBtn(t, b, -3, 'Återställ köp'); await frames(page, 4); await clickBtn(t, b, -2, 'Integritet');
  a1 = await snd();
  t.check(a1.opened.some((u) => u.includes('write-review')) && a1.opened.some((u) => u.includes('privacy.html')), `länkarna öppnas inte (${a1.opened})`);
  await clickBtn(t, b, -5, 'Fler spel'); q = await snap(page);
  t.check(q.menu === 'more', '«Fler spel» öppnar inte listan');
  await step(page, 2); await checkRegs(t, 'fler spel');
  b = await btns(t);
  t.check(b.length >= 5, `fler spel visar ${b.length - 1} spel`);
  t.check(/app=greenhouse/.test(t.flerspel || '') && /utan=io\.eightbitcat\.greenhouse/.test(t.flerspel || ''), `listan hämtas inte från appar.8bitcat.io med rätt app och utan (${t.flerspel})`);
  t.check(await page.evaluate(() => window.__gh.G.moreList.length === 7 && window.__gh.G.moreList[0].namn === 'Provspel 1' && Object.keys(window.__gh.G.moreIcons).length === 7), 'fler spel visar inte listan från appar.8bitcat.io med ikoner');
  await clickBtn(t, b, 1, 'första spelet');
  t.check((await snd()).opened.some((u) => /apps\.apple\.com\/(\w\w\/)?app\/id\d+/.test(u) && u.includes('ct=greenhouse')), 'ett spel i listan öppnar inte App Store');
  const [wx, wy] = await toScreen(page, b[2].px, b[2].py);
  await page.mouse.move(wx, wy); await page.mouse.wheel(0, 400); await frames(page, 3);
  const scr = await page.evaluate(() => { const sc = window.__m.ui.ui.getScroll('more'); return sc ? [sc.y, sc.max] : null; });
  t.check(scr && (scr[1] === 0 || scr[0] > 0), `listan med fler spel går inte att rulla (${scr})`);
  await clickBtn(t, b, 0, 'stäng');

  // ---- språket: engelska och tillbaka (laddar om sidan) ----
  // språkmenyn (1.2, 15 språk): engelska överst, tjeckiska sist (listan rullar på små skärmar), och tillbaka till svenska
  for (const lang of ['en', 'cs', 'sv']) {
    await startBtn(t, 'inst'); await scrollTo(page, 'settings', 0); b = await btns(t);
    await clickBtn(t, b, 6, 'språkknappen');
    t.check((await snap(page)).menu === 'lang', 'språkknappen öppnar inte språkmenyn');
    await step(page, 2); await checkRegs(t, 'språkmenyn');
    if (lang === 'cs') await scrollTo(page, 'lang', 1);
    b = await btns(t);
    t.check(b.length >= 9 && b.length <= 16, `språkmenyn har ${b.length} knappar`);
    const r = b[lang === 'en' ? 1 : lang === 'sv' ? 2 : b.length - 1];
    const [sx, sy] = await toScreen(page, r.px, r.py);
    await Promise.all([page.waitForEvent('load'), page.mouse.click(sx, sy)]);
    await ready(page);
    q = await page.evaluate(() => ({ lang: window.__m.i18n.LANG, stored: localStorage.getItem('greenhouse.lang'), scene: window.__gh.G.sceneName }));
    t.check(q.lang === lang && q.stored === lang && q.scene === 'start', `språkbytet till ${lang} gick inte igenom (${JSON.stringify(q)})`);
    await sweepMenus(t, lang);
    if (lang === 'en') {
      // engelskan: en bana och vinstpanelen ritas utan fel, och alla texter som visades har en översättning
      await solveHook(page, { room: 'orangery', index: 16 });
      t.check(await stepUntilMenu(page, 'win'), 'engelska: vinstpanelen kom inte');
      await step(page, 12); await checkRegs(t, 'en vinstpanelen');
      await hideAll(page);
    }
  }

  // ---- börja om från början ----
  const keep = await page.evaluate(() => ({ gv: { ...window.__m.gavor.gv }, asked: !window.__m.notify.canAsk(), lang: localStorage.getItem('greenhouse.lang') }));
  await startBtn(t, 'inst'); await scrollTo(page, 'settings', 1); b = await btns(t); await clickBtn(t, b, -1, 'Börja om från början');
  q = await snap(page); t.check(q.menu === 'confirm', '«Börja om från början» frågar inte först');
  await step(page, 2); await checkRegs(t, 'börja om');
  b = await btns(t);
  t.check(b.length === 3, `frågan «Börja om?» har ${b.length} knappar, väntade 3`);
  await clickBtn(t, b, 1, 'Nej'); q = await snap(page);
  t.check(!q.menu && q.save.wins > 0, '«Nej» ska stänga frågan utan att ta bort något');
  await startBtn(t, 'inst'); await scrollTo(page, 'settings', 1); b = await btns(t); await clickBtn(t, b, -1, 'Börja om från början'); b = await btns(t); await clickBtn(t, b, 2, 'Börja om');
  q = await snap(page);
  const after = await page.evaluate(() => ({ gv: { ...window.__m.gavor.gv }, asked: !window.__m.notify.canAsk(), total: window.__m.state.totalStars(), pending: window.__m.house.pendingItems() }));
  t.check(q.scene === 'start' && !q.menu && q.save.wins === 0 && q.save.growth === 0 && q.save.hints === 3 && Object.keys(q.save.stars).length === 0 && q.save.cur === null && after.total === 0 && after.pending === 0 && q.bonus === 0 && Object.keys(q.save.herb || {}).length === 0, `«Börja om» nollställer inte sparfilen (${JSON.stringify({ wins: q.save.wins, growth: q.save.growth, stars: q.save.stars, total: after.total })})`);
  t.check(after.gv.streak === keep.gv.streak && after.gv.last === keep.gv.last && after.asked === keep.asked, '«Börja om» ska lämna sviten och notisvalet kvar');
  await startBtn(t, 'spela'); q = await snap(page);
  t.check(q.scene === 'play' && q.spec?.index === 0 && q.play?.tut?.i === 0, 'efter «Börja om» ska «Spela» ge bana 1 med handledningen');
  await page.reload(); await ready(page);
  q = await snap(page);
  t.check(q.scene === 'play' && q.spec?.index === 0, `en ny spelare som laddar om under bana 1 ska komma tillbaka dit (scen ${q.scene})`);
}

// ---------- del 3 (+ det fulla växthuset) ----------
// en bana via krokarna: layouten, lösningen, vinstpanelen, det sparade
const massLevel = (page, spec, dayOff = null) => page.evaluate(([sp, off]) => {
  const g = window.__gh, G = g.G, ui = g.ui, m = window.__m, save = g.save, out = [];
  if (off !== null) { window.__setOff(off * 864e5); sp = { daily: m.state.dayNo() }; }
  for (let i = 0; i < 40 && G.menus.open; i++) G.menus.hide();
  const daily = sp.daily !== undefined, w0 = save.wins, g0 = save.growth, vk0 = Object.keys(save.vecka || {}).length, rare0 = save.rare.length, full0 = m.samling.herbFull(), st0 = daily ? (save.daily[sp.daily]?.stars | 0) : m.state.levelStars(sp.room, sp.index);
  G.goto('play', sp);
  for (let i = 0; i < 40 && G.menus.open; i++) G.menus.hide();
  const sc = G.scene, P = sc.P, T = sc._t;
  T.skipTut(); window.__step(2, 16);
  const L = T.L, W = ui.W, H = ui.H, cx = L.clueX ?? L.bx - 23;
  if (cx < 0) out.push(`radskyltarna sticker ut till vänster (x = ${cx}, ${P.w}×${P.h}, skärm ${W}×${H})`);
  if (cx + 16 > L.bx) out.push(`radskyltarna ligger över rutorna (${cx + 16} > ${L.bx})`);
  if (L.bx + L.bw > W) out.push(`rabatten sticker ut till höger (${L.bx + L.bw} > ${W})`);
  if (L.by - 23 < L.top + 24) out.push(`kolumnskyltarna krockar med knappraden (${L.by - 23} < ${L.top + 24}, ${P.w}×${P.h}, skärm ${W}×${H})`);
  if (L.by + L.bh > L.ruleY) out.push(`rabatten krockar med regelraden (${L.by + L.bh} > ${L.ruleY}, ${P.w}×${P.h}, skärm ${W}×${H})`);
  if (L.top < ui.safeT || L.trayY + 41 > H - ui.safeB) out.push('knappraden eller fröbrickan ligger utanför det säkra området');
  const tools = P.kinds.length >= 7 ? P.kinds.length + 1 : P.kinds.length + 2, pitch = Math.min(30 + (tools > 5 ? 0 : 2), Math.floor((W - 32) / (tools - 1))), tw0 = (tools - 1) * pitch + 30;
  if (tw0 > W || pitch < 26) out.push(`fröbrickan får inte plats (${tools} brickor, ${pitch} per bricka, ${tw0} > ${W})`);
  if (!P.kinds.every((k) => L.slots?.[k]) || !L.slots?.x) out.push('en bricka saknas i frölådan');
  for (const r of window.__raw) if (!r.clip && (r.x + r.w / 2 < 0 || r.x + r.w / 2 > W || r.y + r.h / 2 > H - ui.safeB || r.y + r.h / 2 < ui.safeT)) out.push(`tryckyta utanför skärmen: ${r.x},${r.y} ${r.w}×${r.h}`);
  if (T.solved) out.push('löst redan från start');
  if (!sc.spec || (daily ? sc.spec.daily !== sp.daily : sc.spec.index !== sp.index)) out.push('fel bana öppnades');
  const plants = [...P.sol].map((c, i) => [c, i]).filter(([c, i]) => c !== '.' && !P.given[i]);
  plants.forEach(([c, i], k) => { T.tool = c; if (T.cells[i] !== c) T.tap(i); if (k < plants.length - 1 && T.solved) out.push('löst innan alla växter stod på plats'); });
  if (!T.solved) out.push(`inte löst med facit (${T.cells.join('')} / ${P.sol})`);
  if (T.bad.size) out.push('en växt är felmarkerad i den lösta rabatten');
  for (let k = 0; k < 90 && G.menus.open !== 'win'; k++) window.__step(1, 100);
  if (G.menus.open !== 'win') out.push(`vinstpanelen kom inte (meny ${G.menus.open})`);
  window.__step(2, 100);
  const st = daily ? (save.daily[sp.daily]?.stars | 0) : m.state.levelStars(sp.room, sp.index);
  if (st !== 3) out.push(`stjärnorna sparades inte (${st})`);
  if (save.wins !== w0 + 1) out.push('vinsten räknades inte');
  const dbl = m.kop.hasKey() ? 2 : 1;
  const herb = !full0 && m.samling.herbFull() ? 15 : 0;   // fullt herbarium ger 15 tillväxt, en gång
  const vecka = Object.keys(save.vecka || {}).length > vk0 && save.rare.length === rare0 ? 10 : 0;   // en hel vecka i Veckans trädgård: kruka, eller 10 tillväxt när krukorna är slut
  if (save.growth !== g0 + (3 - st0) * dbl + herb + vecka) out.push(`tillväxten blev ${save.growth - g0}, väntade ${(3 - st0) * dbl + herb + vecka}`);
  if (save.cur !== null) out.push('save.cur nollställdes inte');
  if (daily && !m.state.dailyDone(sp.daily)) out.push('dailyDone är inte sann');
  return { out, total: m.state.totalStars(), open: Object.fromEntries(m.state.ROOMS.map((r) => [r.id, m.house.roomOpen(r)])), next: G.nextSpec(), pack: daily ? m.banor.DAGENS[sp.daily % m.banor.DAGENS.length] : null, daily: sp.daily };
}, [spec, dayOff]);

async function del3(t) {
  const { page } = t;
  let s = await snap(page);
  t.check(s.scene === 'play' && s.spec?.index === 0 && s.play?.tut, 'ny webbläsare: första start går inte in i bana 1');
  // en ny spelare som stänger appen mitt i genomgången ska komma tillbaka till bana 1
  await tapG(t, 50, 200); await page.reload(); await ready(page);
  s = await snap(page);
  t.check(s.scene === 'play' && s.spec?.index === 0 && s.play?.tut?.i === 0, `omladdning under den första genomgången: scen ${s.scene}, väntade bana 1 med genomgången`);
  const lock0 = await page.evaluate(() => Object.fromEntries(window.__m.state.ROOMS.map((r) => [r.id, window.__m.house.roomOpen(r)])));
  t.eq(lock0, { orangery: true, pond: false, orchid: false, cactus: false, meadow: false, nursery: false, winter: false, palm: false, rooftop: false, rockery: false, patch: false, maze: false }, 'rummen från start med ?las');
  let total = 0, seenReward = {};
  const run = async (room, from, to) => {
    for (let i = from; i < to; i++) {
      const r = await massLevel(page, { room, index: i });
      total += 3;
      for (const e of r.out) t.check(false, `${room} ${i + 1}: ${e}`);
      t.check(r.total === total, `${room} ${i + 1}: totalStars ${r.total}, väntade ${total}`);
      t.check(Object.entries(ROOM_NEED).every(([rm, need]) => r.open[rm] === (total >= need)), `${room} ${i + 1}: rummen öppna fel vid ${total} stjärnor (${JSON.stringify(r.open)})`);
      t.check(!r.next || r.next.room !== 'cactus' || r.open.cactus, `${room} ${i + 1}: nästa bana ligger i det låsta kaktusrummet`);
      // ett nytt rum ska visas för spelaren: gå vidare med riktiga tryck
      for (const [rm, need] of Object.entries(ROOM_NEED)) if (total >= need && total - 3 < need) {
        await step(page, 10);
        let b = await btns(t); await clickBtn(t, b, -1, 'Nästa bana');
        let q = await snap(page);
        // andra rutor kan stå före i kön (ett diplom, ett herbariekort): gå förbi dem, en i taget
        const RUM = /^Nytt rum: (Dammrummet|Orkidéloftet|Tulpanängen|Plantskolan|Vinterträdgården|Palmhuset|Takterrassen|Stenpartiet|Pumpalandet|Labyrinten)$/;
        for (let k = 0; k < 16 && q.menu && !(q.menu === 'reward' && RUM.test(q.marg?.title || '')); k++) { await hideOne(page); q = await snap(page); }
        seenReward[rm] = q.menu === 'reward' ? q.marg.title : null;
        t.check(q.menu === 'reward' && RUM.test(q.marg.title || ''), `vid ${need} stjärnor ska rutan «Nytt rum» visas efter vinstpanelen (meny ${q.menu}, ${q.marg?.title})`);
        if (q.menu === 'reward') { await step(page, 5); await checkRegs(t, 'nytt rum'); b = await btns(t); await clickBtn(t, b, -1, 'Visa'); q = await snap(page); t.check(q.scene === 'map' && q.save.lastRoom !== undefined || q.scene === 'map', '«Visa» går inte till kartan'); }
      }
    }
  };
  await run('orangery', 0, 60);
  t.say(`del 3: orangeriet klart (${total} stjärnor)`);
  // kaktusrummet: låst utan köp
  await hideAll(page);
  let q = await page.evaluate(() => { const G = window.__gh.G, m = window.__m; G.goto('map', 'cactus'); window.__step(3, 100); return { open: m.house.roomOpen(m.state.ROOMS[3]), owns: m.kop.owns('cactus') }; });
  t.check(!q.open && !q.owns, 'kaktusrummet är öppet utan köp trots ?las');
  await checkRegs(t, 'kartan låst rum');
  let b = await btns(t);
  t.check(b.filter(isLevel).length === 0, 'det låsta kaktusrummet visar banknappar på kartan');
  await clickBtn(t, b, b.findIndex((r) => r.w === 124), 'Öppna i butiken');   // sist ligger «Fortsätt» (kartans nederkant)
  s = await snap(page);
  t.check(s.menu === 'shop' && s.marg === 'cactus', `«Öppna i butiken» öppnar inte butiken på Kaktushörnan (meny ${s.menu}, ${s.marg})`);
  await hideAll(page);
  await page.evaluate(() => { window.__gh.G.goto('house', 'cactus'); window.__step(5, 100); });
  await checkRegs(t, 'växthuset låst kaktusrum');
  b = (await btns(t)).filter((r) => r.w === 120);
  t.check(b.length === 1, 'det låsta kaktusrummet i växthuset saknar knappen till butiken');
  // köpet (provläget ?testkop): vattenkannan via butiken, kaktusrummet via grantProduct
  await page.evaluate(() => { window.__gh.G.goto('start'); window.__gh.G.menus.show('shop'); window.__step(3, 100); });
  const h0 = (await snap(page)).save.hints;
  await scrollTo(page, 'shop', 1);
  b = await btns(t);
  const erbj = (await snap(page)).save.offerT ? 1 : 0;   // startpaketet ligger i butiken medan erbjudandet gäller (startar vid femte lösta banan)
  t.check(b.length === 6 + erbj, `butiken (?testkop) har ${b.length} knappar, väntade ${6 + erbj}`);
  await clickBtn(t, b, -2, 'köp vattenkanna');
  await page.waitForFunction((h) => window.__gh.save.hints === h + 15, h0, { timeout: 5000 }).catch(() => {});
  t.check((await snap(page)).save.hints === h0 + 15, 'vattenkannan gav inte 15 tips');
  await hideAll(page);
  q = await page.evaluate(() => { const m = window.__m, G = window.__gh.G; const ok = m.kop.grantProduct('cactus'); G.onBought('cactus'); window.__step(3, 100); return { ok, again: m.kop.grantProduct('cactus'), open: m.house.roomOpen(m.state.ROOMS[3]), menu: G.menus.open, stored: JSON.parse(localStorage.getItem('greenhouse.kop') || '{}') }; });
  t.check(q.ok && !q.again && q.open && q.menu === 'reward' && q.stored.own?.cactus === true, `grantProduct('cactus') öppnar inte rummet (${JSON.stringify(q)})`);
  await hideAll(page);
  await run('pond', 0, 60); t.say(`del 3: dammrummet klart (${total})`);
  await run('orchid', 0, 60); t.say(`del 3: orkidéloftet klart (${total})`);
  await run('cactus', 0, 60); t.say(`del 3: kaktushörnan klar (${total})`);
  t.check(total === 720, 'de första 240 banorna ger 720 stjärnor');
  for (const rm of ['meadow', 'nursery', 'winter', 'palm', 'rooftop']) { await run(rm, 0, 84); t.say(`del 3: ${rm} klart (${total})`); }
  t.check(total === 1980, 'de första 660 banorna ger 1980 stjärnor');
  // 1.2: de tre nya rummen (öppnades vid 120, 400 och 800 stjärnor) med murgrönan och pumpan
  for (const rm of ['rockery', 'patch', 'maze']) { await run(rm, 0, 72); t.say(`del 3: ${rm} klart (${total})`); }
  t.check(total === 2628, 'alla 876 banor ger 2628 stjärnor');
  // mästarrabatterna: tio till i varje rum, öppna när rummets vanliga banor är lösta
  const mast0 = await page.evaluate(() => { const m = window.__m.state; return { open: m.levelOpen('orangery', 60), bas: m.baseCount('orangery'), n: m.levelCount('orangery'), mast: Object.keys(window.__gh.save.mast || {}).length }; });
  t.check(mast0.open && mast0.bas === 60 && mast0.n === 70 && mast0.mast === 12, `mästarrabatterna ska vara öppna och alla tolv rum ha mästarmärket (${JSON.stringify(mast0)})`);
  for (const [rm, bas] of [['orangery', 60], ['pond', 60], ['orchid', 60], ['cactus', 60], ['meadow', 84], ['nursery', 84], ['winter', 84], ['palm', 84], ['rooftop', 84], ['rockery', 72], ['patch', 72], ['maze', 72]]) await run(rm, bas, bas + 10);
  t.say(`del 3: mästarrabatterna klara (${total})`);
  t.check(total === 2988, 'alla 996 banor ger 2988 stjärnor');
  const saml = await page.evaluate(() => { const m = window.__m, sv = window.__gh.save; return { kort: m.samling.herbCards(), full: m.samling.herbFull(), pins: sv.pins, katt: m.samling.catHome(), dip: Object.keys(sv.dip || {}).sort() }; });
  t.check(saml.kort === 9 && saml.full && saml.katt && saml.pins.includes('bamboo') && saml.pins.includes('gold') && !saml.pins.includes('pumpkin'), `när allt är löst ska herbariet vara fullt och bambu- och guldpinnen utdelade (${JSON.stringify(saml)})`);
  t.eq(saml.dip, ['first_bloom', 'herbarium', 'maze_done', 'orangery_done', 'patch_done', 'perfect_100', 'rockery_done', 'solved_250', 'solved_50', 'solved_500', 'stars_1000', 'stars_300'], 'diplomen när alla banor är lösta');
  t.check(['meadow', 'nursery', 'winter', 'palm', 'rooftop', 'rockery', 'patch', 'maze'].every((rm) => seenReward[rm]), `rutan «Nytt rum» visades inte för alla nya rum (${JSON.stringify(seenReward)})`);
  t.check(seenReward.pond && seenReward.orchid, `rutan «Nytt rum» visades inte för båda rummen (${JSON.stringify(seenReward)})`);
  // alla banor lösta: «Spela» går till kartan
  await startBtn(t, 'spela');
  s = await snap(page);
  t.check(s.scene === 'map' && (await page.evaluate(() => window.__gh.G.nextSpec())) === null, 'när allt är löst ska «Spela» gå till kartan');
  // kartan i varje rum: alla 60 knappar gröna och tryckbara (rulla), inget fel
  await hideAll(page);
  for (const room of ['orangery', 'pond', 'orchid', 'meadow', 'nursery', 'winter', 'palm', 'rooftop', 'rockery', 'patch', 'maze', 'cactus']) { await page.evaluate((r) => { window.__gh.G.goto('map', r); window.__step(3, 100); }, room); await checkRegs(t, 'kartan ' + room); }
  b = (await btns(t)).filter(isLevel);
  const [wx, wy] = await toScreen(page, b[0].px, b[0].py);
  await page.mouse.move(wx, wy); await page.mouse.wheel(0, 3000); await frames(page, 3);
  b = (await btns(t)).filter(isLevel);
  await clickBtn(t, b, -1, 'sista banan på kartan');
  s = await snap(page);
  t.check(s.scene === 'play' && s.spec?.room === 'cactus' && s.spec.index === 69, `kartan rullar inte ner till sista mästarrabatten (${JSON.stringify(s.spec)})`);
  // 30 dagar av dagens rabatt
  const packs = new Set();
  for (let d = 0; d < 30; d++) {
    const r = await massLevel(page, null, d);
    total += 3; packs.add(r.pack);
    for (const e of r.out) t.check(false, `dagens dag ${d}: ${e}`);
    t.check(r.daily === 13 + d && r.total === total, `dagens dag ${d}: dagnummer ${r.daily} och ${r.total} stjärnor, väntade ${13 + d} och ${total}`);
  }
  t.check(packs.size === 30, `30 dagar gav bara ${packs.size} olika rabatter`);
  t.say(`del 3: 30 dagens klara (${total})`);
  await hideAll(page);

  // ---- det fulla växthuset: allt ställs ut i alla rum ----
  await page.evaluate(() => { window.__gh.save.rare = [1, 2, 3, 4, 5, 6]; });
  const e0 = await houseExpect(page);
  t.check(e0.items.length >= 24 && e0.pending === e0.items.length && e0.items.every((it) => it.open && it.th <= e0.growth), `allt ska vänta på att ställas ut (${e0.pending} av ${e0.items.length}, tillväxt ${e0.growth})`);
  await page.evaluate(() => window.__gh.G.goto('house'));
  s = await snap(page);
  const rooms = [...new Set(e0.items.map((it) => it.room))];
  let placed = 0;
  for (const room of ['orangery', 'pond', 'orchid', 'cactus']) {
    const want = e0.items.filter((it) => it.room === room).length;
    const got = await watchDrops(t, 'växthuset ' + room);
    placed += got;
    t.check(got === want, `växthuset ${room}: ${got} föremål ställdes ut, väntade ${want}`);
    await checkRegs(t, 'växthuset fullt ' + room);
    // bara sakerna i rummet: inte «Flytta saker» i rummets överkant och inte knapparna i rutan under mätaren
    const items = (await btns(t)).filter((r) => !isRound(r) && r.y >= s.ui.safeT + 56 && r.y + r.h <= s.ui.safeT + 252);
    for (const r of items) await tapG(t, r.px, r.py);
    if (room !== 'cactus') { const ar = (await btns(t)).filter((r) => isRound(r) && r.y > s.ui.safeT + 40 && (r.x <= 2 || r.x + r.w >= s.ui.W - 2)); await clickBtn(t, ar, -1, 'pil höger'); }
  }
  const e1 = await houseExpect(page);
  t.check(e1.pending === 0 && e1.placed.length === e0.items.length && e1.next === null && placed === e0.items.length, `när allt är utställt: ${e1.placed.length} av ${e0.items.length}, väntande ${e1.pending}, nästa ${e1.next}`);
  await step(page, 60);
  t.check(rooms.length >= 2, 'föremål finns bara i ett rum');
  // nyckeln: tips utan slut och dubbel tillväxt
  await page.evaluate(() => { window.__gh.G.goto('start'); window.__gh.G.menus.show('shop'); window.__step(3, 100); });
  await scrollTo(page, 'shop', 0);
  b = await btns(t); await clickBtn(t, b, 1, 'köp nyckeln');
  await page.waitForFunction(() => window.__m.kop.hasKey(), null, { timeout: 5000 }).catch(() => {});
  await hideAll(page);
  q = await page.evaluate(() => {
    const G = window.__gh.G, save = window.__gh.save, m = window.__m; save.hints = 0;
    window.__setOff(40 * 864e5); G.goto('play', { daily: m.state.dayNo() }); const T = G.scene._t; G.scene.useHint(); window.__step(2, 100);
    return { key: m.kop.hasKey(), hints: save.hints, used: T.hintsUsed, menu: G.menus.open };
  });
  t.check(q.key && q.used === 1 && q.hints === 0 && !q.menu, `med nyckeln ska tips fungera utan att ta slut (${JSON.stringify(q)})`);
  const g0 = (await snap(page)).save.growth;
  await solveHook(page, null);
  t.check(await stepUntilMenu(page, 'win'), 'dagens med nyckeln: vinstpanelen kom inte');
  s = await snap(page);
  t.check(s.save.growth === g0 + 4 && s.marg.stars === 2, `med nyckeln ska två stjärnor ge +4 tillväxt (fick +${s.save.growth - g0})`);
  await hideAll(page);
}

// ---------- del 8 (nytt i 1.2) ----------
async function del8(t) {
  const { page } = t;
  // «Hoppa över» finns i varje steg av guiden
  let s = await snap(page);
  t.check(s.scene === 'play' && s.play?.tut?.i === 0, 'del 8: första start ska visa guiden');
  let b = await btns(t);
  t.check(b.length === 1, `guidens första steg har ${b.length} tryckytor, väntade 1 («Hoppa över»)`);
  await clickBtn(t, b, 0, 'Hoppa över');
  s = await snap(page);
  t.check(!s.play.tut && s.save.tut['orangery:0'] === 1 && s.play.cells === '.'.repeat(s.play.cells.length), '«Hoppa över» stänger inte guiden');
  // händelsen (?handelse=1): knappen på startskärmen, dagens uppdrag, gåvan en gång per dag
  await solveHook(page, null); await hideAll(page);
  await startBtn(t, 'fest');
  s = await snap(page);
  t.check(s.menu === 'event', 'händelseknappen öppnar inte händelsen');
  await step(page, 3); await checkRegs(t, 'händelsen');
  b = await btns(t);
  t.check(b.length === 2, `händelserutan har ${b.length} knappar, väntade 2 (stäng, hämta gåvan)`);
  const h0 = s.save.hints;
  await clickBtn(t, b, -1, 'Hämta gåvan (inte klar)');
  t.check((await snap(page)).save.hints === h0 && !(await page.evaluate(() => window.__m.handelse.evProgress().got)), 'händelsens gåva gick att hämta innan uppdraget var klart');
  await hideAll(page);
  // klara dagens uppdrag (vilket det än är): dagens rabatt och några banor utan tips
  await solveHook(page, { daily: await page.evaluate(() => window.__m.state.dayNo()) }); await stepUntilMenu(page, 'win'); await hideAll(page);
  for (let i = 20; i < 40 && !(await page.evaluate(() => window.__m.handelse.evClaimable())); i++) { await solveHook(page, { room: 'orangery', index: i }); await stepUntilMenu(page, 'win'); await hideAll(page); }
  t.check(await page.evaluate(() => window.__m.handelse.evClaimable()), `dagens uppdrag blev inte klart (${JSON.stringify(await page.evaluate(() => window.__m.handelse.evProgress()))})`);
  await startBtn(t, 'fest'); await step(page, 3);
  s = await snap(page); b = await btns(t);
  await clickBtn(t, b, -1, 'Hämta gåvan');
  let q = await snap(page);
  t.check(q.save.hints > s.save.hints && q.save.growth > s.save.growth && (await page.evaluate(() => window.__m.handelse.evProgress().got)), `händelsens gåva gav inget (tips ${s.save.hints} → ${q.save.hints})`);
  b = await btns(t);
  t.check(b.length === 1, 'knappen «Hämta gåvan» finns kvar efter att gåvan är hämtad');
  t.check((await page.evaluate(() => window.__m.handelse.evClaim())) === null, 'händelsens gåva gick att hämta två gånger samma dag');
  await hideAll(page);
  // samlingarna: tre flikar, och en pinne man har går att välja
  await startBtn(t, 'album');
  t.check((await snap(page)).menu === 'album', 'samlingsknappen öppnar inte samlingarna');
  for (let k = 0; k < 3; k++) { b = await btns(t); await clickBtn(t, b, 1 + k, 'flik ' + (k + 1)); await step(page, 3); await checkRegs(t, 'samlingarna flik ' + (k + 1)); }
  await page.evaluate(() => { const sv = window.__gh.save; if (!sv.pins.includes('bamboo')) sv.pins.push('bamboo'); });
  await frames(page, 3);
  b = (await btns(t)).filter((r) => r.w >= 56 && r.w <= 60 && r.h <= 26);   // knapparna i pinnlistan: «Vald», «Välj», «Butik»
  t.check(b.length >= 2, `pinnlistan har ${b.length} knappar`);
  await clickBtn(t, b, 1, 'välj bambupinnen');
  t.check((await snap(page)).save.pin === 'bamboo', 'bambupinnen gick inte att välja');
  await hideAll(page);
  await page.evaluate(() => { const G = window.__gh.G; G.goto('play', { room: 'orangery', index: 3 }); G.scene._t.skipTut(); G.scene._t.tool = 'x'; G.scene._t.tap(0); window.__step(4, 100); });
  await frames(page, 3);
  // Odlarpaketet (?testkop): de tre rummen öppnas, 10 tips och pumpapinnen
  await page.evaluate(() => { window.__gh.G.goto('start'); window.__gh.G.menus.show('shop', 'garden'); window.__step(3, 100); });
  s = await snap(page);
  const open0 = await page.evaluate(() => ['rockery', 'patch', 'maze'].map((id) => window.__m.house.roomOpen(window.__m.state.ROOMS.find((r) => r.id === id))));
  t.check(open0.every((v) => !v), 'de nya rummen är öppna utan stjärnor och utan köp');
  await scrollTo(page, 'shop', 0);
  b = await btns(t); await clickBtn(t, b, 2, 'köp Odlarpaketet');
  await page.waitForFunction(() => window.__m.kop.owns('garden'), null, { timeout: 5000 }).catch(() => {});
  await step(page, 3);
  q = await snap(page);
  const open1 = await page.evaluate(() => ({ rum: ['rockery', 'patch', 'maze'].map((id) => window.__m.house.roomOpen(window.__m.state.ROOMS.find((r) => r.id === id))), pin: window.__m.samling.hasPin('pumpkin'), ager: window.__m.kop.owns('garden') }));
  t.check(open1.ager && open1.rum.every(Boolean) && open1.pin && q.save.hints === s.save.hints + 10, `Odlarpaketet ska öppna tre rum och ge 10 tips och pumpapinnen (${JSON.stringify(open1)}, tips ${s.save.hints} → ${q.save.hints})`);
  await hideAll(page);
  // första banan i varje nytt rum: guiden med riktiga tryck, löst med riktiga tryck
  for (const rm of ['rockery', 'patch', 'maze']) {
    await page.evaluate((r) => window.__gh.G.goto('play', { room: r, index: 0 }), rm);
    await frames(page, 3);
    s = await snap(page);
    t.check(s.play?.tut?.key === rm + ':0', `${rm} 1: guiden för det nya rummet visas inte`);
    await checkRegs(t, rm + ' guide');
    await passTut(t);
    t.check(!(await snap(page)).play.tut, `${rm} 1: guiden går inte att ta sig igenom`);
    await solveReal(t);
    t.check(await stepUntilMenu(page, 'win'), `${rm} 1: vinstpanelen kom inte`);
    await hideAll(page);
  }
  // «Visa guiden igen» i inställningarna
  await startBtn(t, 'inst'); await scrollTo(page, 'settings', 0); b = await btns(t);
  await clickBtn(t, b, 7, 'Visa guiden igen');
  s = await snap(page);
  t.check(s.scene === 'play' && s.spec?.room === 'orangery' && s.spec.index === 0 && s.play?.tut?.i === 0 && !s.menu, `«Visa guiden igen» startar inte guiden i bana 1 (scen ${s.scene}, meny ${s.menu})`);
  s = await passTut(t, 'touch');
  t.check(!s.play.tut && s.save.tut['orangery:0'] === 1, 'guiden går inte att ta sig igenom en andra gång');
  await page.evaluate(() => window.__gh.G.goto('start'));
}

// =====================================================================================================
async function runSize(browser, size, port) {
  const out = [];
  const guard = async (t, name, f) => { const t0 = Date.now(); try { await f(t); } catch (e) { t.check(false, `${name} avbröts: ${String(e?.stack || e).split('\n').slice(0, 4).join(' | ')}`); await hideAll(t.page).catch(() => {}); } t.say(`${name} klar (${((Date.now() - t0) / 1000).toFixed(1)} s)`); };
  const done = async (t) => { await frames(t.page, 3).catch(() => {}); const errs = [...new Set(t.errors)]; t.check(errs.length === 0, `fel i sidan (${errs.length}): ${errs.slice(0, 8).join(' ¦ ')}`); await t.ctx.close(); out.push(t); };
  const A = [1, 2, 6, 4, 5, 7].filter((p) => parts.includes(p));
  const jobs = [];
  if (A.length) jobs.push((async () => {
    const t = await openCtx(browser, size, 'safe=1&testnotis', port, size);
    const has = (p) => parts.includes(p);
    if (has(1)) await guard(t, 'del 1', del1);
    if (has(2)) await guard(t, 'del 2', del2);
    if (has(6)) await guard(t, 'del 6', del6);
    if (has(4)) await guard(t, 'del 4', del4a);
    if (has(5)) await guard(t, 'del 5', del5);
    if (has(7)) await guard(t, 'del 7', del7);
    await done(t);
  })());
  if (parts.includes(3)) jobs.push((async () => {
    const t = await openCtx(browser, size, 'safe=1&las&testkop', port, size + '/las');
    await guard(t, 'del 3', del3);
    await done(t);
  })());
  if (parts.includes(8)) jobs.push((async () => {
    const t = await openCtx(browser, size, 'safe=1&testnotis&testkop&handelse=1', port, size + '/nytt');
    await guard(t, 'del 8', del8);
    await done(t);
  })());
  await Promise.all(jobs);
  return out;
}

const T0 = Date.now();
if (parts.includes(0)) del0();
if (parts.some((p) => p > 0)) {
  if (BILDER) fs.mkdirSync(path.join(ROOT, 'shots'), { recursive: true });
  const srv = await startServer(0), port = srv.address().port;
  const browser = await chromium.launch();
  const res = await Promise.all(sizes.map((sz) => runSize(browser, sz, port)));
  await browser.close(); srv.close();
  if (sizes.length > 1) for (const r of res.flat()) console.log(`[${r.label}]\n` + r.log.map((l) => '  ' + l).join('\n'));
}
const secs = ((Date.now() - T0) / 1000).toFixed(0);
if (noAudio.size) console.log(`Anmärkning: ${noAudio.size} ljudfiler saknas i audio/ (syntljuden används): ${[...noAudio].slice(0, 6).join(', ')}${noAudio.size > 6 ? ' …' : ''}`);
if (fails.length) {
  const uniq = [...new Set(fails)];
  console.log(`\nSPELPROVET UNDERKÄNT: ${uniq.length} fel av ${checks} kontroller (${secs} s)`);
  for (const f of uniq.slice(0, 120)) console.log('  ✗ ' + f);
  if (uniq.length > 120) console.log(`  … och ${uniq.length - 120} till`);
  process.exit(1);
}
console.log(`\nSPELPROVET GODKÄNT: ${checks} kontroller, storlekar ${sizes.join(', ')}, delar ${parts.join(',')} (${secs} s)`);
