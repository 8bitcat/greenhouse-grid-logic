# Överlämning – Plant Logic: Grid Puzzles (tidigare Greenhouse Grid Logic) (2026-12-18)

## Läget
- **App Store:** 1.1 är ute (godkänd 18 dec). **1.2 bygge 5 inskickad 18 dec 14:44**, inskick `64b75451-b11e-479c-ac9f-e39da16ba35b`, WAITING_FOR_REVIEW, AFTER_APPROVAL. Med 1.2 byts namnet till «Plant Logic: Grid Puzzles» (alla 15 språk), undertiteln på engelska till «Cozy flower garden nonogram», och butiksbilderna (en, sv) har en skylt med en rad text. Inga nya köp. Bundle-id, SKU, mappen och statistikens app-id heter fortfarande greenhouse.
- **Vinterfesten** (händelse 6847695320) är inskickad för sig, inskick `47c57aa0`, start 21 dec 09:00, djuplänk greenhouse://vinterfesten (öppnar bara appen).
- **Spelet:** 1.2.5 «Plant Logic» ute som självuppdatering 18 dec (tag v1.2.5), samma version som ligger i bygge 5. 1.2.4 samma dag hade rapportens 30 övriga förslag: Veckans trädgård (js/vecka.js), 120 mästarrabatter (js/mastare.js, görs med tools/mastare.mjs), Snabbrabatten, «Flytta saker», provbana i låsta rum, butiksrader med siffror, startpaketet på vinstrutan, mätpunkter. Rapporten: https://kingensdator.taildec823.ts.net/rapport/greenhouse-grid-logic/ (31 av 31 klara).
- **Sonniss-slingorna** (sjo_klucks, djungel_morgon) ligger från bygge 5 i appens egna filer (miljo/, ios-linux/forbered.sh) och hämtas via GameCenter.miljo() (js/sound.js). De finns kvar efter en självuppdatering. **Inte hört på telefon än:** lyssna i Dammrummet och Orkidéloftet i TestFlight (bygge 5).
- **Servern** (greenhouse.8bitcat.io): pushtexter på 15 språk, driftsatt 15 dec. Notisernas rubrik i appen är nu «Plant Logic»; serverns pushrubrik är inte kollad.

## Kvar att göra
1. **När 1.2 är godkänd:** kolla att namnet syns i App Store. Vid avslag: läs Apples text, rätta, nytt bygge via byggkön.
2. **Skärmbildsprovet «Nytt först (1.1)»** (asc-ppo.mjs): en ny version avbryter provet, så vänta tills 1.2 är ute. Gör då nya b-bilder med skyltar (`node tools/shot.mjs --lang en --butik b`) och låt provet gå minst 14 dagar.
3. **Prestationen `greenhouse.maze_done`:** bilden på norska saknas på den godkända versionen. Den stoppar inget. Rättas nästa gång Game Center ändras (`asc-gamecenter.mjs allt`, cirka 300 anrop).
4. **Inte byggt:** topplista i Game Center för Snabbrabatten, och att greenhouse://vinterfesten öppnar händelsens ruta direkt.
5. **Idéer som inte byggdes** (Carl skrev ingen kommentar): «Regnskur på glastaket» och «Humlebesök».
6. Serverns pushrubrik: kolla att den inte säger «Greenhouse Grid Logic» (servern ligger i stats-/greenhouse-servern, inte i det här repot).

## Bra att veta
- ASC-nyckeln delas av alla sessioner (3 600 anrop/h). Verktygen här väntar vid 429 och följer `D:/GamesProjects/_lock/asc-paus.json`. Byggköns stoppvakt (10 min) tar en tyst väntan på pausen för ett hängt jobb: ange `--bygge <nr>` och ladda upp det signerade paketet (`~/xt/ut-Greenhouse/Greenhouse.ipa`) för hand med `ios-linux/asc-xtool.mjs ladda-upp` om det händer.
- Push till GitHub kräver 8bitcat-kontots token per kommando (byt inte aktivt gh-konto).
- Prov: `node tools/prov-ljud.mjs` (ljudfilerna med status 0 som på iPhone, 27 av 27 ska avkodas, rätt slinga i varje rum; `--utan` provar som på webben utan Sonniss-filerna), `node tools/prov-mix.mjs [--slinga sjo|djungel|hus]` (mixen, effekterna 8–16 dB över slingan), `node tools/prov.mjs` (hela, cirka 30 min), `node tools/prov-12.mjs [--lang de]` (det nya), `node tools/i18n-sprak.mjs`.
- Butiksbilder: `node tools/shot.mjs --lang en --butik a|b`. Beslut står i BESLUT.md.

## Avslut 18 dec 14:55 – fönstret kan stängas
- **Inget pågår.** Inga bakgrundsskal, inga köjobb (byggkön: raden bygg:181 är klar och borttagen), ingen vakt.
- **Väntar på:** Apples granskning av 1.2 bygge 5 (inskick `64b75451-b11e-479c-ac9f-e39da16ba35b`) och av Vinterfestens händelse (`47c57aa0`).
- **När sessionen väcks:**
  - 1.2 godkänd: kolla att namnet «Plant Logic: Grid Puzzles» syns i App Store. Gör sedan nya b-bilder (`node tools/shot.mjs --lang en --butik b`) och starta skärmbildsprovet (`node app/tools/asc-ppo.mjs inskick`).
  - 1.2 avslagen: läs Apples text, rätta, nytt bygge via byggkön (`ios-linux/bygg.sh greenhouse 1.2`), skicka in igen med `node app/tools/asc-app.mjs skicka`.
- **Öppna frågor till Carl:** inga. Att lyssna på de två slingorna i TestFlight (Dammrummet, Orkidéloftet) är en kontroll, inget beslut.
- **Bevis:** BESLUT.md (18 dec), bygg-12.log (bygge 5 VALID), taggarna v1.2.4 och v1.2.5, version.json på webben (1.2.5), `node app/tools/asc-app.mjs inskick`.
