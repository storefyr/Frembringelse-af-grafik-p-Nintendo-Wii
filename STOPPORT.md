# Stopporttest på fysisk Wii

## Formål og aktuel status

Dette program er den minimale, belastede test for strategiens trin 2. Det afprøver kravene i [KONTRAKT.md](KONTRAKT.md) afsnit 7 og 8, før prototype A må åbnes.

**Aktiv arbejdspause:** Den nonstokastiske instans har valgt `Uafklaret — pause` for kontraktens målestart. Der gennemføres ingen nye målinger, Wii-starter eller manuelle tests, før starttidspunktet er afklaret separat. Den aktuelle `boot_start` i `main()` er derfor fastlåst med en regressionstest og ikke godkendt som kontraktens endelige startpunkt. Den foregående artefakt gav dokumenterede timeout-resultater, og den aktuelle maskefiksering har intet destinationsresultat.

Den aktuelle artefakt har følgende identitet:

```text
176db28ff8d0d8cb5467f3082f5e7cf7277c050994c528bea511aed5503bbc87  stopport.dol
aa014d46c969e9e9f95faae71286cfe4d69122d0eb53fc0f794804acb1c14173  stopport [GRFP02].wbfs
d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b  GRFP02.png
```

Artefaktcommit for DOL og WBFS: `9ee153822a18717be96ff618784d127fbd582606`.
Covercommit: `93cfdf589ace4777c9564ac2eaf2fcf560985478`.

Bygning, værtstests, sanitizere, FST-validering og WIT-verifikation er bestået for den aktuelle kilde. To fulde standardbygninger gav byteidentiske filer uden diagnostiske frame-markører. Den separat byggede diagnostiske DOL har SHA256 `9e81c2025604acc81075c658d582dbc5379a0a319bed8f4bc4a8ab66a8b749ad`. `WPAD_Init()` starter nu efter det uændrede målestartpunkt og før `VIDEO_Init()`, mens fejl først vises efter konsolinitialiseringen. Controllermålingen bruger WPADs radiotilstande uden operatørmarkering og registrerer WPAD-klar-tid samt første klare tid for hver kanal. `assignment_mask` fryses ved både klar tildeling og timeout, så resultatsiden ikke viser en senere maske som måleresultatet. Kanaltiderne må fortsat registreres efter timeout og er udtrykkeligt mærket som sådanne. Den aktuelle artefakt afventer destinationsresultat og er ikke maskinelt godkendt.

Den foregående artefakt gennemførte `6000/6000` S1-billeder og `9/9` guidede controllerforløb. Billed-, hukommelses-, objekt- og objektive kamerabudgetter blev overholdt, men controllertildelingen tog `14649 MS` mod grænsen `2000 MS`. Dens afbrydelses- og genforbindelsestider inkluderede operatørens separate A-tryk og er derfor ikke gyldige fysiske responstmålinger. Alle syv resultatsider og råværdier er arkiveret i [VALIDERING.md](VALIDERING.md). Stopporten er ikke bestået; tre kolde starter, en gyldig controllermåling og den subjektive kameravurdering mangler.

Den umiddelbart foregående artefakt med tidlig WPAD blev installeret med WBFS SHA256 `00c006ac48f12b92dce51784e7f70189181a1f05747af5308a67041625e46b1b`. De modtagne sider `_DSF7414.JPG`, `_DSF7415.JPG`, `_DSF7417.JPG` og `_DSF7418.JPG` viste alle `TILDELING TIMEOUT: 2010 MS / 2000`. WPAD var klar efter `230–250 MS`, men kanaltiderne viste, at tildelingen ikke var komplett inden grænsen. Den viste maske kunne opdatere efter timeout; det er rettet i den aktuelle artefakt uden at ændre det ikke beståede resultat. De præcise værdier er arkiveret i [VALIDERING.md](VALIDERING.md).

