# Greenhouse Grid Logic – grafikspec (2026-12-13)

Carl: «Ta den vidare och pixla upp den i fin stil. Lägg mycket omsorg på pixelgrafiken (figurer, växthusmiljö,
animationer).» Grafiken är alltså huvudsaken i det här spelet. Hellre få saker som är riktigt fina än många slarviga.

## Spelet

Ett lugnt logikpussel på iPhone, **stående skärm**. Du har tagit över ett förfallet glasväxthus av den gamla
trädgårdsmästaren fru Fernsby. Varje bana är en rabatt (ett rutnät, 4×4 till 7×7). Rutorna ligger i **sol** eller
**skugga**. Du planterar växter så att varje växts önskemål uppfylls (solrosen vill ha sol och ingen solros
bredvid sig, ormbunken vill ha skugga, svampen vill stå intill en vedstock …) och sätter små märkpinnar där inget får
stå. När rabatten är löst blommar allt i en kort animation. Stjärnorna får det egna växthuset att växa: nya krukor,
lagade rutor, nya rum.

**Känslan:** ljust, lugnt, mysigt, soligt. 16-bitarsstil (SNES-eran), mjuka former, varma färger, glas och
grönska. Växterna har små ansikten och personlighet. **Helt egen grafik**: inga figurer, logotyper eller motiv från
något befintligt spel.

## Teknik (gäller alla)

- Spelet ritar i en canvas med **heltalsskala** (×5–×8), utan utjämning. Skärmen är ca **187–260 px bred och
  330–440 px hög** i spelpixlar (iPhone: ~200 × 435).
- **PNG med alfakanal, rena pixlar.** Alfa är 0 eller 255, utom där specen uttryckligen säger «halvgenomskinlig»
  (glas, ljusstrålar, glöd, skuggor).
- **Kontur:** mörk färgad kontur, aldrig ren svart: `ink` #1f3a2d på växter och det mesta, `inkwarm` #4a2b23 på
  terrakotta/trä/hud. Inga konturer inuti stora ytor. Ljuset kommer **uppifrån vänster**.
