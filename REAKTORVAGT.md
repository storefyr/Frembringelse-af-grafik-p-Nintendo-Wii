# Reaktorvagt

## Aktuel status

Prototype A er åbnet efter stopportbeslutningen. Den portable spilkerne og en separat Wii programdel er implementeret og kompileret med devkitPPC og libogc 3.0.4. DOL, WBFS og det statiske PPCkernearkiv er bygget og valideret automatisk. Den fysiske Wii har ikke kørt denne artefakt, og prototypeporten er derfor ikke bestået.

Det aktuelle checkpoint retter tidspunkter for kold og varm indlæsning, ekstreme data, tab af rå målerækkefølge, afrundet intervalvisning, lagrede impulser ved genforbindelse, kontrolpunkt gennem vægge og fjendens fastkørsel. Måleserier for varm genindlæsning og frigivelse er adskilt, og rå arbejdstids- og intervalprøver bevares nu kronologisk. Disse ændringer er ikke en fysisk måling eller en ny stopportvurdering.

Stopportkilden under `program/` og stopportartefakterne under `artefakter/` er ikke ændret af prototypesporet.

## Opdeling

- `motor/motor.c` og `motor/motor.h` indeholder generelle faste simuleringsskridt på 20 ms, højest to indhentningsskridt pr. fremvisning, interpolation, banegeometri, kollision, siglinje med valgfri kropsradius og fælles matematiske typer.
- `motor/navigation.c` og `navigation.h` indeholder deterministisk rutefinding med en synlighedsgraf på højst 66 punkter. Direkte frie linjer bruges først, og ellers anvendes hjørner rundt om obstacles udvidet med kropsradius. Der allokeres ikke under beregningen.
- `motor/controller_selection.c` og `controller_selection.h` holder den portable tilstandsmodel for A-baseret kanalvalg, herunder et A-tryk der registreres før kanalen er klar.
- `motor/measurement.c` og `measurement.h` indeholder faste pladser til 6.000 arbejdstids- og intervalprøver, et separat indeksarray til percentileberegning, FNV-1a-identiteter og faste treserier for varm genindlæsning og frigivelse.
- `reaktorvagt/source/game.c` og `game.h` indeholder spillerbevægelse, nærkamp, helbred, fjendens patrulje-, forfølgelses- og angrebsfaser, cachede navigationsmål, kontrolpunkt, genstart samt sejr- og tabtilstande. Inddatakanter gemmes til næste faste skridt og bruges kun én gang.
- `reaktorvagt/source/content.c` og `content.h` validerer binære bane- og regeldata. Ugyldige størrelser, magiske værdier, koordinater, regelgrænser og blokerede startpositioner afvises før spiltilstanden oprettes.
- `reaktorvagt/source/main.c` indeholder Wii programdelen med A-baseret controllertildeling, synlig pause ved afbrydelse, direkte asynkron discadgang, FST-opslag, ASND, GX, kameraadapter, hændelseslyd, animation og ASCIIbrugerflade.
- `reaktorvagt/data/` indeholder den kompakte bane, justerbare regler, grafikbeskrivelser og original deterministisk lyd.
- `scripts/pak_reaktorvagt_data.py` frembringer `level.bin`, `graphics.bin` og `audio.bin` med standardbiblioteket i Python. To genereringer skal være byteidentiske.

Programmet genbruger de eksisterende kamera-, grafik-, lyd- og FST-moduler. Den afviste `DI_Init`-vej og det gamle RGBA8-format er ikke genindført. GX bruger `GX_CLR_RGB` og `GX_RGB8` til `GX_Color3u8`.

## Dataformat

`level.bin` bruger magisk værdi `RAK1`, version 1 og big endian felter. Headeren er 144 byte og indeholder banens afgrænsning, kameraoffset, spillerens startposition, fjendens startposition, kontrolpunkt og regler. Hver `obstacle` fylder 28 byte. Den aktuelle bane har ni obstacles og fylder derfor 396 byte.

