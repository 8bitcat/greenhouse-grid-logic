// Bilderna till händelsen «Vinterfesten» i App Store (In-App Event), ritade av spelets egna bilder – ingen text i bilden.
//   node tools/eventbilder.mjs   → app/store/event/vinter/kort.jpg (1920×1080) och sida.jpg (1080×1920)
// Startskärmens bakgrund (växthuset) med snö, fru Fernsby, katten Morris, pumpan, murgrönan och en gåva. Förstoras bara
// med heltal och utan utjämning (kortet ×6, sidan ×4). Motivet ligger i mitten, eftersom Apple beskär kanterna.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { startServer } from './serve.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const UT = path.join(ROOT, 'app', 'store', 'event', 'vinter');
fs.mkdirSync(UT, { recursive: true });
const PORT = 8800 + (process.pid % 90);
const srv = await startServer(PORT);
const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 402, height: 874 }, bypassCSP: true });
const page = await ctx.newPage();
for (const u of ['**/stats.8bitcat.io/**', '**/greenhouse.8bitcat.io/**', '**/appar.8bitcat.io/**', '**/8bitcat.github.io/**']) await page.route(u, (r) => r.fulfill({ status: 204, body: '' }));
await page.goto(`http://127.0.0.1:${PORT}/index.html?lang=en&handelse=1`);
for (let i = 0; i < 200 && !(await page.evaluate(() => !!window.__gh?.ready)); i++) await page.waitForTimeout(100);

// bild = { w, h (spelpunkter), k (förstoring), y0 (bakgrundens rad överst), mark (radnummer i bilden där figurerna står) }
const BILDER = { kort: { w: 320, h: 180, k: 6, y0: 160, mark: 172 }, sida: { w: 270, h: 480, k: 4, y0: -20, mark: 352 } };
for (const [namn, B] of Object.entries(BILDER)) {
  const data = await page.evaluate(async (B) => {
    const A = await import('/js/assets.js');
    const cv = document.createElement('canvas'); cv.width = B.w; cv.height = B.h;
    const c = cv.getContext('2d'); c.imageSmoothingEnabled = false;
    const bg = A.spr('title_bg'), x0 = Math.round((B.w - bg.w) / 2);
    // bakgrunden; sidorna fylls med spegelbilden av kanten och himlen ovanför med översta raden
    c.drawImage(bg.img, x0, -B.y0);
    if (B.y0 < 0) c.drawImage(bg.img, 0, 0, bg.w, 1, x0, 0, bg.w, -B.y0);
    if (x0 > 0) {
      const tmp = document.createElement('canvas'); tmp.width = B.w; tmp.height = B.h; tmp.getContext('2d').drawImage(cv, 0, 0);
      c.save(); c.translate(x0, 0); c.scale(-1, 1); c.drawImage(tmp, x0, 0, x0, B.h, 0, 0, x0, B.h); c.restore();
      c.save(); c.translate(B.w - x0, 0); c.scale(-1, 1); c.drawImage(tmp, B.w - 2 * x0, 0, x0, B.h, -x0, 0, x0, B.h); c.restore();
    }
    // lite snö på marken framför växthuset
    const mx = B.w >> 1, my = B.mark;
    const skugga = (x, w) => { c.fillStyle = 'rgba(42,28,30,0.25)'; c.fillRect(x - (w >> 1), my - 2, w, 3); c.fillRect(x - (w >> 1) + 2, my - 3, w - 4, 5); };
    const fot = (nm, x, fr = 0, dy = 0) => { const s = A.spr(nm); if (s) A.draw(c, nm, Math.round(x - s.w / 2), my - s.h + dy, fr); };
    skugga(mx - 42, 20); fot('plant_ivy', mx - 42, 9, 4);
    skugga(mx - 16, 22); fot('fernsby', mx - 16, 14);
    skugga(mx + 14, 14); fot('gift', mx + 14, 0, 1);
    skugga(mx + 40, 20); fot('plant_pumpkin', mx + 40, 9, 4);
    skugga(mx + 68, 22); fot('cat_morris', mx + 68, 2, 1);
    // snön: jämnt utspridda flingor med fasta platser (samma bild varje gång)
    let s = 4711; const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
    const n = Math.round(B.w * B.h / 420);
    for (let i = 0; i < n; i++) { const x = Math.floor(rnd() * B.w), y = Math.floor(rnd() * B.h); if (!A.draw(c, 'fx_snow', x, y, i % 2)) { c.fillStyle = '#fff8ec'; c.fillRect(x, y, 2, 2); } }
    // förstora med heltal, utan utjämning
    const ut = document.createElement('canvas'); ut.width = B.w * B.k; ut.height = B.h * B.k;
    const u = ut.getContext('2d'); u.imageSmoothingEnabled = false; u.fillStyle = '#bfe3ec'; u.fillRect(0, 0, ut.width, ut.height);
    u.drawImage(cv, 0, 0, ut.width, ut.height);
    return ut.toDataURL('image/jpeg', 0.93);
  }, B);
  const fil = path.join(UT, namn + '.jpg');
  fs.writeFileSync(fil, Buffer.from(data.split(',')[1], 'base64'));
  console.log(`✓ ${path.relative(ROOT, fil)} ${B.w * B.k}×${B.h * B.k}`);
}
await browser.close(); srv.close();