Den foregående artefakt frøs ved `GRAFIK START`. Den aktuelle version rettede den fundne uoverensstemmelse mellem 24 bit RGB-data fra `GX_Color3u8` og GX' tidligere 32 bit RGBA-format. Det tidligere stopsted er destinationsbekræftet passeret.

Standardversionen er den rene måleartefakt. Diagnostiske statuskald, markørlinjer og ekstra billedpræsentationer er kun med i bygget `GRAFIK_DIAGNOSTIC=1 ./scripts/byg_grafik.sh`. Den diagnostiske variant bruges kun til fejllokalisering; dens ekstra præsentationer påvirker kolde og varme indlæsningstider og må ikke bruges til at bestå kontraktens tidsbudgetter.

Programmet viser sin egen resultatoversigt, men markerer altid den samlede port som afventende, fordi tre kolde starter og den subjektive kameravurdering ikke kan afsluttes af én automatisk kørsel.

## Indhold i testen

- Tre WPAD-kanaler med fast tildeling: kanal 0, 1 og 2 til spiller 0, 1 og 2.
- En original bane med gulv, vægge, søjler og en lav platform.
- Tre spillerfigurer, 12 fjender, 32 projektiler og 256 partikler.
- 16 samtidige, uendelige ASND-stemmer med original, deterministisk sintetiseret lyd.
- Et fælles kamera i fast høj vinkel med gruppetilpasset afstand, frustumkontrol, strålebaseret okklusionskontrol og tvungen afstand over banens geometri.
- Indlæsning af bootheader og FST direkte fra Wii-partitionen gennem asynkrone `IOS_OpenAsync`- og `IOS_IoctlAsync`-kald med `DVD_LOW_READ`, hvorefter bane, grafik og lyd findes via FST.
- Ti automatiske indlæsnings- og frigivelsescykler.
- En kontrolleret søgning efter den manglende sti `stopport/mangler.bin`.
- 6.000 målte S1-billeder og ni guidede controllerforløb.

Alle data er originale. De redigerbare kilder ligger i `program/data/`, og de binære filer genereres deterministic af `scripts/pak_stopport_data.py`.

## Forberedelse på destinationsmaskinellen

Tilslut og monter USB-lageret, og åbn en terminal i depotets rodmappe med Python 3 og `curl` tilgængelig. Kør derefter denne ene kommando:

```bash
python3 scripts/stopport_destination.py forbered --usb-sti "/sti/til/USB"
```

Erstat `/sti/til/USB` med USB-lagerets faktiske monteringspunkt. Scriptet skal ikke gætte dette punkt og opretter det ikke. Det udfører automatisk hele filforberedelsen:

1. Henter `stopport [GRFP02].wbfs` fra `raw.githubusercontent.com` med den fastlåste commit-SHA ovenfor.
2. Kontrollerer, at SHA256 er `aa014d46c969e9e9f95faae71286cfe4d69122d0eb53fc0f794804acb1c14173`.
3. Opretter `wbfs`-mappen og kopierer filen sikkert til `wbfs/stopport [GRFP02].wbfs`.
4. Kontrollerer den kopierede fil igen og skriver `Stopportdestination: KLAR`, når alt er i orden.

En eksisterende fil med korrekt SHA256 genbruges. En afvigende fil overskrives ikke. Ved offlinebrug kan en allerede hentet fil angives med `--kilde "/sti/til/stopport [GRFP02].wbfs"`. Ved en bevidst opdatering fra en ældre eller afvigende WBFS tilføjes `--opdater`. Scriptet flytter da den eksisterende fil til en unik `kontrol-backup-`-mappe på USB-lageret, før den nye fil installeres. Uden dette udtrykkelige flag afvises opdateringen som hidtil.

