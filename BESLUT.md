# Beslut (Carl frågas inte – rekommenderat val, en rad per beslut)

- 2026-12-13 Namnet «Greenhouse Grid Logic» var ledigt och är reserverat: io.eightbitcat.greenhouse, Apple ID 6846836410. Statistiknamn `greenhouse`, sparnycklar `greenhouse.*`, server `greenhouse.8bitcat.io`.
- 2026-12-13 Appskalet (köp, notiser, statistik, betygsfrågan, självuppdatering, hemmabygget i WSL, ASC-verktygen) kopieras från School Tycoon (HEAD 13 dec), som i sin tur bygger på Add & Conquer/Cafe Tycoon. Spelet, pusslet och all grafik är nya.
- 2026-12-13 Stående skärm (porträtt): ett rutnätspussel spelas bäst med en hand. Heltalsskala, ca 200 × 435 spelpixlar på iPhone.
- 2026-12-13 Pixelgrafiken ritas av Fable i kod (Python/Pillow), uppdelad på tre samtidiga Fable-grafiker efter en gemensam spec (docs/GRAFIK-SPEC.md) och en gemensam palett kring konceptets fem färger: A miljön, B figurerna, C gränssnittet med tre egna typsnitt. Grafikkortets AI används till musik och ljud, inte till pixlarna (handritade pixlar blir renare och går att animera).
- 2026-12-13 Musik och ljud: ACE-Step (3 låtar) och Stable Audio (21 ljud) via grafikkortets kö, raden «Greenhouse-ljud». Kön var ~5 timmar lång när jobbet ställdes.
- 2026-12-13 Pusslets regler (konceptet säger «sol, skugga och grannar»): rutorna är sol eller skugga, siffror vid kanten säger hur många växter varje rad och kolumn ska ha, och frölådan säger hur många av varje växt. Varje växt har en egen regel. Varje bana har exakt en lösning som går att nå med logik (generator + lösare, tools/banor.mjs).
- 2026-12-13 Sju växter: solros, ormbunke, flugsvamp (Orangeriet), näckros (Dammrummet), orkidé (Orkidéloftet), kaktus (Kaktushörnan, köp) och tulpan (kommande rum).
- 2026-12-13 Priser: Vattenkanna $1.99 (22 kr i konceptet), Kaktushörnan $2.99 (29 kr), Trädgårdsmästarens nyckel $7.99 (79 kr). Apple räknar om till kronor.
- **Högst fyra växtsorter per bana.** Med fem eller sex sorter hittar generatorn sällan en entydig bana utan många givna växter. Fyra räcker för svårighet och får plats på fröbrickan.
- **Rummen:** Orangeriet (solros, ormbunke, flugsvamp, öppet), Dammrummet (+ näckros, 60 stjärnor), Orkidéloftet (+ orkidé, 180 stjärnor), Kaktushörnan (+ kaktus, köp). 60 banor i varje, 3×3 till 7×8. Tulpanen sparas till ett femte rum i en uppdatering.
- **Dagens rabatt:** 400 färdiga banor som följer datumet (samma för alla), inte en server. Efter 400 dagar börjar de om.
- **Vänner utan egna namn:** slumpad vänkod och påhittat trädgårdsnamn ur två ordlistor. Ingen fri text, alltså inget användarskapat innehåll att moderera (APPLE-FEL 1.2).
- **Språk:** svenska och engelska, som de andra spelen. Butiksspråk en-US (huvudspråk) och sv.
- **iPhone och iPad, stående.** Spelet skalas med heltal och centreras, så iPad får samma bild med luft runt.
- **Tecken som pixeltypsnittet saknar** (valutatecken i App Stores priser) ritas med systemets typsnitt i stället för att lämnas tomma.
- **Kategori:** Games → Puzzle, Casual. Åldersgräns 4+.
- **Ljudet:** AI-ljudet (ACE-Step, Stable Audio) står som gpu:18 i grafikkortskön, cirka fyra timmar bort. Första TestFlight-bygget går med spelets syntljud som reserv; AI-ljudet läggs in så snart jobbet är klart (nytt bygge eller självuppdatering), som School Tycoon gjorde.
- **Appikonen:** UI-tecknarens solros i kruka framför växthusfönstret (assets/logo/icon_1024.png).
