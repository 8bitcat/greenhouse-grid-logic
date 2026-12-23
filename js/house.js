// Det egna växthuset (metan): rummen fylls med saker när stjärnorna blir fler. Här finns också reglerna för vad
// som är upplåst (rum, saker, växter), som menyerna och kartan använder.
import { ui, C, text, tw, nine, button, roundButton, bar, icon, fit, para } from './ui.js';
import { assets, draw, drawFoot, animFrame, spr } from './assets.js';
import { play, music, ambience } from './sound.js';
import { t } from './i18n.js';
import { save, persist, ROOMS, totalStars } from './state.js';
import { roomOwned, hasKey, owns } from './kop.js';
import { catHome } from './samling.js';

export const roomOpen = (r) => (r.paid ? roomOwned(r.paid) : totalStars() >= r.need || !!(r.map && hasKey()) || !!(r.pack && owns(r.pack)));
// rummen som har en egen sal i växthuset (de nya rummen i 1.1 finns bara på kartan)
export const HOUSE = ROOMS.filter((r) => !r.map);
// sak nummer g (0, 1, 2 … genom alla rum) låses upp vid så här mycket tillväxt
export const threshold = (g) => Math.round(2 + g * 3 + g * g * 0.12);
export function allItems() {
  const out = []; let g = 0;
  for (const r of ROOMS) for (const it of assets.rooms[r.id]?.items || []) out.push({ ...it, room: r, key: r.id + ':' + it.id, th: threshold(g++) });
  return out;
}
// veckans krukor (rare_7–9) står på tegelkanten, utanför hyllan med de sex första
const VECKO_SLOTS = [[166, 172], [188, 172], [210, 172]];
const got = (it) => save.growth >= it.th && roomOpen(it.room);
export function nextUnlock() {
  const items = allItems().filter((it) => roomOpen(it.room));
  const nx = items.find((it) => !got(it));
  if (!nx) return null;
  const prev = items.filter((it) => it.th < nx.th).reduce((a, it) => Math.max(a, it.th), 0);
  return { name: nx.sv, item: nx, prev, left: nx.th - save.growth, frac: (save.growth - prev) / Math.max(1, nx.th - prev) };
}
const placedSet = () => (save.placed ||= {});
export const pendingItems = () => allItems().filter((it) => got(it) && !placedSet()[it.key]).length;
// första saken som väntar på att ställas ut (vinstrutan säger vad som kom)
export const pendingFirst = () => allItems().find((it) => got(it) && !placedSet()[it.key]) || null;
// sakens siluett (ritas en gång till en egen liten yta och sparas)
const SIL = new Map();
function silhouette(name) {
  if (SIL.has(name)) return SIL.get(name);
  const s = spr(name); let cv = null;
  if (s && typeof document !== 'undefined') { cv = document.createElement('canvas'); cv.width = s.w; cv.height = s.h; const x = cv.getContext('2d'); x.drawImage(s.img, 0, 0, s.w, s.h, 0, 0, s.w, s.h); x.globalCompositeOperation = 'source-in'; x.fillStyle = '#b9b39a'; x.fillRect(0, 0, s.w, s.h); }
  SIL.set(name, cv); return cv;
}
export function knownKinds() { let s = ''; for (const r of ROOMS) if (roomOpen(r)) for (const k of r.plants) if (!s.includes(k)) s += k; return [...s]; }

