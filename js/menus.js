// Rutorna som ligger ovanpå scenerna: paus, löst!, regelboken, butiken, dagens belöning, vänner, inställningar,
// fler spel, frågan om notiser och belöningsrutan. Allt ritat i växthusets eget formspråk (ui.js).
import { ui, C, text, tw, nine, button, roundButton, panel, bar, stars, dim, para, paraH, wrap, lineH, icon, fmtTime, fit } from './ui.js';
import { draw, animFrame, spr } from './assets.js';
import { play, isMuted, setMuted, isMusicOff, setMusicOff, isAmbOff, setAmbOff } from './sound.js';
import { t, LANG, LANGS, setLang } from './i18n.js';
import { KIND_ID, KINDS } from './puzzle.js';
import { save, persist, resetSave, hintWait, ROOMS, totalStars, dayNo, dailyDone, HINT_MAX, levelCount } from './state.js';
import { PRODUCTS, ORDER, owns, hasKey } from './kop.js';
import { buy, restore, priceText, canBuy, productLive } from './shop.js';
import { offerOn, offerLeft, offerBand } from './erbjudande.js';
import { HERB_NEED, herbCount, herbHas, herbCards, PINS, hasPin, setPin } from './samling.js';
import { DIPLOM, dipHas, dipProgress, dipCount } from './diplom.js';
import { EV_NAME, EV_STEG, evDaysLeft, evProgress, evClaim } from './handelse.js';
import { gcState, gcReady, gcShow } from './gamecenter.js';
import { CARDS, MILESTONES, gv, giftReady, streakNow, claim, freezes, nextMilestone } from './gavor.js';
import { askOnce, declineAsk, notisOn, setNotis, notisAvailable } from './notify.js';
import { V, nameText, addFriend, removeFriend, loadFriends, hello } from './vanner.js';
import { RULES } from './texts.js';
import { APP_STORE_ID, VERSION, WEB } from './config.js';
import { nextUnlock, knownKinds } from './house.js';
import { weekDays, weekSolved, weekMissed, weekClaimed, weekNextPot, monthDay, WEEK_TIPS, WEEK_GROW } from './vecka.js';

const openUrl = (u) => { try { window.open(u, '_blank'); } catch { /* ok */ } };

