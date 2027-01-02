# Reaktorvagt

## Aktuel status

Prototype A er åbnet efter stopportbeslutningen. Den portable spilkerne og en separat Wii programdel er implementeret og kompileret med devkitPPC og libogc 3.0.4. DOL, WBFS og det statiske PPCkernearkiv er bygget og valideret automatisk. Efter installation af WBFS SHA256 `4036de9a5710f20e714e6609ecb803efbcdb8f58d21208d9d30b26adc0b414ef` rapporterede den nonstokastiske instans: ”Afprøvning: Al lyd OK”. Den foregående afprøvning havde allerede bekræftet kontrolpunktsheling. Begge funktioner er dermed fysisk accepteret. PLUS genstarter fint, og de blå flader er identificeret som spillebanen.

Det aktuelle checkpoint fjerner de fire kontinuerlige baggrundsloops. Stemme 0–3 startes ikke, mens otte effektstemmer på stemme 4–11 kun afspilles ved spilhændelser. `AKTIVE 0/12` er normal hviletilstand, og `EFFEKTER 8` viser det maksimale antal samtidige effektstemmer. Portable tests, sanitizere, stopporttests og devkitPPC-kompilering er bestået. En statisk regression forhindrer genindførelse af `ASND_SetInfiniteVoice` i Reaktorvagt. Prototypeporten er fortsat ikke fuldt bestået. Den tidligere IOS 58-diagnose viste fejlet `OH0`-åbning, intern Bluetooth-radio `057E:0305` på `OH1` og ingen synlig ekstern masselagringsenhed. Port 1-forsøget var ikke entydigt, fordi loaderen var konfigureret med `USBPort = 0`, og menuforløbet ikke var afklaret; se [GXMENUER.md](GXMENUER.md). Den nye separate IOS 53-diagnostik fra artefaktcommit `5e4d559f8f6336eca958f79d817e534f158a7020` har build-ID `944F24498A156B32` og skal aflæse den klassiske eksterne `OH0`-rute. To bygninger, portable tests, sanitizere og hashkontroller er bestået, og standardartefakten `GRFP03` er byteidentisk med den fysisk accepterede pakke. Serviceforløbet er eksekveret. Computerkontrollen har bekræftet intakt `vfat`-partition, korrekte aktuelle WBFS-hashes og bevaret backup. De nyeste rapporter viser, at HDD-detektion under start mod GX-menu2 timer ud efter cirka 20 sekunder og returnerer til GX-menu1. GX-menu1s Hard Drive Settings viste samtidig FAT32-partitionsdata for 28,9 GB i port 0 uden at bevise montering; se [GXMENUER.md](GXMENUER.md). `Hard Drive Settings` viser `FAT32 (28.9…)`, `USB Port: 0` og `Mount USB at launch: ON`, mens `Loader Settings` viser IOS 249 for både loader og spil. To andre pinde er også rapporteret med opstartsfejl, men det beviser ikke en fælles årsag og udelukker ikke en medvirkende fejl på den aktuelle pind. Tidligere formuleringer om, at **B** returnerede til ”original Wii-menu”, er ikke gældende som fysiske konklusioner efter den rettede menuidentifikation i [GXMENUER.md](GXMENUER.md). Der bestilles ikke nye B-forsøg. Den sjette aflæsning fandt den fulde loaderkandidat med `meta.xml` mærket `r1272` og `GXGlobal.cfg` på `/run/media/cric/disk`. Kandidatens tilhør til den aktive startkæde og dens præcise kildeversion er ikke bevist. Den første [NANDkontrol](NANDKONTROL.md)-version er fysisk afprøvet og gav rå ISFS-resultater `-102` for `UNEO`, IOS 58, 222, 223, 249 og 250 samt `-106` for IOS 224, 245, 246, 247, 248 og 258. Den første version dokumenterede derfor hverken aktiv IOS eller titlernes versioner. Version 1.4 er senere fysisk valideret med 19 indholdsposter for IOS 58 og 26 for IOS 249. Den retter ECDSA-parseren, udvider indholdsgrænsen til 512 og bruger skrivebeskyttede ES-TMD-kald og samler aktiv IOS og revision, `UNEO` og alle elleve IOS-resultater på én side med fejltrinnet `SIZE`, `LAES` eller `PARSE`. Ingen indstilling, port, partition eller loaderfil ændres. Den fysiske [TMDeksport](TMDEKSPORT.md) version 1.0 gennemførte `6/6`, men dens post mærket IOS 58 var reelt IOS 56 v5662. Offlineanalysen identificerede EHCI-modulet som d2x v10 beta52 og understøtter IOS 56-basefamilien; præcis baseversion og USB-funktion er ikke bevist. Version 1.1 med korrekt IOS 58-title-ID er bygget lokalt med 24 tests, men ikke installeret. Der bestilles ingen ny eksport, cIOS-geninstallation eller loaderindstilling. [IOS249Kontrol](IOS249KONTROL.md) er bygget som et separat diagnosticprogram med asynkrone direkte USB-kald og kritiske timeoutskærme, men er ikke installeret eller fysisk kørt. [Priiloader](PRIILOADER.md) er senere registreret med autoboot og returindstillinger som et nyt offline spor; det beviser hverken loaderens startvej eller en NAND-backup. Den offline loaderanalyse er nu registreret i [GXMENUER.md](GXMENUER.md); der bestilles ingen fysisk handling. Der bestilles ingen formatering, systemopdatering, portskift, B-forsøg, fysisk IOS249Kontrol, kontrolpunkts- eller lydtest.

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

