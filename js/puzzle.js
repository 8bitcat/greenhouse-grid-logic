// Pusslets regler, lösare och generator. Ren logik utan DOM: används av spelet (tips, felmarkering) och av
// tools/banor.mjs (som gör banorna). Varje bana har exakt en lösning som går att nå med logik.
//
// Rabatten: w × h rutor. Terräng per ruta: 's' sol, 'h' skugga, 'l' vedstock, 'x' sten, 'p' damm.
// Växter: S solros, F ormbunke, M flugsvamp, L näckros, O orkidé, C kaktus, T tulpan, I murgröna, P pumpa.
// Ledtrådar: antal växter per rad och kolumn, och antal av varje växt (frölådan).
//
// Reglerna (en växt = var den får stå + vad den vill ha omkring sig):
//   S  sol. Ingen annan solros runt omkring (8 rutor).
//   F  skugga. Vill ha sällskap: minst en växt intill (4 rutor).
//   M  intill en vedstock (4 rutor), sol eller skugga.
//   L  bara i damm. Ingen annan näckros intill (4 rutor).
//   O  skugga. Ensam orkidé i sin rad och sin kolumn.
//   C  sol, inte runt en damm (8 rutor). Vill stå ifred: ingen växt intill (4 rutor).
//   T  sol eller skugga. Växer i par: exakt en tulpan intill (4 rutor).
//   I  intill en sten (4 rutor), sol eller skugga. Ingen annan murgröna intill (4 rutor).
//   P  sol eller skugga. Behöver svängrum: ingen växt snett intill (de 4 hörnrutorna).

export const KINDS = ['S', 'F', 'M', 'L', 'O', 'C', 'T', 'I', 'P'];
export const KIND_ID = { S: 'sunflower', F: 'fern', M: 'mushroom', L: 'lily', O: 'orchid', C: 'cactus', T: 'tulip', I: 'ivy', P: 'pumpkin' };
const BIT = { S: 2, F: 4, M: 8, L: 16, O: 32, C: 64, T: 128, I: 256, P: 512 };
const EMPTY = 1, PLANTS = 1022;
const kindOfBit = (b) => KINDS[Math.log2(b) - 1];
const single = (m) => m && (m & (m - 1)) === 0;

export function mulberry(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// ---------- geometrin (cachad per storlek) ----------
const geoCache = new Map();
function geo(w, h) {
  const key = w + 'x' + h;
  let g = geoCache.get(key);
  if (g) return g;
  const n = w * h, n4 = [], n8 = [], nd = [];
  for (let i = 0; i < n; i++) {
    const x = i % w, y = (i / w) | 0, a = [], b = [], d = [];
    for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
      if (!dx && !dy) continue;
      const xx = x + dx, yy = y + dy;
      if (xx < 0 || yy < 0 || xx >= w || yy >= h) continue;
      b.push(yy * w + xx);
      if (!dx || !dy) a.push(yy * w + xx); else d.push(yy * w + xx);
    }
    n4.push(a); n8.push(b); nd.push(d);
  }
  g = { n, n4, n8, nd };
  geoCache.set(key, g);
  return g;
}
export const neighbors4 = (w, h, i) => geo(w, h).n4[i];
export const neighbors8 = (w, h, i) => geo(w, h).n8[i];

// ---------- vad som över huvud taget får stå i en ruta (bara terrängen) ----------
export function staticMask(P, kinds = P.kinds) {
  const { w, h, t } = P, g = geo(w, h), out = new Uint16Array(g.n);
  const has = (k) => kinds.includes(k);
  for (let i = 0; i < g.n; i++) {
    const c = t[i];
    if (c === 'l' || c === 'x') { out[i] = 0; continue; }
    let m = EMPTY;
    if (c === 'p') { if (has('L')) m |= BIT.L; out[i] = m; continue; }
    if (c === 's') {
      if (has('S')) m |= BIT.S;
      if (has('C') && !g.n8[i].some((j) => t[j] === 'p')) m |= BIT.C;
    }
    if (c === 'h') { if (has('F')) m |= BIT.F; if (has('O')) m |= BIT.O; }
    if (has('M') && g.n4[i].some((j) => t[j] === 'l')) m |= BIT.M;
    if (has('T')) m |= BIT.T;
    if (has('I') && g.n4[i].some((j) => t[j] === 'x')) m |= BIT.I;
    if (has('P')) m |= BIT.P;
    out[i] = m;
  }
  return out;
}
// får växten k över huvud taget stå i ruta i? (spelet: gråa ut omöjliga rutor, förklara fel)
export function canStand(P, i, k) { return !!(staticMask(P)[i] & BIT[k]); }

