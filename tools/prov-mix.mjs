// Mäter mixen i en bana: node tools/prov-mix.mjs [--sek 60] [--slinga ang1|ang2|sjo|djungel|hus] [--min 8 --max 16]
// Spelar en minut i en bana med de vanliga effekterna (klick, plantera, pinne, regel, blomma, tips, fel, löst …) och
// mäter miljöbussen (ängsslingan) och effektbussen var för sig, efter bussarnas egna volymer, med ungefärlig
// K-vägning (högpass 38 Hz + hylla +4 dB från 1,5 kHz, som i LUFS) i fönster om cirka 43 ms.
// Krav (Carl 16 dec): miljöljudet ska höras tydligt men ligga cirka 10–14 dB under effekterna.
// Godkänt (exit 0): medianeffekten ligger 8–16 dB över slingan, och den svagaste effekten minst 5 dB över.
import { chromium } from 'playwright';
import { startServer } from './serve.mjs';
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i > 0 ? process.argv[i + 1] : d; };
const SEK = +arg('sek', 60), SLINGA = arg('slinga', ''), PORT = 8987, MIN = +arg('min', 8), MAX = +arg('max', 16);
const srv = await startServer(PORT);
let browser; try { browser = await chromium.launch({ channel: 'chrome', args: ['--autoplay-policy=no-user-gesture-required'] }); } catch { browser = await chromium.launch({ channel: 'msedge' }); }
const ctx = await browser.newContext({ viewport: { width: 402, height: 874 }, isMobile: true, hasTouch: true, bypassCSP: true });
const page = await ctx.newPage();
for (const u of ['**/stats.8bitcat.io/**', '**/greenhouse.8bitcat.io/**', '**/appar.8bitcat.io/**', '**/8bitcat.github.io/**']) await page.route(u, (r) => r.fulfill({ status: 204, body: '' }));
await page.goto(`http://127.0.0.1:${PORT}/index.html?lang=sv`);
await page.waitForFunction(() => window.__gh?.ready, null, { timeout: 20000 });
await page.touchscreen.tap(200, 300); await page.mouse.click(200, 300);
await page.evaluate((n) => { window.__gh.G.goto('play', { room: 'orangery', index: 5 }); if (n) window.__ghSound.amb(n); }, SLINGA);
// vänta tills alla effekter och slingan är laddade och slingan har tonat in
await page.waitForFunction(() => { const s = window.__ghSound.status(); return s.loaded.length >= 23 && s.ambPlaying; }, null, { timeout: 60000 });
await page.waitForTimeout(4000);

const ut = await page.evaluate(async (SEK) => {
  const { ac, sfxBus, ambBus } = window.__ghSound.nodes();
  const tap = (node) => {
    const hp = ac.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = 38;
    const sh = ac.createBiquadFilter(); sh.type = 'highshelf'; sh.frequency.value = 1500; sh.gain.value = 4;
    const an = ac.createAnalyser(); an.fftSize = 2048; node.connect(hp); hp.connect(sh); sh.connect(an);
    const x = new Float32Array(an.fftSize);
    return () => { an.getFloatTimeDomainData(x); let s = 0; for (let i = 0; i < x.length; i++) s += x[i] * x[i]; return s / x.length; };
  };
  const mA = tap(ambBus), mS = tap(sfxBus);
  const A = [], S = [];   // [tid, effekt]
  const iv = setInterval(() => { const t = ac.currentTime; A.push([t, mA()]); S.push([t, mS()]); }, 20);
  const ORD = ['click', 'plant', 'mark', 'plant', 'click', 'dig', 'plant', 'rule', 'bloom', 'mark', 'open', 'close', 'hint', 'plant', 'fel', 'page', 'rule', 'star', 'click', 'plant', 'bloom', 'water', 'solved'];
  const slag = [];
  const t0 = ac.currentTime;
  await new Promise((r) => setTimeout(r, 3000));   // tre sekunder med bara slingan
  for (let i = 0; ac.currentTime - t0 < SEK - 3; i++) {
    const n = ORD[i % ORD.length]; slag.push([n, ac.currentTime]); window.__ghSound.play(n);
    await new Promise((r) => setTimeout(r, n === 'solved' ? 3200 : 1500));
  }
  clearInterval(iv);
  return { A, S, slag, status: window.__ghSound.status(), sr: ac.sampleRate };
}, SEK);
await Promise.race([browser.close(), new Promise((r) => setTimeout(r, 5000))]); srv.close();

const db = (p) => 10 * Math.log10(Math.max(p, 1e-12));
const med = (a) => { const b = [...a].sort((x, y) => x - y); return b[b.length >> 1]; };
const pct = (a, q) => { const b = [...a].sort((x, y) => x - y); return b[Math.min(b.length - 1, Math.floor(b.length * q))]; };
const ambP = ut.A.map((r) => r[1]);
const ambMedel = db(ambP.reduce((s, v) => s + v, 0) / ambP.length), amb10 = db(pct(ambP, 0.1)), amb90 = db(pct(ambP, 0.9));
// effektbussens grund (växthusets sus) = medianen; varje effekt = högsta fönstret inom 0,7 s efter slaget
const grund = db(med(ut.S.map((r) => r[1])));
const per = {};
for (const [n, t] of ut.slag) {
  const w = ut.S.filter((r) => r[0] >= t && r[0] < t + 0.7).map((r) => r[1]);
  if (w.length) (per[n] ||= []).push(db(Math.max(...w)));
}
const rad = Object.entries(per).map(([n, v]) => [n, med(v)]).sort((a, b) => b[1] - a[1]);
console.log(`slinga ${ut.status.amb}, gain ${ut.status.ambV}, ${ut.A.length} fönster på ${SEK} s (${ut.sr} Hz)`);
console.log(`miljöbussen:  medel ${ambMedel.toFixed(1)} dB · 10 % ${amb10.toFixed(1)} · 90 % ${amb90.toFixed(1)}`);
console.log(`effektbussen: grund (växthusets sus) ${grund.toFixed(1)} dB`);
for (const [n, v] of rad) console.log(`  ${n.padEnd(8)} ${v.toFixed(1)} dB   ${(v - ambMedel >= 0 ? '+' : '') + (v - ambMedel).toFixed(1)} dB över slingan`);
const diff = med(rad.map((r) => r[1])) - ambMedel, lagst = Math.min(...rad.map((r) => r[1])) - ambMedel;
const ok = ambP.length > 500 && ambMedel > -70 && diff >= MIN && diff <= MAX && lagst >= 5;
console.log((ok ? '✓ ' : '✗ ') + `medianeffekten ligger ${diff.toFixed(1)} dB över slingan, den svagaste ${lagst.toFixed(1)} dB (krav: ${MIN}–${MAX} dB och minst 5 dB)`);
process.exit(ok ? 0 : 1);
