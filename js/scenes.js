// Startskärmen och växthuskartan (rummen och deras banor).
import { ui, C, text, tw, nine, button, roundButton, bar, icon, fit, para, stars } from './ui.js';
import { draw, drawFoot, animFrame, spr } from './assets.js';
import { play, music, ambience } from './sound.js';
import { t } from './i18n.js';
import { save, ROOMS, levelCount, levelStars, levelOpen, roomStars, roomSolved, totalStars, nextLevel, dailyDone, dayNo, baseCount, baseSolved, roomMaster, levelLabel } from './state.js';
import { giftReady, streakNow, gv } from './gavor.js';
import { roomOpen, pendingItems, nextUnlock } from './house.js';
import { weekSolved, weekMissed } from './vecka.js';
import { KIND_ID } from './puzzle.js';
import { VERSION } from './config.js';
import { evOn, evClaimable, EV_NAME } from './handelse.js';
import { offerOn } from './erbjudande.js';
import { productLive } from './shop.js';

export function makeStart(G) {
  let time = 0;
  music('meny'); ambience(null);
  const flies = [0, 1].map((i) => ({ ph: i * 2.4, s: i ? 'butterfly_a' : 'butterfly_b' }));
  const snow = Array.from({ length: 26 }, (_, i) => ({ x: (i * 53) % 264, ph: i * 1.7, v: 9 + (i % 5) * 3 }));
  return {
    name: 'start',
    draw(c, dt) {
      time += dt;
      const W = ui.W, H = ui.H, bg = spr('title_bg');
      c.fillStyle = '#6cb9d4'; c.fillRect(0, 0, W, H);
      if (bg) { const y = H > bg.h ? H - bg.h : Math.min(0, H - bg.h + 10), x = Math.round((W - bg.w) / 2); if (y > 0) c.drawImage(bg.img, 0, 0, bg.w, 1, x, 0, bg.w, y); draw(c, 'title_bg', x, y); for (let k = 0; k < 3; k++) { const ph = (time * 0.6 + k * 0.37) % 1; if (ph < 0.25) draw(c, 'title_glint', x + 96 + k * 31, y + 176 + (k * 37) % 60, Math.floor(ph * 16)); } }
      for (const f of flies) draw(c, f.s, W / 2 + Math.sin(time * 0.4 + f.ph) * 70, H * 0.62 + Math.sin(time * 1.1 + f.ph) * 16, Math.floor(time * 8));
      // händelsen: det snöar utanför växthuset
      const fest = evOn();
      if (fest) for (const f of snow) { const yy = ((time * f.v + f.ph * 40) % (H + 8)) - 4, xx = (f.x + Math.sin(time * 0.7 + f.ph) * 6) % W; draw(c, 'fx_snow', xx, yy, Math.floor(f.ph) % 2) || (c.fillStyle = C.paper, c.fillRect(Math.round(xx), Math.round(yy), 2, 2)); }
      // logotypen
      const lg = spr('logo'), ly = ui.safeT + 12 + Math.round(Math.sin(time * 1.2) * 1.5);
      if (lg) draw(c, 'logo', Math.round((W - lg.w) / 2), ly); else { text(c, 'PLANT LOGIC', W / 2, ly + 10, { font: 'big', align: 'center', color: C.cream, outline: C.ink }); text(c, 'GRID LOGIC', W / 2, ly + 28, { align: 'center', color: C.cream, outline: C.ink }); }
      // sviten och stjärnorna
      const cy = ui.safeT + 3;
      const sN = giftReady() ? streakNow() : gv.streak;
      // knapparna
      // nerifrån och upp: ikonraden med ett ord under varje ikon, Rum och banor, Dagens rabatt, Spela
      const bw = Math.min(W - 40, 150), bx = (W - bw) >> 1, iy = H - ui.safeB - 51, by = iy - 105;
      const nx = G.nextSpec();
      button(c, bx, by, bw, 36, t('Spela'), () => G.playNext(), { icon: 'play', subFont: 'med', sub: nx ? t(ROOMS.find((r) => r.id === nx.room).name) + ' · ' + levelLabel(nx.room, nx.index) : null });
      if (fest) button(c, bx + 8, by - 28, bw - 16, 22, t(EV_NAME), () => G.menus.show('event'), { color: 'blue', icon: 'event', font: 'med', dot: evClaimable(), sound: 'open' });
      // dagens rabatt öppnas efter fem lösta banor: den har växter som en helt ny spelare inte har mött
      const dd = dailyDone(), dLas = (save.wins | 0) < 5 && !dd;
      // när dagens rabatt är löst blir knappen veckans kalender: där spelas missade dagar ikapp
      const ikapp = dd ? weekMissed() : 0;
      button(c, bx, by + 40, bw, 26, dd ? fit(t('Veckans trädgård') + ' · ' + weekSolved() + '/7', bw - 30, 'med') : t('Dagens rabatt'), () => (dd ? G.menus.show('week') : G.goto('play', { daily: dayNo() })), { color: (dd && !ikapp) || dLas ? 'cream' : 'yellow', icon: dd ? 'calendar' : dLas ? 's_lock' : 'calendar', font: 'med', dot: (!dd && !dLas) || ikapp > 0, disabled: dLas, onDisabled: () => { G.flash = { s: 5 - (save.wins | 0) === 1 ? t('Lös 1 bana till först') : t('Lös {0} banor till först', 5 - (save.wins | 0)), life: 3 }; } });
      button(c, bx, by + 70, bw, 26, t('Rum och banor'), () => G.goto('map'), { color: 'cream', icon: 'star', font: 'med', sound: 'open' });
      const icons = [['home', t('Växthus'), () => G.goto('house'), pendingItems() > 0], ['gift', t('Gåva'), () => G.menus.show('gift'), giftReady()], ['album', t('Samling'), () => G.menus.show('album', 0), false], ['shop', t('Butik'), () => G.menus.show('shop', offerOn() ? 'start' : null), offerOn()], ['friends', t('Vänner'), () => G.menus.show('friends'), false], ['gear', t('Mer'), () => G.menus.show('settings'), false]];
      const sw = Math.min(36, Math.floor((W - 12) / icons.length)), tot = sw * icons.length, ix = (W - tot) >> 1;
      nine(c, 'panel_glass', ix - 4, iy - 5, tot + 8, 46, (cc, X, Y, W2, H2) => { cc.fillStyle = 'rgba(244,241,222,0.7)'; cc.fillRect(X, Y, W2, H2); });
      icons.forEach(([nm, lab, f, dot], i) => {
        const x0 = ix + i * sw;
        roundButton(c, x0 + ((sw - 24) >> 1), iy, nm, null, { dot });
        text(c, fit(lab, sw - 1, 'small'), x0 + sw / 2, iy + 28, { font: 'small', align: 'center', color: C.ink });
        ui.hit(x0, iy - 4, sw, 44, f, { sound: 'open' });
      });
      // räknarna överst på en glasskylt (träffytan är 44 punkter hög)
      nine(c, 'panel_glass', 4, cy, 46, 20, (cc, X, Y, W2, H2) => { cc.fillStyle = 'rgba(244,241,222,0.7)'; cc.fillRect(X, Y, W2, H2); });
      icon(c, 'streak', 7, cy + 2); text(c, sN, 26, cy + 7, { color: C.ink });
      ui.hit(0, cy - 4, 54, 28, () => G.menus.show('gift'), { sound: 'open' });
      const st = String(totalStars()), sw2 = tw(st) + 30;
      nine(c, 'panel_glass', W - sw2 - 4, cy, sw2, 20, (cc, X, Y, W2, H2) => { cc.fillStyle = 'rgba(244,241,222,0.7)'; cc.fillRect(X, Y, W2, H2); });
      icon(c, 'star', W - sw2 - 1, cy + 2); text(c, st, W - 9, cy + 7, { align: 'right', color: C.ink });
      ui.hit(W - sw2 - 8, cy - 4, sw2 + 8, 28, () => G.goto('map'), { sound: 'open' });
      text(c, 'v' + VERSION, W - 3, H - ui.safeB - 7, { font: 'small', align: 'right', color: 'rgba(60,36,30,0.5)' });
    },
  };
}

