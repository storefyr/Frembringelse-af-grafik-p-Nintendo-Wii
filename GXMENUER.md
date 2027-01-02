# GX-menu1 og GX-menu2

## Aktuel status og menuidentitet

Den nonstokastiske instans har præciseret, at der er to USB Loader GX-menuer, som let kan forveksles. **GX-menu1** er visningen med **bannergrid og NAND-kanaler**, mens **GX-menu2** er hovedmenuen med spillene. Den seneste rapport er, at GX-menu2 ikke længere kan åbnes, og at USB-detektionen for lagerpinden i **port 0** fejler ved valg af GX-menu1.

Den stokastiske symbolsyntetisator fejlidentificerede først `_DSF7453.JPG` som original Wii-menu. Den nonstokastiske instans rettede identifikationen: `_DSF7453.JPG` viser **GX-menu1**, og `_DSF7454.JPG` viser **original Wii-menu**. Menuidentiteten bygger derfor på den nonstokastiske instans’ navigationskontekst og ikke på skærmudseendet alene. Den rettelse fastholdes efter kildeanalysen.

| Menu eller skærm | Nuværende registrering | Bevisgrundlag |
| --- | --- | --- |
| Original Wii-menu | `_DSF7454.JPG` | Identificeret af den nonstokastiske instans gennem navigationskonteksten |
| GX-menu1 | `_DSF7453.JPG` | Identificeret af den nonstokastiske instans som bannergrid med NAND-kanaler; ligner visuelt original Wii-menu |
| GX-menu1 → Settings → Hard Drive Settings | `_DSF7456.JPG` | Direkte synlige settingsfelter og partitionsoplysninger |
| GX-menu2 | Ikke fotodokumenteret | Identificeret af den nonstokastiske instans som spillisten; den kan ikke åbnes i den seneste rapport |

Den tidligere rapporterede navigationskæde var **original Wii-menu → GX-menu1 → GX-menu2**. Den seneste rapport beskriver i stedet, at forsøget på at komme videre fra GX-menu1 stopper ved fejlet USB-detektion i port 0, så GX-menu2 ikke nås. Det præcise menupunkt, den viste fejltekst og den udførte programvej er ikke registreret. Priiloaders præcise placering i kæden er heller ikke dokumenteret.

## Seneste menuafklaring og kildebaseret overgang

Den nonstokastiske instans har nu bekræftet menuidentiteterne direkte: **GX-menu1 = bannergrid med NAND-kanaler**, og **GX-menu2 = hovedmenu med spil**. Det er en fysisk observation af menuerne, ikke en aflæsning af loaderens interne returværdier. Observationen beviser ikke, om fejlen ligger i USB-initialisering, filsystemsmontering, WBFS, partitionsvalg, DIP eller en anden del af startkæden.

Den fastlåste kilde har to uafhængige indstillinger:

| Indstilling | Betydning | Relevante værdier |
| --- | --- | --- |
| `gameDisplay` | Valg af visningsform | `0` = liste, `1` = gitter, `2` = carousel, `3` = bannergrid |
| `LoaderMode` | Valg af titelkilder | `0x01` = Wii-spil, `0x02` = NAND-kanaler, `0x04` = emuNAND-kanaler, `0x08` = GC-spil |

Visningsknapperne i `GameBrowseMenu::MainLoop()` ændrer kun `gameDisplay` og kalder `ReloadBrowser()` (`source/menu/GameBrowseMenu.cpp:1129-1200`). De ændrer ikke `LoaderMode` og kalder ikke `WBFS_Init()`. Et skift fra bannergrid til liste kan derfor ikke i sig selv ændre NAND-kanaler til Wii-spil. Bannergridknappen kontrollerer desuden, om Systemmenuens ressourcer er indlæst.

Den separate `loaderModeBtn` åbner valget **Select titles sources** med **Wii Games**, **Nand Channels**, **EmuNand Channels** og **GC Games** (`source/menu/GameBrowseMenu.cpp:1286-1327`). Hvis det ændrede valg indeholder `MODE_WIIGAMES`, og `gameList.GameCount() == 0`, kaldes `WBFS_Init(WBFS_DEVICE_USB)`. `GameCount()` er størrelsen af den fulde `FullGameList`, ikke den filtrerede visningsliste (`source/usbloader/GameList.h:14-15`). Ved negativ retur vises **USB Device not initialized.** og **Switching to channel list mode.**, hvorefter `MODE_WIIGAMES` fjernes og `MODE_NANDCHANNELS` sættes. Derefter kaldes `gameList.ReadGameList()`, titelindlæsning, filtrering og `ReloadBrowser()`. Ved ikke-negativ retur kaldes `WBFS_ReInit()` før den samme listenindlæsning. Enumværdierne kommer fra `source/settings/SettingsEnums.h:23-30` og `:197-203`.

Dette er en **kildeforenelig forklaring** på, hvorfor et valg af Wii-spil kan ende i GX-menu1 igen. Det er ikke bevist, at det netop var denne knap eller gren, som den nonstokastiske instans brugte, at den analyserede `boot.dol` var aktiv, eller at `WBFS_Init()` var den fysiske fejl. Den separate opstartsvej `MountGamePartition()` kalder også `WBFS_Init()` før testen på `MODE_WIIGAMES` og kalder derefter `Disc_Init()` uafhængigt af loaderens tilstand. Menuobservation alene kan derfor ikke adskille opstartsfejl fra fejl ved et senere titelkildevalg.

Den reproducerbare tilstandsmodel i [scripts/loader_menu_model.py](scripts/loader_menu_model.py) og [tests/test_loader_menu_model.py](tests/test_loader_menu_model.py) kontrollerer disse kildegrene offline. Modellen er ikke et fysisk bevis og dækker ikke alle indirekte kald, rettighedsspærringer eller bibliotekssideeffekter. Den aktuelle `GXGlobal.cfg` var ikke tilgængelig i sandbox under dette checkpoint, så ingen ny konfigurationshash er sammenlignet. Der bestilles ingen fysisk start, indstillingsændring, portskift eller ny diagnostik.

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