- **Paletten** står i `tools/pix/common.py` (`P`, 66 färger kring konceptets #1f3a2d #6a9a5b #f4f1de #f2c14e
  #e07a5f). Håll dig till den. Enstaka mellantoner får läggas till, inga gradienter utom där det står (himmel).
- **Skuggning:** 3–4 toner per yta ur palettens ramper, lite dithering där det passar, blänk uppe till vänster.
- Skriv **generatorskript i Python** (Pillow 12.3, Python 3.13) i din egen mapp `tools/pix/<a|b|c>/` med en
  `build.py` som gör om allt. `from common import *` (se filens topp). **Ändra inte `common.py`.**
- Allt hamnar under `D:\GamesProjects\greenhouse-grid-logic\assets\<mapp>\`. Du skriver **din egen manifestfil**
  `assets/manifest-<a|b|c>.json` (format sist). Rör inte de andras mappar eller manifest.
- **Animationer är vågräta remsor**: alla bildrutor lika breda, i en PNG. Manifestet säger `w` (en rutas bredd),
  `h`, `frames` och `anims`.
- **Granska ditt eget arbete:** spara översiktsbilder med `preview(...)` (förstorade ×4, i `assets/_preview/`) och
  **titta på dem med Read-verktyget**. Rätta det som ser fel ut (otydliga former, brus, trasiga konturer, ansikten
  som inte läses) och titta igen. Gör minst två granskningsvarv per grupp. För animationer: gör också en
  GIF (`assets/_preview/<namn>.gif`, ×4–×6) och en remsbild, och kontrollera att rörelsen är mjuk och att figuren inte
  «hoppar» mellan rutorna (samma fotpunkt).
- Inga texter i bilderna (texten ritas av spelet), utom logotypen.

---

## A. Miljön – `tools/pix/a/`, `assets/manifest-a.json`

### A1. Rabatten (pusslet) – `assets/board/`

Rutan är **24 × 24 px**. Rabatten ses rakt uppifrån med lätt 3/4-känsla (växter och föremål står upp).

| Namn | Storlek | Beskrivning |
|---|---|---|
| `soil_sun_a/_b/_c` | 24×24 | Solbelyst jord: varm ljusbrun, luckrad, småsten/smulor. Ska läsas som **sol** direkt: svaga gula ljusränder snett över rutan (konceptet: «solstrålar som gula ränder»). Tre varianter som går att lägga intill varandra. En tunn mörkare fog i nederkant och högerkant så att rutnätet syns |
| `soil_shade_a/_b/_c` | 24×24 | Skuggad jord: svalare, mörkare, blåaktig ton (konceptet: «skuggor som blå rutor»), fuktig. Måste skilja sig tydligt från sol även för färgsvaga: annan ljushet OCH ett svagt mönster (t.ex. små daggprickar) |
| `sunray` | 24×24 × 4 rutor | Halvgenomskinligt överlägg: gula ljusränder som sakta glittrar/vandrar över en solruta |
| `shade_fx` | 24×24 × 4 rutor | Halvgenomskinligt överlägg: svagt blått bladskuggemönster som rör sig lite |
| `log_a`, `log_b` | 24×32 | Mossig vedstock/stubbe (svampens granne). Står i rutan, sticker upp 8 px ovanför. Fotpunkt nederkant mitten |
| `stone` | 24×32 | Stor rundad sten med mossa (ruta där inget kan stå) |
| `pond` | 24×24 × 4 rutor | Liten damm som fyller rutan: stenkant, vatten som glittrar (näckrosens ruta). Ska se bra ut även när flera dammrutor ligger intill varandra |
| `mark_x` | 24×24 | Spelarens «här står inget»-märke: en liten märkpinne/två korslagda kvistar på jorden, tydlig men diskret |
| `cursor` | 28×28 × 2 rutor | Markör runt vald ruta (hörnvinklar i kräm/gult som pulserar), genomskinlig mitt |
| `err` | 24×24 × 2 rutor | Röd varningsram runt en ruta där en regel bryts (mjukt rött, pulserar), genomskinlig mitt |
| `hint_glow` | 28×28 × 4 rutor | Blågrön glöd runt rutan som tipset pekar ut (halvgenomskinlig) |
| `ok_glow` | 28×28 × 4 rutor | Gyllene glöd när en ruta blommar |
| `bed` | 9-slice 24×24, `slice` 8 | Rabattens träkant (odlingslåda av plank med hörnbeslag) – ramen runt hela rutnätet, mitten genomskinlig |
| `clue_top`, `clue_top_ok`, `clue_top_bad` | 24×16 | Liten träskylt/plantetikett ovanför en kolumn där spelet skriver siffran (antal växter i kolumnen). Normal (kräm), uppfylld (grön med liten bock i hörnet), för många (röd). Lämna en tom yta ca 12×9 mitt på för siffran |
| `clue_left`, `clue_left_ok`, `clue_left_bad` | 16×24 | Samma för rader (till vänster om rabatten) |

### A2. Pusselskärmens bakgrund – `assets/bg/`

Pusselskärmen: överst en remsa av växthusets glasvägg med himmel bakom, under den stengolv där rabatten står.

| Namn | Storlek | Beskrivning |
|---|---|---|
| `sky` | 8×140 | Himmel, lodrät gradient (ljusblå → nästan vit vid horisonten), kaklas i sidled. Gradient med dithering tillåten |
| `cloud_a`, `cloud_b`, `cloud_c` | ca 48×16, 32×12, 24×10 | Mjuka moln |
| `hills` | 96×40 | Avlägsna kullar och träd utanför glaset (kaklas i sidled, genomskinlig överkant) |
| `glass_wall` | 48×140 | Växthusets vägg inifrån: smäckra spröjsar i grönmålat gjutjärn (`i`-rampen/grönt), glasrutor **halvgenomskinliga** (svag blågrön ton + diagonala blänk), låg tegel-/stensockel nederst (16 px). Kaklas i sidled |
| `glass_arch` | 96×40 | Dekorativt järnvalv/ornament som hängs överst (genomskinlig bakgrund) |
| `floor_a/_b/_c` | 24×24 | Golv: gamla stenplattor i varmt grått/terrakotta, lite mossa i fogarna (c har en liten växt i en spricka) |
| `vine_l`, `vine_r` | 32×96 | Klängväxt som hänger ner i vänster/höger hörn (förgrund, genomskinlig) |
| `hang_basket` | 24×40 × 4 rutor | Ampel som gungar svagt (förgrund) |
| `workbench` | 96×40 | Planteringsbänk med krukor, fröpåsar, liten spade – står under glasväggen bakom rabatten |
| `title_bg` | 264×460 | **Startskärmens stora bild** (viktigast av allt i A): växthuset utifrån i morgonsol – ett vackert viktorianskt glashus med järnstomme och kupol/takryttare, stående i en trädgård; grusgång fram till dörren, rabatter, ett par träd, staket; himlen upptar den övre tredjedelen (där ligger logotypen) och ska vara lugn. Växthuset mitt i bild, ca y 150–330. De nedersta 110 px är trädgård/gång (där ligger knapparna, så inga viktiga detaljer). Viktigt innehåll inom de mittersta 187 px (sidorna beskärs på smala telefoner) |
| `title_glint` | 16×16 × 4 rutor | Solblänk som blinkar till på glaset (läggs ut av spelet) |

### A3. Det egna växthuset (metan) – `assets/rooms/`

Skärmen «Mitt växthus» visar ett rum i taget inifrån (man bläddrar i sidled). Varje rum är en bakgrund
**264 × 220 px** (viktigt innehåll inom mittersta 187 px, sidorna beskärs på smala telefoner): bakre glasvägg med
järnbågar och himmel/kullar bakom, golv i förgrunden (de nedersta ~70 px), och fasta möbler (hyllor, bänkar,
bord) där sakerna sedan ställs. Rummet börjar **förfallet** och blir fint: spelet lägger «före»-bilder ovanpå tills
de är lagade.

Rum (id): `orangery` (Orangeriet: ljust, citrusträd i baljor, kakelgolv) · `pond` (Dammrummet: en stensatt damm
mitt i golvet, fuktigt, blågrönt) · `orchid` (Orkidéloftet: trägolv, hyllor, hängande krukor, rosa/lila toner) ·
`cactus` (Kaktushörnan: sand och terrakotta, varmt gult ljus).

Per rum:
- `room_<id>` 264×220 – bakgrunden i sitt fina, tomma skick (möbler men inga saker).
- **12 saker** som dyker upp en i taget när spelaren får stjärnor. Varje sak är en egen bild (fotpunkt nederkant
  mitten), gärna 16–48 px bred, och står i manifestet med var den ställs i rummet. 3 av de 12 i varje rum är
  **lagningar** med en «före»-bild (`before`): t.ex. sprucken glasruta → hel ruta, spindelväv → ampel, ogräshög →
  blomlåda, trasig bänk → hel bänk med krukor. Övriga 9 är saker: terrakottakrukor med olika växter, vattenkanna,
  fågelbad, liten fontän, trädgårdstomte, hängande amplar, bokstöd med fröpåsar, lykta, stege, **en sovande katt**
  (8bitcat – i orangeriet), fågelbur med öppen dörr, bänk med kuddar …
- Minst 3 saker per rum är **animerade** (2–4 rutor: fontän, fjäril på blomma, katten som andas, lykta som
  flimrar).
- Ordningen i listan är upplåsningsordningen: börja med lagningarna och det som syns mest.

Dessutom 6 **sällsynta krukor** (`rare_1` … `rare_6`, ca 24×32, belöning för svit 7/14/30 dagar och dagskort):
guldkantad kruka med bonsai, regnbågsorkidé, månblomma som lyser, kristallkruka, kattformad kruka, jättepumpa.
De ställs på en särskild hylla: lägg hyllans platser i manifestet (`rare_slots`: 6 st x,y i rummet `orangery`).

Och miniatyrer till rumslistan: `thumb_<id>` 72×44 (rummet i litet, inramat i järn) + `thumb_locked` 72×44
(igenimmad ruta med hänglås).

### Manifest A – extra del

```json
"rooms": {
  "orangery": { "bg": "room_orangery", "items": [
    { "id": "pane", "sprite": "or_pane", "before": "or_pane_old", "x": 60, "y": 80, "sv": "Lagad glasruta", "en": "Mended pane" },
    { "id": "cat", "sprite": "or_cat", "x": 190, "y": 196, "sv": "Sovande katt", "en": "Sleeping cat" }
  ], "rare_slots": [[40,120],[64,120]] }
}
```
`x`,`y` = sakens fotpunkt (nederkant mitten) i rummets bild. `before` ritas på samma fotpunkt tills saken är upplåst.

---

## B. Figurerna – `tools/pix/b/`, `assets/manifest-b.json`

### B1. Växterna – `assets/plants/`

Sju växter med **små ansikten** (två ögon, liten mun – enkla men uttrycksfulla) och tydligt olika silhuett och
färg, så att de går att skilja åt i 24 px även för färgsvaga. En bildruta är **24 × 32 px**: växten står i en
24×24-ruta med fotpunkten på rad 29 (mitten i sidled) och får sticka upp i de övre 8 px. Ingen bakgrund, ingen
jordhög utom i frörutorna.

| id | Växt | Personlighet / utseende |
|---|---|---|
| `sunflower` | Solros | Glad, stort leende, gula kronblad runt brunt ansikte, två blad |
| `fern` | Ormbunke | Sömnig (halvslutna ögon, gäspar ibland), mjuka gröna ormbunksblad i en rosett |
| `mushroom` | Flugsvamp | Liten, rund, röd hatt med vita prickar, blyg (ansiktet på foten) |
| `lily` | Näckros | Rosa näckros på ett grönt blad, lugn och belåten (står i damm-rutor: bladet ligger på vattnet) |
| `orchid` | Orkidé | Elegant lila/rosa orkidé på böjd stjälk med stödpinne, lite fin i kanten |
| `cactus` | Kaktus | Knubbig grön kaktus med en rosa blomma på huvudet, tuff men snäll |
| `tulip` | Tulpan | Röd/orange tulpan, pigg och nyfiken |

Remsa `plant_<id>.png` = **16 rutor** (384×32):
- 0–4 `grow`: frö i liten jordhög → grodd → liten planta → knopp → utslagen med liten «pop» (lite för stor/studs)
- 5–8 `idle`: vajar mjukt (en ruta blinkar)
- 9–12 `happy`: jublar/dansar, öppen mun, extra blomning (spelas när rabatten är löst)
- 13–14 `sad`: slokar, bekymrad min (regeln är bruten)
- 15 `sleep`: sover (stängda ögon)

Plus `icon_<id>` 16×16 (huvudet/blomman, för regelboken och text) och `seedbag_<id>` 20×24 (fröpåse med växtens
bild, för butik och belöningar).

### B2. Fru Fernsby – `assets/chars/`

Den gamla trädgårdsmästaren: liten rund dam, grått hår i knut, runda glasögon, **grönt förkläde**, stövlar,
halmhatt på ryggen eller huvudet, **vattenkrus/vattenkanna** i handen. Varm och finurlig. Egen figur.

- `fernsby.png`: rutor **32 × 48**, fotpunkt nederkant mitten. Animationer (i manifestet som `anims`):
  `idle` 4 (andas, blinkar) · `talk` 4 (pratar, gestikulerar) · `water` 6 (lutar kannan, vattenstråle) ·
  `cheer` 4 (armarna upp, hoppar) · `think` 2 (handen mot hakan) · `walk` 6 (går åt höger; spelet speglar)
- Porträtt 40×40 (bröstbild, till pratbubblan): `fernsby_face_neutral`, `_happy`, `_think`, `_wow`

### B3. Smådjur och partiklar – `assets/fx/`

| Namn | Storlek | Beskrivning |
|---|---|---|
| `butterfly_a`, `butterfly_b` | 12×12 × 4 | Fjäril som flaxar (gul, blå) |
| `bee` | 10×10 × 2 | Litet bi |
| `bird` | 16×16 × 6 | Rödhake: står (2), hoppar (2), pickar (2) |
| `snail` | 16×12 × 4 | Snigel som kryper |
| `ladybug` | 8×8 × 2 | Nyckelpiga |
| `petal_a/_b/_c/_d` | 6×6 × 4 | Kronblad som singlar (gul, rosa, röd, vit) |
| `leaf` | 8×8 × 4 | Löv som singlar |
| `sparkle` | 9×9 × 4 | Glitter |
| `drop` | 8×10 × 3 | Vattendroppe som faller |
| `splash` | 16×8 × 4 | Plask |
| `bloom_ring` | 32×32 × 6 | Ring av ljus/blad som slår ut runt en växt som blommar |
| `heart`, `note` | 8×8 | Hjärta, musiknot (glada växter) |
| `zzz` | 12×12 × 3 | Sov-z (ormbunken) |
| `star_fly` | 14×14 × 4 | Stjärna som snurrar (flyger till räknaren) |
| `dust` | 8×8 × 4 | Jordpuff när ett frö planteras |

---

## C. Gränssnittet – `tools/pix/c/`, `assets/manifest-c.json`

Menyerna ska se ut som saker ur ett växthus: **fröpåsar, plantetiketter i trä, krämfärgat papper med grön kant,
terrakotta, emaljskyltar, glas och gjutjärn**. Mjuka rundade hörn. Ljust och luftigt, inte plottrigt.

### C1. Typsnitt – `assets/ui/` (viktigast i C: all text i spelet ritas med dem)

Tre egna pixeltypsnitt, ritade av dig (inte kopierade), varierande teckenbredd:

| Namn | Versalhöjd | Användning |
|---|---|---|
| `font_small` | 5 px (x-höjd 4) | små etiketter och siffror |
| `font_med` | 7 px (x-höjd 5), radhöjd 10 | brödtext, knappar – ska vara mycket lättläst, lite rundad |
| `font_big` | 11 px (x-höjd 8), radhöjd 15 | rubriker – rundad, vänlig, gärna lite «trädgårdsskylt», tjocka streck (2 px) |

Tecken (alla tre): `` !"#%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\]^_abcdefghijklmnopqrstuvwxyz{|}~ÅÄÖåäöÉéÜü«»…–•×°★♥→←↑↓✓ `` (mellanslag först).
En PNG per typsnitt: alla tecken på en rad, **vit färg (#ffffff) på genomskinligt** (spelet färgar dem). Manifestet:
`"font_med": { "file": "ui/font_med.png", "h": 12, "base": 9, "cap": 7, "lh": 10, "space": 3, "glyphs": { "A": [x, w], … } }`
där `h` = remsans höjd, `base` = baslinjens y, `x`/`w` = tecknets läge och bredd i remsan (utan mellanrum; spelet
lägger 1 px mellan tecknen). Nedstaplar (g j p q y) får gå under baslinjen. Gör en provbild med en svensk och en
engelsk mening per typsnitt (t.ex. «Fru Fernsby har sått något nytt i dagens rabatt!») och granska den noga.

### C2. Paneler och knappar – `assets/ui/` (9-slice: hörnen behålls, kanter och mitt dras ut)

| Namn | Storlek / slice | Beskrivning |
|---|---|---|
| `panel_paper` | 32×32 / 10 | Krämfärgat papper med tunn grön kant och liten skugga – den vanliga rutan |
| `panel_seed` | 32×32 / 10 | Fröpåse: kräm med randig grön/terrakotta kant upptill, tandad överkant |
| `panel_wood` | 32×32 / 8 | Träskylt av plank (rubrikskyltar) |
| `panel_glass` | 32×32 / 8 | Ljus glasskiva i järnram, **halvgenomskinlig** mitt (översta raden med räknare) |
| `panel_dark` | 24×24 / 8 | Mörkgrön emaljskylt med ljus kantlinje |
| `panel_note` | 32×32 / 10 | Sida ur fru Fernsbys anteckningsbok (linjerat, spiral eller flik) – regelboken |
| `bubble` | 24×24 / 8, `bubble_tail` 8×6 | Pratbubbla (kräm, mörk kontur) och pekspets |
| `btn_green`, `btn_terra`, `btn_yellow`, `btn_cream`, `btn_blue` + `_down` | 24×22 / 8 | Knappar: rundade, med ljus överkant och mörkare «tjocklek» nedtill (4 px) som trycks in i `_down` (innehållet flyttas 2 px ner av spelet) |
| `btn_round` + `_down` | 24×24 | Rund knapp i kräm/järn för ikoner |
| `slot`, `slot_sel`, `slot_empty` | 30×40 | Fack i frölådan längst ner (där växten man planterar väljs): litet träfack/kruka sedd framifrån; `_sel` = vald (upplyft, gul kant), `_empty` = fröna slut (grått). Växtens bild 24×32 ritas i facket, och antalet skrivs i en liten bricka nere till höger (lämna plats) |
| `badge` | 12×12 | Liten rund bricka för antal |
| `dot` | 7×7 | Röd prick («något väntar») |
| `bar_bg`, `bar_fill` | 9-slice 12×8 / 3 | Mätare (bakgrund och grön fyllning) |
| `card`, `card_today`, `card_taken`, `card_big` | 30×40 | Dagens belöning: sju kort (fröpåsar). Vanligt, dagens (lyser/gul kant), taget (blekt med bock), dag 7 (guldkant) |
| `ribbon` | 9-slice 48×18 / 16 | Sidenband/banderoll för «Löst!» |
| `tab`, `tab_sel` | 9-slice 24×18 / 8 | Flikar |

### C3. Ikoner – `assets/icons/` (16×16 om inget annat sägs; tydliga silhuetter, mörk kontur)

`sun` · `shade` (blå ruta med löv/moln) · `log` · `water` · `no_same` (två likadana blommor med ett streck emellan)
· `near` (två rutor med en liten pil emellan = «intill») · `alone` (ruta med tom ring runt) · `star` · `star_empty` ·
`star_big` (24×24) · `star_big_empty` (24×24) · `drop` (tips) · `can` (vattenkanna) · `key` (trädgårdsmästarens
nyckel, gammal järnnyckel med blad) · `lock` · `gear` · `close` · `back` · `play` · `pause` · `calendar` · `streak`
(en liten grodd med låga/sol – sviten) · `gift` · `friends` · `share` · `shop` (korg) · `book` · `check` · `cross`
· `music` · `sound` · `bell` · `globe` · `restore` · `heart` · `clock` · `trophy` · `pot` · `arrow_l` · `arrow_r` ·
`info` · `more` (kattansikte – «Fler spel») · `trowel` (sudda) · `marker` (märkpinnen, verktyget för kryss) ·
`undo` · `home` (växthus) · `crown` · `snow` (frysskydd: iskristall) · `mail` · `plus`

Små varianter 10×10 för text i rad: `s_sun`, `s_shade`, `s_log`, `s_water`, `s_star`, `s_drop`, `s_lock`, `s_check`,
`s_clock`, `s_streak`.

### C4. Logotyp och appikon – `assets/logo/`

- `logo` ca 170×84: «GREENHOUSE» stort (egna bokstäver, kräm med mörkgrön kontur, blad och en liten solros som
  växer ur bokstäverna) och «GRID LOGIC» mindre under, på en träskylt eller ett band. Genomskinlig bakgrund. Ska
  gå att läsa mot ljusblå himmel.
- `icon_1024.png` 1024×1024 **utan alfa** (ritad i 64×64 eller 128×128 och uppskalad med närmaste granne):
  den glada solrosen i en terrakottakruka framför växthusets glasrutor (ett rutnät 3×3 av glasrutor i järnram, en
  ruta med solstråle) – växthuset OCH rutnätet ska synas direkt. Inga texter. Fyll hela ytan (iOS rundar hörnen).
- `icon_180.png` (samma, 180×180).

---

## Manifestformat (alla)

```json
{
  "sprites": {
    "soil_sun_a": { "file": "board/soil_sun_a.png", "w": 24, "h": 24 },
    "pond": { "file": "board/pond.png", "w": 24, "h": 24, "frames": 4, "fps": 4 },
    "plant_sunflower": { "file": "plants/plant_sunflower.png", "w": 24, "h": 32, "frames": 16,
      "anims": { "grow": [0, 5, 10], "idle": [5, 4, 4], "happy": [9, 4, 8], "sad": [13, 2, 3], "sleep": [15, 1, 1] } },
    "panel_paper": { "file": "ui/panel_paper.png", "w": 32, "h": 32, "slice": 10 }
  },
  "fonts": { "font_med": { … } },
  "rooms": { … }
}
```
`anims`: namn → [första rutan, antal, bilder per sekund]. `w` är alltid EN rutas bredd. Namnen i `sprites` ska vara
exakt de som står i den här specen (spelkoden slår upp dem).

## Leverans

1. Alla filer + manifest + `build.py` som gör om allt (`python tools/pix/<x>/build.py`).
2. Översiktsbilder i `assets/_preview/` (och GIF:ar för animationerna).
3. En kort rapport: vad som gjordes, vad som avviker från specen (namn, storlekar) och vad du är minst nöjd med.
