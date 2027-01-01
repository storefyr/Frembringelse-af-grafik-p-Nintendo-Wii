# Stopporttest på fysisk Wii

## Formål og aktuel status

Dette program er den minimale, belastede test for strategiens trin 2. Det afprøver kravene i [KONTRAKT.md](KONTRAKT.md) afsnit 7 og 8, før prototype A må åbnes.

**Aktuel kontraktrevision:** Den nonstokastiske instans har ladet de tidligere tosekundersgrænser for indledende controllertildeling og genforbindelse bortfalde. Tiderne registreres fortsat som diagnostik fra `main()`, men der er ingen numerisk beståelsesgrænse for dem. Controllerfunktionen skal vurderes subjektivt. Afbrydelsesgrænsen på 500 ms, inddatasvar og de øvrige budgetter er uændrede.

Den aktuelle artefakt har følgende identitet:

```text
f3a00f4bd2d10fdad4882215574488eef7dcfd428300d29df2ed9739509cb935  stopport.dol
93129bce36e1a5ed405d30ad7fe13fc8a6cdd4d119bfc3de1b976c1ae2c34bcd  stopport [GRFP02].wbfs
d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b  GRFP02.png
```

Artefaktcommit for DOL og WBFS: `230041794e5929ab8c8b67ff6a7c924292f29d07`.
Covercommit: `93cfdf589ace4777c9564ac2eaf2fcf560985478`.

Bygning, værtstests, sanitizere, FST-validering og WIT-verifikation er bestået for den aktuelle kilde. To fulde standardbygninger gav byteidentiske filer uden diagnostiske frame-markører. Den separat byggede diagnostiske DOL har SHA256 `be7b6c566fd1498cd1ae585c71b1f290a927b51d06f1cbf0e6ae8057be379e5c`; standardartefakten blev derefter genbygget byteidentisk. Den aktuelle artefakt har tre kolde starter på `1178 MS`, `218 MS` og `218 MS` samt tildeling på `9070 MS`. Koldstartgrænsen er bestået med maksimum `1178 MS`. Den nonstokastiske instans har rapporteret et fuldt forløb og positive subjektive vurderinger, men de syv komplette resultatsider matcher det historiske tosekundersformat og ikke den aktuelle artefakts maskeformat. De numeriske slutværdier for netop denne hash er derfor ikke dokumenteret i det gennemgåede materiale; historiske resultater er arkiveret i [VALIDERING.md](VALIDERING.md) og kan ikke overføres.

Programmet venter på kanalmaske `7` uden numerisk timeout. HOME under ventetiden registrerer en manuel afbrydelse, initialiserer GX og åbner resultatside 5. `assignment_mask` fryses ved både klar tildeling og manuel afbrydelse. Controllermålingen bruger WPADs radiotilstande uden operatørmarkering og registrerer WPAD-klar-tid samt første klare tid for hver kanal. Genforbindelsestider skal være gyldigt målt, men har ingen numerisk maksimumgrænse.

Tidligere artefakters timeouts og vurderinger mod de daværende grænser bevares som historik i [VALIDERING.md](VALIDERING.md). De er ikke gældende beståelseskriterier for den aktuelle artefakt. Den nonstokastiske instans har rapporteret et fuldt destinationsforløb og positive subjektive vurderinger. De tilgængelige komplette sider har dog historisk resultatformat og dokumenterer ikke den aktuelle hash numerisk. Stopporten er ikke samlet bestået, fordi de øvrige numeriske slutværdier og en entydig artefakttilknytning ikke er registreret. Tidligere modtagne resultater er registreret og skal ikke sendes igen. De tre kolde starter er registreret som beståede.

RGB8rettelsen fra den tidligere GXfejl er bevaret. Standardversionen er den rene måleartefakt. Diagnostiske statuskald, markørlinjer og ekstra billedpræsentationer er kun med i bygget `GRAFIK_DIAGNOSTIC=1 ./scripts/byg_grafik.sh`. Den diagnostiske variant bruges kun til fejllokalisering; dens ekstra præsentationer påvirker kolde og varme indlæsningstider og må ikke bruges til at bestå kontraktens tidsbudgetter.

