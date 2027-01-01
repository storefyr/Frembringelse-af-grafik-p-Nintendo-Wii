# Reaktorvagt

## Aktuel status

Prototype A er åbnet efter stopportbeslutningen. Den portable spilkerne og en separat Wii programdel er implementeret og kompileret med devkitPPC og libogc 3.0.4. DOL, WBFS og det statiske PPCkernearkiv er bygget og valideret automatisk. Den fysiske Wii har ikke kørt denne artefakt, og prototypeporten er derfor ikke bestået.

Det aktuelle checkpoint retter controllervalg og genforbindelse, gentagelse af inddatakanter, kamp gennem geometri, manglende hændelseslyd og utilstrækkelig startpositionsvalidering. Wii programdelen viser nu også arbejdstidspercentiler, billedintervaller samt MEM1- og MEM2-diagnostik. Disse ændringer er ikke en fysisk måling eller en ny stopportvurdering.

Stopportkilden under `program/` og stopportartefakterne under `artefakter/` er ikke ændret af prototypesporet.

## Opdeling

- `motor/motor.c` og `motor/motor.h` indeholder generelle faste simuleringsskridt på 20 ms, højest to indhentningsskridt pr. fremvisning, interpolation, banegeometri, kollision, siglinje og fælles matematiske typer. Modulet kender ikke banenavne, fjendetyper eller puslespil.
- `motor/controller_selection.c` og `controller_selection.h` holder den portable tilstandsmodel for A-baseret kanalvalg, herunder et A-tryk der registreres før kanalen er klar.
- `motor/measurement.c` og `measurement.h` indeholder faste pladser til 6.000 arbejdstids- og intervalprøver samt deterministisk percentileberegning uden allokering under målingen.
- `reaktorvagt/source/game.c` og `game.h` indeholder spilmodulets spillerbevægelse, nærkamp, helbred, fjendens patrulje-, forfølgelses- og angrebsfaser, kontrolpunkt, genstart samt sejr- og tabtilstande. Inddata kanter gemmes til næste faste skridt og bruges kun én gang.
- `reaktorvagt/source/content.c` og `content.h` validerer binære bane- og regeldata. Ugyldige størrelser, magiske værdier, koordinater, regler og blokerede startpositioner afvises før spiltilstanden oprettes.
- `reaktorvagt/source/main.c` indeholder Wii programdelen med A-baseret controllertildeling, synlig pause ved afbrydelse, direkte asynkron discadgang, FST-opslag, ASND, GX, kameraadapter, hændelseslyd, animation og ASCIIbrugerflade.
- `reaktorvagt/data/` indeholder den kompakte bane, justerbare regler, grafikbeskrivelser og original deterministisk lyd.
- `scripts/pak_reaktorvagt_data.py` frembringer `level.bin`, `graphics.bin` og `audio.bin` med standardbiblioteket i Python. To genereringer skal være byteidentiske.

Programmet genbruger de eksisterende kamera-, grafik-, lyd- og FST-moduler. Den afviste `DI_Init`-vej og det gamle RGBA8-format er ikke genindført. GX bruger `GX_CLR_RGB` og `GX_RGB8` til `GX_Color3u8`.

## Dataformat

`level.bin` bruger magisk værdi `RAK1`, version 1 og big endian felter. Headeren er 144 byte og indeholder banens afgrænsning, kameraoffset, spillerens startposition, fjendens startposition, kontrolpunkt og regler. Hver `obstacle` fylder 28 byte. Den aktuelle bane har ni obstacles og fylder derfor 396 byte.

Reglerne angiver bevægelseshastigheder, radier, angrebsafstande, helbred og tællere for angreb. De ligger i `rules.txt`, så justering ikke kræver ændring af simuleringskoden. Startpositioner skal have ikke-negativ højde, ligge inden for banens afgrænsning med den relevante radius og ikke være blokeret af faste obstacles. Grafik og lyd genbruger de eksisterende deterministiske `SPG1`- og `SPA1`-formater.

## Simulering og spilforløb

`reaktorvagt_game_advance()` omsætter forløben tid til faste skridt gennem `MotorClock`. Overskydende tid ud over to skridt forkastes i stedet for at skabe en uendelig indhentningsløkke. Gengivelsen interpolerer mellem `previous` og `position` med `motor_clock_alpha()`.

