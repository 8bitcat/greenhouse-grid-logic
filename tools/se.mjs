// Snabb titt på en skärm: node tools/se.mjs <ut.png> [--w 390 --h 844] [--q "lang=sv&las=1"] [--seed "<js med save, m>"] [--js "<js som körs i sidan>"] [--vanta 600]
//   Sidan laddas, sparfilen sätts (seed), sidan laddas om, js körs och bilden tas. Testkrokarna finns i window.__gh.
import { chromium } from 'playwright';
import { startServer } from './serve.mjs';
const a = (n, d = null) => (process.argv.includes('--' + n) ? process.argv[process.argv.indexOf('--' + n) + 1] : d);
const PORT = 8990 + Math.floor(Math.random() * 500), srv = await startServer(PORT);
const b = await chromium.launch(), w = +a('w', 390), h = +a('h', 844);
const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 3, isMobile: true, hasTouch: true, bypassCSP: true });
const fel = []; p.on('pageerror', (e) => fel.push(e.message)); p.on('console', (m) => { if (m.type() === 'error') fel.push(m.text()); });
const url = `http://127.0.0.1:${PORT}/?safe=1&${a('q', 'lang=sv&handelse=0')}`;
await p.goto(url); await p.waitForFunction(() => window.__gh?.ready, null, { timeout: 20000 });
if (a('seed')) { await p.evaluate(async (src) => { const m = await import('/js/state.js'); new Function('save', 'm', src)(m.save, m); m.persist(); }, a('seed')); await p.goto(url); await p.waitForFunction(() => window.__gh?.ready); }
const outs = process.argv[2].split(','), jss = (a('js', '') || '').split('|||');
for (let i = 0; i < outs.length; i++) {
  if (jss[i]) { const r = await p.evaluate(async (src) => { const g = window.__gh; const AF = Object.getPrototypeOf(async function () {}).constructor; return await new AF('g', 'G', 'T', src)(g, g.G, g.G.scene?._t); }, jss[i]); if (r !== undefined) console.log('→', JSON.stringify(r)); }
  await p.waitForTimeout(+a('vanta', 600)); await p.screenshot({ path: outs[i] });
}
console.log(fel.length ? 'SIDFEL: ' + fel.join(' | ') : 'inga sidfel');
await b.close(); srv.close?.(); process.exit(0);
