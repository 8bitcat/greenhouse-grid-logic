// Pusselscenen: rabatten, frölådan, tipsen och blomningen när rabatten är löst.
import { ui, C, text, tw, nine, roundButton, wrap, lineH, fmtTime, icon } from './ui.js';
import { draw, drawFoot, animFrame, animLen, spr } from './assets.js';
import { play, ambience } from './sound.js';
import { t } from './i18n.js';
import { KIND_ID, violations, lineState, isSolved, hint as findHint, canStand } from './puzzle.js';
import { save, persist, getLevel, getDaily, tickHints, recordWin, ROOMS, levelLabel } from './state.js';
import { hasKey } from './kop.js';
import { RULES, TUTORIAL } from './texts.js';

const T = 24;
const hash = (x, y) => (((x * 73856093) ^ (y * 19349663)) >>> 0);

export function makePlay(G, spec) {
  const daily = spec.daily !== undefined;
  const P = daily ? getDaily(spec.daily) : getLevel(spec.room, spec.index);
  const snabb = !!spec.snabb;                       // Snabbrabatten: tre minuter, bana efter bana, inget sparas på banan
  const key = snabb ? 'snabb' : daily ? 'd' + spec.daily : spec.room + ':' + spec.index;
  const n = P.w * P.h;
  let cells = Array.from({ length: n }, (_, i) => P.given[i] || '.');
  let hintsUsed = 0, secs = 0;
  if (!snabb && save.cur && save.cur.key === key && save.cur.cells?.length === n) { cells = [...save.cur.cells]; hintsUsed = save.cur.h | 0; secs = save.cur.t | 0; }
  const born = new Float32Array(n).fill(-9);        // när växten planterades (för gro-animationen)
  const glow = new Float32Array(n).fill(-9);        // tipsets glöd
  const history = [];
  let tool = P.kinds[0], time = 0, bad = new Map(), lines = lineState(P, cells), solvedAt = -1, winShown = false;
  let lastChange = 0, nudged = false, toast = null, shake = { k: null, t: -9 };
  const parts = [];
  const tutKey = daily || snabb ? null : spec.room + ':' + spec.index;
  let tut = TUTORIAL[tutKey] && !save.tut[tutKey] ? { steps: TUTORIAL[tutKey], i: 0, key: tutKey } : null;
  // guiderna som kommer när något händer första gången: pinnarna som dyker upp ('*marks') och det röda märket ('*err')
  let noEvent = snabb;
  function eventTut(k) { if (noEvent || tut || save.tut[k] || solvedAt >= 0 || !TUTORIAL[k]) return false; tut = { steps: TUTORIAL[k], i: 0, key: k }; drag = null; play('open'); return true; }
  // varför en växt inte trivs (visas när det röda märket kommer)
  const whyText = (i) => { const w = bad.get(i), k = cells[i]; return w === 'same' ? (k === 'L' ? t('Två näckrosor ligger precis intill varandra.') : k === 'I' ? t('Två murgrönor står precis intill varandra.') : t('Två solrosor står för nära varandra.')) : w === 'diag' ? t('Pumpan behöver svängrum: ingen växt snett intill.') : w === 'line' ? t('Två orkidéer står i samma rad eller kolumn.') : w === 'crowd' ? t('Kaktusen vill stå ifred: ingen växt precis intill.') : w === 'lonely' ? t('Ormbunken får inget sällskap där.') : w === 'pair' ? t('Tulpaner växer i par: precis en tulpan intill.') : null; };
  let fern = { anim: 'idle', t0: 0 }, tutTool = null;
  // en växt som spelaren aldrig har mött (dagens rabatt, händelser, nya rum utan guide) får sitt regelkort när banan öppnas
  if (!save.seenK) { save.seenK = { S: 1 }; if (save.wins > 0) for (const r of ROOMS) if ((save.stars[r.id] || []).some((v) => v > 0)) for (const k of r.plants) save.seenK[k] = 1; if (save.wins > 5) for (const k of 'SFM') save.seenK[k] = 1; }
  let nyVaxt = P.kinds.find((k) => !save.seenK[k]) || null;
  for (const k of P.kinds) save.seenK[k] = 1;
  if (tut || snabb) nyVaxt = null;                             // banans egen guide förklarar växten
  let drag = null, toolT = -9, lastTool = null;        // när verktyget byttes (studsen och regelremsan som glider in)
  const L = {};                                       // layouten (räknas om varje bildruta)

  const placed = (k) => cells.reduce((a, c) => a + (c === k ? 1 : 0), 0);
  const left = (k) => P.count[k] - placed(k);
  const isPlant = (c) => c !== '.' && c !== 'x';
  const setFern = (a) => { fern = { anim: a, t0: time }; };
  const say = (s, life = 2.6) => { toast = { s, life }; };
  const remember = () => { if (snabb) return; save.cur = { key, cells: cells.join(''), h: hintsUsed, t: Math.round(secs) }; persist(); };

  function refresh(sound = true, keep = true) {
    const before = lines;
    bad = violations(P, cells); lines = lineState(P, cells);
    if (sound) {
      let ok = false;
      lines.r.forEach((v, i) => { if (v === 0 && before.r[i] !== 0 && P.rows[i] > 0) ok = true; });
      lines.c.forEach((v, i) => { if (v === 0 && before.c[i] !== 0 && P.cols[i] > 0) ok = true; });
      if (ok && !bad.size) play('rule', { delay: 0.08 });
    }
    lastChange = time;
    if (solvedAt < 0 && isSolved(P, cells)) { solvedAt = time; drag = null; setFern('cheer'); G.st8Once?.('forsta_rabatt'); }
    if (keep) remember();
  }
  // när en rad eller kolumn har fått alla sina växter: märk resten. Avstängt från början sedan 1.2.6 (Carl 19 dec: «kryssen som blir
  // i rutorna är det ingen som förstår»), slås på med «Märk färdiga rader» i inställningarna. Fältet hette autoX och var på.
  function autoMark(rec) {
    if (!save.autoPinne) return;
    if (key === 'orangery:0' && !save.wins) return;   // allra första rabatten: spelaren sätter båda solrosorna själv, pinnarna förklaras på nästa
    const ls = lineState(P, cells);
    const mark = (i) => { if (cells[i] === '.' && P.plantable[i]) { rec.push([i, '.']); cells[i] = 'x'; } };
    ls.r.forEach((v, y) => { if (v === 0) for (let x = 0; x < P.w; x++) mark(y * P.w + x); });
    ls.c.forEach((v, x) => { if (v === 0) for (let y = 0; y < P.h; y++) mark(y * P.w + x); });
  }
  function setCell(i, v, rec) {
    if (cells[i] === v) return false;
    const was = cells[i];
    rec.push([i, was]); cells[i] = v;
    if (isPlant(v)) { born[i] = time; puff(i); }
    else if (v === '.') lyft(i, was);
    return true;
  }
  const cellXY = (i) => [L.bx + (i % P.w) * T, L.by + ((i / P.w) | 0) * T];
  function puff(i) { const [x, y] = cellXY(i); parts.push({ s: 'dust', x: x + 8, y: y + 14, vx: 0, vy: -4, life: 0.45, fps: 9 }); }
  // det som tas bort: växten dras upp ur jorden med en jordpuff, pinnen faller omkull
  function lyft(i, was) {
    if (!L.bx && L.bx !== 0) return;
    const [x, y] = cellXY(i);
    if (isPlant(was)) { const nm = 'plant_' + KIND_ID[was]; parts.push({ s: nm, fr: animFrame(nm, 'idle', 0), x, y: y - 8, vx: 0, vy: -46, life: 0.26, fade: 0.26 }); puff(i); }
    else if (was === 'x') parts.push({ s: spr('mark_' + (save.pin || 'x')) ? 'mark_' + (save.pin || 'x') : 'mark_x', fr: 0, x, y, vx: 14, vy: 30, life: 0.2, fade: 0.2 });
  }
  function petals(i, many = 5) {
    const [x, y] = cellXY(i);
    for (let k = 0; k < many; k++) parts.push({ s: 'petal_' + 'abcd'[(Math.random() * 4) | 0], x: x + 6 + Math.random() * 12, y: y + 2 + Math.random() * 8, vx: (Math.random() - 0.5) * 30, vy: -20 - Math.random() * 25, g: 60, life: 0.9 + Math.random() * 0.6, fps: 8 });
  }

  function apply(i, first) {
    if (solvedAt >= 0 || tut) return;
    if (!P.plantable[i] || P.given[i]) { if (first) play('fel'); return; }
    const rec = [], cur = cells[i];
    if (tool === 'x' || tool === 'e') {
      if (first) drag.mode = tool === 'e' ? 'erase' : cur === 'x' ? 'unmark' : 'mark';
      if (drag.mode === 'erase' && cur !== '.') { setCell(i, '.', rec); play(isPlant(cur) ? 'dig' : 'mark'); }
      else if (drag.mode === 'mark' && cur === '.') { setCell(i, 'x', rec); play('mark'); }
      else if (drag.mode === 'unmark' && cur === 'x') { setCell(i, '.', rec); play('mark'); }
    } else if (first) {
      if (cur === tool) { setCell(i, '.', rec); play('dig'); }
      else if (!canStand(P, i, tool)) { play('fel'); say(t(RULES[tool].where)); shake = { k: 'cell', i, t: time }; return; }
      else if (left(tool) <= 0) { play('fel'); say(t('Fröna är slut för den här växten.')); shake = { k: tool, t: time }; return; }
      else { setCell(i, tool, rec); play('plant'); autoMark(rec); }
    }
    if (rec.length) {
      const was = new Set(bad.keys());
      history.push(rec); if (history.length > 200) history.shift(); refresh();
      const fresh = [...bad.keys()].find((j) => !was.has(j));
      if (fresh !== undefined && solvedAt < 0) { const s = whyText(fresh); if (s) say(s, 3.4); }
      if (rec.length > 1 && rec.some((r) => cells[r[0]] === 'x') && isPlant(cells[i])) eventTut('*marks');   // pinnarna kom av sig själva
      else if (fresh !== undefined) eventTut('*err');
    }
  }
  function undo() {
    if (solvedAt >= 0 || !history.length) { play('fel'); return; }
    const rec = history.pop();
    for (let k = rec.length - 1; k >= 0; k--) { const [i, v] = rec[k], was = cells[i]; cells[i] = v; if (v === '.') lyft(i, was); else if (isPlant(v) && was !== v) { born[i] = time; } }
    play('dig'); refresh(false);
  }
  // gratis = guidens tips: kostar ingen droppe och sänker inte stjärnorna
  function useHint(gratis = false) {
    if (solvedAt >= 0 || (tut && !gratis)) return;
    tickHints();
    if (!gratis && !hasKey() && save.hints <= 0) { play('fel'); G.st8Once?.('tips_slut'); G.menus.show('nohints'); return; }
    const h = findHint(P, cells);
    if (!h) return;
    const rec = [];
    setCell(h.i, h.v === '.' ? 'x' : h.v, rec);
    if (isPlant(cells[h.i])) autoMark(rec);
    history.push(rec);
    glow[h.i] = time; if (!gratis) hintsUsed++;
    if (!gratis && !hasKey()) { save.hints--; if (!save.hintT && save.hints < 3) save.hintT = Date.now(); }
    play('hint'); setFern('water');
    const [x, y] = cellXY(h.i);
    for (let k = 0; k < 4; k++) parts.push({ s: 'fx_drop', x: x + 4 + k * 4, y: y - 14 - k * 3, vx: 0, vy: 50, life: 0.35, fps: 8 });
    say(h.wrong ? t('Den där stod fel. Så här ska det vara.') : h.v === '.' ? t('Här kan ingenting stå.') : t('Här trivs den!'));
    G.st8Once?.('forsta_tips');
    refresh(false);
  }
  function restart() { history.length = 0; cells = Array.from({ length: n }, (_, i) => P.given[i] || '.'); born.fill(-9); refresh(false); }

  // ---------- layout ----------
  function layout() {
    const W = ui.W, H = ui.H;
    L.top = ui.safeT + 3;
    L.trayY = H - ui.safeB - 46;
    L.ruleY = L.trayY - 23;
    const bw = P.w * T, bh = P.h * T;
    L.bx = Math.round((W - bw) / 2 + 8);
    const areaTop = L.top + 30, areaBot = L.ruleY - 6;
    const free = areaBot - areaTop - (bh + 22);
    // små rabatter läggs nära frölådan (44 px luft), så att tummen når och den tomma ytan hamnar bakom glasväggen
    L.by = Math.round(areaTop + 18 + Math.max(Math.max(0, free) * 0.5, free - 44));
    L.floorY = L.by - 24;
    L.bw = bw; L.bh = bh;
  }
  const cellAt = (x, y) => { const cx = Math.floor((x - L.bx) / T), cy = Math.floor((y - L.by) / T); return cx < 0 || cy < 0 || cx >= P.w || cy >= P.h ? -1 : cy * P.w + cx; };

  // ---------- rita ----------
  function background(c) {
    const W = ui.W, fy = L.floorY;
    c.fillStyle = '#bfe3ec'; c.fillRect(0, 0, W, fy);
    const sky = spr('sky');
    if (sky) for (let x = 0; x < W; x += sky.w) c.drawImage(sky.img, x, fy - sky.h);
    const clouds = ['cloud_a', 'cloud_b', 'cloud_c'];
    clouds.forEach((nm, k) => { const s = spr(nm); if (!s) return; const span = W + 80; const x = ((time * (3 + k * 1.5) + k * 97) % span) - 60; draw(c, nm, x, fy - 118 + k * 22); });
    const hills = spr('hills');
    if (hills) for (let x = 0; x < W; x += hills.w) draw(c, 'hills', x, fy - 16 - hills.h);
    const wall = spr('glass_wall');
    if (wall) { const x0 = Math.round(W / 2 - wall.w / 2) % wall.w - wall.w; for (let x = x0; x < W; x += wall.w) draw(c, 'glass_wall', x, fy - wall.h); }
    else { c.fillStyle = C.green3; c.fillRect(0, fy - 16, W, 16); }
    // golvet
    c.fillStyle = '#b7b0a2'; c.fillRect(0, fy, W, ui.H - fy);
    if (spr('floor_a')) for (let y = fy, r = 0; y < ui.H; y += T, r++) for (let x = Math.round(W / 2) % T - T, q = 0; x < W; x += T, q++) { const hsh = hash(q, r) % 9; draw(c, hsh < 5 ? 'floor_a' : hsh < 8 ? 'floor_b' : 'floor_c', x, y); }
    c.fillStyle = 'rgba(31,58,45,0.18)'; c.fillRect(0, fy, W, 3);
    if (fy - L.top > 70) {
      const wb = spr('workbench'); if (wb) draw(c, 'workbench', Math.round(W / 2 - wb.w / 2 + 28), fy - wb.h + 8);
      draw(c, 'hang_basket', W - 34, L.top + 24, animFrame('hang_basket', null, time));
    }
    draw(c, 'vine_l', 0, 0); const vr = spr('vine_r'); if (vr) draw(c, 'vine_r', W - vr.w, 0);
    // fru Fernsby vid bänken
    if (fy - L.top > 56 && spr('fernsby')) {
      const once = fern.anim !== 'idle' && fern.anim !== 'talk';
      if (once && time - fern.t0 > animLen('fernsby', fern.anim) * (fern.anim === 'cheer' ? 3 : 1)) setFern('idle');
      drawFoot(c, 'fernsby', Math.round(W / 2 - Math.min(70, W / 2 - 22)), fy + 9, animFrame('fernsby', tut ? 'talk' : fern.anim, time - fern.t0));
    }
  }
  function board(c) {
    const { bx, by, bw, bh } = L, tf = Math.floor(time * 3);
    // skugga och ram
    c.fillStyle = 'rgba(31,58,45,0.25)'; c.fillRect(bx - 6, by + bh + 4, bw + 14, 5);
    for (let i = 0; i < n; i++) {
      const x = bx + (i % P.w) * T, y = by + ((i / P.w) | 0) * T, tr = P.t[i], hs = hash(i % P.w, (i / P.w) | 0) % 10;
      const v = hs < 5 ? 'a' : hs < 8 ? 'b' : 'c';
      if (tr === 'p') { draw(c, 'soil_shade_a', x, y); draw(c, 'pond', x, y, tf + i) || (c.fillStyle = C.blue, c.fillRect(x + 2, y + 2, 20, 20)); continue; }
      const shade = tr === 'h' || ((tr === 'l' || tr === 'x') && shadeAround(i));
      draw(c, (shade ? 'soil_shade_' : 'soil_sun_') + v, x, y) || (c.fillStyle = shade ? '#5d7f96' : '#d9b48a', c.fillRect(x, y, T - 1, T - 1));
      if (tr === 's') draw(c, 'sunray', x, y, Math.floor(time * 2.5 + (i % P.w) + ((i / P.w) | 0)));
      else if (tr === 'h') draw(c, 'shade_fx', x, y, Math.floor(time * 2 + i));
    }
    nine(c, 'bed', bx - 7, by - 7, bw + 14, bh + 14, (cc, X, Y, W2, H2) => { cc.strokeStyle = C.warm; cc.lineWidth = 3; cc.strokeRect(X + 1.5, Y + 1.5, W2 - 3, H2 - 3); });
    // ledtrådarna
    for (let x = 0; x < P.w; x++) {
      const st = lines.c[x], nm = 'clue_top' + (st === 0 ? '_ok' : st > 0 ? '_bad' : '');
      draw(c, nm, bx + x * T, by - 23) || (c.fillStyle = C.cream, c.fillRect(bx + x * T + 4, by - 20, 16, 12));
      text(c, P.cols[x], bx + x * T + 12, by - 20, { align: 'center', color: st > 0 ? '#6d2c22' : st === 0 ? '#2d5a3d' : C.warm });
    }
    for (let y = 0; y < P.h; y++) {
      const st = lines.r[y], nm = 'clue_left' + (st === 0 ? '_ok' : st > 0 ? '_bad' : '');
      draw(c, nm, bx - 23, by + y * T) || (c.fillStyle = C.cream, c.fillRect(bx - 20, by + y * T + 5, 12, 14));
      text(c, P.rows[y], bx - 17, by + y * T + 8, { align: 'center', color: st > 0 ? '#6d2c22' : st === 0 ? '#2d5a3d' : C.warm });
    }
    // möjliga rutor för den valda växten (svag markering när man håller fingret på frölådan? nej: alltid diskret)
    // föremål och växter, rad för rad (de sticker upp över rutan ovanför)
    for (let i = 0; i < n; i++) {
      const [x, y] = cellXY(i), tr = P.t[i], cv = cells[i];
      const sh = shake.k === 'cell' && shake.i === i && time - shake.t < 0.3 ? Math.round(Math.sin((time - shake.t) * 60) * 2) : 0;
      if (time - glow[i] < 3 && solvedAt < 0) draw(c, 'hint_glow', x - 2, y - 2, Math.floor(time * 6));
      if (tr === 'l') drawFoot(c, hash(i, 7) % 2 ? 'log_a' : 'log_b', x + 12, y + T) || (c.fillStyle = C.warm, c.fillRect(x + 3, y + 8, 18, 12));
      else if (tr === 'x') drawFoot(c, 'stone', x + 12, y + T) || (c.fillStyle = '#8d877b', c.fillRect(x + 3, y + 6, 18, 14));
      else if (cv === 'x') draw(c, 'mark_' + (save.pin || 'x'), x, y) || draw(c, 'mark_x', x, y) || text(c, '×', x + 12, y + 8, { align: 'center', color: C.warm });
      else if (isPlant(cv)) {
        const nm = 'plant_' + KIND_ID[cv], age = time - born[i];
        let fr;
        if (solvedAt >= 0) { const d = bloomDelay(i); fr = time - solvedAt > d ? animFrame(nm, 'happy', time - solvedAt - d) : animFrame(nm, 'idle', time + i * 0.37); if (time - solvedAt > d && time - solvedAt - d < 0.6) draw(c, 'bloom_ring', x - 4, y - 8, Math.floor((time - solvedAt - d) * 10)); }
        else if (age < animLen(nm, 'grow')) fr = animFrame(nm, 'grow', age, true);
        else if (bad.has(i)) fr = animFrame(nm, 'sad', time + i * 0.2);
        else fr = animFrame(nm, 'idle', time + i * 0.37);
        if (!draw(c, nm, x + sh, y - 8, fr)) { c.fillStyle = { S: C.sun, F: C.green, M: C.red, L: '#f2a0c0', O: '#9a7fd6', C: C.green3, T: C.terra, I: '#2d5a3d', P: '#d99a2b' }[cv]; c.fillRect(x + 5, y + 3, 14, 16); text(c, cv, x + 12, y + 7, { align: 'center', color: C.paper }); }
        if (P.given[i]) draw(c, 's_lock', x + 14, y + 14);
        if (bad.has(i) && solvedAt < 0 && age > 0.5) draw(c, 'err', x, y, Math.floor(time * 3));
      }
      if (sh && !isPlant(cv)) draw(c, 'err', x, y, 0);
    }
  }
  const shadeAround = (i) => { let s = 0, k = 0; for (const d of [-1, 1, -P.w, P.w]) { const j = i + d; if (j < 0 || j >= n) continue; if ((d === -1 || d === 1) && ((j / P.w) | 0) !== ((i / P.w) | 0)) continue; k++; if (P.t[j] === 'h' || P.t[j] === 'p') s++; } return s * 2 > k; };
  const bloomDelay = (i) => 0.25 + ((i % P.w) + ((i / P.w) | 0)) * 0.09;
  let bloomed = 0;

  function tray(c) {
    // med sju sorter får spaden inte plats: samma växt en gång till tar upp den, och märkpinnen tar bort pinnar
    if (tool !== lastTool) { if (lastTool !== null) toolT = time; lastTool = tool; }
    const stud = Math.max(0, 1 - (time - toolT) / 0.22), hopp = Math.round(Math.sin(stud * Math.PI) * 5);
    const tools = P.kinds.length >= 7 ? [...P.kinds, 'x'] : [...P.kinds, 'x', 'e'], sw = 30, gap = tools.length > 5 ? 0 : 2;
    const pitch = Math.min(sw + gap, Math.floor((ui.W - 10 - sw) / (tools.length - 1))), total = (tools.length - 1) * pitch + sw;
    const x0 = Math.round((ui.W - total) / 2);
    const y = L.trayY;
    L.slots = {};
    // den valda brickan ritas sist, så att den ligger överst när brickorna går omlott
    for (const k of [...tools.filter((q) => q !== tool), ...tools.filter((q) => q === tool)]) {
      const x = x0 + tools.indexOf(k) * pitch;
      L.slots[k] = [x, y - 4, sw, 44];
      const sel = tool === k, plant = k.length === 1 && k !== 'x' && k !== 'e', rest = plant ? left(k) : 1;
      const sx = x + (shake.k === k && time - shake.t < 0.3 ? Math.round(Math.sin((time - shake.t) * 60) * 2) : 0), sy = y - (sel ? 3 + hopp : 0);
      draw(c, sel ? 'slot_sel' : plant && rest <= 0 ? 'slot_empty' : 'slot', sx, sy) || (c.fillStyle = sel ? C.sun : C.cream2, c.fillRect(sx, sy, sw, 40), c.fillStyle = C.cream, c.fillRect(sx + 2, sy + 2, sw - 4, 36));
      if (plant) {
        const nm = 'plant_' + KIND_ID[k];
        if (!draw(c, nm, sx + 3, sy + 1, sel ? animFrame(nm, 'idle', time) : 5)) text(c, k, sx + 15, sy + 12, { align: 'center', font: 'big' });
        const s = String(Math.max(0, rest));
        draw(c, 'badge', sx + 18, sy + 27) || (c.fillStyle = C.ink, c.fillRect(sx + 18, sy + 28, 11, 10));
        text(c, s, sx + 24, sy + 31, { align: 'center', font: 'small', color: rest > 0 ? C.ink : C.red });
      } else icon(c, k === 'x' ? 'marker' : 'trowel', sx + 7, sy + 10);
      const kk = k;
      ui.hit(x, y - 4, k === tools[tools.length - 1] ? sw : pitch, 46, () => { if (tool === kk && plant) G.menus.show('rules', kk); tool = kk; }, { sound: 'click' });
    }
    // regeln för det valda verktyget
    const r = tool === 'x' ? { short: 'Märkpinne: här står inget', icons: [] } : tool === 'e' ? { short: 'Spade: ta bort', icons: [] } : RULES[tool];
    // regeln står i spelets vanliga textstorlek (den lilla bara om raden annars inte får plats)
    const label = t(r.short), iw = r.icons.reduce((a, nm) => a + (spr(nm)?.w || 10) + 2, 0), rf = iw + tw(label) + 14 <= ui.W - 6 ? 'med' : 'small', w = iw + tw(label, rf) + 14;
    const rx = Math.round((ui.W - w) / 2) + Math.round(stud * stud * 14);   // remsan glider in med den nya regeln
    nine(c, 'panel_dark', rx, L.ruleY, w, 19, (cc, X, Y, W2, H2) => { cc.fillStyle = C.ink; cc.fillRect(X, Y, W2, H2); });
    L.rule = [rx, L.ruleY, w, 19];
    let ix = rx + 7;
    for (const nm of r.icons) { const s = spr(nm); draw(c, nm, ix, L.ruleY + 9 - ((s?.h || 10) >> 1)); ix += (s?.w || 10) + 2; }
    text(c, label, ix, L.ruleY + (rf === 'med' ? 6 : 7), { font: rf, color: C.cream });
    if (tool.length === 1 && tool !== 'x' && tool !== 'e') ui.hit(rx, L.ruleY - 6, w, 27, () => G.menus.show('rules', tool), { sound: 'page' });
  }
  function hud(c) {
    const y = L.top, W = ui.W;
    roundButton(c, 4, y, 'pause', () => G.menus.show('pause'), { sound: 'open' });
    const title = snabb ? t('Snabbrabatten') : daily ? t('Dagens rabatt') : t(ROOMS.find((r) => r.id === spec.room).name) + ' ' + levelLabel(spec.room, spec.index);
    const wT = Math.max(tw(title), 40) + 16, tx = Math.round(Math.min(W - 82 - wT, Math.max(30, W / 2 - wT / 2 - 14)));
    nine(c, 'panel_glass', tx, y + 1, wT, 22, (cc, X, Y, W2, H2) => { cc.fillStyle = 'rgba(244,241,222,0.8)'; cc.fillRect(X, Y, W2, H2); });
    text(c, title, tx + wT / 2, y + (daily || snabb ? 5 : 9), { align: 'center', color: C.ink });
    if (snabb) { const kv = Math.max(0, Math.ceil(G.snabb?.left || 0)); text(c, fmtTime(kv) + '  ·  ' + (G.snabb?.count | 0), tx + wT / 2, y + 15, { align: 'center', font: 'small', color: kv <= 20 && Math.floor(time * 2) % 2 ? C.terra : C.green3 }); }
    else if (daily) text(c, fmtTime(secs), tx + wT / 2, y + 15, { align: 'center', font: 'small', color: C.green3 });
    roundButton(c, W - 80, y, 'book', () => G.menus.show('rules', tool.length === 1 && tool !== 'x' && tool !== 'e' ? tool : P.kinds[0]), { sound: 'page' });
    roundButton(c, W - 54, y, 'undo', undo, { sound: false });
    tickHints();
    const pulse = nudged && Math.floor(time * 2) % 2 === 0;
    L.drop = [W - 28, y, 24, 24];
    roundButton(c, W - 28, y - (pulse ? 1 : 0), 'drop', () => useHint() /* inte useHint direkt: knappen skickar tryckpunkten, som då lästes som «gratis» */, { sound: false, badge: hasKey() ? '★' : save.hints, badgeColor: save.hints > 0 || hasKey() ? C.blue2 : C.red });
  }
  function tutorial(c) {
    if (!tut) return;
    const s = tut.steps[tut.i], W = ui.W, bw = Math.min(W - 12, 210), x = Math.round((W - bw) / 2);
    const lines = wrap(t(s.s), bw - 62), h = Math.max(48, lines.length * lineH() + 22);
    // bubblan ligger ovanför fröbrickan; täcker den då rabatten läggs den högst upp i stället
    let y = L.ruleY - 4 - h;
    if (y < L.by + L.bh + 6 && L.by - 34 - (L.top + 28) >= h) y = L.top + 28;
    // det bubblan pratar om ringas in med en blinkande ram
    const cellR = (i) => { const [cx, cy] = cellXY(i); return [cx, cy, T, T]; };
    const at = s.at, rects = !at ? [] : at === 'tray' ? P.kinds.map((k) => L.slots?.[k]) : at === 'marker' ? [L.slots?.x] : at === 'rule' ? [L.rule] : at === 'drop' ? [L.drop]
      : at === 'clues' ? [[L.bx, L.by - 23, L.bw, 21], [L.bx - 23, L.by, 21, L.bh]] : at === 'marks' ? cells.map((v, i) => (v === 'x' ? cellR(i) : null)) : at === 'bad' ? [...bad.keys()].map(cellR) : [];
    // steg som pekar på en knapp (frölådan, märkpinnen, vattendroppen): spelaren trycker på just den för att gå vidare
    const gor = at === 'tray' || at === 'marker' || at === 'drop', mal = rects.filter(Boolean);
    const nasta = () => { play('page'); G.st8Once?.('guide_' + tut.key.replace('*', 'x') + '_' + (tut.i + 1)); tut.i++; if (tut.i >= tut.steps.length) klar(); };
    const klar = () => { const k = tut.key; save.tut[k] = 1; persist(); tut = null; setFern('idle'); if (tool === 'x' && P.kinds[0]) tool = tutTool || P.kinds[0]; if (k === 'orangery:0') G.st8Once?.('intro_klar'); };
    if (gor && mal.length) {
      // allt utom det utpekade tonas ner
      const x0 = Math.min(...mal.map((r) => r[0])) - 3, y0 = Math.min(...mal.map((r) => r[1])) - 3, x1 = Math.max(...mal.map((r) => r[0] + r[2])) + 3, y1 = Math.max(...mal.map((r) => r[1] + r[3])) + 3;
      c.fillStyle = 'rgba(22,40,31,0.55)'; c.fillRect(0, 0, W, y0); c.fillRect(0, y1, W, ui.H - y1); c.fillRect(0, y0, x0, y1 - y0); c.fillRect(x1, y0, W - x1, y1 - y0);
      // en pil som studsar mot knappen
      const px0 = Math.round((x0 + x1) / 2), up = y0 > ui.H / 2, py0 = (up ? y0 - 9 : y1 + 3) + Math.round(Math.sin(time * 6) * 2);
      c.fillStyle = C.sun; for (let k = 0; k < 5; k++) c.fillRect(px0 - (up ? 4 - k : k), py0 + k, (up ? 4 - k : k) * 2 + 1, 1);
    } else { c.fillStyle = 'rgba(22,40,31,0.25)'; c.fillRect(0, 0, W, ui.H); }
    const blink = Math.floor(time * 3) % 2;
    for (const r of rects) { if (!r) continue; c.fillStyle = blink ? C.sun : C.paper; c.fillRect(r[0] - 2, r[1] - 2, r[2] + 4, 2); c.fillRect(r[0] - 2, r[1] + r[3], r[2] + 4, 2); c.fillRect(r[0] - 2, r[1], 2, r[3]); c.fillRect(r[0] + r[2], r[1], 2, r[3]); }
    nine(c, 'bubble', x, y, bw, h);
    draw(c, 'fernsby_face_' + (s.face || 'neutral'), x + 5, y + ((h - 40) >> 1)) || (c.fillStyle = C.green, c.fillRect(x + 6, y + 6, 36, 36));
    lines.forEach((l, i) => text(c, l, x + 50, y + 9 + i * lineH(), { color: C.ink }));
    if (gor && mal.length) {
      ui.block(0, 0, W, ui.H, () => play('fel'));
      if (at === 'drop') ui.hit(L.drop[0] - 2, L.drop[1] - 2, 28, 28, () => { nasta(); useHint(true); }, { sound: false });
      else for (const k of (at === 'marker' ? ['x'] : P.kinds)) { const r = L.slots?.[k]; if (r) ui.hit(r[0], r[1], r[2], r[3], () => { if (at === 'marker' && tool !== 'x') tutTool = tool; tool = k; nasta(); }, { sound: 'click' }); }
    } else {
      if (Math.floor(time * 2) % 2) text(c, '→', x + bw - 14, y + h - 13, { color: C.terra2 });
      ui.block(0, 0, W, ui.H, nasta);
    }
    // «Hoppa över» finns alltid
    const sk = t('Hoppa över'), skw = tw(sk) + 14;
    // ligger bubblan högst upp hamnar knappen under den, annars skulle den täcka vattendroppen och boken
    const sy = y < L.by ? y + h + 2 : y - 19;
    nine(c, 'panel_dark', x + bw - skw, sy, skw, 17, (cc, X, Y, W2, H2) => { cc.fillStyle = C.ink; cc.fillRect(X, Y, W2, H2); });
    text(c, sk, x + bw - skw / 2, sy + 5, { align: 'center', color: C.cream });
    ui.hit(x + bw - skw - 4, sy - (y < L.by ? 1 : 10), skw + 8, 28, () => { play('close'); G.st8Once?.('guide_hoppa_' + tut.key.replace('*', 'x')); klar(); }, { sound: false });
  }

  const scene = {
    name: 'play', P, spec,
    draw(c, dt) {
      time += dt; ui.t = time;
      if (solvedAt < 0 && !tut && !G.menus.open) secs += dt;
      layout();
      background(c);
      board(c);
      // partiklar
      for (let k = parts.length - 1; k >= 0; k--) {
        const p = parts[k]; p.life -= dt; if (p.life <= 0) { parts.splice(k, 1); continue; }
        p.age = (p.age || 0) + dt; p.vy += (p.g || 0) * dt; p.x += p.vx * dt; p.y += p.vy * dt;
        if (p.fr !== undefined) { c.globalAlpha = Math.max(0, Math.min(1, p.life / (p.fade || 0.2))); draw(c, p.s, p.x, p.y, p.fr); c.globalAlpha = 1; }
        else draw(c, p.s, p.x, p.y, Math.floor(p.age * (p.fps || 8))) || (c.fillStyle = C.sun, c.fillRect(p.x, p.y, 2, 2));
      }
      // blomningen: en växt i taget slår ut, sedan vinstrutan
      if (solvedAt >= 0 && !winShown) {
        const el = time - solvedAt; let all = 0, maxD = 0;
        for (let i = 0; i < n; i++) { if (!isPlant(cells[i])) continue; const d = bloomDelay(i); maxD = Math.max(maxD, d); if (el > d) all++; }
        while (bloomed < all) { bloomed++; play('bloom'); }
        for (let i = 0; i < n; i++) if (isPlant(cells[i]) && Math.abs(el - bloomDelay(i)) < dt) petals(i, 6);
        if (snabb) { if (el > 0.5) { winShown = true; play('solved'); G.snabbVunnen(); } }
        else if (el > maxD + 1.1) {
          winShown = true; play('solved');
          const res = recordWin(daily ? 'daily' : spec.room, daily ? spec.daily : spec.index, hintsUsed, secs, hasKey());
          save.cur = null; persist();
          G.onWin({ ...res, hints: hintsUsed, secs, daily, spec, P });
        }
      }
      // Snabbrabattens klocka går bara medan man spelar (inte i paus eller under blomningen)
      if (snabb && G.snabb && !G.snabb.slut && solvedAt < 0 && !G.menus.open) { G.snabb.left -= dt; if (G.snabb.left <= 0) { drag = null; G.snabbSlut(); } }
      hud(c); tray(c);
      if (nyVaxt && !tut && !G.menus.open && solvedAt < 0) { const k = nyVaxt; nyVaxt = null; tool = k; persist(); say(t('Ny växt: {0}', t(RULES[k].name)), 4); G.menus.show('rules', k); }
      // fastnat länge och tipsen är slut: påminn om tipsknappen en gång (aldrig under de första banorna)
      if (!nudged && solvedAt < 0 && time - lastChange > 180 && save.wins >= 15) { nudged = true; say(t('Kört fast? Fru Fernsby har ett tips.'), 4); }
      if (toast) {
        toast.life -= dt;
        if (toast.life <= 0) toast = null;
        else { const w0 = Math.min(ui.W - 8, tw(toast.s) + 16), ty = L.by - 44 < L.top + 30 ? L.top + 28 : L.by - 46; nine(c, 'panel_dark', (ui.W - w0) >> 1, ty, w0, 17, (cc, X, Y, W2, H2) => { cc.fillStyle = C.ink; cc.fillRect(X, Y, W2, H2); }); text(c, toast.s, ui.W >> 1, ty + 5, { align: 'center', color: C.cream }); }
      }
      tutorial(c);
    },
    pointerDown(x, y) { const i = cellAt(x, y); if (i < 0) return; drag = { last: i, mode: null }; apply(i, true); },
    pointerMove(x, y) { if (!drag || !drag.mode) return; const i = cellAt(x, y); if (i < 0 || i === drag.last) return; drag.last = i; apply(i, false); },
    pointerUp() { drag = null; },
    restart, undo, useHint,
    // för proven
    _t: { get cells() { return cells; }, get tool() { return tool; }, set tool(v) { tool = v; }, get L() { return L; }, get bad() { return bad; }, get hintsUsed() { return hintsUsed; }, tap(i) { drag = { last: i, mode: null }; apply(i, true); drag = null; }, get solved() { return solvedAt >= 0; }, skipTut() { noEvent = true; nyVaxt = null; if (tut) { save.tut[tut.key] = 1; tut = null; } }, cellXY, get tut() { return tut; } },
  };
  refresh(false, false);   // att bara öppna en bana sparar inget: en annan påbörjad bana (save.cur) ligger kvar tills man rör den här
  ambience(daily ? 'daily' : spec.room);   // rummets miljöljud: sjö i Dammrummet, djungel i Orkidéloftet, annars ängen
  return scene;
}
