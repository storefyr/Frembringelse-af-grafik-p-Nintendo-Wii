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
- Trin 2 er implementeret i den aktuelle stopportartefakt med DOL SHA256 `1046668258eb6fbf8d104ea690e588ef3f85acf6e513b36c7dfc1d9edf7bde5f` og WBFS SHA256 `843741f050b19a9917c479c2f6dd9af95a0f75ac66f25af89a8cd06413feedc8`.
- Den lokale bygning og de automatiske kontroller er bestået. Tidligere artefakter viste DI-initfejl, low-memory-FST-fejl og frysning. Statusversionen blev ved med at vise sidste lydblok `00084000 22560: 0 MS` uden at afsløre det præcise stopsted. Den aktuelle fejllokaliseringsversion registrerer IOS-submission og callback, fil-, parse- og ASND-trin samt første simulation, kamera, grafik og billedkopi. Dens ekstra billedpræsentationer udelukker den fra at bestå tidsbudgetterne. En bygning alene lukker ikke porten.
- Den nonstokastiske instans skal følge [STOPPORT.md](STOPPORT.md), arkivere alle resultatsider, gennemføre tre kolde starter og vurdere kameraets spilbarhed.
- En overskridelse skal registreres som ikke bestået og må ikke skjules gennem en stille budgetændring.
- Stopporten er ikke bestået. Prototype A, samarbejdsudvidelsen, prototype B og indholdsudvidelsen er derfor ikke åbnet.
