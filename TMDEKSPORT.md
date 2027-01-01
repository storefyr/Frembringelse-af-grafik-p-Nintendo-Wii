# TMDeksport

## Formål og valgt afgrænsning

Den nonstokastiske instans har valgt **rå TMD-eksport til SD**. Formålet er at bevare fulde TMD-strukturer for `UNEO` og udvalgte IOS-titler, så IOS 249's indholds-ID'er og SHA1-værdier kan sammenlignes offline med fastlåste referencer. Det skal identificere cIOS-base og USB-moduler, før nogen IOS- eller loaderindstilling ændres.

TMDeksport er et separat program til Homebrew Channel. Det ændrer ikke NAND, NAND-rettigheder, aktiv IOS, USB Loader GX, `GRFP03`, `GRFP04` eller stopportartefakterne. En TMD-eksport beviser ikke i sig selv cIOS-base, USB-funktion eller årsagen til loaderens harddiskventen.

## Aktuel status

Version 1.0 er installeret og har gennemført en fysisk eksport med `RESULTAT 6/6` og `MANIFEST OK`. Den efterfølgende analyse fandt en reel title-ID-fejl: Posten mærket `IOS58` var reelt IOS 56. Version 1.1 retter fejlen og er bygget lokalt med 24 beståede portable tests, men er ikke fysisk installeret. Der bestilles ikke en ny eksport, fordi de modtagne data kan analyseres med korrekt versionskelnen.

Nuværende artefaktcommit for version 1.1 er `6fb4e24a3a48365fb010ee457e8e324e7eb938d8`:

```text
6ed8f9ecc4cd12de12d3afd5c8ebfb75f3ffa80d375e582b1b4cacfed9a0a25f  tmdeksport.dol
c6f9e279de99bc7e82993b4d7ecfaf9c5a3169c96c3c62c03495ca98fa4faa84  meta.xml
119d61b180a8f5daaa9723c0aff2dbd26f31f4d83463f9e71571c935d13f65ea  SHA256SUMS
```

DOL'en fylder 401.824 byte og har indgangspunkt `0x80003f00`. Metadata angiver version 1.1, og nye manifester bruger format `tmdeksport-2`. To på hinanden følgende bygninger var byteidentiske for DOL, metadata og kontrolsummer. [CI-kørsel 53210158900](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/actions/runs/53210158900) bestod for kontrolcommit `6021c55995a6bcd8ce1dfc85ee2f70e0e91ecdc0` med 13 indsamlings- og 11 destinationstests, Wii-bygning og artefaktsammenligning.

## Fysisk eksport med version 1.0

Den fysiske version 1.0 havde artefaktcommit `b9b45ad3fbf123a7ecd9187148cfcde7e4d7aada`, DOL SHA256 `38d0e49ce754b960119b2dd8449360331388300827954da63d2aa35419bffa4e` og metadata-SHA256 `8ec5d62a8a2380251fccdaea08e86f4a205e2278c0919b9b957095d8c1f4b028`.

Fotografiet `_DSF7441.JPG` fylder 1.640.099 byte og har SHA256 `ea8f2f51c84f4274447c45eb116a4f8461f0359b658cec3e31c5f6b69c6c6ecb`. Det viser:

```text
AKTIV IOS 58 REV 6176
MAPPE sd:/tmdeksport-0001
UNEO OK 592 B
IOS58 OK 1024 B
IOS222 OK 592 B
IOS223 OK 592 B
IOS249 OK 1420 B
IOS250 OK 592 B
RESULTAT 6/6
MANIFEST OK
SD SKRIVES - NAND UENDRET
HOME: AFSLUT
INGEN IOS-SKIFT
```

De modtagne tekstfiler har følgende hashes:

```text
6e9775700feeae28cf95511b75590cf748db8f69065a27ef02438e65116e490d  RESULTAT.tsv
23c410e64b67afd2c04e5cfa80421a9ef6ff922278559d285492396c205abb34  RESULTAT.md
```