Coveret kan installeres i samme kommando med `--cover-mappe "/sti/til/loaderens/2D"`. Mappen skal findes på forhånd og skal være den mappe, som USB Loader GX faktisk bruger til 2D-cover. Den fysiske loader viser `usb1:/apps/usbloader_gx/images/2D/` som 2D-sti og `usb1:/apps/usbloader_gx/images/` som 3D-sti. Scriptet opretter eller gætter ikke mappen. Det henter `GRFP02.png` fra covercommit `93cfdf589ace4777c9564ac2eaf2fcf560985478`, kontrollerer SHA256 `d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b` og afviser overskrivning af en afvigende fil. Ved offlinebrug angives coveret med `--cover-kilde "/sti/til/GRFP02.png"`.

Coveret er destinationsbekræftet synligt i listevisning og carouselvisning med DiscID `GRFP02`. Gittervisningen `_DSF7413.JPG` viste stadig `nocoverFlat.png`. Loaderens kilde og den fastlåste libogckilde viser en mulig tabt opvågning i den asynkrone billedkø, når genoptagelse kommer før suspendering. Værtsmodellen `tests/test_loader_queue_model.py` gengiver forløbet, men beviser ikke dets forekomst på Wii. Coverdiagnostikken afventer en konkret loaderrettelse og en separat minimal valideringsplan. Coverfilen og WBFS må ikke ændres uden et dokumenteret teknisk grundlag.

Der skal ikke bygges på den nonstokastiske instans’ maskinel. Bygning hører hjemme i den stokastiske symbolsyntetisators sandkasse eller på GitHub Actions. Når scriptet melder `KLAR`, skal kun disse fysiske trin udføres:

1. Afmonter USB-lageret sikkert fra computeren, og tilslut det til Wii-maskinellen.
2. Tilslut tre Wii-controllere, og tænd dem før programstart.
3. Sæt TV'ets lydstyrke lavt. Testen starter 16 samtidige lydstemmer.
4. Start filen som disc gennem USBLoader GX. Programmet åbner `/dev/di` og læser bootheader og FST gennem asynkrone IOS-kald uden low-memory-pegeren. Programmet anvender `TVPal576IntDfScale` ved PAL 50 Hz. Start ikke som DOL fra Homebrew Channel; den startform har ikke den åbnede discpartition, som læsningen forudsætter.

Under et IOS-kald viser skærmen trin, offset og ventetid. Notér den præcise fejllinje sammen med loaderversion, startmetode og IOS/cIOS-konfiguration. `DI_OPEN FEJLEDE` viser rå IOS-kode og AHB-værdi. `BOOT READ`, `BOOT ID`, `FST META`, `FST READ` og `FST PARSING` identificerer det efterfølgende trin. `FST META` viser rå metadata. `FST PARSING` viser offset, størrelse, parserens kilde-linje efter `L` og rodtype/postantal efter `R`. Den varige statuslinje viser sidste `BOOT OK`, `FST READ OK`, `FST OK` eller `FIL OK <sti>`, så læse- og parserforløb kan skelnes.

I det udtrykkelige diagnostikbyg `GRAFIK_DIAGNOSTIC=1` viser linje 16 den aktuelle fejllokaliseringsmarkør. Hvis billedet stopper, skal den nonstokastiske instans notere både linje 15, linje 16 og linje 17 samt undlade at trykke HOME. Mulige markører er `DI SUBMIT`, `DI CALLBACK`, `FIL OK`, `AUDIO PARSE START/OK`, `SCENE INIT START/OK`, `ASND INIT START/OK`, `ASND STEMME <nummer> START`, `ASND PAUSE START/OK`, `SCENE KLAR`, `SIMULATION START`, `KAMERA START`, `GRAFIK START/OK`, `BILLEDKOPI OK` og `FOERSTE BILLEDE OK`. Et nummer efter `ASND STEMME` og før `START` identificerer den præcise stemme. Hvis `DI SUBMIT` vises med løbende millisekunder, er IOS-kaldet indsendt og afventer svar. Hvis `DI CALLBACK` vises, er svaret modtaget.