Lydfilen er kontrolleret som `SPA1` version 1 med 48.000 Hz, 16 stemmer og 4.800 bigendian prøver på 16 bit pr. stemme. Alle 16 stemmer har ikke-nulprøver, og testscriptet kontrollerer dette automatisk. Den fysiske observation med fire aktive stemmer og konstant summen lokaliserede problemet til de fire uendeligt loopede baggrundstoner. Det aktuelle checkpoint starter ikke stemme 0–3 og bruger kun stemme 4–11 til korte hændelseslyde med styrke 255. `ASND_SetVoice` flusher den relevante prøvebuffer ved hver effekt. HUD-linjen viser `LYD`, aktive stemmer ud af 12 og `EFFEKTER 8`. Nul aktive stemmer er normal hviletilstand; flere end otte aktive stemmer markeres som fejl. Statuskontrollen aflæser ASND-flag og beviser ikke i sig selv hørbar lyd på TV’et. Den efterfølgende fysiske rapport bekræftede al lyd.

## Måling og diagnostik

`MotorMeasurement` har faste pladser til 6.000 arbejdstidsprøver og 6.000 billedintervalprøver. Arbejdstiden starter før controllerlæsning og simulation og slutter efter GX-kopiering, men før ventetid på vertikal synkronisering. Intervallerne måles mellem starttidspunkterne for billederne som i stopportmetoden. Det faktiske antal intervalprøver vises, fordi det første billede ikke har et foregående interval.

Percentiler beregnes med nærmeste rang gennem et separat indeksarray. De rå arbejdstids- og intervalprøver ændres eller sorteres derfor ikke. FNV-1a-identiteter for de to kronologiske serier vises som `FNV W` og `FNV I`. FNV-1a er ikke kryptografisk og er kun en identitetskontrol. Den separate `GRFP04`-diagnostik kan eksportere prøverne som `RVM1` efter den fulde serie. Standardartefakten `GRFP03` har ingen eksport- eller filskrivningskode.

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

## Diagnostisk rådataeksport

Den separate diagnostiske artefakt ligger i `reaktorvagt/artefakter/diagnostik/` og bruger DiscID `GRFP04`, titlen `reaktorvagt-maaling` og IOS 53. Standardartefakten `GRFP03` beholder også IOS 53, men har egen DiscID og ingen eksportkode. Diagnostikkens artefaktcommit er `5e4d559f8f6336eca958f79d817e534f158a7020`, og dens build-ID er `944F24498A156B32`. Build-ID'et er de første 16 hexadecimale tegn i SHA256 for et deterministisk manifest over spil-, motor-, data-, eksport- og byggefiler samt libfatmanifestet.

```text
3c110bbb58e7dd796d2cdd10e8b3661e7c1de54d234e133a17edc11c9ffa2f6b  reaktorvagt-maaling.dol
224e264315c66dd39ad937d1697a4938c4f13da50643bb177fe6f7b69f6578d4  reaktorvagt-maaling [GRFP04].wbfs
bc88c45d0a4cebecd8e089f3b9372a378a20afebb2eb6e22507bc0b0774c3e1f  libreaktorvagt_core.a
```