Fejlen var title-ID `0000000100000038`, som er IOS 56, ikke IOS 58. Korrekt title-ID for IOS 58 er `000000010000003A`. Den fysiske post med version `161E` (5.662), 15 indholdsposter og bootindex 14 skal derfor læses som **IOS 56 v5662**. NANDkontrols separate og korrekte IOS 58-aflæsning med version `1820` (6.176), 19 poster og bootindex 18 påvirkes ikke af denne fejl.

Version 1.0's rå filer og tekstbevis bevares uændrede. Den gamle mærkning dokumenteres som en programfejl og omskrives ikke i de uploadede originaler.

## Offlineanalyse af IOS 249

IOS 249 har version `FFFF` (65.535), 26 indholdsposter og bootindex 18. Analysen fandt to uafhængige spor:

1. **USB-modul:** Indholdspost `ID 00000020`, index 22, type `0001`, størrelse `15776` byte og SHA1 `636379c316fc91cd4a5d279d02a026a04ea7ca56` matcher præcist `EHCI.app` fra d2x v10 beta52. Referencefilen er kontrolleret med SHA256 `383bf7ce1ef72d17bae29ee56d0381af386d7ab1196fe3db2357770bba43fa9f`. Det identificerer dette EHCI/USB 2.0-modul som v10 beta52. De undersøgte v10 beta53- og v11-beta3-moduler har andre størrelser og hashes.
2. **Basefamilie:** Syv indholdsposter har samme SHA1 og størrelse i den fysiske IOS 56-eksport og IOS 249. Det understøtter IOS 56 som basefamilie og er foreneligt med den almindelige d2x-konfiguration med base 56 i slot 249. Fælles moduler beviser dog ikke alene, om cIOS'et blev bygget med IOS 56 v5661 eller v5662.

Referencens `ciosmaps.xml` for d2x v10 beta52 angiver IOS 56 v5661. De officielle NUS-endpoints returnerede `502` under forsøget på at hente den præcise reference-TMD, så forskellen mellem v5661 og v5662 er ikke endeligt afklaret. Hele cIOS'ets byteidentitet er heller ikke bevist, fordi kun de afledte `RESULTAT.tsv` og `RESULTAT.md` er uploadet, ikke de seks rå TMD-filer.

Den bæredygtige konklusion er derfor: **IOS 249 er foreneligt med d2x v10 beta52 på IOS 56-basefamilien, og dets EHCI-modul er direkte identificeret som v10 beta52. Præcis baseversion, øvrige modulers versionsidentitet og fysisk USB-funktion er stadig ikke bevist.** IOS 222, 223 og 250 har korte `FF00`-strukturer, som er forenelige med stubbe, men deres funktion er ikke dokumenteret.

Referencekilder:

- [EHCI.app fra d2x v10 beta52](https://archive.org/download/sdxc_20220731/apps/d2x-cIOS-Installer-Wii/v10/beta52/d2x-v10-beta52/EHCI.app)
- [ciosmaps.xml fra samme referencepakke](https://archive.org/download/sdxc_20220731/apps/d2x-cIOS-Installer-Wii/v10/beta52/ciosmaps.xml), SHA256 `0c12485b6285b5e60578825439b6106f3678e254b94ca55758fb06413f1e0f73`
- [Changelog for d2x v10](https://archive.org/download/sdxc_20220731/apps/d2x-cIOS-Installer-Wii/v10/beta52/Changelog.txt), SHA256 `f3b751a46b350c24bf53320532ee05e6394e54467c9d491cf9913fa21ebc4348`

## Skriveomfang, skærm og formater

Ved start opretter programmet automatisk én ny mappe, `sd:/tmdeksport-0001`, `sd:/tmdeksport-0002` og så videre. En eksisterende mappe genbruges ikke. Hver fil åbnes med `O_WRONLY | O_CREAT | O_EXCL`, så ingen eksisterende fil overskrives. Kun programmets egne mislykkede delfiler fjernes.

Version 1.1 eksporterer følgende seks rå TMD-filer gennem den skrivebeskyttede ES-læsevej:

```text
uneo-00010001554e454f.tmd
ios-0000003a.tmd
ios-000000de.tmd
ios-000000df.tmd
ios-000000f9.tmd
ios-000000fa.tmd
```

`RESULTAT.tsv` skrives til sidst med format `tmdeksport-2`, aktiv IOS og revision samt syv felter pr. titellinje. Indsamleren accepterer også historisk format `tmdeksport-1`, men tolker dets titel `ios-00000058` korrekt som IOS 56 med title-ID `0000000100000038`. Formaterne må ikke blandes.

Alt vises på én side uden A-navigation. Skærmen viser aktiv IOS/revision, mappenavn, resultater for de seks titler, manifeststatus og **HOME: AFSLUT**. Kildekontrollen forbyder blandt andet ISFS-kald, `ES_SetUID`, `ES_Identify`, ticket- og titelændringer, IOS-genindlæsning, `O_TRUNC`, `fopen(` og A-navigation. En statisk regression kontrollerer nu både decimalt IOS-nummer, title-ID og filnavn.

## Destinationsforberedelse

`scripts/tmdeksport_destination.py` er et selvstændigt script med SHA256 `fe1de7089fce560eb80dce4dcf2953bac724aee267131679cb6bba3620e188a7`. Det er fastlåst til version 1.1's artefaktcommit og hashes ovenfor. Download bruger raw.githubusercontent.com med fuldt commit-SHA. Installationen sker som `apps/tmdeksport/boot.dol` og `apps/tmdeksport/meta.xml`.

En afvigende destination afvises uden udtrykkeligt `--opdater`. En godkendt opdatering flytter hele den gamle mappe til en unik `kontrol-backup-*`-mappe før erstatningen. Apps-, destinations- og filsymlinks afvises. Scriptet starter ikke Wii. Den fysiske version 1.0 skal ikke opdateres som en del af den aktuelle analyse.

Elleve destinationstests dækker ny installation, gentagelse, afvisning, backup, forkerte hashes, manglende sti, commit-pins, isoleret enkeltfilkørsel og symlinks.

## Offlineindsamling og upload

Indsamlingsscriptet validerer manifest, filstørrelser, title-ID'er, signaturstørrelser, op til 512 indholdsposter, præcis TMD-længde og bootindex uden at ændre originalerne:

```bash
python3 scripts/tmdeksport_indsamling.py --medie "/sti/til/SD" --output "/sti/til/ny-tmdeksport-pakke.zip"
```

ZIP er ikke påkrævet for den aktuelle analyse. `RESULTAT.tsv` og `RESULTAT.md` kan uploades separat som almindelige tekstfiler. De indeholder manifest og alle indholds-ID'er, størrelser og SHA1-værdier, men er afledte data. Uafhængig genberegning af TMD-filernes SHA256 og indholdsbytes kræver stadig de rå `.tmd`-filer.

Tretten indsamlingstests dækker nu også korrekt IOS-nummermapping og bagudkompatibel IOS 56-tolkning. De øvrige tests dækker komplet pakke, nyeste mappe, trunkering, 513 poster, ufuldstændig eksport, eksisterende output og symlinks.

## Bygning og verifikation

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_tmdeksport.py
./scripts/byg_tmdeksport.sh
(cd tmdeksport/artefakter && sha256sum -c SHA256SUMS)
```

Den integrerede test rapporterer:

```text
TMDeksporttests: kildeafgrænsning, 13 indsamlings- og 11 destinationstilfælde OK
```

Bygningen bruger den fastlåste devkitPPC-værktøjskæde og libogc 3.0.4 med `-Wall -Wextra -Werror`. Workflowen [.github/workflows/byg.yml](.github/workflows/byg.yml) kører testene, bygger artefakten og sammenligner den med de versionsstyrede kontrolsummer. Kompilerings- og CI-succes er ikke fysisk validering.

## Næste handling

Der bestilles ingen cIOS-geninstallation, systemopdatering, formatering eller ændring af loaderens IOS-indstillinger. Den separate [IOS249Kontrol](IOS249KONTROL.md) er nu bygget til et kontrolleret, skrivebeskyttet USB-forsøg under IOS 249 med asynkrone kald og deadlines. Installation og fysisk kørsel kræver et separat udtrykkeligt valg efter bestået CI og servicetest, fordi aktiv IOS skiftes midlertidigt. Coversporet holdes adskilt; fuld loaderbygning og fysisk gittervalidering er stadig ikke udført.
