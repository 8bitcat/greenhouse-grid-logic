// Mästarrabatterna: tio extra svåra rabatter per rum, för den som har löst rummets vanliga banor.
//   node tools/mastare.mjs  → js/mastare.js. Samma frön ger samma banor.
// Storleken är 7×8, den största som ryms på alla skärmar utan att rutorna krymps (iPad har plats för åtta rader).
// De är svårare än rummets sista banor: fler steg av resonemang (minst två) och tätare planterat.
import fs from 'fs';
import { generate, countSolutions, logicSolve, pack, unpack } from '../js/puzzle.js';

const N = 10;
// rummets sorter (alla som rummets sista banor blandar), förplanterade som mest, täthet
const PLAN = {
  orangery: { mix: ['SFM'], maxGiven: 1, density: 0.4 },
  pond: { mix: ['SFML', 'SFL', 'FML'], maxGiven: 2, density: 0.4 },
  orchid: { mix: ['SFMO', 'SFLO', 'SMLO'], maxGiven: 3, density: 0.4 },
  cactus: { mix: ['CSFM', 'CFMO', 'CSFO'], maxGiven: 3, density: 0.4 },
  meadow: { mix: ['SFMT', 'SFLT', 'SMLT'], maxGiven: 3, density: 0.42 },
  nursery: { mix: ['SFMLT', 'SFMLO', 'SFLOT'], maxGiven: 5, density: 0.44 },
  winter: { mix: ['SFMLOT', 'SFMLCT', 'SFMLOC'], maxGiven: 8, density: 0.46 },
  palm: { mix: ['SFMLOT', 'SFMLCT', 'SFMLOC'], maxGiven: 8, density: 0.5 },
  rooftop: { mix: ['SFMLOCT'], maxGiven: 12, density: 0.52 },
  rockery: { mix: ['SFMTI', 'SFLOI', 'SFMLI'], maxGiven: 5, density: 0.44 },
  patch: { mix: ['SFMTP', 'SFLOP', 'SFMCP'], maxGiven: 5, density: 0.44 },
  maze: { mix: ['SFMLOIP', 'SFMLTIP', 'SFMOCIP'], maxGiven: 11, density: 0.5 },
};
function slim(P, maxProbes) {
  for (const i of Object.keys(P.given)) {
    const k = P.given[i]; delete P.given[i];
    const r = logicSolve(unpack(pack(P)), maxProbes);
    if (!(r.ok && r.sol === P.sol)) P.given[i] = k;
  }
  P.probes = logicSolve(unpack(pack(P)), 99).probes;
  return P;
}
// Varje bana har en tidsgräns: 25 s med minst två steg av resonemang, sedan 25 s med ett, sedan utan krav och med
// fler förplanterade. Går en blandning av sorter trögt (kaktus + orkidé) byts den mot rummets nästa blandning.
function make(o, n, seed, label) {
  const t0 = Date.now();
  for (let k = 0; k < 4000; k++) {
    const sek = (Date.now() - t0) / 1000, steg = Math.floor(sek / 25);
    if (steg > 7) break;
    const kinds = o.mix[(n + Math.floor(k / 3)) % o.mix.length];
    const P = generate({ w: 7, h: 8, kinds: [...kinds], density: o.density - (steg > 3 ? 0.04 : 0), tries: 12, maxProbes: 4 + (steg > 2 ? 1 : 0), minProbes: steg < 1 ? 2 : steg < 2 ? 1 : 0, maxGiven: o.maxGiven + Math.min(6, steg * 2), seed: seed + k * 101 });
    if (P) return slim(P, 5);
  }
  throw new Error('gick inte: ' + label);
}
const CACHE = new URL('./mastare-cache.json', import.meta.url);
const cache = fs.existsSync(CACHE) ? JSON.parse(fs.readFileSync(CACHE, 'utf8')) : {};
const out = {}, stats = [];
for (const [room, o] of Object.entries(PLAN)) {
  const list = [];
  for (let n = 0; n < N; n++) {
    const ck = `${room}:${n}`;
    const P = cache[ck] ? (() => { const u = unpack(cache[ck]); u.probes = logicSolve(unpack(cache[ck]), 99).probes; return u; })() : make(o, n, (room.charCodeAt(0) * 911 + room.charCodeAt(1) * 53 + n) * 7907 + 13, `${room} ${n + 1}`);
    const c = countSolutions(unpack(pack(P)), 2);
    if (c.n !== 1 || c.sol !== P.sol) throw new Error(`inte unik: ${room} ${n + 1}`);
    if (!cache[ck]) { cache[ck] = pack(P); fs.writeFileSync(CACHE, JSON.stringify(cache)); }
    list.push(pack(P));
    fs.appendFileSync(new URL('./mastare-gang.txt', import.meta.url), `${new Date().toISOString().slice(11, 19)} ${room} M${n + 1} resonemang ${P.probes} givna ${Object.keys(P.given).length}\n`);
    stats.push(`${room} M${n + 1}: ${P.w}x${P.h} ${P.kinds.join('')} resonemang ${P.probes} givna ${Object.keys(P.given).length} växter ${[...P.sol].filter((ch) => ch !== '.').length}`);
  }
  out[room] = list;
  console.log(room, list.length, 'mästarrabatter');
}
fs.writeFileSync(new URL('../js/mastare.js', import.meta.url), `// Skapad av tools/mastare.mjs – ändra inte för hand. Format: js/puzzle.js unpack().\nexport const MASTARE = ${JSON.stringify(out, null, 1)};\n`);
fs.writeFileSync(new URL('./mastare-stat.txt', import.meta.url), stats.join('\n') + '\n');
console.log('✓ js/mastare.js');
