// Prov av delningen och «Fler spel» med spelets riktiga CSP: node tools/prov-dela.mjs
// 1. Med nät: listan kommer från appar.8bitcat.io (utan spelet självt), med Apples ikoner.
// 2. Delningen (dagens rabatt och «Bjud in») ger navigator.share texten och https://apps.apple.com/app/id<id>.
// 3. Utan nät: den inbyggda reservlistan med egna ikoner.
import { chromium } from 'playwright';
import { startServer } from './serve.mjs';
const PORT = 8983, ID = '6846836410';
let fel = 0;
const koll = (ok, s) => { console.log((ok ? '✓ ' : '✗ ') + s); if (!ok) fel++; };
const srv = await startServer(PORT);
const browser = await chromium.launch();
async function sida(utanNat) {
  const ctx = await browser.newContext({ viewport: { width: 430, height: 932 }, locale: 'sv-SE' });
  await ctx.addInitScript(() => { window.__delat = []; Object.defineProperty(navigator, 'share', { value: (d) => { window.__delat.push(d); return Promise.resolve(); }, configurable: true }); });
  const page = await ctx.newPage();
  const brott = []; page.on('console', (m) => { if (/Content Security Policy/i.test(m.text())) brott.push(m.text()); });
  await page.route('**/stats.8bitcat.io/**', (r) => r.fulfill({ status: 204, body: '' }));
  await page.route('**/greenhouse.8bitcat.io/**', (r) => r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: JSON.stringify({ ok: true, kod: 'KLM4PQ', namn: { a: 0, v: 0, n: 42 }, vanner: [] }) }));
  if (utanNat) { await page.route('**/appar.8bitcat.io/**', (r) => r.abort()); await page.route('**/*.mzstatic.com/**', (r) => r.abort()); }
  await page.goto(`http://127.0.0.1:${PORT}/`);
  // waitForFunction går inte med spelets CSP (ingen eval), därför en enkel pollning
  for (let i = 0; i < 150 && !(await page.evaluate(() => !!window.__gh?.ready)); i++) await page.waitForTimeout(200);
  await page.waitForTimeout(utanNat ? 1500 : 6000);
  return { page, ctx, brott };
}
{
  const { page, ctx, brott } = await sida(false);
  const l = await page.evaluate(() => ({ lista: window.__gh.G.moreList, ikoner: Object.keys(window.__gh.G.moreIcons).length }));
  koll(l.lista.length >= 5 && l.lista.every((m) => m.bundle && /^https:\/\/apps\.apple\.com\/(\w\w\/)?app\/id\d+/.test(m.url)), `listan från appar.8bitcat.io: ${l.lista.length} spel, alla med App Store-länk`);
  koll(!l.lista.some((m) => String(m.id) === ID || m.bundle === 'io.eightbitcat.greenhouse'), 'spelet självt står inte i listan');
  koll(l.ikoner >= l.lista.length - 1, `Apples ikoner laddade: ${l.ikoner} av ${l.lista.length}`);
  koll(!brott.length, `inga CSP-brott${brott.length ? ': ' + brott[0] : ''}`);
  await page.evaluate(() => { window.__gh.G.goto('start'); window.__gh.G.menus.show('more'); });
  await page.waitForTimeout(600); await page.screenshot({ path: 'shots/flerspel-nat.png' });
  await page.evaluate(() => window.__gh.G.shareInvite());
  await page.evaluate(() => { window.__gh.G.share('Greenhouse Grid Logic #3\n⭐⭐⭐ 1:42 · utan tips\n🟨🟦\n🟦🟨\n'); });
  await page.waitForTimeout(300);
  const d = await page.evaluate(() => window.__delat);
  koll(d.length === 2 && d.every((x) => x.url === `https://apps.apple.com/app/id6846836410`), `delningen ger App Store-länken: ${d.map((x) => x.url).join(', ')}`);
  koll(/Min vänkod: [A-Z0-9]{6}$/.test(d[0]?.text || ''), `inbjudan har vänkoden i texten: «${d[0]?.text}»`);
  koll(!d.some((x) => /8bitcat\.(io|github)/.test(JSON.stringify(x))), 'ingen 8bitcat-webbadress i det som delas');
  await ctx.close();
}
{
  const { page, ctx } = await sida(true);
  const l = await page.evaluate(() => ({ lista: window.__gh.G.moreList, ikoner: Object.keys(window.__gh.G.moreIcons).length }));
  koll(l.lista.length >= 9 && l.lista[0].namn === 'Pixelcity' && l.lista.every((m) => /apps\.apple\.com\/app\/id\d+/.test(m.url)), `utan nät: reservlistan, ${l.lista.length} spel`);
  koll(l.ikoner === l.lista.length, `utan nät: egna ikoner, ${l.ikoner} av ${l.lista.length}`);
  await page.evaluate(() => { window.__gh.G.goto('start'); window.__gh.G.menus.show('more'); });
  await page.waitForTimeout(600); await page.screenshot({ path: 'shots/flerspel-utan-nat.png' });
  await ctx.close();
}
await browser.close(); srv.close();
console.log(fel ? `PROV UNDERKÄNT (${fel} fel)` : 'PROV GODKÄNT');
process.exit(fel ? 1 : 0);