Spilleren bevæger sig med retningsinddata og angriber med en kantudløst angrebsimpuls. En impuls der modtages i et billede uden fast skridt beholdes til det næste skridt. Ved flere indhentningsskridt bruges den kun i det første skridt. Angreb kræver både afstand, en frontsektor og fri siglinje; faste obstacles og lave vægge blokerer træf, mens platforme ikke gør det. Fjenden bruger samme siglinjekontrol og drejer mod spilleren under forfølgelse og angreb.

Et kontrolpunkt aktiveres ved nærhed, genopfylder spillerens helbred og bruges ved genstart. Nul fjendehelbred giver sejrstilstand; nul spillerhelbred giver tabtilstand. Genstart er udtrykkelig og ændrer ikke de numeriske kontraktbudgetter. Spillets hændelser afspilles på separate ASND-effektstemmer, mens de fire baggrundsstemmer fortsætter.

Wii programdelen kræver et registreret A-tryk på den kanal der vælges. Et A-tryk kan registreres før WPAD-kanalen er klar, og den valgte kanal vises under ventetiden. Hvis den aktive controller afbrydes, pauses simulationen og en genforbindelsesskærm kræver et nyt A-tryk. Retningsknapperne bevæger spilleren, A angriber, PLUS genstarter efter sejr eller tab, MINUS frigiver og genindlæser banen, og HOME afslutter når intet IOS-kald er aktivt. Der er ingen blinde inddataordrer under sort skærm.

## Måling og diagnostik

`MotorMeasurement` har faste pladser til 6.000 arbejdstidsprøver og 6.000 billedintervalprøver. Arbejdstiden starter før controllerlæsning og simulation og slutter efter GX-kopiering, men før ventetid på vertikal synkronisering. Intervallerne måles mellem starttidspunkterne for billederne som i stopportmetoden. Ved 6.000 arbejdstidsprøver beregnes nærmeste-rang p95 og p99, maksimum og andelen af intervaller på mindst 40 ms. Beregningen sorterer de registrerede prøver og allokerer ikke under spillet.

MEM1 og MEM2 aflæses efter indlæsning og efter hvert målt billede. Brugerfladen viser startværdier og minimumsværdier i byte. Det er diagnostik for enkeltspillercheckpoint’et og ikke i sig selv bevis for ti frigivelsescykler, arenaens fulde højvandsmærke eller overholdelse af alle kontraktbudgetter.

Venting på disc viser ikke længere en ny HUD- og GX-præsentation for hvert ventende billede. En timeout viser fejltilstanden én gang, mens det asynkrone IOS-kald afsluttes. Indlæsningstiden aflæses ved `last_present_time` efter det første interaktive billede. Tre separate kolde starter, maksimum af tre varme genindlæsninger og maksimum af tre frigivelser skal stadig registreres på den fysiske Wii før en kontraktvurdering.

## Artefakter

Følgende filer ligger i `reaktorvagt/artefakter/`:

```text
7d23e1db19af4c978eabfbf4fb5d89f63d5a3f7ae151e18a5530e2903864fd5c  reaktorvagt.dol
c0e5fe33fb62f8c7300e2aa7ccae694fc9514fb81596fb98ae45320dc7e287db  reaktorvagt [GRFP03].wbfs
2b15aa54cc19f9d129be52d499edba91b03673d92309ec91c9f987809be2316d  libreaktorvagt_core.a
```

Artefaktcommit for alle tre filer er `05d10092e5a2a2596870fc1feb0b063e38cef86c`.

DOL fylder 379.680 byte, WBFS fylder 8 MiB og det debugstrippede kernearkiv fylder 21.056 byte. DiscID er `GRFP03`, titlen er `reaktorvagt`, regionen er `EUROPE`, IOS er 53 og `common_key_index` er 0. FST indeholder præcist `reaktorvagt/level.bin`, `reaktorvagt/graphics.bin` og `reaktorvagt/audio.bin`.

Bygningen køres med:

```bash
./scripts/byg_reaktorvagt.sh
```

Scriptet bygger den fælles fastlåste værktøjskæde først, hvis den mangler. Det kontrollerer to datagenereringer, WIT-pakken, FST-indholdet, DOL-startpunktet, IOSmetadata og common key. Kernearkivet bygges med deterministisk `ar`-tilstand efter debugstripning af objektkopier og indeholder nu også controllervalg og målemodulet. To fulde bygninger efter rettelserne var byteidentiske for DOL, WBFS og kernearkiv. Den tidligere kontrol på tværs af absolutte byggestier tilhører den forrige artefakt og er ikke gentaget for dette checkpoint.

