// Prov: inga kryss i rutorna (1.2.6 stängde av de automatiska pinnarna, 1.2.7 tog bort reglaget, rensade gamla sparade
// pinnar en gång och ritar standardpinnen som en trästicka). iPhone-mått 390×844.
//   node tools/prov-kryss.mjs                 → shots/kryss-efter-*.png (provar och kollar)
//   node tools/prov-kryss.mjs --rot <mapp> --fore   → shots/kryss-fore-*.png (bara bilder, t.ex. mot en utpackad äldre version)
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { chromium } from 'playwright';
const arg = (k) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : null; };
const FORE = process.argv.includes('--fore'), ROT = arg('--rot');
const { startServer } = await import(ROT ? pathToFileURL(path.resolve(ROT, 'tools/serve.mjs')).href : './serve.mjs');
const UT = (n) => `shots/kryss-${FORE ? 'fore' : 'efter'}-${n}.png`;
const PORT = 8987; let fel = 0; const koll = (ok, s) => { if (FORE) return; console.log((ok ? '✓ ' : '✗ ') + s); if (!ok) fel++; };
const srv = await startServer(PORT), browser = await chromium.launch();
// en spelare från före 1.2.6: automatiska pinnar på, guiden för de första banorna sedd
const GAMMAL = () => { if (!localStorage.getItem('greenhouse.save')) localStorage.setItem('greenhouse.save', JSON.stringify({ v: 1, autoX: true, autoPinne: true, stars: { orangery: Array(10).fill(3) }, wins: 10, sess: 5, tut: { 'orangery:0': 1, 'orangery:1': 1, 'orangery:5': 1, '*marks': 1 }, hints: 3 })); };
const ROUTES = ['**/stats.8bitcat.io/**', '**/greenhouse.8bitcat.io/**', '**/appar.8bitcat.io/**', '**/8bitcat.github.io/**'];
const vanta = (page) => page.waitForFunction(() => window.__gh?.ready, null, { timeout: 20000 });
const stang = (page) => page.evaluate(() => { const G = window.__gh.G; for (let i = 0; i < 40 && G.menus.open; i++) G.menus.hide(); });
// canvasens punkt → skärmens punkt (samma räkning som prov-12)
// tryck mitt på en bricka i frölådan (k = 'x' för märkpinnen, null = rabattens första växt)
const bricka = async (page, k) => {
  const p = await page.evaluate((k) => { const g = window.__gh, sc = g.G.scene, r = sc._t.L.slots[k || sc.P.kinds[0]], S = g.ui.S, dpr = devicePixelRatio, ox = (innerWidth * dpr - g.ui.W * S) / 2; return [(ox + (r[0] + r[2] / 2) * S) / dpr, ((r[1] + r[3] / 2) * S) / dpr]; }, k);
  await page.mouse.click(p[0], p[1]); await page.waitForTimeout(250);
};

async function ny() {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true, locale: 'sv-SE' });
  const page = await ctx.newPage(); const err = []; page.on('pageerror', (e) => err.push(String(e)));
  for (const u of ROUTES) await page.route(u, (r) => r.fulfill({ status: 204, body: '' }));
  return { ctx, page, err };
}

