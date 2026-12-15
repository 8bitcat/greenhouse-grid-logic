// Prov och skärmbilder av 1.2: node tools/prov-12.mjs [--lang de]  → shots/12-*.png
// Nya rum och växter, butiken med paketen, startpaketet, samlingarna, händelsen, guiden som väntar på spelarens tryck.
import { chromium } from 'playwright';
import { startServer } from './serve.mjs';
const PORT = 8985, lang = process.argv.includes('--lang') ? process.argv[process.argv.indexOf('--lang') + 1] : 'sv';
let fel = 0; const koll = (ok, s) => { console.log((ok ? '✓ ' : '✗ ') + s); if (!ok) fel++; };
const srv = await startServer(PORT), browser = await chromium.launch();
async function sida(q, init, size = { width: 402, height: 874 }) {
  const ctx = await browser.newContext({ viewport: size, deviceScaleFactor: 3, isMobile: true, hasTouch: true, bypassCSP: true, locale: 'sv-SE' });
  if (init) await ctx.addInitScript(init);
  const page = await ctx.newPage(); const err = [];
  page.on('pageerror', (e) => err.push(String(e.stack || e).split('\n').slice(0, 3).join(' | ')));
  page.on('console', (m) => { if (m.type() === 'error' && !/audio|net::ERR/.test(m.text() + m.location().url)) err.push(m.text()); });
  for (const u of ['**/stats.8bitcat.io/**', '**/greenhouse.8bitcat.io/**', '**/appar.8bitcat.io/**', '**/8bitcat.github.io/**']) await page.route(u, (r) => r.fulfill({ status: 204, body: '' }));
  await page.goto(`http://127.0.0.1:${PORT}/index.html?lang=${lang}&${q}`);
  await page.waitForFunction(() => window.__gh?.ready, null, { timeout: 20000 });
  return { page, ctx, err };
}
const bild = async (page, namn) => { await page.waitForTimeout(500); await page.screenshot({ path: `shots/12-${lang}-${namn}.png` }); };
const G = (page, f, a) => page.evaluate(f, a);
// en spelare mitt i spelet: 150 stjärnor, tre sessioner
const MITT = () => { if (!localStorage.getItem('greenhouse.save')) localStorage.setItem('greenhouse.save', JSON.stringify({ v: 1, stars: { orangery: Array(50).fill(3) }, wins: 50, sess: 5, tut: { 'orangery:0': 1, 'orangery:1': 1, 'orangery:5': 1, 'orangery:13': 1, '*marks': 1, '*err': 1 }, hints: 3, growth: 20, days: ['2026-12-1', '2026-12-2', '2026-12-3'] })); };
{
  const { page, ctx, err } = await sida('handelse=1&testkop=1', MITT);
  await page.waitForTimeout(600);
  let s = await G(page, () => ({ menu: window.__gh.G.menus.open, save: JSON.parse(localStorage.getItem('greenhouse.save')) }));
  koll(s.menu === 'offer', `startpaketet visas en gång på startskärmen (meny: ${s.menu})`);
  await bild(page, 'erbjudande');
  koll(s.save.herb && Object.keys(s.save.herb).length >= 2 && s.save.dip.first_bloom === 1 && s.save.dip.solved_50 === 1, `det redan lösta räknas in i herbariet och diplomen (${JSON.stringify(s.save.herb)})`);
  await G(page, () => window.__gh.G.menus.hide()); await bild(page, 'start');
  await G(page, () => window.__gh.G.menus.show('shop', 'start')); await bild(page, 'butik');
  await G(page, () => window.__gh.G.menus.show('shop', 'can')); await bild(page, 'butik-nere');
  for (const [i, n] of [[0, 'herbarium'], [1, 'diplom'], [2, 'pinnar']]) { await G(page, (k) => window.__gh.G.menus.show('album', k), i); await bild(page, n); }
  await G(page, () => window.__gh.G.menus.show('event')); await bild(page, 'handelse');
  await G(page, () => window.__gh.G.menus.show('settings')); await bild(page, 'installningar');
  await G(page, () => window.__gh.G.menus.show('lang')); await bild(page, 'sprak');
  await G(page, () => { window.__gh.G.menus.hide(); window.__gh.G.goto('map', 'rockery'); }); await bild(page, 'karta-stenpartiet');
  await G(page, () => window.__gh.G.goto('map', 'patch')); await bild(page, 'karta-last');
  // Stenpartiet bana 1: guiden, sedan lösningen ruta för ruta
  await G(page, () => window.__gh.G.goto('play', { room: 'rockery', index: 0 })); await bild(page, 'stenpartiet-guide');
  for (const [room, index] of [['rockery', 0], ['rockery', 40], ['patch', 0], ['patch', 50], ['maze', 0], ['maze', 71]]) {
    const r = await G(page, ([rm, ix]) => {
      const g = window.__gh.G; g.menus.hide(); g.goto('play', { room: rm, index: ix });
      const sc = g.scene, P = sc.P; sc._t.skipTut();
      for (let i = 0; i < P.sol.length; i++) if (P.sol[i] !== '.' && !P.given[i]) { sc._t.tool = P.sol[i]; sc._t.tap(i); }
      return { solved: sc._t.solved, bad: sc._t.bad.size, kinds: P.kinds.join('') };
    }, [room, index]);
    koll(r.solved && !r.bad, `${room} ${index + 1} (${r.kinds}) går att lösa med lösningen`);
    if (index === 40 || index === 50 || index === 71) await bild(page, `${room}-${index + 1}`);
    await G(page, () => window.__step?.(1));
  }
  // en pumpa med en växt snett intill ger det nya felet
  const d = await G(page, () => { const g = window.__gh.G; g.menus.hide(); g.goto('play', { room: 'patch', index: 0 }); const sc = g.scene, P = sc.P; sc._t.skipTut(); const w = P.w; let hit = null; for (let i = 0; i < P.sol.length && !hit; i++) for (const j of [i + w + 1, i + w - 1]) if (P.t[i] !== 'x' && P.t[j] && Math.abs((j % w) - (i % w)) === 1 && P.plantable[i] && P.plantable[j] && !P.given[i] && !P.given[j]) { sc._t.tool = 'P'; sc._t.tap(i); sc._t.tap(j); hit = [...sc._t.bad.values()]; break; } return hit; });
  koll(Array.isArray(d) && d.includes('diag'), `två pumpor snett intill varandra markeras som fel (${d})`);
  await bild(page, 'pumpa-fel');
  // händelsen: uppdraget räknar och gåvan går att hämta
  const ev = await G(page, async () => { const h = await import('/js/handelse.js'); const s = (await import('/js/state.js')).save; s.ev.c = { solved: 9, daily: 1, nohint: 9, plants: 99, stars: 99 }; const tips = s.hints; const r = h.evClaim(); return { r, mer: s.hints - tips, igen: h.evClaim() }; });
  koll(ev.r && ev.mer === ev.r.tips && ev.igen === null, `händelsens gåva hämtas en gång per dag (${JSON.stringify(ev.r)})`);
  koll(!err.length, `inga fel i konsolen${err.length ? ': ' + err.slice(0, 3).join(' || ') : ''}`);
  await ctx.close();
}
{ // ny spelare: guiden på första banan väntar på att spelaren trycker på frölådan
  const { page, ctx, err } = await sida('handelse=0');
  await page.waitForTimeout(500);
  const a = await G(page, () => ({ scen: window.__gh.scene, tut: window.__gh.G.scene._t.tut?.i }));
  await page.mouse.click(200, 300); await page.waitForTimeout(300);          // första bubblan: tryck var som helst
  const b = await G(page, () => window.__gh.G.scene._t.tut?.i);
  await bild(page, 'guide-frolada');
  await page.mouse.click(200, 300); await page.waitForTimeout(300);          // andra pekar på frölådan: tryck bredvid gör ingenting
  const c2 = await G(page, () => window.__gh.G.scene._t.tut?.i);
  const pos = await G(page, () => { const g = window.__gh, r = g.G.scene._t.L.slots.S, S = g.ui.S, dpr = devicePixelRatio, ox = (innerWidth * dpr - g.ui.W * S) / 2; return [(ox + (r[0] + r[2] / 2) * S) / dpr, ((r[1] + r[3] / 2) * S) / dpr]; });
  await page.mouse.click(pos[0], pos[1]); await page.waitForTimeout(300);
  const d2 = await G(page, () => window.__gh.G.scene._t.tut?.i);
  koll(a.scen === 'play' && a.tut === 0 && b === 1 && c2 === 1 && d2 === 2, `guiden: steget som pekar på frölådan går vidare först när man trycker på den (${[a.tut, b, c2, d2]})`);
  koll(!err.length, `ny spelare: inga fel i konsolen${err.length ? ': ' + err.slice(0, 3).join(' || ') : ''}`);
  await ctx.close();
}
{ // iPad: inställningarna rullar
  const { page, ctx, err } = await sida('handelse=1&testkop=1', MITT, { width: 1032, height: 1376 });
  await G(page, () => { window.__gh.G.menus.hide(); window.__gh.G.menus.show('settings'); }); await bild(page, 'ipad-installningar');
  await G(page, () => window.__gh.G.menus.show('album', 0)); await bild(page, 'ipad-herbarium');
  await G(page, () => window.__gh.G.menus.show('shop')); await bild(page, 'ipad-butik');
  await G(page, () => window.__gh.G.menus.hide()); await bild(page, 'ipad-start');
  koll(!err.length, `iPad: inga fel i konsolen${err.length ? ': ' + err.slice(0, 3).join(' || ') : ''}`);
  await ctx.close();
}
await browser.close(); srv.close();
console.log(fel ? `PROV UNDERKÄNT (${fel} fel)` : 'PROV GODKÄNT');
process.exit(fel ? 1 : 0);
