# Reaktorvagt

## Aktuel status

Prototype A er åbnet efter stopportbeslutningen. Den portable spilkerne og en separat Wii programdel er implementeret og kompileret med devkitPPC og libogc 3.0.4. DOL, WBFS og det statiske PPCkernearkiv er bygget og valideret automatisk. Den seneste fysiske afprøvning meldte alt OK bortset fra en konstant lydsum. Kontrolpunktsheling virkede. HUD’en viste `LYD: KLAR  AKTIVE 4/12  BAGGRUND MIN 4`, hvilket svarede til de fire uendeligt loopede baggrundstoner. PLUS genstarter fint, og de blå flader er identificeret som spillebanen.

Det aktuelle checkpoint fjerner de fire kontinuerlige baggrundsloops. Stemme 0–3 startes ikke, mens otte effektstemmer på stemme 4–11 kun afspilles ved spilhændelser. `AKTIVE 0/12` er derfor normalt i hvile, og `EFFEKTER 8` viser det maksimale antal samtidige effektstemmer. Portable tests, sanitizere, stopporttests, devkitPPC-kompilering og to byteidentiske pakkebygninger er bestået. En statisk regression forhindrer genindførelse af `ASND_SetInfiniteVoice` i Reaktorvagt. Den nye artefakt skal fysisk bekræfte stilhed i hvile og hørbare hændelseslyde. Prototypeporten er fortsat ikke bestået, og ekstern eksport af rå måleprøver mangler stadig.

## Registreret sejrsobservation

Det uploadede billede `_DSF7419.JPG` fylder 1.601.811 byte og har SHA256 `4e2fba3566605ad1ae179d4a8810112437e0cfabc7d152d3e49b7d3690e8f328`. Det viser `HELBRED 4`, `FJENDE 0`, `TICK 3049`, `BILLEDER 3106`, `KOLD 239 MS`, `MEM1 MIN/START 22888384 B`, `MEM2 MIN/START 54302592 B`, `MAALING 3106/6000 BILLEDER` og teksten `REAKTOREN ER SIKRET - PLUS: GENSTART`. Samtidig ses blå flader og `FJENDE: FORFOELGER`. Billedet er ét fotografi, ikke en videosekvens eller et SHA256-bevis for den kørende WBFS. Den distribuerede pakke havde WBFS SHA256 `c55c8832f5ed54080b3f409988ef8332189afb0b84b86b275db836a4db9495f0`; identiteten af den fysisk kørende fil er ikke uafhængigt bekræftet af fotografiet. Den nonstokastiske instans har senere identificeret de blå flader som spillebanen og bekræftet, at PLUS genstarter fint.

En portabel reproduktion før terminalrettelsen viste, at fem yderligere billeder efter sejr ændrede `TICK` fra 1 til 6 og lod `player_attack_steps` forblive 5 med `attack_strength = 0.833333`. Efter rettelsen er tilsvarende værdier `TICK = 1`, `player_attack_steps = 0` og `attack_strength = 0`. Dette dokumenterer tilstandsfejlen, men beviser ikke en fysisk årsag til den oprindelige rapport. Sejr er en tilsigtet pause med udtrykkelig PLUS-genstart, ikke i sig selv en dokumenteret frysning.

Stopportkilden under `program/` og stopportartefakterne under `artefakter/` er ikke ændret af prototypesporet.

## Registreret afprøvning af kontrolpunkt og baggrundslyd

Den tidligere kode kunne kun genopfylde helbred ved kontrolpunktets første aktivering. Den kantudløste rettelse blev efterfølgende fysisk afprøvet, og den nonstokastiske instans meldte derefter alt OK bortset fra lyden. Kontrolpunktsheling er dermed destinationsbekræftet og skal ikke genbestilles. Den resterende observation var en konstant summen med `LYD: KLAR`, fire aktive stemmer og `BAGGRUND MIN 4`. De fire aktive stemmer svarede til kildens fire `ASND_SetInfiniteVoice`-kald og forklarer den kontinuerlige lyd.

Det historiske billede `_DSF7423.JPG` viser blandt andet `HELBRED 4`, `FJENDE 0`, `TICK 706`, `FJENDE: BESEJRET`, `KONTROLPUNKT: IKKE AKTIV`, `BILLEDER 1473`, `KOLD 239 MS`, `MEM1 MIN 22888096 B` og `MEM2 MIN 54302592 B`. Billedet er diagnostik og hverken et identitetsbevis for WBFS eller en fuld måleserie. Den senere fysiske rapport om kontrolpunkt og summen er det gældende funktionsgrundlag.

