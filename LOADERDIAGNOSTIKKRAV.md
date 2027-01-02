# Offlinekravspecifikation for separat loaderdiagnostik

Dokumentversion: 1.0

Kravstatus: Fremlagt til offline gennemsyn; ingen design- eller fysisk godkendelse.

## Status og bindende grænse

Dette dokument fastlægger kravene til et eventuelt senere diagnostikdesign. Det er en kravspecifikation, ikke en byggeordre, en fysisk procedure eller en godkendelse af et design.

**Der bygges ingen DOL som del af dette dokument. Der bestilles ingen installation, fysisk start eller Wii-måling.** Et fremtidigt design kræver separat udtrykkelig godkendelse, efter at samtlige relevante offline beviser foreligger. Den tidligere erstatningsdiagnostik er afvist og må ikke genbruges; se [LOADEROBSERVATION.md](LOADEROBSERVATION.md).

Stopporten er lukket efter den nonstokastiske instans’ beslutning om at genbruge tidligere beståede målinger. Denne specifikation åbner ikke stopporten, ændrer ingen kontraktbudgetter og bestiller ingen generel måleserie.

### Begreber

- **Skal** angiver et bindende krav før den nævnte port kan passere.
- **Designblokering** betyder, at kun offline modeller og kildeanalyse må fortsætte, indtil kravet er opfyldt.
- **Fysisk blokering** betyder, at offline arbejde må fortsætte, men at installation og eksekvering er forbudt.
- **Senere port** betyder, at emnet ikke indgår i første design og kræver et separat tillæg.

## 1. Formål og spørgsmål

Det primære spørgsmål er:

> Kan et separat program under uændret udgangs-IOS aflæse direkte USB-enhedsdata og returnere præcise resultater uden IOS-genindlæsning, filsystemmontering eller skrivning?

Et sekundært spørgsmål er, om en senere og separat godkendt udvidelse kan læse et begrænset antal rå sektorer under samme betingelser.

Diagnostikken skal måle bestemte kald og returnere deres rå resultater. En samlet visning som `USB OK` er forbudt, fordi den skjuler hvilke kald der faktisk lykkedes. Et bestået design skal give bedre beviser, ikke nødvendigvis et positivt USB-resultat.

Diagnostikken skal ikke i sig selv afgøre loaderfejlens grundårsag. Den må ikke bruges til at erklære IOS 249, cIOS, USB-maskinellen, loaderfilen eller prototype A’s eksportfunktion defekt eller repareret.

## 2. Eksisterende udgangspunkt og genbrug

| Emne | Kendt tilstand | Konsekvens for nyt design |
|---|---|---|
| `IOS249Kontrol` | Har asynkrone åbnings-, ioctlv- og lukningsomslag i `ios249kontrol/source/main.c:124-187` samt direkte enhedslister i `ios249kontrol/source/main.c:189-258`. | Mønstre og tests skal genbrugsvurderes før ny kode skrives. Genbrug kræver særskilt proveniens- og licensregistrering. |
| Samme programs IOS-skift | `IOS_ReloadIOS(249)` kaldes i `ios249kontrol/source/main.c:400`, og udgangs-IOS genindlæses senere. | Programmet må ikke genbruges uændret eller køres fysisk. Alle reload- og gendannelseskald skal fjernes fra det nye design. |
| Samme programs fejlveje | Manuel genstart vises i `ios249kontrol/source/main.c:381`, og uendelige løkker findes i `ios249kontrol/source/main.c:405` og `ios249kontrol/source/main.c:422`. | Disse fejlveje må ikke kopieres. En deadline er ikke en sikker annullering eller en gyldig afslutningsløsning. |
| Nuværende loaderobservation | Har ublokerede skriveveje og måler kun begrænset kontrolflow. | Erstatning af loaderens `boot.dol` og genbrug af loaderens oprydning er forbudt. |
| Forwarder og enhedsnavne | `usb1`–`usb4` er analyseret som MBR-postnavne i referenceforwarderen, ikke som beviste fysiske portnumre. | Ingen fysisk port eller enhedssti må udledes alene fra forwardermodellen. |
| Rå sektorlæsning | Der findes ingen etableret sektorlæser i depotets nuværende Wii-kilde, som er gennemgået til dette formål. | Sektorlæsning er en senere port og ikke en skjult del af første design. |

Før implementering skal en genbrugsrapport angive hver kildefil, dens fulde commit-SHA, licens, de genbrugte funktioner og de ændringer, som er nødvendige for at opfylde denne specifikation.