// häcken runt växthuset: en mörk lövplatta, så att ytan runt rummet hör till trädgården
function hack(c, x0, y0, w, h) {
  const s = spr('hedge'); c.save(); c.beginPath(); c.rect(x0, y0, w, h); c.clip();
  c.fillStyle = C.ink; c.fillRect(x0, y0, w, h);
  if (s) for (let y = y0; y < y0 + h; y += s.h) for (let x = x0; x < x0 + w; x += s.w) draw(c, 'hedge', x, y);
  c.restore();
}
export function makeHouse(G, startRoom = null) {
  let time = 0, toast = null;
  const fresh = allItems().filter((it) => got(it) && !placedSet()[it.key]);
  let ri = Math.max(0, HOUSE.findIndex((r) => r.id === (startRoom || fresh[0]?.room.id || save.lastRoom || 'orangery')));
  const drops = new Map();          // key → tiden då saken ställdes ut (för studsen)
  let nextDrop = 0.6;
  const fern = { x: 90, dir: 1, mode: 'walk', t0: 0 };
  const flies = [0, 1, 2].map((i) => ({ x: 40 + i * 70, y: 60 + i * 20, ph: i * 2.1, s: i % 2 ? 'butterfly_a' : 'butterfly_b' }));
  const say = (s) => { toast = { s, life: 2.4 }; };
  // inred själv: i flyttläget dras sakerna dit man vill ha dem. Platsen sparas per sak (save.pos), manifestets plats är utgångsläget.
  let flytta = false, drag = null, rects = [], geo = { ox: 0, top: 0, rw: 264, rh: 220 };
  const plats = (o) => { const p = o.key && save.pos?.[o.key]; return p ? [p[0], p[1]] : [o.x, o.y]; };
  music('meny'); ambience('house');   // den inspelade växthusslingan under musiken

  return {
    name: 'house',
    draw(c, dt) {
      time += dt;
      const W = ui.W, H = ui.H, room = HOUSE[ri], open = roomOpen(room), R = assets.rooms[room.id] || { items: [] };
      const top = ui.safeT + 30, bg = spr('room_' + room.id), rw = bg?.w || 264, rh = bg?.h || 220, ox = Math.round((W - rw) / 2);
      c.fillStyle = C.ink; c.fillRect(0, 0, W, H); hack(c, 0, 0, W, top);
      if (bg) draw(c, 'room_' + room.id, ox, top); else { c.fillStyle = C.sky; c.fillRect(0, top, W, rh - 70); c.fillStyle = '#dccaa4'; c.fillRect(0, top + rh - 70, W, 70); }
      // sakerna i rummet: ställ ut de nya en i taget
      const items = allItems().filter((it) => it.room.id === room.id);
      if (open) {
        nextDrop -= dt;
        const nw = items.find((it) => got(it) && !placedSet()[it.key]);
        if (nw && nextDrop <= 0) { placedSet()[nw.key] = 1; persist(); drops.set(nw.key, time); nextDrop = 1.1; play('pot'); say(t('Nytt: {0}', t(nw.sv))); }
      }
      const list = [];
      for (const it of items) {
        if (got(it) && placedSet()[it.key]) list.push({ y: it.y, s: it.sprite, x: it.x, it, key: it.key });
        else if (it.before) list.push({ y: it.y, s: it.before, x: it.x, it, old: true });
      }
      if (room.id === 'orangery') [...(R.rare_slots || []), ...VECKO_SLOTS].forEach((sl, i) => { if (save.rare.includes(i + 1)) list.push({ y: sl[1], s: 'rare_' + (i + 1), x: sl[0], rare: i + 1, key: 'rare:' + (i + 1) }); });
      // mästarrosetterna hänger i två rader till vänster om hyllan, en per rum med tre stjärnor på alla banor
      if (room.id === 'orangery') ROOMS.filter((r) => save.mast?.[r.id]).forEach((r, k) => list.push({ y: k < 6 ? 74 : 99, s: 'master_badge', x: 40 + (k % 6) * 17, mast: r, key: 'mast:' + r.id }));
      // fru Fernsby går omkring och vattnar ibland
      if (open && spr('fernsby')) {
        if (fern.mode === 'walk') { fern.x += fern.dir * 14 * dt; if (fern.x > rw - 70) fern.dir = -1; if (fern.x < 70) fern.dir = 1; if (time - fern.t0 > 5 + (ri % 3)) { fern.mode = Math.random() < 0.6 ? 'water' : 'idle'; fern.t0 = time; if (fern.mode === 'water') play('water'); } }
        else if (time - fern.t0 > (fern.mode === 'water' ? 1.6 : 2.5)) { fern.mode = 'walk'; fern.t0 = time; }
        list.push({ y: rh - 4, fern: true });
      }
      // växthuskatten Morris flyttar in när herbariet har tre kort: han sover i orangeriet och sitter vaken ibland
      if (open && room.id === 'orangery' && catHome() && spr('cat_morris')) list.push({ y: rh - 8, cat: true });
      // sakerna ritas i manifestets ordning (tecknarens lagerordning), inte sorterade på y. Den man drar ritas sist.
      geo = { ox, top, rw, rh }; rects = [];
      if (drag) { const k = list.findIndex((o) => o.key === drag.key); if (k >= 0) list.push(list.splice(k, 1)[0]); }
      for (const o of list) {
        if (o.cat) { const mode = Math.floor(time / 9) % 3 === 2 ? 'sit' : 'sleep', cx = ox + rw - 52; drawFoot(c, 'cat_morris', cx, top + o.y, animFrame('cat_morris', mode, time)); ui.hit(cx - 14, top + o.y - 22, 28, 24, () => say(t('Morris, växthuskatten')), { sound: 'click' }); continue; }
        if (o.fern) { drawFoot(c, 'fernsby', ox + Math.round(fern.x), top + o.y, animFrame('fernsby', fern.mode, time - fern.t0), fern.dir < 0); continue; }
        const s = spr(o.s); if (!s) continue;
        const dr = drops.get(o.it?.key), el = dr !== undefined ? time - dr : 9;
        const dy = el < 0.35 ? Math.round((1 - el / 0.35) ** 2 * -26) : el < 0.5 ? -2 : 0;
        const [X, Y] = plats(o), tagen = drag?.key === o.key, gung = flytta && o.key && !tagen ? Math.round(Math.sin(time * 5 + X) * 0.8) : tagen ? -3 : 0;
        drawFoot(c, o.s, ox + X, top + Y + dy + gung, Math.floor(time * (s.fps || 4)));
        if (el < 0.9 && el > 0.3) for (let k = 0; k < 3; k++) draw(c, 'sparkle', ox + X - 12 + k * 9, top + Y - s.h + (k % 2) * 8, Math.floor((el - 0.3) * 8));
        if (flytta) { if (o.key) { rects.push({ key: o.key, x: ox + X - (s.w >> 1) - 3, y: top + Y - s.h - 3, w: s.w + 6, h: s.h + 6, X, Y }); if (tagen) { c.strokeStyle = C.sun; c.lineWidth = 1; c.strokeRect(ox + X - (s.w >> 1) - 1.5, top + Y - s.h - 4.5, s.w + 3, s.h + 3); } } continue; }
        ui.hit(ox + X - (s.w >> 1), top + Y - s.h, s.w, s.h, () => say(o.mast ? t('Mästare: {0}', t(o.mast.name)) : o.rare ? t('Sällsynt kruka') : o.old ? t('Behöver lagas: {0}', t(o.it.sv)) : t(o.it.sv)), { sound: 'click' });
      }
      if (open) for (const f of flies) { const x = ox + f.x + Math.sin(time * 0.5 + f.ph) * 50, y = top + f.y + Math.sin(time * 1.3 + f.ph) * 14; draw(c, f.s, x, y, Math.floor(time * 8)); }
      if (!open) {
        c.fillStyle = 'rgba(38,30,34,0.6)'; c.fillRect(0, top, W, rh);
        icon(c, 'lock', W / 2 - 8, top + 70);
        if (room.paid) { para(c, t('60 nya banor med kaktusen, som vill stå ifred i solen.'), W / 2 - 80, top + 94, 160, { align: 'center', color: C.cream }); button(c, W / 2 - 60, top + 130, 120, 24, t('Öppna i butiken'), () => G.menus.show('shop', room.paid), { color: 'yellow', icon: 'shop', font: 'med' }); }
        else para(c, t('Öppnas vid {0} stjärnor. Du har {1}.', room.need, totalStars()), W / 2 - 80, top + 94, 160, { align: 'center', color: C.cream });
      }
      // flyttläget: en knapp i rummets hörn (bara när det finns något att flytta)
      if (open && (flytta || list.some((o) => o.key))) {
        const l1 = flytta ? t('Klar') : t('Flytta saker'), w1 = tw(l1, 'small') + 24;
        button(c, 4, top + 4, w1, 20, l1, () => { flytta = !flytta; drag = null; if (flytta) { say(t('Dra en sak dit du vill ha den.')); G.st8Once?.('flytta_saker'); } else persist(); }, { color: flytta ? 'green' : 'cream', font: 'small', icon: flytta ? 's_check' : 'trowel' });
        if (flytta && list.some((o) => o.key && save.pos?.[o.key])) { const l2 = t('Återställ'), w2 = tw(l2, 'small') + 12; button(c, 8 + w1, top + 4, w2, 20, l2, () => { for (const o of list) if (o.key && save.pos) delete save.pos[o.key]; persist(); play('page'); }, { color: 'cream', font: 'small' }); }
      }
      // kanterna utanför rummet
      hack(c, 0, top + rh, W, H - top - rh);
      nine(c, 'panel_wood', -8, top + rh - 2, W + 16, 12, (cc, X, Y, W2, H2) => { cc.fillStyle = '#a66f3f'; cc.fillRect(X, Y, W2, H2); });
      // rubrikraden
      const y0 = ui.safeT + 3;
      roundButton(c, 4, y0, 'back', () => G.goto('start'), { sound: 'close' });
      const title = t(room.name), wT = tw(title, 'big') + 20;
      nine(c, 'panel_wood', (W - wT) >> 1, y0, wT, 24, (cc, X, Y, W2, H2) => { cc.fillStyle = '#cd955a'; cc.fillRect(X, Y, W2, H2); });
      text(c, title, W / 2, y0 + 6, { font: 'big', align: 'center', color: C.paper, shadow: C.warm });
      roundButton(c, W - 28, y0, 'play', () => G.goto('map', room.id), {});
      // byt rum
      const ay = top + rh / 2 - 12;
      if (ri > 0) roundButton(c, 2, ay, 'arrow_l', () => { ri--; save.lastRoom = HOUSE[ri].id; nextDrop = 0.5; }, { sound: 'page' });
      if (ri < HOUSE.length - 1) roundButton(c, W - 26, ay, 'arrow_r', () => { ri++; save.lastRoom = HOUSE[ri].id; nextDrop = 0.5; }, { sound: 'page', dot: fresh.some((it) => HOUSE.indexOf(it.room) > ri && !placedSet()[it.key]) });
      // tillväxten
      const py = top + rh + 14, pw = Math.min(W - 12, 210), px = (W - pw) >> 1, nu = (() => { const n = nextUnlock(); return n; })();
      nine(c, 'panel_paper', px, py, pw, 52);
      icon(c, 'star', px + 6, py + 5);
      text(c, t('Tillväxt: {0}', save.growth) + (hasKey() ? ' (×2)' : ''), px + 25, py + 9, { color: C.ink });
      const have = items.filter((it) => got(it)).length;
      text(c, `${have}/${items.length || 12}`, px + pw - 8, py + 9, { align: 'right', color: C.green3 });
      if (nu) { bar(c, px + 8, py + 23, pw - 16, nu.frac); text(c, fit(t('Nästa: {0} – {1} kvar', t(nu.name), nu.left), pw - 16, 'small'), px + 8, py + 36, { font: 'small', color: C.grey }); }
      else text(c, t('Allt i de öppna rummen är på plats!'), px + 8, py + 30, { font: 'small', color: C.green3 });
      // under mätaren: de närmaste sakerna som siluetter och en knapp tillbaka till spelet (den ytan var tom)
      const ky = py + 60, kh = H - ui.safeB - ky - 6;
      if (kh >= 96) {
        nine(c, 'panel_paper', px, ky, pw, 96);
        const kommande = allItems().filter((it) => roomOpen(it.room) && !got(it)).slice(0, 4);
        if (kommande.length) {
          text(c, t('På väg till växthuset'), px + 8, ky + 7, { color: C.ink });
          kommande.forEach((it, i) => {
            const bx = px + 8 + i * 40, sil = silhouette(it.sprite);
            nine(c, 'panel_dark', bx, ky + 20, 36, 36, (cc, X, Y, W2, H2) => { cc.fillStyle = C.cream2; cc.fillRect(X, Y, W2, H2); });
            if (sil) { c.save(); c.beginPath(); c.rect(bx + 2, ky + 22, 32, 32); c.clip(); c.drawImage(sil, Math.round(bx + 18 - sil.width / 2), Math.round(ky + 38 - Math.min(sil.height, 32) / 2 - Math.max(0, sil.height - 32) / 2)); c.restore(); }
            else text(c, '?', bx + 18, ky + 33, { align: 'center', color: C.cream });
            ui.hit(bx, ky + 20, 36, 36, () => say(t('{0}: {1} tillväxt kvar', t(it.sv), Math.max(1, it.th - save.growth))), { sound: 'click' });
          });
          const banor = Math.max(1, Math.ceil((kommande[0].th - save.growth) / (hasKey() ? 6 : 3)));
          button(c, px + 8, ky + 64, pw - 16, 24, fit(banor === 1 ? t('Spela: 1 bana kvar') : t('Spela: {0} banor kvar', banor), pw - 46), () => G.playNext(), { icon: 'play', font: 'med' });
        } else {
          const las = ROOMS.find((r) => !roomOpen(r) && !r.paid);
          para(c, las ? t('Nästa rum, {0}, öppnas vid {1} stjärnor. Du har {2}.', t(las.name), las.need, totalStars()) : t('Du har öppnat alla rum. Samla tre stjärnor på varje bana!'), px + 8, ky + 8, pw - 16, { color: C.ink });
          button(c, px + 8, ky + 64, pw - 16, 24, t('Rum och banor'), () => G.goto('map'), { icon: 'star', font: 'med', color: 'cream' });
        }
      }
      if (toast) { toast.life -= dt; if (toast.life <= 0) toast = null; else { const w0 = Math.min(W - 8, tw(toast.s) + 16); nine(c, 'panel_dark', (W - w0) >> 1, top + rh - 30, w0, 17, (cc, X, Y, W2, H2) => { cc.fillStyle = C.ink; cc.fillRect(X, Y, W2, H2); }); text(c, toast.s, W >> 1, top + rh - 25, { align: 'center', color: C.cream }); } }
    },
    // flyttläget: ta en sak, dra den och släpp
    pointerDown(x, y) { if (!flytta) return; for (let i = rects.length - 1; i >= 0; i--) { const r = rects[i]; if (x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h) { drag = { key: r.key, dx: x - (geo.ox + r.X), dy: y - (geo.top + r.Y) }; play('click'); return; } } },
    pointerMove(x, y) { if (!drag) return; const nx = Math.max(12, Math.min(geo.rw - 12, Math.round(x - drag.dx - geo.ox))), ny = Math.max(44, Math.min(geo.rh - 2, Math.round(y - drag.dy - geo.top))); (save.pos ||= {})[drag.key] = [nx, ny]; },
    pointerUp() { if (!drag) return; drag = null; persist(); play('pot'); },
    get _h() { return { get flytta() { return flytta; }, rects: () => rects, geo: () => geo }; },   // för proven
  };
}
