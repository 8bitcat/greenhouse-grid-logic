// Växternas regler (ikoner + text) och fru Fernsbys genomgångar. Texterna är på svenska och går genom t() (i18n).
export const RULES = {
  S: { name: 'Solros', short: 'Sol, ingen solros runt om', icons: ['s_sun', 'no_same'], where: 'Solrosen vill stå i sol.',
    rule: ['Vill stå i sol (de ljusa rutorna).', 'Ingen annan solros får stå runt omkring – inte ens snett.'] },
  F: { name: 'Ormbunke', short: 'Skugga, vill ha sällskap', icons: ['s_shade', 'near'], where: 'Ormbunken vill stå i skugga.',
    rule: ['Vill stå i skugga (de blå rutorna).', 'Vill ha sällskap: minst en växt precis intill (inte snett).'] },
  M: { name: 'Flugsvamp', short: 'Intill en vedstock', icons: ['s_log', 'near'], where: 'Flugsvampen vill stå intill en vedstock.',
    rule: ['Vill stå precis intill en vedstock (inte snett).', 'Sol eller skugga spelar ingen roll.'] },
  L: { name: 'Näckros', short: 'I dammen, inte intill en näckros', icons: ['s_water', 'no_same'], where: 'Näckrosen växer bara i dammen.',
    rule: ['Växer bara i dammens rutor.', 'Två näckrosor får inte ligga precis intill varandra.'] },
  O: { name: 'Orkidé', short: 'Skugga, en per rad och kolumn', icons: ['s_shade', 'alone'], where: 'Orkidén vill stå i skugga.',
    rule: ['Vill stå i skugga.', 'Vill vara ensam orkidé i sin rad och i sin kolumn.'] },
  C: { name: 'Kaktus', short: 'Sol, ifred, inte vid dammen', icons: ['s_sun', 'alone'], where: 'Kaktusen vill stå i sol, långt från dammen.',
    rule: ['Vill stå i sol, och aldrig runt en damm.', 'Vill stå ifred: ingen växt precis intill.'] },
  T: { name: 'Tulpan', short: 'Växer i par', icons: ['near'], where: 'Tulpanen kan stå i sol och skugga.',
    rule: ['Trivs i både sol och skugga.', 'Växer i par: precis en annan tulpan intill.'] },
  I: { name: 'Murgröna', short: 'Intill en sten, inte intill en murgröna', icons: ['s_stone', 'no_same'], where: 'Murgrönan vill klättra på en sten.',
    rule: ['Vill stå precis intill en sten (inte snett).', 'Två murgrönor får inte stå precis intill varandra.'] },
  P: { name: 'Pumpa', short: 'Svängrum: ingen växt snett intill', icons: ['diag'], where: 'Pumpan kan stå i sol och skugga.',
    rule: ['Trivs i både sol och skugga.', 'Behöver svängrum: ingen växt får stå snett intill.'] },
};