Ved `DI TIMEOUT VED ...` efter 5.000 ms skal det viste trin og offset noteres. Så længe `IOS KALD AKTIV` og den løbende ventetid vises, er kaldet stadig udestående; HOME afslutter ikke programmet. Vent på IOS-svar, eller genstart Wii efter registrering. Når `TRYK HOME` vises, er det aktive læsekald afsluttet. HOME starter derefter `DI CLOSE` asynkront med samme timeoutbeskyttelse. Discdata må ikke erstattes med NAND-filer for at omgå en fejl. Den samlede læsevej er ikke destinationsbekræftet, før indlæsningen faktisk er gennemført på Wii.

## Betjening trin for trin

### 1. Controllertildeling og kold indlæsning

Programmet venter, til alle tre kanaler svarer, eller til tidsgrænsen er overskredet. Tildelingen måles fra programstart og har en grænse på 2.000 ms. `WPAD_Init()` kaldes efter `boot_start` og før `VIDEO_Init()`, så den asynkrone Bluetooth-initialisering kan fortsætte under videoopsætningen uden at flytte målestartpunktet. GX initialiseres først efter registreringen eller timeout, så grafikklargøring ikke forsinker tildelingen. Samme aflæste millisekundværdi bruges til maskevurdering og registrering, så grænsen ikke kan skifte mellem to aflæsninger i samme billede.

USB Loader GX-kilden commit `e25c4f3501ed957b7db73f79c51fdf00715ab2e2` kalder `WPAD_Shutdown()` i `AppCleanUp()` under spilstart. Controllere, som var forbundet i loaderen, kan derfor være afbrudt, når stopportens `main()` starter. Ved en senere udtrykkeligt valgt test er det tidligste pålidelige visuelle handlingssignal, at `WPAD KLAR` skifter fra `4294967295` til et reelt millisekundtal. Sort skærm og første terminaltekst alene er ikke tilstrækkelige signaler, fordi WPAD initialiseres asynkront. A skal da trykkes på hver controller i hurtig rækkefølge. Den sorte loaderpause ligger før `main()` og er ikke inkluderet i artefaktens nuværende `boot_start`; denne måleafgrænsning skal registreres og må ikke omgås. Maske `7` ved højst 2.000 ms fortsætter til den kolde indlæsning. Hvis tildelingen ikke er klar inden da, registrerer første aflæsning efter grænsen `TILDELING TIMEOUT`, markerer kørslen som afbrudt og åbner resultatside 5 uden S1-forløb eller controllercykler. Timeout er et ikke bestået resultat, ikke en bestået måling.

Den kildebaserede startkæde fra loaderens `AppCleanUp()` gennem apploader, `Disc_JumpToEntrypoint()`, `__app_start`, `SYS_Init()` og `SYS_PreMain()` til `main()` er dokumenteret i [VALIDERING.md](VALIDERING.md). DOL’ens indgangspunkt er `__app_start` på `0x80003f00`, mens `main` ligger på `0x8000403c`. Kilderne fastlægger rækkefølgen, men ikke varigheden af den sorte pause. Regressionstesten `validate_measurement_start_unchanged()` forhindrer en stille flytning af `boot_start` eller DOL-indgangspunktet, indtil den nonstokastiske instans har truffet en separat kontraktbeslutning.

Ved den indledende tildeling inkluderer den nuværende måling den nødvendige A-vækning fra `boot_start` i `main()`. Om dette opfylder kontraktens starttidspunkt er uafklaret. Ved de senere genforbindelsesforløb starter målingen først ved radiomæssig forbindelse, så ventetiden før A ikke inkluderes der.

Maske `1` betyder kun kanal 1, maske `3` betyder kanal 1 og 2, og maske `7` betyder alle tre kanaler. `3/3` som maske er altså ikke tre controllere. PLUS behandles først, når alle tre kanaler er klar og programmet har nået klarskærmen.

Den første indlæsning omfatter DI, FST, bane, grafik, lyd, ASND og det første præsenterede interaktive billede. Den målte tid vises på klar-skærmen. Grænsen er 10.000 ms for hver kold start.