**Præcisering efter kildeanalysen:** Fotografiet dokumenterer de viste partitionsdata. I den identificerede `e25c4e5b4…`-kilde udfyldes feltet `Game/Install Partition` fra `PartitionHandle::GetFSName()` og `GetSize()` i `HardDriveSM::SetOptionValues()`. Funktionen kalder ikke `IsMounted()`. `GetFSName()` returnerer partitionslistens tekst, og `GetSize()` beregner størrelsen fra sektorantallet. Partitionstype `0x0b` og `0x0c` oversættes til `FAT32`. `HardDriveSM.cpp` er byteidentisk med den historiske `r1272`-reference; `PartitionHandle.cpp` har kun ændrede include-stier og en GPT-størrelsesberegning i forhold til denne reference, ikke en ændring af de her anvendte settingskald.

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

Den identificerede kilde for `boot.dol` ændrer den tekniske fortolkning væsentligt:

- `StartUpProcess::USBSpinUp()` venter højest 20 sekunder og kan afbrydes med **B**.
- Selve timeout eller B-afbrydelsen kalder ingen returfunktion.
- `StartUpProcess::Execute()` ignorerer `USBSpinUp()`-returværdien og kalder derefter `MountAllUSB(false)` alligevel.
- Først senere kalder `MainMenu()` funktionen `MountGamePartition()`, som kan give enten en intern kanallisteovergang eller en ekstern System Menu-retur afhængigt af fejlen.

Den rapporterede rækkefølge kan derfor ikke forklares med timeout alene i denne kildeversion. En senere fejl skal være mellemliggende. Det er stadig ikke dokumenteret, om fejlen ligger i montering, partitionsvalg, WBFS-søgning, DIP-initialisering eller en ekstern returvej.

De tidligere konklusioner om retur til ”original Wii-menu” og om et afsluttet B-spor er ikke gældende som fysiske konklusioner. Den seneste rapport siger retur til **GX-menu1**. Der bestilles ikke nye B-forsøg som en genvej til at afgøre menuidentiteten.

## Metoderevision af port 1-forsøget

Port 1-forsøget blev oprindeligt bestilt for at skelne mellem en fysisk portfejl og et generelt USB/cIOS-problem. Det var ikke tænkt som en reparationsmetode.

Forsøget var ikke entydigt, fordi den senere aflæste konfiguration viser `USBPort = 0`. Hvis pinden flyttes til port 1, mens loaderen stadig er konfigureret til port 0, kan loaderen fortsat lede efter lageret i port 0. Menuforløbet var heller ikke afklaret på daværende tidspunkt.

Kildeanalysen tilføjer en metodebegrænsning: I både `r1272` og den identificerede `e25c4e5b4…`-kilde ligger det første USB-forsøg **før** `Settings.Load()`. Standardværdier og eventuelle overleverede startargumenter kan derfor være afgørende for netop første forsøg, mens den fundne `GXGlobal.cfg` først indlæses derefter. Filens `USBPort = 0` beviser ikke alene, hvilken port det første fysiske forsøg brugte. De faktiske startargumenter er ikke registreret.

Port 1-forsøget skulle derfor ikke være bestilt i den form. Det beviser ikke, at port 0 er blevet ødelagt. Der bestilles ingen flere portskift.

## Kildegrundlag og versionsafgrænsning

Kildefilerne er hentet gennem `raw.githubusercontent.com` med fuldt commit-SHA i entydige midlertidige mapper. Ingen kildefil er hentet gennem en bevægelig gren som `/main/` eller `/enhanced/`. Den nonstokastiske instans har efterfølgende leveret begge DOL-filer på grenen `vibe/usbloadergx-dol-20270102-070740-249017`, commit `d35b016c5705aef7ffa105ae0a0b1022b7c8306d`. Begge filer er kontrolleret direkte fra dette commit og disassembleret offline. Bevisgrenen er ikke flettet ind i `main` og er ikke godkendt som erstatningsloader.

