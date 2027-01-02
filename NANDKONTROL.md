# NANDkontrol

## Formål og aktuelt grundlag

NANDkontrol er en separat, skrivebeskyttet diagnose til Homebrew Channel. Den skal aflæse den installerede `UNEO`-kanal og udvalgte IOS-title_metadata uden at genindlæse IOS, ændre NAND-rettigheder eller skrive til NAND. Formålet er at afklare loaderens opstartssti, før nogen IOS-indstilling ændres.

Den sjette medieaflæsning fandt den fulde loaderkandidat på `/run/media/cric/disk`:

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

`returnTo = 554e454f` svarer til `UNEO`. Fundet matcher de tidligere viste IOS- og USB-indstillinger, men beviser ikke, at netop denne kopi er den aktuelt anvendte, eller at IOS 249 er defekt. `meta.xml` mærket `r1272` er heller ikke et præcist versionsbevis for DOL’en; de registrerede strenge afviger fra den fastlåste `r1272`-kilde. Offlineanalysen viser, at `returnTo` bruges ved spilstart og spillets senere retur, ikke som loaderens HDD-timeout-handler. En WAD-kandidat i `.Trash-1000` skal ikke installeres. Den rettede menuidentitet, versionsafgrænsning og rapporterede HDD-timeout er registreret i [GXMENUER.md](GXMENUER.md).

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

## Fysisk samlet aflæsning med version 1.3

Version 1.3 blev installeret og aflæst som én samlet side. `_DSF7439.JPG` har SHA256 `1d29af0961663992d45fe2d99de53ccb6d4e5ba178cd4283d3de046bc0596e14`. De nye eller ændrede rå resultater var:

```text
AKTIV IOS 58 REV 6176
IOS 58  PARSE -1000 SIG00010001 H320
IOS 222 VFF00 N03 B02 S64
IOS 223 VFF00 N03 B02 S64
IOS 249 PARSE -1000 SIG00010001 H320
IOS 250 VFF00 N03 B02 S64
```

`UNEO`-resultatet var uændret fra version 1.2. IOS 224, 245, 246, 247, 248 og 258 gav stadig `SIZE -106`.

Den aktive IOS ved Homebrew Channel-opstart er dermed dokumenteret som IOS 58 med revision 6176. Det er ikke nødvendigvis den IOS, som USB Loader GX bruger til et spil. IOS 58 og 249 brugte RSA-2048 med en header på 320 byte, så ECDSA-rettelsen kan ikke forklare disse to resterende parserfejl. Version 1.3 viste ikke indholdstallet, og de fysiske `VFF00`- og `PARSE`-resultater accepteres derfor stadig ikke som færdigvaliderede metadata.

Kildekontrollen fandt en anden konkret begrænsning: NANDkontrol accepterede kun 16 indholdsposter, mens den fastlåste libogc definerer `MAX_NUM_TMD_CONTENTS` som 512. Det beviser en for snæver parsergrænse, men ikke at netop indholdstallet var årsagen til de fysiske fejl. Version 1.4 validerer op til 512 poster, gemmer kun de første 16 til visning og viser præcise fejlkoder samt indholdstallet.

## Fysisk samlet aflæsning med version 1.4

Version 1.4 blev installeret og aflæst som én samlet side. `_DSF7440.JPG` har SHA256 `8def349a0af97d7ae6500f71af310340ce271d5b5b1ca4af86dbc95b2d6ced1e`. Resultatet var:

```text
AKTIV IOS 58 REV 6176
UNEO TITLE 00010001554E454F
V0200 N3 B1
0 ID00000000 I0 T0001 S1980208
1 ID00000001 I1 T0001 S138752
2 ID00000002 I2 T0001 S882816

IOS 58  V1820 N19 B18 S64
IOS 222 VFF00 N03 B02 S64
IOS 223 VFF00 N03 B02 S64
IOS 224 SIZE -106
IOS 245 SIZE -106
IOS 246 SIZE -106
IOS 247 SIZE -106
IOS 248 SIZE -106
IOS 249 VFFFF N26 B18 S64
IOS 250 VFF00 N03 B02 S64
IOS 258 SIZE -106
```

IOS 58 og 249 har henholdsvis 19 og 26 indholdsposter. Begge lå over den tidligere grænse på 16, som dermed er bekræftet som årsagen til deres tidligere parserfejl. IOS 58's TMD-version `1820` er 6176 decimalt og matcher den aktivt aflæste revision. Parseren og versionsaflæsningen er derfor indbyrdes konsistente.

IOS 249 er installeret og læsbart med version `FFFF` (65.535), 26 indholdsposter, bootindex 18 og første indholdsstørrelse 64 byte. Det modbeviser en simpel hypotese om en manglende eller ulæselig IOS 249-TMD, men beviser ikke cIOS-basversion, USB-modulernes funktion eller loaderfejlens årsag. IOS 222, 223 og 250 er læsbare med version `FF00`, tre poster, bootindex 2 og første størrelse 64 byte. Deres funktion er heller ikke dokumenteret. `SIZE -106` for de øvrige slots gælder kun den anvendte ES-læsevej og er ikke et universelt fraværsbevis.

Den nuværende opsummering viser ikke indholds-ID'er eller SHA1 for IOS 249 og kan derfor ikke alene identificere cIOS-basversion og USB-moduler. Den efterfølgende fysiske [TMDeksport](TMDEKSPORT.md) version 1.0 er aflæst. Dens post mærket IOS 58 var reelt IOS 56 v5662, mens NANDkontrols egen IOS 58-aflæsning er korrekt. EHCI-modulet i IOS 249 matcher d2x v10 beta52, men præcis baseversion og USB-funktion er ikke bevist. Version 1.1 retter title-ID-fejlen uden ny installation eller loaderindstilling.