// ---------- utbredning: stryk det som inte går, tills inget mer händer. false = motsägelse ----------
function propagate(P, m) {
  const { w, h, rows, cols, count } = P, g = geo(w, h), n = g.n;
  let changed = true;
  const set = (i, v) => { if (m[i] !== v) { m[i] = v; changed = true; } };
  while (changed) {
    changed = false;
    for (let i = 0; i < n; i++) {
      const v = m[i];
      if (P.plantable[i] && !v) return false;
      if (!v) continue;
      const n4 = g.n4[i];
      if (single(v) && v !== EMPTY) {
        // bestämd växt
        if (v === BIT.S) for (const j of g.n8[i]) set(j, m[j] & ~BIT.S);
        else if (v === BIT.L) for (const j of n4) set(j, m[j] & ~BIT.L);
        else if (v === BIT.O) {
          const x = i % w, y = (i / w) | 0;
          for (let xx = 0; xx < w; xx++) if (xx !== x) set(y * w + xx, m[y * w + xx] & ~BIT.O);
          for (let yy = 0; yy < h; yy++) if (yy !== y) set(yy * w + x, m[yy * w + x] & ~BIT.O);
        } else if (v === BIT.C) for (const j of n4) set(j, m[j] & EMPTY);
        else if (v === BIT.I) for (const j of n4) set(j, m[j] & ~BIT.I);
        else if (v === BIT.P) for (const j of g.nd[i]) set(j, m[j] & EMPTY);
        if (v !== BIT.C) for (const j of n4) set(j, m[j] & ~BIT.C);
        for (const j of g.nd[i]) set(j, m[j] & ~BIT.P);
        if (v === BIT.F) {
          let can = -1, cnt = 0, sure = false;
          for (const j of n4) { if (m[j] & PLANTS) { cnt++; can = j; if (!(m[j] & EMPTY)) sure = true; } }
          if (!cnt) return false;
          if (cnt === 1 && !sure) set(can, m[can] & ~EMPTY);
        } else if (v === BIT.T) {
          let d = 0, p = 0, last = -1;
          for (const j of n4) { if (m[j] === BIT.T) d++; else if (m[j] & BIT.T) { p++; last = j; } }
          if (d > 1 || (!d && !p)) return false;
          if (d === 1) { for (const j of n4) if (m[j] !== BIT.T) set(j, m[j] & ~BIT.T); } else if (p === 1) set(last, BIT.T);
        }
      } else {
        // kandidater som inte längre går
        if (v & BIT.F) { if (!n4.some((j) => m[j] & PLANTS)) set(i, v & ~BIT.F); }
        if (m[i] & BIT.T) {
          let d = 0, p = 0;
          for (const j of n4) { if (m[j] === BIT.T) d++; else if (m[j] & BIT.T) p++; }
          if (d > 1 || (!d && !p)) set(i, m[i] & ~BIT.T);
        }
        if (m[i] & BIT.M) { /* stocken är fast: redan avgjort i staticMask */ }
      }
      if (P.plantable[i] && !m[i]) return false;
    }
    // rader och kolumner
    for (let line = 0; line < h + w; line++) {
      const isRow = line < h, need = isRow ? rows[line] : cols[line - h];
      if (need < 0) continue;                    // dold ledtråd
      let lo = 0, hi = 0;
      const len = isRow ? w : h;
      for (let k = 0; k < len; k++) { const i = isRow ? line * w + k : k * w + (line - h); const v = m[i]; if (v & PLANTS) { hi++; if (!(v & EMPTY)) lo++; } }
      if (lo > need || hi < need) return false;
      if (lo === need && hi > lo) { for (let k = 0; k < len; k++) { const i = isRow ? line * w + k : k * w + (line - h); if (m[i] & EMPTY) set(i, EMPTY); } }
      else if (hi === need && lo < hi) { for (let k = 0; k < len; k++) { const i = isRow ? line * w + k : k * w + (line - h); if (m[i] & PLANTS) set(i, m[i] & ~EMPTY); } }
    }
    // frölådan: antal av varje växt
    for (const k of P.kinds) {
      const b = BIT[k], need = count[k] | 0;
      let lo = 0, hi = 0;
      for (let i = 0; i < n; i++) { if (m[i] & b) { hi++; if (m[i] === b) lo++; } }
      if (lo > need || hi < need) return false;
      if (lo === need && hi > lo) { for (let i = 0; i < n; i++) if ((m[i] & b) && m[i] !== b) set(i, m[i] & ~b); }
      else if (hi === need && lo < hi) { for (let i = 0; i < n; i++) if (m[i] & b) set(i, b); }
    }
  }
  return true;
}