## 3. Designporte

### Port A: Direkte enhedsafdækning under uændret IOS

Første kandidat skal være en separat applikation, som kun udfører direkte og skrivebeskyttede IOS-kald under den IOS, som allerede er aktiv ved start.

Omfanget er begrænset til:

1. Aflæsning af udgangs-IOS’ens version og revision før USB-kald.
2. Direkte åbning af en udtrykkeligt godkendt sti ad gangen.
3. Enhedsafdækning med den allerede analyserede `GETDEVLIST`-operation for klasse `0` og klasse `8`, hvis den valgte IOS og sti understøtter operationen.
4. Lukning og aflæsning af lukkets returkode.
5. Fornyet aflæsning af IOS-version og revision efter alle kald.
6. Visning af hvert trin og dets rå resultat uden fillogning eller netværk.

De eksisterende stier `/dev/usb/oh0`, `/dev/usb/oh1`, `/dev/usb/ven` og `/dev/usb/msc` er kandidater fra `IOS249Kontrol`, ikke automatisk godkendte mål. Den faktiske startvej og IOS skal bestemme, hvilke stier der overhovedet må forsøges. Der må ikke skiftes port for at fremtvinge et positivt resultat.

Det tidligere diagnostikbudget på højst otte enheder pr. listekald må kun genbruges som et udtrykkeligt diagnostikloft. Det er ikke et stopport- eller prototypebudget og må ikke hæves stille.

Port A kan kun beskrive direkte enhedsafdækning under den målte IOS. Den beviser ikke sektorlæsning, FAT-montering, WBFS-adgang, filadgang eller USB Loader GX-funktion.

### Port B: Begrænset rå sektorlæsning — senere port

En sektorlæser må først specificeres i et separat tillæg, efter at port A’s kilde- og kommandoeftersyn er accepteret offline. Første sektoromfang skal begrænses til læsekapacitet og LBA 0. Der må ikke læses hele diske, hele partitioner eller filsystemer.

Tillægget skal som minimum kræve:

- aflæsning og validering af logisk blokstørrelse før buffere dimensioneres;
- afvisning af ikke-understøttede blokstørrelser før MBR-fortolkning;
- kontrol af LBA-område, overløb, længde og faktisk antal læste byte;
- SHA256 af de præcist læste sektorbyte med offentlige testvektorer;
- syntaks- og grænsekontrol af MBR-partitionstabellen;
- samme forbud mod montering, skrivning, IOS-skift og fillogning som i port A.

FAT-, WBFS- og fillæsning er ikke en del af denne specifikation og kræver separate senere kravdokumenter.

### Port C: Sammenligning med loaderen — betinget senere port

En sammenligning med loaderens fejl er kun tilladt, hvis samme fysiske enhed, IOS, revisionsniveau, startvej og operation kan dokumenteres. Ellers skal resultaterne holdes adskilt. Lighed i enhedsnavn eller partitionstype er ikke tilstrækkelig dokumentation.

## 4. Bindende kravmatrix

Alle rækker er bindende for den angivne port. Et manglende bevis må ikke erstattes af en antagelse om, at et bibliotekskald er harmløst.

