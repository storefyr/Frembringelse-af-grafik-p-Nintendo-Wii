# Foreløbig motorkontrakt og genbrugstest

## Status og anvendelse

Dette dokument fastlægger trin 1 i [STRATEGI.md](STRATEGI.md). Kontrakten er foreløbig og revideres efter prototype A og prototype B. Numeriske værdier er forslag til målbare porte, ikke dokumenterede målinger på destinationsmaskinellen.

En overskridelse af et gældende budget skal registreres som et ikke bestået resultat. Et budget må ikke hæves for at gøre et fejlet forsøg bestået uden en særskilt og begrundet kontraktrevision.

**Revision af controllerbudgetterne:** Den nonstokastiske instans har besluttet, at de tidligere numeriske grænser på 2 s for indledende controllertildeling og genforbindelse bortfalder. Tiderne skal fortsat registreres som diagnostik, men der er ingen numerisk beståelsesgrænse for disse to områder. Om controllerfunktionen er tilfredsstillende skal vurderes og registreres separat af den nonstokastiske instans. Øvrige budgetter er uændrede.

**Revision af bevisvurderingen:** Den nonstokastiske instans har besluttet, at alle målinger, der tidligere har passeret kravene, er gældende. Tidligere beståede resultater må genbruges på tværs af artefakter ved lukning af stopporten. Beslutningen ændrer ikke rå målinger eller budgetter og dokumenteres krav for krav i [VALIDERING.md](VALIDERING.md). Det tidligere bestilte generelle måleforløb er derfor trukket tilbage. Genbruget gælder denne stopportvurdering og fritar ikke væsentlige senere ændringer for ny regression efter strategien.

## 1. Systemopdeling

| Område | Ansvar | Udtrykkelig grænse |
| --- | --- | --- |
| Motorkerne | Faste simuleringsskridt, interpolation, fælles verdens tilstand, hukommelsesarenaer, indlæsning og frigivelse, filadgang, gengivelse med GX i ét visningsområde, gruppekamera, controllertildeling og lydstemmer | Kernen må ikke kende banenavne, fjendetyper, puslespilsløsninger eller andre indholdsspecifikke regler |
| Spilmoduler | Spillerbevægelse, kamp, fjendeadfærd, puslespil, interaktion, baneregler, kontrolpunkter, genoplivning, brugerflade og samarbejdsregler | Modulerne må ikke erstatte kernens simulation, driver til GX eller hukommelsesstyring |
| Indhold | Banegeometri, kollisionsdata, figurer, teksturer, animationer, lyde, tekster, brugerfladens udformning og justerbare værdier | Indhold skal kunne ændres uden ændring af programkode og må ikke indeholde spillogik |

Kun gentagne og stabile behov må flyttes ind i motorkernen. Fælles samarbejdsfunktioner skal afprøves i begge prototyper, før de registreres som stabile dele af kernen.

## 2. Fælles teknisk udgangspunkt

- Destinationsmaskinellen er Nintendo Wii PAL med 50 Hz og ét fælles visningsområde.
- Simuleringens nominelle skridt er 20 ms. Interpolation og begrænset indhentning specificeres nærmere i prototype A.
- Op til tre lokale controllere kan tildeles hver sin spiller. Enkeltspiller skal altid være fuldt spilbar.
- Fælles verdens tilstand skal være adskilt fra hver spillers personlige tilstand.
- Motorkernen skal fra prototype A bygges som et deterministisk statisk arkiv med registreret SHA256.
- Netværksspil, delt skærm og generel platformuafhængighed er uden for kontrakten.
- Kode, grafik, lyd, baner og øvrige aktiver skal være originale.

## 3. Prototype A: Reaktorvagt

### Mekanisk krav

Prototype A skal være et komplet, kompakt actionudsnit med realtidsbevægelse og kamp:

- Én kompakt bane med indlæsning, frigivelse og genindlæsning.
- Tredjepersonsbevægelse, enkel kollision og kameraopfølgning.
- Ét nærkampsangreb og én reaktiv fjende med patruljering, forfølgelse og angreb.
- Spiller og fjende skal have helbred, og træf samt skade skal registreres.
- Animation, lyd, brugerflade, kontrolpunkt samt tydelig gennemførelse og fejltilstand.
- Faste simuleringsskridt med interpolation og højest to indhentningsskridt pr. billede.

### Afgrænsning

Prototype A skal ikke have inventar, vedvarende lagring, netværksspil, delt skærm eller procedurelt genererede baner. Omfanget er én bane, én spillertype og én fjendetype.