## Samlet skærm og ES-læsevej i version 1.4

Programmet har én samlet side uden A-navigation:

- Række 2 viser aktiv IOS og revision fra `IOS_GetVersion()` og `IOS_GetRevision()`.
- Række 3–8 viser `UNEO`-kanalens title-ID, version, bootindex og op til tre indholdsposter.
- Række 9 er kolonneoverskrift, og række 10–20 viser IOS 58, 222, 223, 224, 245, 246, 247, 248, 249, 250 og 258 med version, indholdstal, bootindex, første indholdsstørrelse eller rå fejl.
- Række 22 viser **HOME: AFSLUT**, og række 23 markerer skrivebeskyttelsen.

Hele aflæsningen kræver derfor ét læsbart fotografi. Der skal ikke trykkes **A**, og der findes ingen separate detaljesider.

Version 1.4 bruger `__ES_Init`, `ES_GetStoredTMDSize`, `ES_GetStoredTMD` og `__ES_Close` i stedet for direkte ISFS-filåbning. Det giver samme fulde signed TMD til parseren uden at omgå NAND-rettigheder med `ES_Identify` eller `ES_SetUID`. Signaturblokkene er fastlåst til 576 byte for RSA-4096, 320 byte for RSA-2048 og 128 byte for ECDSA. Op til 512 indholdsposter valideres, mens kun de første 16 gemmes til visning. Fejl vises råt med trinnet:

- `SIZE`: `ES_GetStoredTMDSize` eller en ugyldig størrelse.
- `LAES`: `ES_GetStoredTMD`.
- `PARSE`: den efterfølgende TMD-parser. Linjen viser også `SIG`, `H` og `N` for signaturtype, headerstørrelse og indholdstal.

Parserens fejlkoder er `-2001` for ugyldige argumenter, `-2002` for ukendt signatur, `-2003` for kort header, `-2004` for mere end 512 indholdsposter og `-2005` for trunkeret indhold.

Kildekontrollen forbyder alle ISFS-kald, `ES_Identify`, `ES_SetUID`, titelskrivning, ticketændring, start af titler og IOS-genindlæsning. Den fastlåste libogc kan stadig indeholde ubrugte symboler i den færdige ELF, fordi biblioteket er linket som samlede tekstsektioner. Dokumentationen skelner derfor mellem fravær af kald i NANDkontrols kilde og blott symbolforekomst i ELF-filen.

Aflæsningen kan dokumentere aktiv IOS og revision samt title-versioner og indholdsstørrelser, når ES-læsevejen tillader det. Den kan ikke alene fastslå cIOS-basversion, den fysiske USB-fejls årsag eller hvilken loaderkopi der er aktiv.

## Artefakt

Aktuelt artefaktcommit er `519e602ba8b6fbe585a65076ffc40fe60741be9f`:

```text
5884c3a22ba600a65709b8cb719de781a710d00991ba0d2b3ca1ec215716058f  nandkontrol.dol
8630d6b09485e7864fd520c4c7cd2697fd2e7c99a6b75fc588cee01aea5315f5  meta.xml
```

DOL'en fylder 318.944 byte, har indgangspunkt `0x80003f00`, og metadata angiver version 1.4. To bygninger var byteidentiske for DOL, metadata og `SHA256SUMS`. Portable tests og sanitizere bestod. Versionen er installeret og fysisk aflæst med den dokumenterede opsummering ovenfor. cIOS-base og USB-funktion er stadig ikke valideret. Standardartefakterne `GRFP03`, `GRFP04` og stopporten er uændrede.

## Destinationsforberedelse

`scripts/nandkontrol_destination.py` er et selvstændigt script uden import fra depotets øvrige destinationscripts. Det er fastlåst til artefaktcommit `519e602ba8b6fbe585a65076ffc40fe60741be9f` og begge aktuelle artefakthashes. Scriptets SHA256 er `ca72cd25fd8e73370d08c2cbe560b701dbb5ef80b5062a17d2a5e1056541f3bc`. Det henter DOL og metadata gennem rawURL'er med fuldt commit-SHA og installerer dem som `apps/nandkontrol/boot.dol` og `apps/nandkontrol/meta.xml`.

```bash
python3 scripts/nandkontrol_destination.py forbered --sd-sti "/sti/til/SD"
```

Den fysiske version 1.4 matcher de fastlåste hashes, så en gentagelse kontrolleres uden ændring. En afvigende destination afvises som standard. `--opdater` kræver et udtrykkeligt valg og flytter hele den gamle `nandkontrol`-mappe til en unik `kontrol-backup-*`-mappe, før erstatningen udføres. Apps- og destinationssymlinks afvises. Scriptet starter ikke Wii og ændrer ingen andre filer.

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

Ti værtstesttilfælde dækker RSA-2048, RSA-4096, ECDSA, uafhængige signaturoffsets, 17 og 512 indholdsposter, ukendt signatur, kort header, for mange indholdsposter og trunkeret indhold. Den tidligere parser fejler på de nye ECDSA-testvektorer. `scripts/valider_nandkontrol.py` kontrollerer ES-læsevejen, kildeafgrænsning, den samlede sidens faste rækkelayout, fravær af A-navigation, DOL-indgangspunkt og byteidentiske metadata. CI kører testene, bygger artefakten og sammenligner den med de versionsstyrede kontrolsummer. Kompilerings- og CI-succes er ikke fysisk validering.
