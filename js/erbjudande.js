// Startpaketet (grundregel G2): ett billigt paket som visas en gång, tidigast i tredje sessionen och efter första lösta
// rabatten, och sedan finns i butiken i 72 timmar. Klockan startar först när App Store har gett ett pris för produkten
// (innan Apple godkänt köpet finns inget erbjudande). På webben finns inga köp och därför inget erbjudande.
import { save, persist } from './state.js';
import { kop } from './kop.js';
import { canBuy, productLive } from './shop.js';

const H72 = 72 * 3600e3;
const kan = () => canBuy() && productLive('start');
export const offerOn = (now = Date.now()) => !!save.offerT && now < save.offerT + H72 && !kop.own.start && kan();
export const offerLeft = (now = Date.now()) => Math.max(0, (save.offerT || 0) + H72 - now);
// bandet på vinstrutan: efter fem lösta banor startar erbjudandet även om spelaren inte hunnit till tredje besöket
// (de flesta nya spelare kommer aldrig dit). Samma 72 timmar, och rutan på startskärmen visas då inte en gång till.
export function offerBand(now = Date.now()) {
  if (offerOn(now)) return true;
  if (save.offerT || kop.own.start || (save.wins | 0) < 5 || !kan()) return false;
  save.offerT = now; persist();
  try { window.stats8?.h('erbjudande_band'); } catch { /* ingen statistik */ }
  return true;
}
// → true första gången villkoren är uppfyllda (då visas rutan)
export function offerStart(now = Date.now()) {
  if (save.offerT || kop.own.start || (save.sess | 0) < 3 || (save.wins | 0) < 1 || !kan()) return false;
  save.offerT = now; persist();
  try { window.stats8?.h('erbjudande_visat'); } catch { /* ingen statistik */ }
  return true;
}