DOL fylder 482.144 byte, WBFS 8 MiB og kernearkivet 28.180 byte. Kernearkivet er byteidentisk med standardpakkens arkiv. To fulde diagnostiske bygninger var byteidentiske. Portable tests, sanitizere, destinationstests, WIT-validering og artefakthashkontroller bestod. Standardartefakten `GRFP03` blev genbygget byteidentisk med WBFS SHA256 `4036de9a5710f20e714e6609ecb803efbcdb8f58d21208d9d30b26adc0b414ef`. Den nye diagnostik er endnu ikke fysisk afprøvet.

Den første fysiske pilot brugte artefaktcommit `05043d8475cd63627841280960311eeda843ddfb`, build-ID `2A4D45535FE645B6` og IOS 53. Efter 6.000 billeder og ét tryk på 2 rapporterede destinationsmaskinellen `EKSPORT FEJL: USB MONTERING`. Der blev ikke skrevet en RVM1-fil. Den afviste pakke bevares som historik med DOL SHA256 `9418d46fa12a636c6e852272b0e6080c04f3fe3234f9702b2240d54190a6b068` og WBFS SHA256 `317bb96a17bfccfd0f87dc98d5b2a7daf4128fbd26af990642733acbb91fe9a5`.

Den anden fysiske pilot brugte artefaktcommit `5300d1e36ff4447f52edc6f420a03d1baa9f1a5e`, build-ID `FF2B96CFC90D21AF` og IOS 58. USB-systemet startede, men enhedskontrollen rapporterede `USB ENHED`. Der blev heller ikke skrevet en RVM1-fil. Denne pakke bevares som historik med DOL SHA256 `a4da41f15b66858dcc7401fb3a296d85eb55dd590b9441411d63b4bab164ac82` og WBFS SHA256 `f4a742d5479692f2a6a18133a86030d4b93467c17083a3d66c48708476aaed1c`. Resultatet viser, at IOS 58 ikke alene løste enhedsåbningen.

Den efterfølgende tidlige diagnose brugte artefaktcommit `61e5299358e201de4a22176efc2f558b5bc40db3`, build-ID `C2260058D7D31BF7`, DOL SHA256 `bef120125985ed5a87c3287e0acff396bc4557c208422c189972a51cd2e6c1f3` og WBFS SHA256 `a5ec48ab2aa22bddbdad6625b68398fdd2fd125154cdf22bce6b6c2281354489`. Den returnerede `USB DIAG INGEN 0`: Listekaldet lykkedes, men listen var tom. Der blev ikke indsamlet måledata.

Retry-pakken fra artefaktcommit `42878b1c86efb1256c818d825a29987387a39964`, build-ID `43DF2E36AB8BBF97`, DOL SHA256 `afac4a4bdd72b194202a0ff29ae7b6484e4ad3ebfd0de5cb60d6028d7caa3801` og WBFS SHA256 `0daff07958e6233da03eb63e4d189a77c8412c02cbe2c1b0e960221452276c06` gav også `USB DIAG INGEN 0` efter den automatiske ventetid på højest 5 sekunder. Den enkle initialiseringsrace er derfor ikke en tilstrækkelig forklaring.

Libfats kilde viser, at `fatMountSimple` allerede søger efter den første gyldige FAT-partition. Loaderens tidligere `usb1:`-sti er derfor ikke alene bevis for en partitionsfejl. Retry ændrede ikke den tomme liste, så den nye diagnose går uden om den offentlige cache ved tomt resultat. Den kalder synkront `GETDEVLIST` direkte på OH0 og OH1 med klassefilter `0` og `8`, kontrollerer VEN og MSC med separat åbningstilstand og aflæser desuden den offentlige liste uden klassefilter. `A` betegner alle klasser og `M` masselager. Diagnosen bruger statiske 32-bytejusterede IOS-buffere og ingen heap.