| Spor | Fastlåst identitet | Anvendelse og begrænsning |
| --- | --- | --- |
| Fysisk skærm `_DSF7430.JPG` | Vist `Rev. 1272 mod`, `Waiting for HDD: 6 sec left`, `Press B to cancel` | Direkte rapporteret skærmobservation; det er stadig ikke bevist, at nogen af de analyserede filer var den kørende binærfil under observationen |
| Oprindelig `r1272` | Commit `8172a19c42943add5479fe4ceed72190874d59e2`, dateret `2019-08-26T17:53:21Z` | Historisk reference; dens strenge og opstartsvej må ikke blandes med den analyserede `boot.dol` |
| Analyseret `boot.dol` | Indlejret revision `1272` og commit-ID `e25c4e5`; kildecommit `e25c4e5b4aecaedafb9597b74f86f3ef1a06b8fb`, dateret `2021-02-04T16:56:34Z` | Identificeret gennem DOL-data, PowerPC-disassemblering og funktionskald; ikke bevist som den kørende loader i den aktive startkæde eller gengivet ved fuld genbygning |
| Analyseret `boot_non480pfix.dol` | Indlejret revision `1272`; ældre streng- og versionsform | En anden og ældre byggefamilie end `boot.dol`; præcist kildecommit og byggeflag er uafklarede |
| Tidligere strengkandidat | Commit `9cabf089ec72e2b296945273fe7a81b096998898`, dateret `2021-02-04T16:23:14Z` | Historisk strengmatch, som er overhalet af den indlejrede commit-ID i `boot.dol`; flere kontrollerede filer er dog byteidentiske med `e25c4e5b4…` |
| Oprindelig `r1280` | Commit `e25c4e8efa9bb5ff8174720393187f23844b3d69` | Sammenligningsspor for nyere strenge og ændret USB-fejlhåndtering; ikke gældende som den analyserede `boot.dol`s version |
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
e25c4e5  6ee655361ed0632682df72a2cfb3eaf4e2d92f9c30155be62373d9fb599f5134  source/StartUpProcess.cpp
e25c4e5  fd1de08f09ed257cc698bcae5b0571e8043e2814c1292063c60cb46c1b161490  source/StartUpProcess.h
e25c4e5  2d3fbcd0295f7ed052882ba230567fe8310388ba89affc6dcacb84e170ad171a  source/main.cpp
e25c4e5  771c7ed94ea6d61158e9c2f94ab345e62eeeede8ff5c83a5e7737ce24847e4c1  source/menu.cpp
e25c4e5  f29314aebbdd472f3ef164008c9e434ad53b04afbcbbc8cc255e923d94465406  source/system/IosLoader.cpp
e25c4e5  f4fb59d330ed1eccbf4165fd754fe237cd72582b563306edde12d8d0988dac3f  source/settings/CSettings.cpp
e25c4e5  d28d71e62cacea7f622eb1f808684b86b1bb63d8d46556c09e5734c36ce3daf6  source/settings/SettingsEnums.h
e25c4e5  4a8526be8ba4628c379b2c5036ad2980430f8b4102da030f8b7b81c95134576c  source/usbloader/MountGamePartition.cpp
e25c4e5  1196caeff3bd3f153a8ab82ab6c17fd9a5022f6055a3929a0ddb9cbf93171c89  source/usbloader/GameList.cpp
e25c4e5  d9573678cc356270a58d80991abdb94d0daf76f230c498fa30b1ba4498336742  source/usbloader/GameList.h
e25c4e5  396103d93e80e6d2bba33b49e1eef7517e8e7cb1e69abcb66849fcea5eb7b691  source/menu/GameBrowseMenu.cpp
e25c4e5  66c4bcddaec4f28fac9664ff3826d8302feec9c554b7db6de52e92045a0c46fa  source/sys.cpp
e25c4e5  60998768f760cd80720738f7ed2409d694488878611912ce7586e21f587bc4ea  source/settings/menus/GlobalSettings.cpp
e25c4e5  76c9d8126e8cb851b5a4cad65ca550c0c8ddd66ab3ba9228f1d41f5d031f5142  source/settings/menus/HardDriveSM.cpp
e25c4e5  19494bdf678ae8c3fbe933452503d8308d7a6bd5c336ba3e5200d59ad39d05d2  source/Controls/PartitionHandle.cpp
e25c4e5  d51bd9efbf8e3a677774f369294d8fab6e6d0378d93980a9f4f669bd07749af7  source/GUI/GuiBannerGrid.cpp
e25c4e5  987cdcc83ba459f17d3c5749f120fdab089056153320f91dbc7047dd737b122b  source/SystemMenu/SystemMenuResources.cpp
e25c4e5  f8cb9e96ee1a25a810c6053654890db7536c87e9334719fa29581a313cd5bee4  svnrev.sh
e25c4e5  dee6eafb1ba63eed53251acdf10426fe85c005bbf0c14338beb6c94ddbb77871  gitver.sh
e25c4e5  c676b6e9a4ca6b5ac36368e46b51915a0fcf7371a90c9155ddfa82195555496a  version.txt
e25c4e5  0161aa76bee24573be18a2e3e5d4684ed2349f7ae8c68aa69517904f39b29336  Makefile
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
update_path = usb1:/apps/usbloader_gx/
partition = 0
returnTo = 554e454f
HomeMenu = 1
MultiplePartitions = 1
USBPort = 0
USBAutoMount = 1
BlockIOSReload = 2
```

Dette er fundne filer, ikke et bevis for den aktive startkæde. Den efterfølgende skrivebeskyttede aflæsning viste `update_path = usb1:/apps/usbloader_gx/`. Den nonstokastiske instans har efterfølgende oplyst, at `/run/media/cric/disk` er SD-kortet i Wii’ens front, mens `WII`, `WII1` og `CHRISTIAN` er USB-lagerpinde i port 0. Hvis netop SD-konfigurationen læses af referenceforwarderen, bliver den første afledte sti derfor `usb1:/apps/usbloader_gx/boot.dol`. Hvis den sti fejler, viser modellen, at `sd:/apps/usbloader_gx/boot.dol` kan åbnes gennem app-fallback. Det gør SD-filen til en relevant fallback-kandidat under disse forudsætninger, men beviser stadig ikke den fysiske startgren eller at port 0 entydigt svarer til forwarderens `usb1`. Loaderens senere `USBPort = 0` er et separat felt. `meta.xml` alene identificerer ikke DOL’ens kildeversion. De to leverede binærfiler er derimod kontrolleret direkte fra bevisgrenens commit:

```text
9aca87d2d15c4364f7acafb42fc2d7a37d9423004ace40c1381d64188411c783  boot.dol
570de1423c659a77dec3843325df39f2bfa6ab30ae6947bf6a250d85b24b873e  boot_non480pfix.dol

4887840 byte  boot.dol
4667936 byte  boot_non480pfix.dol
```

Begge DOL-headere og samtlige sektionsgrænser er valideret. Begge har indgangspunkt `0x80b00000`. Den præcise `r1272`-kilde har ældre versions- og fejlstrenge end `boot.dol`; `r1280`-sporet må heller ikke bruges som erstatning for den identificerede kilde.

### `boot.dol`: indlejret bygningsidentitet og maskinkodebevis

`boot.dol` indeholder blandt andet disse strenge og tilhørende virtuelle adresser:

```text
Filoffset  Virtuel adresse  Indhold
0x2c12e4   0x80dc11c4       v3.0 Rev. %s (%s)
0x2c12f8   0x80dc11d8       v3.0 Rev. %s mod (%s)
0x2d40ac   0x80dd3f8c       1272
0x2d40b4   0x80dd3f94       e25c4e5
```

Det afgørende bevis er ikke blot strengernes tilstedeværelse. PowerPC-disassembleringen viser, at funktionen ved `0x80c7eaf0` returnerer `0x80dd3f8c`, altså revisionstrengen `1272`, og at funktionen ved `0x80c7eba8` returnerer `0x80dd3f94`, altså commit-ID-strengen `e25c4e5`:

```text
80c7eaf0: lis r3,-32547
80c7eaf4: addi r3,r3,16268
80c7eaf8: blr