Reglerne angiver bevægelseshastigheder, radier, angrebsafstande, helbred og tællere for angreb. De ligger i `rules.txt`, så justering ikke kræver ændring af simuleringskoden. Følgende sikkerhedsgrænser gælder for data og er ikke ændringer af kontraktbudgetterne:

- Koordinater, kameraoffset og obstaclegrænser må højst have absolutværdi 1.000.
- Spiller- og fjendehastighed må højst være 100 pr. sekund.
- Kropsradier må højst være 100.
- Angrebs-, aggro- og kontrolpunktradier må højst være 1.000.
- Obstacles skal ligge inden for banens x- og z-afgrænsning.
- Startpositioner skal have ikke-negativ højde, ligge inden for banens afgrænsning med den relevante radius og ikke være blokeret af faste obstacles.

Grafik og lyd genbruger de eksisterende deterministiske `SPG1`- og `SPA1`-formater.

## Simulering og spilforløb

`reaktorvagt_game_advance()` omsætter forløben tid til faste skridt gennem `MotorClock`. Overskydende tid ud over to skridt forkastes i stedet for at skabe en uendelig indhentningsløkke. Gengivelsen interpolerer mellem `previous` og `position` med `motor_clock_alpha()`.

Spilleren bevæger sig med retningsinddata og angriber med en kantudløst angrebsimpuls. En impuls der modtages i et billede uden fast skridt beholdes til det næste skridt. Ved flere indhentningsskridt bruges den kun i det første skridt. Angreb kræver både afstand, en frontsektor og fri siglinje; faste obstacles og lave vægge blokerer træf, mens platforme ikke gør det.

Fjendens patruljering og forfølgelse bruger samme cachede navigation. En direkte fri linje bruges med det samme. Ellers genberegnes synlighedsgrafen kun når omvejspunktet er nået, målet har flyttet sig væsentligt, eller navigationstilstanden er ugyldig. Skift af tilstand invaliderer cachen. En manglende rute giver intet bevægelsesskridt i stedet for et gættet mål.

Et kontrolpunkt aktiveres ved nærhed og fri siglinje, genopfylder spillerens helbred og bruges ved genstart. Nul fjendehelbred giver sejrstilstand; nul spillerhelbred giver tabtilstand. Genstart er udtrykkelig og ændrer ikke de numeriske kontraktbudgetter. Spillets hændelser afspilles på separate ASND-effektstemmer, mens de fire baggrundsstemmer fortsætter.

Wii programdelen kræver et registreret A-tryk på den kanal der vælges. Et A-tryk kan registreres før WPAD-kanalen er klar, og den valgte kanal vises under ventetiden. Hvis den aktive controller afbrydes, pauses simulationen, lagrede inddataimpulser nulstilles, og en genforbindelsesskærm kræver et nyt A-tryk. Impulser nulstilles også ved selve genoptagelsen. Retningsknapperne bevæger spilleren, A angriber, PLUS genstarter efter sejr eller tab, MINUS frigiver og genindlæser banen, og HOME afslutter når intet IOS-kald er aktivt. Der er ingen blinde inddataordrer under sort skærm.

## Måling og diagnostik

`MotorMeasurement` har faste pladser til 6.000 arbejdstidsprøver og 6.000 billedintervalprøver. Arbejdstiden starter før controllerlæsning og simulation og slutter efter GX-kopiering, men før ventetid på vertikal synkronisering. Intervallerne måles mellem starttidspunkterne for billederne som i stopportmetoden. Det faktiske antal intervalprøver vises, fordi det første billede ikke har et foregående interval.

Percentiler beregnes med nærmeste rang gennem et separat indeksarray. De rå arbejdstids- og intervalprøver ændres eller sorteres derfor ikke. FNV-1a-identiteter for de to kronologiske serier vises som `FNV W` og `FNV I`. FNV-1a er ikke kryptografisk og er kun en identitetskontrol. Ekstern eksport af de rå prøver er ikke implementeret og skal etableres før de kan arkiveres som fuldt revisionsgrunnlag.

