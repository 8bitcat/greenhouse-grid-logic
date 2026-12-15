// «Fler spel från 8bitcat»: listan hämtas från https://appar.8bitcat.io/flerspel (js/flerspel8.js, se main.js) och
// uppdateras av sig själv. Den här inbyggda listan är bara reserven utan nät (ikonerna ligger i img/more/).
// Länken har kampanjkod, så att App Store Connect visar hur många som kom härifrån.
export const MORE = [
  { id: '6818844405', en: 'Pixelcity', sv: 'Pixelcity' },
  { id: '6839119728', en: 'Smartphone Empire', sv: 'Smartphone Empire' },
  { id: '6844266864', en: 'Add & Conquer', sv: 'Add & Conquer' },
  { id: '6843474604', en: 'Moon Dust Inc', sv: 'Moon Dust Inc' },
  { id: '6845551031', en: 'Survive the Sea', sv: 'Survive the Sea' },
  { id: '6843512242', en: 'Last Fire: Survive the Night', sv: 'Last Fire: Survive the Night' },
  { id: '6840295031', en: 'Imperium: Laws & Nations', sv: 'Imperium: Laws & Nations' },
  { id: '6845627013', en: 'Kurvkungen', sv: 'Kurvkungen' },
  { id: '6843678986', en: '2011 Jupiter Incident Lite', sv: '2011 Jupiter Incident Lite' },
  { id: '6841989640', en: 'Momiji: Learn Japanese', sv: 'Momiji: Lär dig japanska' },
  { id: '6821125548', en: 'Pixelskolan', sv: 'Pixelskolan', only: 'sv' },
];
export const moreUrl = (id) => `https://apps.apple.com/app/id${id}?pt=129555837&ct=greenhouse-flerspel&mt=8`;
