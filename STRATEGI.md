# Revideret strategi for motoren på Wii

## Status

Dette dokument er det reviderede arbejdsgrundlag for Session01spor01. Den foreløbige kontrakt revideres efter begge prototyper.

Den aktuelle stopportartefakt implementerer tre controllere, repræsentative figurer og fjender, gruppekamera i banegeometri, indlæsning og frigivelse samt målinger af MEM1, MEM2, billedtid og objekttal. Artefakten er bygget og automatisk valideret, men endnu ikke målt på destinationsmaskinellen. Prototype A må ikke påbegyndes, før stopporten er dokumenteret som bestået.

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

Den minimale, belastede test er implementeret og skal nu gennemføres på den fysiske Wii. Den dækker:

- Tre controllere med spillertildeling, afbrydelse og genforbindelse.
- Repræsentativ grafik med figurer, fjender og effekter.
- En enkel gruppekameratest med tre figurer i realistisk banegeometri.
- Indlæsning og frigivelse af baner, lyd og filadgang.
- Forbrug af MEM1 og MEM2.

Hvis tre controllere eller det fælles kamera ikke fungerer tilfredsstillende, skal inddatalaget, valget af libogc, kameraet eller spildesignet ændres, før der bygges videre. En ændring af libogc eller værktøjskæden kræver ny test af hele kæden.

### Startlagsspærring og arbejdsro

- USB Loader GX commit `e25c4f3501ed957b7db73f79c51fdf00715ab2e2` kalder `WPAD_Shutdown()` i `AppCleanUp()` før `Disc_JumpToEntrypoint`. Den efterfølgende controllertildeling på `14649 MS` overskred grænsen på `2000 MS`. De målte init-tider på `29 MS` for VIDEO, `2 MS` for WPAD og `1 MS` for GX viser, at GX ikke er årsagen til den lange ventetid.
- Den nonstokastiske instans har observeret øjeblikkelig forbindelse efter A. De gamle afbrydelses- og genforbindelsestider inkluderede ventetiden før A og kan ikke bruges til at vurdere kontraktens responstider.
- Der skal ikke indsamles flere data på den uændrede startkæde. Næste implementering skal ændre selve startoverdragelsen eller inddatalaget. Flytning af `boot_start`, udeladelse af nødvendig vækningstid, syntetisk spillertildeling eller en stille budgetændring er ikke tilladte løsninger.
- Coverdiagnostikken er også parkeret for destinationsarbejde. DiscID, coverstier og visning i listevisning og carouselvisning er dokumenteret. Kildeanalysen har lokaliseret en mulig tabt opvågning i den asynkrone billedkø, som gitteret bruger, og værtsmodellens to tilfælde er bestået; den fysiske årsag er endnu ikke bevist.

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
- Trin 2 er implementeret i den aktuelle stopportartefakt med DOL SHA256 `176db28ff8d0d8cb5467f3082f5e7cf7277c050994c528bea511aed5503bbc87` og WBFS SHA256 `aa014d46c969e9e9f95faae71286cfe4d69122d0eb53fc0f794804acb1c14173`.
- Den lokale bygning, værtstests, sanitizere og de automatiske kontroller er bestået. RGB8-rettelsen er destinationsbekræftet med farverige kasser og partikler efter det tidligere stop ved `GRAFIK START`. Den foregående diagnostiske artefakt gennemførte `6000/6000` billeder og `9/9` controllerforløb med beståede objektive kamera- og øvrige numeriske målinger, men controllertildelingen på `14649 MS` overskred grænsen. Dens responstider inkluderede ventetid før A og er metodeugyldige. Den efterfølgende artefakt med tidlig WPAD gav fire modtagne timeoutsider ved `2010 MS`; WPAD var klar efter `230–250 MS`, men kanaltiderne overskred grænsen. Standardartefakten er ren uden diagnostiske frame-markører. Den aktuelle version fryser `assignment_mask` ved tildeling og timeout og markerer, at kanaltider kan ligge senere. Det retter præsentationen, men ikke startarkitekturen, og har intet destinationsresultat. Coveret er bekræftet i listevisning og carouselvisning; værtsmodellens to tilfælde for den mulige synkroniseringsfejl i billedkøen er bestået, og den videre kontrol afventer en konkret loaderrettelse.
- Destinationsarbejdet er parkeret, og den nonstokastiske instans har valgt `Uafklaret — pause` for målestarten. Der gennemføres ingen nye målinger eller manuelle tests, før det er afklaret, om de 2 sekunder skal regnes fra loaderens START eller fra `main()`. Kildeanalysen og regressionstesten bevarer det nuværende målepunkt uden at godkende det som kontraktens endelige startpunkt.
- En overskridelse skal registreres som ikke bestået og må ikke skjules gennem en stille budgetændring.
- Stopporten er ikke bestået. Prototype A, samarbejdsudvidelsen, prototype B og indholdsudvidelsen er derfor ikke åbnet.
