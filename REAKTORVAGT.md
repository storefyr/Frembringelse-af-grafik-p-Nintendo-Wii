# Reaktorvagt

## Aktuel status

Prototype A er åbnet efter stopportbeslutningen. Det første kodecheckpoint etablerer en portabel spilkerne og et deterministisk dataformat. Wii-frontend, GX-gengivelse, lydåbning, fysisk indlæsning og destinationsvalidering er endnu ikke implementeret eller bestået. Dette dokument beskriver derfor et delresultat og ikke en færdig prototypeport.

## Opdeling

- `motor/motor.c` og `motor/motor.h` indeholder generelle faste simuleringsskridt på 20 ms, højest to indhentningsskridt pr. fremvisning, interpolation, banegeometri, kollision og fælles matematiske typer. Modulet kender ikke banenavne, fjendetyper eller puslespil.
- `reaktorvagt/source/game.c` og `game.h` indeholder spilmodulets spillerbevægelse, nærkamp, helbred, fjendens patrulje-, forfølgelses- og angrebsfaser, kontrolpunkt, genstart samt tydelige vinder- og tabtilstande.
- `reaktorvagt/source/content.c` og `content.h` validerer binære bane- og regeldata. Ugyldige størrelser, magiske værdier, koordinater og regler afvises før spiltilstanden oprettes.
- `reaktorvagt/data/` indeholder den kompakte bane, justerbare regler, grafikbeskrivelser og original deterministisk lyd.
- `scripts/pak_reaktorvagt_data.py` frembringer `level.bin`, `graphics.bin` og `audio.bin` med standardbiblioteket i Python. To genereringer skal være byteidentiske.

Den eksisterende stopport under `program/` er ikke ændret. De kommende Wii-filer skal genbruge de portable moduler og de allerede kontrollerede kamera-, data- og FST-grænseflader i stedet for at kopiere stopportens måleforløb.

## Dataformat

`level.bin` bruger magisk værdi `RAK1`, version 1 og bigendian-felter. Headeren er 144 byte og indeholder bounds, kameraoffset, spillerens startposition, fjendens startposition, kontrolpunkt og regler. Hver obstacle fylder 28 byte. Den aktuelle bane har ni obstacles og fylder derfor 396 byte.

Reglerne angiver bevægelseshastigheder, radier, angrebsafstande, helbred og tællere for angreb. De ligger i `rules.txt`, så justering ikke kræver ændring af simuleringskoden. Grafik og lyd genbruger de eksisterende deterministiske `SPG1`- og `SPA1`-formater.

## Simulering og spilforløb

`reaktorvagt_game_advance()` omsætter forløben tid til faste skridt gennem `MotorClock`. Overskydende tid ud over to skridt forkastes i stedet for at skabe en uendelig indhentningsløkke. Rendering skal interpolere mellem `previous` og `position` med `motor_clock_alpha()`.

Spilleren bevæger sig med retningsinput og angriber med en kantudløst angrebsimpuls. Fjenden skifter mellem patrulje, forfølgelse og en optakt efterfulgt af angreb. Et kontrolpunkt aktiveres ved nærhed, genopfylder spillerens helbred og bruges ved genstart. Nul fjendehelbred giver vinder tilstand; nul spillerhelbred giver tabtilstand. Genstart er udtrykkelig og ændrer ikke de numeriske kontraktbudgetter.

## Verifikation

Kør de portable kontroller med:

```bash
python3 scripts/test_reaktorvagt.py
```

Testprogrammet kompilerer med strenge C99-advarsler og kontrollerer klokke og indhentningsloft, kollision og platformhøjde, interpolation, gyldige og korrupte data, kamp og angrebscooldown, kontrolpunkt og genstart, fjendeadfærd samt determinisme. Generatorens output sammenlignes to gange, og ugyldige regler skal afvises.

Workflowen kører samme script som et separat trin efter stopporttestene. Sanitizere kan køres med:

```bash
CC='cc -fsanitize=address,undefined -fno-omit-frame-pointer' python3 scripts/test_reaktorvagt.py
```

Der er endnu ikke registreret et deterministisk PPCkernearkiv, en ReaktorvagtDOL eller en ReaktorvagtWBFS. Ingen kompilering eller værtstest må præsenteres som en bestået fysisk prototypeport.

## Næste afgrænsede trin

1. Byg en separat Wii-frontend med én aktiv spiller, synlig controllertildeling, GX i ét visningsområde, kamera opfølgning, animation, lyd og ASCIIbrugerflade.
2. Indlæs og frigiv bane, grafik og lyd gennem den bekræftede disc- og FST-kæde. Genindlæsning skal kunne gentages uden at ændre stopportartefakten.
3. Registrer det deterministiske statiske kernearkiv og dets SHA256 før prototype B.
4. Mål ydeevne og gennemfør fysisk enkeltspilervalidering før samarbejdsudvidelsen åbnes.