Før målingen er færdig viser HUD’en `2: USB DIAG  MAALING PAAGAAR`. Ét tryk på 2 kører da kun enhedsdiagnosen og venter højest 5 sekunder på den offentlige liste. Ved tomt resultat viser to HUD-linjer direkte OH0/OH1-resultater med `A` for alle klasser og `M` for masselager samt VEN, MSC og den klasseuafhængige liste. Andre resultater kan vise `USB DIAG LIST`, `OPEN`, `LUN` eller `OK`. Diagnosen påvirker hukommelsen og spærrer eksport i samme opstart. Den efterfølges derfor altid af HOME og en ren genstart før enhver måling. Efter 6.000 arbejdstidsprøver i en ren opstart viser HUD’en i stedet `2: EKSPORT TIL USB`. Et tryk på 2 skriver da en entydig `usb:/reaktorvagt-maaling-NNNN.bin` gennem en `.tmp`-fil og omdøbning. Eksisterende filer springes over, og eksportallokeringen indgår ikke i det eksporterede hukommelsesminimum. Den direkte portdiagnose er fysisk aflæst; de præcise linjer og deres betydning står i [VALIDERING.md](VALIDERING.md). Port 1-forsøget var ikke entydigt, fordi loaderen var konfigureret med `USBPort = 0`, og menuforløbet ikke var afklaret; se [GXMENUER.md](GXMENUER.md). Den nye IOS 53-diagnostik er installeret med backup, men endnu ikke fysisk afprøvet. Den seneste rapportering er HDD-timeout efter cirka 20 sekunder og retur til GX-menu1, mens GX-menu1s Settings viste FAT32-partitionsdata i port 0 uden at bevise montering; se [GXMENUER.md](GXMENUER.md). Det ældre billede med `Waiting for HDD: 6 sec left` og `Press B to cancel` bevares som historik. Tidligere B-fortolkninger er ikke gældende som fysiske konklusioner, og der bestilles ikke nye B-forsøg. Den fysiske [NANDkontrol](NANDKONTROL.md) version 1.4 er valideret med aktiv IOS 58/revision 6176 samt 19 poster for IOS 58 og 26 for IOS 249. Den fysiske [TMDeksport](TMDEKSPORT.md) version 1.0 er aflæst, og dens fejlmærkede IOS 58-post er registreret som IOS 56 v5662. EHCI-modulet matcher d2x v10 beta52 direkte, mens præcis baseversion og fysisk USB-funktion stadig ikke er bevist. Version 1.1 retter fejlen, men er ikke installeret. Der bestilles ingen ny spildiagnose eller eksport. Ingen indstilling eller loaderfil ændres.

`RVM1` version 1 har en 192-byte bigendian header med build-ID, DiscID, antal, percentiler, intervalstatistik, FNV-1a, tider, controllerkanal, to hukommelsessnapshots og begge treserier. De reserverede 14 bytes skal være nul. Headeren efterfølges af `work_count` arbejdstidsprøver og derefter `interval_count` intervalprøver som `uint32_t` i kronologisk rækkefølge. En fuld serie har 6.000 arbejdstidsprøver og 5.999 intervaller, fordi det første billede ikke har et foregående interval.

`scripts/valider_reaktorvagt_maaling.py` kontrollerer uafhængigt header, filstørrelse, build-ID, DiscID, hukommelsesrelationer, seriegrænser samt genskabte FNV-1a, p95, p99, maksimum, lange intervaller og treserier. `--fuld` kræver præcist 6.000 og 5.999 prøver. C-modulets egen uddatafil accepteres af denne Python-validator. Ti validatortilfælde og otte destinationstilfælde er bestået.

Libfat 1.1.5 er fastlåst til commit `154f7829d43421754085877d533d66743d42619a` med SHA256 for 25 kildefiler i `scripts/libfat_kilder.tsv`. Licensen ligger i `tredjepart/libfat-LICENSE.txt`. Libfat bruges kun af `GRFP04`, ikke af standardprototypen eller stopporten.

## Destinationsforberedelse

Et separat, udtrykkeligt kald kan forberede USB-lageret med:

```bash
python3 scripts/reaktorvagt_destination.py forbered --usb-sti "/sti/til/USB"
```

Scriptet henter WBFS fra raw.githubusercontent.com med det fulde artefaktcommit, kontrollerer SHA256 før og efter kopiering og skriver atomart til `wbfs/reaktorvagt [GRFP03].wbfs`. En afvigende eksisterende fil afvises. `--opdater` flytter den først til en unik `kontrol-backup-`-mappe og forsøger gendannelse hvis erstatningen fejler. Scriptet starter ikke Wii og bestiller ingen manuelle tests.

