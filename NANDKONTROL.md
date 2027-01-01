# NANDkontrol

## Formål og aktuelt grundlag

NANDkontrol er en separat, skrivebeskyttet diagnose til Homebrew Channel. Den skal aflæse den installerede `UNEO`-kanal og udvalgte IOS-title_metadata uden at genindlæse IOS eller ændre NAND. Formålet er at afklare loaderens opstartssti, før nogen IOS-indstilling ændres.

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

## Skærmsider og afgrænsning

Programmet har fire sider:

1. `UNEO`-kanalens title-ID, version, bootindex og indholdsposter.
2. Oversigt over IOS 58, 222, 223, 224, 245, 246, 247, 248, 249, 250 og 258.
3. Detaljer for IOS 249.
4. Detaljer for IOS 58.

**A** skifter side, og **HOME** afslutter. Fejlkoder vises råt. En manglende fil og en rettighedsfejl skal derfor ikke forveksles. Hver side markeres `KUN LAESNING - INGEN IOS-SKIFT`.

Der åbnes kun fastlagte stier med `ISFS_OPEN_READ`. Kilde og ELF kontrolleres for fravær af skrive-, oprettelses-, slette-, omdøbnings-, attribut-, format- og IOS-genindlæsningsfunktioner. TMD-parseren understøtter RSA-4096, RSA-2048 og ECDSA-signaturer, højst 16 indholdsposter og afviser trunkerede eller ugyldige data.

Aflæsningen kan dokumentere title-ID, versioner og indholdsstørrelser. Den kan ikke alene fastslå cIOS-basversion, den fysiske USB-fejls årsag eller hvilken loaderkopi der er aktiv.

## Artefakt

```text
5a9c47345932f3cff814fd138ef49731240f5bfe4051f113dd1d57b114de0732  nandkontrol.dol
c424cd7964c184a1950c234e3627fe742fe37e1b7b0e14f901608b7efcff4235  meta.xml
```

DOL'en fylder 319.456 byte og har indgangspunkt `0x80003f00`. To fulde bygninger var byteidentiske for DOL, metadata og `SHA256SUMS`. ELF-kontrollen fandt kun `ISFS_Initialize`, `ISFS_Open`, `ISFS_Read`, `ISFS_Close` og `ISFS_Deinitialize` blandt de relevante symboler.

Artefakten er ikke installeret og ikke fysisk afprøvet. En senere installation kræver et udtrykkeligt destinationsvalg, backup og et separat serviceforløb. Standardartefakterne `GRFP03`, `GRFP04` og stopporten er uændrede.

## Destinationsforberedelse

`scripts/nandkontrol_destination.py` er et selvstændigt script uden import fra depotets øvrige destinationscripts. Det er fastlåst til artefaktcommit `c9f62bbb9f99e951e1deffb17626d83481104932` og begge artefakthashes. Det henter DOL og metadata gennem rawURL’er med fuldt commit-SHA og installerer dem som `apps/nandkontrol/boot.dol` og `apps/nandkontrol/meta.xml`.

```bash
python3 scripts/nandkontrol_destination.py forbered --sd-sti "/sti/til/SD"
```

En afvigende destination afvises som standard. `--opdater` kræver et separat udtrykkeligt valg og flytter hele den gamle `nandkontrol`-mappe til en unik `kontrol-backup-*`-mappe, før erstatningen udføres. Apps- og destinationssymlinks afvises. Scriptet starter ikke Wii og ændrer ingen andre filer.

Otte destinationstests dækker ny installation, gentagelse, afvisning, backup af hele mappen, forkerte DOL- og metadatahashes, manglende SD-sti, commit-pins og kørsel af én isoleret scriptfil uden depotets øvrige moduler. Et reelt raw-download til en tom falsk SD-mappe og en efterfølgende gentagelse bestod med uændret uafhængig fil og ingen backupmappe. Den fysiske SD er ikke ændret.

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

Syv værtstesttilfælde dækker RSA-2048, RSA-4096, ECDSA, ukendt signatur, kort header, for mange indholdsposter og trunkeret indhold. `scripts/valider_nandkontrol.py` kontrollerer kildeafgrænsning, DOL-indgangspunkt og byteidentiske metadata. CI kører testene, bygger artefakten og sammenligner den med de versionsstyrede kontrolsummer.