## Opdeling

- `motor/motor.c` og `motor/motor.h` indeholder generelle faste simuleringsskridt på 20 ms, højest to indhentningsskridt pr. fremvisning, interpolation, banegeometri, kollision, siglinje med valgfri kropsradius og fælles matematiske typer.
- `motor/navigation.c` og `navigation.h` indeholder deterministisk rutefinding med en synlighedsgraf på højst 66 punkter. Direkte frie linjer bruges først, og ellers anvendes hjørner rundt om obstacles udvidet med kropsradius. Der allokeres ikke under beregningen.
- `motor/controller_selection.c` og `controller_selection.h` holder den portable tilstandsmodel for A-baseret kanalvalg, herunder et A-tryk der registreres før kanalen er klar.
- `motor/measurement.c` og `measurement.h` indeholder faste pladser til 6.000 arbejdstids- og intervalprøver, et separat indeksarray til percentileberegning, FNV-1a-identiteter og faste treserier for varm genindlæsning og frigivelse.
- `reaktorvagt/source/game.c` og `game.h` indeholder spillerbevægelse, nærkamp, helbred, fjendens patrulje-, forfølgelses- og angrebsfaser, cachede navigationsmål, kontrolpunkt, genstart samt sejr- og tabtilstande. Inddatakanter gemmes til næste faste skridt og bruges kun én gang. Sejr- og tabtilstande fryser klokken, nulstiller angrebstimeren og accepterer kun PLUS som ny handling.
- `reaktorvagt/source/content.c` og `content.h` validerer binære bane- og regeldata. Ugyldige størrelser, magiske værdier, koordinater, regelgrænser og blokerede startpositioner afvises før spiltilstanden oprettes.
- `reaktorvagt/source/main.c` indeholder Wii programdelen med A-baseret controllertildeling, synlig pause ved afbrydelse, direkte asynkron discadgang, FST-opslag, ASND, GX, kameraadapter, hændelseslyd, animation og ASCIIbrugerflade. HUD’en viser kontrolpunktsinstruks samt ASNDs pause- og stemmestatus gennem `ASND_Is_Paused()` og `ASND_StatusVoice()`.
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

Et kontrolpunkt aktiveres ved nærhed og fri siglinje og bruges ved genstart. Første aktivering udløser en hændelse også ved fuldt helbred. Ved hver senere ny indgang genopfyldes et skadet helbred til regelværdien og udløser én hændelse. Fortsat ophold inde i radius genopfylder ikke gentagne gange og udløser ikke nye hændelser. Spilleren skal derfor forlade og gå ind i kontrolpunktet igen efter skade; denne instruks vises i HUD’en. Nul fjendehelbred giver sejrstilstand; nul spillerhelbred giver tabtilstand. I begge terminaltilstande standses yderligere faste skridt, klokken fryses, angrebstimeren nulstilles, og andre impulser end PLUS ignoreres. Den døde fjende vises som `BESEJRET` og udelades fra gengivelsen, så vertexantallet og de faktisk udsendte kuber stemmer overens. Genstart er udtrykkelig og ændrer ikke de numeriske kontraktbudgetter. Spillets hændelser afspilles på otte separate ASND-effektstemmer. Der er ingen kontinuerlig baggrundsafspilning.

Wii programdelen kræver et registreret A-tryk på den kanal der vælges. Et A-tryk kan registreres før WPAD-kanalen er klar, og den valgte kanal vises under ventetiden. Hvis den aktive controller afbrydes, pauses simulationen, lagrede inddataimpulser nulstilles, og en genforbindelsesskærm kræver et nyt A-tryk. Impulser nulstilles også ved selve genoptagelsen. Retningsknapperne bevæger spilleren, A angriber, PLUS genstarter efter sejr eller tab, MINUS frigiver og genindlæser banen, og HOME afslutter når intet IOS-kald er aktivt. Der er ingen blinde inddataordrer under sort skærm.

