// Herbariet (samlingen), märkpinnarna (kosmetika) och växthuskatten Morris.
// Herbariet: varje växt man planterat i en löst rabatt räknas. När en sort nått sitt antal får man dess kort (+1 tips).
// Fem kort ger bambupinnen, alla nio ger guldpinnen, 10 tips och 15 tillväxt. Morris flyttar in vid tre kort.
import { save, persist, ROOMS } from './state.js';
import { KINDS, unpack } from './puzzle.js';
import { BANOR } from './banor.js';

export const HERB_NEED = { S: 40, F: 40, M: 40, L: 30, O: 30, T: 30, C: 25, I: 25, P: 25 };
export const herbCount = (k) => save.herb?.[k] | 0;
export const herbHas = (k) => herbCount(k) >= HERB_NEED[k];
export const herbCards = () => KINDS.filter(herbHas).length;
export const herbFull = () => herbCards() === KINDS.length;
export const catHome = () => herbCards() >= 3;

// how = hur man får pinnen (visas tills man har den); shop = produkten som ger den
export const PINS = [
  { id: 'x', name: 'Träpinnen' },
  { id: 'bamboo', name: 'Bambupinnen', how: 'Fem kort i herbariet' },
  { id: 'gold', name: 'Guldpinnen', how: 'Fyll hela herbariet' },
  { id: 'pumpkin', name: 'Pumpapinnen', how: 'Följer med Odlarpaketet', shop: 'garden' },
  { id: 'flamingo', name: 'Flamingopinnen', how: 'Följer med Startpaketet', shop: 'start' },
];
export const hasPin = (id) => (save.pins || ['x']).includes(id);
export function setPin(id) { if (hasPin(id)) { save.pin = id; persist(); } }
const givePin = (id, out) => { if (!hasPin(id)) { (save.pins ||= ['x']).push(id); out?.push({ typ: 'pin', id }); } };

// lägger växterna i en löst rabatt (sol = lösningssträngen) till herbariet → [{ typ: 'card', k } | { typ: 'pin', id } | { typ: 'full' }]
export function addHerb(sol, quiet = false) {
  const h = (save.herb ||= {}), out = [], before = herbCards();
  for (const k of KINDS) {
    let n = 0; for (const ch of sol) if (ch === k) n++;
    if (!n) continue;
    const had = herbHas(k); h[k] = (h[k] | 0) + n;
    if (!had && herbHas(k)) { out.push({ typ: 'card', k }); if (!quiet) save.hints += 1; }
  }
  const now = herbCards();
  if (now >= 5) givePin('bamboo', out);
  if (now === KINDS.length && before < KINDS.length) { givePin('gold', out); if (!quiet) { save.hints += 10; save.growth += 15; } out.push({ typ: 'full' }); }
  return out;
}
// första starten med 1.2: det man redan löst räknas in (tyst, utan rutor och utan extra tips)
export function initHerb() {
  if (save.herbInit) return;
  save.herbInit = 1;
  for (const r of ROOMS) (save.stars[r.id] || []).forEach((s, i) => { if (s > 0 && BANOR[r.id]?.[i]) addHerb(unpack(BANOR[r.id][i]).sol, true); });
  persist();
}