80c7eba8: lis r3,-32547
80c7ebac: addi r3,r3,16276
80c7ebb0: blr
```

Versionskonstruktøren kalder begge funktioner ved `0x80b9a1c0` og `0x80b9a1c8` og bruger returværdierne til formatstrengen ved `0x80dc11c4`. Kald ved `0x80b9a1f8` og `0x80b9a200` bruger dem tilsvarende til `mod`-formatstrengen ved `0x80dc11d8`. De indlejrede værdier er dermed dokumenteret som de værdier, som bygningsmetadatafunktionerne `GetRev()` og `commitID()` faktisk returnerer.

Det tilhørende fulde kildecommit er:

```text
e25c4e5b4aecaedafb9597b74f86f3ef1a06b8fb
Dato: 2021-02-04T16:56:34Z
Emne: Don't use game header caching for categories
```

Ved dette commit indeholder `version.txt` netop `1272`. `gitver.sh` danner `commitID()` fra `git rev-parse HEAD` med syv tegn, og `Makefile` fastlægger `.init=0x80B00000`. `source/StartUpProcess.cpp` indeholder begge de disassemblerede versionsformater og den registrerede `Failed to load an IOS...`-tekst. Dette identificerer den analyserede fils indlejrede bygningsidentitet og dens kildereference.

Begrænsningen er stadig væsentlig: Der er ikke foretaget en fuld byte-for-byte-genbygning, og filens placering på `/run/media/cric/disk` beviser ikke, at netop denne DOL kørte under den fysiske fejl. Identifikationen må derfor ikke omskrives til et bevis for den aktive startkæde eller for en bestemt lokal `mod`-ændring.

### `boot_non480pfix.dol`: ældre `r1272`-familie med uafklaret commit

Den alternative fil er ikke blot en anden 480p-variant af den identificerede `boot.dol`. Den er 219.904 byte mindre og har blandt andet disse afvigende strenge:

```text
0x404a78  Failed loading any cIOS. Trying with IOS58 + AHB access...
0x404cbc  Failed loading IOS 58. USB Loader GX requires a cIOS or IOS 58 with AHB access. Exiting...
0x404e24  v3.0  Rev. %s
0x417b08  1272
```

Den indeholder ikke `e25c4e5`, `v3.0 Rev. %s (%s)` eller `v3.0 Rev. %s mod (%s)`. Dens versionsfunktion ved `0x80c45e34` returnerer direkte adressen `0x80f179e8` på strengen `1272`. Konstruktørens kald ved `0x80b64f34` bruger denne ene returværdi til formatstrengen `v3.0  Rev. %s` ved `0x80f04d04`; det inspicerede blok kalder ikke en separat commit-ID-funktion.

Filen klassificeres derfor som en ældre `r1272`-familiebygning med en anden kodeopbygning og dataopbygning end `boot.dol`. Det præcise kildecommit og byggeflag er ikke fastlagt. Filen må ikke omdøbes, installeres eller bruges som bevis for den identificerede `boot.dol`s opstartsvej.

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

I den identificerede `e25c4e5b4…`-kilde betyder værdierne:

| Felt | Kildens betydning |
| --- | --- |
| `gameDisplay = 3` | `BANNERGRID_MODE`; `GameBrowseMenu::ReloadBrowser()` opretter `GuiBannerGrid` |
| `LoaderMode = 2` | `MODE_NANDCHANNELS`; `GameList::LoadUnfiltered()` medtager NAND-kanaler, men ikke Wii- eller GC-spil |
| `titlesOverride = 0` | `MountGamePartition()` kalder `gameList.LoadUnfiltered()` |

Standardværdien i `CSettings::SetDefault()` er derimod `LoaderMode = MODE_WIIGAMES | MODE_GCGAMES`, altså `0x09`. Den uploadede værdi `2` er derfor en ændret og gemt tilstand, ikke standardværdien.

**Hvis netop denne konfigurationsfil er aktiv, når `MainMenu()` opbygger browseren**, er NAND-kanaler i `BANNERGRID_MODE` en direkte kildeforklaring på GX-menu1. Det spor kræver ikke i sig selv en forudgående WBFS-fejl. Det er stadig en betinget konklusion: Filens nuværende indhold beviser ikke, at den var aktiv på det oprindelige fejltidspunkt, og det er ikke bevist, at den analyserede `boot.dol` var den kørende binærfil.

Der er også en vigtig modforklaring på en for hurtig årsagskonklusion. `MountGamePartition()` kalder `WBFS_Init()` **før** testen på `MODE_WIIGAMES` og kalder derefter `Disc_Init()` uafhængigt af loaderens tilstand. Selv med `LoaderMode = 2` må WBFS- og DIP-aktivitet derfor ikke beskrives som sprunget over.

Endelig kan filen være blevet ændret efter fejlen. Ved en WBFS-initialiseringsfejl med Wii-spil aktiv fjerner kilden `MODE_WIIGAMES` og sætter `MODE_NANDCHANNELS`. `ExitApp()` kalder `AppCleanUp()`, som kalder `Settings.Save()` ved sin første oprydning; også `GlobalSettings`-destruktøren gemmer indstillingerne. Den uploadede `LoaderMode = 2` kan derfor være et senere gemt resultat af et reserveforløb eller en menuafslutning, ikke nødvendigvis den tilstand, der startede fejlen. `FindConfig()` søger desuden enhederne fra SD mod `MAXDEVICES` og prøver `apps/usbloader_gx/` før `config/` på hver enhed. `CheckFile()` er et `stat()`-tjek, ikke en læse- eller gyldighedskontrol. Hvis ingen sti findes, kan en anden løkke åbne `GXGlobal.cfg` med `"wb"` og kalde `CreateSubfolder()` for `config/`; den præcise rækkefølge og testmodellen står i [FORWARDER.md](FORWARDER.md). Den fundne sti på USB beviser ikke, at netop denne kopi vandt søgningen. Det første USB-forsøg ligger før `Settings.Load()`.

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

En efterfølgende kontrol af byggescriptet ved det nu binært identificerede commit gav et yderligere, uafhængigt kontrolspor: Uploadens indhold kan reproduceres fra netop denne kildes `svnrev.sh`. Metadataet beviser stadig ikke den fysiske `mod`-bygning eller den aktive startkæde.

### Reproducerbart bygningsmetadata ved det identificerede commit

Ved commit `e25c4e5b4aecaedafb9597b74f86f3ef1a06b8fb` indeholder `version.txt` netop `1272`. `svnrev.sh` genererer både `source/svnrev.c` og `HBC/meta.xml`; `Makefile` kalder scriptet under bygningen og bruger `--section-start,.init=0x80B00000`, som matcher den analyserede DOL’s indgangspunkt. `gitver.sh` genererer `commitID()` fra `git rev-parse HEAD` med syv tegn og fallback `0000001`. Den faktiske værdi `e25c4e5` og dens anvendelse i DOL-koden er dokumenteret ovenfor.

I en entydig midlertidig mappe blev `svnrev.sh` fra det identificerede commit kørt med:

- `version.txt` med indholdet `1272`.
- Styrede erstatninger for `svnversion` og `SubWCRev`, som ikke leverede SVN-metadata.
- En styret `date`-erstatning med værdien `20210207200058`.

Resultatet var:

```text
0d6820a8997bcb828b0d001e1c3cd67095279d00a57c03155c3e52d11421f528  HBC/meta.xml
573ac3bdfd72c1485daccaee170e25ebd43d8e88a212695c5a6b9f145502ea7e  source/svnrev.c
```

Den genererede `HBC/meta.xml` var **byteidentisk med den uploadede fil**, inklusive størrelsen på 1.778 byte. Den genererede `source/svnrev.c` indeholdt `#define SVN_REV "1272"`. Dette dokumenterer, at uploaden kan være et normalt resultat fra netop denne byggescriptskabelon og revisionsværdi. Det er en kontrolleret skabelonreproduktion, ikke en genskabt DOL eller en uafhængig måling af bygningstidspunktet. `release_date` dannes af scriptets `date -u` og kan ikke bruges som sikker bygningsdatering uden kendskab til byggemaskinens ur.