### 2. Ti automatiske cykler

Tryk på PLUS på én controller på klar-skærmen. Programmet gennemfører derefter ti cykler uden yderligere inddata. Hver cyklus indlæser alle data, viser et interaktivt billede, stopper alle lydstemmer og frigiver buffere.

Efter cyklerne søger programmet efter `stopport/mangler.bin`. En korrekt afvisning vises i cirka 60 billeder, hvorefter S1-indlæsningen starter.

### 3. Belastning S1

S1 varer 6.000 billeder, svarende til cirka 120 sekunder ved 50 Hz. Alle tre controllere skal forblive tilsluttet.

Den nonstokastiske instans skal trykke på mindst tre retningsknapper på hver controller under S1. Trykkene kan fordeles over forløbet. Programmet tæller prøver pr. kanal og måler svaret fra registreret knaptryk til simuleringssvar.

Scenen skal vise:

- Cyan, gul og pink spillerfigur.
- 12 røde fjender.
- 32 gule projektiler.
- 256 cyan partikler.
- Bane med gulv, vægge, søjler og lav platform.
- Et fælles kamera, som følger gruppen.

Tryk ikke HOME under S1. HOME afbryder og åbner resultatoversigten, og en afbrudt kørsel registreres som ikke komplet. Når billede 6.000 er nået, skifter programmet automatisk til de ni controllerforløb. Resultatoversigten åbnes først efter den niende genforbindelse, medmindre HOME bruges til at afbryde.

### 4. Ni guidede controllerforløb

Der gennemføres tre afbrydelses- og genforbindelsesforløb pr. kanal, i alt ni. Følg den aktuelle skærmtekst præcist:

1. Ved afbrydelsesprompten skal den nonstokastiske instans tage batterierne ud af den angivne controller. Der skal ikke trykkes A på en anden controller.
2. Programmet har løbende registreret sidste prøve med `WPAD_ERR_NONE`. Når `WPAD_ERR_NO_CONTROLLER` registreres, måles tiden fra denne sidste klare prøve. Metoden er konservativ, fordi højst ét prøveinterval ligger før den fysiske udtagning, og den inkluderer ikke en separat operatørmarkering.
3. Ved genforbindelsesprompten skal batterierne sættes i igen, og controlleren skal vækkes med en knap undtagen POWER. Der skal ikke trykkes A på en anden controller.
4. Første `WPAD_ERR_NOT_READY` markerer radiomæssig forbindelse under håndtrykket. Tiden måles derfra til `WPAD_ERR_NONE`, hvor kanalens spillertildeling er klar. Ventetid før radioforbindelsen og operatørens reaktionstid er ikke inkluderet.
5. Hvis overgangen går direkte fra `WPAD_ERR_NO_CONTROLLER` til `WPAD_ERR_NONE` uden en observeret `WPAD_ERR_NOT_READY`, kan håndtrykstiden ikke måles. Forløbet markeres `UGYLDIG MAALING` og kan ikke bestå; årsagen skal diagnosticeres før en ny komplet kørsel.

På den bekræftede destinationsopsætning slukker POWER på fjernbetjeningen Wii-konsollen under stopporttesten. POWER og SYNC må derfor ikke bruges til afbrydelse eller genforbindelse under målingen. Hvis alle fire dioder fortsat blinker efter genindsættelse, afbrydes testen, og årsagen fejlfindes før en ny komplet kørsel.

Tildelingen er kanalbaseret. Det offentlige WPAD-API beviser ikke, at en bestemt fysisk controller genvinder sin tidligere kanal. Denne begrænsning skal medtages i destinationsvurderingen.

### 5. Resultatoversigt

Brug VENSTRE og HØJRE på en vilkårlig tilsluttet controller til at skifte mellem de syv sider. HOME afslutter fra resultatoversigten.