function prep(P) {
  if (!P.plantable) { P.plantable = Array.from(P.t, (c) => c !== 'l' && c !== 'x'); }
  return P;
}
// startläget: terrängen + givna växter (P.given = { index: 'S' })
function startMask(P) {
  prep(P);
  const m = staticMask(P);
  for (const [i, k] of Object.entries(P.given || {})) m[+i] = k === '.' ? EMPTY : BIT[k];
  return m;
}
const done = (P, m) => { for (let i = 0; i < m.length; i++) if (P.plantable[i] && !single(m[i])) return false; return true; };
const toSol = (m) => Array.from(m, (v) => (v > 1 && single(v) ? kindOfBit(v) : '.')).join('');

// ---------- räkna lösningar (högst max) ----------
export function countSolutions(P, max = 2) {
  let found = 0, first = null;
  const rec = (m) => {
    if (!propagate(P, m)) return;
    let best = -1, bc = 99;
    for (let i = 0; i < m.length; i++) { if (!P.plantable[i] || single(m[i])) continue; let c = 0; for (let v = m[i]; v; v &= v - 1) c++; if (c < bc) { bc = c; best = i; } }
    if (best < 0) { found++; if (!first) first = toSol(m); return; }
    for (let v = m[best]; v && found < max; v &= v - 1) { const c = m.slice(); c[best] = v & -v; rec(c); }
  };
  rec(startMask(P));
  return { n: found, sol: first };
}

// ---------- lös med logik: utbredning, och när den tar stopp «om jag ställer X här går det inte» (ett steg) ----------
// → { ok, sol, probes } – probes = antal gånger ett sådant resonemang behövdes (0 = lätt)
export function logicSolve(P, maxProbes = 99, from = null) {
  const m = from || startMask(P);
  let probes = 0;
  if (!propagate(P, m)) return { ok: false, probes, bad: true };
  while (!done(P, m)) {
    if (probes >= maxProbes) return { ok: false, probes, m };
    let hit = false;
    outer: for (let i = 0; i < m.length; i++) {
      if (!P.plantable[i] || single(m[i])) continue;
      for (let v = m[i]; v; v &= v - 1) {
        const b = v & -v, c = m.slice(); c[i] = b;
        if (!propagate(P, c)) { m[i] &= ~b; probes++; hit = true; break outer; }
      }
    }
    if (!hit) return { ok: false, probes, m };
    if (!propagate(P, m)) return { ok: false, probes, bad: true };
  }
  return { ok: true, sol: toSol(m), probes };
}