Metadatareproduktionen ville alene ikke være entydig for ét commit. Samme `svnrev.sh`-hash `f8cb9e96ee1a25a810c6053654890db7536c87e9334719fa29581a313cd5bee4` og samme `version.txt`-hash `c676b6e9a4ca6b5ac36368e46b51915a0fcf7371a90c9155ddfa82195555496a` findes blandt andet ved `5ee143c499d1ed5a80d036b5eb9fc683d9615f88`, `e25c4e4342d538745525cc046f5178968b0dc20b`, `e25c4e5b4aecaedafb9597b74f86f3ef1a06b8fb` og `c669033ef38441f215952eabdf59cd71bc41b299`. Den entydige kobling for `boot.dol` kommer derfor fra den indlejrede commit-ID og maskinkoden ovenfor, ikke fra `meta.xml` alene.

### Det identificerede commits opstartsvej

Den identificerede kilde ændrer den relevante opstartsmodel i forhold til `r1272`:

1. `StartUpProcess::Run()` kalder `ParseArguments()` før `Execute()`. Argumenterne `-ios=`, `-usbport=` og `-mountusb=` kan ændre henholdsvis `LoaderIOS`, `USBPort` og `USBAutoMount`; `-ios=` sætter også `UseArgumentIOS`.
2. I `Execute()` er det indledende IOS-kald betinget af:
   ```cpp
   Settings.UseArgumentIOS || !AHBPROT_DISABLED || IOS_GetVersion() != 58
   ```
   Hvis betingelsen er falsk, springes det indledende `LoadAppCios()` over. Hvis den er sand, kaldes `LoadAppCios(Settings.LoaderIOS)`; ved fejl vises den registrerede `Failed to load an IOS...`-tekst, og `Sys_BackToLoader()` kaldes.
3. `USBSpinUp()` og `MountAllUSB(false)` kaldes stadig før `Settings.Load()`. Returværdien fra `USBSpinUp()` ignoreres.
4. Efter `Settings.Load()` kan betingelsen `Settings.LoaderIOS != IOS_GetVersion() && !isWiiVC && !Settings.UseArgumentIOS` føre til, at enhederne nedlægges, `LoadAppCios(Settings.LoaderIOS)` kaldes, og SD/USB monteres igen. Også dette andet `USBSpinUp()`-resultat ignoreres.
5. `IosLoader::LoadAppCios()` returnerer straks `0`, hvis den aktive IOS allerede er den ønskede. Ellers afprøves prioritetslisten `{ ios, 249, 250, 222, 223, 245, 246, 247, 248 }`, og en vellykket genindlæsning opdaterer `Settings.LoaderIOS`. Funktionen tester **ikke USB-funktionen** efter genindlæsningen.

Det giver en konkret totrinsmodel: Hvis den indledende genindlæsning springes over, kan første USB-forsøg ske under entry-IOS, hvorefter konfigurationsfilens `LoaderIOS = 249` kan udløse en genindlæsning og et andet USB-forsøg. Den efterfølgende maskinkodeanalyse verificerer, at den leverede `boot.dol` faktisk indeholder begge grene. En fejl i det andet forsøg kan give den rapporterede 20-sekunders venten, uden at `LoadAppCios()` har opdaget den, fordi dens eget kald allerede returnerede succes. Den separate NANDkontrol målte IOS 58 under Homebrew Channel, ikke nødvendigvis loaderens IOS på fejltidspunktet. De faktiske startargumenter, AHB-tilstand, IOS-returværdier, USB-resultater og den fysisk udførte gren er derfor stadig ikke dokumenteret, og totrinsforløbet er ikke ophøjet til grundårsag.

Samme identificerede kilde bekræfter enumværdierne `MODE_NANDCHANNELS = 0x02` og `BANNERGRID_MODE = 3`, NAND-filtreringen, `GuiBannerGrid` og `Settings.Save()` ved oprydning. Der er dog en væsentlig forskel i `MountGamePartition()`: Efter succesfuld `WBFS_Init()` kaldes `WBFS_OpenAll()` ved `MultiplePartitions` uden en omsluttende `MODE_WIIGAMES`-test, mens partitionsøgningsgrenen stadig er betinget af Wii-spil. `Disc_Init()` kaldes fortsat uafhængigt. De gamle `r1272`-linjer må derfor ikke overføres uændret til dette kildespor. Tre kontrollerede filer adskiller sig fra det tidligere strengmatch `9cabf089…`: `CSettings.cpp`, `GameList.cpp` og `GameBrowseMenu.cpp`. Forskellene vedrører standardværdi for spilinformation, kategorifiltrering af headercache og en opdateringskontrol; de ændrer ikke de her dokumenterede menu- og USB-grene. Tabellen ovenfor bruger de verificerede hashværdier fra `e25c4e5b4…`.