Programmet viser sin egen resultatoversigt, men den samlede port forbliver afventende, fordi de numeriske slutværdier for netop den aktuelle WBFS ikke er transskriberet i det gennemgåede bilagmateriale. Den rapporterede gennemførelse og de positive subjektive udsagn er bevaret i [VALIDERING.md](VALIDERING.md) med udtrykkeligt artefaktforbehold.

## Næste nødvendige destinationsvalidering

De tidligere komplette sider er historiske eller byteidentiske duplikater, og de aktuelle numeriske slutværdier mangler. Ét nyt komplet forløb på WBFS `93129bce36e1a5ed405d30ad7fe13fc8a6cdd4d119bfc3de1b976c1ae2c34bcd` er derfor strengt nødvendigt for at afgøre de objektive krav. Flere løse aflæsninger bestilles ikke.

Før start kontrolleres den monterede USBfil uden ændringer:

```bash
sha256sum "/run/media/cric/WII/wbfs/stopport [GRFP02].wbfs"
```

Forventet SHA256 er `93129bce36e1a5ed405d30ad7fe13fc8a6cdd4d119bfc3de1b976c1ae2c34bcd`. Hvis hashværdien stemmer, skal filen ikke geninstalleres. Derefter gennemføres ét sammenhængende forløb efter trin 1–5 nedenfor. Der trykkes ikke under sort skærm, og HOME, POWER og SYNC bruges ikke under målingen.

De tre kolde starter er allerede bestået. Side 7s generelle genstartsinstruktion skal ikke følges for denne artefakt. De rapporterede subjektive vurderinger genbruges, medmindre det nye forløb giver anledning til en ændret vurdering. Når den automatiske slutoversigt åbner, fotograferes alle syv sider som én ny serie. Side 5 skal vise `MASKE` og sidefoden uden numeriske grænser.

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
2. Kontrollerer, at SHA256 er `93129bce36e1a5ed405d30ad7fe13fc8a6cdd4d119bfc3de1b976c1ae2c34bcd`.
3. Opretter `wbfs`-mappen og kopierer filen sikkert til `wbfs/stopport [GRFP02].wbfs`.
4. Kontrollerer den kopierede fil igen og skriver `Stopportdestination: KLAR`, når alt er i orden.

En eksisterende fil med korrekt SHA256 genbruges. En afvigende fil overskrives ikke. Ved offlinebrug kan en allerede hentet fil angives med `--kilde "/sti/til/stopport [GRFP02].wbfs"`. Ved en bevidst opdatering fra en ældre eller afvigende WBFS tilføjes `--opdater`. Scriptet flytter da den eksisterende fil til en unik `kontrol-backup-`-mappe på USB-lageret, før den nye fil installeres. Uden dette udtrykkelige flag afvises opdateringen som hidtil.

Coveret kan installeres i samme kommando med `--cover-mappe "/sti/til/loaderens/2D"`. Mappen skal findes på forhånd og skal være den mappe, som USB Loader GX faktisk bruger til 2D-cover. Den fysiske loader viser `usb1:/apps/usbloader_gx/images/2D/` som 2D-sti og `usb1:/apps/usbloader_gx/images/` som 3D-sti. Scriptet opretter eller gætter ikke mappen. Det henter `GRFP02.png` fra covercommit `93cfdf589ace4777c9564ac2eaf2fcf560985478`, kontrollerer SHA256 `d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b` og afviser overskrivning af en afvigende fil. Ved offlinebrug angives coveret med `--cover-kilde "/sti/til/GRFP02.png"`.

Coveret er destinationsbekræftet synligt i listevisning og carouselvisning med DiscID `GRFP02`. Gittervisningen `_DSF7413.JPG` viste stadig `nocoverFlat.png`. Loaderens kilde og den fastlåste libogckilde viser en mulig tabt opvågning i den asynkrone billedkø, når genoptagelse kommer før suspendering. Værtsmodellen `tests/test_loader_queue_model.py` har fem beståede tilfælde: to for det mulige fejlforløb og tre for en semaforbaseret rettelsesmodel. Den beviser hverken fejlens forekomst på Wii eller en implementeret loaderrettelse. Coverdiagnostikken afventer stadig en konkret loaderændring og en separat minimal valideringsplan. Coverfilen og WBFS må ikke ændres uden et dokumenteret teknisk grundlag.