export function makeMap(G, startRoom = null) {
  let time = 0;
  // öppna rum står först i rumsraden, låsta efter dem (ordningen i ROOMS är annars den de kom i)
  const ordning = () => [...ROOMS.filter((r) => roomOpen(r)), ...ROOMS.filter((r) => !roomOpen(r))];
  let rid = ROOMS.some((r) => r.id === startRoom) ? startRoom : ROOMS.some((r) => r.id === save.playRoom) ? save.playRoom : 'orangery';
  let glid = { dir: 0, t: -9 }, stripX = null;
  const valj = (id, dir = 0) => { if (id === rid) return; const o = ordning(), i0 = o.findIndex((r) => r.id === rid), i1 = o.findIndex((r) => r.id === id); if (i1 < 0) return; glid = { dir: dir || (i1 > i0 ? 1 : -1), t: time }; rid = id; ui.resetScroll('levels'); scene.scrolled = false; if (!roomOpen(o[i1])) G.st8Once?.('last_rum_' + id); };
  const steg = (d) => { const o = ordning(), i = o.findIndex((r) => r.id === rid) + d; if (i >= 0 && i < o.length) { play('page'); valj(o[i].id, d); } };
  music('meny'); ambience(null);
  const scene = {
    name: 'map',
    swipe: steg,                                          // svep i sidled byter rum
    draw(c, dt) {
      time += dt;
      const W = ui.W, H = ui.H, rum = ordning(), ri = Math.max(0, rum.findIndex((r) => r.id === rid)), room = rum[ri], open = roomOpen(room), n = levelCount(room.id);
      // bakgrund: glasväggen och golvet
      c.fillStyle = '#6cb9d4'; c.fillRect(0, 0, W, H);
      const wall = spr('glass_wall'), sky = spr('sky');
      if (sky) for (let x = 0; x < W; x += sky.w) c.drawImage(sky.img, x, 0);
      if (wall) for (let x = Math.round(W / 2 - wall.w / 2) % wall.w - wall.w; x < W; x += wall.w) draw(c, 'glass_wall', x, 0);
      c.fillStyle = '#dccaa4'; c.fillRect(0, 124, W, H);
      if (spr('floor_a')) for (let y = 124, r = 0; y < H; y += 24, r++) for (let x = Math.round(W / 2) % 24 - 24, q = 0; x < W; x += 24, q++) draw(c, (q * 7 + r * 3) % 5 ? 'floor_a' : 'floor_b', x, y);
      const y0 = ui.safeT + 3;
      roundButton(c, 4, y0, 'back', () => G.goto('start'), { sound: 'close' });
      roundButton(c, W - 28, y0, 'home', () => G.goto('house', room.id), { dot: pendingItems() > 0 });
      const pw = Math.min(W - 12, 210), px = (W - pw) >> 1, py = y0 + 28;
      // rumsraden: ett kort per rum, det valda gult. Raden följer det valda rummet och går att trycka på
      const kw = 30, sy = py + 62, vis = pw, maxX = Math.max(0, rum.length * kw - vis), mal = Math.max(0, Math.min(maxX, ri * kw + kw / 2 - vis / 2));
      stripX = stripX === null ? mal : stripX + (mal - stripX) * Math.min(1, dt * 10);
      ui.clip(c, px, sy - 4, pw, 34);
      rum.forEach((r, i) => {
        const x = px + i * kw - Math.round(stripX), op = roomOpen(r), sel = i === ri;
        if (x < px - kw || x > px + pw) return;
        const ik = r.plants ? 'icon_' + KIND_ID[r.plants[0]] : 's_star';
        button(c, x + 1, sy, kw - 2, 24, '', () => valj(r.id), { color: sel ? 'yellow' : op ? 'green' : 'cream', icon: op ? (spr(ik) ? ik : 's_star') : 's_lock', sound: 'page' });
        if (roomMaster(r.id)) icon(c, 's_star', x + kw - 11, sy - 3);   // mästarmärket: alla banor med tre stjärnor
        else if (r.isNew && !levelStars(r.id, 0)) draw(c, 'dot', x + kw - 8, sy - 2);
      });
      ui.unclip(c);
      // rummet glider in från det håll man gick åt
      const gl = Math.max(0, 1 - (time - glid.t) / 0.18), off = Math.round(glid.dir * gl * gl * W);
      c.save(); c.translate(off, 0);
      const klar = () => c.restore();
      // rummets skylt
      nine(c, 'panel_paper', px, py, pw, 58);
      const th = open ? 'thumb_' + room.id : 'thumb_locked';
      draw(c, th, px + 6, py + 7) || (c.fillStyle = C.green, c.fillRect(px + 6, py + 7, 72, 44));
      { const nf = tw(t(room.name), 'big') > pw - 90 ? 'med' : 'big'; text(c, fit(t(room.name), pw - 90, nf), px + 84, py + (nf === 'big' ? 8 : 11), { font: nf, color: C.ink }); }
      icon(c, 's_star', px + 84, py + 27); text(c, `${roomStars(room.id)}/${n * 3}`, px + 96, py + 29, { font: 'small', color: C.green3 });
      if (roomMaster(room.id)) { icon(c, 'crown', px + 132, py + 23); text(c, t('Mästare'), px + 150, py + 29, { font: 'small', color: C.terra2 }); }
      if (room.isNew) { const nl = t('NY'), nw = tw(nl, 'small') + 6; c.fillStyle = C.ink; c.fillRect(px + pw - nw - 7, py + 26, nw + 2, 11); c.fillStyle = Math.floor(time * 2) % 2 ? C.terra : C.terra2; c.fillRect(px + pw - nw - 6, py + 27, nw, 9); text(c, nl, px + pw - nw / 2 - 6, py + 29, { font: 'small', align: 'center', color: C.paper }); }
      bar(c, px + 84, py + 40, pw - 94, roomSolved(room.id) / Math.max(1, n));
      // «Fortsätt» längst ner: nästa olösta bana i rummet man senast spelade i
      const nx = G.nextSpec(), fy = H - ui.safeB - 32;
      const snabbOn = (save.wins | 0) >= 10, sw = snabbOn && nx ? 58 : 0;   // Snabbrabatten: från tionde lösta banan
      c.save(); c.translate(-off, 0);
      if (nx) button(c, px + 10, fy, pw - 20 - sw, 26, fit(t('Fortsätt') + ': ' + t(ROOMS.find((r) => r.id === nx.room).name) + ' ' + levelLabel(nx.room, nx.index), pw - 50 - sw), () => G.playNext(), { icon: 'play', font: 'med' });
      if (snabbOn) button(c, nx ? px + pw - 10 - 54 : px + 10, fy, nx ? 54 : pw - 20, 26, nx ? '3 min' : t('Snabbrabatten'), () => G.menus.show('snabb'), { color: 'yellow', icon: 'clock', font: 'med', sound: 'open', dot: !save.snabb });
      c.restore();
      const gy = py + 94, gh = (nx || snabbOn ? fy - 6 : H - ui.safeB - 6) - gy;
      if (!open) {
        // provbanan: rummets första bana går att spela innan rummet är öppet, så att man vet vad man låser upp
        const provad = levelStars(room.id, 0) > 0;
        const prova = (y) => { if (provad) text(c, t('Provbanan är löst'), W / 2, y + 7, { align: 'center', color: C.green3 }); else button(c, W / 2 - 62, y, 124, 24, t('Prova en bana'), () => { G.st8Once?.('prov_rum_' + room.id); G.goto('play', { room: room.id, index: 0, prov: true }); }, { icon: 'play', font: 'med' }); };
        nine(c, 'panel_paper', px, gy, pw, room.paid ? 124 : 112);
        icon(c, 'lock', W / 2 - 8, gy + 10);
        if (room.paid) { para(c, t('60 nya banor med kaktusen, som vill stå ifred i solen.'), px + 10, gy + 32, pw - 20, { align: 'center', color: C.ink }); button(c, W / 2 - 62, gy + 62, 124, 24, t('Öppna i butiken'), () => G.menus.show('shop', room.paid), { color: 'yellow', icon: 'shop', font: 'med' }); prova(gy + 92); }
        else if (room.map) {   // de nya rummen: stjärnor, eller nyckeln som öppnar alla rum
          nine(c, 'panel_paper', px, gy, pw, 154);
          icon(c, 'lock', W / 2 - 8, gy + 10);
          const pk = room.pack && productLive(room.pack) ? room.pack : null;   // 1.2-rummen: paketet öppnar dem också (när det finns i butiken)
          para(c, pk ? t('Öppnas vid {0} stjärnor, eller direkt med Odlarpaketet. Du har {1}.', room.need, totalStars()) : t('Öppnas vid {0} stjärnor, eller direkt med Trädgårdsmästarens nyckel. Du har {1}.', room.need, totalStars()), px + 10, gy + 32, pw - 20, { align: 'center', color: C.ink });
          bar(c, px + 20, gy + 78, pw - 40, totalStars() / room.need);
          button(c, W / 2 - 62, gy + 94, 124, 24, t('Öppna i butiken'), () => G.menus.show('shop', pk || 'key'), { color: 'yellow', icon: pk ? 'shop' : 'key', font: 'med' });
          prova(gy + 122);
        }
        else { para(c, t('Öppnas vid {0} stjärnor. Du har {1}.', room.need, totalStars()), px + 10, gy + 34, pw - 20, { align: 'center', color: C.ink }); bar(c, px + 20, gy + 66, pw - 40, totalStars() / room.need); prova(gy + 80); }
        klar(); return;
      }
      // banorna
      // mästarrabatterna står sist, under en egen rubrik
      const bas = baseCount(room.id) || n, mOpen = baseSolved(room.id) >= bas, MH = n > bas ? 18 : 0, basRows = Math.ceil(bas / 5);
      const cols = 5, cw = Math.floor((pw - 4) / cols), rows = basRows + Math.ceil((n - bas) / cols), rh = 38;
      nine(c, 'panel_seed', px - 3, gy - 4, pw + 6, gh + 8);
      const sc = ui.scroll('levels', px, gy + 4, pw, gh - 8, rows * rh + MH);
      if (!this.scrolled) { this.scrolled = true; const nl = Math.max(0, nextLevel(room.id)); sc.y = Math.max(0, Math.min(sc.max, Math.floor(nl / cols) * rh - rh)); }
      ui.clip(c, px, gy + 4, pw, gh - 8);
      for (let i = 0; i < n; i++) {
        const mi = i - bas, ms = mi >= 0, kol = ms ? mi % cols : i % cols, rad = ms ? basRows + Math.floor(mi / cols) : Math.floor(i / cols);
        const x = px + 2 + kol * cw + ((cw - 30) >> 1), y = gy + 6 + rad * rh + (ms ? MH : 0) - Math.round(sc.y);
        if (mi === 0 && y - MH > gy - 20 && y - MH < gy + gh) { icon(c, 'crown', px + 4, y - MH - 2); text(c, fit(mOpen ? t('Mästarrabatter') : t('Mästarrabatter: lös rummets banor först'), pw - 30, 'small'), px + 23, y - MH + 3, { font: 'small', color: mOpen ? C.terra2 : C.grey }); }
        if (y < gy - rh || y > gy + gh) continue;
        const st = levelStars(room.id, i), lo = levelOpen(room.id, i), nxt = lo && !st && nextLevel(room.id) === i;
        button(c, x, y, 30, 26, lo ? (ms ? 'M' + (mi + 1) : String(i + 1)) : '', () => G.goto('play', { room: room.id, index: i }), { color: st ? 'green' : nxt ? 'yellow' : 'cream', font: 'med', disabled: !lo, icon: lo ? null : 's_lock' });
        if (st) for (let k = 0; k < st; k++) draw(c, 's_star', x + ((30 - st * 10) >> 1) + k * 10, y + 25);
        if (nxt && Math.floor(time * 2) % 2) { c.strokeStyle = C.terra; c.lineWidth = 1; c.strokeRect(x - 0.5, y - 0.5, 31, 27); }
      }
      ui.unclip(c);
      klar();
    },
  };
  return scene;
}
