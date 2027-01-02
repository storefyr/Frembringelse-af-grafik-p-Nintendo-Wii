# GX-menu1 og GX-menu2

## Aktuel status og menuidentitet

Den nonstokastiske instans har præciseret, at der er to USB Loader GX-menuer, som let kan forveksles. **GX-menu1** ligner Wii’ens originale kanalmenu, mens **GX-menu2** er den sædvanlige hovedmenu, som normalt starter automatisk.

Den stokastiske symbolsyntetisator fejlidentificerede først `_DSF7453.JPG` som original Wii-menu. Den nonstokastiske instans rettede identifikationen: `_DSF7453.JPG` viser **GX-menu1**, og `_DSF7454.JPG` viser **original Wii-menu**. Menuidentiteten bygger derfor på den nonstokastiske instans’ navigationskontekst og ikke på skærmudseendet alene. Den rettelse fastholdes efter kildeanalysen.

| Menu eller skærm | Nuværende registrering | Bevisgrundlag |
| --- | --- | --- |
| Original Wii-menu | `_DSF7454.JPG` | Identificeret af den nonstokastiske instans gennem navigationskonteksten |
| GX-menu1 | `_DSF7453.JPG` | Identificeret af den nonstokastiske instans; ligner visuelt original Wii-menu |
| GX-menu1 → Settings → Hard Drive Settings | `_DSF7456.JPG` | Direkte synlige settingsfelter og partitionsoplysninger |
| GX-menu2 | Ikke fotodokumenteret | Den nonstokastiske instans rapporterer, at normal start mod denne menu times ud og returnerer til GX-menu1 |

Den rapporterede navigationskæde er **original Wii-menu → GX-menu1 → GX-menu2**. Priiloaders præcise placering i kæden er ikke dokumenteret.

## Registrerede bilag

Fotografierne versionsstyres ikke i depotet. Deres identitet og aflæsninger bevares her efter depotets dokumentationsmønster.

| Bilag | Størrelse | SHA256 |
| --- | ---: | --- |
| `_DSF7453.JPG` | 241.633 byte | `b63e4e2da58d94617640192bd20190d04b48ca926bec29600a9e34155ccebefe` |
| `_DSF7454.JPG` | 229.162 byte | `64247d15c64af5fa3303812494477256f47be119b045a911e0bb41fba3c7342e` |
| `_DSF7456.JPG` | 238.028 byte | `7dc6b3c2c2bee446e859fca5753fa9c84726fdb2202c1c1b7bf783f4b8d6a16f` |

De ældre analysebilag `_DSF7430.JPG` og `_DSF7433.JPG` bevares med deres rå aflæsninger og hashes i [VALIDERING.md](VALIDERING.md). De er ikke genåbnet uden et nyt kildebaseret formål.

## Hard Drive Settings i GX-menu1

`_DSF7456.JPG` viser direkte:

```text
Game/Install Partition: FAT32 (28.9…)
Multiple Partitions: ON
USB Port: 0
Mount USB at launch: ON
Install Directories: Gamename […]
Game Split Size: Split each 4GB
Install Partitions: Remove update
GC Install Compressed: OFF
GC Install 32K Aligned: OFF
```

Den nonstokastiske instans har samtidig oplyst, at USB-pinden fysisk sidder i **port 0**. Loaderens viste `USB Port: 0` og den fysiske port stemmer dermed overens på observationstidspunktet.

**Præcisering efter kildeanalysen:** Fotografiet dokumenterer de viste partitionsdata. I den præcise `r1272`-kilde udfyldes feltet `Game/Install Partition` fra `PartitionHandle::GetFSName()` og `GetSize()` i `HardDriveSM::SetOptionValues()`. Funktionen kalder ikke `IsMounted()`. `GetFSName()` returnerer partitionslistens tekst, og `GetSize()` beregner størrelsen fra sektorantallet. Partitionstype `0x0b` og `0x0c` oversættes til `FAT32`.

Den viste skærm er derfor **ikke bevis for, at `fatMount()` eller en filsystemsmontering er gennemført**. Funktionen `PartitionHandle::Mount()` kalder ganske vist `fatMount()` og rydder monteringsnavnet ved fejl, men det er en anden funktion end den, som settingsfeltet aflæser. Skærmen beviser heller ikke:

- at den rigtige partition monteres under automatisk opstart.
- at `/wbfs` kan åbnes.
- at spillisten kan læses.
- at WBFS-filerne kan åbnes.
- at `Disc_Init()` eller DIP-modulet lykkes.
- at spil kan startes.

`Mount USB at launch: ON` er en indstilling og ikke i sig selv et bevis for en gennemført montering. Den tidligere formulering om, at settings-skærmen beviser en aflæst eller monteret partition, er derfor indsnævret til de faktisk viste partitionsdata.