Der skal ikke bygges på den nonstokastiske instans’ maskinel. Bygning hører hjemme i den stokastiske symbolsyntetisators sandkasse eller på GitHub Actions. Når scriptet melder `KLAR`, skal kun disse fysiske trin udføres:

1. Afmonter USB-lageret sikkert fra computeren, og tilslut det til Wii-maskinellen.
2. Tilslut tre Wii-controllere, og tænd dem før programstart.
3. Sæt TV'ets lydstyrke lavt. Testen starter 16 samtidige lydstemmer.
4. Start filen som disc gennem USBLoader GX. Programmet åbner `/dev/di` og læser bootheader og FST gennem asynkrone IOS-kald uden low-memory-pegeren. Programmet anvender `TVPal576IntDfScale` ved PAL 50 Hz. Start ikke som DOL fra Homebrew Channel; den startform har ikke den åbnede discpartition, som læsningen forudsætter.

Under et IOS-kald viser skærmen trin, offset og ventetid. Notér den præcise fejllinje sammen med loaderversion, startmetode og IOS/cIOS-konfiguration. `DI_OPEN FEJLEDE` viser rå IOS-kode og AHB-værdi. `BOOT READ`, `BOOT ID`, `FST META`, `FST READ` og `FST PARSING` identificerer det efterfølgende trin. `FST META` viser rå metadata. `FST PARSING` viser offset, størrelse, parserens kilde-linje efter `L` og rodtype/postantal efter `R`. Den varige statuslinje viser sidste `BOOT OK`, `FST READ OK`, `FST OK` eller `FIL OK <sti>`, så læse- og parserforløb kan skelnes.

I det udtrykkelige diagnostikbyg `GRAFIK_DIAGNOSTIC=1` viser linje 16 den aktuelle fejllokaliseringsmarkør. Hvis billedet stopper, skal den nonstokastiske instans notere både linje 15, linje 16 og linje 17 samt undlade at trykke HOME. Mulige markører er `DI SUBMIT`, `DI CALLBACK`, `FIL OK`, `AUDIO PARSE START/OK`, `SCENE INIT START/OK`, `ASND INIT START/OK`, `ASND STEMME <nummer> START`, `ASND PAUSE START/OK`, `SCENE KLAR`, `SIMULATION START`, `KAMERA START`, `GRAFIK START/OK`, `BILLEDKOPI OK` og `FOERSTE BILLEDE OK`. Et nummer efter `ASND STEMME` og før `START` identificerer den præcise stemme. Hvis `DI SUBMIT` vises med løbende millisekunder, er IOS-kaldet indsendt og afventer svar. Hvis `DI CALLBACK` vises, er svaret modtaget.

Ved `DI TIMEOUT VED ...` efter 5.000 ms skal det viste trin og offset noteres. Så længe `IOS KALD AKTIV` og den løbende ventetid vises, er kaldet stadig udestående; HOME afslutter ikke programmet. Vent på IOS-svar, eller genstart Wii efter registrering. Når `TRYK HOME` vises, er det aktive læsekald afsluttet. HOME starter derefter `DI CLOSE` asynkront med samme timeoutbeskyttelse. Discdata må ikke erstattes med NAND-filer for at omgå en fejl. Den samlede læsevej er ikke destinationsbekræftet, før indlæsningen faktisk er gennemført på Wii.

## Betjening trin for trin

Den stokastiske symbolsyntetisator udfører bygning, analyser, arkivering, checkpoints og overvågning af CI. Den nonstokastiske instans skal kun medvirke til fysiske handlinger på Wii og controllere samt de subjektive vurderinger, som ikke kan automatiseres, og kun når handlingen er strengt nødvendig for en konkret validering. Allerede modtagne resultater og observationer genbruges og skal ikke rapporteres igen. Der skal ikke rapporteres efter hvert handlingssignal eller udføres dokumentationsarbejde under et forløb.

### 1. Controllertildeling og kold indlæsning

Programmet venter, til alle tre kanaler svarer med maske `7`. Der er ingen numerisk tidsgrænse eller automatisk tildelingstimeout. Tildelingstiden registreres som diagnostik fra `boot_start` i `main()`. `WPAD_Init()` kaldes efter `boot_start` og før `VIDEO_Init()`. GX initialiseres først efter klar tildeling eller manuel afbrydelse. HOME under ventetiden viser resultatside 5 og markerer kørslen som afbrudt; det er en manuel afbrydelse og ikke en skjult budgetgrænse.