// 1) Gammal sparfil med pinnar i den påbörjade rabatten
{
  // först görs sparfilen: en påbörjad rabatt med pinnar (som de som kom av sig själva före 1.2.6)
  let sparfil;
  { const { ctx, page } = await ny();
    await ctx.addInitScript(GAMMAL);
    await page.goto(`http://127.0.0.1:${PORT}/index.html?lang=sv`); await vanta(page); await stang(page);
    sparfil = await page.evaluate(async () => {
      const g = window.__gh, G = g.G; G.goto('play', { room: 'orangery', index: 3 }); await new Promise((f) => setTimeout(f, 400));
      const sc = G.scene, P = sc.P; sc._t.skipTut();
      const vaxt = [...P.sol].findIndex((c, i) => c !== '.' && !P.given[i]); sc._t.tool = P.sol[vaxt]; sc._t.tap(vaxt);
      sc._t.tool = 'x'; let k = 0; for (let i = 0; i < P.sol.length && k < 8; i++) if (P.sol[i] === '.' && P.plantable[i] && !P.given[i] && sc._t.cells[i] === '.') { sc._t.tap(i); k++; }
      const s = JSON.parse(JSON.stringify(g.save)); delete s.v2kryss; s.autoPinne = true; s.autoX = true; s.tut = { 'orangery:0': 1, 'orangery:1': 1, 'orangery:5': 1, '*marks': 1 }; return JSON.stringify(s);
    });
    await ctx.close(); }
  const { ctx, page, err } = await ny();
  await ctx.addInitScript((s) => { if (!localStorage.getItem('greenhouse.save')) localStorage.setItem('greenhouse.save', s); }, sparfil);
  await page.goto(`http://127.0.0.1:${PORT}/index.html?lang=sv`); await vanta(page); await stang(page);
  const r = await page.evaluate(async () => {
    const g = window.__gh, G = g.G, fore = { cur: g.save.cur?.cells, v2: g.save.v2kryss, auto: g.save.autoPinne };
    G.goto('play', { room: 'orangery', index: 3 }); await new Promise((f) => setTimeout(f, 700));
    return { ...fore, cells: G.scene._t.cells.join(''), tut: G.scene._t.tut?.key || null };
  });
  await page.waitForTimeout(400); await page.screenshot({ path: UT('gammal-sparfil') });
  koll(r.cur && !r.cur.includes('x') && !r.cells.includes('x'), `gammal sparfil: pinnarna är borta ur den påbörjade rabatten (${r.cur} → ${r.cells})`);
  koll(r.v2 === 1 && r.auto === false, `gammal sparfil: rensningen är gjord en gång (v2kryss ${r.v2}) och autoPinne är av (${r.auto})`);
  // en full rad ger inga pinnar
  const p = await page.evaluate(async () => {
    const sc = window.__gh.G.scene, P = sc.P;
    for (let i = 0; i < P.sol.length; i++) { const ch = P.sol[i]; if (ch !== '.' && !P.given[i] && sc._t.cells[i] !== ch) { const kvar = [...P.sol].filter((c, j) => c !== '.' && !P.given[j] && sc._t.cells[j] !== c).length; if (kvar <= 1) break; sc._t.tool = ch; sc._t.tap(i); } }
    return sc._t.cells.join('');
  });
  koll(!p.includes('x'), `gammal sparfil: inga pinnar av sig själva när raderna blir fulla (${p})`);
  // märkpinnen väljs första gången: fru Fernsby förklarar den
  await bricka(page, 'x');
  await page.waitForTimeout(500);
  const t1 = await page.evaluate(() => ({ tut: window.__gh.G.scene._t.tut?.key || null, tool: window.__gh.G.scene._t.tool }));
  await page.screenshot({ path: UT('pinne-forsta-gangen') });
  koll(t1.tut === '*pin' && t1.tool === 'x', `märkpinnen första gången: guiden «*pin» visas (${JSON.stringify(t1)})`);
  await page.mouse.click(195, 300); await page.waitForTimeout(300);
  // sätt pinnar med märkpinnen och visa hur de ser ut
  const m = await page.evaluate(() => { const sc = window.__gh.G.scene, P = sc.P; let k = 0; for (let i = 0; i < P.sol.length && k < 4; i++) if (P.sol[i] === '.' && P.plantable[i] && !P.given[i] && sc._t.cells[i] === '.') { sc._t.tap(i); k++; } return { cells: sc._t.cells.join(''), tut: sc._t.tut?.key || null, seen: window.__gh.save.tut['*pin'] }; });
  await page.waitForTimeout(400); await page.screenshot({ path: UT('egna-pinnar') });
  koll(m.cells.includes('x') && !m.tut && m.seen === 1, `märkpinnen sätter en pinne och guiden är sedd (${JSON.stringify(m)})`);
  // andra gången: ingen guide
  await bricka(page, null);
  await stang(page);
  await bricka(page, 'x');
  const t2 = await page.evaluate(() => ({ tut: window.__gh.G.scene._t.tut?.key || null, tool: window.__gh.G.scene._t.tool }));
  koll(t2.tool === 'x' && !t2.tut, `märkpinnen andra gången: ingen guide (${JSON.stringify(t2)})`);
  // inställningarna: reglaget «Märk färdiga rader» finns inte längre
  await page.evaluate(() => window.__gh.G.menus.show('settings')); await page.waitForTimeout(500);
  await page.screenshot({ path: UT('installningar') });
  // efter en omladdning rensas inga egna pinnar igen
  await page.evaluate(() => { const G = window.__gh.G; G.menus.hide(); });
  await page.reload(); await vanta(page);
  const e = await page.evaluate(() => window.__gh.save.cur?.cells || '');
  koll(e.includes('x'), `spelarens egna pinnar ligger kvar efter omstart (${e})`);
  koll(!err.length, `gammal sparfil: inga fel (${err.join(' | ')})`);
  await ctx.close();
}

