// Gör alla banor: node tools/banor.mjs  → js/banor.js (rummen + dagens rabatter). Samma frön ger samma banor.
// Varje bana har exakt en lösning som nås med logik (js/puzzle.js: generate + logicSolve); det kontrolleras
// en gång till här med countSolutions innan filen skrivs.
import fs from 'fs';
import { generate, countSolutions, pack, unpack } from '../js/puzzle.js';

const pick = (a, i) => a[i % a.length];
// [från bana (1-baserat), { w, h, kinds|mix, maxProbes, minProbes, maxGiven, density }]
const PLAN = {
  orangery: [
    [1, { w: 3, h: 3, kinds: 'S', maxZero: 3 }], [2, { w: 4, h: 4, kinds: 'S' }], [4, { w: 5, h: 4, kinds: 'S' }], [5, { w: 5, h: 5, kinds: 'S' }],
    [6, { w: 4, h: 4, kinds: 'SF' }], [7, { w: 5, h: 5, kinds: 'SF' }], [11, { w: 5, h: 6, kinds: 'SF' }],
    [14, { w: 5, h: 5, kinds: 'SM' }], [15, { w: 5, h: 5, kinds: 'SFM' }], [25, { w: 5, h: 6, kinds: 'SFM', maxProbes: 1 }],
    [35, { w: 6, h: 6, kinds: 'SFM', maxProbes: 2 }], [47, { w: 6, h: 7, kinds: 'SFM', maxProbes: 3, minProbes: 1 }],
  ],
  pond: [
    [1, { w: 4, h: 4, kinds: 'SL' }], [2, { w: 5, h: 5, kinds: 'SL' }], [4, { w: 5, h: 5, mix: ['SFL', 'SML', 'FML'] }],
    [11, { w: 6, h: 6, mix: ['SFL', 'SML', 'SFML', 'FML'], maxProbes: 1 }], [26, { w: 6, h: 6, mix: ['SFML', 'SFL', 'SML'], maxProbes: 2, maxGiven: 1 }],
    [36, { w: 6, h: 7, mix: ['SFML', 'SML', 'SFL'], maxProbes: 3, maxGiven: 1 }], [49, { w: 7, h: 7, mix: ['SFML', 'SFL', 'FML'], maxProbes: 3, minProbes: 1, maxGiven: 1 }],
  ],
  orchid: [
    [1, { w: 5, h: 5, kinds: 'SO', maxGiven: 1 }], [2, { w: 5, h: 5, kinds: 'SO', maxGiven: 1 }], [4, { w: 5, h: 6, mix: ['SFO', 'SMO', 'SLO'], maxGiven: 2 }],
    [11, { w: 6, h: 6, mix: ['SFO', 'SMO', 'SLO', 'SFMO'], maxProbes: 1, maxGiven: 2 }], [26, { w: 6, h: 7, mix: ['SFMO', 'SFLO', 'SMLO', 'SFO'], maxProbes: 2, maxGiven: 2 }],
    [41, { w: 7, h: 7, mix: ['SFMO', 'SFLO', 'SMLO', 'FMLO'], maxProbes: 3, maxGiven: 3 }], [53, { w: 7, h: 8, mix: ['SFMO', 'SFLO', 'SMLO'], maxProbes: 3, minProbes: 1, maxGiven: 3 }],
  ],
  cactus: [
    [1, { w: 5, h: 5, kinds: 'CF', maxGiven: 1 }], [2, { w: 5, h: 5, kinds: 'CSF', maxGiven: 1 }], [4, { w: 5, h: 6, mix: ['CSF', 'CFM', 'CSM'], maxGiven: 2 }],
    [11, { w: 6, h: 6, mix: ['CSF', 'CFM', 'CSFM', 'CFO'], maxProbes: 1, maxGiven: 2 }], [26, { w: 6, h: 7, mix: ['CSFM', 'CFMO', 'CSFL', 'CFO'], maxProbes: 2, maxGiven: 2 }],
    [41, { w: 7, h: 7, mix: ['CSFM', 'CFMO', 'CSFL', 'CSFO'], maxProbes: 3, maxGiven: 3 }], [53, { w: 7, h: 8, mix: ['CSFM', 'CFMO', 'CSFO'], maxProbes: 3, minProbes: 1, maxGiven: 3 }],
  ],
};
const N = 60, DAILY_N = 400;
const DAILY_MIX = ['SFM', 'SFL', 'SML', 'SFO', 'SFML', 'SMO', 'FML', 'SFMO', 'SLO'];

function make(o, seed, label) {
  const kinds = [...(o.kinds || o.mix[0])];
  for (let k = 0; k < 120; k++) {
    // ge efter lite i taget om det inte går: fler givna, sedan fler resonemang
    const relax = Math.floor(k / 12);
    const P = generate({ w: o.w, h: o.h, kinds, density: o.density ?? 0.36, maxZero: o.maxZero, maxProbes: (o.maxProbes ?? 0) + (relax > 1 ? 1 : 0) + (relax > 5 ? 1 : 0), minProbes: k < 8 ? (o.minProbes ?? 0) : 0, maxGiven: (o.maxGiven ?? 0) + Math.min(relax, 4), seed: seed + k * 104729, tries: 60 });
    if (P) return P;
  }
  throw new Error('gick inte: ' + label);
}
const out = { rooms: {}, daily: [] };
let stats = [];
for (const [room, plan] of Object.entries(PLAN)) {
  const list = [];
  for (let n = 1; n <= N; n++) {
    let o = null, since = 0;
    for (const [from, v] of plan) if (n >= from) { o = v; since = n - from; }
    const kinds = o.kinds || pick(o.mix, since);
    const P = make({ ...o, kinds, mix: null }, (room.charCodeAt(0) * 1000 + n) * 9973, `${room} ${n}`);
    const u = unpack(pack(P)), c = countSolutions(u, 2);
    if (c.n !== 1 || c.sol !== P.sol) throw new Error(`inte unik: ${room} ${n}`);
    list.push(pack(P));
    stats.push(`${room} ${n}: ${P.w}x${P.h} ${P.kinds.join('')} resonemang ${P.probes} givna ${Object.keys(P.given).length}`);
  }
  out.rooms[room] = list;
  console.log(room, list.length, 'banor');
}
for (let d = 0; d < DAILY_N; d++) {
  const kinds = DAILY_MIX[(d * 7 + 3) % DAILY_MIX.length], big = d % 7 === 6;   // var sjunde är större
  const P = make({ w: 6, h: big ? 7 : 6, kinds, maxProbes: big ? 2 : 1, maxGiven: kinds.includes('O') ? 2 : 1 }, 5000011 + d * 7919, 'dagens ' + d);
  const c = countSolutions(unpack(pack(P)), 2);
  if (c.n !== 1) throw new Error('inte unik: dagens ' + d);
  out.daily.push(pack(P));
}
console.log('dagens', out.daily.length);
fs.writeFileSync(new URL('../js/banor.js', import.meta.url), `// Skapad av tools/banor.mjs – ändra inte för hand. Format: js/puzzle.js unpack().\nexport const BANOR = ${JSON.stringify(out.rooms, null, 1)};\nexport const DAGENS = ${JSON.stringify(out.daily, null, 1)};\n`);
fs.writeFileSync(new URL('./banor-stat.txt', import.meta.url), stats.join('\n') + '\n');
console.log('✓ js/banor.js', (fs.statSync(new URL('../js/banor.js', import.meta.url)).size / 1e3).toFixed(0), 'kB');
