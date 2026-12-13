# Greenhouse Grid Logic

*Logikpussel* · koncept k-202612131955-4 från Studions konceptfabrik, släppt i produktion av Carl 2026-12-13 20:21:49

**Carls kommentar vid släppet:** Carl 13 dec: Ta den vidare och pixla upp den i fin stil. Lägg mycket omsorg på pixelgrafiken (figurer, växthusmiljö, animationer). Sessionen körs med Fable.

> Ett lugnt logikpussel där du planterar växter i ett rutnät så att varje växts önskemål om sol, skugga och grannar uppfylls, och varje löst bana får ditt eget växthus att växa.

Du har tagit över ett förfallet glasväxthus av den gamla trädgårdsmästaren fru Fernsby. Varje växt är kinkig: solrosen vill ha sol men ingen solros bredvid, ormbunken vill ha skugga och svampen vill stå intill ved. Löser du rabatten blommar den, och växthuset fylls av liv.

## Så spelas det
- Du öppnar dagens rabatt eller nästa bana på växthuskartan.
- Du läser växternas regler, som syns som små ikoner (sol, skugga, grannar).
- Du planterar fröer i rutorna och sätter kryss där ingenting får stå.
- Brutna regler lyser rött, men felet räknas aldrig emot dig.
- Rabatten är löst, allt blommar i en kort animation och du får stjärnor efter antal tips.
- Blommorna planteras i ditt eget växthus, som får en ny kruka eller ett nytt rum.
- Nästa bana introducerar en ny växt med en ny regel.

## Kärnloop
- Läs växternas regler
- Plantera och kryssa ut i rutnätet
- Lös rabatten och få stjärnor
- Pynta ditt växthus och lås upp en ny växt

## Huvudskärmen (skiss)
```
Bana 34    Tips 2    * * -
  sol sol skugga sol skugga
  +---+---+---+---+---+
  | S |   | o |   |   |
  +---+---+---+---+---+
  |   | B |   |   | S |
  +---+---+---+---+---+
  | o |   |   | B |   |
  +---+---+---+---+---+
 S=solros B=bracken o=svamp
 Solros: sol, ej intill S
[S] [B] [o] [sudda] [TIPS]
[VAXTHUS] [DAGENS] [VANNER]
```

## Progression
Växthuskartan visar banserier per rum (orangeriet, kaktusrummet, dammen), och varje ny växt (en ny regel) presenteras med en egen bana. Ditt växthus fylls synligt, med en mätare för hur många stjärnor nästa rum kräver.

## Skäl att komma tillbaka
- Dagens rabatt, samma för alla, med en delningsbild som visar tid och tips utan att avslöja lösningen.
- Växthuset växer för varje bana du löser, och nästa rum är alltid nära.
- En förlåtande streak som ger frysskydd och firar 7, 14 och 30 dagar med sällsynta krukor.

## Notiser
- Lokal: «Dagens rabatt väntar – fru Fernsby har sått något nytt.»
- Lokal: «Dina orkidéer behöver dig. Streaken på 9 dagar går ut ikväll.»
- Server: «Sam löste dagens rabatt på 1:42. Kan du slå hen?»

## Så får vi folk att betala
Hundratals banor och dagens rabatt är gratis. Köpen ger fler bansamlingar, tips utan väntan och snabbare växthustillväxt, alltså mer att lösa och snabbare framsteg.

- Vattenkanna (22 kr): 15 tips som visar en säker ruta – erbjuds: När man har kört fast på en bana i mer än tre minuter
- Rummet Kaktushörnan (29 kr): 60 nya banor med kaktusar och deras torka-regel – erbjuds: När man har klarat orangeriet
- Trädgårdsmästarens nyckel (79 kr): Alla rum som finns och kommer, tips utan väntetid och dubbla stjärnor till växthuset – erbjuds: I butiken från sjunde dagen

Första erbjudandet: Tidigast när man kört fast första gången efter bana 15, aldrig under de första banorna.. Inga annonser: varje bana har exakt en lösning som går att nå med logik, och tips kommer också gratis med tiden.

## Stil
Ljus och lugn pixelgrafik i 16-bitarsstil med ett glasväxthus i järn, terrakottakrukor, solstrålar som gula ränder och skuggor som blå rutor. Växterna har små ansikten: en glad solros, en sömnig ormbunke och en liten röd flugsvamp. Fru Fernsby har grönt förkläde och ett vattenkrus.

Palett: #1f3a2d, #6a9a5b, #f4f1de, #f2c14e, #e07a5f

## Ljud
Mjuk lo-fi-musik med kalimba och piano från ACE-Step, fågelkvitter, droppar och ett krasande frö från Stable Audio, ett ljust pling när en regel uppfylls och ett litet blomsterackord när rabatten är löst.

## Motor
Add & Conquer (sifferkriget): rutnät, banval, stjärnsystem och tips, plus odlingsgrafiken och dekorlogiken från Farm Dreams för växthuset

## Konkurrensen i App Store (App Store-data)
- Gardenscapes (PLR Worldwide Sales Limited): 1703172 betyg, 4.7★, Free
- Brain Test: Tricky Puzzles (UNICO STUDIO LLC): 1498578 betyg, 4.8★, Free
- Lily’s Garden: Match & Design (Tactile Games ApS): 272221 betyg, 4.8★, Free
- Tile Garden: Relaxing Puzzle (Lion Studios LLC): 90776 betyg, 4.7★, Free
- Logic Puzzles - Clue Game (Easybrain Ltd): 59377 betyg, 4.5★, Free

## Risker
- Logikpussel drunknar lätt i App Store, så växthusidén måste synas på ikonen och första skärmbilden.
- Banorna kräver en generator och lösare som garanterar exakt en lösning.
- Reglerna måste gå att förstå utan text, med bara ikoner.

## Varför
Logikpussel är den största genren med hög retention, och den lättaste för oss att bygga oändligt med banor. Växthuset som växer ger en meta som de flesta logikspel saknar.

Konceptsidan med bilder: https://claude.ai/artifact/Xq7cMESgp3JkB2fiAftKMy
