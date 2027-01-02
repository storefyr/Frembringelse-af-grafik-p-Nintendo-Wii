# Frembringelse af grafik på Nintendo Wii

## Formål

Depotet følger den reviderede strategi i [STRATEGI.md](STRATEGI.md) og den foreløbige kontrakt i [KONTRAKT.md](KONTRAKT.md). Det langsigtede mål er en original motor til actioneventyr i tredjeperson på Wii med op til tre lokale spillere, ét fælles kamera og ét visningsområde.

Den aktuelle stopportkode er den minimale, belastede test for maskinellets og kameraets stopport. Den samlede stopportvurdering dokumenteres separat i [VALIDERING.md](VALIDERING.md). Prototype A Reaktorvagt bygges i et separat spor med en portabel kerne under `motor/` og spilmodul under `reaktorvagt/`; stopportkilden og dens artefakt ændres ikke af dette spor.

Programmet bygger på den bekræftede startkæde fra [Voxelibre-p-Nintendo-Wii](https://github.com/storefyr/Voxelibre-p-Nintendo-Wii) med IOS 53 og `common_key_index = 0`.

## Aktuel status

Stopportprogrammet indeholder:

- Tre WPAD-kanaler med tildeling, afbrydelsesdetektering og genforbindelse.
- En original bane med tre spillerfigurer, 12 fjender, 32 projektiler og 256 partikler.
- 16 samtidige ASND-stemmer med deterministisk genereret original lyd.
- Et fælles kamera med frustum-, okklusions- og geometrikontrol.
- Bootheader og FST læses direkte fra partitionen gennem `IOS_Open` og `IOS_Ioctl`, hvorefter banens filer findes via FST.
- Ti indlæsnings- og frigivelsescykler samt en test af en manglende fil.
- 6.000 målte S1-billeder og syv resultatsider.

Den præcise betjening, målemetoderne og begrænsningerne står i [STOPPORT.md](STOPPORT.md). De tre kolde starter er registreret og bestået. Modtagne resultater og deres artefakttilhør er registreret i [VALIDERING.md](VALIDERING.md) og skal ikke sendes igen. Den nonstokastiske instans har rapporteret et fuldt forløb med 6.000 S1billeder og 9/9 controllerforløb samt positive vurderinger af kamera og fjernbetjeninger. De syv komplette resultatsider matcher imidlertid det historiske tosekundersformat og ikke det aktuelle maskeformat. Det gennemgåede materiale indeholder derfor ikke en entydigt artefakttilknyttet numerisk slutoversigt for den aktuelle WBFS. Rapporterne bevares med dette forbehold og omregnes ikke til målinger. Den nonstokastiske instans har senere besluttet, at alle tidligere beståede målinger er gældende. Stopporten er derfor bestået efter kravmatrixen i [VALIDERING.md](VALIDERING.md), og prototype A er åbnet. Det tidligere bestilte forløb er trukket tilbage. USB-forberedelsen automatiseres med ét script: `python3 scripts/stopport_destination.py forbered --usb-sti "/sti/til/USB"`.

Aktuelle artefakter:

```text
f3a00f4bd2d10fdad4882215574488eef7dcfd428300d29df2ed9739509cb935  stopport.dol
93129bce36e1a5ed405d30ad7fe13fc8a6cdd4d119bfc3de1b976c1ae2c34bcd  stopport [GRFP02].wbfs
d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b  GRFP02.png
```

Artefaktcommit for DOL og WBFS: `230041794e5929ab8c8b67ff6a7c924292f29d07`.
Covercommit: `93cfdf589ace4777c9564ac2eaf2fcf560985478`.

To på hinanden følgende standardbygninger gav byteidentiske artefakter. Det separate diagnostiske byg har DOL SHA256 `be7b6c566fd1498cd1ae585c71b1f290a927b51d06f1cbf0e6ae8057be379e5c`; standardartefakten blev derefter genbygget byteidentisk. Værtstests, sanitizere, PPC-kompilering, FST-validering, WIT-verifikation og artefaktkontrol er bestået. Den aktuelle artefakt har tre kolde starter på `1178 MS`, `218 MS` og `218 MS` samt tildeling på `9070 MS`. Koldstartgrænsen er bestået med maksimum `1178 MS`. Den efterfølgende genbrugsbeslutning og kravmatrixen i [VALIDERING.md](VALIDERING.md) er det gældende grundlag for den lukkede stopport.

Den nonstokastiske instans har ladet de tidligere tosekundersgrænser for indledende controllertildeling og genforbindelse bortfalde. Tiderne registreres fortsat fra `main()` og vises uden numerisk beståelsesgrænse. Programmet venter på kanalmaske `7` uden timeout, og HOME kan afbryde ventetiden manuelt. Den nonstokastiske instans har rapporteret ni gennemførte controllerforløb og positive subjektive vurderinger. De tilhørende numeriske afbrydelsestider er ikke transskriberet, men den senere beslutning accepterer det rapporterede grundlag. De tidligere målinger og deres daværende vurderinger bevares som historik i [VALIDERING.md](VALIDERING.md), mens modtagne bilag og rapporter er registreret øverst samme sted. Stopporten er lukket efter den udtrykkelige genbrugsbeslutning. De historiske råværdier og deres oprindelige begrænsninger bevares i [VALIDERING.md](VALIDERING.md).

## GX-menu1 og GX-menu2

[GXMENUER.md](GXMENUER.md) dokumenterer den rettede menuidentitet: `_DSF7454.JPG` er original Wii-menu, `_DSF7453.JPG` er GX-menu1, og `_DSF7456.JPG` er GX-menu1s Hard Drive Settings. Den stokastiske symbolsyntetisators tidligere identifikation af `_DSF7453.JPG` som original Wii-menu var forkert. Menuidentiteten bygger på den nonstokastiske instans’ navigationskontekst, fordi GX-menu1 visuelt ligner original Wii-menu.

Hard Drive Settings viser `FAT32 (28.9…)`, `USB Port: 0` og `Mount USB at launch: ON`. I den identificerede `e25c4e5b4…`-kilde aflæser feltet partitionsdata gennem `GetFSName()` og `GetSize()` uden at kontrollere `IsMounted()`. Skærmen beviser derfor ikke montering, `/wbfs`-adgang eller DIP-initialisering. Den nonstokastiske instans har direkte bekræftet, at GX-menu1 er bannergrid med NAND-kanaler, og at GX-menu2 er hovedmenuen med spillene. Den seneste rapport er, at GX-menu2 ikke kan åbnes, fordi USB-detektionen for lagerpinden i port 0 fejler ved valg af GX-menu1. GX-menu2 er ikke fotodokumenteret. I den analyserede binærfil returnerer timeout eller B ikke direkte; en senere WBFS-fejl kan give en intern kanallisteovergang, mens en DIP-fejl kan give ekstern System Menu-retur. Kilden skelner mellem `gameDisplay`, som kun ændrer visningsformen, og `LoaderMode`, som vælger titelkilder. Et visningsskift ændrer derfor ikke i sig selv NAND-kanaler til Wii-spil. Den uploadede `GXGlobal.cfg` indeholder `gameDisplay = 3` og `LoaderMode = 2`, som passer til den bekræftede GX-menu1, hvis filen var aktiv ved menuopbygningen. `ExitApp()` kan via `AppCleanUp()` have gemt denne tilstand efter et tidligere reserveforløb, så filen beviser ikke den oprindelige starttilstand. Tilstandsmodellen for offlineanalyse har 12 beståede tests, men beviser ikke den fysiske fejlgren eller grundårsag.

Den offline statiske analyse og de leverede filer er registreret i [GXMENUER.md](GXMENUER.md). `boot.dol` med SHA256 `9aca87d2d15c4364f7acafb42fc2d7a37d9423004ace40c1381d64188411c783` har indlejret revision `1272` og commit-ID `e25c4e5`. Disassembleringen viser, at bygningsmetadatafunktionerne returnerer netop disse strenge, og at versionskonstruktøren kalder begge. Den verificerede kildereference er commit `e25c4e5b4aecaedafb9597b74f86f3ef1a06b8fb`; den uploadede `meta.xml` kan også genskabes byteidentisk fra dette commits `svnrev.sh`. `boot_non480pfix.dol` med SHA256 `570de1423c659a77dec3843325df39f2bfa6ab30ae6947bf6a250d85b24b873e` er registreret separat som en ældre `r1272`-familiebygning med uafklaret præcist commit. Ingen fuld genbygning er foretaget, og det er ikke bevist, at nogen af filerne var den kørende loader i den aktive startkæde under fejlen. Maskinkodeanalysen verificerer nu to mulige USB-forsøg i den analyserede fil ved `0x80b99bdc` og `0x80b99e60` med `Settings.Load()` og betinget IOS-genindlæsning mellem dem. Det er stadig ikke dokumenteret, om den fysiske kørsel brugte denne fil eller gren, og de faktiske argumenter og returværdier mangler. Tidligere konklusioner om retur til ”original Wii-menu”, et afsluttet B-spor og et entydigt port 1-forsøg er ikke gældende som fysiske konklusioner. På det daværende analycheckpoint blev der ikke bestilt portskift, B-forsøg, indstillingsændringer, IOS-genindlæsning, yderligere DOL-upload, `arguments.txt` eller anden fysisk handling.

[LOADEROBSERVATION.md](LOADEROBSERVATION.md) er det nyere checkpoint for en forberedt, minimal observation af kaldstedet `0x80b99e60`. Den diagnostiske DOL har SHA256 `763c5d9dc7dd26f93eb4a8ef2c147144c54be83337bc6aca317aa070b065478e`. Den viser `DIAG1` eller `DIAG2` med aktiv IOS og revision, venter 60 sekunder og bruger derefter normal loaderretur med tre statiske skriveblokker. Generator, backup og gendannelse er kontrolleret med 18 portable tilfælde og uafhængig devkitPPC-disassemblering. Artefakten er ikke installeret eller fysisk kørt, og filskrivebeskyttelse samt kandidatens aktive startkæde er ikke bevist. Den præcise fysiske procedure kræver separat godkendelse. Upstreams licens og retten til videredistribution er uafklaret, så den afledte DOL hører kun hjemme i et udkast til pull request og ikke i `main` eller en frigivelse.

## Priiloader og versionsproveniens

[Priiloader](PRIILOADER.md) er nu dokumenteret som et separat systemspor. Den nonstokastiske instans har bekræftet, at RESET blev holdt inde under opstart. `_DSF7444.JPG` viser Priiloader v0.9 `r0x03225439`, `IOS v80` og `Systemmenu v514`. `_DSF7447.JPG` viser `Autoboot: Installed File`, `Return to: System Menu` og `Use System Menu IOS: on` samt de øvrige indstillinger. Bilagenes størrelser, SHA256-hashes og samtlige rå værdier er registreret i det nye dokument.

Priiloader kan give adgang til System Menu, Homebrew Channel og BootMii IOS, men `BootMii IOS` beviser ikke en NAND-backup. Identiteten af `Installed File` er ukendt, og `Return to: System Menu` beviser ikke loaderens faktiske startvej. En tidligere B-retur er rapporteret, men menuidentiteten er ikke entydig efter den senere revision.

[TMDeksport](TMDEKSPORT.md) indeholder nu den verificerede versionshistorik: beta52-committet er dateret `2012-12-22T18:09:46Z`, nyere d2x-udgivelser er registreret fra 2023 og 2025, og Archive.org-samlingen `sdxc_20220731` er identificeret som “Wii complete sd card files” af GRX Racer med publiceringsdato `2022-07-31 17:58:57`. Arkivet er en ekstern samling med ældre filer, ikke en officiel 2022-udgivelse. Modifikationens dato og den præcise cIOS-base er stadig ubekræftede.

[IOS249Kontrol](IOS249KONTROL.md) er bygget og CI-testet, men ikke installeret eller fysisk kørt. Den seneste risikovurdering anbefaler fortsat ingen IOS-skift; den offline analyse er gennemført. Priiloader fjerner ikke risikoen ved en IOS-genindlæsning. Der bestilles ingen systemopdatering, cIOS-opgradering, Priiloaderændring eller fysisk diagnostikkørsel.

## Reaktorvagt under opbygning

Prototypecheckpoint’et indeholder faste simuleringsskridt med højest to indhentningsskridt, interpolation, kollision, spillerbevægelse, nærkamp med frontsektor og siglinje, helbred, cachede fjendenavigation, kontrolpunkt med siglinje, genstart samt sejr- og tabtilstande. Sejr og tab fryser klokken og angrebstimeren, og den døde fjende udelades fra HUD og GX-vertexstrømmen. Kold og varm indlæsning måles fra deres faktiske signaler, og rå prøver bevares kronologisk. WBFS for standardartefakten har SHA256 `4036de9a5710f20e714e6609ecb803efbcdb8f58d21208d9d30b26adc0b414ef` og artefaktcommit `1c053da9f2819b105550ce1f7b53a0e869a1fa9f`. Den nonstokastiske instans har fysisk bekræftet kontrolpunktsheling og efterfølgende rapporteret ”Afprøvning: Al lyd OK”. De fire tidligere baggrundsloops er fjernet, og otte hændelseslyde bevares på stemme 4–11. Portable tests, sanitizers, stopporttests og byteidentiske bygninger af standardartefakten og diagnostikken er bestået. Den tidligere IOS 58-pakkes rawdownload og [CI-kørsel 53167937897](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/actions/runs/53167937897) er bevaret som historik. To fysiske piloter med diagnostikken `GRFP04` er mislykkedes: Først med `EKSPORT FEJL: USB MONTERING` og derefter med `USB ENHED` under IOS 58. Den efterfølgende tidlige diagnose gav `USB DIAG INGEN 0`. Retry gav også `USB DIAG INGEN 0`. Den tidligere IOS 58-diagnostik fra artefaktcommit `d78d418cb00527f78a5ae4c1a75addc61786abe1` blev fysisk aflæst på `_DSF7425.JPG`: `OH0` kunne ikke åbnes (`-1`), `OH1` viste kun den interne Bluetooth-radio `057E:0305`, og den offentlige liste var tom. Port 1-forsøget var ikke entydigt, fordi loaderen var konfigureret med `USBPort = 0`, og menuforløbet ikke var afklaret; se [GXMENUER.md](GXMENUER.md). Den nye IOS 53-diagnostik fra artefaktcommit `5e4d559f8f6336eca958f79d817e534f158a7020` har build-ID `944F24498A156B32` og WBFS SHA256 `224e264315c66dd39ad937d1697a4938c4f13da50643bb177fe6f7b69f6578d4`. To bygninger, tests og hashkontroller bestod, mens standardartefakten `GRFP03` forblev byteidentisk. Den nye diagnostik er endnu ikke fysisk afprøvet. Serviceforløbet er eksekveret. De nyeste rapporter viser, at HDD-detektion under start mod GX-menu2 timer ud efter cirka 20 sekunder og returnerer til GX-menu1. GX-menu1s Hard Drive Settings viste samtidig FAT32-partitionsdata for 28,9 GB i port 0 uden at bevise montering; se [GXMENUER.md](GXMENUER.md). `Hard Drive Settings` viser `FAT32 (28.9…)`, `USB Port: 0` og `Mount USB at launch: ON`; `Loader Settings` viser IOS 249 for både loader og spil. Computerkontrollen har allerede bekræftet intakt partition, korrekte WBFS-hashes og bevaret backup. To andre pinde er også rapporteret med opstartsfejl, men det beviser ikke en fælles årsag. Der bestilles ingen formatering, systemopdatering, portskift eller ny artefakt. Tidligere formuleringer om, at **B** returnerede til ”original Wii-menu”, er ikke gældende som fysiske konklusioner efter den rettede menuidentifikation i [GXMENUER.md](GXMENUER.md). Der bestilles ikke nye B-forsøg. Den sjette aflæsning fandt den fulde loaderkandidat med `meta.xml` mærket `r1272` og `GXGlobal.cfg` på `/run/media/cric/disk` med IOS 249, `USBAutoMount = 1` og `returnTo = 554e454f`. Den første [NANDkontrol](NANDKONTROL.md)-version er installeret på `disk` og fysisk afprøvet. Den direkte ISFS-læsning gav `-102` for `UNEO`, IOS 58, 222, 223, 249 og 250 samt `-106` for IOS 224, 245, 246, 247, 248 og 258. Resultatet er registreret med rå værdier og metodeforbehold, men beviser hverken defekt IOS 249 eller loaderfejlens årsag. Version 1.4 er fysisk valideret med 19 indholdsposter for IOS 58 og 26 for IOS 249. Den retter ECDSA-parseren, udvider indholdsgrænsen til 512 og bruger nu skrivebeskyttede ES-TMD-kald og samler aktiv IOS og revision, `UNEO` og alle elleve IOS-resultater på én side med fejltrinnet `SIZE`, `LAES` eller `PARSE`. Kun ét billede og **HOME** er nødvendigt. Ingen indstilling eller loaderfil ændres. Den fysiske [TMDeksport](TMDEKSPORT.md) version 1.0 gennemførte `6/6`, men dens post mærket IOS 58 var reelt IOS 56 v5662. Offlineanalysen identificerede EHCI-modulet som d2x v10 beta52 og understøtter IOS 56-basefamilien; præcis baseversion og USB-funktion er ikke bevist. Version 1.1 med korrekt IOS 58-title-ID er bygget lokalt med 24 tests, men ikke installeret. Der bestilles ingen ny eksport, cIOS-geninstallation eller loaderindstilling. Den separate [IOS249Kontrol](IOS249KONTROL.md) er bygget reproducerbart med asynkrone USB-kald, 5.000 ms-deadlines og 22 beståede portable tests. [CI-kørsel 53211779336](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/actions/runs/53211779336) og det isolerede serviceforløb er bestået, men programmet er ikke installeret eller fysisk kørt. Lyd og kontrolpunkt skal ikke gentestes. De præcise linjer, billedhash og artefakthashes står i [GXMENUER.md](GXMENUER.md), [VALIDERING.md](VALIDERING.md) og [REAKTORVAGT.md](REAKTORVAGT.md).

## Cover til USB Loader GX

`artefakter/GRFP02.png` er et originalt 160×224 RGBbillede fremstillet deterministisk fra banens egne data med `scripts/pak_stopport_cover.py`. Det ligger uden for WBFSfilen og installeres i loaderens eksisterende 2Dcovermappe med `--cover-mappe`. Loaderens aktive sti er bekræftet som `usb1:/apps/usbloader_gx/images/2D/`, og DiscID er `GRFP02`. Coveret vises korrekt i listevisning og carouselvisning (`_DSF7410.JPG` og `_DSF7411.JPG`), mens gittervisningen `_DSF7413.JPG` stadig viser pladsholderen. Kildegennemgangen har lokaliseret en mulig tabt opvågning og ulåste køaflæsninger i den fælles asynkrone billedkø. Den deterministiske værtsmodel i `tests/test_loader_queue_model.py` bevares som historisk designmodel. En konkret rettelse ligger i `tredjepart/usbloadergx-gui-image-async.patch`: Den bruger en betingelsesvariabel, beskytter kø og `InUse` med `ListLock` og lader callback køre uden for låsen. `scripts/kontroller_loaderrettelse.py` kontrollerer fastlåste originaler, patchanvendelse, rettede filhashes og C++syntaks med attrapper, mens `scripts/kontroller_loaderrettelse_ppc.py` efter standardbygningen kontrollerer samme kilde med devkitPPC og faktiske headere fra libogc 3.0.4. Fuld loaderbygning og fysisk gittervisning er ikke kontrolleret. Intet er overført til loaderens eget depot, og coverfil, WBFS og fysiske systemer er uændrede. Destinationsscriptet gætter ikke mappen og overskriver ikke et afvigende cover.

## Destinationshistorik

Historiske råværdier bevares, mens vurderingerne præciseres mod den daværende kontrakt. Tosekundersgrænserne for controllertildeling og genforbindelse er senere bortfaldet og er ikke gældende for den aktuelle artefakt.

| SHA256 for DOL | Registreret resultat |
| --- | --- |
| `f3a00f4b...` | Fjerner de numeriske grænser for tildeling og genforbindelse og giver HOME en manuel afbrydelsesvej. Tre kolde starter er bestået med maksimum `1178 MS`. Et fuldt forløb og positive subjektive vurderinger er rapporteret. Den efterfølgende genbrugsbeslutning accepterer tidligere beståelser, og stopporten er lukket efter matrixen i [VALIDERING.md](VALIDERING.md). |
| `d4c8be17...` | Lodrette lilla og mørkegrønne striber samt frosset Wii. |
| `844db2bd...` | Tekstfasen vist korrekt; derefter et blåt geometrisk mønster med blokke og lodrette striber. |
| `8dfb9c6a...` | Den tidligere kubediagnosen er bygget, men destinationsresultatet er ikke registreret. |
| `383610ae...` | DI-init fejlede med `0 FD -1`; controllermasken blev vist som antal, og PLUS nåede ikke klarfasen. |
| `e74c91cb...` | Rettet controllervisning, men `DI_INIT FEJLEDE: 0 FD -1` gentoges på Wii. |
| `57a1d031...` | Direkte IOS-åbning lykkedes, og controllertallet var korrekt, men low-memory-FST gav `FST PARSING FEJLEDE`. |
| `cdbbbc6a...` | Wii frøs ved tredje controller under den direkte bootheader-FST-version; præcist IOS-trin blev ikke registreret. |
| `3c2b46fb...` | Nåede sidste lydblok `00084000 22560`; derefter blev HOME, FST-parserfejl og ny frysning observeret i en ikke fuldt afklaret rækkefølge. |
| `0235b394...` | Vedvarende `FIL READ stopport/audio.bin` og sidste `DI READ 00084000 22560: 0 MS`; det præcise stopsted var ikke synligt. |
| `10466682...` | Nåede `FIL OK stopport/audio.bin` og `GRAFIK START`; Wii frøs i gengivelsen efter gennemført indlæsning, ASND, simulation og kamera. |
| `5ffd0729...` | S1 blev afbrudt ved `4920/6000`. Delmålinger for billedtid, hukommelse, objekter og inddata holdt grænserne. Kameraet og controllertildelingen overskred deres grænser; alle syv resultatsider er arkiveret. |
| `2102371e...` | Delvis Wii-kørsel afbrudt ved `1873/6000`. Kameraet målte `100,00 %` synlighed og `0 MS` okklusion/geometri; controllertildelingen var `3769 MS`. |
| `fb10a21b...` | Komplet kørsel med `6000/6000` billeder og `9/9` controllerforløb. Billed-, hukommelses-, objekt- og objektive kamerabudgetter bestået; tildeling `14649 MS` overskred den daværende grænse. Responstiderne inkluderede operatørventetid og er metodeugyldige. Kørslen kunne ikke overføres efter daværende vurdering; den senere genbrugsbeslutning accepterer udvalgte beståelser som dokumenteret øverst i [VALIDERING.md](VALIDERING.md). |
| `00e546c9...` | Diagnostisk radiotilstandsartefakt med separate WPAD-/kanaltider. Bygning, værtstests, sanitizere og to byteidentiske bygninger bestået; destinationsresultat afventer. |
| `01312697...` | Ren standardartefakt uden diagnostiske frame-markører og diagnostiske IOS-framepræsentationer. To fulde bygninger er byteidentiske; diagnostikvarianten bevares via `GRAFIK_DIAGNOSTIC=1`. Destinationsresultat afventer. |
| `f996c0c4...` | Ren artefakt med straksafbrydelse ved controllertildeling. Raw-download og destinationsscript var verificeret; intet fysisk destinationsresultat. |
| `6904e9ea...` | Installeret artefakt med tidlig WPAD. Fire modtagne sider viste timeout ved `2010 MS`; WPAD var klar efter `230–250 MS`, men kanaltider overskred grænsen. Den levende maske kunne vises efter timeout. |
| `176db28f...` | Fryser `assignment_mask` ved tildeling og timeout og markerer sene kanaltider. Lokale tests, sanitizere og to byteidentiske bygninger bestået; destinationsresultat afventer. |

Det oprindelige delmål med to procedurelt teksturerede kuber er ikke dokumenteret som bestået på destinationsmaskinellen. Den tidligere tekniske diagnose og billedhistorik er bevaret i [VALIDERING.md](VALIDERING.md).

## Næste port

Trin 1 er fastlagt i [KONTRAKT.md](KONTRAKT.md) med systemopdeling, prototyperne Reaktorvagt og Trykkammer, genbrugstest, Belastning S1 og numeriske budgetter.

Stopporten er lukket efter den nonstokastiske instans’ beslutning om at genbruge alle tidligere beståede målinger. Kravmatrixen i [VALIDERING.md](VALIDERING.md) dokumenterer grundlaget, herunder de udtrykkeligt accepterede diagnostiske og rapporterede resultater. Prototype A Reaktorvagt er åbnet og har en automatisk valideret Wiiartefaktpakke med fysisk bekræftet kontrolpunktsheling og lyd. Råeksport er implementeret i den separate diagnostik `GRFP04` med uafhængig `RVM1`-validering og destinationsautomation. De fysiske piloter har ikke skrevet en RVM1-fil. Den tidligere IOS 58-diagnose viste en fejlet `OH0`-åbning, kun den interne Bluetooth-radio på `OH1` og en tom offentlig liste. Port 1-forsøget var ikke entydigt med `USBPort = 0` og den daværende uafklarede menuidentitet; se [GXMENUER.md](GXMENUER.md). Den nye IOS 53-diagnostik er bygget og fastlåst. Serviceforløbet er eksekveret. Den seneste rapport er HDD-timeout efter cirka 20 sekunder under start mod GX-menu2 og retur til GX-menu1. GX-menu1s Hard Drive Settings viste samtidig FAT32-partitionsdata i port 0 uden at bevise montering. De rettede menuidentiteter, indstillinger og billedhashes er registreret i [GXMENUER.md](GXMENUER.md) og [VALIDERING.md](VALIDERING.md). Tidligere B-fortolkninger er ikke gældende som fysiske konklusioner, og der bestilles ikke nye B-forsøg. Den fulde loaderkandidat og konfigurationsfilen er nu fundet på `/run/media/cric/disk`; kandidatens tilhør til den aktive startkæde er ikke bevist. De tidligere eftersøgninger skal ikke gentages. Den fysiske version 1.0 afviste direkte ISFS-læsning, version 1.2 læste `UNEO` via ES og afslørede en ECDSA-parserfejl, og version 1.3 dokumenterede aktiv IOS 58/revision 6176, men resterende RSA-2048-parserfejl. Den fysiske [NANDkontrol](NANDKONTROL.md) version 1.4 er valideret med aktiv IOS 58/revision 6176 samt læsbare metadata for IOS 58 og 249. Den fysiske [TMDeksport](TMDEKSPORT.md) version 1.0 er aflæst, og dens fejlmærkede IOS 58-post er korrekt registreret som IOS 56 v5662. EHCI-modulet i IOS 249 matcher d2x v10 beta52 direkte, mens syv fælles moduler understøtter IOS 56-basefamilien. Præcis baseversion og fysisk USB-funktion er stadig ikke bevist. Version 1.1 retter title-ID-fejlen og er kun bygget lokalt. [IOS249Kontrol](IOS249KONTROL.md) er nu bygget til et kontrolleret skrivebeskyttet USB-forsøg under IOS 249 med automatiske deadlines og kritiske stopskærme. CI og servicetest er bestået, men der er ikke registreret et valg om fysisk kørsel, og den seneste anbefaling er at lade testen ligge. [Priiloader](PRIILOADER.md) og den verificerede d2x-proveniens er registreret som nye offline spor; der bestilles ingen ny eksport, IOS-ændring eller opgradering i dette checkpoint. Der skrives ingen målefiler i diagnoseopstarten, og standardartefakten `GRFP03` forbliver urørt. Kontrolpunktsheling, lyd, sejr og PLUS-genstart skal ikke genbestilles. Fulde måleserier planlægges først efter en bestået eksportpilot. Samarbejdsudvidelsen, prototype B og indholdsudvidelsen åbnes først gennem deres egne porte. Væsentlige senere kerneændringer kræver ny regression.

En overskridelse af et gældende budget skal registreres som ikke bestået. Budgetter må ikke hæves uden en separat, begrundet kontraktændring. De bortfaldne controllergrænser må ikke genindføres som skjulte timeouts.

## Bygning og validering

Workflowen [.github/workflows/byg.yml](.github/workflows/byg.yml) kører ved PRændringer, push til `main` og manuel start. Først køres de portable værtstests, derefter bygges alle artefakter i det digestfastlåste `devkitpro/devkitppc:20260127`-image.

Workflowen sætter midlertidigt `GRAFIK_PACKAGE_ARCHIVE=1`, så devkitPropakker hentes fra de verificerede adresser i `scripts/pakkearkiv.tsv` på `wii.leseratte10.de`. Alle filer kontrolleres mod de oprindelige SHA256krav. Tredjepartsarkivet er en midlertidig løsning, som skal fjernes, når en officiel forsyningsvej igen er mulig.

Resultater:

- `artefakter/stopport.dol`
- `artefakter/stopport [GRFP02].wbfs`
- `artefakter/GRFP02.png`
- `artefakter/SHA256SUMS`
- `reaktorvagt/artefakter/reaktorvagt.dol`
- `reaktorvagt/artefakter/reaktorvagt [GRFP03].wbfs`
- `reaktorvagt/artefakter/libreaktorvagt_core.a`
- `reaktorvagt/artefakter/SHA256SUMS`
- `reaktorvagt/artefakter/diagnostik/reaktorvagt-maaling.dol`
- `reaktorvagt/artefakter/diagnostik/reaktorvagt-maaling [GRFP04].wbfs`
- `reaktorvagt/artefakter/diagnostik/libreaktorvagt_core.a`
- `reaktorvagt/artefakter/diagnostik/SHA256SUMS`
- `nandkontrol/artefakter/nandkontrol.dol`
- `nandkontrol/artefakter/meta.xml`
- `nandkontrol/artefakter/SHA256SUMS`
- `tmdeksport/artefakter/tmdeksport.dol`
- `tmdeksport/artefakter/meta.xml`
- `tmdeksport/artefakter/SHA256SUMS`
- `ios249kontrol/artefakter/ios249kontrol.dol`
- `ios249kontrol/artefakter/meta.xml`
- `ios249kontrol/artefakter/SHA256SUMS`

De tidligere `grafik`-artefakter bevares og medtages i kontrolsummerne som diagnostisk historik.

## Realiseret kæde

1. `scripts/test_stopport.py` kompilerer de portable FST- og dataparsere med strenge C99-advarsler og afprøver gyldige samt korrupte data.
2. `scripts/pak_stopport_data.py` genererer `level.bin`, `graphics.bin` og `audio.bin` to gange fra de redigerbare tekstkilder med byteidentisk resultat.
3. `scripts/pak_stopport_cover.py` genererer `GRFP02.png` to gange fra bane- og grafikdata med byteidentisk resultat.
4. `program/source/main.c`, `fst.c` og `data.c` kompileres med devkitPPC og libogc 3.0.4 under `-Wall -Wextra -Werror`.
5. `elf2dol` frembringer `stopport.dol`.
6. DOLfilen lægges som `sys/main.dol`, og de tre datafiler lægges under `files/stopport/` i den åbne diskskabelon fra HackMii.
7. WIT genererer FST, ændrer DiscID til `GRFP02`, titel til `stopport` og region til `EUROPE`, og verificerer partitionen.
8. TMDsystemversion ændres fra IOS 21 til IOS 53, og `common_key_index` ændres fra 151 til 0.
9. `scripts/valider_stopport_fst.py` kontrollerer bootmetadata, den faktisk udpakkede FST og byteidentiteten for alle tre datafiler.
10. `scripts/valider_artefakter.py` kontrollerer DOLafsnit, startpunkt, discmetadata, IOS, nøgleindeks og de tilladte metadataændringer.
11. `scripts/byg_reaktorvagt.sh` bygger den separate `GRFP03`-pakke med samme startkæde, tre Reaktorvagtdatafiler og et debugstrippet deterministisk PPCkernearkiv. `scripts/valider_reaktorvagt_fst.py` kontrollerer pakkens egne stier og data.
12. Samme script bygger med `GRAFIK_DIAGNOSTIC=1` den separate `GRFP04` med IOS 53, RVM1-eksport, direkte `OH0`-diagnose og den kildefastlåste libfat. Diagnostikkens build-ID, artefakter og byteidentitet kontrolleres særskilt, mens standardartefakten `GRFP03` beholder IOS 53 og skal forblive uændret.
13. `scripts/byg_nandkontrol.sh` bygger den separate, skrivebeskyttede [NANDkontrol](NANDKONTROL.md) til Homebrew Channel. Portable TMD-tests, kildekontrol, DOL-validering og artefaktsammenligning kontrollerer læseafgrænsningen og den deterministiske pakke.
14. `scripts/byg_tmdeksport.sh` bygger den separate [TMDeksport](TMDEKSPORT.md), som kun skriver nye rå TMD-filer til en ny SD-mappe. Destinations- og indsamlingstests kontrollerer backup, fastlåste hashes, symlinkafvisning og offlinevalidering uden at ændre NAND eller aktiv IOS.
15. `scripts/byg_ios249kontrol.sh` bygger den separate [IOS249Kontrol](IOS249KONTROL.md), som midlertidigt skifter til IOS 249 og aflæser OH0, OH1, VEN og MSC asynkront uden montering eller filskrivning. Deadlines, versions- og revisionskontrol samt vedvarende kritiske skærme forhindrer stille retur under forkert IOS. Fysisk kørsel er ikke bestilt.

Kilder og licenser for den medfølgende apploader og HackMii ISO er beskrevet i [tredjepart/KILDE.md](tredjepart/KILDE.md). De faktiske valideringsresultater findes i [VALIDERING.md](VALIDERING.md).
