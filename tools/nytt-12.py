# Skriver «What's New» för App Store-versionen 1.2 i app/appstore*.md (alla 15 språk).
#   python tools/nytt-12.py
import io, os, re

ROT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app')
NYTT = {
    'appstore-en.md': """Greenhouse Grid Logic has a new name: Plant Logic. Same garden, more to do:
• Garden of the week: solve all seven daily beds and win a rare pot
• 120 Master beds: ten extra-tricky beds in every room
• Quick Beds: how many beds can you solve in 3 minutes?
• Move things: arrange your greenhouse the way you like it
• Try a level in every locked room""",
    'appstore.md': """Greenhouse Grid Logic har fått ett nytt namn: Plant Logic. Samma trädgård, mer att göra:
• Veckans trädgård: lös veckans sju dagliga rabatter och vinn en sällsynt kruka
• 120 mästarrabatter: tio extra kluriga rabatter i varje rum
• Snabbrabatten: hur många rabatter hinner du på 3 minuter?
• Flytta saker: möblera växthuset som du vill ha det
• Prova en bana i varje låst rum""",
    'appstore-de.md': """Greenhouse Grid Logic hat einen neuen Namen: Plant Logic. Derselbe Garten, mehr zu tun:
• Garten der Woche: Löse alle sieben Tagesbeete und gewinne einen seltenen Topf
• 120 Meisterbeete: zehn besonders knifflige Beete in jedem Raum
• Schnellbeet: Wie viele Beete schaffst du in 3 Minuten?
• Dinge umstellen: Richte dein Gewächshaus so ein, wie es dir gefällt
• Teste ein Level in jedem verschlossenen Raum""",
    'appstore-fr.md': """Greenhouse Grid Logic change de nom : Plant Logic. Le même jardin, avec plus à faire :
• Jardin de la semaine : résous les sept parterres du jour et gagne un pot rare
• 120 parterres de maître : dix parterres très corsés dans chaque salle
• Parterre éclair : combien de parterres en 3 minutes ?
• Déplacer les objets : aménage ta serre comme tu veux
• Essaie un niveau dans chaque salle fermée""",
    'appstore-es.md': """Greenhouse Grid Logic tiene nuevo nombre: Plant Logic. El mismo jardín, con más que hacer:
• Jardín de la semana: resuelve los siete parterres del día y gana una maceta rara
• 120 parterres maestros: diez parterres muy difíciles en cada sala
• Parterre exprés: ¿cuántos parterres resuelves en 3 minutos?
• Mover cosas: ordena tu invernadero a tu gusto
• Prueba un nivel en cada sala cerrada""",
    'appstore-it.md': """Greenhouse Grid Logic ha un nuovo nome: Plant Logic. Lo stesso giardino, con più cose da fare:
• Giardino della settimana: risolvi le sette aiuole del giorno e vinci un vaso raro
• 120 aiuole da maestro: dieci aiuole molto difficili in ogni stanza
• Aiuola lampo: quante aiuole risolvi in 3 minuti?
• Sposta le cose: sistema la serra come piace a te
• Prova un livello in ogni stanza chiusa""",
    'appstore-pt.md': """Greenhouse Grid Logic tem um novo nome: Plant Logic. O mesmo jardim, com mais para fazer:
• Jardim da semana: resolve os sete canteiros do dia e ganha um vaso raro
• 120 canteiros de mestre: dez canteiros bem difíceis em cada sala
• Canteiro relâmpago: quantos canteiros resolves em 3 minutos?
• Mover coisas: arruma a estufa como quiseres
• Testa um nível em cada sala fechada""",
    'appstore-nl.md': """Greenhouse Grid Logic heeft een nieuwe naam: Plant Logic. Dezelfde tuin, meer te doen:
• Tuin van de week: los alle zeven dagperken op en win een zeldzame pot
• 120 meesterperken: tien extra lastige perken in elke kamer
• Snelperk: hoeveel perken los je op in 3 minuten?
• Dingen verplaatsen: richt je kas in zoals jij wilt
• Probeer een level in elke gesloten kamer""",
    'appstore-nb.md': """Greenhouse Grid Logic har fått nytt navn: Plant Logic. Samme hage, mer å gjøre:
• Ukens hage: løs alle sju dagens bed og vinn en sjelden potte
• 120 mesterbed: ti ekstra vriene bed i hvert rom
• Lynbedet: hvor mange bed rekker du på 3 minutter?
• Flytt ting: innred drivhuset slik du vil ha det
• Prøv et brett i hvert låste rom""",
    'appstore-da.md': """Greenhouse Grid Logic har fået nyt navn: Plant Logic. Samme have, mere at lave:
• Ugens have: løs alle syv dagens bede, og vind en sjælden potte
• 120 mesterbede: ti ekstra drilske bede i hvert rum
• Lynbedet: hvor mange bede kan du nå på 3 minutter?
• Flyt ting: indret drivhuset, som du vil have det
• Prøv en bane i hvert låst rum""",
    'appstore-fi.md': """Greenhouse Grid Logic on saanut uuden nimen: Plant Logic. Sama puutarha, enemmän tekemistä:
• Viikon puutarha: ratkaise viikon seitsemän päivän penkkiä ja voita harvinainen ruukku
• 120 mestaripenkkiä: kymmenen erityisen visaista penkkiä joka huoneessa
• Pikapenkki: montako penkkiä ehdit ratkaista 3 minuutissa?
• Siirrä tavaroita: sisusta kasvihuone mieleiseksesi
• Kokeile tasoa jokaisessa lukitussa huoneessa""",
    'appstore-pl.md': """Greenhouse Grid Logic ma nową nazwę: Plant Logic. Ten sam ogród, więcej do zrobienia:
• Ogród tygodnia: rozwiąż siedem grządek dnia i wygraj rzadką doniczkę
• 120 grządek mistrza: dziesięć bardzo trudnych grządek w każdym pokoju
• Szybka grządka: ile grządek rozwiążesz w 3 minuty?
• Przestaw rzeczy: urządź szklarnię po swojemu
• Wypróbuj poziom w każdym zamkniętym pokoju""",
    'appstore-tr.md': """Greenhouse Grid Logic'in yeni bir adı var: Plant Logic. Aynı bahçe, yapacak daha çok şey:
• Haftanın bahçesi: haftanın yedi günlük tarhını çöz, nadir bir saksı kazan
• 120 usta tarhı: her odada on tane çok zor tarh
• Hızlı Tarh: 3 dakikada kaç tarh çözebilirsin?
• Eşyaları taşı: seranı istediğin gibi düzenle
• Her kilitli odada bir bölüm dene""",
    'appstore-id.md': """Greenhouse Grid Logic punya nama baru: Plant Logic. Taman yang sama, lebih banyak yang bisa dilakukan:
• Taman minggu ini: selesaikan tujuh petak harian dan menangkan pot langka
• 120 petak master: sepuluh petak yang sangat sulit di setiap ruangan
• Petak Kilat: berapa petak yang bisa kamu selesaikan dalam 3 menit?
• Pindahkan barang: tata rumah kacamu sesukamu
• Coba satu level di setiap ruangan yang terkunci""",
    'appstore-cs.md': """Greenhouse Grid Logic má nové jméno: Plant Logic. Stejná zahrada, víc zábavy:
• Zahrada týdne: vyřeš všech sedm záhonů dne a vyhraj vzácný květináč
• 120 mistrovských záhonů: deset obzvlášť těžkých záhonů v každé místnosti
• Bleskový záhon: kolik záhonů stihneš za 3 minuty?
• Přesunout věci: zařiď si skleník podle sebe
• Vyzkoušej úroveň v každé zamčené místnosti""",
}

for fil, text in NYTT.items():
    p = os.path.join(ROT, fil)
    md = io.open(p, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in md else '\n'
    ny, n = re.subn(r"(\*\*What's New\*\*[^\n]*\n```\r?\n)[\s\S]*?(\r?\n```)", lambda m: m.group(1) + text.replace('\n', nl) + m.group(2), md, count=1)
    if n != 1:
        raise SystemExit('hittar inte What\'s New i ' + fil)
    io.open(p, 'w', encoding='utf-8', newline='').write(ny)
    print('✓', fil, len(text), 'tecken')
