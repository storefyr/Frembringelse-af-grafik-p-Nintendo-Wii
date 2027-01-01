# NANDkontrol

## Formål og aktuelt grundlag

NANDkontrol er en separat, skrivebeskyttet diagnose til Homebrew Channel. Den skal aflæse den installerede `UNEO`-kanal og udvalgte IOS-title_metadata uden at genindlæse IOS, ændre NAND-rettigheder eller skrive til NAND. Formålet er at afklare loaderens opstartssti, før nogen IOS-indstilling ændres.

Den sjette medieaflæsning fandt den fulde loader på `/run/media/cric/disk`:

```text
Sti: apps/usbloader_gx/boot.dol
Størrelse: 4.887.840 byte
SHA256: 9aca87d2d15c4364f7acafb42fc2d7a37d9423004ace40c1381d64188411c783
Indgangspunkt: 0x80b00000
meta.xml-version: 3.0 r1272
meta.xml-SHA256: 0d6820a8997bcb828b0d001e1c3cd67095279d00a57c03155c3e52d11421f528
```

Samme mappe indeholder `boot_non480pfix.dol`, `480p fix info.txt` og `GXGlobal.cfg`. Alternativet skal ikke omdøbes eller tages i brug uden separat vurdering. Konfigurationsfilen fylder 3.869 byte og har SHA256 `daf7a1d8ed25b5f1aaaa750ef8f3369478a54728914e7094ff7ab5ff09a3c639`. De relevante værdier er:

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

`returnTo = 554e454f` svarer til `UNEO`. Fundet matcher de tidligere viste IOS- og USB-indstillinger, men beviser ikke, at netop denne kopi er den aktuelt anvendte, eller at IOS 249 er defekt. En WAD-kandidat i `.Trash-1000` skal ikke installeres.

## Fysisk aflæsning med version 1.0

Version 1.0 blev installeret som `apps/nandkontrol` på `disk` efter et udtrykkeligt valg om ny installation. Artefaktcommit var `c9f62bbb9f99e951e1deffb17626d83481104932`:

```text
5a9c47345932f3cff814fd138ef49731240f5bfe4051f113dd1d57b114de0732  nandkontrol.dol
c424cd7964c184a1950c234e3627fe742fe37e1b7b0e14f901608b7efcff4235  meta.xml
```

Den fysiske aflæsning bestod af fire billeder:

| Billede | SHA256 | Side og råt resultat |
|---|---|---|
| `_DSF7434.JPG` | `e83d4a822483c116ca38a546dc2b6786771566032fe6505f6c26be133ebdbdb0` | Side 1/4, `UNEO`: `KAN IKKE LAESES: -102` |
| `_DSF7435.JPG` | `8afc8cf76d59c0914eaad3978bc694281a2d8ce8cadb9853e6de9976e75898cf` | Side 2/4, IOS-oversigt som nedenfor |
| `_DSF7436.JPG` | `4476aa50eaf2e3e9b4a16d68aa7187d0216163de879bdad5cf12d126abc2563c` | Side 3/4, IOS 249: `KAN IKKE LAESES: -102` |
| `_DSF7437.JPG` | `e4434c182e7f5dff3154f2f5507ec15db806df9222bd7ae680f308bf564f2ae5` | Side 4/4, IOS 58: `KAN IKKE LAESES: -102` |

```text
IOS 58  FEJL -102    IOS 245 FEJL -106
IOS 222 FEJL -102    IOS 246 FEJL -106
IOS 223 FEJL -102    IOS 247 FEJL -106
IOS 224 FEJL -106    IOS 248 FEJL -106
IOS 249 FEJL -102    IOS 250 FEJL -102
IOS 258 FEJL -106
```

Den anvendte ISFS-fejlkonvention skelner normalt mellem `-102` som rettighedsafvisning og `-106` som manglende sti. Da version 1.0 ikke aflæste den aktive IOS, og rettighedsfejl også kan afhænge af overmapper, beviser mønstret ikke endeligt, hvilke titler der er installerede, eller deres versioner. Det er foreneligt med, at `UNEO`, IOS 58, 222, 223, 249 og 250 findes, men ikke kan læses direkte med den daværende IOS. De seks `-106`-resultater må ikke omskrives til et endeligt bevis for fravær på tværs af alle IOS.

Version 1.0 brugte `ISFS_Open` direkte på `title.tmd`. Den fastlåste libogc-kilde ved commit `20d90e944b83c8991538e88b00b1e5f309428e85` viser, at denne funktion returnerer det rå resultat fra `IOS_Open`. Den fysiske aflæsning dokumenterer derfor en afvisning i den direkte læsevej, ikke en defekt IOS 249 og ikke loaderfejlens endelige årsag.

## Skærmsider og ES-læsevej i version 1.1

Programmet har stadig fire sider:

