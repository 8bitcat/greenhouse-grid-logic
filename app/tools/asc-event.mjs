try { await import('file:///C:/GamesProjects/_lock/asc-vakt.mjs'); } catch { /* gemensam spärr för Apples timkvot, se APPSTORE-AUTOMATION.md */ }
// Händelser i App Store (In-App Events) för Greenhouse Grid Logic via API (kopierad från Frostline Anglers verktyg
// 2026-12-15, bonus 11/E5 i «Bygg om Greenhouse Grid Logic»). Händelsen syns på produktsidan och i sökresultaten på 15 språk.
// Nyckeln (94H7H2CY53, App Manager) läses bara för att signera anropen – skrivs aldrig ut.
//   node app/tools/asc-event.mjs lage                             händelserna och deras läge
//   node app/tools/asc-event.mjs skapa vinter --start <ISO-tid>   skapa/uppdatera händelsen, texterna och tiderna
//                                                                 (start = när 1.1 är ute; slut = 12 jan 2027, fast)
//   node app/tools/asc-event.mjs bilder vinter app/store/event/vinter   eventkortet (kort.jpg 1920×1080) och sidan (sida.jpg 1080×1920)
//   node app/tools/asc-event.mjs skicka vinter                    skicka händelsen till App Review (efter att 1.1 är godkänd)
// Bilderna görs med tools/eventbilder.mjs (ingen text i bilden, samma på alla språk).
// I spelet pågår «Vinterfesten» 19 dec–12 jan (js/handelse.js, handelse.json), så händelsen i App Store slutar samma dag.
import fs from 'fs';
import path from 'path';
import crypto from 'crypto';

const ISS = '08e19ca3-bbeb-4a09-8096-06f1e3eb6e4b', KID = '94H7H2CY53', APP = '6846836410';
const key = fs.readFileSync('C:/Users/palss/Downloads/AuthKey_94H7H2CY53.p8', 'utf8');
const b64 = (o) => Buffer.from(JSON.stringify(o)).toString('base64url');
function jwt() {
  const n = Math.floor(Date.now() / 1000);
  const h = b64({ alg: 'ES256', kid: KID, typ: 'JWT' }), p = b64({ iss: ISS, iat: n, exp: n + 1200, aud: 'appstoreconnect-v1' });
  return `${h}.${p}.${crypto.sign('sha256', Buffer.from(`${h}.${p}`), { key, dsaEncoding: 'ieee-p1363' }).toString('base64url')}`;
}
const API = 'https://api.appstoreconnect.apple.com';
async function call(method, p, body, forsok = 0) {
  const r = await fetch(p.startsWith('http') ? p : API + p, { method, headers: { Authorization: `Bearer ${jwt()}`, 'Content-Type': 'application/json' }, body: body ? JSON.stringify(body) : undefined });
  const txt = await r.text();
  // 429 (för många anrop på den delade nyckeln): vänta 60 s och försök igen, högst tre gånger
  if (r.status === 429 && forsok < 3) { console.log('  (429 – väntar 60 s)'); await new Promise((ok) => setTimeout(ok, 60000)); return call(method, p, body, forsok + 1); }
  let j = null; try { j = JSON.parse(txt); } catch { /* tomt */ }
  if (!r.ok) { const e = new Error(`${method} ${p} → ${r.status}: ${txt.slice(0, 900)}`); e.status = r.status; throw e; }
  return j;
}
const get = (p) => call('GET', p);
async function alla(p) { const out = []; let next = p; while (next) { const j = await get(next); out.push(...(j.data || [])); next = j.links?.next || null; } return out; }
const steg = async (namn, fn) => { try { const r = await fn(); console.log(`✓ ${namn}${r ? ' – ' + r : ''}`); } catch (e) { console.log(`✗ ${namn}\n  ${e.message}`); process.exitCode = 1; } };