Værdien `4294967295` betyder, at en måling ikke blev gennemført. Den er initialiseringsværdien for en manglende tid og må ikke tolkes som et reelt resultat. På resultatside 5 er `MASKE` den fastlagte værdi fra tildelingen eller timeout. C1/C2/C3 er første registrerede klare tid pr. kanal og kan efter timeout vise værdier over 2.000 ms; siden markerer dette med `KANALTIDER KAN LIGGE EFTER TIMEOUT`.

Den nonstokastiske instans skal arkivere alle sider og de tilhørende observationer i [VALIDERING.md](VALIDERING.md).

## Tre kolde starter

Én programstart kan kun levere én reel kold indlæsningstid. Den nonstokastiske instans skal derfor starte den samme WBFS-artefakt tre gange:

1. Gennemfør første start som beskrevet ovenfor, og notér kold tid på resultatsidens side 4.
2. Start programmet igen med de samme tre controllere tændt. Vent til klar-skærmen, og notér den viste kolde tid. Tryk på HOME for at åbne resultatoversigten og igen på HOME for at afslutte. Resten af testen skal ikke gennemføres på denne start.
3. Gentag anden start én gang og notér den tredje kolde tid.
4. Beregn maksimum af de tre tider. Stopportens kolde indlæsning er kun bestået, hvis maksimum er højst 10.000 ms.

De øvrige målinger fra den første fulde kørsel og de tre kolde tider skal arkiveres sammen med artefaktens SHA256.

## Målemetoder

| Område | Metode og afgrænsning |
| --- | --- |
| Arbejdstid | Start før inddata og simulation. Slut efter geometri, første `GX_DrawDone`, `GX_CopyDisp`, anden `GX_DrawDone` og `GX_Flush`. Anden `GX_DrawDone` sikrer, at displaykopien er afsluttet før tidsstemplet. |
| Billedinterval | Tid mellem starttidspunkterne for præsenterede billeder. HUD, VSync og måleoverhead er derfor med i intervallet, men ikke i arbejdstiden. |
| Percentiler | Nærmeste rang efter in-place heapsort. Der er op til 6.000 arbejdsprøver og 5.999 intervalprøver. |
| MEM1 | Fri hukommelse er `SYS_GetArena1Size()` plus newlibs `mallinfo().fordblks`. Topforbrug er den største reduktion fra startmålingen. |
| MEM2 | Fri hukommelse er `SYS_GetArena2Size()`. Målearrays allokeres én gang fra MEM2-arenaen. Topforbrug er den største reduktion fra startmålingen. |
| Hukommelsesstabilitet | Fri MEM1 og MEM2 måles i samme frigjorte tilstand før og efter ti cykler. En varig reduktion over 65.536 byte pr. arena er ikke bestået. |
| Indlæsning | Fra før FSTfilindlæsning til første præsenterede interaktive billede. Maksimum for varm indlæsning og frigivelse bruger de første tre af ti cykler. |
| Frigivelse | Fra stop af lydstemmer til frigivelse af lydbufferen og scenebufferne er afsluttet. |
| Inddatasvar | Fra WPAD har registreret et retningsknaptryk til simulationen har anvendt det. Den fysiske overførsel før WPAD-registreringen er ikke inkluderet. |
| Controllerafbrydelse | Fra sidste `WPAD_ERR_NONE`-prøve før `WPAD_ERR_NO_CONTROLLER`. Konservativ øvre grænse med højst ét prøveinterval før den fysiske handling og uden separat operatørmarkering. |
| Controllergenforbindelse | Fra første `WPAD_ERR_NOT_READY` efter afbrydelsen til `WPAD_ERR_NONE`. Direkte overgang uden `WPAD_ERR_NOT_READY` er ugyldig. Kanalbaseret tildeling uden bevis for fysisk controlleridentitet. |
| Kamera | Alle aktive spilleres centre skal være i frustum og uden AABB-stråleokklusion. Lave platforme er undtaget fra okklusion, men medtaget i kameraets inside-kontrol. |
| Okklusionstid | Antal sammenhængende billeder multipliceret med 20 ms ved PAL 50 Hz. |
| Lyd | Antal ASND-stemmer med status `SND_WORKING` eller `SND_WAITING`. |