1. `UNEO`-kanalens title-ID, version, bootindex og indholdsposter.
2. Oversigt over IOS 58, 222, 223, 224, 245, 246, 247, 248, 249, 250 og 258.
3. Detaljer for IOS 249.
4. Detaljer for IOS 58.

**A** skifter side, og **HOME** afslutter. Nederst viser hver side den aktive title-ID fra `ES_GetTitleID`, så den IOS, som Homebrew Channel faktisk gav programmet, kan skelnes fra de undersøgte title-ID'er.

Version 1.1 bruger `__ES_Init`, `ES_GetStoredTMDSize`, `ES_GetStoredTMD` og `__ES_Close` i stedet for direkte ISFS-filåbning. Det giver samme fulde signed TMD til den eksisterende parser uden at omgå NAND-rettigheder med `ES_Identify` eller `ES_SetUID`. Fejl vises råt med trinnet:

- `SIZE`: `ES_GetStoredTMDSize` eller en ugyldig størrelse.
- `LAES`: `ES_GetStoredTMD`.
- `PARSE`: den efterfølgende TMD-parser.

Kildekontrollen forbyder alle ISFS-kald, `ES_Identify`, `ES_SetUID`, titelskrivning, ticketændring, titelaffyring og IOS-genindlæsning. Den fastlåste libogc kan stadig indeholde ubrugte symboler i den færdige ELF, fordi biblioteket er linket som samlede tekstsektioner. Dokumentationen skelner derfor mellem fravær af kald i NANDkontrols kilde og blott symbolforekomst i ELF-filen.

Aflæsningen kan dokumentere aktiv title-ID, title-versioner og indholdsstørrelser, når ES-læsevejen tillader det. Den kan ikke alene fastslå cIOS-basversion, den fysiske USB-fejls årsag eller hvilken loaderkopi der er aktiv.

## Artefakt

Aktuelt artefaktcommit er `ec36dd7741847f05843608d0ea918ceb837a1848`:

```text
4e070ec83d004107fdd4b7a8c45aafed887c8406a2f46d95f266307cc62ae565  nandkontrol.dol
c4b27a8ed01a7eb2a7eed9a3ff9c2c43458c53f9678866027dad816645ee798e  meta.xml
```

DOL'en fylder 319.712 byte, har indgangspunkt `0x80003f00`, og metadata angiver version 1.1. To bygninger var byteidentiske for DOL, metadata og `SHA256SUMS`. Portable tests og sanitizere bestod. Versionen er endnu ikke installeret eller fysisk afprøvet. Standardartefakterne `GRFP03`, `GRFP04` og stopporten er uændrede.

## Destinationsforberedelse

`scripts/nandkontrol_destination.py` er et selvstændigt script uden import fra depotets øvrige destinationscripts. Det er fastlåst til artefaktcommit `ec36dd7741847f05843608d0ea918ceb837a1848` og begge aktuelle artefakthashes. Scriptets SHA256 er `4b4ca6c80e56d8298bd8c3c9aa8e8d5d6ecf0248d94eea14f057012073a8f8d8`. Det henter DOL og metadata gennem rawURL'er med fuldt commit-SHA og installerer dem som `apps/nandkontrol/boot.dol` og `apps/nandkontrol/meta.xml`.

```bash
python3 scripts/nandkontrol_destination.py forbered --sd-sti "/sti/til/SD"
```

Den fysiske version 1.0 har andre hashes og afvises derfor som standard. `--opdater` kræver et nyt udtrykkeligt valg og flytter hele den gamle `nandkontrol`-mappe til en unik `kontrol-backup-*`-mappe, før erstatningen udføres. Apps- og destinationssymlinks afvises. Scriptet starter ikke Wii og ændrer ingen andre filer.

Otte destinationstests dækker ny installation, gentagelse, afvisning, backup af hele mappen, forkerte DOL- og metadatahashes, manglende SD-sti, commit-pins og kørsel af én isoleret scriptfil uden depotets øvrige moduler.

## Bygning og verifikation

Bygningen bruger den eksisterende fastlåste værktøjskæde:

```bash
GRAFIK_PACKAGE_ARCHIVE=1 ./scripts/byg_grafik.sh
./scripts/byg_nandkontrol.sh
```

Portable tests og sanitizere køres med:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_nandkontrol.py
PYTHONDONTWRITEBYTECODE=1 CC='cc -fsanitize=address,undefined -fno-omit-frame-pointer' python3 scripts/test_nandkontrol.py
```

Syv værtstesttilfælde dækker RSA-2048, RSA-4096, ECDSA, ukendt signatur, kort header, for mange indholdsposter og trunkeret indhold. `scripts/valider_nandkontrol.py` kontrollerer ES-læsevejen, kildeafgrænsning, DOL-indgangspunkt og byteidentiske metadata. CI kører testene, bygger artefakten og sammenligner den med de versionsstyrede kontrolsummer. Kompilerings- og CI-succes er ikke fysisk validering.