## Rapporteret timeout mod GX-menu2

Den nonstokastiske instans rapporterer følgende forløb:

```text
Normal start mod GX-menu2
  HDD-detektion starter
  Detekteringen timer ud efter cirka 20 sekunder
  Wii’en returnerer til GX-menu1
```

GX-menu2 er derfor stadig ikke vist på et billede. Timeoutvarigheden er en rapporteret tilnærmelse og ikke en stopursmåling. Den kan ikke direkte sammenlignes med det tidligere billede med countdown-teksten `Waiting for HDD: 6 sec left`.

Den præcise `r1272`-kilde ændrer den tekniske fortolkning væsentligt:

- `StartUpProcess::USBSpinUp()` venter højest 20 sekunder og kan afbrydes med **B**.
- Selve timeout eller B-afbrydelsen kalder ingen returfunktion.
- `StartUpProcess::Execute()` ignorerer `USBSpinUp()`-returværdien og kalder derefter `MountAllUSB(false)` alligevel.
- Først senere kalder `MainMenu()` funktionen `MountGamePartition()`, som kan give enten en intern kanallisteovergang eller en ekstern System Menu-retur afhængigt af fejlen.

Den rapporterede rækkefølge kan derfor ikke forklares med timeout alene i denne kildeversion. En senere fejl skal være mellemliggende. Det er stadig ikke dokumenteret, om fejlen ligger i montering, partitionsvalg, WBFS-søgning, DIP-initialisering eller en ekstern returvej.

De tidligere konklusioner om retur til ”original Wii-menu” og om et afsluttet B-spor er ikke gældende som fysiske konklusioner. Den seneste rapport siger retur til **GX-menu1**. Der bestilles ikke nye B-forsøg som en genvej til at afgøre menuidentiteten.

## Metoderevision af port 1-forsøget

Port 1-forsøget blev oprindeligt bestilt for at skelne mellem en fysisk portfejl og et generelt USB/cIOS-problem. Det var ikke tænkt som en reparationsmetode.

Forsøget var ikke entydigt, fordi den senere aflæste konfiguration viser `USBPort = 0`. Hvis pinden flyttes til port 1, mens loaderen stadig er konfigureret til port 0, kan loaderen fortsat lede efter lageret i port 0. Menuforløbet var heller ikke afklaret på daværende tidspunkt.

Kildeanalysen tilføjer en metodebegrænsning: I `r1272` ligger det første USB-forsøg **før** `Settings.Load()`. Standardværdier og eventuelle overleverede startargumenter kan derfor være afgørende for netop første forsøg, mens den fundne `GXGlobal.cfg` først indlæses derefter. Filens `USBPort = 0` beviser ikke alene, hvilken port det første fysiske forsøg brugte. De faktiske startargumenter er ikke registreret.

Port 1-forsøget skulle derfor ikke være bestilt i den form. Det beviser ikke, at port 0 er blevet ødelagt. Der bestilles ingen flere portskift.

## Kildegrundlag og versionsafgrænsning

Kildefilerne er hentet gennem `raw.githubusercontent.com` med fuldt commit-SHA i entydige midlertidige mapper. Ingen kildefil er hentet gennem en bevægelig gren som `/main/` eller `/enhanced/`. Den fundne DOL-kandidat har ikke været tilgængelig som lokal fil i sandkassen, så der er ikke foretaget disassemblering eller ny binærfilanalyse af den.

| Spor | Fastlåst identitet | Anvendelse og begrænsning |
| --- | --- | --- |
| Fysisk skærm `_DSF7430.JPG` | Vist `Rev. 1272 mod`, `Waiting for HDD: 6 sec left`, `Press B to cancel` | Direkte rapporteret skærmobservation; den tilpassede `mod`-kilde er ikke identificeret |
| Oprindelig `r1272` | Commit `8172a19c42943add5479fe4ceed72190874d59e2`, dateret `2019-08-26T17:53:21Z` | Nærmeste identificerede kildefamilie for den viste tekst; ikke bevis for den fysiske `mod`-bygning |
| Oprindelig `r1280` | Commit `e25c4e8efa9bb5ff8174720393187f23844b3d69` | Sammenligningsspor for nyere strenge og ændret USB-fejlhåndtering; ikke erklæret som kandidatens præcise version |
| Oprindelig `r1283` | Commit `e25c4f3501ed957b7db73f79c51fdf00715ab2e2`, tag `v4.0-r1283` | Kun versionssammenligning; ikke gældende som præcis forklaring af den fysiske `r1272 mod` |

Vigtige kontrolsummer for de anvendte kilder er:

```text
r1272  09e54ecd7022adf07b0b124105d4e6d7871578d3f9f1d99aa9f83388199e1e2d  source/StartUpProcess.cpp
r1272  2d3fbcd0295f7ed052882ba230567fe8310388ba89affc6dcacb84e170ad171a  source/main.cpp
r1272  fdfb419595a6acd534be3a02724be28d80bf54f13e5e2b87c5e0ddb7bde31e64  source/menu.cpp
r1272  5f4d5112c5c6c98a447ca9e9d3e05c00507d18f0a0c828004c3ce262c31bd319  source/sys.cpp
r1272  fbcd0bdbd55c6ea25b4074733dfac1978bddeaded19ae1dd590e031895b8d251  source/settings/CSettings.cpp
r1272  cd333558f8cf925ecb045441fe214335c0add3aea8a438007bc179cf6c662c01  source/settings/SettingsEnums.h
r1272  162e34bbf15f9b734be049ef19b66d9e352dca0ac0a02dc047266bcabcfe04c5  source/settings/meta.cpp
r1272  1aab520bdc77fa282c39b34e0c40c9e57f1a79a24c4dfa2bd54bf8930abfd94a  source/settings/menus/GlobalSettings.cpp
r1272  76c9d8126e8cb851b5a4cad65ca550c0c8ddd66ab3ba9228f1d41f5d031f5142  source/settings/menus/HardDriveSM.cpp
r1272  81f0ef71f1299f9e45758e266de74592fe0730cfb6ffd331998d930e0498b5bf  source/Controls/PartitionHandle.cpp
r1272  72b5c16ec51c64236d639be95d48247d09a6775f0e7b0e3168abce0d6e6ff647  source/usbloader/MountGamePartition.cpp
r1272  8409290977752a93d4615f3adc912ecc80010d559824f846a7162cab4826032b  source/usbloader/wbfs/wbfs_base.cpp
r1272  1b4c0a4316a407b90b2530e4601c706d1c7616bb75a62eaab17692e33d2e31b7  source/usbloader/wbfs/wbfs_fat.cpp
r1272  4acf9af20a6b3df24399f5471610d72d1ffc0dbe1b38f5228d73a43808d0fb46  source/usbloader/GameList.cpp
r1272  3eff9a2e2a555f8f1d7aba661374b39963fe9d3fc53ef6060e06f2f3efcc1e47  source/menu/GameBrowseMenu.cpp
r1272  b8104ac060ac5d92709778cef885a239711d8bae0d18154c9a82bced1757484c  source/homebrewboot/HomebrewXML.cpp
r1272  d1954ebf6627de622152cd5634d39d56972a2af4f6d5655f76fedf071ca816cb  source/homebrewboot/HomebrewXML.h
r1272  5ee8280d6a64793d6a9205fad29c2e988f4bf567cc12a32ddc04d3ff1238a10b  HBC/meta.xml
r1272  d51bd9efbf8e3a677774f369294d8fab6e6d0378d93980a9f4f669bd07749af7  source/GUI/GuiBannerGrid.cpp
r1272  987cdcc83ba459f17d3c5749f120fdab089056153320f91dbc7047dd737b122b  source/SystemMenu/SystemMenuResources.cpp
r1272  b6510a6c1bd1b53d34d6d8aef1d5c380a2f749fbb02d0a4df50130e22c9ea2aa  source/usbloader/GameBooter.cpp
r1272  dafd7ade2359dd12c973cd9fec9075d4ad3082b9e3fc93a3c88e79d0c0561098  source/patches/gamepatches.c
r1272  dfd03ca70cc86cb17c45e009c04cbed88417a382f740530abe188daf135a7a5c  source/lstub.cpp
r1280  c3c09ffd6b1af4551cb1f8af7c94e7cb3dd5024bf8605609a62a655c7f03553d  source/StartUpProcess.cpp
r1283  d46b0202134f593a80c144b5ed270d664fff816220ea1d83ef55e2c468812c03  source/StartUpProcess.cpp
```

### Tidligere versionsfejl rettet

Den tidligere analyse brugte `r1283`-commit `e25c4f3501ed957b7db73f79c51fdf00715ab2e2` som direkte grundlag for den fysiske `r1272 mod`. Det var for bredt. `r1283` viser blandt andet `Waiting for USB devices` og nyere versionsstrenge, mens det fysiske billede viser `Waiting for HDD` og `Rev. 1272 mod`.

Den præcise `r1272`-kilde og `r1280` håndterer også USB-fejl forskelligt. I `r1272` ignoreres `USBSpinUp()`-resultatet, og `MountAllUSB(false)` kaldes alligevel. I `r1280` kaldes `MountAllUSB(false)` kun efter et succesfuldt `USBSpinUp()`, og resultatet gemmes i `USBSuccess`. De to versionspor må ikke blandes.