Destinationsscriptet er fastlåst til artefaktcommit `1c053da9f2819b105550ce1f7b53a0e869a1fa9f` og WBFS SHA256 `4036de9a5710f20e714e6609ecb803efbcdb8f58d21208d9d30b26adc0b414ef`. Den fastlåste rawURL er downloadkontrolleret efter publicering til en midlertidig mappe med samme bekræftede WBFS SHA256. Den fysiske installation og de efterfølgende positive funktionsrapporter er allerede registreret, så standardfilen skal ikke geninstalleres for eksportarbejdet. Sandkassen har ikke ændret den fysiske USB eller Wii. En afvigende eksisterende WBFS kræver et udtrykkeligt opdateringsvalg med `--opdater`, som bevarer den foregående fil i en unik backupmappe.

### Diagnostisk destination og indsamling

Den diagnostiske WBFS forberedes separat uden at erstatte standardartefakten `GRFP03`:

```bash
python3 scripts/reaktorvagt_maaling_destination.py forbered --usb-sti "/sti/til/USB"
```

Scriptet henter fra artefaktcommit `5e4d559f8f6336eca958f79d817e534f158a7020`, kontrollerer WBFS SHA256 `224e264315c66dd39ad937d1697a4938c4f13da50643bb177fe6f7b69f6578d4` og build-ID `944F24498A156B32` og skriver til `wbfs/reaktorvagt-maaling [GRFP04].wbfs`. Raw-downloadet er bekræftet efter publicering med samme WBFS-hash. En afvigende eksisterende fil afvises som standard. `--opdater` kræver et separat udtrykkeligt valg og bevarer den foregående fil i en unik backupmappe.

Efter en fysisk eksport indsamles og valideres filerne med en ny, tom resultatmappe:

```bash
python3 scripts/reaktorvagt_maaling_destination.py indsaml --usb-sti "/sti/til/USB" --output-mappe "/sti/til/ny-resultatmappe"
```

Indsamlingen kræver den forventede diagnostiske WBFS på USB, det forventede build-ID og fulde rå serier. Den afviser efterladte `.tmp`-filer, skriver præcist de validerede bytes til en mappe som ikke må findes i forvejen, opretter `SHA256SUMS` og `RESULTAT.md` og sletter ikke USB-målefilerne. Otte tests dækker installation, gentagelse, backup, to serier, bevarelse af det validerede datagrundlag, forkert build-ID, forkert WBFS, midlertidige filer og manglende målefiler.

## Skrivebeskyttet loaderstartkontrol

`scripts/loader_start_kontrol.py` blev fremstillet efter de daværende rapporter om timeout og **B**. Den senere menurevision i [GXMENUER.md](GXMENUER.md) gør de daværende menulabels usikre, men ændrer ikke scriptets skrivebeskyttede aflæsninger. Den første version var for snæver. Den anden viste, at `/run/media/cric/WII/apps/usbloader_gx` indeholder cache og covers, men hverken `boot.dol` eller `GXGlobal.cfg`. Den eneste loaderspecifikke kandidat var `wad/USB Loader GX-UNEO_Forwarder_5_1_AHBPROT.wad` med SHA256 `ee85207439047c7d279dc58a9410193714a8dfebf7693fad6f3982b3a6ee394a`. En fastlåst reference var byteidentisk, så ingen upload var nødvendig. Forwarderens læsbare stier forventer netop `boot.dol` og `GXGlobal.cfg` under `apps/usbloader_gx` eller `apps/usbloadergx`. Referencens fulde loader er `r1180` og matcher ikke Wiiens `Rev. 1272 mod`; den må ikke installeres. De præcise metadata og begrænsninger står i [VALIDERING.md](VALIDERING.md).