Intervalvisningen viser både `lange intervaller / alle intervaller` og en procentværdi afrundet til nærmeste milliondel. Beståelse af 1%-kravet skal afgøres fra den rå tæller og nævner, ikke fra den afrundede procent alene. Ved 6.000 arbejdstidsprøver beregnes p95, p99 og maksimum uden dynamisk allokering.

Kold indlæsning starter ved den registrerede controllertildeling før indlæsningsskærmen og slutter ved `last_present_time` for det første interaktive billede. Tre separate kolde programstarter skal stadig måles på Wii. Varm genindlæsning starter ved MINUS før `unload_scene()` og slutter ved det første interaktive billede efter genindlæsningen. Frigivelse måles fra samme MINUS-signal til banens ressourcer er frigivet.

De første tre gennemførte varme genindlæsninger og de første tre frigivelser gemmes som rå værdier med antal og maksimum. Senere försøg ændrer ikke disse treserier, mens det samlede genindlæsningstal fortsat tælles separat. Mislykkede genindlæsninger giver fejltilstand og ikke en varm beståelsesmåling.

MEM1 og MEM2 aflæses efter indlæsning og efter hvert målt billede. Brugerfladen viser startværdier og minimumsværdier i byte. Det er diagnostik og ikke bevis for ti frigivelsescykler, arenaens fulde højvandsmærke eller overholdelse af alle kontraktbudgetter.

Venting på disc viser ikke en ny HUD- og GX-præsentation for hvert ventende billede. En timeout viser fejltilstanden én gang, mens det asynkrone IOS-kald afsluttes.

## Artefakter

Følgende filer ligger i `reaktorvagt/artefakter/`:

```text
d1dfba32f8f5641b18a3d9f4a71276353b064bc20f8c42d52062ed71c97dbead  reaktorvagt.dol
c55c8832f5ed54080b3f409988ef8332189afb0b84b86b275db836a4db9495f0  reaktorvagt [GRFP03].wbfs
52c8e96ec050c148306a9c6b53bd6011ba4790d5a25530557dd4537c1f122a01  libreaktorvagt_core.a
```

Artefaktcommit for alle tre filer er `f83b2628550e6eead4a7c0be6742c3ae69f9e1c7`.

DOL fylder 384.256 byte, WBFS fylder 8 MiB og det debugstrippede kernearkiv fylder 27.976 byte. DiscID er `GRFP03`, titlen er `reaktorvagt`, regionen er `EUROPE`, IOS er 53 og `common_key_index` er 0. FST indeholder præcist `reaktorvagt/level.bin`, `reaktorvagt/graphics.bin` og `reaktorvagt/audio.bin`.

Bygningen køres med:

```bash
./scripts/byg_reaktorvagt.sh
```

Scriptet bygger den fælles fastlåste værktøjskæde først, hvis den mangler. Det kontrollerer to datagenereringer, WIT-pakken, FST-indholdet, DOL-startpunktet, IOSmetadata og common key. Kernearkivet bygges med deterministisk `ar`-tilstand efter debugstripning af objektkopier og indeholder motor, navigation, controllervalg, måling, spilmodul og dataparsing. To fulde bygninger efter rettelserne var byteidentiske for DOL, WBFS og kernearkiv. Kontrol på tværs af absolutte byggestier er ikke gentaget for dette checkpoint.

## Destinationsforberedelse

Et separat, udtrykkeligt kald kan forberede USB-lageret med:

```bash
python3 scripts/reaktorvagt_destination.py forbered --usb-sti "/sti/til/USB"
```

Scriptet henter WBFS fra raw.githubusercontent.com med det fulde artefaktcommit, kontrollerer SHA256 før og efter kopiering og skriver atomart til `wbfs/reaktorvagt [GRFP03].wbfs`. En afvigende eksisterende fil afvises. `--opdater` flytter den først til en unik `kontrol-backup-`-mappe og forsøger gendannelse hvis erstatningen fejler. Scriptet starter ikke Wii og bestiller ingen manuelle tests.