| ID | Bindende krav | Acceptbevis offline | Blokering hvis bevis mangler |
|---|---|---|---|
| OD-01 | Applikationen skal ligge i sin egen appmappe og må ikke erstatte loaderens `boot.dol`, `GXGlobal.cfg`, `meta.xml` eller øvrige eksisterende filer. | Destinationsmodel med hashkontrol, symlinkafvisning og bevis for uændrede eksisterende filer. | Designblokering for destinationsdelen; fysisk blokering. |
| OD-02 | Udgangs-IOS må ikke genindlæses, opgraderes, nedgraderes eller erstattes. Version og revision skal aflæses før og efter forløbet. | Kildekontrol og disassemblering uden genindlæsningskald samt test af versionsmatch og uoverensstemmelse. | Fysisk blokering. |
| OD-03 | Der må ikke monteres FAT, NTFS, ext, WBFS, LUN eller andre filsystemer. Loaderens `DeviceHandler` og `MountGamePartition()` må ikke genbruges. | Komplet kaldgraf for de anvendte egne funktioner og eftersyn af biblioteksindgange. | Designblokering. |
| OD-04 | Der må ikke skrives til filer, NAND, tickets, logge, netværk eller lagerenheder. Kun skærm og godkendte læsekald er tilladt. | Kildetilladelsesliste, disassemblering og gennemgang af åbningstilstande og lukkeseffekter. | Fysisk blokering. |
| OD-05 | Hver USB- og IOS-kommando skal være udtrykkeligt tilladt. Initialisering, åbning, ioctl, læsning, lukning og deinitialisering skal gennemgås hver for sig. | Kommandoeftersyn med fulde commit-SHA og kaldsted for hver ekstern funktion. | Designblokering; fysisk blokering. |
| OD-06 | Første design skal begrænses til port A. Sektorlæsning må ikke sniges ind som en sideeffekt. | Komplet operationsliste og test af, at ingen sektoroperation er til stede i port A. | Designblokering. |
| OD-07 | Hvert åbnings-, ioctlv-, læse- og lukkekald skal vise sin egen returkode. Fejl må ikke omdannes til nul eller skjules i en samlet status. | Resultatskema og tests med negative, positive og korte returværdier. | Designblokering. |
| OD-08 | En deadline skal registreres som timeout og må ikke beskrives som annullering. Der må ikke startes nye kald efter timeout. | Tilstandsmodel og tests for øjeblikkeligt resultat, tilbagekald før/efter startretur, timeout og afventende kald. | Fysisk blokering. |
| OD-09 | Der må ikke bruges uendelig løkke, hård strømafbrydelse eller instruks om manuel genstart som fejlhåndtering. Normal retur kræver dokumenteret sikker tilstand uden afventende kald. | Fejlvejsanalyse og test af, at utryg retur afvises. | Fysisk blokering. |
| OD-10 | Antal enheder, kald, sektorer, byte og forsøg skal være begrænsede og registrerede. Der må ikke være uregistrerede genforsøg eller fuld disklæsning. | Budgettabel og test af hver grænse, herunder grænseværdien og værdien over grænsen. | Designblokering. |
| OD-11 | Buffere skal have korrekt størrelse og adressejustering. LBA, antal, partitioner og længder skal kontrolleres for overløb og ugyldige områder. | Statisk gennemgang samt værtstests med sanitizers og korrupte syntetiske data. | Designblokering. |
| OD-12 | Startvejen for den separate app skal være dokumenteret uden Priiloaderændring, UNEO-udskiftning eller loadererstatning. | Startkædebevis med kildehenvisninger og udtrykkelig registrering af eventuelle ukendte led. | Fysisk blokering. |
| OD-13 | Resultater må kun vises på skærmen. Der må ikke oprettes logfiler, konfigurationsfiler, cachefiler eller netværksforbindelser. | Kildekontrol og destinationsmodel uden nye filer. | Fysisk blokering. |
| OD-14 | Al genbrugt kilde og alle eksterne hentninger skal have registreret proveniens og licens. Hentninger skal bruge `raw.githubusercontent.com` med fuld commit-SHA. | Genbrugsrapport, licensmatrix og hashkontrollerede hentescript. | Designblokering for genbrug; fysisk blokering for videredistribution. |
| OD-15 | Designet skal have portable tests, reproducerbar devkitPPC-bygning og uafhængig disassemblering. To bygninger skal være byteidentiske. | Testlog, byggelog, SHA256 og disassembleringsrapport. | Fysisk blokering. |
| OD-16 | Hvert resultat skal have en udtrykkelig bevisgrænse. Direkte enhedsafdækning må ikke omskrives til montering eller loaderfunktion. | Resultattabel og dokumentationskontrol af forbudte konklusioner. | Designblokering. |
| OD-17 | Installation og fysisk eksekvering kræver separat udtrykkelig godkendelse efter det samlede offline bevismateriale. | Godkendelsesregistrering med artefaktcommit, restrisici og præcist omfang. Ingen godkendelse er registreret i dette dokument. | Fysisk blokering. |
| OD-18 | Stopport, kontraktbudgetter, prototype A, coversporet, prototype B og samarbejdsudvidelse skal forblive adskilte. | Ændringsoversigt uden berørte artefakter eller budgetter. | Designblokering for omfangsændring. |

## 5. Forbudte kald og skjulte sideeffekter

Følgende kald og funktionsfamilier er forbudte i første design, både direkte og gennem kendte indirekte veje:

```text
IOS_ReloadIOS
IosLoader::LoadAppCios
ES_AddTicket
ES_DeleteTicket
ISFS_Initialize
ISFS_Write
ISFS_Deinitialize
WBFS_OpenPart
WBFS_OpenAll
MountGamePartition
DeviceHandler::MountSD
DeviceHandler::MountAllUSB
IOS_Write
CONF_SaveChanges
WPAD_Shutdown
SYS_ResetSystem
STM_ShutdownToIdle
STM_ShutdownToStandby
```