USB Loader GX-kilden commit `e25c4f3501ed957b7db73f79c51fdf00715ab2e2` kalder `WPAD_Shutdown()` i `AppCleanUp()` under spilstart. Controllere, som var forbundet i loaderen, kan derfor være afbrudt, når stopportens `main()` starter. Der skal ikke trykkes under den sorte skærm. Det entydige handlingssignal er teksten `TRYK A NU PAA ALLE TRE CONTROLLERE`; A trykkes derefter én gang på hver controller. `WPAD KLAR` og kanaltiderne viser, hvad programmet faktisk har registreret. Der er ingen grund til gentagne blinde tryk eller til at skynde sig for at overholde en bortfaldet grænse. Maske `7` fortsætter til den kolde indlæsning. HOME kan bruges til at afbryde ventetiden manuelt.

Den kildebaserede startkæde fra loaderens `AppCleanUp()` gennem apploader, `Disc_JumpToEntrypoint()`, `__app_start`, `SYS_Init()` og `SYS_PreMain()` til `main()` er dokumenteret i [VALIDERING.md](VALIDERING.md). DOL’ens indgangspunkt er `__app_start` på `0x80003f00`, mens `main` ligger på `0x8000403c`. Regressionstesten `validate_measurement_start_documented()` forhindrer en udokumenteret flytning af det diagnostiske målepunkt. Loaderpausen og CRT0-initialiseringen før `main()` er ikke inkluderet i den viste tildelingstid og må ikke præsenteres som en samlet måling fra programmets indgangspunkt.

Ved den indledende tildeling inkluderer den diagnostiske måling den nødvendige A-vækning fra `boot_start` i `main()`. Ved de senere genforbindelsesforløb starter målingen først ved radiomæssig forbindelse, så ventetid før A ikke inkluderes. Begge tidsserier registreres uden numerisk beståelsesgrænse og indgår i den nonstokastiske instans’ subjektive vurdering.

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

Der gennemføres tre afbrydelses- og genforbindelsesforløb pr. kanal, i alt ni. Hele rækken følges efter skærmteksten uden tilbagemelding efter hvert trin. Handlingssignalerne er:

1. Ved `TAG BATTERIERNE UD AF Cx` tages batterierne ud af den angivne controller. Der trykkes ikke A på en anden controller.
2. Programmet har løbende registreret sidste prøve med `WPAD_ERR_NONE`. Når `WPAD_ERR_NO_CONTROLLER` registreres, måles tiden fra denne sidste klare prøve. Metoden er konservativ, fordi højst ét prøveinterval ligger før den fysiske udtagning, og den inkluderer ikke en separat operatørmarkering.
3. Ved `SAET BATTERIERNE I Cx OG TRYK PAA EN KNAP` sættes batterierne i igen, og samme controller vækkes med A. Der trykkes ikke A på en anden controller.
4. Ved `RADIOFORBINDELSE REGISTRERET` afventes den klare tildeling uden flere tryk. Første `WPAD_ERR_NOT_READY` markerer radiomæssig forbindelse under håndtrykket. Tiden måles derfra til `WPAD_ERR_NONE`, hvor kanalens spillertildeling er klar. Ventetid før radioforbindelsen og operatørens reaktionstid er ikke inkluderet.
5. Hvis overgangen går direkte fra `WPAD_ERR_NO_CONTROLLER` til `WPAD_ERR_NONE` uden en observeret `WPAD_ERR_NOT_READY`, kan håndtrykstiden ikke måles. Forløbet markeres `UGYLDIG MAALING` og kan ikke bestå; årsagen skal diagnosticeres før en ny komplet kørsel.

Der meldes kun ved `UGYLDIG MAALING`, en fejl, fire vedvarende blinkende dioder eller når resultatoversigten åbner efter det niende forløb. POWER og SYNC må ikke bruges.

På den bekræftede destinationsopsætning slukker POWER på fjernbetjeningen Wii-konsollen under stopporttesten. POWER og SYNC må derfor ikke bruges til afbrydelse eller genforbindelse under målingen. Hvis alle fire dioder fortsat blinker efter genindsættelse, afbrydes testen, og årsagen fejlfindes før en ny komplet kørsel.

