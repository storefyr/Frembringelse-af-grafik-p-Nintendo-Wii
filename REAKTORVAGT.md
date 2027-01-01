# Reaktorvagt

## Aktuel status

Prototype A er åbnet efter stopportbeslutningen. Den portable spilkerne og en separat Wii programdel er nu implementeret og kompileret med devkitPPC og libogc 3.0.4. DOL, WBFS og det statiske PPCkernearkiv er bygget og valideret automatisk. Den fysiske Wii har ikke kørt denne artefakt, og prototypeporten er derfor ikke bestået.

Stopportkilden under `program/` og stopportartefakterne under `artefakter/` er ikke ændret af prototypesporet.

## Opdeling

- `motor/motor.c` og `motor/motor.h` indeholder generelle faste simuleringsskridt på 20 ms, højest to indhentningsskridt pr. fremvisning, interpolation, banegeometri, kollision og fælles matematiske typer. Modulet kender ikke banenavne, fjendetyper eller puslespil.
- `reaktorvagt/source/game.c` og `game.h` indeholder spilmodulets spillerbevægelse, nærkamp, helbred, fjendens patrulje-, forfølgelses- og angrebsfaser, kontrolpunkt, genstart samt sejr- og tabtilstande.
- `reaktorvagt/source/content.c` og `content.h` validerer binære bane- og regeldata. Ugyldige størrelser, magiske værdier, koordinater og regler afvises før spiltilstanden oprettes.
- `reaktorvagt/source/main.c` indeholder Wii programdelen med synlig controllertildeling, direkte asynkron discadgang, FST-opslag, ASND, GX, kameraadapter, animation og ASCIIbrugerflade.
- `reaktorvagt/data/` indeholder den kompakte bane, justerbare regler, grafikbeskrivelser og original deterministisk lyd.
- `scripts/pak_reaktorvagt_data.py` frembringer `level.bin`, `graphics.bin` og `audio.bin` med standardbiblioteket i Python. To genereringer skal være byteidentiske.

Programmet genbruger de eksisterende kamera-, grafik-, lyd- og FST-moduler. Den afviste `DI_Init`-vej og det gamle RGBA8-format er ikke genindført. GX bruger `GX_CLR_RGB` og `GX_RGB8` til `GX_Color3u8`.

## Dataformat

`level.bin` bruger magisk værdi `RAK1`, version 1 og big endian felter. Headeren er 144 byte og indeholder banens afgrænsning, kameraoffset, spillerens startposition, fjendens startposition, kontrolpunkt og regler. Hver `obstacle` fylder 28 byte. Den aktuelle bane har ni obstacles og fylder derfor 396 byte.

Reglerne angiver bevægelseshastigheder, radier, angrebsafstande, helbred og tællere for angreb. De ligger i `rules.txt`, så justering ikke kræver ændring af simuleringskoden. Grafik og lyd genbruger de eksisterende deterministiske `SPG1`- og `SPA1`-formater.

## Simulering og spilforløb

`reaktorvagt_game_advance()` omsætter forløben tid til faste skridt gennem `MotorClock`. Overskydende tid ud over to skridt forkastes i stedet for at skabe en uendelig indhentningsløkke. Gengivelsen interpolerer mellem `previous` og `position` med `motor_clock_alpha()`.

Spilleren bevæger sig med retningsinddata og angriber med en kantudløst angrebsimpuls. Fjenden skifter mellem patrulje, forfølgelse og en optakt efterfulgt af angreb. Et kontrolpunkt aktiveres ved nærhed, genopfylder spillerens helbred og bruges ved genstart. Nul fjendehelbred giver sejrstilstand; nul spillerhelbred giver tabtilstand. Genstart er udtrykkelig og ændrer ikke de numeriske kontraktbudgetter.

Wii programdelen vælger den første klare WPAD-kanal efter et synligt handlingssignal. Retningsknapperne bevæger spilleren, A angriber, PLUS genstarter efter sejr eller tab, MINUS frigiver og genindlæser banen, og HOME afslutter når intet IOS-kald er aktivt. Der er ingen blinde inddataordrer under sort skærm.

## Artefakter

Følgende filer ligger i `reaktorvagt/artefakter/`:

```text
d0e8d263a2bb4a201efdc1139aa4ea782f4e4c00954868ebe5eec8b29f1cfb50  reaktorvagt.dol
c40baa64c544894c84535a278982a794d01a59a03334fd09af7acc7fc29742f9  reaktorvagt [GRFP03].wbfs
fb53814a384ebecca4e88a743954f1782b34cdd86b3bc5b2076e987686cdf1fc  libreaktorvagt_core.a
```

Artefaktcommit for alle tre filer er `981857092de5083e9502f4818ea6ae4fe2e139bb`.

DOL fylder 373.664 byte, WBFS fylder 8 MiB og det debugstrippede kernearkiv fylder 14.706 byte. DiscID er `GRFP03`, titlen er `reaktorvagt`, regionen er `EUROPE`, IOS er 53 og `common_key_index` er 0. FST indeholder præcist `reaktorvagt/level.bin`, `reaktorvagt/graphics.bin` og `reaktorvagt/audio.bin`.

Bygningen køres med:

```bash
./scripts/byg_reaktorvagt.sh
```

Scriptet bygger den fælles fastlåste værktøjskæde først, hvis den mangler. Det kontrollerer to datagenereringer, WIT-pakken, FST-indholdet, DOL-startpunktet, IOSmetadata og common key. Kernearkivet bygges med deterministisk `ar`-tilstand efter debugstripning af objektkopier. To fulde bygninger var byteidentiske for DOL, WBFS og kernearkiv. En separat kontrol på tværs af to forskellige absolutte byggestier gav byteidentisk DOL, WBFS og kernearkiv.

## Destinationsforberedelse

Et separat, udtrykkeligt kald kan forberede USB-lageret med:

```bash
python3 scripts/reaktorvagt_destination.py forbered --usb-sti "/sti/til/USB"
```

Scriptet henter WBFS fra raw.githubusercontent.com med det fulde artefaktcommit, kontrollerer SHA256 før og efter kopiering og skriver atomart til `wbfs/reaktorvagt [GRFP03].wbfs`. En afvigende eksisterende fil afvises. `--opdater` flytter den først til en unik `kontrol-backup-`-mappe og forsøger gendannelse hvis erstatningen fejler. Scriptet starter ikke Wii og bestiller ingen manuelle tests.

Standarddownloadet er kørt til en midlertidig mappe med bekræftet WBFS SHA256 `c40baa64c544894c84535a278982a794d01a59a03334fd09af7acc7fc29742f9`. Den fysiske USB og Wii er ikke ændret.

## Verifikation

Kør de portable kontroller med:

```bash
python3 scripts/test_reaktorvagt.py
```

Testprogrammet kompilerer med strenge C99-advarsler og kontrollerer klokke og indhentningsloft, kollision og platformhøjde, interpolation, gyldige og korrupte data, kamp og angrebscooldown, kontrolpunkt og genstart, fjendeadfærd samt determinisme. Det kontrollerer også Wii-koblingen, RGB8-formatet, de tre discstier og det deterministiske arkivscript. Generatorens output sammenlignes to gange, og ugyldige regler skal afvises. Seks destinationstilfælde kontrollerer kopiering, gentagelse, hashafvisning, backup og commit-pin.

Workflowen kører scriptet som et separat trin efter stopporttestene og bygger derefter begge Wiiartefaktpakker i det digestfastlåste devkitPPC-image. Sanitizere kan køres med:

```bash
CC='cc -fsanitize=address,undefined -fno-omit-frame-pointer' python3 scripts/test_reaktorvagt.py
```

Kompilering, hashkontrol og værtstests er ikke en fysisk prototypebeståelse. Der er ikke registreret nogen Wii-kørsel, subjektiv spilbarhedsvurdering eller destinationsmåling for `GRFP03`.

## Næste afgrænsede trin

1. Efter et separat udtrykkeligt destinationsvalg skal den fysiske enkeltspiller startes fra den kontrollerede WBFS. Synlig tildeling, bevægelse, kamp, fjendeadfærd, kontrolpunkt, sejr, tab og MINUS genindlæsning skal observeres.
2. Mål ydeevne, indlæsning, frigivelse og hukommelsesstabilitet på Wii. Registrer eventuelle fejl før samarbejdsudvidelsen åbnes.
3. Bevar kernearkivets SHA256 og ændringsoversigt til den senere genbrugstest med prototype B.
