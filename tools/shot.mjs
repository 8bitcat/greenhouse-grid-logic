// Skärmbilder av spelet (Playwright): node tools/shot.mjs [--only namn] [--en] [--size mini|iphone|ipad]
//   node tools/shot.mjs --butik [--en]   App Store-bilderna ur riktigt spel (aldrig startskärmen, APPLE-FEL 2.3.3):
//   app/store/skarmbilder/<en|sv>/iphone69-N.png (1320×2868), iphone65-N.png (1242×2688), ipad-N.png (2064×2752)
//   → shots/<storlek>-<namn>.png. Scenerna ställs upp med spelets egna testkrokar (window.__gh).
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { startServer } from './serve.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(ROOT, 'shots');
fs.mkdirSync(OUT, { recursive: true });
const PORT = 8200 + (process.pid % 580);
const arg = (n) => (process.argv.includes('--' + n) ? process.argv[process.argv.indexOf('--' + n) + 1] : null);
let only = arg('only'); const lang = arg('lang') || (process.argv.includes('--en') ? 'en' : 'sv');
const SIZES = {
  iphone: { viewport: { width: 402, height: 874 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },
  mini: { viewport: { width: 375, height: 812 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },
  ipad: { viewport: { width: 1032, height: 1376 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
  iphone69: { viewport: { width: 440, height: 956 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },
  iap: { viewport: { width: 414, height: 736 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },   // 1242×2208, köpens granskningsbild
  iphone65: { viewport: { width: 414, height: 896 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },
};
// 1.1: tre av sex bilder visar det nya (Stenpartiet, herbariet, Labyrinten). --butik b = samma bilder i en annan ordning
// (det nya först) till Product Page Optimization-provet → app/store/skarmbilder/<språk>-b/.
const BUTIK = !process.argv.includes('--butik') ? null : arg('butik') === 'b' ? ['labyrint', 'herbarium', 'sten', 'pussel', 'lost', 'vaxthus_damm'] : ['pussel', 'sten', 'lost', 'herbarium', 'labyrint', 'vaxthus_damm'];
const BUTIKMAPP = arg('butik') === 'b' ? lang + '-b' : lang;
const sizes = arg('size') ? [arg('size')] : BUTIK ? ['iphone69', 'iphone65', 'ipad'] : ['iphone'];
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
// 1.2: en rad text på varje butiksbild (rapporten p1), på en träskylt i spelets egen stil överst i bilden.
// Skylten ritas med spelets egna ritfunktioner i samma pixelskala, i ytan ovanför spelets knappar (safe=…).
const RUBRIK = {
  en: { pussel: 'Every plant has a wish', sten: 'Read the signs and plant', lost: 'Solve it, watch it bloom', herbarium: 'Collect every plant', labyrint: '2,988 beds to solve', vaxthus_damm: 'Grow your greenhouse' },
  sv: { pussel: 'Varje växt har en önskan', sten: 'Läs skyltarna, plantera', lost: 'Lös den, se den blomma', herbarium: 'Samla alla växter', labyrint: '2 988 rabatter att lösa', vaxthus_damm: 'Bygg ditt växthus' },
};
const rubrik = (page, s) => page.evaluate(async (txt) => {
  const m = await import('/js/ui.js'), cv = document.querySelector('canvas'), r = cv.getBoundingClientRect();
  let o = document.getElementById('rubrik');
  if (!o) { o = document.createElement('canvas'); o.id = 'rubrik'; document.body.appendChild(o); }
  o.width = cv.width; o.height = cv.height;
  o.style.cssText = `position:fixed;left:${r.left}px;top:${r.top}px;width:${r.width}px;height:${r.height}px;pointer-events:none;z-index:99;image-rendering:pixelated`;
  const c = o.getContext('2d'), S = Math.round(cv.width / m.ui.W); c.imageSmoothingEnabled = false; c.setTransform(S, 0, 0, S, 0, 0);
  if (!txt) return 0;
  const w = Math.min(m.ui.W - 8, m.tw(txt, 'big') + 26), x = (m.ui.W - w) >> 1, y = Math.max(4, ((m.ui.safeT - 24) >> 1) + 1);
  m.nine(c, 'panel_wood', x, y, w, 24);
  m.text(c, txt, m.ui.W >> 1, y + 6, { font: 'big', align: 'center', color: '#fff8ec', shadow: '#5a3a2a' });
  return [m.tw(txt, 'big'), m.ui.W, m.ui.safeT];
}, s);

// spara-läge: stjärnor i de första n banorna i ett rum
const seed = (page, js) => page.evaluate(async (src) => { const m = await import('/js/state.js'); new Function('save', 'm', src)(m.save, m); m.persist(); }, js);
const PROGRESS = `save.stars.orangery = Array.from({length: 22}, (_, i) => (i % 4 === 2 ? 2 : 3)); save.wins = 22; save.growth = 63; save.tut = {'orangery:0':1,'orangery:1':1,'orangery:5':1,'orangery:13':1,'pond:0':1}; save.days = ['a','b','c','d']; save.placed = null; save.opened = {orangery:1,pond:1,orchid:1,cactus:1};`;
const FAR = `save.stars.orangery = Array.from({length: 60}, () => 3); save.stars.pond = Array.from({length: 40}, () => 3); save.stars.orchid = Array.from({length: 12}, () => 3); save.wins = 112; save.growth = 336; save.tut = {'orangery:0':1,'orangery:1':1,'orangery:5':1,'orangery:13':1,'pond:0':1,'orchid:0':1}; save.rare=[1,4]; save.opened = {orangery:1,pond:1,orchid:1,cactus:1};`;
const ALLT = FAR + `for (const r of ['orchid','cactus','meadow','nursery','winter','palm','rooftop']) save.stars[r] = Array.from({length: 60}, () => 3); save.stars.rockery = Array.from({length: 40}, () => 3); save.stars.patch = Array.from({length: 30}, () => 3); save.stars.maze = Array.from({length: 20}, () => 3); save.wins = 570; save.herb = {}; save.herbInit = 0; save.tut = {'orangery:0':1,'orangery:1':1,'orangery:5':1,'orangery:13':1,'pond:0':1,'orchid:0':1,'rockery:0':1,'patch:0':1,'maze:0':1,'*marks':1,'*err':1}; save.opened = Object.fromEntries(['orangery','pond','orchid','cactus','meadow','nursery','winter','palm','rooftop','rockery','patch','maze'].map((r) => [r, 1]));`;
async function solveSome(page, frac) {
  await page.evaluate((f) => {
    const sc = window.__gh.G.scene, P = sc.P, T = sc._t; T.skipTut();
    const idx = [...P.sol].map((c, i) => [c, i]).filter(([c, i]) => c !== '.' && !P.given[i]);
    const n = Math.floor(idx.length * f);
    idx.slice(0, n).forEach(([c, i]) => { T.tool = c; if (T.cells[i] !== c) T.tap(i); });
  }, frac);
}
const SCENES = {
  async forsta(page) { await wait(600); },
  async forsta2(page) { await page.mouse.click(100, 400); await page.mouse.click(100, 400); await wait(400); },
  async start(page) { await seed(page, PROGRESS); await page.reload(); await page.waitForFunction(() => window.__gh?.ready); await wait(700); },
  async pussel(page) { await seed(page, PROGRESS); await page.evaluate(() => window.__gh.G.goto('play', { room: 'orangery', index: 22 })); await wait(300); await solveSome(page, 0.6); await wait(1500); },
  async pussel_fel(page) { await seed(page, PROGRESS); await page.evaluate(() => { const G = window.__gh.G; G.goto('play', { room: 'orangery', index: 18 }); const sc = G.scene, P = sc.P, T = sc._t; let a = -1; for (let i = 0; i < P.t.length; i++) { if (P.t[i] === 's' && P.t[i + 1] === 's' && (i % P.w) < P.w - 1) { a = i; break; } } T.tool = 'S'; T.tap(a); T.tap(a + 1); }); await wait(1500); },
  async pussel_stor(page) { await seed(page, FAR); await page.evaluate(() => window.__gh.G.goto('play', { room: 'orchid', index: 55 })); await wait(300); await solveSome(page, 0.5); await wait(1500); },
  async damm(page) { await seed(page, FAR); await page.evaluate(() => window.__gh.G.goto('play', { room: 'pond', index: 40 })); await wait(300); await solveSome(page, 0.7); await wait(1500); },
  async lost(page) { await seed(page, PROGRESS); await page.evaluate(() => window.__gh.G.goto('play', { room: 'orangery', index: 22 })); await wait(300); await solveSome(page, 1); await wait(1400); },
  async lost2(page) { await wait(2600); },
  async tak(page) { await seed(page, FAR); await page.evaluate(() => window.__gh.G.goto('play', { room: 'rooftop', index: 83 })); await wait(300); await solveSome(page, 0.5); await wait(1500); },
  async sten(page) { await seed(page, ALLT); await page.evaluate(() => window.__gh.G.goto('play', { room: 'rockery', index: 40 })); await wait(300); await solveSome(page, 0.6); await wait(1500); },
  async labyrint(page) { await seed(page, ALLT); await page.evaluate(() => window.__gh.G.goto('play', { room: 'maze', index: 70 })); await wait(300); await solveSome(page, 0.55); await wait(1500); },
  async herbarium(page) { await seed(page, ALLT); await page.evaluate(async () => { const m = await import('/js/samling.js'); m.initHerb(); window.__gh.G.goto('house'); window.__gh.G.menus.show('album', 0); }); await wait(1500); },   // över växthuset, aldrig startskärmen (APPLE-FEL 2.3.3)
  async butik11(page) { await seed(page, PROGRESS); await page.evaluate(() => { window.__gh.G.goto('start'); window.__gh.G.menus.show('shop', 'garden'); }); await wait(500); },
  async karta(page) { await seed(page, PROGRESS); await page.evaluate(() => window.__gh.G.goto('map')); await wait(400); },
  async vaxthus(page) { await seed(page, PROGRESS); await page.evaluate(() => window.__gh.G.goto('house')); await wait(9000); },
  async vaxthus_damm(page) { await seed(page, FAR + 'save.placed = Object.fromEntries(Array.from({length:60},(_, i)=>["x"+i,1]));'); await page.evaluate(async () => { const h = await import('/js/house.js'); const m = await import('/js/state.js'); m.save.placed = Object.fromEntries(h.allItems().map((it) => [it.key, 1])); window.__gh.G.goto('house', 'pond'); }); await wait(1200); },
  async butik(page) { await seed(page, PROGRESS); await page.evaluate(() => { window.__gh.G.goto('start'); window.__gh.G.menus.show('shop'); }); await wait(500); },
  async gava(page) { await seed(page, PROGRESS); await page.evaluate(() => { window.__gh.G.goto('start'); window.__gh.G.menus.show('gift'); }); await wait(500); },
  async regler(page) { await seed(page, PROGRESS); await page.evaluate(() => { window.__gh.G.goto('play', { room: 'orangery', index: 22 }); window.__gh.G.scene._t.skipTut(); window.__gh.G.menus.show('rules', 'F'); }); await wait(500); },
  async installningar(page) { await page.evaluate(() => { window.__gh.G.goto('start'); window.__gh.G.menus.show('settings'); }); await wait(500); },
  async flerspel(page) { await page.evaluate(() => { window.__gh.G.goto('start'); window.__gh.G.menus.show('more'); }); await wait(700); },
  async vanner(page) { await page.evaluate(() => { window.__gh.G.goto('start'); window.__gh.G.menus.show('friends'); }); await wait(1500); },
  async paus(page) { await page.evaluate(() => { window.__gh.G.goto('play', { room: 'orangery', index: 3 }); window.__gh.G.menus.show('pause'); }); await wait(500); },
};

const srv = await startServer(PORT);
const browser = await chromium.launch();
const errors = [];
for (const sz of sizes) {
  const ctx = await browser.newContext({ ...SIZES[sz], bypassCSP: true });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => errors.push(String(e)));
  page.on('response', (r) => { if (r.status() >= 400) errors.push(r.status() + ': ' + r.url()); });
  page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
  await page.route('**/stats.8bitcat.io/**', (r) => r.fulfill({ status: 204, body: '' }));
  await page.route('**/8bitcat.github.io/**', (r) => r.fulfill({ status: 204, body: '' }));
  await page.route('**/greenhouse.8bitcat.io/**', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ ok: true, kod: 'KLM4PQ', namn: { a: 0, v: 0, n: 42 }, vanner: [{ kod: 'ABC234', namn: { a: 2, v: 1, n: 17 }, inne: true, dagens: { t: 102, h: 0, s: 3 }, svit: 9 }, { kod: 'XYZ789', namn: { a: 5, v: 4, n: 63 }, inne: false, dagens: null, svit: 0 }] }) }));
  await page.goto(`http://127.0.0.1:${PORT}/index.html?lang=${lang}&handelse=0${BUTIK ? (sz === 'ipad' ? '&safe=118' : '&safe=62') : sz === 'ipad' ? '' : '&safe=1'}`);
  await page.waitForFunction(() => window.__gh?.ready);
  if (BUTIK) {
    const dir = path.join(ROOT, 'app', 'store', 'skarmbilder', BUTIKMAPP); fs.mkdirSync(dir, { recursive: true });
    let n = 0;
    for (const name of BUTIK) { await SCENES[name](page); await wait(1500); if (await page.evaluate(() => { const M = window.__gh.G.menus; let n = 0; for (; n < 40 && (M.open === 'rules' || M.open === 'reward'); n++) M.hide(); return n; })) await wait(700); const mt = await rubrik(page, (RUBRIK[lang] || RUBRIK.en)[name] || ''); if (mt && mt[0] + 26 > mt[1] - 8) throw new Error(`texten på ${name} får inte plats (${mt})`); await page.screenshot({ path: path.join(dir, `${sz === 'ipad' ? 'ipad' : sz}-${++n}.png`) }); console.log('✓ butik', lang, sz, n, name); }
    await ctx.close(); continue;
  }
  for (const [name, f] of Object.entries(SCENES)) {
    if (only && !only.split(',').includes(name)) continue;
    await f(page);
    await page.screenshot({ path: path.join(OUT, `${sz}-${name}${lang === 'en' ? '-en' : ''}.png`) });
    console.log('✓', sz, name);
  }
  await ctx.close();
}
await browser.close(); srv.close();
if (errors.length) { console.log('FEL I SIDAN:\n' + [...new Set(errors)].slice(0, 12).join('\n')); process.exit(1); }