// ---------- kontroll av en ifylld rabatt: vilka växter bryter sin regel just nu? ----------
// cells: array med 'S'… eller '.' (tom) eller 'x' (spelarens märke). → { bad: Set(index), why: {index: kod} }
export function violations(P, cells) {
  prep(P);
  const { w, h } = P, g = geo(w, h), st = staticMask(P), bad = new Map();
  const isPlant = (i) => cells[i] !== '.' && cells[i] !== 'x' && cells[i] !== undefined;
  const blocked = (i) => !P.plantable[i] || cells[i] === 'x';
  for (let i = 0; i < g.n; i++) {
    if (!isPlant(i)) continue;
    const k = cells[i];
    if (!(st[i] & BIT[k])) { bad.set(i, 'place'); continue; }
    if (k === 'S' && g.n8[i].some((j) => cells[j] === 'S')) bad.set(i, 'same');
    else if ((k === 'L' || k === 'I') && g.n4[i].some((j) => cells[j] === k)) bad.set(i, 'same');
    else if (k === 'P' && g.nd[i].some(isPlant)) bad.set(i, 'diag');
    else if (k === 'O') {
      const x = i % w, y = (i / w) | 0; let dup = false;
      for (let xx = 0; xx < w; xx++) if (xx !== x && cells[y * w + xx] === 'O') dup = true;
      for (let yy = 0; yy < h; yy++) if (yy !== y && cells[yy * w + x] === 'O') dup = true;
      if (dup) bad.set(i, 'line');
    } else if (k === 'C' && g.n4[i].some(isPlant)) bad.set(i, 'crowd');
    else if (k === 'F' && g.n4[i].every(blocked)) bad.set(i, 'lonely');
    else if (k === 'T') { const d = g.n4[i].filter((j) => cells[j] === 'T').length; if (d > 1 || (d === 0 && g.n4[i].every((j) => blocked(j) || isPlant(j)))) bad.set(i, 'pair'); }
    if (k !== 'C' && !bad.has(i) && g.n4[i].some((j) => cells[j] === 'C')) bad.set(i, 'crowd');
    if (!bad.has(i) && g.nd[i].some((j) => cells[j] === 'P')) bad.set(i, 'diag');
  }
  return bad;
}
// rad- och kolumnläget: -1 för få, 0 precis, 1 för många
export function lineState(P, cells) {
  const { w, h } = P, r = [], c = [];
  const isPlant = (v) => v && v !== '.' && v !== 'x';
  for (let y = 0; y < h; y++) { let n = 0; for (let x = 0; x < w; x++) if (isPlant(cells[y * w + x])) n++; r.push(Math.sign(n - P.rows[y])); }
  for (let x = 0; x < w; x++) { let n = 0; for (let y = 0; y < h; y++) if (isPlant(cells[y * w + x])) n++; c.push(Math.sign(n - P.cols[x])); }
  return { r, c };
}
// löst = reglerna och ledtrådarna är uppfyllda (inte «likt facit»): rätt antal i varje rad och kolumn och av varje
// växt, ingen växt bryter sin regel, varje ormbunke har sällskap, varje tulpan har sin enda partner och de givna
// växterna står kvar. Banorna har exakt en sådan uppställning (tools/prov.mjs kontrollerar det med egen sökning).
export function isSolved(P, cells) {
  prep(P);
  const ls = lineState(P, cells);
  if (ls.r.some((v) => v) || ls.c.some((v) => v)) return false;
  const g = geo(P.w, P.h), cnt = {};
  const plant = (i) => !!cells[i] && cells[i] !== '.' && cells[i] !== 'x';
  for (let i = 0; i < g.n; i++) {
    if (P.given && P.given[i] && cells[i] !== P.given[i]) return false;
    if (!plant(i)) continue;
    const k = cells[i];
    cnt[k] = (cnt[k] | 0) + 1;
    if (!P.kinds.includes(k)) return false;
    if (k === 'F' && !g.n4[i].some(plant)) return false;
    if (k === 'T' && g.n4[i].filter((j) => cells[j] === 'T').length !== 1) return false;
  }
  for (const k of P.kinds) if ((cnt[k] | 0) !== (P.count[k] | 0)) return false;
  return violations(P, cells).size === 0;
}

