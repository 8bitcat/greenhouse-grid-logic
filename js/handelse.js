// Händelsen i spelet (bonus 11): under händelsens dagar finns ett uppdrag om dagen och en gåva när det är klart.
// Datumen läses från webben (handelse.json bredvid spelet, så att nästa händelse kan startas utan nytt bygge);
// utan nät gäller den senast hämtade, annars den inbyggda. Samma händelse ligger som In-App Event i App Store.
import { save, persist } from './state.js';
import { WEB } from './config.js';
import { dayKey } from './gavor.js';

const KEY = 'greenhouse.handelse';
const RESERV = { id: 'vinter26', start: '2026-12-19', end: '2027-01-12' };   // till och med end
const giltig = (j) => !!j && /^[a-z0-9]{3,16}$/.test(j.id || '') && /^\d{4}-\d\d-\d\d$/.test(j.start || '') && /^\d{4}-\d\d-\d\d$/.test(j.end || '') && j.end >= j.start;
let H = (() => { try { const j = JSON.parse(localStorage.getItem(KEY) || 'null'); return giltig(j) ? j : RESERV; } catch { return RESERV; } })();
const test = (() => { try { const q = new URLSearchParams(location.search).get('handelse'); return q === '1' ? { id: 'prov', start: '2000-01-01', end: dayKey(Date.now() + 6 * 864e5) } : q === '0' ? { id: 'av', start: '2000-01-01', end: '2000-01-02' } : null; } catch { return null; } })();
if (test) H = test;
export function hamtaHandelse() {
  if (test) return;
  try { fetch(WEB + 'handelse.json?d=' + dayKey(), { cache: 'no-store' }).then((r) => (r.ok ? r.json() : null)).then((j) => { if (giltig(j)) { H = { id: j.id, start: j.start, end: j.end }; try { localStorage.setItem(KEY, JSON.stringify(H)); } catch { /* ok */ } } }).catch(() => {}); } catch { /* ok */ }
}
const days = (a, b) => Math.round((Date.parse(b + 'T12:00:00') - Date.parse(a + 'T12:00:00')) / 864e5);
export const evOn = (now = Date.now()) => { const d = dayKey(now); return d >= H.start && d <= H.end; };
export const evDaysLeft = (now = Date.now()) => Math.max(0, days(dayKey(now), H.end)) + 1;
export const EV_NAME = 'Vinterfesten';

// dagens uppdrag: ett i taget, i tur och ordning
export const MISSIONS = [
  { k: 'solved', n: 3, s: 'Lös {0} rabatter i dag' },
  { k: 'daily', n: 1, s: 'Lös dagens rabatt' },
  { k: 'nohint', n: 2, s: 'Lös {0} rabatter utan tips' },
  { k: 'plants', n: 25, s: 'Plantera {0} växter i lösta rabatter' },
  { k: 'stars', n: 8, s: 'Samla {0} stjärnor i dag' },
];
export const EV_STEG = [{ n: 5, tips: 5 }, { n: 10, tips: 10, grow: 20 }];
function st(now = Date.now()) {
  const d = dayKey(now); let e = save.ev;
  if (!e || e.id !== H.id) e = save.ev = { id: H.id, day: d, c: {}, got: false, n: 0 };
  else if (e.day !== d) { e.day = d; e.c = {}; e.got = false; }
  return e;
}
export const evMission = (now = Date.now()) => MISSIONS[((days(H.start, dayKey(now)) % MISSIONS.length) + MISSIONS.length) % MISSIONS.length];
export function evProgress(now = Date.now()) { const e = st(now), m = evMission(now), have = Math.min(m.n, e.c[m.k] | 0); return { m, have, done: have >= m.n, got: e.got, n: e.n }; }
export const evClaimable = (now = Date.now()) => { if (!evOn(now)) return false; const p = evProgress(now); return p.done && !p.got; };
// en löst rabatt räknas in i dagens uppdrag
export function evWin(r, plants, now = Date.now()) {
  if (!evOn(now)) return;
  const c = st(now).c;
  c.solved = (c.solved | 0) + 1; if (r.daily) c.daily = 1; if (!r.hints) c.nohint = (c.nohint | 0) + 1;
  c.plants = (c.plants | 0) + plants; c.stars = (c.stars | 0) + (r.stars | 0);
  persist();
}
// hämtar dagens gåva → { tips, grow, n, steg } eller null
export function evClaim(now = Date.now()) {
  if (!evClaimable(now)) return null;
  const e = st(now); e.got = true; e.n += 1;
  const out = { tips: e.n % 2 ? 1 : 2, grow: 4, n: e.n, steg: EV_STEG.find((s) => s.n === e.n) || null };
  if (out.steg) { out.tips += out.steg.tips || 0; out.grow += out.steg.grow || 0; }
  save.hints += out.tips; save.growth += out.grow;
  persist();
  return out;
}