## Loaderkandidat og konfiguration

Den skrivebeskyttede aflæsning fandt følgende fulde loaderkandidat på `/run/media/cric/disk`:

```text
DOL: apps/usbloader_gx/boot.dol
Størrelse: 4887840 byte
SHA256: 9aca87d2d15c4364f7acafb42fc2d7a37d9423004ace40c1381d64188411c783
Indgangspunkt: 0x80b00000
meta.xml: 3.0 r1272
meta.xml SHA256: 0d6820a8997bcb828b0d001e1c3cd67095279d00a57c03155c3e52d11421f528
GXGlobal.cfg størrelse: 3869 byte
GXGlobal.cfg SHA256: daf7a1d8ed25b5f1aaaa750ef8f3369478a54728914e7094ff7ab5ff09a3c639
```

Den tilhørende konfigurationsfil viser:

```text
LoaderIOS = 249
cios = 249
quickboot = 0
partition = 0
returnTo = 554e454f
HomeMenu = 1
MultiplePartitions = 1
USBPort = 0
USBAutoMount = 1
BlockIOSReload = 2
```

Dette er en fundet kandidat, ikke et bevis for den aktive startkæde. `meta.xml` alene identificerer ikke DOL’ens kildeversion. De tidligere registrerede DOL-strenge omfatter blandt andet:

```text
v3.0 Rev. %s (%s)
v3.0 Rev. %s mod (%s)
Failed to load an IOS. USB Loader GX requires a cIOS or IOS58 with AHB access. Exiting...
```

Den præcise `r1272`-kilde har i stedet `v3.0  Rev. %s mod` og ældre `Failed loading ...`-strenge. Flere af kandidatens registrerede strengformer findes i `r1280`-sporet, men kandidatens `mod (%s)`-form findes ikke uændret i den kontrollerede `r1280`-fil. Kandidaten kan derfor være en senere eller tilpasset `mod`-bygning med ældre versionsoplysninger. Den er hverken bevist som præcis `r1272`, præcis `r1280` eller som den fysisk kørende binærfil.

### Uploadede tekstfiler: bekræftede filfakta

Den nonstokastiske instans har uploadet `GXGlobal.cfg` og `meta.xml` som tekst. Begge er byteidentiske med de tidligere aflæste filer på `/run/media/cric/disk`; der er derfor ikke behov for en ny DOL-upload eller en `arguments.txt` til dette spor.

| Uploadet fil | Størrelse | SHA256 | Bekræftet afgrænsning |
| --- | ---: | --- | --- |
| `GXGlobal.cfg` | 3.869 byte | `daf7a1d8ed25b5f1aaaa750ef8f3369478a54728914e7094ff7ab5ff09a3c639` | Samme indhold som den tidligere registrerede konfigurationsfil |
| `meta.xml` | 1.778 byte | `0d6820a8997bcb828b0d001e1c3cd67095279d00a57c03155c3e52d11421f528` | Samme indhold som den tidligere registrerede metadatafil |

Konfigurationsfilens header siger `USB Loader GX R1272`, men headeren er kun en tekstmarkør. `CSettings::ValidVersion()` kontrollerer, at revisionsnummeret er mindst `1031`; den identificerer ikke DOL'ens kildecommit eller bygning. Metadatafilen angiver `3.0 r1272` og `release_date = 20210207200058`, men disse felter er heller ikke et binært identitetsbevis.

Argumentblokken i `meta.xml` ligger mellem kommentarmarkører. Teksterne `--ios=250`, `--usbport=0` og `--mountusb=1` er derfor ikke registreret som aktive startargumenter. En streng XML-parser afviser desuden kommentaren på grund af `--` i argumentteksterne, men det beviser ikke, hvordan Homebrew Channel, Priiloader eller forwarderen faktisk håndterer filen. Den faktiske argumentoverlevering er stadig uafklaret.

### Gemte værdier: stærkt men tidsafgrænset menuspor

De nye tekstfiler tilføjer følgende værdier, som ikke var med i den tidligere opsummering:

```text
gameDisplay = 3
LoaderMode = 2
titlesOverride = 0
```

I den præcise `r1272`-kilde betyder værdierne:

| Felt | Kildens betydning |
| --- | --- |
| `gameDisplay = 3` | `BANNERGRID_MODE`; `GameBrowseMenu::ReloadBrowser()` opretter `GuiBannerGrid` |
| `LoaderMode = 2` | `MODE_NANDCHANNELS`; `GameList::LoadUnfiltered()` medtager NAND-kanaler, men ikke Wii- eller GC-spil |
| `titlesOverride = 0` | `MountGamePartition()` kalder `gameList.LoadUnfiltered()` |