Den tredje aflæsning medtog backupmapperne, men fandt stadig hverken `GXGlobal.cfg` eller en loadermappes `boot.dol`. Det eneste nye fund var den uidentificerede `kontrol-backup-sN4SQK/boot.dol` på 315.008 byte med SHA256 `7b8390443f48255f09493263ee011c034f8646ec6222743f7ce37c0ff60dc596`. Den må ikke bruges som loader. Den fjerde aflæsning viste `CHRISTIAN` med loadercache, men uden loaderfiler eller startkandidater. Den femte tilføjede `WII1`, hvis fem fælles startkandidater er byteidentiske med `WII`, mens mappeindholdet er forskelligt. Den sjette aflæsning fandt den fulde loaderkandidat med `meta.xml` mærket `r1272` og `GXGlobal.cfg` på `/run/media/cric/disk`. Kandidatens tilhør til den aktive startkæde og dens præcise kildeversion er ikke bevist. Det efterfølgende spor brugte den separate [NANDkontrol](NANDKONTROL.md) version 1.0 på den fysiske `disk`. Den direkte ISFS-læsning gav de registrerede `-102`- og `-106`-resultater uden at dokumentere aktiv IOS eller TMD-versioner. Version 1.2 aflæste `UNEO` via ES, og version 1.3 dokumenterede aktiv IOS 58/revision 6176, men resterende RSA-2048-parserfejl. Version 1.4 udvider indholdsgrænsen til 512 og er fysisk valideret med 19 poster for IOS 58 og 26 for IOS 249. Offlineanalysen af den fysiske [TMDeksport](TMDEKSPORT.md) har identificeret EHCI-modulet som d2x v10 beta52 og understøtter IOS 56-basefamilien, men præcis baseversion og USB-funktion er ikke bevist. Version 1.1 retter den fundne title-ID-fejl uden at bestille en ny fysisk eksport. Loaderanalysen er registreret i [GXMENUER.md](GXMENUER.md); de fysiske årsagsforhold er stadig uafklarede.

```bash
python3 scripts/loader_start_kontrol.py --media-rod /run/media/cric
```

Den reviderede version viser loadermappernes umiddelbare mapper og filnavne samt rodindholdet, når ingen loadermappe findes. Den søger efter `GXGlobal.cfg` på hele mediet og efter mulige DOL-, ELF- og WAD-startkandidater. Søgedybden er seks mappetrin. Cover-, cache-, tema-, sprog-, WBFS- og systemmapper springes over under datasøgningen, men deres navne kan stadig vises i den umiddelbare mappestruktur. `kontrol-backup-*`-mapper gennemsøges for loaderfiler uden at aflæse deres WBFS-data. Symlinks følges ikke.

For detaljeret aflæste filer vises sti og SHA256. For `boot.dol` vises desuden størrelse, DOL-indgangspunkt og højst 12 læsbare versionsspor fra de første 16 MiB. `meta.xml` bidrager kun med navn, version og release. `arguments.txt` og `GXGlobal.cfg` filtreres til IOS-, USB-, monterings-, partitions- og startfelter. Adgangskoder, tokens, privateserverfelter og nøgler udskrives ikke. Tekstfiler aflæses med en grænse på 1 MiB. Andre startkandidater viser sti, størrelse og SHA256 op til 16 MiB, med højest 40 viste kandidater. Scriptet opretter, ændrer eller sletter ingen filer.

Serviceforløbet henter scriptet gennem en rawURL med fuldt commit-SHA, kontrollerer en fastlåst SHA256 og kører i en underskal med `bash /dev/fd/3`, så `exit` og `trap` ikke lukker den overordnede terminal. Et fraværende resultat gælder kun det aflæste dybdeinterval og de mapper, der ikke er udeladt. Det beviser ikke, at lagerpinden er defekt, og udelukker ikke filer på Wiiens NAND, dybere mapper eller de bevidst udeladte indholdsmapper. En hash identificerer ikke i sig selv loaderens kildecommit, og aflæsningen er ikke en fysisk rettelse.

