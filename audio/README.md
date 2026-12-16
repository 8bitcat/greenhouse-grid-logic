# Ljud och musik – Greenhouse Grid Logic

Allt ljud görs med lokal AI på grafikkortet (inga köpta eller nedladdade ljud, ingen molntjänst):
ljudeffekterna med Stable Audio Open 1.0 och musiken med ACE-Step. Skripten ligger i `D:\GamesProjects\ai-ljud\`.

## Filerna som skapas

`audio\sfx\` (m4a/AAC, mono, toppnivå −1 dB, 3 tagningar per ljud och den bästa väljs på mått):

| Fil | Vad |
|---|---|
| `klick.m4a` | mjukt träknack för knappar |
| `oppna.m4a` / `stang.m4a` | fröpåse/papper: en ruta öppnas / stängs |
| `sida.m4a` | en boksida vänds |
| `plantera.m4a` | ett frö trycks ner i fuktig jord |
| `sudda.m4a` | en planta dras upp ur jorden |
| `kryss.m4a` | en liten sten läggs på jord |
| `fel.m4a` | mjuk, låg «bonk» på trä |
| `regel.m4a` | en ljus kalimbaton (en regel uppfylld) |
| `blom.m4a` | en blomma slår ut: «pop» + klockspel |
| `lost.m4a` | pusslet löst: kalimba + piano, uppåtgående arpeggio (~2,5 s) |
| `stjarna.m4a` | en stjärna: ett klockslag |
| `tips.m4a` | vattendroppe i vatten, «plopp» |
| `droppe.m4a` | en ensam droppe mot ett blad |
| `vattna.m4a` | vattenkanna på jord (~1,5 s) |
| `gava.m4a` | dagens belöning: liten fanfar (~2 s) |
| `kruka.m4a` | terrakottakruka på trähylla |
| `rum.m4a` | nytt rum upplåst: varm fanfar med fågelkvitter (~3 s) |
| `kop.m4a` | köp: klockspel + mynt i keramikskål |
| `fagel.m4a` | fågelkvitter, två–tre drillar |
| `vaxthus.m4a` | **slinga**, 20 s sömlös växthusatmosfär (spela med `loop`) |

`audio\music\` (m4a/AAC 112 kbit/s stereo, klippt så att den kan slingas, 2 tagningar och den bästa väljs):

| Fil | Vad |
|---|---|
| `meny.m4a` | mjuk lo-fi, kalimba + piano, ~75 bpm, ~60–100 s (menyerna, kartan och växthuset) |

`audio\miljo\` – **miljöljud i pusslet i stället för musik** (Carl 16 dec: «öppet fält, äng, humlor som surrar en
sommardag»). Riktiga fältinspelningar från freesound.org, bara CC0, inte AI. Filerna är kopior ur det gemensamma
biblioteket `D:\GamesProjects\miljoljud\inspelat\` (källorna står i `KALLOR-ute.md` där). Carl godkände båda 16 dec.

| Fil | Vad |
|---|---|
| `ang-humlor-1.m4a` | öppen sommaräng: insekter och syrsor i högt gräs, fåglar, humlor som surrar förbi (227,5 s, −26,4 LUFS) |
| `ang-humlor-2.m4a` | äng mitt på dagen: gräshoppor, fåglar, bin och humlor nära (222,5 s, −26,7 LUFS) |

**Slingor ur ljudbiblioteket** (`D:\GamesProjects\ljudbibliotek\slingor\`, Carls ja på «Slingor att godkänna» 16 dec):

| Fil | Var | Nivå | Licens |
|---|---|---|---|
| `vaxthus_inne.m4a` | växthuset (husvyn), under menymusiken, i stället för det gjorda suset `vaxthus.m4a` | gain 0,09: 12,5 dB under medianeffekten | CC0 1.0 (WhiteNoiseSleeper, freesound 725603) |
| `sjo_klucks.m4a` | banorna i Dammrummet, i stället för ängen | gain 0,096: 14,1 dB under | Sonniss GameAudioGDC (Soundrangers) – **bara i App Store-bygget** |
| `djungel_morgon.m4a` | banorna i Orkidéloftet, i stället för ängen | gain 0,076: 16,0 dB under | Sonniss GameAudioGDC (Soundrangers) – **bara i App Store-bygget** |

**Sonniss-filerna får inte spridas som lösa filer** (regel från App Store-läget 17 dec). De står därför i `.gitignore`
(repot och GitHub Pages är publika) och `app/paket.mjs` tar inte med dem i självuppdateringens paket. De ligger bara
i den här mappen på byggdatorn och följer med i App Store-bygget. Saknas en av dem (webben, självuppdaterad app, ny
klon) spelas ängen i stället (`bygge: true` i `js/sound.js`). Hämta dem igen ur ljudbiblioteket vid en ny klon.
Ingen av de tre kräver erkännande. Prov: `node tools/prov-ljud.mjs` (med filerna) och `--utan` (som på webben).

Pusselmusiken `pussel.m4a` och `pussel2.m4a` togs bort 16 dec. I koden (`js/sound.js`): `ambience(rum)` startar rummets slinga
på ett slumpat ställe, den fortsätter över banorna och växlar till den andra varje gång man kommer in från menyerna.
Bara en slinga i taget ligger i minnet. Nivå `AMB_V` 0,3 på egen buss med reglaget «Miljöljud» i inställningarna.
Miljöljudet har en egen kanal skild från musiken, så växthusslingan kan ligga under menymusiken.
Mixen mäts med `node tools/prov-mix.mjs --slinga ang1|ang2|sjo|djungel|hus` (effekterna ska ligga 8–16 dB över slingan;
djungeln ligger med flit på 16).

## Kedjan

| Fil i `ai-ljud\` | Gör |
|---|---|
| `gen_gh_musik.py` | ACE-Step, 3 låtar × 2 → `ut-gh\musik\<namn>_<1\|2>.wav` |
| `gen_gh_sfx.py` | Stable Audio, 21 ljud × 3 → `ut-gh\sfx\raw\<namn>_<1..3>.wav` (promptarna står här) |
| `gh_valj.py` | trimmar, väljer, slingar och kodar till den här mappen (ingen GPU) |
| `gh_kedja.sh` | hela kedjan: musik → ljud → `gh_valj.py auto` → `gh_valj.py kontroll` → «KLART» |
| `gh_start.cmd` | startar kedjan fristående genom jobbsystemet (`jobb.mjs kor`) |

Jobbet står i kön till grafikkortet (`D:\GamesProjects\_lock\KO.md`, raden «Greenhouse-ljud», jobb `job-000008`, rad 18).
Kedjan startades 13 dec 2026 kl. 20:35 som en fristående process (`gh_start.cmd job-000008`). Den väntar på sin tur
utan att ha någon modell i minnet, kör allt själv och tar bort raden ur kön när den är klar. Ingen behöver göra något.

## Se läget

```bash
tail -20 D:/GamesProjects/ai-ljud/ut-gh-kedja.log                       # huvudloggen: «väntar», «start», «klar», «KLART»
node D:/GamesProjects/kontrolltorn/app/jobb/jobb.mjs visa job-000008    # jobbets status och historik i kön
node D:/GamesProjects/kontrolltorn/app/jobb/jobb.mjs lista --ko gpu     # hela kön
```

Övriga loggar i `ai-ljud\`: `ut-gh-musik-meny.log`, `ut-gh-musik-pussel.log`, `ut-gh-musik-pussel2.log`, `ut-gh-sfx.log`,
`ut-gh-valj.log` (val och kodning), `ut-gh-kontroll.log` (längd och ljudstyrka per fil).
Klart = sista raden i `ut-gh-kedja.log` är «KLART» och `ut-gh-kontroll.log` slutar med `SAKNAS: inget | varningar: 0`.
Står det «SLUT MED FEL: …» har ett steg misslyckats (raden lämnar ändå kön, så att den inte spärrar för andra).

## Köra om val och kodning (utan grafikkort, när som helst)

```bash
cd /d/GamesProjects/ai-ljud
venv-ace/Scripts/python.exe gh_valj.py auto               # allt: analys, bästa tagningen kodas, bästa låten slingas
venv-ace/Scripts/python.exe gh_valj.py kontroll           # längd och ljudstyrka för filerna i den här mappen
venv-ace/Scripts/python.exe gh_valj.py koda fel=2 blom=3  # välj en annan tagning för enstaka ljud (efter `analys`)
venv-ace/Scripts/python.exe gh_valj.py musik meny=1@8     # annan låttagning; @8 = slingan börjar 8 s in
```

`auto` väljer bara på mått (ingen har lyssnat). Lyssna gärna på tagningarna i `ai-ljud\ut-gh\sfx\proc\` och
`ut-gh\musik\`, och titta på spektrogrammen `ut-gh\sfx\ark_*.png`. Valen sparas i `ut-gh\val.json`.

## Göra om ljud (kräver grafikkortet, ställ dig i kön först)

```bash
node D:/GamesProjects/kontrolltorn/app/jobb/jobb.mjs ny --ko gpu --session "<session>" --jobb "Greenhouse-ljud: omtagning …" --tid "~10 min"
# hela kedjan igen (färdiga filer hoppas över), fristående:
powershell -NoProfile -Command "Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine='cmd.exe /c D:\GamesProjects\ai-ljud\gh_start.cmd <job-id>'}"
# eller enstaka ljud med nya frön (varianterna 4–6), när raden står först:
cd /d/GamesProjects/ai-ljud
SANTA_LAS_I_SKRIPTET=1 venv/Scripts/python.exe santa_kor.py venv/Scripts/python.exe gen_gh_sfx.py fel blom --fran 4
SANTA_LAS_I_SKRIPTET=1 venv/Scripts/python.exe santa_kor.py venv-ace/Scripts/python.exe gen_gh_musik.py meny --fro 3
```

Torrkörning utan modell: `bash /d/GamesProjects/ai-ljud/gh_kedja.sh --torr`.

Licenser: Stable Audio Open 1.0 (Stability AI Community License, fritt kommersiellt bruk under 1 MUSD i årsintäkter)
och ACE-Step (Apache 2.0). Ljuden är våra egna.