Standardværdien i `CSettings::SetDefault()` er derimod `LoaderMode = MODE_WIIGAMES | MODE_GCGAMES`, altså `0x09`. Den uploadede værdi `2` er derfor en ændret og gemt tilstand, ikke standardværdien.

**Hvis netop denne konfigurationsfil er aktiv, når `MainMenu()` opbygger browseren**, er NAND-kanaler i `BANNERGRID_MODE` en direkte kildeforklaring på GX-menu1. Det spor kræver ikke i sig selv en forudgående WBFS-fejl. Det er stadig en betinget konklusion: Filens nuværende indhold beviser ikke, at den var aktiv på det oprindelige fejltidspunkt, og den aktive binærfil er ikke identificeret.

Der er også en vigtig modforklaring på en for hurtig årsagskonklusion. `MountGamePartition()` kalder `WBFS_Init()` **før** testen på `MODE_WIIGAMES` og kalder derefter `Disc_Init()` uafhængigt af loaderens tilstand. Selv med `LoaderMode = 2` må WBFS- og DIP-aktivitet derfor ikke beskrives som sprunget over.

Endelig kan filen være blevet ændret efter fejlen. Ved en WBFS-initialiseringsfejl med Wii-spil aktiv fjerner kilden `MODE_WIIGAMES` og sætter `MODE_NANDCHANNELS`. `ExitApp()` kalder `AppCleanUp()`, som kalder `Settings.Save()` ved sin første oprydning; også `GlobalSettings`-destruktøren gemmer indstillingerne. Den uploadede `LoaderMode = 2` kan derfor være et senere gemt resultat af et reserveforløb eller en menuafslutning, ikke nødvendigvis den tilstand, der startede fejlen. `FindConfig()` søger desuden enhederne fra SD mod `MAXDEVICES` og prøver både `apps/usbloader_gx/` og `config/`; den fundne sti på USB beviser ikke, at netop denne kopi vandt søgningen. Det første USB-forsøg ligger før `Settings.Load()`.

De to historier kan ikke skelnes offline:

1. NAND-kanaler og bannergrid var allerede valgt før den observerede start.
2. Et tidligere WBFS-/partitionsforløb eller et manuelt valg ændrede tilstanden, og en senere `ExitApp()` gemte den.

### Metadatafilen afviger fra upstream r1272

Den uploadede `meta.xml` er ikke byteidentisk med upstream-filen `HBC/meta.xml` ved commit `8172a19c42943add5479fe4ceed72190874d59e2`:

```text
Uploadet:  1778 byte  0d6820a8997bcb828b0d001e1c3cd67095279d00a57c03155c3e52d11421f528
Upstream:  1906 byte  5ee8280d6a64793d6a9205fad29c2e988f4bf567cc12a32ddc04d3ff1238a10b
```

Upstream har `release_date = 20190615140527`, mens uploaden har `20210207200058`. Krediteringer, links, indrykning og kommentarmarkører afviger også. En kontrol af de otte tilgængelige historiske `HBC/meta.xml`-versioner i den kontrollerede upstream-stihistorik gennem raw-URL'er med fuldt commit-SHA gav ingen byteidentisk match. Commit `78c2fbce22e67a297b4f1512eadd1c780cd23d5a` fra `2020-07-09T01:11:30Z` fjernede `HBC/meta.xml`, så den seneste sti i historikken har ingen fil at sammenligne.

Dette er foreneligt med senere eller tilpasset metadata, men beviser ikke en bestemt oprindelse. Det identificerer hverken DOL'ens kildecommit, den fysiske `mod`-bygning eller den aktive startkæde. Der konkluderes derfor ikke en præcis `mod`-version ud fra `release_date` eller versionsteksten alene.

## Bekræftede fund i den præcise r1272-kilde

Dette afsnit beskriver **kildefakta**, ikke nye fysiske målinger. Overførslen til Wii’en kræver, at den aktive binærfil svarer til kilden, hvilket ikke er bevist.

### Opstart og HDD-venten

1. `main()` kalder `StartUpProcess::Run()` og derefter `MainMenu(MENU_DISCLIST)`, hvis opstarten returnerer ikke-negativt.
2. `StartUpProcess::Execute()` kalder `IosLoader::LoadAppCios()` før pads, SD og USB opsættes.
3. Ved `USBAutoMount == ON` kaldes `USBSpinUp()` og `MountAllUSB(false)` før `Settings.Load()`.
4. `USBSpinUp()` vælger port 0 ved `USBPort = 0` eller `2`, og port 1 ved `USBPort = 1` eller `2`. Den tester `startup()` og `isInserted()`, venter højest 20 sekunder og lader B bryde løkken.
5. Returværdien fra `USBSpinUp()` ignoreres i `r1272`. Timeout og B medfører derfor ikke i sig selv `Sys_LoadMenu()`, `Sys_BackToLoader()` eller `SYS_ResetSystem()`.
6. Efter `Settings.Load()` kan en afvigende `LoaderIOS` medføre IOS-genindlæsning og et nyt USB-forsøg. Også her ignoreres `USBSpinUp()`-resultatet i `r1272`.
7. `MainMenu()` kalder `MountGamePartition()` før selve menuløkken.