Seks portable tests dækker fuld aflæsning, byteidentisk bevarelse af mediedata, filtrering af følsomme felter og terminalstyretegn, tomt medie, symlinks på filer og mapper, ugyldig medierod samt en loadermappe med coverdata, global konfiguration, separat forwarder og loaderfiler i en backupmappe. Testene er koblet til `scripts/test_reaktorvagt.py` og dermed til CI.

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
GRAFIK_PACKAGE_ARCHIVE=1 GRAFIK_DIAGNOSTIC=0 ./scripts/byg_reaktorvagt.sh
GRAFIK_PACKAGE_ARCHIVE=1 GRAFIK_DIAGNOSTIC=1 ./scripts/byg_reaktorvagt.sh
```

DevkitPPC-kompilering samt to bygninger af standardartefakten og to af diagnostikken er bestået. Workflowen kører scriptet som et separat trin efter stopporttestene og bygger derefter stopport, standardprototype og diagnostik i det digestfastlåste devkitPPC-image. [CI-kørsel 53167937897](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/actions/runs/53167937897) bestod for den tidligere IOS 58-artefakt fra commit `d78d418cb00527f78a5ae4c1a75addc61786abe1` og kontrolcommittet `b856cb30d36cc63c187f8c434ae6f5bcf9034b4e`. Den nye IOS 53-artefakt er desuden bygget to gange byteidentisk og raw-downloadkontrolleret. [CI-kørsel 53171495925](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/actions/runs/53171495925) bestod for kontrolcommit `f70f019d1a5988830d13e2cc98a78f9d0ccbaf75`. Den tidligere kørsel `53171220406` standsede ved destinationspins, som endnu pegede på den forrige WBFS; fejlen er reproducert og rettet i kontrolcommittet. Kompilering, hashkontrol og portable tests er ikke i sig selv en fysisk prototypebeståelse. De fysiske rapporter har bekræftet både kontrolpunktsheling og al lyd på standardartefakten `GRFP03`. De to diagnostiske piloter mislykkedes ved henholdsvis USB-montering og enhedsåbning. Prototype A er derfor funktionelt accepteret på de nævnte spilområder, men ikke fuldt bestået før den diagnostiske eksport er fysisk kontrolleret og de gældende kontraktmålinger er gennemført.

## Næste afgrænsede trin

1. Kontrolpunktsheling og lyd er fysisk bekræftet på standardartefaktens WBFS. Sejr, PLUS-genstart og spillebanens blå flader er også afklaret og skal ikke genundersøges.
2. Den offline loaderanalyse er nu udført og registreret i [GXMENUER.md](GXMENUER.md). RVM1-eksport og destinationsautomation er implementeret, men eksportpiloterne er mislykkedes. Den nye IOS 53-diagnostik er installeret med backup, men ikke fysisk afprøvet. Der bestilles ikke et nyt eksportforsøg i dette checkpoint; der bygges heller ikke en ny diagnostik. Computerkontrollen har bekræftet intakt `vfat`-partition, korrekte aktuelle WBFS-hashes og bevaret backup. De nye og ældre loaderbilleder og deres hashes er registreret i [GXMENUER.md](GXMENUER.md) og [VALIDERING.md](VALIDERING.md). Tidligere formuleringer om timeout og **B** som retur til ”original Wii-menu” er ikke gældende som fysiske konklusioner efter [GXMENUER.md](GXMENUER.md). Der bestilles ikke nye B-forsøg. Den sjette aflæsning fandt den fulde loaderkandidat med `meta.xml` mærket `r1272` og `GXGlobal.cfg` på `/run/media/cric/disk`. Kandidatens tilhør til den aktive startkæde og dens præcise kildeversion er ikke bevist. Den fysiske [TMDeksport](TMDEKSPORT.md) version 1.0 er analyseret. EHCI-modulet matcher d2x v10 beta52, og syv fælles moduler understøtter IOS 56-basefamilien, men præcis baseversion og USB-funktion er ikke dokumenteret. Den fejlmærkede IOS 58-post er registreret som IOS 56 v5662, og version 1.1 retter fejlen uden ny installation. [IOS249Kontrol](IOS249KONTROL.md) forbliver ubrugt efter den aktuelle risikovurdering. Der bestilles ingen formatering, systemopdatering, portskift, indstillingsændring eller måledata.
3. Når en ren eksportpilot er bestået, kan de gældende serier for kold indlæsning, varm genindlæsning, frigivelse, MEM1, MEM2, ti frigivelsescykler og controllerforhold planlægges separat. Stopportens accepterede målinger genbruges ikke som prototype A-bevis.
4. Bevar kernearkivets SHA256 og ændringsoversigt til den senere genbrugstest med prototype B. Samarbejdsudvidelsen, prototype B og indholdsudvidelsen åbnes ikke af dette checkpoint.
