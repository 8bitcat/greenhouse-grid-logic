// Diplomen (prestationerna) och topplistorna. Samma id:n som i Game Center (app/gamecenter/data.json): när ett diplom
// blir klart rapporteras det dit (js/gamecenter.js, tyst – gör ingenting på webben eller utan Game Center).
// Varje diplom ger 2 tips. Första starten med 1.2 delas det man redan klarat ut tyst.
import { save, persist, ROOMS, roomSolved, baseSolved, baseCount, totalStars } from './state.js';
import { gv } from './gavor.js';
import { herbFull } from './samling.js';
import { gcAchieve, gcScore } from './gamecenter.js';

export const solvedAll = () => ROOMS.reduce((a, r) => a + roomSolved(r.id), 0) + Object.keys(save.daily || {}).length;
const perfect = () => ROOMS.reduce((a, r) => a + (save.stars[r.id] || []).filter((s) => s === 3).length, 0) + Object.values(save.daily || {}).filter((d) => d.stars === 3).length;
const room = (id) => baseSolved(id) / Math.max(1, baseCount(id));   // rummets vanliga banor: mästarrabatterna krävs inte för diplomet
const streak = () => Math.max(gv.best | 0, gv.streak | 0);
export const DIPLOM = [
  { id: 'first_bloom', name: 'Första blomman', desc: 'Lös din första rabatt', v: () => solvedAll() },
  { id: 'solved_50', name: 'Gröna fingrar', desc: 'Lös 50 rabatter', v: () => solvedAll() / 50 },
  { id: 'solved_250', name: 'Trädgårdsmästare', desc: 'Lös 250 rabatter', v: () => solvedAll() / 250 },
  { id: 'solved_500', name: 'Mästerodlare', desc: 'Lös 500 rabatter', v: () => solvedAll() / 500 },
  { id: 'stars_300', name: 'Stjärnskörd', desc: 'Samla 300 stjärnor', v: () => totalStars() / 300 },
  { id: 'stars_1000', name: 'Stjärnhimmel', desc: 'Samla 1 000 stjärnor', v: () => totalStars() / 1000 },
  { id: 'perfect_100', name: 'Utan en droppe', desc: 'Lös 100 rabatter med tre stjärnor', v: () => perfect() / 100 },
  { id: 'streak_7', name: 'En vecka i växthuset', desc: 'Spela sju dagar i rad', v: () => streak() / 7 },
  { id: 'streak_30', name: 'Trogen trädgårdsvän', desc: 'Spela 30 dagar i rad', v: () => streak() / 30 },
  { id: 'orangery_done', name: 'Orangeriet blommar', desc: 'Lös alla rabatter i Orangeriet', v: () => room('orangery') },
  { id: 'rockery_done', name: 'Stenpartiets vän', desc: 'Lös alla rabatter i Stenpartiet', v: () => room('rockery') },
  { id: 'patch_done', name: 'Pumpakung', desc: 'Lös alla rabatter i Pumpalandet', v: () => room('patch') },
  { id: 'maze_done', name: 'Ut ur labyrinten', desc: 'Lös alla rabatter i Labyrinten', v: () => room('maze') },
  { id: 'herbarium', name: 'Herbariet är fullt', desc: 'Samla alla växter i herbariet', v: () => (herbFull() ? 1 : 0) },
  { id: 'daily_fast', name: 'Snabba fingrar', desc: 'Lös dagens rabatt på under en minut', v: () => (save.fast ? 1 : 0) },
];
export const DIPLOM_TIPS = 2;
export const dipHas = (id) => !!save.dip?.[id];
export const dipProgress = (d) => (dipHas(d.id) ? 1 : Math.max(0, Math.min(1, d.v())));
export const dipCount = () => DIPLOM.filter((d) => dipHas(d.id)).length;

// → de diplom som blev klara nu. quiet = dela ut utan tips (första starten med 1.2)
export function checkDiplom(quiet = false) {
  const dip = (save.dip ||= {}), rep = (save.gcP ||= {}), out = [];
  for (const d of DIPLOM) {
    const p = Math.floor(dipProgress(d) * 100);
    if (p >= 100 && !dip[d.id]) { dip[d.id] = 1; out.push(d); if (!quiet) save.hints += DIPLOM_TIPS; }
    if (p > 0 && rep[d.id] !== p) { rep[d.id] = p; gcAchieve(d.id, p).catch?.(() => {}); }
  }
  const sc = (save.gcS ||= {});
  for (const [b, v] of [['stars', totalStars()], ['solved', solvedAll()], ['streak', streak()]]) if (v > 0 && sc[b] !== v) { sc[b] = v; gcScore(b, v).catch?.(() => {}); }
  if (out.length || quiet) persist();
  return out;
}
// Game Center loggades in senare: skicka om allt (Apple tar bara emot när spelaren är inloggad)
export function resendGC() { save.gcP = {}; save.gcS = {}; checkDiplom(true); }