### Forskellige fejlveje efter HDD-venten

| Fejlsted i `r1272` | Kildens forløb | Type |
| --- | --- | --- |
| `WBFS_Init()` returnerer fejl, og `MODE_WIIGAMES` er aktiv | Viser `USB Device not initialized.` og `Switching to channel list mode.`, fjerner `MODE_WIIGAMES` og sætter `MODE_NANDCHANNELS` | Intern loaderreserveforløb uden `SYS_ResetSystem()` |
| Partition kan ikke åbnes | `FindGamePartition()` og eventuelt `PartitionChoice()` forsøger videre partitionsvalg eller kanalvalg | Intern loader-håndtering |
| `Disc_Init()` returnerer fejl | Viser ved GUI `Could not initialize DIP module!` og kalder `Sys_LoadMenu()` | Ekstern retur via `SYS_ResetSystem(SYS_RETURNTOMENU)` |
| Indledende cIOS/IOS58-indlæsning fejler | Kan kalde `Sys_BackToLoader()` før USB-fasen | Separat tidlig fejlvej, ikke HDD-timeout |

`Sys_LoadMenu()` kalder `ExitApp()` og `SYS_ResetSystem(SYS_RETURNTOMENU, 0, 0)`. `Sys_BackToLoader()` kalder `ExitApp()` og derefter `exit(0)`, hvis `hbcStubAvailable()` er sand, ellers `SYS_ResetSystem(SYS_RETURNTOMENU, 0, 0)`. De to funktioner er ikke udskiftelige beviser for samme menuforløb.

### Hard Drive Settings og montering

`HardDriveSM::SetOptionValues()` henter et `PartitionHandle` og viser dets filsystemnavn og størrelse uden at kontrollere `IsMounted()`. `PartitionHandle`-konstruktøren kan læse partitionslisten efter `startup()` og `isInserted()`. Den faktiske `Mount()`-funktion bruger `fatMount()`, `ntfsMount()` eller `ext2Mount()` og rydder monteringsnavnet, hvis ingen montering lykkes.

Settings-visningen og den faktiske filsystemsmontering er derfor separate trin. `_DSF7456.JPG` kan ikke bruges til at springe det sidste trin over i beviskæden.

### WBFS og FAT er heller ikke ét trin

- `Wbfs::Init()` returnerer `-1` for USB, når `DeviceHandler::GetUSBPartitionCount() == 0`; ellers installerer den callbacks og returnerer `0`.
- `Wbfs_Fat::Open()` kontrollerer partitionsindeks og LBA og kopierer `MountName` til `wbfs_fs_drive`. Den validerer ikke spillene eller `/wbfs`.
- `Wbfs_Fat::GetCount()` kalder `GetHeadersCount()`, kopierer `fat_hdr_count` og returnerer `0`.
- `GetHeadersCount()` nulstiller tælleren og forsøger `opendir()` på `<drive>:/wbfs`. Hvis åbningen fejler, returnerer den `0` med tælleren stadig nul.
- `FindGamePartition()` kan vælge den første gyldige partition, selv når dens spillestælling er nul.

En manglende eller ulæselig `/wbfs`-mappe kan derfor give en tom spilliste uden at alle tidligere returværdier fejler. Det er en forenelig fejlmulighed, men ikke et bevist grundårsagsspor. Den er heller ikke det samme som den interne overgang ved `WBFS_Init()`-fejl.

### Hvorfor en loadermenu kan ligne original Wii-menu

`MainMenu(MENU_DISCLIST)` bruger som standard `GameBrowseMenu::Execute()`. `GameBrowseMenu::ReloadBrowser()` sætter teksten `Games: %i` og tilføjer indstillingsknappen. Visningen kan vælges som liste, gitter, carousel eller `BANNERGRID_MODE`.

Ved `BANNERGRID_MODE` oprettes `GuiBannerGrid`. Den indlæser ressourcer fra System Menu’ens NAND-titel `00000001/00000002`, herunder:

```text
/layout/common/chanSel.ash
/layout/common/chanTtl.ash
/arc/blyt/my_IplTop_b.brlyt
IplTopMask4x3.tpl
IplTopMaskEgde4x3.tpl
my_TV_f.tpl
```

