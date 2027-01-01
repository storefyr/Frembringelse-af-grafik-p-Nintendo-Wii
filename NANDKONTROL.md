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

## Fysisk samlet aflæsning med version 1.2

Version 1.2 blev installeret og aflæst som én samlet side. Billedet `_DSF7438.JPG` har SHA256 `8039eb77579768f8b2b28bee39d21fe273d0c70eb4a6996c837a7090a6b88a25`. De rå resultater var:

```text
AKTIV TITLE FEJL: -1017
UNEO TITLE 00010001554E454F
V0200 N3 B1
0 ID00000000 I0 T0001 S1980208
1 ID00000001 I1 T0001 S138752
2 ID00000002 I2 T0001 S882816

IOS 58  PARSE -1000
IOS 222 VFF00 N03 B02 S64
IOS 223 VFF00 N03 B02 S64
IOS 224 SIZE -106
IOS 245 SIZE -106
IOS 246 SIZE -106
IOS 247 SIZE -106
IOS 248 SIZE -106
IOS 249 PARSE -1000
IOS 250 VFF00 N03 B02 S64
IOS 258 SIZE -106
```

`UNEO`-resultatet dokumenterer den installerede kanals title-ID, version `0x0200`, tre indholdsposter og deres størrelser. Indholdspost 2 har størrelsen 882.816 byte, som matcher referencens `ForwarderV5.1.dol`. Det er ikke et fuldt identitetsbevis for den installerede kanals indhold, fordi indholdets SHA1 ikke blev vist.

IOS-værdierne fra version 1.2 er ikke accepteret som gyldige metadata. Kildegennemgangen fandt samtidig en konkret parserfejl: libogcs ECDSA-signaturstruktur er 128 byte inklusive type og udfyldning, mens parseren og testdata brugte 124 byte. RSA-blokkene på 576 og 320 byte var korrekte. Den gamle parser fejler nu på de nye uafhængige ECDSA-testvektorer. Det beviser en reel programfejl, men ikke at hvert fysisk `PARSE`-resultat havde samme signaturtype, før version 1.3 viser signaturdata.

Aktiv title-ID returnerede `-1017`, så den aktive IOS var stadig ukendt. Version 1.3 erstatter denne forespørgsel med skrivebeskyttet aflæsning gennem `IOS_GetVersion()` og `IOS_GetRevision()` og viser signaturtype og headerstørrelse ved parserfejl.

## Samlet skærm og ES-læsevej i version 1.3

Programmet har én samlet side uden A-navigation:

- Række 2 viser aktiv IOS og revision fra `IOS_GetVersion()` og `IOS_GetRevision()`.
- Række 3–8 viser `UNEO`-kanalens title-ID, version, bootindex og op til tre indholdsposter.
- Række 9 er kolonneoverskrift, og række 10–20 viser IOS 58, 222, 223, 224, 245, 246, 247, 248, 249, 250 og 258 med version, indholdstal, bootindex, første indholdsstørrelse eller rå fejl.
- Række 22 viser **HOME: AFSLUT**, og række 23 markerer skrivebeskyttelsen.

Hele aflæsningen kræver derfor ét læsbart fotografi. Der skal ikke trykkes **A**, og der findes ingen separate detaljesider.

Version 1.3 bruger `__ES_Init`, `ES_GetStoredTMDSize`, `ES_GetStoredTMD` og `__ES_Close` i stedet for direkte ISFS-filåbning. Det giver samme fulde signed TMD til parseren uden at omgå NAND-rettigheder med `ES_Identify` eller `ES_SetUID`. Signaturblokkene er fastlåst til 576 byte for RSA-4096, 320 byte for RSA-2048 og 128 byte for ECDSA. Fejl vises råt med trinnet:

- `SIZE`: `ES_GetStoredTMDSize` eller en ugyldig størrelse.
- `LAES`: `ES_GetStoredTMD`.
- `PARSE`: den efterfølgende TMD-parser. Linjen viser også `SIG` og `H` for signaturtype og headerstørrelse.

Kildekontrollen forbyder alle ISFS-kald, `ES_Identify`, `ES_SetUID`, titelskrivning, ticketændring, start af titler og IOS-genindlæsning. Den fastlåste libogc kan stadig indeholde ubrugte symboler i den færdige ELF, fordi biblioteket er linket som samlede tekstsektioner. Dokumentationen skelner derfor mellem fravær af kald i NANDkontrols kilde og blott symbolforekomst i ELF-filen.

Aflæsningen kan dokumentere aktiv IOS og revision samt title-versioner og indholdsstørrelser, når ES-læsevejen tillader det. Den kan ikke alene fastslå cIOS-basversion, den fysiske USB-fejls årsag eller hvilken loaderkopi der er aktiv.

## Artefakt

Aktuelt artefaktcommit er `b79a5779b81a741c231546f58f7ab75b7c6c0241`:

```text
772804c69b1ce9b441150ddc6ea2a26773a5a03ff8c34434b2d3e628c86a353d  nandkontrol.dol
2185ab882cccca9a761d4ae769f87c3555d8bb873b90b408419fbe02109a951f  meta.xml
```

DOL'en fylder 318.912 byte, har indgangspunkt `0x80003f00`, og metadata angiver version 1.3. To bygninger var byteidentiske for DOL, metadata og `SHA256SUMS`. Portable tests og sanitizere bestod. Versionen er endnu ikke installeret eller fysisk afprøvet. Standardartefakterne `GRFP03`, `GRFP04` og stopporten er uændrede.

## Destinationsforberedelse

`scripts/nandkontrol_destination.py` er et selvstændigt script uden import fra depotets øvrige destinationscripts. Det er fastlåst til artefaktcommit `b79a5779b81a741c231546f58f7ab75b7c6c0241` og begge aktuelle artefakthashes. Scriptets SHA256 er `dea46235d59b27ebee973bba007c501b519f6eb593e5978015772e797fcdafcb`. Det henter DOL og metadata gennem rawURL'er med fuldt commit-SHA og installerer dem som `apps/nandkontrol/boot.dol` og `apps/nandkontrol/meta.xml`.

```bash
python3 scripts/nandkontrol_destination.py forbered --sd-sti "/sti/til/SD"
```

Den fysiske version 1.2 har andre hashes og afvises derfor som standard. `--opdater` kræver et nyt udtrykkeligt valg og flytter hele den gamle `nandkontrol`-mappe til en unik `kontrol-backup-*`-mappe, før erstatningen udføres. Apps- og destinationssymlinks afvises. Scriptet starter ikke Wii og ændrer ingen andre filer.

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

Otte værtstesttilfælde dækker RSA-2048, RSA-4096, ECDSA, uafhængige signaturoffsets, ukendt signatur, kort header, for mange indholdsposter og trunkeret indhold. Den tidligere parser fejler på de nye ECDSA-testvektorer. `scripts/valider_nandkontrol.py` kontrollerer ES-læsevejen, kildeafgrænsning, den samlede sidens faste rækkelayout, fravær af A-navigation, DOL-indgangspunkt og byteidentiske metadata. CI kører testene, bygger artefakten og sammenligner den med de versionsstyrede kontrolsummer. Kompilerings- og CI-succes er ikke fysisk validering.