// 2) Ny spelare: första rabatten med guiden, sedan andra banans guide som visar märkpinnen
{
  const { ctx, page, err } = await ny();
  await page.goto(`http://127.0.0.1:${PORT}/index.html?lang=sv`); await vanta(page);
  await page.waitForTimeout(600); await page.screenshot({ path: UT('ny-spelare-start') });
  const r = await page.evaluate(async () => {
    const g = window.__gh, G = g.G; for (let i = 0; i < 40 && G.menus.open; i++) G.menus.hide();
    G.goto('play', { room: 'orangery', index: 0 }); await new Promise((f) => setTimeout(f, 400));
    const sc = G.scene, P = sc.P; sc._t.skipTut();
    for (let i = 0; i < P.sol.length; i++) if (P.sol[i] !== '.' && !P.given[i]) { sc._t.tool = P.sol[i]; sc._t.tap(i); }
    return { cells: sc._t.cells.join(''), solved: sc._t.solved, v2: g.save.v2kryss, auto: g.save.autoPinne };
  });
  koll(!r.cells.includes('x') && r.solved && r.v2 === 1 && r.auto === false, `ny spelare: första rabatten löst utan pinnar (${JSON.stringify(r)})`);
  // andra banan: guiden pekar på märkpinnen (spelaren trycker på den)
  await page.evaluate(async () => { const G = window.__gh.G; for (let i = 0; i < 40 && G.menus.open; i++) G.menus.hide(); window.__gh.save.wins = Math.max(1, window.__gh.save.wins); G.goto('play', { room: 'orangery', index: 1 }); await new Promise((f) => setTimeout(f, 600)); });
  await page.screenshot({ path: UT('ny-spelare-guide-pinne') });
  const g1 = await page.evaluate(() => window.__gh.G.scene._t.tut?.key || null);
  await bricka(page, 'x');
  const g2 = await page.evaluate(() => ({ tut: window.__gh.G.scene._t.tut?.key || null, tool: window.__gh.G.scene._t.tool }));
  koll(g1 === 'orangery:1' && g2.tut === 'orangery:1', `ny spelare: andra banans guide visar märkpinnen (${g1}, ${JSON.stringify(g2)})`);
  koll(!err.length, `ny spelare: inga fel (${err.join(' | ')})`);
  await ctx.close();
}
await browser.close(); srv.close?.();
if (FORE) console.log('bilderna före är tagna'); else console.log(fel ? `✗ ${fel} fel` : '✓ allt rätt');
process.exit(fel ? 1 : 0);
