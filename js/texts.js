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
};

// «rum:bana» (0-baserat) → pratbubblor innan banan börjar
export const TUTORIAL = {
  'orangery:0': [
    { s: 'Välkommen till mitt gamla växthus! Jag är fru Fernsby. Hjälper du mig få det att blomma igen?', face: 'happy' },
    { s: 'Solrosen vill stå i sol: de ljusa rutorna. Välj den i frölådan och tryck på en ruta.' },
    { s: 'Siffrorna på skyltarna säger hur många växter varje rad och kolumn ska ha.' },
    { s: 'Och två solrosor får aldrig stå bredvid varandra. Inte ens snett!', face: 'think' },
  ],
  'orangery:1': [
    { s: 'Bra gjort! Märkpinnen hjälper dig minnas var ingenting får stå. Tryck en gång till för att ta bort den.' },
    { s: 'Kör du fast finns vattendroppen uppe till höger. Den visar en säker ruta.', face: 'happy' },
  ],
  'orangery:5': [
    { s: 'Här kommer ormbunken. Den är sömnig och vill stå i skugga: de blå rutorna.', face: 'happy' },
    { s: 'Den vill ha sällskap också. Minst en växt ska stå precis intill den.' },
  ],
  'orangery:13': [
    { s: 'Titta, en vedstock! Där trivs flugsvampen. Den vill stå precis intill en stock.', face: 'wow' },
    { s: 'Tryck på växten i frölådan en gång till om du vill läsa dess regel igen.' },
  ],
  'pond:0': [
    { s: 'Dammrummet! Näckrosen växer bara i vattnet.', face: 'wow' },
    { s: 'Två näckrosor får inte ligga precis intill varandra. De vill ha lite svängrum.' },
  ],
  'orchid:0': [
    { s: 'Orkidén är lite fin i kanten. Den vill stå i skugga …', face: 'think' },
    { s: '… och vara ensam orkidé i sin rad och i sin kolumn. Växter som redan står här har jag planterat.' },
  ],
  'cactus:0': [
    { s: 'Kaktusen vill ha sol och torka. Aldrig runt en damm!', face: 'happy' },
    { s: 'Och den vill stå ifred: ingen växt precis intill. Ormbunken får leta sällskap någon annanstans.' },
  ],
};