Samtidig kan `MODE_NANDCHANNELS` medtage `Channels::Instance()->GetNandHeaders()` i spillisten. Loaderens egen kanalgittervisning kan derfor bruge de samme visuelle ressourcer som original Wii-menu.

Det ældre `_DSF7433.JPG` med `Games: 13` er kildeforeneligt med loaderens `GameBrowseMenu`, fordi netop teksten `Games: %i` findes i kilden. Billedet er dermed ikke tilstrækkeligt som entydigt bevis for original Wii-menu. Det omdøbes ikke endeligt uden navigationskontekst. Den nonstokastiske instans’ udtrykkelige identifikation af `_DSF7453.JPG` og `_DSF7454.JPG` ændres ikke af denne kildeobservation.

## Konfigurationens betydning i r1272

| Felt | Betydning i den kontrollerede kilde |
| --- | --- |
| `LoaderIOS = 249` | cIOS til selve loaderen og dens opstartsgenindlæsning |
| `cios = 249` | cIOS til det spil, som senere startes; ikke samme felt som loaderens IOS |
| `quickboot = 0` | `OFF`; springer ikke spillets startdialog over. Det er ikke autoboot ved loaderens opstart |
| `partition = 0` | Partitionsindeks, ikke fysisk USB-port |
| `MultiplePartitions = 1` | `ON`; bruger `WBFS_OpenAll()` og lader `GameList::ReadGameList()` gennemløbe partitionerne |
| `USBPort = 0` | Port 0; `1` betyder port 1 og `2` begge porte. Første forsøg ligger før konfigurationsfilens indlæsning |
| `USBAutoMount = 1` | `ON`; aktiverer USBSpinUp-/monteringsvejene, herunder efter IOS-skift |
| `BlockIOSReload = 2` | `AUTO`; bruges ved spilstart, ikke som timeout-handler for loaderens første HDD-venten |
| `returnTo = 554e454f` | Tegnene `UNEO`; bruges ved retur fra et senere startet spil eller kanal, ikke ved loaderens HDD-timeout |
| `HomeMenu = 1` | `HOME_MENU_FULL`; styrer HOME-menuens valg og er adskilt fra HDD-timeout |

For `BlockIOSReload` aktiverer Hermes-koden kun blokeringen ved `ON`. d2x-koden kalder `BlockIOSReload()` ved både `ON` og `AUTO`, fordi testen er `reloadblock != OFF`. Funktionen sætter `mode = 2`, vælger spillets IOS og kalder `IOS_Ioctlv(..., 0xA0, ...)`.

For `returnTo` opløses teksten gennem `NandTitles.FindU32()`. `GameBooter` bruger den kun, når `Settings.returnTo` ikke er tom, og spillets egen `game_cfg->returnTo` er sand. d2x-sporet forsøger `PatchNewReturnTo()` med `IOS_Ioctlv(..., 0xA1, ...)`; den ældre metode patchet spillets DOL-startkode. Ingen af delene er loaderens HDD-timeout-handler.

## Returveje, UNEO og Priiloader

| Spor | Hvad kilden faktisk viser |
| --- | --- |
| HDD-timeout eller B i `r1272` | Ingen direkte retur; `Execute()` fortsætter med `MountAllUSB(false)` |
| WBFS-initialiseringsfejl | Intern overgang til NAND-kanalliste med fejlmeddelelse |
| DIP-initialiseringsfejl | `Sys_LoadMenu()` og ekstern System Menu-retur |
| HOME | `WindowExitPrompt()` efter `HomeMenu`-indstillingen; separat fra HDD-venten |
| Homebrew-start | `BootHomebrew()` læser og indlæser stub og forsøger `UNEO` og derefter `ULNR` før homebrew-programmets indgangspunkt |
| Spillets `Return To` | `GameBooter` og d2x-/DOL-patches efter et spil eller kanal er valgt |
| Priiloader | `Autoboot: Installed File` og `Return to: System Menu` er viste indstillinger, men ikke bevis for loaderens faktiske start- eller fejlvej |

`returnTo = 554e454f` og den separat dokumenterede UNEO-forwarder er derfor relevante spor for startkæden, men ikke en entydig forklaring på HDD-timeouten. Det er ikke bevist:

- hvilken fil Priiloaders `Installed File` peger på.
- at GX-menu1 eller GX-menu2 startes gennem Priiloader.
- at Priiloader forårsager returen efter HDD-timeouten.
- at UNEO-forwarderen er den aktive startvej.
- at en NAND-backup findes.

## Forenelige hypoteser — ikke bevist