// appens språk i App Store Connect
const LOC = { sv: 'sv', en: 'en-US', de: 'de-DE', fr: 'fr-FR', es: 'es-ES', it: 'it', pt: 'pt-BR', nl: 'nl-NL', nb: 'no', da: 'da', fi: 'fi', pl: 'pl', tr: 'tr', id: 'id', cs: 'cs' };
const argv = process.argv.slice(2), opt = (k) => { const i = argv.indexOf('--' + k); return i >= 0 ? argv[i + 1] : null; };
const START = opt('start');
const plus = (iso, d) => new Date(new Date(iso).getTime() + d * 864e5).toISOString().replace('.000', '');
// text per språk: [namn ≤30, kort ≤50, lång ≤120] – Apple tillåter inga emojier. Namnet = spelets egen text (t('Fjorden öppnar')).
// text per språk: [namn ≤30, kort ≤50, lång ≤120] – Apple tillåter inga emojier. Namnet = spelets egen text (t('Vinterfesten')).
const SLUT = '2027-01-12T22:59:00Z';   // till och med 12 jan svensk tid, som i spelet
export const EVENTS = {
  vinter: {
    ref: 'Vinterfesten (1.1)', lank: 'greenhouse://vinterfesten', badge: 'SPECIAL_EVENT', purpose: 'APPROPRIATE_FOR_ALL_USERS', priority: 'HIGH',
    publish: START, start: START, slut: SLUT,
    text: {
      sv: ['Vinterfesten', 'Ett uppdrag om dagen och en gåva i växthuset', 'Det snöar över växthuset. Klara dagens uppdrag, hämta gåvan av fru Fernsby och få extra tips efter fem och tio gåvor.'],
      en: ['Winter Festival', 'One task a day and a gift in the greenhouse', "Snow falls over the greenhouse. Finish today's task, collect Mrs Fernsby's gift and earn extra hints after 5 and 10."],
      de: ['Winterfest', 'Eine Aufgabe pro Tag und ein Geschenk', 'Es schneit über dem Gewächshaus. Erledige die Tagesaufgabe, hol dir Frau Fernsbys Geschenk und sammle Extra-Tipps.'],
      fr: ["Fête d'hiver", 'Une mission par jour et un cadeau dans la serre', 'Il neige sur la serre. Termine la mission du jour, récupère le cadeau de Mme Fernsby et gagne des indices en plus.'],
      es: ['Fiesta de invierno', 'Una tarea al día y un regalo en el invernadero', 'Nieva sobre el invernadero. Completa la tarea de hoy, recoge el regalo de la señora Fernsby y gana pistas extra.'],
      it: ["Festa d'inverno", 'Una missione al giorno e un regalo nella serra', 'Nevica sulla serra. Completa la missione di oggi, ritira il regalo della signora Fernsby e ottieni aiuti extra.'],
      pt: ['Festa de inverno', 'Uma tarefa por dia e um presente na estufa', 'Neva sobre a estufa. Cumpra a tarefa de hoje, receba o presente da senhora Fernsby e ganhe dicas extra.'],
      nl: ['Winterfeest', 'Elke dag één opdracht en een cadeau in de kas', 'Het sneeuwt boven de kas. Voltooi de opdracht van de dag, haal het cadeau van mevrouw Fernsby op en krijg extra tips.'],
      nb: ['Vinterfesten', 'Ett oppdrag om dagen og en gave i drivhuset', 'Det snør over drivhuset. Fullfør dagens oppdrag, hent gaven fra fru Fernsby og få ekstra tips etter fem og ti gaver.'],
      da: ['Vinterfesten', 'Én opgave om dagen og en gave i drivhuset', 'Det sner over drivhuset. Klar dagens opgave, hent gaven fra fru Fernsby, og få ekstra tips efter fem og ti gaver.'],
      fi: ['Talvijuhla', 'Yksi tehtävä päivässä ja lahja kasvihuoneessa', 'Kasvihuoneen yllä sataa lunta. Suorita päivän tehtävä, hae lahja rouva Fernsbyltä ja ansaitse lisävihjeitä.'],
      pl: ['Zimowy festiwal', 'Jedno zadanie dziennie i prezent w szklarni', 'Nad szklarnią pada śnieg. Wykonaj zadanie dnia, odbierz prezent od pani Fernsby i zdobądź dodatkowe wskazówki.'],
      tr: ['Kış Şenliği', 'Serada günde bir görev ve bir hediye', "Seranın üzerine kar yağıyor. Günün görevini tamamla, Bayan Fernsby'den hediyeni al ve ekstra ipucu kazan."],
      id: ['Pesta Musim Dingin', 'Satu tugas sehari dan hadiah di rumah kaca', 'Salju turun di atas rumah kaca. Selesaikan tugas hari ini, ambil hadiah dari Bu Fernsby, dan dapatkan petunjuk tambahan.'],
      cs: ['Zimní slavnost', 'Jeden úkol denně a dárek ve skleníku', 'Nad skleníkem sněží. Splň dnešní úkol, vyzvedni si dárek od paní Fernsbyové a získej nápovědy navíc.'],
    },
  },
};
for (const [id, E] of Object.entries(EVENTS)) for (const [l, [a, b, c]] of Object.entries(E.text)) {
  if ([...a].length > 30 || [...b].length > 50 || [...c].length > 120) throw new Error(`${id} ${l}: för lång text (${[...a].length}/${[...b].length}/${[...c].length})`);
}
// inga emojier (Apple) och högst 31 dagar
for (const [id, E] of Object.entries(EVENTS)) {
  if (/\p{Extended_Pictographic}/u.test(JSON.stringify(E.text))) throw new Error(`${id}: emojier i texten`);
  if (E.start && (new Date(E.slut) - new Date(E.start)) / 864e5 > 31) throw new Error(`${id}: längre än 31 dagar`);
}
for (const [id, E] of Object.entries(EVENTS)) for (const [l, [n, k, lang]] of Object.entries(E.text)) {
  if ([...n].length > 30 || [...k].length > 50 || [...lang].length > 120) throw new Error(`${id} ${l}: ${[...n].length}/30 ${[...k].length}/50 ${[...lang].length}/120`);
}