### Maskinkodeverificeret kontrolflow i `boot.dol`

Den leverede `boot.dol` med SHA256 `9aca87d2d15c4364f7acafb42fc2d7a37d9423004ace40c1381d64188411c783` er disassembleret som PowerPC-kode med `powerpc-eabi-objdump` 2.45.1. Strenge er omregnet fra DOL-sektioner til virtuelle adresser, og alle nedenstående instruktioner og kaldmål er kontrolleret maskinelt mod disassembleringen. Dette er **binærfakta om den analyserede fil**, ikke observationer fra den fysiske Wii.

| Funktion | Startadresse | Identifikation |
| --- | ---: | --- |
| `StartUpProcess::Run()` | `0x80b9a36c` | Kald fra `main` ved `0x80b98c28`; kalder `ParseArguments()` og `Execute()` |
| `StartUpProcess::Execute()` | `0x80b994d8` | Kald fra `Run()` ved `0x80b9a39c`; indeholder opstartsstrenge og IOS-/USB-grene |
| `StartUpProcess::USBSpinUp()` | `0x80b99064` | Indeholder `Waiting for HDD`, 20-sekundersløkken og B-håndteringen |
| `IosLoader::LoadAppCios()` | `0x80bc8d18` | Samme IOS-sammenligning, prioritetsliste og `ReloadIosSafe()`-forløb som kilden |
| `MainMenu()` | `0x80b98794` | Kald fra `main` ved `0x80b98c38`; kalder `MountGamePartition(true)` |
| `MountGamePartition()` | `0x80bd0280` | Indeholder WBFS- og DIP-strenge samt de tilsvarende fejlgrene |

#### Indledende IOS og første USB-forsøg

Den indledende IOS-blok har kald til `LoadAppCios()` ved `0x80b99580` og `0x80b999d0`. Når `UseArgumentIOS == 0`, AHB-ordet ved `0xcd800064` er `-1` (binærkodens `yes`-gren), og `IOS_GetVersion() == 58`, grener instruktionen ved `0x80b99e48` til `SetupPads()` ved `0x80b995ac` og springer den indledende genindlæsning over. Det svarer til kildens betingelse `UseArgumentIOS || !AHBPROT_DISABLED || IOS_GetVersion() != 58`.

Første USB-forsøg er betinget af `USBAutoMount == 1` og `!isWiiVC` ved `0x80b995fc`–`0x80b99604` og `0x80b99bb4`–`0x80b99bc0`. Den efterfølgende kaldsekvens er:

```text
0x80b99bdc  bl  0x80b99064  USBSpinUp()
0x80b99be0  bl  0x80bc515c  DeviceHandler::Instance()
0x80b99be4  li  r4,0
0x80b99be8  bl  0x80bc57c0  MountAllUSB(false)
0x80b99620  bl  0x80beef0c  Settings.Load()
```

Der er ingen betinget gren mellem `USBSpinUp()` og `MountAllUSB(false)`. Returværdien ignoreres derfor, og monteringsforsøget ligger før `Settings.Load()`.

#### Betinget andet USB-forsøg

Efter konfigurationsindlæsningen sammenlignes `LoaderIOS` med `IOS_GetVersion()` ved `0x80b99778`–`0x80b99788`. Grenen kontrollerer derefter `isWiiVC` og `UseArgumentIOS` ved `0x80b9978c`–`0x80b997a0`. Kun når IOS er forskellig, `isWiiVC == 0` og `UseArgumentIOS == 0`, grener `0x80b997a0` til blokken ved `0x80b99d94`:

```text
0x80b99d94  bl  0x80bc5364  DeviceHandler::DestroyInstance()
0x80b99da4  bl  0x80c7eafc  Wpad_Disconnect()
0x80b99dac  bl  0x80bc8d18  IosLoader::LoadAppCios(Settings.LoaderIOS)
0x80b99e28  bl  0x80bc54bc  DeviceHandler::Instance()->MountSD()
0x80b99e60  bl  0x80b99064  USBSpinUp()
0x80b99e64  bl  0x80bc515c  DeviceHandler::Instance()
0x80b99e68  li  r4,0
0x80b99e6c  bl  0x80bc57c0  MountAllUSB(false)
0x80b99e70  bl  0x80b91c50  SetupPads()
```

Ved `USBAutoMount == 1` kaldes desuden `USBStorage2_Deinit()` gennem grenen ved `0x80b99d98`–`0x80b99da0` og kaldstedet `0x80b99e84`. Også det andet `USBSpinUp()`-resultat ignoreres før `MountAllUSB(false)`.

Hele den disassemblerede `.text`-sektion indeholder præcis to kald til `USBSpinUp()`, nemlig `0x80b99bdc` og `0x80b99e60`. Totrinsforløbet er dermed verificeret som en **mulig kontrolvej i den analyserede binærfil**, ikke længere kun som en kildeforenelig model.

#### Hvad `LoadAppCios()` og `USBSpinUp()` beviser

`LoadAppCios()` kalder `IOS_GetVersion()` ved `0x80bc8d2c` og returnerer `0` gennem grenen ved `0x80bc8d34`, når den ønskede IOS allerede er aktiv. Dens indlejrede byteværdier dekodes til `249, 250, 222, 223, 245, 246, 247, 248`, og `ReloadIosSafe()` kaldes ved `0x80bc8d7c`. Funktionskroppen frem til `0x80bc8dfc` indeholder ingen USB-kald. En succes betyder derfor kun, at IOS-genindlæsningen returnerede succes.

`USBSpinUp()` bruger floatværdien `20,0` ved `0x80dc1208` og løkker gennem `0x80b99230`. Den kalder søvnfunktionen med `50000` mikrosekunder ved `0x80b99210`. B-tilstanden grener ved `0x80b991b4` til returforløbet ved `0x80b99234`. Funktionen indeholder ingen kald til `Sys_LoadMenu()` ved `0x80b91418` eller `Sys_BackToLoader()` ved `0x80b914d8`. Timeout eller B returnerer derfor kun til `Execute()`, som fortsætter til `MountAllUSB(false)`.