En MiB er 1.048.576 byte. Budgetterne er uændrede fra [KONTRAKT.md](KONTRAKT.md).

## Automatiske kontroller før destinationen

`python3 scripts/test_stopport.py` udfører:

- Kompilering af de portable parsere og kameramodulet med C99, `-Wall -Wextra -Werror` og `-pedantic`.
- Fem kamerascenarier på 6.000 billeder hver med krav om mindst 95 % synlighed, højst 1.000 ms sammenhængende okklusion og højst 100 ms inde i geometri.
- Otte controllertimingtilfælde for tildelingsgrænser, konservativ afbrydelsestid, radiomæssig genforbindelse, operatørforsinkelse, mislykkede forsøg, direkte klar-overgang, prøvefejl og nulstilling mellem cykler.
- Statisk kontrol af at `GX_VA_CLR0` bruger `GX_CLR_RGB` og 24 bit `GX_RGB8`, som svarer til `GX_Color3u8`, og at controllermålingen ikke bruger den gamle operatørmarkering.
- Gyldige, manglende og korrupte FST-tilfælde.
- WIT-lignende FST med delt navn-offset for rod og øverste mappe.
- Validering af de faktisk genererede bane-, grafik- og lyddata.
- To uafhængige datagenereringer med byte-sammenligning.
- To byteidentiske covergenereringer samt uafhængig kontrol af PNG-signatur, CRC, 160×224-dimensioner, RGB-format og rå billeddata.
- Afvisning af ugyldig lydkonfiguration.
- Ni tests af destinationsscriptet: WBFS og cover, gentagelse, forkerte kilder, afvigende destinationer, backup ved `--opdater` og manglende USB- eller covermappe.

Testene kan også køres med AddressSanitizer og UndefinedBehaviorSanitizer via `CC`.

`GRAFIK_PACKAGE_ARCHIVE=1 ./scripts/byg_grafik.sh` kontrollerer desuden:

- PPC-kompilering med `-Wall -Wextra -Werror`.
- To byteidentiske datagenereringer og to byteidentiske covergenereringer.
- WITs partitionsverifikation.
- Den faktisk udpakkede FST med en uafhængig Pythonparser.
- Byteidentitet for `level.bin`, `graphics.bin` og `audio.bin` efter udpakning.
- DOL, discmetadata, IOS 53, `common_key_index = 0` og de tilladte metadataændringer.

Disse kontroller beviser ikke korrekt gengivelse, lyd, controllertid eller kameravirkning på den fysiske Wii.

## Tekniske forhold og begrænsninger