Lydfilen er kontrolleret som `SPA1` version 1 med 48.000 Hz, 16 stemmer og 4.800 bigendian prøver på 16 bit pr. stemme. Alle 16 stemmer har ikke-nulprøver, og testscriptet kontrollerer dette automatisk. Den fysiske observation med fire aktive stemmer og konstant summen lokaliserede problemet til de fire uendeligt loopede baggrundstoner. Det aktuelle checkpoint starter ikke stemme 0–3 og bruger kun stemme 4–11 til korte hændelseslyde med styrke 255. `ASND_SetVoice` flusher den relevante prøvebuffer ved hver effekt. HUD-linjen viser `LYD`, aktive stemmer ud af 12 og `EFFEKTER 8`. Nul aktive stemmer er normal hviletilstand; flere end otte aktive stemmer markeres som fejl. Statuskontrollen aflæser ASND-flag og beviser ikke i sig selv hørbar lyd på TV’et. Den nye pakke skal derfor bedømmes med både stilhed i hvile og fysisk lytning efter en hændelse.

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
3860ff6e42211b57abe4ce5804a5b6148aa9df9082944145929e8c75f6191c5f  reaktorvagt.dol
4036de9a5710f20e714e6609ecb803efbcdb8f58d21208d9d30b26adc0b414ef  reaktorvagt [GRFP03].wbfs
bc88c45d0a4cebecd8e089f3b9372a378a20afebb2eb6e22507bc0b0774c3e1f  libreaktorvagt_core.a
```

Artefaktcommit for alle tre filer er `1c053da9f2819b105550ce1f7b53a0e869a1fa9f`.

DOL fylder 384.384 byte, WBFS fylder 8 MiB og det debugstrippede kernearkiv fylder 28.180 byte. DiscID er `GRFP03`, titlen er `reaktorvagt`, regionen er `EUROPE`, IOS er 53 og `common_key_index` er 0. FST indeholder præcist `reaktorvagt/level.bin`, `reaktorvagt/graphics.bin` og `reaktorvagt/audio.bin`.

Den umiddelbart foregående pakke fra commit `892a6e105c0693a3b91d7648b0a578491ba3045d` bevares som historik med DOL SHA256 `558653434d6616a1de76a59297213f74cd1ebbc3cc300194f819ce9ca32ee632`, WBFS SHA256 `0b3a5c74e644ce55e6ae4e26a62fdb7692bd2fe47017e7df5a5d0ea80f56796b` og kernearkiv SHA256 `bc88c45d0a4cebecd8e089f3b9372a378a20afebb2eb6e22507bc0b0774c3e1f`. Dens DOL fyldte 385.312 byte. Den fysiske afprøvning bekræftede kontrolpunktsheling, men de fire loopede baggrundsstemmer gav konstant summen.

Den ældre pakke fra commit `7b655ff5d2b266475e1a2bfbf3a8bb9386c28aef` bevares som historik med DOL SHA256 `0b65a2491fe9a6abb0ed268ebd26e5a7dd87a62cbecd5de7a0ebce2558418395`, WBFS SHA256 `c555bc70b0cec736846f36537f51c73e41712cff5857f3bcdd8dc502bb43d71c` og kernearkiv SHA256 `81e8411667a66d3ff99da09f68bd3490b5d3fc178ccb8dbfc8b62efc31581dbd`. Dens DOL fyldte 384.544 byte og kernearkivet 28.168 byte.

Den foregående pakke fra commit `f83b2628550e6eead4a7c0be6742c3ae69f9e1c7` bevares som historik med DOL SHA256 `d1dfba32f8f5641b18a3d9f4a71276353b064bc20f8c42d52062ed71c97dbead`, WBFS SHA256 `c55c8832f5ed54080b3f409988ef8332189afb0b84b86b275db836a4db9495f0` og kernearkiv SHA256 `52c8e96ec050c148306a9c6b53bd6011ba4790d5a25530557dd4537c1f122a01`. Dens DOL fyldte 384.256 byte og kernearkivet 27.976 byte.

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

Destinationsscriptet er opdateret til artefaktcommit `1c053da9f2819b105550ce1f7b53a0e869a1fa9f` og WBFS SHA256 `4036de9a5710f20e714e6609ecb803efbcdb8f58d21208d9d30b26adc0b414ef`. Den fastlåste rawURL er downloadkontrolleret efter publicering til en midlertidig mappe med samme bekræftede WBFS SHA256. Tidligere rawdownloadkontroller tilhører tidligere artefakter. Sandkassen har ikke ændret den fysiske USB eller Wii. Den nye fil skal installeres gennem det opdaterede script før en ny fysisk observation. En afvigende eksisterende WBFS kræver et udtrykkeligt opdateringsvalg med `--opdater`, som bevarer den foregående fil i en unik backupmappe.

## Verifikation

Kør de portable kontroller med:

```bash
python3 scripts/test_reaktorvagt.py
```

Testprogrammet kompilerer med strenge C99-advarsler og kontrollerer klokke og indhentningsloft, kollision og platformhøjde, interpolation, gyldige og korrupte data, blokerede startpositioner, ekstreme regelværdier, kamp og angrebscooldown, frontsektor, siglinje, inddata ved nul og to skridt, impulsnulstilling, controllervalg med forsinket kanal, kontrolpunkt bag væg, navigation rundt om en væg, navigation på den aktuelle bane, fjendeadfærd samt determinisme. Kontrolpunktsregressionen kontrollerer første aktivering, at skade ikke genopfyldes under fortsat ophold, genopfyldning ved ny indgang efter at have forladt radius, én hændelse pr. genopfyldning og genstart på et aktivt kontrolpunkt uden en falsk ny hændelse. Sejrsregressionen kontrollerer frosset klokke, nul angrebsstyrke, ignorerede angrebsimpulser og bevaret PLUS-genstart. Statiske kontroller beskytter desuden at den døde fjende både udelades fra vertexantallet og fra de udsendte kuber.

Måletests kontrollerer usorterede percentilinddata, uændret rå rækkefølge, en kendt FNV-1a-vektor, intervalgrænsen 60/5.999, manglende intervaller og at en fjerde værdi ikke ændrer en treserie. Statiske kontroller beskytter placeringen af tidspunkterne for kold og varm indlæsning samt Wii-kobling, RGB8-format, discstier, hændelseslyd, ASND-status, fravær af uendelige baggrundsloops, kontrolpunktsinstruks, genforbindelse og kernearkivets moduler. Seks destinationstilfælde kontrollerer kopiering, gentagelse, hashafvisning, backup og commit-pin.

Følgende kontroller er kørt med bestået resultat efter rettelserne:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_reaktorvagt.py
PYTHONDONTWRITEBYTECODE=1 CC='cc -fsanitize=address,undefined -fno-omit-frame-pointer' python3 scripts/test_reaktorvagt.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_stopport.py
GRAFIK_PACKAGE_ARCHIVE=1 ./scripts/byg_reaktorvagt.sh
```

