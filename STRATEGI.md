# Revideret strategi for motoren på Wii

## Status

Dette dokument er det reviderede arbejdsgrundlag for Session01spor01. Den foreløbige kontrakt revideres efter begge prototyper.

Den aktuelle stopportartefakt implementerer tre controllere, repræsentative figurer og fjender, gruppekamera i banegeometri, indlæsning og frigivelse samt målinger af MEM1, MEM2, billedtid og objekttal. Artefakten er bygget og automatisk valideret. Tre kolde starter på `1178 MS`, `218 MS` og `218 MS` samt tildeling på `9070 MS` er registreret. Koldstartgrænsen er bestået med maksimum `1178 MS`. Den nonstokastiske instans har rapporteret et fuldt forløb og positive subjektive vurderinger. De syv komplette resultatsider matcher dog det historiske tosekundersformat og ikke den aktuelle artefakts maskeformat. Den nonstokastiske instans har senere besluttet, at alle tidligere beståede målinger er gældende. Stopporten er bestået efter kravmatrixen i [VALIDERING.md](VALIDERING.md), og prototype A Reaktorvagt er åbnet. De historiske råværdier og metodebemærkninger bevares.

## Mål og afgrænsning

Motoren skal understøtte originale actioneventyr i tredjeperson på Wii med op til tre lokale spillere, ét fælles kamera og ét visningsområde. Enkeltspiller skal være fuldt spilbar. Kode og aktiver skal være originale.

Referencerne bruges kun til at identificere tekniske krav. Netværksspil, delt skærm og generel platformuafhængighed er ikke mål.

## 1. Fastlæg en foreløbig kontrakt og genbrugstesten

- Opdel systemerne i motorkerne, spilmoduler og indhold.
- Definér to små prototyper med mekanisk forskellige krav.
- Angiv hvad der tæller som genbrug: Nye data og spilmoduler er tilladt, mens omskrivning af simulation, rendering eller hukommelsesstyring betyder, at testen ikke er bestået.
- Fastlæg hvilke målinger der skal bruges: billedtid, MEM1 og MEM2, indlæsningstid, objekttal og controllerhåndtering.

Kontrakten er foreløbig og revideres efter begge prototyper.

## 2. Gennemfør maskinellets og kameraets stopport

Den minimale, belastede test er implementeret, og stopportvurderingen er lukket efter genbrugsbeslutningen i [VALIDERING.md](VALIDERING.md). Den dækkede:

- Tre controllere med spillertildeling, afbrydelse og genforbindelse.
- Repræsentativ grafik med figurer, fjender og effekter.
- En enkel gruppekameratest med tre figurer i realistisk banegeometri.
- Indlæsning og frigivelse af baner, lyd og filadgang.
- Forbrug af MEM1 og MEM2.

Hvis tre controllere eller det fælles kamera ikke fungerer tilfredsstillende, skal inddatalaget, valget af libogc, kameraet eller spildesignet ændres, før der bygges videre. En ændring af libogc eller værktøjskæden kræver ny test af hele kæden.

### Controllermåling og arbejdsro

- USB Loader GX commit `e25c4f3501ed957b7db73f79c51fdf00715ab2e2` kalder `WPAD_Shutdown()` i `AppCleanUp()` før `Disc_JumpToEntrypoint`. Den tidligere målte controllertildeling på `14649 MS` bevares som diagnostik. Den daværende tosekundersgrænse er bortfaldet og er ikke længere et ikke bestået resultat.
- Den nonstokastiske instans har observeret øjeblikkelig forbindelse efter A. De gamle afbrydelses- og genforbindelsestider inkluderede ventetiden før A og kan ikke bruges som gyldige fysiske responstider.
- Den aktuelle artefakt venter på kanalmaske `7` uden numerisk timeout for tildeling eller genforbindelse. HOME kan afbryde den indledende ventetid manuelt. Tiderne måles og registreres uden skjulte grænser, og controllerfunktionen skal vurderes subjektivt. Syntetisk spillertildeling og stille budgetændringer er ikke tilladte løsninger.
- Coverdiagnostikken er også parkeret for destinationsarbejde. DiscID, coverstier og visning i listevisning og carouselvisning er dokumenteret. Kildeanalysen har lokaliseret en mulig tabt opvågning i den asynkrone billedkø, som gitteret bruger. Værtsmodellens fem tilfælde er bestået, herunder tre for den semaforbaserede rettelsesmodel. Den konkrete patch er kontrolleret med devkitPPC, men den fysiske årsag og patchens virkning er endnu ikke bevist.