// «rum:bana» (0-baserat) → pratbubblor innan banan börjar
export const TUTORIAL = {
  'orangery:0': [
    { s: 'Välkommen till mitt gamla växthus! Jag är fru Fernsby. Hjälper du mig få det att blomma igen?', face: 'happy' },
    { s: 'Solrosen vill stå i sol: de ljusa rutorna. Välj den i frölådan och tryck på en ruta.', at: 'tray' },
    { s: 'Siffrorna på skyltarna säger hur många växter varje rad och kolumn ska ha.', at: 'clues' },
    { s: 'Och två solrosor får aldrig stå bredvid varandra. Inte ens snett!', face: 'think' },
  ],
  'orangery:1': [
    { s: 'Bra gjort! Märkpinnen hjälper dig minnas var ingenting får stå. Tryck en gång till för att ta bort den.', at: 'marker' },
    { s: 'Kör du fast finns vattendroppen uppe till höger. Den visar en säker ruta.', face: 'happy', at: 'drop' },
  ],
  'orangery:5': [
    { s: 'Här kommer ormbunken. Den är sömnig och vill stå i skugga: de blå rutorna.', face: 'happy' },
    { s: 'Den vill ha sällskap också. Minst en växt ska stå precis intill den.' },
  ],
  'orangery:13': [
    { s: 'Titta, en vedstock! Där trivs flugsvampen. Den vill stå precis intill en stock.', face: 'wow' },
    { s: 'Tryck på växten i frölådan en gång till om du vill läsa dess regel igen.', at: 'tray' },
  ],
  'pond:0': [
    { s: 'Dammrummet! Näckrosen växer bara i vattnet.', face: 'wow' },
    { s: 'Två näckrosor får inte ligga precis intill varandra. De vill ha lite svängrum.' },
  ],
  'orchid:0': [
    { s: 'Orkidén är lite fin i kanten. Den vill stå i skugga …', face: 'think' },
    { s: '… och vara ensam orkidé i sin rad och i sin kolumn. Växter som redan står här har jag planterat.' },
  ],
  // guiderna som kommer första gången något händer (js/play.js eventTut). at = det som ringas in
  '*marks': [
    { s: 'Ser du pinnarna som dök upp? Där kan ingen blomma stå: raden eller kolumnen är redan full.', face: 'happy', at: 'marks' },
    { s: 'Jag sätter dem åt dig. Egna pinnar sätter du med märkpinnen här nere. Tryck på en pinne med den så försvinner pinnen.', at: 'marker' },
  ],
  '*err': [
    { s: 'Hoppsan! Det röda märket betyder att växten inte trivs där den står.', face: 'think', at: 'bad' },
    { s: 'Regeln står på skylten här nere. Tryck på skylten om du vill läsa hela regeln.', at: 'rule' },
    { s: 'Tryck på växten en gång till för att ta upp den, eller ångra med pilen uppe till höger.', at: 'bad' },
  ],
  'meadow:0': [
    { s: 'Tulpanängen! Tulpaner växer alltid i par: precis en annan tulpan intill.', face: 'wow' },
    { s: 'De trivs i både sol och skugga. Härifrån blir det fler och fler sorter i samma rabatt.' },
  ],
  'nursery:0': [
    { s: 'Plantskolan. Här samsas snart fem sorter i samma rabatt. Håll ordning på frölådan!', face: 'happy' },
  ],
  'winter:0': [
    { s: 'Vinterträdgården. Snart kommer kaktusen: sol, aldrig runt en damm och ingen växt precis intill.', face: 'think' },
  ],
  'palm:0': [
    { s: 'Palmhuset: sex sorter och tätt mellan växterna. De med lås har jag redan planterat.', face: 'happy' },
  ],
  'rooftop:0': [
    { s: 'Takterrassen! Här växer snart alla sju sorterna tillsammans. Det här är mitt mästarprov.', face: 'wow' },
  ],
  'rockery:0': [
    { s: 'Stenpartiet! Murgrönan klättrar på stenarna: den vill stå precis intill en sten.', face: 'wow' },
    { s: 'Men två murgrönor får aldrig stå precis intill varandra.' },
  ],
  'patch:0': [
    { s: 'Pumpalandet! Pumpan trivs i både sol och skugga, men den breder ut sig.', face: 'happy' },
    { s: 'Den behöver svängrum: ingen växt får stå snett intill en pumpa.', face: 'think' },
  ],
  'maze:0': [
    { s: 'Labyrinten. Här möts murgrönan och pumpan med alla de gamla sorterna. Ta det lugnt och läs skyltarna.', face: 'wow' },
  ],
  'cactus:0': [
    { s: 'Kaktusen vill ha sol och torka. Aldrig runt en damm!', face: 'happy' },
    { s: 'Och den vill stå ifred: ingen växt precis intill. Ormbunken får leta sällskap någon annanstans.' },
  ],
};