// ---------- tips: en säker ruta ----------
// → { i, v, wrong } : v = växten som ska stå där eller '.' (inget); wrong = spelaren hade fel där
export function hint(P, cells) {
  prep(P);
  // 1. något som står fel: säg det först
  for (let i = 0; i < P.sol.length; i++) {
    const a = cells[i];
    if (a && a !== '.' && a !== 'x' && a !== P.sol[i]) return { i, v: P.sol[i], wrong: true };
    if (a === 'x' && P.sol[i] !== '.') return { i, v: P.sol[i], wrong: true };
  }
  // 2. nästa ruta som logiken ger från spelarens läge (helst en växt)
  const m = startMask(P), open = [];
  for (let i = 0; i < m.length; i++) {
    if (!P.plantable[i]) continue;
    const a = cells[i];
    if (a === 'x') m[i] = EMPTY; else if (a && a !== '.') m[i] = BIT[a]; else if (!(P.given && P.given[i])) open.push(i);
  }
  const before = m.slice();
  if (propagate(P, m)) {
    const got = open.filter((i) => single(m[i]) && !single(before[i]) || (single(m[i]) && m[i] !== EMPTY));
    const plant = got.find((i) => m[i] !== EMPTY && single(m[i]));
    if (plant !== undefined) return { i: plant, v: kindOfBit(m[plant]) };
    const empty = got.find((i) => m[i] === EMPTY && cells[i] !== 'x');
    if (empty !== undefined && open.some((i) => P.sol[i] !== '.')) return { i: empty, v: '.' };
  }
  // 3. annars en växt ur lösningen
  const rest = open.filter((i) => P.sol[i] !== '.');
  if (rest.length) return { i: rest[0], v: P.sol[rest[0]] };
  const e = open.find((i) => cells[i] !== 'x');
  return e === undefined ? null : { i: e, v: '.' };
}

// ---------- generatorn ----------
function shuffle(a, rnd) { for (let i = a.length - 1; i > 0; i--) { const j = (rnd() * (i + 1)) | 0; [a[i], a[j]] = [a[j], a[i]]; } return a; }

function makeTerrain(w, h, kinds, rnd) {
  const n = w * h, t = new Array(n).fill('s');
  // skuggan: ränder, fläckar eller diagonaler, så att sol och skugga bildar läsbara former
  const needShade = kinds.includes('F') || kinds.includes('O'), needSun = kinds.includes('S') || kinds.includes('C');
  {
    const style = (rnd() * 4) | 0, target = !needShade ? 0.25 + rnd() * 0.15 : needSun ? 0.38 + rnd() * 0.2 : 0.8;
    if (style === 0) {                       // lodräta eller vågräta ränder
      const vert = rnd() < 0.5, len = vert ? w : h; let on = rnd() < 0.5;
      for (let k = 0; k < len;) { const run = 1 + ((rnd() * 2) | 0); for (let r = 0; r < run && k < len; r++, k++) { if (on) for (let q = 0; q < (vert ? h : w); q++) t[vert ? q * w + k : k * w + q] = 'h'; } on = !on; }
    } else if (style === 1) {                // diagonala band
      const per = 3 + ((rnd() * 2) | 0), off = (rnd() * per) | 0, dir = rnd() < 0.5 ? 1 : -1, wd = 1 + ((rnd() * 2) | 0);
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if ((((x + dir * y + off) % per) + per) % per < wd) t[y * w + x] = 'h';
    } else {                                 // fläckar som växer
      let have = 0; const want = Math.round(n * target);
      const seeds = 1 + ((rnd() * 3) | 0), front = [];
      for (let s = 0; s < seeds; s++) front.push((rnd() * n) | 0);
      let guard = 0;
      while (have < want && front.length && guard++ < 500) {
        const i = front[(rnd() * front.length) | 0];
        if (t[i] !== 'h') { t[i] = 'h'; have++; }
        const nb = geo(w, h).n4[i].filter((j) => t[j] !== 'h');
        if (nb.length) front.push(nb[(rnd() * nb.length) | 0]); else front.splice(front.indexOf(i), 1);
      }
    }
    // lite brus så att mönstret inte blir helt regelbundet
    for (let k = 0; k < Math.max(1, n / 12); k++) { const i = (rnd() * n) | 0; t[i] = t[i] === 's' ? 'h' : 's'; }
    const sh = t.filter((c) => c === 'h').length;
    if (needSun && (sh < n * (needShade ? 0.25 : 0.12) || sh > n * (needShade ? 0.7 : 0.5))) return null;
  }
  const free = () => { for (let k = 0; k < 50; k++) { const i = (rnd() * n) | 0; if (t[i] === 's' || t[i] === 'h') return i; } return -1; };
  if (kinds.includes('L')) {
    const ponds = 2 + ((rnd() * Math.max(2, n / 9)) | 0); let i = free(), made = 0;
    while (made < ponds && i >= 0) {
      t[i] = 'p'; made++;
      const nb = geo(w, h).n4[i].filter((j) => t[j] === 's' || t[j] === 'h');
      i = nb.length && rnd() < 0.7 ? nb[(rnd() * nb.length) | 0] : free();
    }
  }
  if (kinds.includes('M')) { const logs = 1 + ((rnd() * Math.max(1.5, n / 14)) | 0); for (let k = 0; k < logs; k++) { const i = free(); if (i >= 0) t[i] = 'l'; } }
  if (kinds.includes('I')) { const st = 2 + ((rnd() * Math.max(1.5, n / 12)) | 0); for (let k = 0; k < st; k++) { const i = free(); if (i >= 0) t[i] = 'x'; } }
  else if (n >= 25 && rnd() < 0.5) { const st = 1 + ((rnd() * 2) | 0); for (let k = 0; k < st; k++) { const i = free(); if (i >= 0) t[i] = 'x'; } }
  return t.join('');
}