- Disc-læseren bruger 32-byte-justerede buffere, kommandofelter og offsets samt et mellemlager for delvise blokke. `DI_Mount` kaldes ikke, fordi apploaderen allerede har åbnet partitionen. Low-memory-adresserne `0x80000038` og `0x8000003c` bruges ikke længere.
- Først læses bootheaderen på partitionsdataoffset `0`. Dens felter ved `0x424`, `0x428` og `0x42c` angiver FST-offset, størrelse og maksimum som big-endian-værdier, der multipliceres med fire for at give byteværdier. Dolphins IOS-kæde omsætter offsets gennem den aktuelt åbnede partition, hvilket svarer til den anvendte `DVD_LOW_READ`-adressering.
- IOS-kaldene er asynkrone og sekventielle. Timeout annullerer ikke et udestående kald; bufferen genbruges ikke, og programmet afsluttes ikke, før callback har afsluttet kalden. Det forhindrer sene IOS-svar i at skrive til en genbrugt buffer. Også `DI CLOSE` følger denne regel, og HOME blokeres under aktive kald.
- FST-parserens fejlsted rapporteres med `fst_error_line()` sammen med offset, størrelse, rodtype og postantal. Varige statuslinjer registrerer sidste fuldførte boot-, FST- og filtrin.
- WIT kan give rod og øverste mappe samme navn-offset. Rodnavnet indgår ikke i stisøgningen og skal derfor ikke kræves tomt.
- GX sættes eksplicit efter `GX_Init` med pixelformat, feltmode, viewport, scissor, displaykopi og channel-ctrl. Dette fjerner afhængigheden af libogcs internt valgte video-mode. Det er en kildebaseret rettelse, ikke en destinationsbekræftet rodårsag for de tidligere striber.
- `GX_VA_CLR0` bruger `GX_CLR_RGB` og `GX_RGB8`. Det svarer til de tre U8-værdier, som `GX_Color3u8` sender. Den tidligere indstilling `GX_RGBA8` forventede fire bytes og forskød vertexstrømmen.
- Kameraet bruger offset `(0, 40, 12)` fra gruppens centrum. Afstanden multipliceres kun, når gruppens horisontale radius overstiger 8, og kamerapositionen hæves til mindst 1 over hver obstacles top. Den tidligere roterende enkeltstråle med ni afstande og en mulig kolliderende reservekandidat er fjernet. Værtsresultatet er ikke en destinationsbekræftelse.
- Controllertildelingen måles fra `boot_start` til kanalmaske `7`. VIDEO- og WPAD-initialisering er inkluderet, mens GX og sampleallokering først udføres efter registreringen. Resultatside 5 viser init-tider, WPAD-klar-tid og første klare tid for hver kanal. HOME er blokeret, indtil GX er klar.
- USB Loader GX commit `e25c4f3501ed957b7db73f79c51fdf00715ab2e2` kalder `WPAD_Shutdown()` i `AppCleanUp()` før springet til spillets indgangspunkt. Det er kildebekræftet, at loaderen afbryder WPAD under startoverdragelsen. Den nonstokastiske instans har destinationsbekræftet, at A vækker controlleren med øjeblikkelig forbindelse; den samlede tid fra programstart til tre klare kanaler skal måles med straks efterfølgende A-tryk.
- Libogc commit `20d90e944b83c8991538e88b00b1e5f309428e85` returnerer `WPAD_ERR_NOT_READY`, når radioforbindelsen er etableret, men håndtrykket ikke er færdigt, og `WPAD_ERR_NONE`, når `WPAD_Probe` er klar. Det portable modul `controller_timing.c` bruger disse tilstande og er værtstestet; destinationsvirkningen er endnu ikke bekræftet.
- Konsollens standardfont er ASCII. Skærmtekster bruger derfor danske betegnelser uden æ, ø og å, mens dokumentationen bevarer det fulde danske sprog.
- Testen skriver ikke til NAND og kræver ikke `libfat` eller ISO9660.
- Den midlertidige pakkekilde `wii.leseratte10.de` er stadig en kendt omgåelse, som skal fjernes, når en officiel forsyningsvej fungerer.

## Registreringsskabelon for destinationen

| Felt | Registreret værdi |
| --- | --- |
| DOL SHA256 | Ikke målt |
| WBFS SHA256 | Ikke målt |
| Kolde tider, tre starter | Ikke målt |
| Arbejdstid p95, p99 og maksimum | Ikke målt |
| Intervalandel på mindst 40 ms | Ikke målt |
| Minimum fri MEM1 og MEM2 | Ikke målt |
| MEM1- og MEM2-tab efter ti cykler | Ikke målt |
| Varm indlæsning og frigivelse, maksimum | Ikke målt |
| Controllertider og inddatasvar | Ikke målt |
| Kameraets objektive målinger | Ikke målt |
| Subjektiv kameravurdering | Ikke målt |
| Manglende fil | Ikke målt |
| Synlige grafik- eller lydfejl | Ikke målt |
| Samlet stopportvurdering | Afventer destinationsresultat |

En overskridelse skal registreres som ikke bestået. Budgetter må ikke hæves uden en separat, begrundet kontraktændring.