## 3. Byg prototype A som et komplet udsnit for én spiller

Én kompakt bane skal indeholde indlæsning, bevægelse, kamera, kollision, kamp eller interaktion med en reaktiv modstander eller mekanisme, animation, lyd, brugerflade, gennemførelse eller fejl, kontrolpunkt samt frigivelse og genindlæsning.

Brug faste simuleringsskridt med interpolation og begrænset indhentning, enkel kollision og eksplicit adskillelse af spillerens og verdens tilstand. Etabler tidligt import af grafik, lyd og banedata. Mål ydeevnen fra starten, og indfør kun objektpuljer, hvor målinger viser et behov.

**Port:** Hele forløbet kan gentages inden for de foreløbige budgetter.

## 4. Bevis samarbejde i prototype A

Udvid til to og derefter tre spillere. Test fælles kamera i rigtige baner, deltagelse og udtræden under spil, controllerafbrydelse, genoplivning, kontrolpunkter, bløde afstandsgrænser og samling af gruppen.

Adskil fælles verdens tilstand fra personlig tilstand. Bevar fuld funktionalitet for én spiller, herunder løsninger på puslespil uden krav om flere spillere.

Test den definerede værste belastning med tre spillere og det aftalte maksimale antal fjender, projektiler, partikler og lyde.

**Port:** Kameraet skal være spilbart, ikke blot teknisk stabilt, og alle numeriske budgetter skal overholdes.

## 5. Bevis genbrug med prototype B

Byg et mekanisk anderledes udsnit med samme kerne, eksempelvis med større vægt på puslespil og interaktion samt andre evner og kamerakrav. Da lokalt samarbejde er en del af motorens mål, skal de fælles samarbejdssystemer også afprøves i B.

Flyt kun gentagne og stabile behov ind i motorkernen. To baner med samme mekanikker tæller ikke som bevis for genbrug.

**Port:** A og B kører på samme kerne uden væsentlige omskrivninger, og nyt indhold kan tilføjes gennem data og spilmoduler.

## 6. Udvid indholdet og optimer til sidst

Først når portene er bestået, udvides indholdet. Optimer efter målinger med ét visningsområde i GX, statiske displaylister, samlet dynamisk geometri, frasortering af usynlig geometri og detaljeniveauer.

Sæt lofter over fjender, projektiler, partikler og lyde. Undgå unødige allokeringer i de hyppigst kørte løkker, og gentag maskineltesten ved væsentlige ændringer.

**Færdigkriterium:** To mekanisk forskellige udsnit kører på samme kerne, samarbejdssystemerne er afprøvet i begge, og den definerede værste belastning med tre spillere holder de fastsatte budgetter på den fysiske Wii. Delt skærm kræver en separat prototype.

## Nuværende placering

