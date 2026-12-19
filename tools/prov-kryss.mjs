// Prov: inga pinnar sätts av sig själva (1.2.6), inte heller för en spelare med gammal sparfil (autoX: true).
//   node tools/prov-kryss.mjs  → shots/kryss-utan.png
import { chromium } from 'playwright';
import { startServer } from './serve.mjs';
const PORT = 8987; let fel = 0; const koll = (ok, s) => { console.log((ok ? '✓ ' : '✗ ') + s); if (!ok) fel++; };
const srv = await startServer(PORT), browser = await chromium.launch();
const GAMMAL = () => { if (!localStorage.getItem('greenhouse.save')) localStorage.setItem('greenhouse.save', JSON.stringify({ v: 1, autoX: true, stars: { orangery: Array(10).fill(3) }, wins: 10, sess: 5, tut: { 'orangery:0': 1, 'orangery:1': 1, 'orangery:5': 1 }, hints: 3 })); };
for (const [namn, init] of [['gammal sparfil', GAMMAL], ['ny spelare', null]]) {
  const ctx = await browser.newContext({ viewport: { width: 402, height: 874 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true, locale: 'sv-SE' });
  if (init) await ctx.addInitScript(init);
  const page = await ctx.newPage(); const err = []; page.on('pageerror', (e) => err.push(String(e)));
  for (const u of ['**/stats.8bitcat.io/**', '**/greenhouse.8bitcat.io/**', '**/appar.8bitcat.io/**', '**/8bitcat.github.io/**']) await page.route(u, (r) => r.fulfill({ status: 204, body: '' }));
  await page.goto(`http://127.0.0.1:${PORT}/index.html?lang=sv`);
  await page.waitForFunction(() => window.__gh?.ready, null, { timeout: 20000 });
  const r = await page.evaluate(async () => {
    const G = window.__gh.G; for (let i = 0; i < 40 && G.menus.open; i++) G.menus.hide();
    G.goto('play', { room: 'orangery', index: 3 }); await new Promise((f) => setTimeout(f, 400));
    const sc = G.scene, P = sc.P; sc._t.skipTut();
    // sätt hela lösningen: varje rad och kolumn blir full
    for (let i = 0; i < P.sol.length - 0; i++) { const ch = P.sol[i]; if (ch !== '.' && !P.given[i]) { const kvar = [...P.sol].filter((c, j) => c !== '.' && !P.given[j] && sc._t.cells[j] !== c).length; if (kvar <= 1) break; sc._t.tool = ch; sc._t.tap(i); } }
    return { cells: sc._t.cells.join(''), auto: window.__gh.save.autoPinne, tut: sc._t.tut?.key || null, marks: window.__gh.save.tut['*marks'] || 0 };
  });
  koll(!r.cells.includes('x'), `${namn}: inga pinnar av sig själva (${r.cells})`);
  koll(r.auto === false && !r.tut && !r.marks, `${namn}: reglaget är av och guiden om pinnarna visas inte (${JSON.stringify(r)})`);
  await page.waitForTimeout(700); await page.screenshot({ path: `shots/kryss-utan-${init ? 'gammal' : 'ny'}.png` });
  // reglaget i inställningarna slår på dem igen
  const p = await page.evaluate(async () => { const G = window.__gh.G, sc = G.scene, P = sc.P; window.__gh.save.autoPinne = true; sc.restart(); const y = P.rows.findIndex((v, yy) => v === 1 && [...P.sol.slice(yy * P.w, yy * P.w + P.w)].some((c) => c === 'S')); if (y < 0) return null; const i = y * P.w + P.sol.slice(y * P.w, y * P.w + P.w).indexOf('S'); sc._t.tool = 'S'; sc._t.tap(i); return sc._t.cells.join(''); });
  koll(p === null || p.includes('x'), `${namn}: med «Märk färdiga rader» påslaget kommer pinnarna (${p})`);
  koll(!err.length, `${namn}: inga fel (${err.join(' | ')})`);
  await ctx.close();
}
await browser.close(); srv.close?.();
console.log(fel ? `✗ ${fel} fel` : '✓ allt rätt'); process.exit(fel ? 1 : 0);