Filåbning med skrive- eller tilføjelsestilstande, `remove`, `rename`, mappeoprettelse, netværksoverførsel og enhver form for formatering er ligeledes forbudt. `WPAD_Shutdown()` er nævnt særskilt, fordi den eksisterende kildeanalyse knytter den til et muligt `CONF_SaveChanges()`.

Forbudslisten er ikke en frikendelse af alle andre kald. Ethvert eksternt kald uden for listen skal stadig gennemgås. Et kaldes navn alene beviser ikke dets sideeffekter.

## 6. Timeout og fejltilstande

Deadline er ikke annullering. Følgende tilstandsmodel er bindende:

| Tilstand | Tilladt handling | Forbudt handling |
|---|---|---|
| `START` | Aflæs IOS-version og revision; vis den valgte operation. | USB-kald før startvej og IOS er registreret. |
| `CALL_ACTIVE` | Vent på det ene aktive kald og mål forløben tid. | Start et parallelt eller efterfølgende USB-kald. |
| `TIMEOUT` | Markér kaldnavn, forløben tid og `PENDING=1`; stop sekvensen. | Beskriv timeout som annullering, start genforsøg eller returner uden sikkerhedsbevis. |
| `RESULT` | Vis alle rå returkoder og kontrollér uændret IOS. | Skjul lukkefejl eller vis en samlet `USB OK`. |
| `BLOCKED` | Bevar offline blokering og registrér det uløste sikkerhedsspørgsmål. | Uendelig løkke, manuel strømafbrydelse eller instruks om manuel genstart som designløsning. |

Tilbagekald kan komme før eller efter den asynkrone startfunktion returnerer. Begge rækkefølger samt øjeblikkelige fejl skal modelleres og testes. Et tilbagekald må ikke overskrive en allerede registreret timeout uden at tilstanden gøres entydig.

Hvis et afventende kald ikke kan afsluttes eller annulleres sikkert ifølge den gennemgåede implementering, er den fysiske port blokeret. Problemet må ikke løses ved at kopiere `IOS249Kontrol`s kritiske skærme eller manuelle genstartsinstruks.

## 7. Krævet måleformat

Alle markører er ASCII-identifikatorer. Deres betydning skal dokumenteres sammen med resultatet.

| Felt | Krævet indhold |
|---|---|
| `ENTRY_IOS` | IOS-version før første USB-kald. |
| `ENTRY_REV` | IOS-revision før første USB-kald. |
| `EXIT_IOS` | IOS-version efter sidste kald. |
| `EXIT_REV` | IOS-revision efter sidste kald. |
| `CALL` | Entydigt navn på åbning, ioctlv, læsning eller lukning. |
| `PATH` | Den præcise anvendte enhedssti. |
| `CLASS` | Enhedsklasse for listekald, ellers `NA`. |
| `OPEN_RC` | Rå returkode fra åbning. |
| `IOCTL_RC` | Rå returkode fra ioctlv eller læsning. |
| `CLOSE_RC` | Rå returkode fra lukning. |
| `COUNT` | Det returnerede antal enheder eller byte. |
| `DEVICE_ID` | leverandør- og produkt-ID kun når datastrukturen er valideret. |
| `ELAPSED_MS` | Målt forløben tid for det enkelte kald. |
| `PENDING` | `0` eller `1` efter den definerede tilstandsmodel. |

### Fortolkningsregler

- En negativ åbningsretur betyder, at åbningen fejlede. Den betyder ikke en tom enhedsliste.
- Nul enheder er kun et resultat, når det tilhørende listekald er gennemført med en gyldig returkode.
- Wii’ens interne Bluetooth-radio skal ikke registreres som eksternt USB-lager.
- En lukkefejl skal beholdes som en selvstændig fejl, også når det foregående læsekald lykkedes.
- Forskelle mellem `ENTRY_IOS`/`ENTRY_REV` og `EXIT_IOS`/`EXIT_REV` gør forløbet ugyldigt som bevis for uændret IOS.
- Succesfuld direkte enhedsafdækning beviser ikke sektorlæsning, FAT-montering, filadgang eller loaderstart.

## 8. Offline verifikation