## Destinationsforberedelse

Et separat, udtrykkeligt kald kan forberede USB-lageret med:

```bash
python3 scripts/reaktorvagt_destination.py forbered --usb-sti "/sti/til/USB"
```

Scriptet henter WBFS fra raw.githubusercontent.com med det fulde artefaktcommit, kontrollerer SHA256 før og efter kopiering og skriver atomart til `wbfs/reaktorvagt [GRFP03].wbfs`. En afvigende eksisterende fil afvises. `--opdater` flytter den først til en unik `kontrol-backup-`-mappe og forsøger gendannelse hvis erstatningen fejler. Scriptet starter ikke Wii og bestiller ingen manuelle tests.

Destinationsscriptet er opdateret til artefaktcommit `05d10092e5a2a2596870fc1feb0b063e38cef86c` og WBFS SHA256 `c0e5fe33fb62f8c7300e2aa7ccae694fc9514fb81596fb98ae45320dc7e287db`. Den tidligere rawdownloadkontrol tilhørte den forrige artefakt. Den nye fastlåste URL er downloadkontrolleret efter publicering til en midlertidig mappe med bekræftet WBFS SHA256 `c0e5fe33fb62f8c7300e2aa7ccae694fc9514fb81596fb98ae45320dc7e287db`. Den fysiske USB og Wii er ikke ændret.

## Verifikation

Kør de portable kontroller med:

```bash
python3 scripts/test_reaktorvagt.py
```

Testprogrammet kompilerer med strenge C99-advarsler og kontrollerer klokke og indhentningsloft, kollision og platformhøjde, interpolation, gyldige og korrupte data, blokerede startpositioner, kamp og angrebscooldown, frontsektor, siglinje, inddata ved nul og to skridt, controllervalg med forsinket kanal, kontrolpunkt og genstart, fjendeadfærd, percentileberegning samt determinisme. Det kontrollerer også Wii-koblingen, RGB8-formatet, de tre discstier, hændelseslyd, genforbindelse, målekald og det deterministiske arkivscript. Generatorens output sammenlignes to gange, og ugyldige regler og startpositioner skal afvises. Seks destinationstilfælde kontrollerer kopiering, gentagelse, hashafvisning, backup og commit-pin.

Følgende kontroller er kørt med bestået resultat efter rettelserne:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_reaktorvagt.py
PYTHONDONTWRITEBYTECODE=1 CC='cc -fsanitize=address,undefined -fno-omit-frame-pointer' python3 scripts/test_reaktorvagt.py
GRAFIK_PACKAGE_ARCHIVE=1 ./scripts/byg_reaktorvagt.sh
```

Workflowen kører scriptet som et separat trin efter stopporttestene og bygger derefter begge Wiiartefaktpakker i det digestfastlåste devkitPPC-image. [CI-kørsel 53127877811](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/actions/runs/53127877811) bestod alle trin for commit `354577f271ab653d6a7bf2aa5eb65488aafe2d18`. Kompilering, hashkontrol og værtstests er ikke en fysisk prototypebeståelse. Der er ikke registreret nogen Wii-kørsel, subjektiv spilbarhedsvurdering eller destinationsmåling for `GRFP03`.

## Næste afgrænsede trin

1. Efter et separat udtrykkeligt destinationsvalg skal den fysiske enkeltspiller startes fra den kontrollerede WBFS. A-baseret tildeling, bevægelse, kamp med siglinje, fjendeadfærd, hændelseslyd, controllerafbrydelse og genforbindelse, kontrolpunkt, sejr, tab og genindlæsning med MINUS skal observeres.
2. Registrer de viste arbejdstids- og intervaldata samt MEM1 og MEM2 på Wii. Gennemfør de separate målinger i tre serier for kold start, varm genindlæsning og frigivelse samt ti frigivelsescykler før en kontraktvurdering.
3. Bevar kernearkivets SHA256 og ændringsoversigt til den senere genbrugstest med prototype B. Samarbejdsudvidelsen og indholdsudvidelsen åbnes ikke af dette checkpoint.