Destinationsscriptet er opdateret til artefaktcommit `f83b2628550e6eead4a7c0be6742c3ae69f9e1c7` og WBFS SHA256 `c55c8832f5ed54080b3f409988ef8332189afb0b84b86b275db836a4db9495f0`. Den nye fastlåste URL er downloadkontrolleret efter publicering til en midlertidig mappe med bekræftet WBFS SHA256 `c55c8832f5ed54080b3f409988ef8332189afb0b84b86b275db836a4db9495f0`. Tidligere rawdownloadkontroller tilhører tidligere artefakter. Den fysiske USB og Wii er ikke ændret.

## Verifikation

Kør de portable kontroller med:

```bash
python3 scripts/test_reaktorvagt.py
```

Testprogrammet kompilerer med strenge C99-advarsler og kontrollerer klokke og indhentningsloft, kollision og platformhøjde, interpolation, gyldige og korrupte data, blokerede startpositioner, ekstreme regelværdier, kamp og angrebscooldown, frontsektor, siglinje, inddata ved nul og to skridt, impulsnulstilling, controllervalg med forsinket kanal, kontrolpunkt bag væg, navigation rundt om en væg, navigation på den aktuelle bane, fjendeadfærd samt determinisme.

Måletests kontrollerer usorterede percentilinddata, uændret rå rækkefølge, en kendt FNV-1a-vektor, intervalgrænsen 60/5.999, manglende intervaller og at en fjerde værdi ikke ændrer en treserie. Statiske kontroller beskytter placeringen af tidspunkterne for kold og varm indlæsning samt Wii-kobling, RGB8-format, discstier, hændelseslyd, genforbindelse og kernearkivets moduler. Seks destinationstilfælde kontrollerer kopiering, gentagelse, hashafvisning, backup og commit-pin.

Følgende kontroller er kørt med bestået resultat efter rettelserne:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_reaktorvagt.py
PYTHONDONTWRITEBYTECODE=1 CC='cc -fsanitize=address,undefined -fno-omit-frame-pointer' python3 scripts/test_reaktorvagt.py
GRAFIK_PACKAGE_ARCHIVE=1 ./scripts/byg_reaktorvagt.sh
```

DevkitPPC-kompilering og to fulde pakkebygninger er også bestået. Workflowen kører scriptet som et separat trin efter stopporttestene og bygger derefter begge Wiiartefaktpakker i det digestfastlåste devkitPPC-image. [CI-kørsel 53130557850](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/actions/runs/53130557850) bestod alle trin for commit `3fbdef569bb95840f79ddd7ac87e131d4be8e53a`. Kompilering, hashkontrol og portable tests er ikke en fysisk prototypebeståelse. Der er ikke registreret nogen Wii-kørsel eller subjektiv spilbarhedsvurdering for `GRFP03`.

## Næste afgrænsede trin

1. Efter et separat udtrykkeligt destinationsvalg skal den fysiske enkeltspiller startes fra den kontrollerede WBFS. A-baseret tildeling, bevægelse, kamp med siglinje, fjendens navigation, hændelseslyd, controllerafbrydelse og genforbindelse, kontrolpunkt, sejr, tab og genindlæsning med MINUS skal observeres.
2. Registrer tider for kold indlæsning, varm genindlæsning og frigivelse samt MEM1 og MEM2 på Wii. Gennemfør tre separate kolde starter, de viste treserier og ti frigivelsescykler før en kontraktvurdering.
3. Etablér en kontrolleret metode til eksport af de rå arbejdstids- og intervalprøver. FNV-identiteterne alene er ikke tilstrækkelige som rådataarkiv.
4. Bevar kernearkivets SHA256 og ændringsoversigt til den senere genbrugstest med prototype B. Samarbejdsudvidelsen og indholdsudvidelsen åbnes ikke af dette checkpoint.