export function makeMenus(G) {
  let cur = null, arg = null, t0 = 0, time = 0, msg = null, busy = false, tab = 0, hopp = -1;
  const queue = [];
  let ut = null;                                          // rutan som just stängdes: ritas en kort stund medan den tonas ut
  let after = null;                                       // det som ska hända när vinstrutans belöningar är visade (nästa bana, kartan)
  const M = {
    get open() { return cur; },
    show(name, a = null) { if (cur && name === 'reward') { queue.push(a); return; } if (cur === 'reward' && arg) queue.unshift(arg); /* en belöningsruta som täcks av en annan ruta visas efteråt */ cur = name; arg = a; t0 = time; msg = null; if (name !== 'win') play('open'); if (name === 'friends') refreshFriends(); if (name === 'shop') { G.st8Once?.('butik_oppnad'); G.st8Once?.('butik_fran_' + (G.sceneName || 'start') + (a ? '_' + a : '')); hopp = -1; } if (name === 'album') { tab = a | 0; ui.resetScroll('diplom'); } },
    hide() { if (cur && cur !== 'win' && DRAW[cur]) ut = { name: cur, arg, t0, t: time }; cur = null; arg = null; if (queue.length) M.show('reward', queue.shift()); else if (after) { const f = after; after = null; f(); } },
    // stäng rutan, visa belöningarna som väntar och gå först därefter vidare: en belöning ska aldrig hamna över nästa banas guide
    leave(f) { after = f; M.hide(); },
    reward(r) { if (cur) queue.push(r); else M.show('reward', r); },
    draw(c, dt) {
      time += dt;
      if (ut && (cur || time - ut.t > 0.12)) ut = null;
      if (ut) {                                           // den stängda rutan sjunker undan och tonas ut
        const k = (time - ut.t) / 0.12, sa = arg, st = t0;
        c.save(); c.globalAlpha = Math.max(0, 1 - k); c.translate(0, Math.round(k * 8)); ui.noHit = true; arg = ut.arg; t0 = ut.t0;
        try { DRAW[ut.name](c); } catch { /* rutans innehåll finns inte längre */ }
        arg = sa; t0 = st; ui.noHit = false; c.restore();
      }
      if (cur && DRAW[cur]) {
        ui.block(); /* tryck bredvid rutan får inte nå knapparna under */
        const k = cur === 'win' ? 1 : Math.min(1, (time - t0) / 0.14);   // vinstrutan har sin egen rörelse
        if (k < 1) { c.save(); c.globalAlpha = k; c.translate(0, Math.round((1 - k) * (1 - k) * 14)); DRAW[cur](c); c.restore(); } else DRAW[cur](c);
      }
    },
  };
  const close = () => { play('close'); M.hide(); };
  const center = (w, h) => [Math.round((ui.W - w) / 2), Math.round(ui.safeT + (ui.H - ui.safeT - ui.safeB - h) / 2)];
  const PW = () => Math.min(ui.W - 16, 216);   // stängkrysset sticker ut 7 px till höger om rutan och ska ligga innanför kanten
  const say = (s) => { msg = { s, t: time }; };
  let gava = null;                                        // kortet som just togs emot: vänds, och belöningen hoppar ut
  let armed = null;                                       // vännen som ett första tryck på krysset har pekat ut
  const msgLine = (c, x, y, w) => { if (msg && time - msg.t < 4) para(c, msg.s, x, y, w, { align: 'center', color: C.terra2, font: 'small' }); };

  // ---------- vänner ----------
  let fr = { loading: false, err: false, code: '', adding: false };
  async function refreshFriends() { fr.loading = true; fr.err = false; await hello(); const r = await loadFriends(dayNo()); fr.loading = false; fr.err = !r.ok; }

  // köpknappen (butiken och startpaketets ruta)
  const doBuy = async (k) => {
    if (busy) return; busy = true; const r = await buy(k); busy = false;
    if (r === 'ok') { play('buy'); G.onBought(k); } else if (r === 'web') say(t('Köpen finns i iPhone-appen.')); else if (r === 'pending') say(t('Köpet väntar på godkännande.')); else if (r === 'error') say(t('Köpet gick inte igenom. Försök igen.'));
    return r;
  };
  const tag = (c, s0, x, y, blink = false) => { const nw = tw(s0, 'small') + 6; c.fillStyle = C.ink; c.fillRect(x - 1, y - 1, nw + 2, 11); c.fillStyle = blink && Math.floor(time * 2) % 2 ? C.terra : C.terra2; c.fillRect(x, y, nw, 9); text(c, s0, x + nw / 2, y + 2, { font: 'small', align: 'center', color: C.paper }); };

  const DRAW = {
    pause(c) {
      dim(c);
      const w = 150, h = 176, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Paus'), close);
      const b = (i, label, f, o = {}) => button(c, p.x + 6, p.y + 4 + i * 26, p.w - 12, 22, label, f, o);
      b(0, t('Fortsätt'), close);
      b(1, t('Börja om banan'), () => { G.scene.restart?.(); M.hide(); }, { color: 'cream' });
      b(2, t('Inställningar'), () => M.show('settings'), { color: 'cream', icon: 'gear' });
      b(3, t('Rum och banor'), () => { const r = G.scene?.spec?.room; M.hide(); G.goto('map', r); }, { color: 'cream', icon: 'star' });
      b(4, t('Till startskärmen'), () => { M.hide(); G.goto('start'); }, { color: 'cream', icon: 'home' });
    },

    win(c) {
      const r = arg, el = time - t0, w = PW(), nu = nextUnlock();
      const band = !r.daily && offerBand();
      const h = 178 + (r.daily ? 26 : 0) + (band ? 26 : 0), [x, y0] = center(w, h), y = y0 + Math.round(Math.max(0, 1 - el * 4) * 40);
      dim(c, Math.min(0.45, el));
      const p = panel(c, x, y, w, h, null, null, 'panel_seed');
      nine(c, 'ribbon', x + 18, y - 8, w - 36, 22, (cc, X, Y, W2, H2) => { cc.fillStyle = C.terra; cc.fillRect(X, Y, W2, H2); });
      text(c, t('Löst!'), x + w / 2, y - 4, { font: 'big', align: 'center', color: C.paper, shadow: '#96402f' });
      // stjärnorna slår in en i taget
      const sx = x + w / 2 - 37;
      for (let i = 0; i < 3; i++) {
        const on = i < r.stars && el > 0.35 + i * 0.3;
        if (on && !r['s' + i]) { r['s' + i] = 1; play('star'); }
        icon(c, 'star_big' + (on ? '' : '_empty'), sx + i * 25, y + 24 - (on && el < 0.5 + i * 0.3 ? 3 : 0));
      }
      const info = r.hints ? t('{0} · {1} tips', fmtTime(r.secs), r.hints) : t('{0} · utan tips', fmtTime(r.secs));
      text(c, info, x + w / 2, y + 55, { align: 'center', color: C.green3 });
      // växthusets mätare: hur långt till nästa sak
      let yy = y + 70;
      if (nu) {
        const label = r.gained ? t('+{0} till växthuset', r.gained * (hasKey() ? 2 : 1)) : t('Mitt växthus');
        text(c, label, p.x + 2, yy, { font: 'small', color: C.ink });
        text(c, nu.left > 0 ? t('{0} kvar', nu.left) : t('Nytt!'), p.x + p.w - 2, yy, { font: 'small', align: 'right', color: C.terra2 });
        // mätaren fylls på medan man ser på, och stjärnorna flyger dit
        const fick = r.gained * (hasKey() ? 2 : 1), gammal = Math.max(0, Math.min(nu.frac, (save.growth - fick - nu.prev) / Math.max(1, nu.item.th - nu.prev)));
        const fk = fick > 0 ? Math.max(0, Math.min(1, (el - 1.5) / 0.6)) : 1, visad = gammal + (nu.frac - gammal) * fk;
        bar(c, p.x + 2, yy + 8, p.w - 4, visad);
        if (fick > 0) for (let i = 0; i < r.stars; i++) { const q = (el - 1.2 - i * 0.12) / 0.4; if (q <= 0 || q >= 1) continue; const x0 = sx + i * 25 + 8, y0 = y + 32, x1 = p.x + 2 + (p.w - 4) * visad, y1 = yy + 8; draw(c, 's_star', Math.round(x0 + (x1 - x0) * q * q) - 4, Math.round(y0 + (y1 - y0) * q - Math.sin(q * Math.PI) * 10) - 4); }
        text(c, fit(t('Nästa: {0}', t(nu.name)), p.w - 4, 'small'), p.x + 2, yy + 19, { font: 'small', color: C.grey });
      }
      yy += 34;
      const news = G.pendingItems();
      if (news) { const forst = G.pendingFirst?.(); button(c, p.x + 4, yy, p.w - 8, 22, forst ? fit(t('Nytt: {0}', t(forst.sv)), p.w - 40) : t('Nytt i växthuset!'), () => { M.hide(); G.goto('house'); }, { color: 'yellow', icon: 'home', dot: true }); yy += 26; }
      // startpaketet som ett band: priset står på knappen och köpet görs här, utan att lämna rutan
      if (band) { button(c, p.x + 4, yy, p.w - 8, 22, fit(t('Startpaketet') + ' · ' + (priceText('start') || t('Köp')), p.w - 40), () => { G.st8Once?.('erbjudande_band_tryck'); doBuy('start'); }, { color: 'yellow', icon: 'gift', font: 'med' }); yy += 26; }
      if (r.daily) {
        button(c, p.x + 4, yy, (p.w - 12) >> 1, 22, t('Dela'), () => G.shareDaily(r), { color: 'blue', icon: 'share' });
        button(c, p.x + 8 + ((p.w - 12) >> 1), yy, (p.w - 12) >> 1, 22, t('Vänner'), () => { M.hide(); G.afterWin(r, 'start'); if (!cur || cur === 'reward') M.show('friends'); }, { color: 'cream', icon: 'friends' });   // vänlistan över startskärmen: annars står man kvar på den lösta rabatten när listan stängs
        yy += 26;
        button(c, p.x + 4, yy, p.w - 8, 24, t('Klar'), () => M.leave(() => G.afterWin(r, 'start')), {});
      } else {
        const nxt = G.nextAfter(r.spec);
        button(c, p.x + 4, yy, 38, 24, '', () => M.leave(() => G.afterWin(r, 'map')), { color: 'cream', icon: 'back' });
        button(c, p.x + 46, yy, p.w - 50, 24, nxt ? t('Nästa bana') : t('Till kartan'), () => M.leave(() => G.afterWin(r, nxt ? 'next' : 'map')), { icon: nxt ? 'play' : null });
      }
      msgLine(c, p.x, y + h + 4, p.w);
    },

    rules(c) {
      dim(c);
      const kinds = G.scene?.P?.kinds || knownKinds();
      if (!kinds.includes(arg)) arg = kinds[0];
      const R = RULES[arg], w = PW(), tx = 64;
      const bodyH = R.rule.reduce((a, s) => a + paraH(t(s), w - 18 - tx - 4) + 5, 0);
      const h = Math.max(118, 54 + bodyH) + 30, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Regelboken'), close, 'panel_note');
      // växten, levande
      nine(c, 'panel_dark', p.x + 2, p.y + 2, 54, 60, (cc, X, Y, W2, H2) => { cc.fillStyle = C.green3; cc.fillRect(X, Y, W2, H2); });
      const nm = 'plant_' + KIND_ID[arg];
      draw(c, 'soil_' + (R.icons[0] === 's_shade' ? 'shade' : 'sun') + '_a', p.x + 17, p.y + 28);
      draw(c, nm, p.x + 17, p.y + 20, animFrame(nm, Math.floor(time / 3) % 2 ? 'happy' : 'idle', time));
      text(c, t(R.name), p.x + tx, p.y + 2, { font: 'big', color: C.ink });
      let ix = p.x + tx, yy = p.y + 20;
      for (const nmI of R.icons) { const s = spr(nmI); draw(c, nmI, ix, yy + 8 - ((s?.h || 10) >> 1)); ix += (s?.w || 10) + 4; }
      yy += 20;
      for (const s of R.rule) { text(c, '•', p.x + tx - 7, yy, { color: C.terra2 }); yy += para(c, t(s), p.x + tx, yy, p.w - tx - 4, { color: C.ink }) + 5; }
      // flikar: de andra växterna
      const tw0 = Math.min(30, Math.floor((w - 6) / kinds.length)), total = kinds.length * tw0, fx = Math.round(x + (w - total) / 2), fy = y + h - 34;
      kinds.forEach((k, i) => {
        const sel = k === arg, bx = fx + i * tw0;
        nine(c, sel ? 'tab_sel' : 'tab', bx, fy, tw0 - 2, 24, (cc, X, Y, W2, H2) => { cc.fillStyle = sel ? C.sun : C.cream2; cc.fillRect(X, Y, W2, H2); });
        draw(c, 'icon_' + KIND_ID[k], bx + ((tw0 - 18) >> 1), fy + 4) || text(c, k, bx + 8, fy + 8);
        ui.hit(bx - 1, fy - 2, tw0, 28, () => { arg = k; }, { sound: 'page' });
      });
    },

    shop(c) {
      dim(c);
      // nya produkter visas först när App Store har gett ett pris, startpaketet bara medan erbjudandet gäller
      const list = ORDER.filter((k) => productLive(k) && (!PRODUCTS[k].offer || offerOn()));
      // vad köpet ger, i siffror och bilder: rummen och banorna som öppnas och växterna som finns där
      const rumFor = (k) => (k === 'key' ? ROOMS.filter((r) => r.paid || r.map) : k === 'garden' ? ROOMS.filter((r) => r.pack === 'garden') : k === 'cactus' ? ROOMS.filter((r) => r.paid === 'cactus') : []);
      const siffror = (k) => { const rr = rumFor(k); return rr.length > 1 ? t('{0} rum · {1} banor', rr.length, rr.reduce((a, r) => a + levelCount(r.id), 0)) : ''; };
      const vaxter = (k) => { let v = ''; for (const r of rumFor(k)) for (const ch of r.plants) if (!v.includes(ch)) v += ch; return [...v]; };
      const w = PW(), RH = (k) => Math.max(k === 'key' ? 64 : 50, 30 + paraH(t(PRODUCTS[k].desc), w - 108, 'small', 8) + (siffror(k) ? 10 : 0) + (vaxter(k).length ? 18 : 0)), total = list.reduce((a, k) => a + RH(k), 0);
      const listH = Math.min(total, ui.H - ui.safeT - ui.safeB - 92), h = 26 + listH + 50, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Butiken'), close, 'panel_seed');
      const sc = ui.scroll('shop', p.x, p.y + 2, p.w, listH, total);
      if (hopp !== t0) { hopp = t0; let o = 0; for (const k of list) { if (k === arg) break; o += RH(k); } sc.y = list.includes(arg) ? Math.max(0, Math.min(sc.max, o - 8)) : 0; }
      ui.clip(c, p.x - 2, p.y + 2, p.w + 4, listH);
      let yy = p.y + 2 - Math.round(sc.y);
      for (const k of list) {
        const pr = PRODUCTS[k], own = pr.once && owns(k), big = k === 'key', hl = arg === k, rowH = RH(k);
        if (yy > p.y + 2 + listH || yy + rowH < p.y) { yy += rowH; continue; }
        nine(c, big ? 'panel_wood' : 'panel_paper', p.x, yy, p.w, rowH - 4, (cc, X, Y, W2, H2) => { cc.fillStyle = big ? '#d9b48a' : C.paper; cc.fillRect(X, Y, W2, H2); });
        if (hl && Math.floor(time * 3) % 2) { c.strokeStyle = C.sun; c.lineWidth = 1; c.strokeRect(p.x + 0.5, yy + 0.5, p.w - 1, rowH - 5); }
        icon(c, pr.icon, p.x + 6, yy + 6);
        text(c, t(pr.name), p.x + 26, yy + 6, { color: big ? C.paper : C.ink, shadow: big ? C.warm : null });
        const sf = siffror(k), vx = vaxter(k);
        if (sf) text(c, sf, p.x + 26, yy + 18, { font: 'small', color: big ? C.sun : C.terra2 });
        para(c, t(pr.desc), p.x + 26, yy + (sf ? 28 : 18), Math.min(p.w - 90, w - 108), { font: 'small', color: big ? C.cream : C.green3, lh: 8 });
        vx.forEach((ch, i) => draw(c, 'icon_' + KIND_ID[ch], p.x + 26 + i * 20, yy + rowH - 26));
        const bw = 54;
        if (own) { icon(c, 'check', p.x + p.w - 36, yy + rowH - 30); }
        else {
          const lbl = pr.offer ? t('{0} h kvar', Math.max(1, Math.ceil(offerLeft() / 3600e3))) : pr.best ? t('Bäst värde') : k === 'garden' ? t('NY') : null;
          // märket får inte ligga över namnet: är namnet långt läggs märket på egen rad ovanför prisknappen
          if (lbl) { const tx = p.x + p.w - tw(lbl, 'small') - 9, krock = p.x + 26 + tw(t(pr.name)) > tx - 3 && rowH >= 60; tag(c, lbl, tx, krock ? yy + rowH - 46 : yy + 4, !!pr.offer); }
          button(c, p.x + p.w - bw - 5, yy + rowH - 33, bw, 22, canBuy() ? (priceText(k) || t('Köp')) : t('I appen'), () => doBuy(k), { color: big ? 'yellow' : 'green', font: 'med' });
        }
        yy += rowH;
      }
      ui.unclip(c);
      yy = p.y + 2 + listH;
      button(c, p.x + 20, yy + 2, p.w - 40, 20, t('Återställ köp'), async () => { const r = await restore(); say(r === 'web' ? t('Köpen finns i iPhone-appen.') : r === 'error' ? t('Det gick inte att nå App Store.') : r > 0 ? t('Dina köp är tillbaka!') : t('Inga köp att återställa.')); if (r > 0) G.onBought(null); }, { color: 'cream', icon: 'restore' });
      para(c, t('Engångsköp – inga prenumerationer. Köpen följer ditt Apple-konto.'), p.x, yy + 27, p.w, { font: 'small', align: 'center', color: C.grey, lh: 8 });
      msgLine(c, p.x, y + h + 4, p.w);
    },

    // Snabbrabatten: utan arg = startrutan (vad det är, ditt bästa), med arg = resultatet när tiden är ute
    snabb(c) {
      dim(c);
      const r = arg, w = Math.min(PW(), 190), h = r ? 170 : 150, [x, y] = center(w, h);
      const ut0 = () => { play('close'); M.hide(); if (r) G.goto('map'); };
      const p = panel(c, x, y, w, h, r ? t('Tiden är ute!') : t('Snabbrabatten'), ut0, 'panel_seed');
      const best = save.snabb?.best | 0;
      if (!r) {
        icon(c, 'clock', p.x + p.w / 2 - 8, p.y + 4);
        para(c, t('Tre minuter. Lös så många små rabatter du hinner!'), p.x + 4, p.y + 26, p.w - 8, { align: 'center', color: C.ink });
        text(c, best ? t('Ditt bästa: {0}', best) : t('Varje löst rabatt räknas.'), p.x + p.w / 2, p.y + 62, { align: 'center', font: 'small', color: C.green3 });
        button(c, p.x + 10, p.y + p.h - 34, p.w - 20, 26, t('Starta'), () => { M.hide(); G.snabbStart(); }, { icon: 'play' });
        return;
      }
      text(c, String(r.n), p.x + p.w / 2, p.y + 4, { font: 'big', align: 'center', color: C.terra2 });
      text(c, r.n === 1 ? t('rabatt på tre minuter') : t('rabatter på tre minuter'), p.x + p.w / 2, p.y + 26, { align: 'center', color: C.ink });
      if (r.rek) { for (let i = 0; i < 4; i++) { const a = i * 1.57 + time; draw(c, 'sparkle', p.x + p.w / 2 + Math.cos(a) * 30 - 4, p.y + 12 + Math.sin(a) * 8 - 4, Math.floor(time * 6 + i)); } text(c, t('Nytt rekord!'), p.x + p.w / 2, p.y + 42, { align: 'center', color: C.terra2 }); }
      else text(c, t('Ditt bästa: {0}', r.best), p.x + p.w / 2, p.y + 42, { align: 'center', font: 'small', color: C.green3 });
      if (r.grow) text(c, t('+{0} till växthuset', r.grow), p.x + p.w / 2, p.y + 58, { align: 'center', font: 'small', color: C.green3 });
      button(c, p.x + 6, p.y + p.h - 62, p.w - 12, 24, t('En gång till'), () => { M.hide(); G.snabbStart(); }, { icon: 'play' });
      button(c, p.x + 6, p.y + p.h - 34, (p.w - 16) >> 1, 22, t('Dela'), () => { G.share(t('Jag löste {0} rabatter på tre minuter i Snabbrabatten. Slår du det?', r.n) + '\n'); G.st8Once?.('snabb_delad'); }, { color: 'blue', icon: 'share' });
      button(c, p.x + 10 + ((p.w - 16) >> 1), p.y + p.h - 34, (p.w - 16) >> 1, 22, t('Klar'), ut0, { color: 'cream' });
    },

    // veckans trädgård: de sju dagliga rabatterna måndag–söndag. Missade dagar spelas ikapp härifrån.
    week(c) {
      dim(c);
      const w = PW(), h = 176, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Veckans trädgård'), close, 'panel_seed');
      const no = dayNo(), days = weekDays(no), n = weekSolved(no), cw = Math.floor(p.w / 7), x0 = p.x + ((p.w - cw * 7) >> 1);
      days.forEach((d, i) => {
        const bx = x0 + i * cw + ((cw - 26) >> 1), by = p.y + 14, done = dailyDone(d), today = d === no, fut = d > no;
        text(c, String(monthDay(d)), bx + 13, p.y + 3, { font: 'small', align: 'center', color: today ? C.terra2 : C.grey });
        button(c, bx, by, 26, 26, '', () => { M.hide(); G.goto('play', { daily: d }); }, { color: done ? 'green' : today ? 'yellow' : 'cream', icon: fut ? 's_lock' : done ? 'check' : 'play', disabled: fut });
        if (done) for (let k = 0; k < done.stars; k++) draw(c, 's_star', bx + ((26 - done.stars * 8) >> 1) + k * 8 - 1, by + 26);
        else if (today && Math.floor(time * 2) % 2) { c.strokeStyle = C.terra; c.lineWidth = 1; c.strokeRect(bx - 0.5, by - 0.5, 27, 27); }
      });
      const yy = p.y + 56;
      text(c, t('{0} av 7 lösta', n), p.x + 2, yy, { color: C.ink });
      bar(c, p.x + 2, yy + 12, p.w - 4, n / 7);
      const pot = weekNextPot(), klar = weekClaimed(no);
      nine(c, 'panel_paper', p.x, yy + 26, p.w, 58);
      if (pot && !klar) draw(c, 'rare_' + pot, p.x + 8, yy + 37); else icon(c, klar ? 'check' : 'drop', p.x + 12, yy + 46);
      para(c, klar ? t('Veckan är klar! En ny vecka börjar på måndag.') : pot ? t('Lös alla sju rabatterna i veckan, så får du en sällsynt kruka till växthuset.') : t('Lös alla sju rabatterna i veckan, så får du {0} tips och {1} tillväxt.', WEEK_TIPS, WEEK_GROW), p.x + 38, yy + 34, p.w - 46, { color: C.ink, font: 'small', lh: 9 });
      if (weekMissed(no) > 0) text(c, t('Missade dagar går att spela ikapp.'), p.x + p.w / 2, yy + 90, { font: 'small', align: 'center', color: C.terra2 });
    },

    // startpaketet: visas en gång (js/erbjudande.js), sedan ligger det i butiken i 72 timmar
    offer(c) {
      dim(c);
      const w = 186, h = 178, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Startpaketet'), close, 'panel_seed');
      for (let i = 0; i < 5; i++) { const a = i * 1.26 + time * 0.8; draw(c, 'sparkle', x + w / 2 + Math.cos(a) * 34 - 4, p.y + 14 + Math.sin(a) * 12 - 4, Math.floor(time * 6 + i)); }
      draw(c, 'soil_sun_a', x + w / 2 - 28, p.y + 2); draw(c, 'mark_flamingo', x + w / 2 - 28, p.y + 2);
      icon(c, 'drop', x + w / 2 + 6, p.y + 6); text(c, '×12', x + w / 2 + 24, p.y + 11, { color: C.ink });
      para(c, t('12 tips och flamingopinnen till ett litet pris. Paketet finns i butiken i 72 timmar.'), p.x, p.y + 34, p.w, { align: 'center', color: C.ink });
      button(c, p.x + 10, p.y + p.h - 54, p.w - 20, 26, canBuy() ? (priceText('start') || t('Köp')) : t('I appen'), async () => { if ((await doBuy('start')) === 'ok' && cur === 'offer') M.hide(); }, { color: 'yellow' });
      button(c, p.x + 34, p.y + p.h - 24, p.w - 68, 20, t('Inte nu'), close, { color: 'cream', font: 'med' });
      msgLine(c, p.x, y + h + 4, p.w);
    },

    // samlingarna: herbariet, diplomen och märkpinnarna
    album(c) {
      dim(c);
      const w = PW(), h = Math.min(ui.H - ui.safeT - ui.safeB - 26, 286), [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Samlingar'), close, 'panel_paper');
      const names = [t('Herbarium'), t('Diplom'), t('Pinnar')], bw = Math.floor((p.w - 4) / 3);
      names.forEach((nm, i) => button(c, p.x + i * (bw + 2), p.y, bw, 20, fit(nm, bw - 6, 'small'), () => { tab = i; }, { color: tab === i ? 'yellow' : 'cream', font: 'small', sound: 'page' }));
      const y1 = p.y + 26, hh = p.y + p.h - y1;
      if (tab === 0) {
        const cw = Math.floor(p.w / 3), ch = Math.min(62, Math.floor((hh - 22) / 3));
        KINDS.forEach((k, i) => {
          const bx = p.x + (i % 3) * cw + ((cw - 30) >> 1), by = y1 + ((i / 3) | 0) * ch, has = herbHas(k);
          draw(c, has ? 'herb_card' : 'herb_card_empty', bx, by) || (c.fillStyle = has ? C.cream : C.cream2, c.fillRect(bx, by, 30, 38));
          if (has) draw(c, 'icon_' + KIND_ID[k], bx + 7, by + 5);
          text(c, fit(t(RULES[k].name), cw - 2, 'small'), bx + 15, by + 40, { font: 'small', align: 'center', color: C.ink });
          text(c, Math.min(herbCount(k), HERB_NEED[k]) + '/' + HERB_NEED[k], bx + 15, by + 48, { font: 'small', align: 'center', color: has ? C.green3 : C.grey });
          ui.hit(bx - 6, by, 42, ch - 4, () => say(has ? t('{0}: kortet är ditt.', t(RULES[k].name)) : t('{0}: plantera {1} till i lösta rabatter.', t(RULES[k].name), HERB_NEED[k] - herbCount(k))), { sound: 'click' });
        });
        para(c, msg && time - msg.t < 4 ? msg.s : t('Fem kort ger bambupinnen. Alla nio ger guldpinnen och 10 tips.'), p.x, y1 + 3 * ch + 2, p.w, { font: 'small', align: 'center', color: msg && time - msg.t < 4 ? C.terra2 : C.green3, lh: 8 });
      } else if (tab === 1) {
        const rh = 30, gc = gcState().available, lh = hh - (gc ? 26 : 0) - 12;
        text(c, t('{0} av {1} diplom', dipCount(), DIPLOM.length), p.x + p.w / 2, y1, { font: 'small', align: 'center', color: C.green3 });
        const sc = ui.scroll('diplom', p.x, y1 + 10, p.w, lh, DIPLOM.length * rh);
        ui.clip(c, p.x, y1 + 10, p.w, lh);
        DIPLOM.forEach((d, i) => {
          const yy = y1 + 10 + i * rh - Math.round(sc.y);
          if (yy < y1 - rh || yy > y1 + 10 + lh) return;
          const has = dipHas(d.id);
          icon(c, 'medal', p.x + 2, yy + 6);
          if (!has) { c.fillStyle = 'rgba(244,241,222,0.65)'; c.fillRect(p.x + 2, yy + 6, 16, 16); }
          text(c, fit(t(d.name), p.w - 52), p.x + 22, yy + 5, { color: has ? C.ink : C.grey });
          text(c, fit(t(d.desc), p.w - 52, 'small'), p.x + 22, yy + 17, { font: 'small', color: C.green3 });
          if (has) icon(c, 'check', p.x + p.w - 18, yy + 6); else text(c, Math.floor(dipProgress(d) * 100) + '%', p.x + p.w - 3, yy + 11, { font: 'small', align: 'right', color: C.grey });
          c.fillStyle = C.cream2; c.fillRect(p.x + 2, yy + rh - 1, p.w - 4, 1);
        });
        ui.unclip(c);
        if (gc) button(c, p.x + 20, p.y + p.h - 22, p.w - 40, 20, t('Topplistor'), () => { if (gcReady()) gcShow(); else say(t('Logga in i Game Center i telefonens inställningar.')); }, { color: 'blue', icon: 'gc', font: 'med' });
        msgLine(c, p.x, y + h + 4, p.w);
      } else {
        const rh = Math.min(38, Math.floor(hh / PINS.length));
        PINS.forEach((pn, i) => {
          const yy = y1 + i * rh, has = hasPin(pn.id), sel = (save.pin || 'x') === pn.id;
          draw(c, 'soil_sun_a', p.x + 2, yy + 2) || (c.fillStyle = '#d9b48a', c.fillRect(p.x + 2, yy + 2, 24, 24));
          draw(c, 'mark_' + pn.id, p.x + 2, yy + 2);
          text(c, fit(t(pn.name), p.w - 94), p.x + 32, yy + (has ? 10 : 5), { color: C.ink });
          if (has) button(c, p.x + p.w - 58, yy + 4, 56, 20, sel ? t('Vald') : t('Välj'), () => setPin(pn.id), { color: sel ? 'yellow' : 'green', font: 'med' });
          else {
            const kanKopa = pn.shop && productLive(pn.shop) && (pn.shop !== 'start' || offerOn());
            para(c, t(pn.how), p.x + 32, yy + 16, p.w - (kanKopa ? 94 : 56), { font: 'small', color: C.green3, lh: 8 });
            if (kanKopa) button(c, p.x + p.w - 58, yy + 4, 56, 20, t('Butik'), () => M.show('shop', pn.shop), { color: 'cream', font: 'med' }); else icon(c, 'lock', p.x + p.w - 22, yy + 5);
          }
          c.fillStyle = C.cream2; c.fillRect(p.x + 2, yy + rh - 2, p.w - 4, 1);
        });
      }
    },

    // händelsen: dagens uppdrag och gåvan
    event(c) {
      dim(c);
      const w = PW(), h = 196, [x, y] = center(w, h), p = panel(c, x, y, w, h, t(EV_NAME), close, 'panel_paper');
      const pr = evProgress(), left = evDaysLeft();
      icon(c, 'event', p.x + 2, p.y);
      text(c, left <= 1 ? t('Sista dagen!') : t('{0} dagar kvar', left), p.x + 22, p.y + 5, { color: C.ink });
      para(c, t('Ett uppdrag om dagen. Klara det och hämta en gåva av fru Fernsby.'), p.x, p.y + 22, p.w, { font: 'small', color: C.green3, lh: 8 });
      nine(c, 'panel_paper', p.x, p.y + 44, p.w, 50, (cc, X, Y, W2, H2) => { cc.fillStyle = C.cream2; cc.fillRect(X, Y, W2, H2); });
      text(c, t('Dagens uppdrag'), p.x + 8, p.y + 50, { font: 'small', color: C.green3 });
      text(c, fit(t(pr.m.s, pr.m.n), p.w - 16), p.x + 8, p.y + 60, { color: C.ink });
      bar(c, p.x + 8, p.y + 76, p.w - 50, pr.have / pr.m.n);
      text(c, pr.have + '/' + pr.m.n, p.x + p.w - 8, p.y + 77, { font: 'small', align: 'right', color: C.ink });
      const by = p.y + 100;
      if (pr.got) text(c, t('Hämtad! Nytt uppdrag i morgon.'), p.x + p.w / 2, by + 8, { align: 'center', color: C.green3 });
      else button(c, p.x + 14, by, p.w - 28, 26, t('Hämta gåvan'), () => {
        const r = evClaim(); if (!r) return;
        play('gift'); say(t('{0} tips', r.tips) + ' · ' + t('+{0} till växthuset', r.grow));
        if (r.steg) M.reward({ icon: 'event', title: t('{0} gåvor hämtade!', r.n), text: t('Du får {0} extra tips.', r.steg.tips) });
        G.st8Once?.('handelse_gava');
      }, { icon: 'gift', disabled: !pr.done, onDisabled: () => say(t('Klara dagens uppdrag först.')) });
      const nx = EV_STEG.find((s0) => s0.n > pr.n);
      text(c, t('Hämtade gåvor: {0}', pr.n) + (nx ? ' · ' + t('Vid {0}: {1} extra tips', nx.n, nx.tips) : ''), p.x + p.w / 2, by + 34, { font: 'small', align: 'center', color: C.grey });
      msgLine(c, p.x, by + 46, p.w);
    },

    lang(c) {
      dim(c);
      const w = 170, rh = 24, vis = Math.min(LANGS.length, Math.floor((ui.H - ui.safeT - ui.safeB - 70) / rh)), h = 36 + vis * rh, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Språk'), () => M.show('settings'));
      const sc = ui.scroll('lang', p.x, p.y, p.w, vis * rh, LANGS.length * rh);
      ui.clip(c, p.x, p.y, p.w, vis * rh);
      LANGS.forEach(([id, nm], i) => {
        const yy = p.y + i * rh - Math.round(sc.y);
        if (yy < p.y - rh || yy > p.y + vis * rh) return;
        button(c, p.x + 4, yy + 1, p.w - 8, 20, nm, () => { if (id !== LANG) setLang(id); else M.show('settings'); }, { color: id === LANG ? 'yellow' : 'cream', font: 'med' });
      });
      ui.unclip(c);
    },

    gift(c) {
      dim(c);
      const w = PW(), h = 222, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Dagens gåva'), close, 'panel_paper');
      const ready = giftReady(), n = ready ? streakNow() : gv.streak;
      // sviten
      icon(c, 'streak', p.x + 2, p.y);
      text(c, n === 1 ? t('1 dag i rad') : t('{0} dagar i rad', n), p.x + 21, p.y + 1 - (gava && time - gava.t < 0.5 ? Math.round(Math.sin((time - gava.t) / 0.5 * Math.PI) * 3) : 0), { color: C.ink });
      const fz = freezes();
      for (let i = 0; i < fz; i++) icon(c, 'snow', p.x + p.w - 17 - i * 15, p.y - 2);
      const nm = nextMilestone(n);
      text(c, nm ? t('Dag {0}: {1}', nm.n, nm.rare ? t('en sällsynt kruka') : t('{0} tips', nm.tips)) : t('Du har alla svitens krukor!'), p.x + 21, p.y + 11, { font: 'small', color: C.green3 });
      // sju kort
      const cw = 30, gap = Math.floor((p.w - 4 * cw) / 3), ix = gv.ix % 7;
      CARDS.forEach((cd, i) => {
        const row = i < 4 ? 0 : 1, col = i < 4 ? i : i - 4, bx = p.x + (row ? Math.round((p.w - 3 * cw - 2 * gap) / 2) : 0) + col * (cw + gap), by = p.y + 26 + row * 46;
        const taken = ready ? i < ix : i < ix || (ix === 0 && !ready), today = ready && i === ix;
        const lift = today ? Math.round(Math.sin(time * 4) * 1.5) : 0;
        const ge = gava && gava.i === i ? time - gava.t : 9;
        if (ge < 0.3) {   // kortet vänds: först framsidan, sedan den tagna sidan
          const k = ge / 0.3, sxk = Math.abs(Math.cos(k * Math.PI));
          c.save(); c.translate(bx + cw / 2, 0); c.scale(Math.max(0.08, sxk), 1);
          draw(c, k < 0.5 ? 'card_today' : 'card_taken', -cw / 2, by - Math.round(Math.sin(k * Math.PI) * 4)) || (c.fillStyle = C.sun, c.fillRect(-cw / 2, by, cw, 40));
          c.restore(); return;
        }
        draw(c, taken ? 'card_taken' : today ? 'card_today' : cd.big ? 'card_big' : 'card', bx, by + lift) || (c.fillStyle = taken ? C.cream2 : today ? C.sun : C.cream, c.fillRect(bx, by, cw, 40));
        if (!taken) {
          const ic = cd.mystery ? 'gift' : cd.tips && cd.grow ? 'trophy' : cd.tips ? 'drop' : 'star';
          icon(c, ic, bx + 7, by + 8 + lift);
          text(c, cd.mystery ? '?' : cd.tips ? '+' + cd.tips : '+' + cd.grow, bx + 15, by + 27 + lift, { align: 'center', font: 'small', color: C.ink });
        }
        text(c, String(i + 1), bx + 3, by + 3 + lift, { font: 'small', color: taken ? C.grey : C.green3 });
      });
      // belöningen hoppar ut ur kortet med glitter
      if (gava && time - gava.t > 0.15 && time - gava.t < 1.5) {
        const e = time - gava.t - 0.15, row = gava.i < 4 ? 0 : 1, col = gava.i < 4 ? gava.i : gava.i - 4, gx = p.x + (row ? Math.round((p.w - 3 * cw - 2 * gap) / 2) : 0) + col * (cw + gap) + cw / 2, gy = p.y + 26 + row * 46 + 10 - Math.round(Math.min(1, e / 0.3) ** 0.5 * 12) + (e < 0.3 ? 0 : Math.round(Math.sin((e - 0.3) * 6) * 1.5));
        c.globalAlpha = e > 1.1 ? Math.max(0, 1 - (e - 1.1) / 0.25) : 1;
        for (let k2 = 0; k2 < 4; k2++) { const a = k2 * 1.57 + time * 2; draw(c, 'sparkle', gx + Math.cos(a) * 15 - 4, gy + Math.sin(a) * 11 - 2, Math.floor(time * 8 + k2)); }
        icon(c, gava.ic, gx - 8, gy - 8);
        if (gava.txt) text(c, gava.txt, gx, gy + 10, { align: 'center', color: C.ink, outline: C.paper });
        c.globalAlpha = 1;
      }
      const by = p.y + 26 + 92 + 6;
      if (ready) button(c, p.x + 14, by, p.w - 28, 26, t('Ta emot'), () => {
        const i0 = gv.ix % 7, cd0 = CARDS[i0];
        const r = claim(); if (!r) return;
        gava = { i: i0, t: time, ic: r.tips && r.grow ? 'trophy' : r.tips ? 'drop' : r.grow ? 'star' : 'gift', txt: r.tips ? '+' + r.tips : r.grow ? '+' + r.grow : '' };
        play('gift');
        const bits = [];
        if (r.tips) bits.push(t('{0} tips', r.tips)); if (r.grow) bits.push(t('+{0} till växthuset', r.grow));
        say(bits.join(' · ') || t('En sällsynt kruka!'));
        if (r.usedFreeze) M.reward({ icon: 'snow', title: t('Frysskyddet räddade sviten'), text: t('Du missade en dag, men sviten på {0} dagar är kvar.', r.streak) });
        if (r.milestone) M.reward({ icon: 'streak', title: t('{0} dagar i rad!', r.streak), text: r.milestone.rare ? t('Fru Fernsby ger dig en sällsynt kruka till växthuset.') : t('Du får {0} extra tips.', r.milestone.tips) });
        for (const k of [r.rare, r.rare2]) if (k) M.reward({ sprite: 'rare_' + k, title: t('En sällsynt kruka!'), text: t('Den står på hyllan i orangeriet.') });
        G.diplomKoll?.();
        G.st8Once?.('gava_tagen');
      }, { icon: 'gift' });
      else text(c, t('Kom tillbaka i morgon för nästa kort!'), p.x + p.w / 2, by + 8, { align: 'center', color: C.green3 });
      msgLine(c, p.x, by + 30, p.w);
    },

    settings(c) {
      dim(c);
      const rows = [
        [t('Musik'), !isMusicOff(), () => setMusicOff(!isMusicOff()), 'music'],
        [t('Miljöljud'), !isAmbOff(), () => setAmbOff(!isAmbOff()), 'sun'],
        [t('Ljud'), !isMuted(), () => setMuted(!isMuted()), 'sound'],
        ...(notisAvailable() ? [[t('Notiser'), notisOn(), () => setNotis(!notisOn()), 'bell']] : []),
        [t('Märk färdiga rader'), save.autoPinne, () => { save.autoPinne = !save.autoPinne; persist(); }, 'marker'],
      ];
      // knapparna under reglagen; listan rullar när den inte får plats (iPad)
      const knappar = [
        [(LANGS.find((l) => l[0] === LANG) || LANGS[0])[1], () => M.show('lang'), { icon: 'globe' }],
        [t('Visa guiden igen'), () => { save.tut = {}; persist(); M.hide(); G.goto('play', { room: 'orangery', index: 0 }); }, { icon: 'book' }],
        ...(gcState().available ? [['Game Center', () => { if (gcReady()) gcShow(); else say(t('Logga in i Game Center i telefonens inställningar.')); }, { icon: 'gc' }]] : []),
        [t('Fler spel från 8bitcat'), () => M.show('more'), { icon: 'more' }],
        [t('Betygsätt spelet'), () => openUrl(`https://apps.apple.com/app/id${APP_STORE_ID}?action=write-review`), { icon: 'heart' }],
        [t('Återställ köp'), async () => { const r = await restore(); say(r === 'web' ? t('Köpen finns i iPhone-appen.') : r === 'error' ? t('Det gick inte att nå App Store.') : r > 0 ? t('Dina köp är tillbaka!') : t('Inga köp att återställa.')); if (r > 0) G.onBought(null); }, { icon: 'restore' }],
        [t('Integritet och support'), () => openUrl(WEB + 'privacy.html'), { icon: 'info' }],
        [t('Börja om från början'), () => M.show('confirm'), { icon: 'trowel' }],
      ];
      const total = rows.length * 24 + knappar.length * 24 + 12, listH = Math.min(total, ui.H - ui.safeT - ui.safeB - 68);
      const w = PW(), h = 44 + listH, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Inställningar'), close);
      const sc = ui.scroll('settings', p.x, p.y + 2, p.w, listH, total);
      ui.clip(c, p.x - 2, p.y + 2, p.w + 4, listH);
      let yy = p.y + 2 - Math.round(sc.y);
      for (const [label, on, f, ic] of rows) {
        icon(c, ic, p.x + 2, yy + 2);
        text(c, label, p.x + 22, yy + 7, { color: C.ink });
        button(c, p.x + p.w - 44, yy, 44, 20, on ? t('På') : t('Av'), f, { color: on ? 'green' : 'cream', font: 'med' });
        yy += 24;
      }
      for (const [label, f, o] of knappar) { button(c, p.x + 4, yy, p.w - 8, 20, label, f, { color: 'cream', font: 'med', ...o }); yy += 24; }
      text(c, 'v' + VERSION, p.x + p.w / 2, yy, { font: 'small', align: 'center', color: C.grey });
      ui.unclip(c);
      msgLine(c, p.x, y + h + 4, p.w);   // svaret på «Återställ köp»
    },

    confirm(c) {
      dim(c);
      const w = 170, h = 110, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Börja om?'), close);
      para(c, t('Alla stjärnor och hela växthuset försvinner. Köp och sviten finns kvar.'), p.x, p.y + 2, p.w, { align: 'center', color: C.ink });
      button(c, p.x, p.y + p.h - 24, (p.w - 4) >> 1, 22, t('Nej'), close, {});
      button(c, p.x + ((p.w + 4) >> 1), p.y + p.h - 24, (p.w - 4) >> 1, 22, t('Börja om'), () => { resetSave(); M.hide(); G.goto('start'); }, { color: 'terra' });
    },

    more(c) {
      dim(c);
      const list = G.moreList;
      const w = PW(), rowH = 28, vis = Math.min(list.length, Math.floor((ui.H - ui.safeT - ui.safeB - 70) / rowH)), h = 36 + vis * rowH, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Fler spel'), close);
      const sc = ui.scroll('more', p.x, p.y, p.w, vis * rowH, list.length * rowH);
      ui.clip(c, p.x, p.y, p.w, vis * rowH);
      list.forEach((m, i) => {
        const yy = p.y + i * rowH - Math.round(sc.y);
        if (yy < p.y - rowH || yy > p.y + vis * rowH) return;
        const im = G.moreIcons[m.id];
        if (im) c.drawImage(im, p.x + 2, yy + 2, 24, 24); else { c.fillStyle = C.cream2; c.fillRect(p.x + 2, yy + 2, 24, 24); }
        text(c, fit(String(m.namn || ''), p.w - 52), p.x + 31, yy + 10, { color: C.ink });
        icon(c, 'arrow_r', p.x + p.w - 18, yy + 6);
        c.fillStyle = C.cream2; c.fillRect(p.x + 30, yy + rowH - 1, p.w - 32, 1);
        ui.hit(p.x, yy, p.w, rowH, () => { G.st8Once?.('flerspel_tryck'); openUrl(m.url); });
      });
      ui.unclip(c);
    },

    friends(c) {
      dim(c);
      const w = PW(), h = Math.min(ui.H - ui.safeT - ui.safeB - 30, 300), [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Vänner'), close);
      if (fr.adding) return DRAW.friendCode(c, p);
      // jag
      nine(c, 'panel_dark', p.x, p.y, p.w, 30, (cc, X, Y, W2, H2) => { cc.fillStyle = C.ink; cc.fillRect(X, Y, W2, H2); });
      text(c, V.namn ? nameText(V.namn) : t('Du'), p.x + 6, p.y + 6, { color: C.cream });
      text(c, V.kod ? t('Din vänkod: {0}', V.kod) : t('Ingen kontakt med servern'), p.x + 6, p.y + 18, { font: 'small', color: C.leaf });
      const done = dailyDone();
      if (done) text(c, fmtTime(done.t), p.x + p.w - 6, p.y + 11, { align: 'right', color: C.sun2 });
      // listan
      const top = p.y + 36, lh = 22, listH = p.h - 36 - 54;
      const list = V.lista || [];
      if (!list.length) para(c, fr.loading ? t('Hämtar …') : t('Lägg till en vän med hens vänkod, så ser ni varandras tid på dagens rabatt.'), p.x + 4, top + 8, p.w - 8, { align: 'center', color: C.green3 });
      const sc = ui.scroll('friends', p.x, top, p.w, listH, list.length * lh);
      ui.clip(c, p.x, top, p.w, listH);
      list.forEach((f, i) => {
        const yy = top + i * lh - Math.round(sc.y);
        c.fillStyle = f.inne ? C.green2 : C.sand; c.fillRect(p.x + 2, yy + 7, 5, 5);
        text(c, fit(nameText(f.namn), p.w - 70), p.x + 11, yy + 3, { color: C.ink });
        text(c, f.svit > 1 ? t('{0} dagar i rad', f.svit) : f.kod, p.x + 11, yy + 13, { font: 'small', color: C.grey });
        if (f.dagens) { text(c, fmtTime(f.dagens.t), p.x + p.w - 20, yy + 4, { align: 'right', color: C.ink }); for (let k = 0; k < f.dagens.s; k++) draw(c, 's_star', p.x + p.w - 50 + k * 10, yy + 12); }
        else text(c, '–', p.x + p.w - 22, yy + 6, { align: 'right', color: C.grey });
        ui.hit(p.x + p.w - 24, yy - 2, 28, lh + 4, async () => { if (armed !== f.kod) { armed = f.kod; say(t('Tryck en gång till för att ta bort vännen.')); return; } armed = null; await removeFriend(f.kod); refreshFriends(); }, { sound: 'dig' });
        icon(c, 'cross', p.x + p.w - 13, yy + 6) ;
        c.fillStyle = C.cream2; c.fillRect(p.x + 2, yy + lh - 1, p.w - 4, 1);
      });
      ui.unclip(c);
      const by = p.y + p.h - 50;
      button(c, p.x, by, (p.w - 4) >> 1, 22, t('Lägg till'), () => { fr.adding = true; fr.code = ''; msg = null; }, { icon: 'plus', font: 'med' });
      button(c, p.x + ((p.w + 4) >> 1), by, (p.w - 4) >> 1, 22, t('Bjud in'), () => G.shareInvite(), { color: 'blue', icon: 'share', font: 'med', disabled: !V.kod });
      msgLine(c, p.x, by + 27, p.w);
      if (fr.err && !msg) text(c, t('Ingen kontakt med servern just nu.'), p.x + p.w / 2, by + 30, { font: 'small', align: 'center', color: C.grey });
    },
    // eget litet tangentbord för vänkoden (inga systemrutor)
    friendCode(c, p) {
      text(c, t('Skriv din väns kod'), p.x + p.w / 2, p.y + 2, { align: 'center', color: C.ink });
      const bw = 20;
      for (let i = 0; i < 6; i++) { const bx = Math.round(p.x + p.w / 2 - 3 * (bw + 2) + i * (bw + 2)); nine(c, 'panel_dark', bx, p.y + 16, bw, 24, (cc, X, Y, W2, H2) => { cc.fillStyle = C.ink; cc.fillRect(X, Y, W2, H2); }); if (fr.code[i]) text(c, fr.code[i], bx + bw / 2, p.y + 22, { font: 'big', align: 'center', color: C.sun2 }); }
      const keys = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789', cols = 7, kw = Math.floor(p.w / cols), ky = p.y + 46;   // sju i bredd: tangenterna blir 44 punkter
      [...keys].forEach((k, i) => { const kx = p.x + Math.round((p.w - cols * kw) / 2) + (i % cols) * kw, yy = ky + ((i / cols) | 0) * 24; button(c, kx, yy, kw - 1, 22, k, () => { if (fr.code.length < 6) fr.code += k; }, { color: 'cream', font: 'med' }); });
      const by = ky + 5 * 24 + 4;
      button(c, p.x, by, 44, 22, '', () => { fr.code = fr.code.slice(0, -1); }, { color: 'cream', icon: 'arrow_l' });
      button(c, p.x + 48, by, p.w - 96, 22, t('Lägg till'), async () => {
        if (busy) return; busy = true; const r = await addFriend(fr.code); busy = false;
        if (r.ok) { play('gift'); fr.adding = false; say(t('{0} är nu din vän!', nameText(r.van.namn))); refreshFriends(); }
        else say(r.fel === 'okand_kod' ? t('Den koden finns inte.') : r.fel === 'egen_kod' ? t('Det där är din egen kod.') : r.fel === 'for_manga' ? t('Vänlistan är full.') : t('Ingen kontakt med servern just nu.'));
      }, { disabled: fr.code.length !== 6, font: 'med' });
      button(c, p.x + p.w - 44, by, 44, 22, '', () => { fr.adding = false; }, { color: 'terra', icon: 'close' });
      msgLine(c, p.x, by + 28, p.w);
    },

    notis(c) {
      dim(c);
      const w = PW(), s = t('Ska jag säga till när dagens rabatt är sådd? Högst en påminnelse om dagen.'), h = 74 + paraH(s, w - 70), [x, y] = center(w, h);
      nine(c, 'bubble', x, y, w, h); ui.block(x, y, w, h);
      draw(c, 'fernsby_face_happy', x + 6, y + 8);
      para(c, s, x + 52, y + 10, w - 62, { color: C.ink });
      button(c, x + 8, y + h - 30, (w - 22) >> 1, 22, t('Inte nu'), () => { declineAsk(); M.hide(); }, { color: 'cream', font: 'med' });
      button(c, x + 14 + ((w - 22) >> 1), y + h - 30, (w - 22) >> 1, 22, t('Ja tack'), () => { M.hide(); askOnce(); }, { icon: 'bell', font: 'med' });
    },

    nohints(c) {
      dim(c);
      const w = 176, offer = save.wins >= 5 && productLive('can'), h = offer ? 124 : 96, [x, y] = center(w, h), p = panel(c, x, y, w, h, t('Tipsen är slut'), close);
      icon(c, 'drop', p.x + p.w / 2 - 8, p.y);
      const ms = hintWait();
      para(c, t('Ett nytt tips om {0}. Du får högst {1} gratis åt gången.', fmtTime(Math.ceil(ms / 1000)), HINT_MAX), p.x, p.y + 20, p.w, { align: 'center', color: C.ink });
      if (offer) button(c, p.x + 6, p.y + p.h - 50, p.w - 12, 22, t('Vattenkanna: 15 tips'), () => M.show('shop', 'can'), { color: 'yellow', icon: 'can', font: 'med' });
      button(c, p.x + 30, p.y + p.h - 24, p.w - 60, 22, t('Okej'), close, { font: 'med' });
    },

    reward(c) {
      dim(c);
      const r = arg, w = 176, h = 132, [x, y] = center(w, h), el = time - t0;
      const p = panel(c, x, y, w, h, null, null, 'panel_seed');
      // glitter
      for (let i = 0; i < 6; i++) { const a = i * 1.05 + time * 0.8, rr = 34 + Math.sin(time * 2 + i) * 4; draw(c, 'sparkle', x + w / 2 + Math.cos(a) * rr - 4, y + 34 + Math.sin(a) * 18 - 4, Math.floor(time * 6 + i)); }
      const bob = Math.round(Math.max(0, 1 - el * 3) * -10);
      const s = r.sprite && spr(r.sprite);
      if (s) draw(c, r.sprite, x + ((w - s.w) >> 1), y + 46 - s.h + bob, s.frames > 1 ? Math.floor(time * (s.fps || 4)) : 0);
      else icon(c, r.icon || 'gift', x + w / 2 - 8, y + 22 + bob);
      { const tf = tw(r.title, 'big') > w - 12 ? 'med' : 'big'; text(c, fit(r.title, w - 12, tf), x + w / 2, y + (tf === 'big' ? 52 : 55), { font: tf, align: 'center', color: C.ink }); }
      para(c, r.text || '', p.x, y + 70, p.w, { align: 'center', color: C.green3 });
      // «Fint!» stänger alltid. «Visa» är ett val bredvid, aldrig enda vägen ut
      if (!r.go) button(c, x + 40, y + h - 30, w - 80, 22, t('Fint!'), () => M.hide(), { font: 'med' });
      else {
        const bw = (p.w - 4) >> 1;
        button(c, p.x, y + h - 30, bw, 22, t('Fint!'), () => M.hide(), { font: 'med' });
        button(c, p.x + bw + 4, y + h - 30, bw, 22, fit(r.goLabel || t('Visa'), bw - 6), () => {
          const f = after, sc = G.scene; after = null; M.hide(); r.go();
          if (f && G.scene === sc) { if (cur) after = f; else f(); }   // en ruta öppnades: fortsätt när den stängs. Ny scen: spelaren valde själv vart
        }, { font: 'med', color: 'cream' });
      }
    },
  };
  M._ = { get arg() { return arg; }, fr };
  return M;
}