function makeSolution(P, density, rnd) {
  const { w, h } = P, g = geo(w, h), st = staticMask(P), cells = new Array(g.n).fill('.');
  const plantable = [...Array(g.n).keys()].filter((i) => st[i] & PLANTS);
  const want = Math.max(P.kinds.length + 1, Math.round(plantable.length * density));
  const ok = (i, k) => {
    if (!(st[i] & BIT[k]) || cells[i] !== '.') return false;
    if (k === 'S' && g.n8[i].some((j) => cells[j] === 'S')) return false;
    if ((k === 'L' || k === 'I') && g.n4[i].some((j) => cells[j] === k)) return false;
    if (k === 'P' ? g.nd[i].some((j) => cells[j] !== '.') : g.nd[i].some((j) => cells[j] === 'P')) return false;
    if (k === 'O') { const x = i % w, y = (i / w) | 0; for (let xx = 0; xx < w; xx++) if (cells[y * w + xx] === 'O') return false; for (let yy = 0; yy < h; yy++) if (cells[yy * w + x] === 'O') return false; }
    if (k === 'C' && g.n4[i].some((j) => cells[j] !== '.')) return false;
    if (k !== 'C' && g.n4[i].some((j) => cells[j] === 'C')) return false;
    if (k === 'T') { const d = g.n4[i].filter((j) => cells[j] === 'T'); if (d.length > 1) return false; if (d.length === 1 && g.n4[d[0]].some((j) => j !== i && cells[j] === 'T')) return false; }
    else if (g.n4[i].some((j) => cells[j] === 'T') && false) return false;
    return true;
  };
  let placed = 0;
  // jämn fördelning: varv efter varv, en växt av varje sort
  for (let round = 0; round < 40 && placed < want; round++) {
    for (const k of shuffle(P.kinds.slice(), rnd)) {
      if (placed >= want) break;
      const cand = shuffle(plantable.filter((i) => ok(i, k)), rnd);
      if (!cand.length) continue;
      cells[cand[0]] = k; placed++;
      if (k === 'T') { const nb = shuffle(g.n4[cand[0]].filter((j) => ok(j, 'T')), rnd); if (nb.length) { cells[nb[0]] = 'T'; placed++; } else { cells[cand[0]] = '.'; placed--; } }
    }
  }
  // ormbunkar utan sällskap: ge dem en granne eller ta bort dem
  for (let i = 0; i < g.n; i++) {
    if (cells[i] !== 'F' || g.n4[i].some((j) => cells[j] !== '.')) continue;
    let fixed = false;
    for (const j of shuffle(g.n4[i].slice(), rnd)) { for (const k of shuffle(P.kinds.filter((q) => q !== 'T'), rnd)) { if (ok(j, k)) { cells[j] = k; fixed = true; break; } } if (fixed) break; }
    if (!fixed) cells[i] = '.';
  }
  // slutkontroll
  for (let i = 0; i < g.n; i++) {
    if (cells[i] === 'F' && !g.n4[i].some((j) => cells[j] !== '.')) return null;
    if (cells[i] === 'T' && g.n4[i].filter((j) => cells[j] === 'T').length !== 1) return null;
    if (cells[i] === 'C' && g.n4[i].some((j) => cells[j] !== '.')) return null;
    if (cells[i] === 'P' && g.nd[i].some((j) => cells[j] !== '.')) return null;
  }
  for (const k of P.kinds) if (!cells.includes(k)) return null;
  return cells.join('');
}