Tildelingen er kanalbaseret. Det offentlige WPAD-API beviser ikke, at en bestemt fysisk controller genvinder sin tidligere kanal. Denne begrænsning skal medtages i destinationsvurderingen.

### 5. Resultatoversigt

Brug VENSTRE og HØJRE på en vilkårlig tilsluttet controller til at skifte mellem de syv sider. HOME afslutter fra resultatoversigten.

Værdien `4294967295` betyder, at en måling ikke blev gennemført. Den er initialiseringsværdien for en manglende tid og må ikke tolkes som et reelt resultat. På resultatside 5 er `MASKE` den fastlagte værdi fra klar tildeling eller manuel afbrydelse. C1/C2/C3 er første registrerede klare tid pr. kanal. Tiderne for tildeling og genforbindelse vises uden numeriske grænser og skal indgå i den subjektive vurdering.

Allerede modtagne resultatbilag genbruges og skal ikke sendes igen. Den stokastiske symbolsyntetisator arkiverer bilag, råværdier, rapporter og artefaktforbehold i [VALIDERING.md](VALIDERING.md). Den nonstokastiske instans har rapporteret kameraet som spilbart og fjernbetjeningerne som tilfredsstillende. De syv komplette sider matcher imidlertid det historiske tosekundersformat og ikke den aktuelle artefakts maskeformat. `scripts/resultat_artefakt.py` kontrollerer dette tekstformat, men et formatmatch er ikke et SHA256bevis.

## Koldstartkrav for den aktuelle artefakt

Koldstartkravet er allerede gennemført og bestået for WBFS SHA256 `93129bce36e1a5ed405d30ad7fe13fc8a6cdd4d119bfc3de1b976c1ae2c34bcd`. De tre registrerede tider er `1178 MS`, `218 MS` og `218 MS`; maksimum af de tre kørsler er `1178 MS` mod grænsen på 10.000 ms. Der er ikke behov for yderligere kolde starter for at dokumentere dette krav for artefakten.

Resultatside 7 indeholder en generel instruktion om to genstarter. Koldstartkravet er allerede opfyldt for den aktuelle artefakt og må ikke føre til flere starter for at opfylde dette krav. Den nonstokastiske instans har fastlagt, at kravet bruger den største værdi af tre målinger og ikke begrænser antallet af programstarter. En eventuel yderligere koldtid registreres separat som diagnostik for netop det forløb og ændrer ikke de tre registrerede tiders maksimum på `1178 MS`. Først en ny artefakt kræver en ny serie på tre kolde målinger. Den stokastiske symbolsyntetisator registrerer de rapporterede tider sammen med artefaktens SHA256.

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
| Controllertildeling | Fra `boot_start` i `main()` til kanalmaske `7`. Registreres uden numerisk grænse; loaderpause og CRT0 før `main()` er ikke inkluderet. |
| Controllerafbrydelse | Fra sidste `WPAD_ERR_NONE`-prøve før `WPAD_ERR_NO_CONTROLLER`. Konservativ øvre grænse på 500 ms med højst ét prøveinterval før den fysiske handling og uden separat operatørmarkering. |
| Controllergenforbindelse | Fra første `WPAD_ERR_NOT_READY` efter afbrydelsen til `WPAD_ERR_NONE`. Direkte overgang uden `WPAD_ERR_NOT_READY` er ugyldig. Der er ingen numerisk maksimumgrænse. Kanalbaseret tildeling uden bevis for fysisk controlleridentitet. |
| Kamera | Alle aktive spilleres centre skal være i frustum og uden AABB-stråleokklusion. Lave platforme er undtaget fra okklusion, men medtaget i kameraets inside-kontrol. |
| Okklusionstid | Antal sammenhængende billeder multipliceret med 20 ms ved PAL 50 Hz. |
| Lyd | Antal ASND-stemmer med status `SND_WORKING` eller `SND_WAITING`. |

En MiB er 1.048.576 byte. De gældende budgetter og den separate subjektive controllervurdering følger den reviderede [KONTRAKT.md](KONTRAKT.md).

## Automatiske kontroller før destinationen

`python3 scripts/test_stopport.py` udfører:

- Kompilering af de portable parsere og kameramodulet med C99, `-Wall -Wextra -Werror` og `-pedantic`.
- Fem kamerascenarier på 6.000 billeder hver med krav om mindst 95 % synlighed, højst 1.000 ms sammenhængende okklusion og højst 100 ms inde i geometri.
- Otte controllertimingtilfælde for tildelingsmasker uden tidsgrænse, konservativ afbrydelsestid, radiomæssig genforbindelse uden numerisk maksimum, operatørforsinkelse, mislykkede forsøg, direkte klar-overgang, prøvefejl og nulstilling mellem cykler.
- Fire prøveudtagningsmodelstilfælde, som skelner observeret håndtryk fra et håndtryk, der kan falde mellem to controllerflæsninger. Modellen dokumenterer en målebegrænsning og beviser ikke et bestemt destinationsforløb.
- Seks resultatformattilfælde for historisk tosekundersformat, aktuelt maskeformat uden numeriske controllergrænser, ufuldstændige formater, mellemformater og modstridende markører. Formatkontrollen er ikke et SHA256bevis.
- Statisk kontrol af at `GX_VA_CLR0` bruger `GX_CLR_RGB` og 24 bit `GX_RGB8`, som svarer til `GX_Color3u8`, og at controllermålingen ikke bruger den gamle operatørmarkering.
- Gyldige, manglende og korrupte FST-tilfælde.
- WIT-lignende FST med delt navn-offset for rod og øverste mappe.
- Validering af de faktisk genererede bane-, grafik- og lyddata.
- To uafhængige datagenereringer med byte-sammenligning.
- To byteidentiske covergenereringer samt uafhængig kontrol af PNG-signatur, CRC, 160×224-dimensioner, RGB-format og rå billeddata.
- Separat loaderpatchkontrol med to rawfiler ved fuldt commitSHA, originale og rettede filhashes, ren `git apply`-anvendelse og C++syntaks med attrapper. Kontrollen omfatter ikke stopportens binærer, fuld loaderbygning eller fysisk gittervisning.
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
- Efter standardbygningen kontrollerer `scripts/kontroller_loaderrettelse_ppc.py` loaderpatchen med `powerpc-eabi-g++` og de faktiske headere fra libogc 3.0.4. Dette er en separat syntakskontrol, ikke en fuld loaderbygning.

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
- Controllertildelingen måles diagnostisk fra `boot_start` i `main()` til kanalmaske `7` uden numerisk grænse. VIDEO- og WPAD-initialisering er inkluderet, mens GX og sampleallokering først udføres efter registreringen eller manuel afbrydelse. Resultatside 5 viser init-tider, WPAD-klar-tid og første klare tid for hver kanal. HOME kan afbryde ventetiden før GX og åbne resultatsiden.
- USB Loader GX commit `e25c4f3501ed957b7db73f79c51fdf00715ab2e2` kalder `WPAD_Shutdown()` i `AppCleanUp()` før springet til spillets indgangspunkt. Det er kildebekræftet, at loaderen afbryder WPAD under startoverdragelsen. Den nonstokastiske instans har destinationsbekræftet, at A vækker controlleren med øjeblikkelig forbindelse. A skal først trykkes efter det synlige handlingssignal, ikke under sort skærm.
- Libogc commit `20d90e944b83c8991538e88b00b1e5f309428e85` returnerer `WPAD_ERR_NOT_READY`, når radioforbindelsen er etableret, men håndtrykket ikke er færdigt, og `WPAD_ERR_NONE`, når `WPAD_Probe` er klar. Håndtrykket har flere asynkrone trin, mens stopporten aflæser én gang pr. billede. En direkte klar-overgang kan derfor være en oversprunget mellemliggende tilstand og ikke nødvendigvis en controllerfejl. Det portable modul `controller_timing.c` og den separate prøveudtagningsmodel er værtstestet; destinationsvirkningen er endnu ikke bekræftet.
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
| Subjektiv controllervurdering | Ikke målt |
| Manglende fil | Ikke målt |
| Synlige grafik- eller lydfejl | Ikke målt |
| Samlet stopportvurdering | Afventer destinationsresultat |

En overskridelse af et gældende budget skal registreres som ikke bestået. Budgetter må ikke hæves uden en separat, begrundet kontraktændring. De bortfaldne tosekundersgrænser må ikke genindføres som skjulte timeouts.