DevkitPPC-kompilering og to fulde pakkebygninger er også bestået. Workflowen kører scriptet som et separat trin efter stopporttestene og bygger derefter begge Wiiartefaktpakker i det digestfastlåste devkitPPC-image. [CI-kørsel 53138803970](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/actions/runs/53138803970) tilhører den foregående pinkommit `9ae41a85668ba1aa2cb7222966f6bfa6a34bfe98` og er ikke kontrol af den nye pakke. Kompilering, hashkontrol og portable tests er ikke en fysisk prototypebeståelse. Den seneste fysiske rapport bekræftede kontrolpunktsheling og lokaliserede den resterende summen til fire baggrundsloops. Den nye artefakt har endnu ingen registreret fysisk gentest, og prototype A er derfor ikke registreret som bestået.

## Næste afgrænsede trin

1. Den nye WBFS skal installeres gennem det opdaterede destinationsscript og startes på Wii. Den afgrænsede gentest skal kun kontrollere lyden: Der skal være stilhed i hvile, `LYD` skal vise `KLAR` og normalt `AKTIVE 0/12`, og tryk på A samt andre spilhændelser skal give korte hørbare effekter. Kontrolpunktsheling, sejr, PLUS-genstart og spillebanens blå flader skal ikke genundersøges.
2. Først når de funktionelle forløb er bekræftet, registreres tider for kold indlæsning, varm genindlæsning og frigivelse samt MEM1 og MEM2 på Wii. Gennemfør derefter tre separate kolde starter, de viste treserier og ti frigivelsescykler før en kontraktvurdering. Den aktuelle rettelse bestiller ikke disse fulde serier endnu.
3. Etablér en kontrolleret metode til eksport af de rå arbejdstids- og intervalprøver før de fulde måleserier. FNV-identiteterne alene er ikke tilstrækkelige som rådataarkiv.
4. Bevar kernearkivets SHA256 og ændringsoversigt til den senere genbrugstest med prototype B. Samarbejdsudvidelsen, prototype B og indholdsudvidelsen åbnes ikke af dette checkpoint.