// gör en bana: { w, h, t, kinds, rows, cols, count, given, sol, probes }
// opt: { w, h, kinds, density, maxProbes, minProbes, maxGiven, seed, tries }
export function generate(opt) {
  const rnd = mulberry(opt.seed || 1), tries = opt.tries || 400;
  for (let n = 0; n < tries; n++) {
    const t = makeTerrain(opt.w, opt.h, opt.kinds, rnd);
    if (!t) continue;
    const P = prep({ w: opt.w, h: opt.h, t, kinds: opt.kinds.slice(), rows: [], cols: [], count: {}, given: {} });
    const sol = makeSolution(P, opt.density ?? 0.36, rnd);
    if (!sol) continue;
    for (let y = 0; y < P.h; y++) { let c = 0; for (let x = 0; x < P.w; x++) if (sol[y * P.w + x] !== '.') c++; P.rows.push(c); }
    for (let x = 0; x < P.w; x++) { let c = 0; for (let y = 0; y < P.h; y++) if (sol[y * P.w + x] !== '.') c++; P.cols.push(c); }
    for (const k of P.kinds) P.count[k] = [...sol].filter((c) => c === k).length;
    P.sol = sol;
    // tomma rader/kolumner överallt är tråkigt
    if (P.rows.filter((c) => !c).length + P.cols.filter((c) => !c).length > (opt.maxZero ?? 2)) continue;
    let r = logicSolve(P, opt.maxProbes ?? 0);
    let given = 0;
    while (!r.ok && given < (opt.maxGiven ?? 0)) {
      // ge en växt ur lösningen (en som logiken inte når)
      let cand = r.m ? shuffle([...Array(sol.length).keys()].filter((i) => sol[i] !== '.' && !P.given[i] && (r.m[i] & (r.m[i] - 1))), rnd) : [];
      if (!cand.length) cand = shuffle([...Array(sol.length).keys()].filter((i) => sol[i] !== '.' && !P.given[i]), rnd);
      if (!cand.length) break;
      P.given[cand[0]] = sol[cand[0]]; given++;
      r = logicSolve(P, opt.maxProbes ?? 0);
    }
    if (!r.ok || r.sol !== sol) continue;
    if (r.probes < (opt.minProbes ?? 0)) continue;
    // hur mycket måste man tänka: hur många rutor är inte givna direkt av terrängen?
    delete P.plantable;
    return { ...P, probes: r.probes };
  }
  return null;
}

// packa / packa upp en bana (banorna ligger som korta strängar i js/banor.js)
export function pack(P) {
  const giv = Object.entries(P.given || {}).map(([i, k]) => i + k).join(',');
  return [P.w, P.h, P.t, P.kinds.join(''), P.rows.join(''), P.cols.join(''), P.kinds.map((k) => P.count[k]).join(','), giv, P.sol].join('|');
}
export function unpack(s) {
  const [w, h, t, kinds, rows, cols, cnt, giv, sol] = s.split('|');
  const P = { w: +w, h: +h, t, kinds: [...kinds], rows: [...rows].map(Number), cols: [...cols].map(Number), count: {}, given: {}, sol };
  cnt.split(',').forEach((c, i) => { P.count[P.kinds[i]] = +c; });
  if (giv) for (const g of giv.split(',')) P.given[parseInt(g, 10)] = g.slice(-1);
  return prep(P);
}