### Senere samarbejdsudvidelse

Samme bane skal derefter afprøves med to og tre spillere, fælles kamera, deltagelse og udtræden, controllerafbrydelse, genoplivning, kontrolpunkter, bløde afstandsgrænser og samling af gruppen. Enkeltspillerforløbet skal fortsat kunne gennemføres uændret.

## 4. Prototype B: Trykkammer

### Mekanisk krav

Prototype B skal bruge samme kerne, men have et mekanisk anderledes puslespilsudsnit:

- Ét kompakt kammer uden kamp.
- Ét flytbart objekt, trykplader, en tidsstyret dør og en afhængig sekundær mekanisme.
- Spilleren skal kunne bære, placere og aktivere objektet gennem en interaktionsknap.
- Kameraet skal kunne holde både spiller og aktivt puslespilsobjekt i samme visning samt håndtere vertikal banegeometri.
- Enkeltspiller skal have en fuldt gennemførlig løsning. To og tre spillere skal kunne afprøve en samarbejdsvariant med samtidige pladeaktiveringer uden at fjerne enkeltspillerløsningen.
- Deltagelse, udtræden, fælles verdens tilstand, kontrolpunkter og gruppekamera skal afprøves i prototype B.
- En separat belastningsprofil for puslespil og samarbejde skal fastlægges, før prototype Bs port bedømmes.

### Afgrænsning

Prototype B skal ikke have fjender, projektiler, kamp eller en kopi af prototype As bane. Omfanget er ét kammer, én objekttype, to pladetyper og én dør.

### Hvorfor prototyperne er forskellige

Prototype A kræver realtidsbevægelse, kollision, kamp og fjendeadfærd. Prototype B kræver objektmanipulation, tilstandsafhængige mekanismer og andre kameraprioriteter. To baner med samme mekanikker opfylder ikke genbrugstesten.

## 5. Genbrugstest

### Tilladt

- Nye banedata, grafik, lyd og justeringsværdier.
- Nye spilmoduler for kamp, fjender, puslespil og baneregler.
- Nye indholdspecifikke kameraregler i spilmodulerne.
- Isolerede fejlrettelser og dokumenterede udvidelser af fælles grænseflader.

### Ikke bestået

- Omskrivning af simulation, gengivelse med GX eller hukommelsesstyring.
- Kopiering af kernens systemer ind i et spilmodul for at undgå genbrug.
- Indholdsspecifikke banenavne, fjendetyper eller puslespilsløsninger i motorkernen.
- En prototype B, der kun ændrer banedata men genbruger prototype As mekanikker.

### Gennemførelse og bevis

1. Prototype A bygges, og kernens kildefiler samt det deterministiske statiske kernearkiv registreres med SHA256.
2. Prototype B oprettes med nye spilmoduler og indhold oven på samme kerne.
3. Kernens ændringsoversigt og kontrolsummer sammenlignes mellem A og B.
4. Et uændret kernearkiv er det stærkeste bevis. En ændret kontrolsum kræver gennemgang af ændringsoversigten og fornyet fuld regressionstest af prototype A.
5. Fejlrettelser skal være isolerede og dokumenterede. Fællesudvidelser, der kun tilføjer funktioner, skal begrundes med observerede behov i begge prototyper.
6. Resultatet registreres i [VALIDERING.md](VALIDERING.md) med commitidentifikatorer, kontrolsummer, ændringsoversigt og regressionstestresultater for både A og B.

Genbrugstesten er først bestået, når begge prototyper kører, samarbejdssystemerne er afprøvet i begge, og ingen forbudt omskrivning er fundet.

## 6. Defineret værste belastning: Belastning S1

Belastning S1 anvendes i stopporten og i prototype As samarbejdsudvidelse. Prototype B bruger en separat belastningsprofil. S1 defineres som:

| Ressource | Samtidigt aktivt minimum |
| --- | ---: |
| Lokale spillere | 3 |
| Fjender | 12 |
| Projektiler | 32 |
| Partikler | 256 |
| Lydstemmer | 16 |

Alle ressourcer skal være samtidigt aktive i mindst 60 på hinanden følgende billeder. Testbanen skal indeholde repræsentative figurer, fjender, effekter og realistisk geometri for gruppekameraet. Objekttallene er både krævet samtidighed og lofter for planlægning, ikke en opfordring til unødige allokeringer.

## 7. Målinger og foreløbige budgetter

Målingerne skal udføres på den fysiske Wii med den versionsstyrede artefakt. Metode, timeropløsning, arenagrænser og sammenfatning af måledata skal registreres sammen med resultatet.

