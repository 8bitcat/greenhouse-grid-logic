# Överlämning – Greenhouse Grid Logic (2026-12-15)

## Läget nu
- **Spelversion 1.1.2 är ute som självuppdatering** (GitHub Pages, `version.json` 1.1.2, paketet `app-paket/greenhouse-1.1.2.zip`, sha256 `2a479cf2…` kontrollerad mot det som ligger ute). Appen hämtar den vid nästa start och byter efter en omstart.
- **Version 1.0 bygge 3 ligger hos App Review** sedan 14 dec 08:51 (inskick `cfda1c7f-10df-4287-8a64-ac4d89433f63`, med de tre köpen, släpps efter godkännande). Den är inte rörd och ska inte dras tillbaka.
- Inget arbete pågår. Inget står i byggkön eller på grafikkortet.

## Klart i den här sessionen (uppdraget «Dela + Fler spel» från Kontrolltornet)
- **Dela:** «Dela» efter dagens rabatt och «Bjud in» går genom `flerspel8.dela` och delar `https://apps.apple.com/app/id6846836410`. Vänkoden står i texten.
- **Fler spel:** rutan läser `https://appar.8bitcat.io/flerspel` via `flerspel8.hamta` (app `greenhouse`, utan `io.eightbitcat.greenhouse`) och visar Apples ikoner. Den inbyggda listan i `js/more.js` (11 spel, ikoner i `img/more/`) är reserv utan nät. Strength Stretching och Elprisprognos togs bort ur reserven (inte spel).
- `js/flerspel8.js` är kopierad oförändrad från `D:\GamesProjects\appar-8bitcat\klient\flerspel8.js`. CSP i `index.html` har `https://appar.8bitcat.io` och `https://*.mzstatic.com`.
- Släppt som självuppdatering eftersom inget i `app/` ändrades (delningen går via `navigator.share` i appen).
- Tornet (appstore-oversikt-4e) har kvitterat och loggat släppet.

## Väntar
- **Apple:** granskningen av version 1.0 bygge 3. Tornet väcker sessionen när läget ändras.

## Nästa steg
- Godkänd: kontrollera att appen är ute och att köpen är godkända, säg till Carl (version, bygge, inskicks-id).
- Avvisad: läs Apples svar, rätta mot `D:\GamesProjects\APPLE-FEL.md`, nytt bygge via `_lock/BYGGKO.md` om något i `app/` måste ändras, annars självuppdatering.

## Öppna frågor och att känna till
- Delningen och rutan är provade i webbläsaren med Playwright, inte på en riktig iPhone.
- Push till `8bitcat/greenhouse-grid-logic` kräver 8bitcat-kontot i gh. Aktivt konto var carlpalsson; pushen gjordes med 8bitcat-kontots inloggning bara för de kommandona, utan att byta aktivt konto. `tools/slapp.mjs` stannar vid push annars (commit och tagg är då redan gjorda lokalt).
- Den här filens commit är inte pushad; den följer med nästa push.

## Bevis
- Commits: `da77137` (rättningen), `197a2f3` + tagg `v1.1.2` (släppet).
- Prov: `node tools/prov-dela.mjs` (riktigt nät och utan nät, spelets egen CSP) GODKÄNT; `node tools/prov.mjs` GODKÄNT, 24 781 kontroller.
- Bilder: `shots/flerspel-nat.png`, `shots/flerspel-utan-nat.png` (mappen ligger utanför git).
- Beslut: `BESLUT.md`, raden 2026-12-15.
