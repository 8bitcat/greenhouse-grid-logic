// VECKANS TRÄDGÅRD: veckans sju dagliga rabatter (måndag–söndag). Missade dagar i veckan går att spela ikapp, och
// den som löser alla sju får en sällsynt kruka (rare_7–9, sedan tips och tillväxt). Bygger på save.daily.
import { save, persist, dayNo, dailyDone, dayMs } from './state.js';

export const weekOf = (no = dayNo()) => no - ((new Date(dayMs(no)).getUTCDay() + 6) % 7);   // veckans måndag
export const weekDays = (no = dayNo()) => Array.from({ length: 7 }, (_, i) => weekOf(no) + i);
export const weekSolved = (no = dayNo()) => weekDays(no).filter((d) => dailyDone(d)).length;
export const weekMissed = (no = dayNo()) => weekDays(no).filter((d) => d < no && !dailyDone(d)).length;
export const weekClaimed = (no = dayNo()) => !!save.vecka?.[weekOf(no)];
export const WEEK_POTS = [7, 8, 9], WEEK_TIPS = 5, WEEK_GROW = 10;
export const weekNextPot = () => WEEK_POTS.find((p) => !save.rare.includes(p)) || 0;
export const monthDay = (no) => new Date(dayMs(no)).getUTCDate();
// veckan som dagen no hör till är full → ger belöningen en gång: { pot } (0 = tips och tillväxt)
export function weekClaim(no = dayNo()) {
  if (weekClaimed(no) || weekSolved(no) < 7) return null;
  (save.vecka ||= {})[weekOf(no)] = 1;
  const pot = weekNextPot();
  if (pot) save.rare.push(pot); else { save.hints += WEEK_TIPS; save.growth += WEEK_GROW; }
  persist();
  return { pot };
}