| Område | Målemetode | Foreløbigt budget |
| --- | --- | --- |
| Billedtid | Arbejdstid fra simuleringens start til afsluttet kopiering med GX uden ventetid på vertikal synkronisering samt intervallet mellem fremviste billeder over 6.000 billeder i S1 | 95. percentil af arbejdstiden højest 16 ms, 99. percentil højest 20 ms, maksimum højest 40 ms. Højest 1 % af billedintervallerne må være 40 ms eller længere |
| MEM1 | Fri arena og programmets allokeringers højvandsmærke i S1 | Mindst 4 MiB fri MEM1 efter initialisering og indlæsning |
| MEM2 | Fri arena og programmets allokeringers højvandsmærke i S1 | Mindst 8 MiB fri MEM2 efter initialisering og indlæsning |
| Hukommelsesstabilitet | Samme udgangstilstand før og efter ti indlæsninger og frigivelser | Varig reduktion af fri hukommelse højest 64 KiB pr. arena |
| Objekttal | Optælling af aktive objekter pr. billede under S1 | Alle værdier i afsnit 6 skal være samtidigt aktive i 60 billeder uden allokeringsfejl eller overskredne lofter |
| Kold indlæsning | Fra indlæsningssignal til første interaktive billede efter kold start, den største værdi af tre målinger | Højest 10 s |
| Varm genindlæsning | Fra frigivelse til første interaktive billede med allerede indlæste fællesdata, maksimum af tre kørsler | Højest 5 s |
| Frigivelse | Fra frigivelsessignal til banens ressourcer er frigivet, maksimum af tre kørsler | Højest 1 s |
| Controllertildeling | Tid fra stopportartefaktens `main()` til tre spillere med entydig controllertildeling | Registreres uden numerisk grænse og indgår i den separate subjektive vurdering |
| Controllerafbrydelse | Tid fra fysisk afbrydelse til registreret inaktiv spiller | Højest 500 ms |
| Genforbindelse af controller | Tid fra genforbindelse til gendannet entydig spillertildeling | Registreres uden numerisk grænse og indgår i den separate subjektive vurdering |
| Inddatasvar | Tidsstemplede knaptryk og simuleringssvar under S1 | 95. percentil af svartiderne højest tre simuleringsskridt |
| Gruppekamera | Synlighed og kollision for tre aktive spillere på en fast testrute | Alle aktive spillere synlige i mindst 95 % af billederne, ingen sammenhængende fuld tildækning over 1 s, kameraet må ikke forblive inde i geometri over 100 ms |

Den nonstokastiske instans har fastlagt, at koldstartkravets maksimum er den største værdi af tre målinger og ikke et loft over antallet af programstarter. Yderligere diagnostiske starter ændrer ikke den registrerede series maksimum.

1 MiB er 1.048.576 byte. De faktiske arenagrænser for MEM1 og MEM2 skal registreres, så systemreservationer ikke fejltolkes som motorforbrug. Controllerafbrydelse og genforbindelse skal gentages tre gange pr. controller.

Tekniske kameramålinger er ikke alene tilstrækkelige. Den nonstokastiske instans skal separat vurdere, om kameraet er spilbart under bevægelse, kamp og samling af gruppen. Den nonstokastiske instans skal også vurdere, om tildeling og genforbindelse fungerer tilfredsstillende; de registrerede tider uden numeriske grænser er diagnostik og ikke alene et beståelsesbevis.

## 8. Næste artefakt: testen for stopporten

Næste artefakt er en minimal, belastet test for stopporten og ikke prototype A. Testen skal:

- Implementere Belastning S1 og måle alle budgetter i afsnit 7.
- Vise repræsentative figurer, fjender og effekter med GX.
- Afprøve tre controllere med tildeling, afbrydelse og genforbindelse.
- Afprøve gruppekameraet med tre figurer i realistisk banegeometri.
- Indlæse og frigive bane, grafik, lyd og filadgang samt gentage forløbet ti gange.
- Håndtere en manglende fil uden frysning eller hukommelseslækage og med en tydelig fejlmeddelelse.
- Registrere MEM1, MEM2, billedtid, indlæsningstid, objekttal og controllerhåndtering.

Hvis tre controllere eller det fælles kamera ikke fungerer tilfredsstillende, skal inddatalaget, valget af libogc, kameraet eller spildesignet ændres, før prototype A påbegyndes. En ændring af libogc eller værktøjskæden kræver ny test af hele kæden.