| Område | Krævede kontroller |
|---|---|
| Kildetilladelsesliste | Direkte og kendte indirekte kald kontrolleres mod OD-02–OD-05 og afsnit 5. Ukendte eksterne kald registreres som åbne spørgsmål. |
| Asynkron model | Øjeblikkelige fejl, tilbagekald før startretur, tilbagekald efter startretur, timeout, sen tilbagekald, lukkefejl og afventende retur testes. |
| Budgetter | Hver grænse testes ved grænseværdien, under grænsen og over grænsen. Ingen stille genforsøg. |
| Hukommelse | Alignment, buffere, korte læsninger, korrupte længder og heltalsoverløb testes med sanitizers hvor værten understøtter det. |
| Sektorparser, kun port B | Syntetisk læsekapacitet og MBR med gyldige data, ugyldig signatur, forkert blokstørrelse, ugyldige partitioner og korte sektorer. SHA256 kontrolleres mod kendte testvektorer. |
| Bygning | To uafhængige bygninger med fastlåst værktøjskæde skal give byteidentiske artefakter og registrerede SHA256-værdier. |
| Disassemblering | Forbudte kald og uventede eksterne indgange kontrolleres i den faktiske DOL. |
| Hentninger | Kun `raw.githubusercontent.com` med fuld commit-SHA og hashkontrol. Bevægelige grene er ikke tilladt. |
| Uafhængigt gennemsyn | Kommandoeftersyn, timeoutmodel, licens og bevisgrænser skal kunne gengives af en anden gennemgang uden fysisk adgang. |

Kompilering, tests og CI er ikke fysisk validering. En bestået workflow må aldrig rapporteres som en fysisk loader-, USB- eller prototypebeståelse.

## 9. Krævet offline bevispakke

Før en fysisk godkendelse overhovedet kan vurderes, skal følgende materiale foreligge:

1. Genbrugs- og licensrapport for hver anvendt kildefil.
2. Komplet kommandoeftersyn for initialisering, åbning, ioctlv, læsning, lukning og deinitialisering.
3. Dokumenteret startvej for den separate app uden ændring af Priiloader, UNEO eller loader.
4. Portable testresultater og fejlmodel for asynkrone kald.
5. Reproducerbar bygning, artefakthashes og disassembleringsrapport.
6. Bevis for sikker håndtering af timeout og afventende kald eller en udtrykkelig fysisk blokering.
7. Register over restrisici med blokerende kald, ukendt startvej og mulige bibliotekssideeffekter.
8. Et separat godkendelsesgrundlag med præcist artefaktcommit og omfang. Dette dokument er ikke det godkendelsesgrundlag.

### Nuværende åbne blokke

| Blokering | Nuværende status |
|---|---|
| Startvej for separat app | Ikke bevist. |
| IOS og revision for et eventuelt fysisk forløb | Ikke fastlagt eller godkendt. |
| Kommandoeftersyn for det nye design | Ikke udført. |
| Sikker afslutning efter timeout | Ikke bevist. |
| Licens for konkret genbrug | Ikke vurderet for et nyt design. |
| Tilhør til loaderens enhed, IOS og operation | Ikke bevist. |
| Fysisk godkendelse | Ikke registreret. |

## 10. Uden for omfang

Følgende må ikke bestilles eller udføres som en del af dette arbejde:

- systemopdateringer, cIOS/d2x-opgraderinger eller USB Loader GX-udskiftning;
- formatering, Priiloaderændringer, portskift, B-tests eller indstillingsændringer;
- fysisk `IOS249Kontrol`, SysCheck ModMii Edition eller den afviste loaderobservation;
- nye mediescanninger af `WII`, `WII1` eller `CHRISTIAN`;
- nye generelle stopportmålinger eller ændringer af kontraktbudgetter;
- coverarbejde, fuld loaderbygning, prototype B eller samarbejdsudvidelse;
- push til `wiidev/usbloadergx` eller oprettelse af et GitHub-repository.

Prototype A’s separate tekniske port er stadig en succesfuld eksisterende `GRFP04` RVM1-eksportpilot efterfulgt af relevante kontraktmålinger. Denne specifikation bestiller ikke den pilot og ændrer ikke dens artefakter.

## 11. Ændringskontrol

Ændringer af krav, operationsomfang, budgetter eller bevisgrænser kræver en ny dokumentversion med begrundelse. Et fejlet resultat må ikke gøres bestået ved at hæve et budget eller omskrive dets betydning.

Hvis et krav ikke kan opfyldes, skal den tilhørende blokering bevares. Den fysiske port forbliver lukket, indtil den nonstokastiske instans udtrykkeligt godkender et andet og tilstrækkeligt dokumenteret forløb.
