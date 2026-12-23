# Överlämning – Plant Logic: Grid Puzzles (tidigare Greenhouse Grid Logic) (2026-12-18)

## Läget (23 dec)
- **All grafik är omritad** (Opus 5.6) och ute som självuppdatering 1.3.0 (tag v1.3.0, sha256 cc86484e…abe9e, kontrollerad på webben). Före/efter: https://kingensdator.taildec823.ts.net/rapport/greenhouse-grid-logic-omritning/
- **Appversion 1.3, bygge 6:** ny ikon, startbild, App Store-bilder, Game Center-bilder och Nyheter på 15 språk. Läget står i avsnittet «Inskick 1.3» nedan.
- **Bygga grafiken:** `python tools/pix/build.py` (allt, i rätt ordning). Bilder av 44 vyer: `node tools/omritning.mjs efter`. Butiksbilder: `bash tools/butik.sh`. Tornsidan: `python tools/tornsida.py "<status>"`.
- **Alla prov samtidigt:** `bash tools/prov-allt.sh` (del 1, 2, 4, 5 och 6 måste köras i följd). 23 dec: allt godkänt utom de kända felen (pinnlistan i del 8, butikens knappar på iPad).

## Inskick 1.3
- **1.3 (bygge 6) inskickad 23 dec 07:01**, inskick `0d4d159c`, WAITING_FOR_REVIEW, släpps automatiskt efter godkännandet. Bygget är IN_BETA_TESTING och INSTALLED hos Carl. Medan versionen granskas: inga självuppdateringar, bygg till TestFlight i stället.
- **Game Center-bilderna pausades 23 dec 06:40** (Apples timkvot, OMRITNING.md punkt 6). Tre av 15 har nya bilder på alla 15 språk i en ny version 2 som inte är inskickad: first_bloom, solved_50, solved_250. Ingen saknar bild (45 borttagna, 45 uppladdade).
- **Återstår, efter att 1.3 är godkänd:** kolla `user-hour-rem` (minst 1 500 kvar), kör sedan
  `node app/tools/asc-gamecenter.mjs allt --nya-bilder --bara solved_500,stars_300,stars_1000,perfect_100,streak_7,streak_30,orangery_done,rockery_done,patch_done,maze_done,herbarium,daily_fast`
  (cirka 900 anrop, dela gärna upp i omgångar) och skicka alla 15 i ett eget inskick. `inskick` i verktyget kräver en redigerbar appversion, så det måste anpassas eller göras med nästa version. Det rättar också maze_done på norska.

## Läget (20 dec)
- **App Store:** 1.2 är godkänd och ute (READY_FOR_SALE, sett 20 dec). Namnet är «Plant Logic: Grid Puzzles» på alla 15 språk. Inga versioner ligger hos Apple. Bundle-id, SKU, mappen och statistikens app-id heter fortfarande greenhouse.
- **Spelet:** 1.2.7 «Inga kryss i rutorna» ute som självuppdatering 20 dec (tag v1.2.7, sha256 51eb27e6…d661d, kontrollerad på webben). Standardpinnen är en trästicka och bambupinnen ett rakt bamburör. Pinnarna i påbörjade rabatter rensas en gång (save.v2kryss). Reglaget «Märk färdiga rader» är borta, och märkpinnen förklaras första gången man väljer den (guiden '*pin'). Före/efter-bilder: `shots/kryss-fore-*.png`, `shots/kryss-efter-*.png`.
- **Vinterfesten** (händelse 6847695320): inskick `47c57aa0` COMPLETE, start 21 dec 09:00, djuplänk greenhouse://vinterfesten (öppnar bara appen).
- **Sonniss-slingorna** (sjo_klucks, djungel_morgon) ligger i appens egna filer från bygge 5. **Inte hört på telefon än:** lyssna i Dammrummet och Orkidéloftet.
- **Servern** (greenhouse.8bitcat.io): pushtexter på 15 språk. Serverns pushrubrik är inte kollad.