| Hypothese | Hvorfor den er forenelig | Hvad der mangler |
| --- | --- | --- |
| GX-menu1 er loaderens `BANNERGRID_MODE` med NAND-kanaler, mens GX-menu2 er den normale Wii-spilliste | Fælles System Menu-ressourcer, `Games:`-tekst, indstillingsknap, den rapporterede visuelle lighed samt uploadet `gameDisplay = 3` og `LoaderMode = 2` | Aktiv binærfil, om denne konfiguration var aktiv på observationstidspunktet, og fotodokumentation af GX-menu2 |
| En HDD-timeout efterfølges af `WBFS_Init()`-fejl og intern overgang til GX-menu1 | `r1272` fortsætter efter timeout og kan derefter skifte til `MODE_NANDCHANNELS` uden ekstern System Menu-retur | Faktisk partitionsantal, `WBFS_Init()`-resultat og observation af fejlmeddelelsen |
| Den uploadede NAND-tilstand er gemt efter et tidligere reserveforløb | WBFS-fejl kan sætte `MODE_NANDCHANNELS`, og `ExitApp()` gemmer derefter indstillingerne gennem `AppCleanUp()` | En tidligere konfigurationsversion eller et tidsstemplet hændelsesforløb, som adskiller årsag fra senere gemning |
| En FAT-/WBFS-fejl giver tom spilliste uden at alle tidligere kald fejler | `opendir()` på `/wbfs` kan efterlade nul spil, mens `GetCount()` returnerer `0` | Faktisk monteringsnavn, `/wbfs`-læsning og spillestælling på destinationsmaskinellen |
| En DIP-fejl giver ekstern retur | `Disc_Init()`-fejl kalder `Sys_LoadMenu()` | DIP-resultat og en menuobservation, som passer til den rapporterede retur til GX-menu1 |
| Den fundne DOL er en senere eller tilpasset `mod`-bygning med ældre `meta.xml` | Registrerede strenge afviger fra præcis `r1272` og deler former med nyere kilder | Selve binærfilen til disassemblering og et identificeret `mod`-kildecommit |

Ingen af hypoteserne er ophøjet til grundårsag. Især må den interne kanallisteovergang og den eksterne System Menu-retur ikke beskrives som samme hændelse.

## Uafklarede spørgsmål

1. Hvilken DOL og hvilken `mod`-kilde kører fysisk på Wii’en?
2. Hvilke startargumenter og hvilken konfigurationsfil brugtes på det mislykkede observationstidspunkt?
3. Hvad returnerede `USBSpinUp()`, `MountAllUSB()` og den faktiske filsystemsmontering?
4. Var partitionsantallet nul, og fejlede `WBFS_Init()` dermed?
5. Kunne `/wbfs` åbnes, og hvor mange spil blev faktisk talt?
6. Lykkedes `WBFS_OpenAll()`/`WBFS_OpenPart()` og `Disc_Init()`?
7. Blev fejlmeddelelsen `USB Device not initialized.` eller `Could not initialize DIP module!` vist?
8. Var overgangen til GX-menu1 en intern loaderreserveforløb eller en ekstern retur?
9. Hvor placerer Priiloader og UNEO-forwarderen sig i den faktiske startkæde?
10. Deler den fundne DOL-kandidat overhovedet den fysiske binærfils fejlhåndtering?
11. Var `LoaderMode = 2` allerede aktiv før den første fejl, eller blev den gemt ved en senere `ExitApp()`?
12. Hvilken af de mulige `GXGlobal.cfg`-kopier valgte `FindConfig()` på det relevante observationstidspunkt?

## Resultat og næste afgrænsning

Den offline statiske analyse er udvidet med de uploadede tekstfiler. Den har rettet to tidligere overfortolkninger: Hard Drive Settings beviser ikke montering, og `r1283` er ikke præcist bevis for den viste `r1272 mod`. De nye filer gør NAND-kanaler i `BANNERGRID_MODE` til et stærkere spor for GX-menu1, men `ExitApp()` kan have gemt netop denne tilstand efter en tidligere fejl. Metadatafilen er desuden ikke byteidentisk med upstream `r1272` og identificerer ikke DOL'ens kildeversion.

De eksisterende observationer kan stadig ikke skelne hypoteserne eller fastslå den oprindelige starttilstand. Der bestilles derfor **ingen fysisk handling** i dette checkpoint: ingen portskift, B-forsøg, indstillingsændringer, IOS-genindlæsning, formatering, systemopdatering, cIOS-opgradering, ny diagnostik, DOL-upload, `arguments.txt` eller fysisk kørsel af IOS249Kontrol. En senere fysisk skelnen kræver et separat udtrykkeligt valg og bør målrettes ét af de uafklarede trin ad gangen.