- Trin 1 er dokumenteret i [KONTRAKT.md](KONTRAKT.md) med systemopdeling, prototyperne Reaktorvagt og Trykkammer, genbrugstest, Belastning S1 og foreløbige numeriske budgetter.
- Trin 2 er implementeret i den aktuelle stopportartefakt med DOL SHA256 `f3a00f4bd2d10fdad4882215574488eef7dcfd428300d29df2ed9739509cb935` og WBFS SHA256 `93129bce36e1a5ed405d30ad7fe13fc8a6cdd4d119bfc3de1b976c1ae2c34bcd`.
- Den lokale bygning, værtstests, sanitizere og de automatiske kontroller er bestået. To standardbygninger er byteidentiske, og standardartefakten blev genbygget byteidentisk efter det separate diagnostiske byg. RGB8rettelsen er destinationsbekræftet med farverige kasser og partikler efter det tidligere stop ved `GRAFIK START`. Den aktuelle artefakt har ingen numeriske grænser for tildeling eller genforbindelse. Tre kolde starter på `1178 MS`, `218 MS` og `218 MS` har bestået koldstartgrænsen med maksimum `1178 MS`; tildelingen målte `9070 MS` uden numerisk grænse. Den efterfølgende genbrugsbeslutning accepterer tidligere beståelser, og stopporten er lukket efter kravmatrixen i [VALIDERING.md](VALIDERING.md). Coveret er bekræftet i listevisning og carouselvisning; værtsmodellens fem tilfælde er bevaret som designhistorik, og en konkret betingelsesvariabelpatch er nu kontrolleret med fastlåste hashes, ren patchanvendelse og C++syntaks. Fuld loaderbygning og fysisk gittervisning er stadig ikke kontrolleret.
- Den tidligere pause om målestart er ophævet som beståelsesblokering. Den diagnostiske tildelingstid starter udtrykkeligt i `main()` og registreres uden numerisk grænse. Det tidligere bestilte generelle måleforløb er trukket tilbage efter genbrugsbeslutningen. Genbruget gælder denne stopportvurdering og fritar ikke væsentlige senere ændringer for ny regression efter strategien.
- En overskridelse af et gældende budget skal registreres som ikke bestået og må ikke skjules gennem en stille budgetændring. Den nonstokastiske instans har rapporteret controllerfunktionen som tilfredsstillende og kameraet som spilbart; udsagnene indgår i det accepterede grundlag efter genbrugsbeslutningen.
- Stopporten er lukket efter den udtrykkelige genbrugsbeslutning og kravmatrixen i [VALIDERING.md](VALIDERING.md). Prototype A Reaktorvagt er åbnet. Dens checkpoint etablerer den portable kerne, deterministiske banedata, værtstestede kamp-, kollisions-, kontrolpunkts- og fjendeforløb samt en separat Wii programdel med GX, ASND og direkte discadgang. Controllervalg og genforbindelse, inddatakanter, siglinje, hændelseslyd, numeriske datagrænser, cachede navigation og diagnostiske målinger er rettet og regressionstestet. Kold og varm indlæsning starter ved deres faktiske signaler, rå måleprøver bevares kronologisk, og de første tre resultater for varm genindlæsning og frigivelse har separate serier. Sejr- og tabtilstande fryser nu klokke og angrebstimer, mens den døde fjende udelades fra HUD og GX-vertexstrømmen. DOL, WBFS og PPCkernearkiv er bygget byteidentisk og pakkevalideret. Den nonstokastiske instans har fysisk bekræftet kontrolpunktsheling og efterfølgende rapporteret ”Afprøvning: Al lyd OK” på WBFS SHA256 `4036de9a5710f20e714e6609ecb803efbcdb8f58d21208d9d30b26adc0b414ef`. De fire tidligere baggrundsloops er fjernet, og otte hændelseslyde bevares på stemme 4–11. Artefaktcommit for standardpakken er `1c053da9f2819b105550ce1f7b53a0e869a1fa9f`. To fysiske piloter med `GRFP04` er mislykkedes: Først med `EKSPORT FEJL: USB MONTERING` under IOS 53 og derefter med `USB ENHED` under IOS 58. Den efterfølgende tidlige diagnose gav `USB DIAG INGEN 0`. Retry gav også `USB DIAG INGEN 0`. Den tidligere IOS 58-diagnose viste fejlet `OH0`-åbning, intern Bluetooth-radio `057E:0305` på `OH1` og tom offentlig liste. Port 1-forsøget var ikke entydigt, fordi loaderen var konfigureret med `USBPort = 0`, og menuforløbet ikke var afklaret; se [GXMENUER.md](GXMENUER.md). Den nye IOS 53-diagnostik fra artefaktcommit `5e4d559f8f6336eca958f79d817e534f158a7020` har build-ID `944F24498A156B32` og WBFS SHA256 `224e264315c66dd39ad937d1697a4938c4f13da50643bb177fe6f7b69f6578d4`. To nye bygninger, portable tests, sanitizere og hashkontroller er bestået. Den er endnu ikke fysisk afprøvet. Serviceforløbet er eksekveret, og computerkontrollen har bekræftet intakt partition, korrekte WBFS-hashes og bevaret backup. De nyeste rapporter viser, at HDD-detektion under start mod GX-menu2 timer ud efter cirka 20 sekunder og returnerer til GX-menu1. GX-menu1s Hard Drive Settings viste samtidig FAT32-partitionsdata for 28,9 GB i port 0 uden at bevise montering; se [GXMENUER.md](GXMENUER.md). `Hard Drive Settings` viser `FAT32 (28.9…)`, `USB Port: 0` og `Mount USB at launch: ON`; `Loader Settings` viser IOS 249 for både loader og spil. To andre pinde er også rapporteret med opstartsfejl, men det beviser ikke en fælles årsag. Tidligere B-fortolkninger er ikke gældende som fysiske konklusioner efter den rettede menuidentifikation, og der bestilles ikke nye B-forsøg. Den sjette aflæsning fandt den fulde loaderkandidat med `meta.xml` mærket `r1272` og `GXGlobal.cfg` på `/run/media/cric/disk`. De efterfølgende leverede DOL-filer er analyseret offline: `boot.dol` har verificeret indlejret revision `1272` og commit-ID `e25c4e5` med kildereference `e25c4e5b4aecaedafb9597b74f86f3ef1a06b8fb`, mens `boot_non480pfix.dol` er en separat ældre `r1272`-familiebygning med uafklaret præcist commit. Det er ikke bevist, at nogen af filerne var den kørende loader i den aktive startkæde under den fysiske fejl. Den første [NANDkontrol](NANDKONTROL.md)-version gav rå direkte ISFS-fejl `-102` og `-106`. Version 1.2 aflæste efterfølgende `UNEO` via ES, og version 1.3 dokumenterede aktiv IOS 58/revision 6176, men resterende RSA-2048-parserfejl. [NANDkontrol](NANDKONTROL.md) version 1.4 er fysisk valideret med aktiv IOS 58/revision 6176 samt 19 poster for IOS 58 og 26 for IOS 249. Den fysiske [TMDeksport](TMDEKSPORT.md) version 1.0 er analyseret. EHCI-modulet matcher d2x v10 beta52 direkte, og syv fælles moduler understøtter IOS 56-basefamilien, men præcis baseversion og USB-funktion er ikke bevist. Den fejlmærkede IOS 58-post er registreret som IOS 56 v5662. Version 1.1 med korrekt title-ID er bygget byteidentisk med 24 beståede portable tests, men ikke installeret. Der bestilles ingen ny eksport eller cIOS-ændring. [IOS249Kontrol](IOS249KONTROL.md) er bygget reproducerbart med 22 portable tests, asynkrone direkte USB-kald og 5.000 ms-deadlines, men ikke installeret eller fysisk kørt. Der bestilles ingen formatering, systemopdatering, indstillingsændring eller måledata. Standardartefakten `GRFP03` ændres ikke, fulde kontraktmålinger forbliver lukkede, og lyd og kontrolpunkt skal ikke gentestes. Samarbejdsudvidelsen, prototype B og indholdsudvidelsen er ikke åbnet og har stadig egne porte.
- [Priiloader](PRIILOADER.md) er registreret med Priiloader v0.9 `r0x03225439`, `IOS v80`, `Systemmenu v514` og bekræftet RESET under opstart. Indstillingssiden viser `Autoboot: Installed File`, `Return to: System Menu` og `Use System Menu IOS: on`. Filidentiteten for `Installed File` og en eventuel NAND-backup er ikke dokumenteret. En tidligere B-retur er rapporteret, men menuidentiteten er ikke entydig efter revisionen. Priiloader kan give adgang til skrivebeskyttede diagnoser og en ekstra genoprettelsesvej, men fjerner ikke risikoen ved IOS-genindlæsning. [TMDeksport](TMDEKSPORT.md) registrerer nu beta52’s commitdato `2012-12-22T18:09:46Z`, nyere udgivelser og Archive.org-samlingens verificerede proveniens. Modifikationens dato og præcise cIOS-base er stadig ubekræftede. Den offline analyse er gennemført uden IOS-skift; IOS249Kontrol er ikke installeret eller fysisk kørt, og der bestilles ingen opgradering, indstillingsændring eller anden fysisk handling.
- [GXMENUER.md](GXMENUER.md) er den gældende menuidentifikation og offline kildeanalyse: `_DSF7454.JPG` er original Wii-menu, `_DSF7453.JPG` er GX-menu1, og `_DSF7456.JPG` er GX-menu1s Hard Drive Settings. Den nonstokastiske instans har direkte bekræftet GX-menu1 som bannergrid med NAND-kanaler og GX-menu2 som spillisten. Den seneste rapport er fejlet USB-detektion i port 0 ved valg af GX-menu1, så GX-menu2 ikke nås. Settings viser partitionsdata uden at bevise montering. Den analyserede binærfil lader timeout eller B fortsætte til `MountAllUSB(false)` uden direkte retur; en senere WBFS-fejl kan give intern NAND-kanallisteovergang, mens DIP-fejl kan give ekstern System Menu-retur. Kilden adskiller `gameDisplay` fra `LoaderMode`: visningsknapper ændrer ikke titelkilder, mens valg af Wii-spil med tom fuld spilliste kan kalde `WBFS_Init()` og ved fejl vende tilbage til NAND. Denne kildevej er ikke bevist som den fysiske fejlgren. `boot.dol` er binært identificeret med revision `1272`, commit-ID `e25c4e5` og kildereference `e25c4e5b4aecaedafb9597b74f86f3ef1a06b8fb` gennem disassemblerede funktionskald; `meta.xml` er reproduceret byteidentisk fra samme commits byggescript. Den alternative DOL er holdt adskilt som ældre `r1272`-familie med uafklaret commit. Hverken aktiv startkæde, oprindelig starttilstand eller fysisk USB-grundårsag er bevist. Maskinkoden verificerer to mulige USB-forsøg ved `0x80b99bdc` og `0x80b99e60` med mellemliggende `Settings.Load()` og betinget genindlæsning til IOS 249, men ikke hvilken gren den fysiske kørsel fulgte. Den nye offlinemodel for menuerne har 12 beståede tests. Der bestilles ingen portskift, B-forsøg, indstillingsændringer, IOS-genindlæsning, yderligere DOL-upload, `arguments.txt` eller anden fysisk handling.
- [LOADEROBSERVATION.md](LOADEROBSERVATION.md) er det nyere servicecheckpoint for GX-menu2. Den stokastiske symbolsyntetisator har forberedt et reproducerbart patch, som viser `DIAG1` eller `DIAG2` med aktiv IOS og revision ved det andet USB-kaldsted, venter 60 sekunder og derefter bruger normal loaderretur. Tre identificerede skrivekald er blokeret statisk, og backup samt gendannelse er automatiseret. 18 portable tilfælde og uafhængig devkitPPC-disassemblering er bestået. Artefakten er ikke installeret eller fysisk kørt, og hverken filskrivebeskyttelse, normal fysisk retur eller aktiv startkæde er bevist. Den præcise procedure kræver separat godkendelse. Licens og ret til videredistribution er uafklaret, så den afledte DOL kun ligger til gennemsyn i et udkast til pull request og ikke i `main`. Prototype A’s eksportport, coversporet og de øvrige lukkede porte ændres ikke.
