# TMDeksport

## Formål og valgt afgrænsning

Den nonstokastiske instans har valgt **rå TMD-eksport til SD**. Formålet er at bevare fulde TMD-strukturer for `UNEO` og udvalgte IOS-titler, så IOS 249's indholds-ID'er og SHA1-værdier kan sammenlignes offline med fastlåste referencer. Det skal identificere cIOS-base og USB-moduler, før nogen IOS- eller loaderindstilling ændres.

TMDeksport er et separat program til Homebrew Channel. Det ændrer ikke NAND, NAND-rettigheder, aktiv IOS, USB Loader GX, `GRFP03`, `GRFP04` eller stopportartefakterne. En TMD-eksport beviser ikke i sig selv cIOS-base, USB-funktion eller årsagen til den rapporterede HDD-timeout mod GX-menu2.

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

### Loaderens viste versionsnumre

| Vist værdi | Korrekt betydning | Begrænsning |
| --- | --- | --- |
| `Rev. 1272 mod` | Revision af USB Loader GX-programmet | Ikke cIOS’ets version, base eller kildedato; `mod`-bygningens præcise kilde er ikke identificeret |
| `Loader's IOS: 249` | Loaderens konfigurerede IOS-plads | Ikke bevis for IOS 56 v5661 eller v5662 som cIOS-base |
| `Game's IOS: 249` | Spillets konfigurerede IOS-plads | Ikke bevis for cIOS-basens version |
| IOS 249-version `FFFF` fra TMD | cIOS-titlens versionsfelt, 65.535 | Ikke revisionsnummeret for den officielle basis-IOS |

Skærmaflæsninger er derfor nyttige til at identificere loader og valgt plads, men de kan ikke erstatte TMD- og hashkontrollen af cIOS-basens præcise version.

Referencekilder:

- [EHCI.app fra d2x v10 beta52](https://archive.org/download/sdxc_20220731/apps/d2x-cIOS-Installer-Wii/v10/beta52/d2x-v10-beta52/EHCI.app)
- [ciosmaps.xml fra samme referencepakke](https://archive.org/download/sdxc_20220731/apps/d2x-cIOS-Installer-Wii/v10/beta52/ciosmaps.xml), SHA256 `0c12485b6285b5e60578825439b6106f3678e254b94ca55758fb06413f1e0f73`
- [Changelog for d2x v10](https://archive.org/download/sdxc_20220731/apps/d2x-cIOS-Installer-Wii/v10/beta52/Changelog.txt), SHA256 `f3b751a46b350c24bf53320532ee05e6394e54467c9d491cf9913fa21ebc4348`

### Versionsdatoer og arkivproveniens

Det fastlåste [d2x v10 beta52-tag `c745997c64b992c4bf1f47109965cb159a589b4d`](https://github.com/wiidev/d2x-cios/tree/c745997c64b992c4bf1f47109965cb159a589b4d) har både forfatterdato og committerdato `2012-12-22T18:09:46Z`. Commitbeskeden er `d2x - Added support for Virtual Wii bases 56/57/58.` Dette dokumenterer versioncommittets dato, men ikke nødvendigvis det præcise offentliggørelsestidspunkt.

[SourceForge-siden for `d2x-v10-beta52.zip`](https://sourceforge.net/projects/d2x-cios/files/d2x-v10-beta52.zip/download) viste SHA256 `001d41ef93839b55c721bf7eca7c44d5fb21e1136ad93301de6ef8ab876392e7`. ZIP-filen er ikke downloadet og hashet uafhængigt, så dette er sidens oplysning og ikke en genberegnet kontrol. Et søgeuddrag angav `Modified: 2012-12-22`, men den direkte side bekræftede ikke datoen; versionsdateringen hviler derfor primært på det fastlåste commit.

Følgende nyere [d2x-udgivelser](https://github.com/wiidev/d2x-cios/releases) er registreret gennem GitHubs releasemetadata:

| Version | Registreret publiceringstidspunkt | Hvad det ikke beviser |
| --- | --- | --- |
| d2x v11 beta1 | `2023-01-01T18:12:54Z` | Ikke at versionen er installeret eller kompatibel med den aktuelle loader |
| d2x v11 beta2 | `2025-03-10T15:17:07Z` | Ikke at versionen er installeret eller løser USB-fejlen |
| d2x v11 beta3 | `2025-03-22T21:30:21Z` | Ikke at versionen er installeret eller bør installeres |

Tagget `d2x-v10-beta53-alt` findes også med commit `e1f09bad4a0be9d98bf81450cdfbdca3c555cb84`, men dets dato er ikke registreret i denne kontrol. Tilgængeligheden af nyere programmel betyder ikke, at Wii’ens installerede komponenter er opdateret.

[Archive.org-metadata for `sdxc_20220731`](https://archive.org/metadata/sdxc_20220731) identificerer samlingen som:

```text
Title:       Wii complete sd card files
Creator:     GRX Racer
Date:        2022-07-31
Publicdate:  2022-07-31 17:58:57
Addeddate:   2022-07-31 17:58:57
Description: Complete set of all the files you need for a homebrewed Wii.
```

Det er en ekstern samling med ældre homebrewfiler, ikke en officiel d2x-udgivelse fra 2022. Metadata angiver eksempelvis `EHCI.app` med filtid `2022-08-02T14:54:20Z` og `Changelog.txt` med `2022-08-02T14:39:49Z`. Hverken samlingens publiceringsdato eller filernes tidsstempler er versionens oprindelige udgivelsesdato.

Referencefilerne er kontrolleret direkte med følgende resultater:

| Fil | Størrelse | SHA256 |
| --- | ---: | --- |
| `Changelog.txt` | 8.090 byte | `f3b751a46b350c24bf53320532ee05e6394e54467c9d491cf9913fa21ebc4348` |
| `ReadMe.txt` | 2.950 byte | `95bf016c6a4964765d982a7f579b09b54499593b582fc6e914363aefa9339d0f` |
| `ciosmaps.xml` | 43.400 byte | `0c12485b6285b5e60578825439b6106f3678e254b94ca55758fb06413f1e0f73` |
| `EHCI.app` | 15.776 byte | `383bf7ce1ef72d17bae29ee56d0381af386d7ab1196fe3db2357770bba43fa9f` |

`EHCI.app` har SHA1 `636379c316fc91cd4a5d279d02a026a04ea7ca56`. Arkivets `Changelog.txt` er byteidentisk med [Changelog ved det fastlåste 2012-commit](https://raw.githubusercontent.com/wiidev/d2x-cios/c745997c64b992c4bf1f47109965cb159a589b4d/data/Changelog.txt). Det understøtter, at arkivet indeholder ældre beta52-filer trods samlingens senere dato.

Versionsdatoen for beta52 er derfor ikke det samme som tidspunktet for Wii’ens modifikation. En gammel version kan være installeret sent, og nyere versioner kan findes uden at være installeret. Loaderens `r1272 mod` har heller ikke en identificeret kildedato. Modifikationens alder forbliver ubekræftet. Versionsalder er ikke i sig selv et fejlbevis. Fildatoer på SD-kort og USB-medier er kun spor, fordi kopiering og gendannelse kan ændre dem.

### Officielle opdateringer og homebrew

Nintendos officielle systemopdateringer og homebrewkomponenter som d2x og USB Loader GX er separate spor. En officiel systemopdatering opdaterer ikke automatisk det installerede cIOS eller loaderen.

De to Nintendo-sider, som blev forsøgt aflæst, blokerede direkte automatisk adgang. Et officielt søgeuddrag fra [Wii System Menu Update History](https://en-americas-support.nintendo.com/app/answers/detail/a_id/2522/~/wii-system-menu-update-history) oplyste, at version 4.2 og 4.3 kan kontrollere for og fjerne uautoriserede filer. Det registreres som et søgeuddrag med denne metodebegrænsning, ikke som en direkte aflæst side. Der er ikke bestilt eller gennemført nogen systemopdatering eller cIOS-opgradering i dette spor.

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

Der bestilles ingen cIOS-geninstallation, systemopdatering, formatering eller ændring af loaderens IOS-indstillinger. Den separate [IOS249Kontrol](IOS249KONTROL.md) er bygget, men den seneste risikovurdering anbefaler at lade den fysiske test ligge. Den offline statiske analyse er nu registreret i [GXMENUER.md](GXMENUER.md). Hard Drive Settings viser partitionsdata uden at bevise montering. I den præcise `r1272`-kilde medfører timeout eller B ingen direkte retur; `MountAllUSB(false)` kaldes alligevel, og en senere WBFS- eller DIP-fejl kan give forskellige menuforløb. Den fundne DOL har `meta.xml` mærket `r1272`, men dens registrerede strenge afviger fra præcis `r1272`; hverken kandidatens eller den fysiske `mod`-DOL’ens kildeversion er bevist. [Priiloader](PRIILOADER.md) og UNEO bevares som uafklarede startspor. Der bestilles ingen fysisk handling. Coversporet holdes adskilt; fuld loaderbygning og fysisk gittervalidering er stadig ikke udført.