#### Menu, WBFS og DIP efter opstarten

`main` kalder `MainMenu()` ved `0x80b98c38`, når `Run()` returnerer ikke-negativt. `MainMenu()` sætter `r3 = 1` ved `0x80b98a58` og kalder `MountGamePartition(true)` ved `0x80b98a5c`. Den separate hurtigstart kalder samme funktion med `r3 = 0` ved `0x80b99edc` og `0x80b99eec`.

I `MountGamePartition()` er `WBFS_Init()` kaldet ved `0x80bd02b8`. Ved `MultiplePartitions` kaldes `WBFS_OpenAll()` ved `0x80bd04c8`, og `LoaderMode` læses først derefter ved `0x80bd04cc`. Det bekræfter i maskinkoden, at `WBFS_OpenAll()` ikke er omsluttet af en forudgående `MODE_WIIGAMES`-test. `Disc_Init()` kaldes gennem `0x80c8cab0` fra både `0x80bd03f4` og `0x80bd04ac`. Efter en DIP-fejl kaldes `Sys_LoadMenu()` gennem `0x80b91418` fra `0x80bd04c0` eller `0x80bd0538`, afhængigt af GUI-forløbet.

#### Afgrænsning efter kontrolflowanalysen

Den analyserede fil kan altså udføre første USB-forsøg under entry-IOS og derefter et andet forsøg efter genindlæsning til konfigurationsfilens IOS. Det er stadig ikke dokumenteret, at den fysiske fejl brugte netop denne fil eller denne gren. Statisk analyse kan ikke afgøre, om der blev udført ét eller to USB-forsøg, hvilken IOS der var aktiv ved hvert forsøg, eller om den rapporterede ventetid opstod i det første eller det andet `USBSpinUp()`.

Timeout eller B forklarer stadig ikke i sig selv returen til GX-menu1. Hvis den analyserede fil og dens normale hovedforløb blev brugt, skal en senere hændelse forklare returen; WBFS- og DIP-grenene er mulige, men ikke beviste. En senere fysisk skelnen kan nu målrettes spørgsmålet om, hvorvidt kaldstedet `0x80b99e60` nås, og hvilke returværdier de omgivende kald giver. **Ingen sådan fysisk handling bestilles i dette checkpoint.**

## Referencefund i den præcise r1272-kilde

Dette afsnit bevarer **referenceanalysen af `r1272`**, ikke nye fysiske målinger. Det identificerede `e25c4e5b4…`-spor ovenfor har en anden indledende IOS-betingelse og en anden WBFS-gren; brug det afsnit for vurderingen af `boot.dol`. Overførslen af et hvilken som helst kildefund til Wii’en kræver stadig, at den aktive binærfil svarer til kilden, hvilket ikke er bevist.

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
| Kildekoblingen mellem de nu bekræftede menuidentiteter og `BANNERGRID_MODE`/`MODE_NANDCHANNELS` | Den nonstokastiske instans har direkte identificeret GX-menu1 som bannergrid med NAND-kanaler og GX-menu2 som spillisten; kilden og uploadet `gameDisplay = 3` samt `LoaderMode = 2` passer til denne identitet | Aktiv binærfil og om netop denne konfiguration var aktiv på observationstidspunktet |
| En HDD-timeout efterfølges af `WBFS_Init()`-fejl og intern overgang til GX-menu1 | Både `r1272` og det identificerede `e25c4e5b4…`-spor fortsætter efter timeout og kan derefter skifte til `MODE_NANDCHANNELS` uden ekstern System Menu-retur | Faktisk partitionsantal, `WBFS_Init()`-resultat og observation af fejlmeddelelsen |
| Den uploadede NAND-tilstand er gemt efter et tidligere reserveforløb | WBFS-fejl kan sætte `MODE_NANDCHANNELS`, og `ExitApp()` gemmer derefter indstillingerne gennem `AppCleanUp()` | En tidligere konfigurationsversion eller et tidsstemplet hændelsesforløb, som adskiller årsag fra senere gemning |
| Første USB-forsøg sker under entry-IOS, og et andet forsøg følger efter genindlæsning til IOS 249 | Den analyserede `boot.dol` har maskinkodeverificerede kald ved `0x80b99bdc` og `0x80b99e60` med `Settings.Load()` og betinget IOS-genindlæsning mellem dem; `LoadAppCios()` tester ikke USB | At den fysiske kørsel brugte denne fil og gren samt faktiske argumenter, AHB-tilstand, entry-IOS, begge `USBSpinUp()`-resultater og IOS-returværdier |
| En FAT-/WBFS-fejl giver tom spilliste uden at alle tidligere kald fejler | `opendir()` på `/wbfs` kan efterlade nul spil, mens `GetCount()` returnerer `0` | Faktisk monteringsnavn, `/wbfs`-læsning og spillestælling på destinationsmaskinellen |
| En DIP-fejl giver ekstern retur | `Disc_Init()`-fejl kalder `Sys_LoadMenu()` | DIP-resultat og en menuobservation, som passer til den rapporterede retur til GX-menu1 |
| Den analyserede `boot.dol` er den samme binærfil, som kørte under den fysiske fejl | Filens indlejrede revision og commit-ID er verificeret, og dens kildeopførsel passer på de registrerede strenge | Et uafhængigt identitetsbevis for den aktive startkæde; filplaceringen alene er ikke tilstrækkeligt |

Ingen af hypoteserne er ophøjet til grundårsag. Især må den interne kanallisteovergang og den eksterne System Menu-retur ikke beskrives som samme hændelse.

## Uafklarede spørgsmål

