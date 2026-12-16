# Överlämning – Greenhouse Grid Logic (2026-12-16 natt)

## Läget
- **App Store:** 1.0 ute. **1.1 bygge 4 inskickad 15 dec 20:05**, inskick `9acb86c0-0c7b-4833-a96b-bb68a97e4547`, WAITING_FOR_REVIEW, AFTER_APPROVAL. Med i inskicket: köpen `garden` ($2.99) och `start` ($0.99), 3 topplistor, 14 prestationer.
- **Spelet:** 1.2.2 «Nya ljud» ute som självuppdatering 16 dec (tag v1.2.2): pusselmusiken är utbytt mot två inspelade ängsslingor med humlor (audio/miljo/, Carls val på ljudsidan, båda godkända), eget reglage «Miljöljud», nivå 0,3 mätt med `node tools/prov-mix.mjs --slinga ang1|ang2`. **Carl har inte lyssnat på telefonen än** (slingan hörs i en bana efter två starter). Före det: 1.2.1 16 dec 02:55 (tag v1.2.1): ljudet på iPhone rättat (status 0 från Capacitors filserver, 8fb31f7). Bygge 4 i granskning har 1.2.0 inbyggd och får 1.2.1 via självuppdateringen; nästa bygge får rättningen inbyggd. **Carl har inte lyssnat än** (musik + effekter efter två starter). 876 banor i 12 rum, 9 växter, herbarium, diplom, pinnar, Vinterfesten (19 dec–12 jan, datum i `handelse.json`), 15 språk.
- **Servern** (greenhouse.8bitcat.io): pushtexter på 15 språk, driftsatt 15 dec.

## Kvar att göra
1. **När 1.1 är godkänd:** `node app/tools/asc-event.mjs skicka vinter` (händelsen 6847695320, utkast, start 22 dec – flytta fram med `skapa vinter --start <tid>` om godkännandet dröjer).
2. **Skärmbildsprovet «Nytt först (1.1)»:** får inte ligga i samma inskick som en appversion. Efter godkännandet: `node app/tools/asc-ppo.mjs inskick`, skicka inskicket, och `starta` när provet är godkänt. Låt det gå minst 14 dagar.
3. **Prestationen `greenhouse.maze_done`:** bilden på norska saknas. `node app/tools/asc-gamecenter.mjs allt` (cirka 300 anrop, kör inte samtidigt som andra sessioners Game Center-uppladdningar), sedan `koll`. Går med nästa version.
4. Vid avslag: läs Apples text, rätta, nytt bygge via byggkön.

## Bra att veta
- ASC-nyckeln delas av alla sessioner (3 600 anrop/h). Verktygen här väntar vid 429 och följer `D:/GamesProjects/_lock/asc-paus.json`. Byggköns stoppvakt (10 min) tar en tyst väntan på pausen för ett hängt jobb: ange `--bygge <nr>` och ladda upp det signerade paketet (`~/xt/ut-Greenhouse/Greenhouse.ipa`) för hand med `ios-linux/asc-xtool.mjs ladda-upp` om det händer.
- Push till GitHub kräver 8bitcat-kontots token per kommando (byt inte aktivt gh-konto).
- Prov: `node tools/prov-ljud.mjs` (ljudfilerna med status 0 som på iPhone, 24 av 24 ska avkodas och ängsslingan ska spelas i en bana), `node tools/prov-mix.mjs` (mixen, effekterna 8–16 dB över slingan), `node tools/prov.mjs` (hela, cirka 30 min), `node tools/prov-12.mjs [--lang de]` (det nya), `node tools/i18n-sprak.mjs`.
- Butiksbilder: `node tools/shot.mjs --lang en --butik a|b`. Beslut står i BESLUT.md.
