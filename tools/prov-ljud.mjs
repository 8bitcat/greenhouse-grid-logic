// Prov av ljudladdningen som på iPhone: node tools/prov-ljud.mjs
// Capacitors filserver svarar ljudfiler med status 0 (ok = false). Provet låter fetch svara så för allt i audio/
// och räknar hur många filer som avkodas. Alla 23 (21 effekter/slingor + menymusiken + en ängsslinga) ska bli ljud.
// Bara en ängsslinga i taget laddas (de är långa); provet öppnar sedan en bana och ser att slingan spelas.
import { chromium } from 'playwright';
import { startServer } from './serve.mjs';
const PORT = 8986;
const srv = await startServer(PORT);
let browser; try { browser = await chromium.launch({ channel: 'chrome' }); } catch { browser = await chromium.launch({ channel: 'msedge' }); }
const ctx = await browser.newContext({ viewport: { width: 402, height: 874 }, isMobile: true, hasTouch: true, bypassCSP: true });
await ctx.addInitScript(() => {
  window.__ljud = { hamtade: 0, avkodade: 0, fel: 0, sek: 0, spelade: 0 };
  const f0 = window.fetch.bind(window);
  window.fetch = async (u, o) => {
    const r = await f0(u, o);
    if (!/\/audio\//.test(String(u))) return r;
    window.__ljud.hamtade++;
    return { ok: false, status: 0, arrayBuffer: () => r.arrayBuffer() };   // som WebViewAssetHandler på iPhone
  };
  for (const AC of [window.AudioContext, window.webkitAudioContext].filter(Boolean)) {
    const d0 = AC.prototype.decodeAudioData;
    AC.prototype.decodeAudioData = function (ab, ok, no) {
      return d0.call(this, ab, (b) => { window.__ljud.avkodade++; window.__ljud.sek += b.duration; ok && ok(b); }, (e) => { window.__ljud.fel++; no && no(e); });
    };
    const s0 = AC.prototype.createBufferSource;
    AC.prototype.createBufferSource = function () { const s = s0.call(this); const st = s.start; s.start = function (...a) { if (s.buffer && s.buffer.numberOfChannels >= 1 && s.buffer.duration > 0.6) window.__ljud.spelade++; return st.apply(s, a); }; return s; };
  }
});
const page = await ctx.newPage();
for (const u of ['**/stats.8bitcat.io/**', '**/greenhouse.8bitcat.io/**', '**/appar.8bitcat.io/**', '**/8bitcat.github.io/**']) await page.route(u, (r) => r.fulfill({ status: 204, body: '' }));
await page.goto(`http://127.0.0.1:${PORT}/index.html?lang=sv`);
await page.waitForFunction(() => window.__gh?.ready, null, { timeout: 20000 });
await page.touchscreen.tap(200, 300); await page.mouse.click(200, 300);
let s; for (let i = 0; i < 60; i++) { await page.waitForTimeout(500); s = await page.evaluate(() => window.__ljud); if (s.avkodade + s.fel >= 23) break; }
await page.waitForTimeout(1500); s = await page.evaluate(() => window.__ljud);
// in i en bana: ängsslingan ska spelas, och tillbaka i menyn ska menymusiken ta över och nästa slinga laddas
await page.evaluate(() => window.__gh.G.goto('play', { room: 'orangery', index: 5 }));
await page.waitForTimeout(2500);
const iBana = await page.evaluate(() => window.__ghSound.status());
await page.evaluate(() => window.__gh.G.goto('start'));
await page.waitForTimeout(4000);
const iMeny = await page.evaluate(() => window.__ghSound.status());
s = await page.evaluate(() => window.__ljud);
console.log(JSON.stringify(s), iBana.music, iBana.playing, iMeny.music, iMeny.loaded.filter((k) => /ang/.test(k)));
const angar = iMeny.loaded.filter((k) => /ang-humlor/.test(k));
const ok = s.hamtade === 24 && s.avkodade === 24 && s.fel === 0 && s.spelade >= 3 && /^ang[12]$/.test(iBana.music) && iBana.playing && iMeny.music === 'meny' && angar.length === 1 && !angar[0].endsWith(iBana.music.slice(-1));
console.log((ok ? '✓ ' : '✗ ') + `status 0: ${s.avkodade} av ${s.hamtade} ljudfiler avkodade (${Math.round(s.sek)} s ljud), ${s.spelade} filljud startade (musiken)`);
await Promise.race([browser.close(), new Promise((r) => setTimeout(r, 5000))]); srv.close(); process.exit(ok ? 0 : 1);