1. Er den analyserede `boot.dol` med indlejret commit-ID `e25c4e5` den binærfil, som kørte fysisk under den observerede fejl?
2. Hvilke startargumenter og hvilken konfigurationsfil brugtes på det mislykkede observationstidspunkt?
3. Hvad returnerede `USBSpinUp()`, `MountAllUSB()` og den faktiske filsystemsmontering?
4. Var partitionsantallet nul, og fejlede `WBFS_Init()` dermed?
5. Kunne `/wbfs` åbnes, og hvor mange spil blev faktisk talt?
6. Lykkedes `WBFS_OpenAll()`/`WBFS_OpenPart()` og `Disc_Init()`?
7. Blev fejlmeddelelsen `USB Device not initialized.` eller `Could not initialize DIP module!` vist?
8. Var overgangen til GX-menu1 en intern loaderreserveforløb eller en ekstern retur?
9. Hvor placerer Priiloader og UNEO-forwarderen sig i den faktiske startkæde?
10. Har den fysisk kørende binærfil samme fejlhåndtering som den analyserede `boot.dol`?
11. Var `LoaderMode = 2` allerede aktiv før den første fejl, eller blev den gemt ved en senere `ExitApp()`?
12. Hvilken af de mulige `GXGlobal.cfg`-kopier valgte `FindConfig()` på det relevante observationstidspunkt?
13. Blev der udført ét eller to USB-forsøg, og hvilken IOS var aktiv ved hvert forsøg?

## Resultat og næste afgrænsning

Den offline statiske analyse er udvidet med begge de leverede DOL-filer. For `boot.dol` er bygningsidentiteten nu verificeret som revision `1272` med commit-ID `e25c4e5`, svarende til kildecommit `e25c4e5b4aecaedafb9597b74f86f3ef1a06b8fb`. Beviset består af DOL-data, disassemblerede returfunktioner, versionskonstruktørens kald og den fastlåste kilde. Den uploadede `meta.xml` kan desuden genskabes byteidentisk fra dette commits byggescript. `boot_non480pfix.dol` er registreret separat som en ældre `r1272`-familiebygning med uafklaret præcist commit.

Hard Drive Settings beviser fortsat ikke montering, og `r1283` er ikke præcist bevis for den viste `r1272 mod`. Menuidentiteterne er nu direkte bekræftet af den nonstokastiske instans, men koblingen til den analyserede binærfil og den aktive konfiguration er stadig betinget. `ExitApp()` kan have gemt NAND-tilstanden efter en tidligere fejl. Maskinkodeanalysen verificerer, at den analyserede `boot.dol` har to mulige USB-forsøg med `Settings.Load()` og betinget IOS-genindlæsning mellem dem. Det er stadig ikke dokumenteret, om den fysiske kørsel brugte filen eller grenen. Hverken den aktive startkæde, den oprindelige starttilstand eller de faktiske IOS-/USB-returværdier er dokumenteret, og ingen hypotese er ophøjet til grundårsag.

Der bestilles derfor **ingen fysisk handling** i dette checkpoint: ingen portskift, B-forsøg, indstillingsændringer, IOS-genindlæsning, formatering, systemopdatering, cIOS-opgradering, ny diagnostik, yderligere DOL-upload, `arguments.txt` eller fysisk kørsel af IOS249Kontrol. En senere fysisk skelnen kræver et separat udtrykkeligt valg og bør målrettes ét af de uafklarede trin ad gangen. Dette checkpoint er offline statisk identifikation og kontrolflowanalyse, ikke en fysisk USB-rettelse eller en ny Wii-validering.

## Forberedt observation af det andet USB-kaldsted

[LOADEROBSERVATION.md](LOADEROBSERVATION.md) er det nyere, gældende checkpoint for et minimalt observationspatch. Det afløser ikke de historiske råobservationer, men præciserer den mulige næste fysiske skelnen. Den diagnostiske DOL har SHA256 `763c5d9dc7dd26f93eb4a8ef2c147144c54be83337bc6aca317aa070b065478e` og artefaktcommit `5179fb0661f111dd8f1906a49779fad2cfd5222c`.

Det forbedrede patch viser `DIAG1` eller `DIAG2` med aktiv IOS og revision. `DIAG2` betyder udelukkende, at kaldstedet `0x80b99e60` blev nået; det andet `USBSpinUp()` udføres ikke, og hverken IOS-genindlæsning eller USB-montering er dermed bevist som vellykket. `DIAG1` betyder, at samlingen `0x80b997a4` blev nået uden forudgående `DIAG2`. Begge markører venter 60 sekunder og bruger derefter normal loaderretur. Tre identificerede skrivekald for indstillinger, titelcache og playlog er blokeret statisk på returvejen.

Generatoren og destinationen er reproducerbart kontrolleret med 18 portable tilfælde og uafhængig devkitPPC-disassemblering. Backup og gendannelse er automatiseret for almindelige filer øverst i loadermappen. Filskrivebeskyttelse, normal fysisk retur og kandidatens tilhør til den aktive startkæde er stadig ikke bevist. Upstreams samlede licens og ret til videredistribution af den afledte DOL er uafklaret, så artefakten hører kun hjemme i et udkast til pull request og ikke i `main` eller en frigivelse.

Den præcise fysiske procedure står i [LOADEROBSERVATION.md](LOADEROBSERVATION.md) og er **ikke godkendt**. Der er ikke installeret noget, og der er ikke udført portskift, B-forsøg, indstillingsændringer, IOS-opgraderinger eller fysisk diagnostikkørsel i dette checkpoint.

## Forwarderens verificerede stivalg

[FORWARDER.md](FORWARDER.md) registrerer den efterfølgende offlineanalyse af den fastlåste UNEO-referenceforwarder. Den retter den tidligere hypotese om en selvstændig funktion ved `0x8000da00`: adressen ligger inde i app-åbningsfunktionen `0x8000d9f0`. Forwarderen læser `update_path` fra den første læsbare `GXGlobal.cfg` på hver logisk enhed, tilføjer `boot.dol` direkte til værdien og har derefter app-mappefallback. Hovedforløbet begynder på `sd` og fortsætter ved behov gennem `usb1`, `usb2`, `usb3` og `usb4`.

Den nye reproducerbare model og dens ni tests findes i `scripts/forwarder_start_model.py`, `scripts/test_forwarder_start.py` og `tests/test_forwarder_start_model.py`. Det eksisterende aflæsningsscript viser nu også `update_path`. Resultaterne er statiske modelresultater, ikke bevis for den installerede kanals fulde identitet, den aktive fysiske startkæde eller en USB-grundårsag. Den fysiske observationsprocedure er fortsat ikke godkendt.