const finns = async () => alla(`/v1/apps/${APP}/appEvents?limit=50`);
const [cmd, a1, a2] = argv;
if (cmd === 'lage') {
  for (const e of await finns()) {
    console.log(e.id, e.attributes.referenceName, e.attributes.eventState, e.attributes.badge);
    // bildernas läge per språk (COMPLETE = klar hos Apple)
    const lage = {};
    for (const l of await alla(`/v1/appEvents/${e.id}/localizations?limit=50`)) {
      for (const s of await alla(`/v1/appEventLocalizations/${l.id}/appEventScreenshots?limit=10`)) {
        const k = `${s.attributes.appEventAssetType} ${s.attributes.assetDeliveryState?.state}`;
        (lage[k] ||= []).push(l.attributes.locale);
      }
    }
    for (const [k, v] of Object.entries(lage)) console.log(`  ${k}: ${v.length} (${v.join(' ')})`);
  }
}
if (cmd === 'skapa') {
  // kontrollerna först, före första anropet
  if (a1 && !EVENTS[a1]) throw new Error(`okänd händelse: ${a1}`);
  if (!START) throw new Error('ange --start <ISO-tid>, t.ex. --start 2026-12-20T08:00:00Z (när 1.1 är ute)');
  // bara länderna där appen finns (Kina m.fl. är otillgängliga och ska inte få händelsen heller)
  const tillg = (await get(`/v1/apps/${APP}/appAvailabilityV2`)).data;
  const terr = (await alla(`/v2/appAvailabilities/${tillg.id}/territoryAvailabilities?limit=200&include=territory`))
    .filter((t) => t.attributes.available).map((t) => t.relationships?.territory?.data?.id).filter(Boolean);
  if (terr.length < 10) throw new Error(`för få länder (${terr.length}) – kolla tillgängligheten`);
  console.log(`länder: ${terr.length}${terr.includes('CHN') ? ' (MED Kina)' : ' (utan Kina)'}`);
  const har = await finns();
  for (const [id, E] of Object.entries(EVENTS).filter(([id]) => !a1 || id === a1)) {
    let ev = har.find((x) => x.attributes.referenceName === E.ref);
    const attrs = { referenceName: E.ref, deepLink: E.lank, badge: E.badge, primaryLocale: 'en-US', priority: E.priority, purpose: E.purpose, purchaseRequirement: 'NO_COST_ASSOCIATED',
      territorySchedules: [{ territories: terr, publishStart: E.publish, eventStart: E.start, eventEnd: E.slut }] };
    await steg(`händelse ${id}`, async () => {
      if (ev) { await call('PATCH', `/v1/appEvents/${ev.id}`, { data: { type: 'appEvents', id: ev.id, attributes: attrs } }); return `uppdaterad ${ev.id}`; }
      ev = (await call('POST', '/v1/appEvents', { data: { type: 'appEvents', attributes: attrs, relationships: { app: { data: { type: 'apps', id: APP } } } } })).data;
      return `skapad ${ev.id}`;
    });
    if (!ev) continue;
    const lok = await alla(`/v1/appEvents/${ev.id}/localizations?limit=50`);
    for (const [l, [name, shortDescription, longDescription]] of Object.entries(E.text)) {
      const locale = LOC[l], f = lok.find((x) => x.attributes.locale === locale);
      await steg(`  ${id} ${locale}`, async () => {
        if (f) { await call('PATCH', `/v1/appEventLocalizations/${f.id}`, { data: { type: 'appEventLocalizations', id: f.id, attributes: { name, shortDescription, longDescription } } }); return 'uppdaterad'; }
        await call('POST', '/v1/appEventLocalizations', { data: { type: 'appEventLocalizations', attributes: { locale, name, shortDescription, longDescription }, relationships: { appEvent: { data: { type: 'appEvents', id: ev.id } } } } });
        return 'ny';
      });
    }
  }
}
if (cmd === 'bilder') {
  const E = EVENTS[a1], mapp = a2;
  const ev = (await finns()).find((x) => x.attributes.referenceName === E?.ref);
  if (!ev) throw new Error('händelsen finns inte – kör skapa först');
  const lok = await alla(`/v1/appEvents/${ev.id}/localizations?limit=50`);
  for (const l of lok) {
    for (const [typ, fil] of [['EVENT_CARD', 'kort.jpg'], ['EVENT_DETAILS_PAGE', 'sida.jpg']]) {
      const loc = l.attributes.locale, egen = path.join(mapp, loc, fil), fall = path.join(mapp, fil);
      const f = fs.existsSync(egen) ? egen : fall;
      await steg(`  ${a1} ${loc} ${typ}`, async () => {
        const gamla = await alla(`/v1/appEventLocalizations/${l.id}/appEventScreenshots?limit=10`);
        for (const g of gamla.filter((x) => x.attributes.appEventAssetType === typ)) await call('DELETE', `/v1/appEventScreenshots/${g.id}`);
        const buf = fs.readFileSync(f);
        const res = (await call('POST', '/v1/appEventScreenshots', { data: { type: 'appEventScreenshots', attributes: { fileName: path.basename(f), fileSize: buf.length, appEventAssetType: typ }, relationships: { appEventLocalization: { data: { type: 'appEventLocalizations', id: l.id } } } } })).data;
        for (const op of res.attributes.uploadOperations) {
          const h = Object.fromEntries(op.requestHeaders.map((x) => [x.name, x.value]));
          const r = await fetch(op.url, { method: op.method, headers: h, body: buf.subarray(op.offset, op.offset + op.length) });
          if (!r.ok) throw new Error(`uppladdning ${r.status}`);
        }
        await call('PATCH', `/v1/appEventScreenshots/${res.id}`, { data: { type: 'appEventScreenshots', id: res.id, attributes: { uploaded: true } } });
        return path.relative(mapp, f);
      });
    }
  }
}
if (cmd === 'skicka') {
  const E = EVENTS[a1];
  const ev = (await finns()).find((x) => x.attributes.referenceName === E?.ref);
  if (!ev) throw new Error('händelsen finns inte');
  await steg(`${a1} → App Review`, async () => {
    // ett inskick som redan är öppet (ett tidigare försök som stannade) används igen, i stället för att lämna tomma inskick efter sig
    const oppna = (await get(`/v1/reviewSubmissions?filter[app]=${APP}&filter[platform]=IOS&filter[state]=READY_FOR_REVIEW&limit=5`)).data;
    const sub = oppna.length ? { data: oppna[0] } : await call('POST', '/v1/reviewSubmissions', { data: { type: 'reviewSubmissions', attributes: { platform: 'IOS' }, relationships: { app: { data: { type: 'apps', id: APP } } } } });
    await call('POST', '/v1/reviewSubmissionItems', { data: { type: 'reviewSubmissionItems', relationships: { reviewSubmission: { data: { type: 'reviewSubmissions', id: sub.data.id } }, appEvent: { data: { type: 'appEvents', id: ev.id } } } } });
    await call('PATCH', `/v1/reviewSubmissions/${sub.data.id}`, { data: { type: 'reviewSubmissions', id: sub.data.id, attributes: { submitted: true } } });
    return `inskickad (${sub.data.id})`;
  });
}