## Kvar att göra
1. **1.2 är ute:** kolla att namnet syns i App Store-sidan.
2. **Skärmbildsprovet «Nytt först (1.1)»** (asc-ppo.mjs): 1.2 är ute, så det kan startas nu. Gör nya b-bilder med skyltar (`node tools/shot.mjs --lang en --butik b`), starta med `node app/tools/asc-ppo.mjs inskick` och låt provet gå minst 14 dagar. Butiksbilderna visar kanske gamla kryss-pinnar: kolla dem och ta om dem vid behov.
3. **Prestationen `greenhouse.maze_done`:** bilden på norska saknas på den godkända versionen. Den stoppar inget. Rättas nästa gång Game Center ändras (`asc-gamecenter.mjs allt`, cirka 300 anrop).
4. **Inte byggt:** topplista i Game Center för Snabbrabatten, och att greenhouse://vinterfesten öppnar händelsens ruta direkt.
5. **Idéer som inte byggdes** (Carl skrev ingen kommentar): «Regnskur på glastaket» och «Humlebesök».
6. Serverns pushrubrik: kolla att den inte säger «Greenhouse Grid Logic» (servern ligger i stats-/greenhouse-servern, inte i det här repot).

## Bra att veta
- ASC-nyckeln delas av alla sessioner (3 600 anrop/h). Verktygen här väntar vid 429 och följer `D:/GamesProjects/_lock/asc-paus.json`. Byggköns stoppvakt (10 min) tar en tyst väntan på pausen för ett hängt jobb: ange `--bygge <nr>` och ladda upp det signerade paketet (`~/xt/ut-Greenhouse/Greenhouse.ipa`) för hand med `ios-linux/asc-xtool.mjs ladda-upp` om det händer.
- Push till GitHub kräver 8bitcat-kontots token per kommando (byt inte aktivt gh-konto).
- Kända provfel: `node tools/prov.mjs` del 8 «pinnlistan har 0 knappar» (3 fel per storlek) fanns redan i 1.2.6. Provet filtrerar på knappbredd 56–60, men pinnlistan fungerar i spelet. Del 6 på iPad: «butiken (?testkop) har 6 knappar, väntade 7» (1 fel, inte kollat).
- Prov: `node tools/prov-kryss.mjs` (inga kryss, rensningen och märkpinnens guide, 390×844), `node tools/prov-ljud.mjs` (ljudfilerna med status 0 som på iPhone, 27 av 27 ska avkodas, rätt slinga i varje rum; `--utan` provar som på webben utan Sonniss-filerna), `node tools/prov-mix.mjs [--slinga sjo|djungel|hus]` (mixen, effekterna 8–16 dB över slingan), `node tools/prov.mjs` (hela, cirka 30 min), `node tools/prov-12.mjs [--lang de]` (det nya), `node tools/i18n-sprak.mjs`.
- Butiksbilder: `node tools/shot.mjs --lang en --butik a|b`. Beslut står i BESLUT.md.

## Avslut 20 dec – fönstret kan stängas
- **Inget pågår.** Inga bakgrundsskal, inga köjobb, ingen vakt.
- **Väntar på:** ingenting hos Apple.
- **Öppna frågor till Carl:** inga.
- **Bevis:** BESLUT.md (20 dec), commits 83a79e0, 48718e8, 667d015, 2021aa9 (tag v1.2.7), version.json på webben (1.2.7), `node tools/prov-kryss.mjs` 11/11, prov-12 godkänt, i18n-koll och i18n-sprak 0 fel.

## Avslut 20 dec (sessionen som byggde rapporten) – fönstret kan stängas
- **Inget pågår** i den här sessionen: inga bakgrundsskal, inga köjobb, ingen vakt. Jag har inte ändrat någon kod sedan 18 dec.
- **Carl 20 dec i chatten:** «kryssen ska aldrig vara med», och sedan förtydligat: inte märkpinnen man själv sätter ut, utan de små kvistarna som kommer i rutorna när man har satt en solros.
- **Kollat:** i 1.2.7 (ute 20 dec 10:30) kommer inga kvistar när en solros sätts (skärmbild av Orangeriet 4, en solros, rutorna tomma). Paketet på webben stämmer med sha256 i version.json och innehåller ingen kod som sätter pinnar av sig själv. Det Carl beskriver är beteendet till och med 1.2.5 (autokryss i fulla rader).
- **Öppen fråga till Carl:** vilken version står längst ner på startskärmen efter två starter (öppna, vänta 30 s, stäng helt, öppna)? Står det inte 1.2.7 fungerar inte självuppdateringen på hans telefon.
- **Nästa steg om det inte står 1.2.7:** felsök js/appupdate.js på telefon (hämtas paketet, 10,6 MB? ger download ett fel? rullar Capgo tillbaka efter 15 s?). Förslag: byt till paketet direkt när appen går till bakgrunden (UPD.set), så att det räcker med en omstart.
- **Nästa steg om det står 1.2.7 och kvistarna ändå syns:** be om en skärmbild, och leta efter vad som ritas (tipset sätter en pinne i en tom ruta: js/play.js useHint).
