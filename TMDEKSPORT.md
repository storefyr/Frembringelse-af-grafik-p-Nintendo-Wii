# TMDeksport

## Formål og valgt afgrænsning

Den nonstokastiske instans har valgt **rå TMD-eksport til SD**. Formålet er at bevare de fulde TMD-strukturer for `UNEO` og udvalgte IOS-titler, så IOS 249s indholds-ID'er og SHA1-værdier kan sammenlignes offline med fastlåste referencer. Det skal identificere cIOS-basversion og USB-moduler, før nogen IOS- eller loaderindstilling ændres.

TMDeksport er et separat program til Homebrew Channel. Det ændrer ikke NAND, NAND-rettigheder, aktiv IOS, USB Loader GX, `GRFP03`, `GRFP04` eller stopportartefakterne. Eksporten alene beviser hverken cIOS-base, USB-funktion eller årsagen til loaderens harddiskventen.

## Aktuel status

Programmel, destinationsautomation, offlineindsamling og integration med CI er implementeret. To lokale bygninger var byteidentiske, og 22 portable tests er bestået. [CI-kørsel 53207150067](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/actions/runs/53207150067) bestod for kontrolcommit `06ccdf4792bff8984685a119d27143e64a3b3d23` med TMDeksporttests, Wii-bygning og artefaktsammenligning.

De præcise raw-serviceblokke er testet mod isolerede falske medier. Frisk installation, gentagelse, opdatering med helmappebackup, uændrede sentinelfiler og en åben forældreterminal er kontrolleret. Et bevidst korrupt raw-script blev afvist før installation. Indsamlingen fremstillede en ZIP med ni poster, og et eksisterende output blev afvist uden overskrivning. Der er endnu ikke udført fysisk installation, rå TMD-eksport eller offline cIOS-identifikation. Kompilerings- og CI-succes må ikke rapporteres som fysisk beståelse.

Artefaktcommit er `b9b45ad3fbf123a7ecd9187148cfcde7e4d7aada`:

```text
38d0e49ce754b960119b2dd8449360331388300827954da63d2aa35419bffa4e  tmdeksport.dol
8ec5d62a8a2380251fccdaea08e86f4a205e2278c0919b9b957095d8c1f4b028  meta.xml
b833690428dc0082a5f8d823d26093f99438eecb80f004822f12f3b5c9454b9d  SHA256SUMS
```

DOL'en fylder 401.824 byte og har indgangspunkt `0x80003f00`. Metadata angiver version 1.0.

## Skriveomfang og skærm

Ved start opretter programmet automatisk én ny mappe, `sd:/tmdeksport-0001`, `sd:/tmdeksport-0002` og så videre. En eksisterende mappe genbruges ikke. Hver fil åbnes med `O_WRONLY | O_CREAT | O_EXCL`, så ingen eksisterende fil overskrives. Kun programmets egne mislykkede delfiler fjernes.

Følgende seks rå TMD-filer eksporteres gennem den skrivebeskyttede ES-læsevej:

```text
uneo-00010001554e454f.tmd
ios-00000058.tmd
ios-000000de.tmd
ios-000000df.tmd
ios-000000f9.tmd
ios-000000fa.tmd
```

`RESULTAT.tsv` skrives til sidst med format `tmdeksport-1`, aktiv IOS og revision samt syv felter pr. titellinje. Hvis en titel eller manifestet fejler, vises den rå fejl. En ufuldstændig mappe accepteres ikke af indsamlingen. Et nyt forsøg opretter en ny mappe i stedet for at reparere eller overskrive den gamle.

Alt vises på én side uden A-navigation. Skærmen viser aktiv IOS/revision, mappenavn, resultater for de seks titler, manifeststatus og **HOME: AFSLUT**. Der skal ikke trykkes **A**.

Kildekontrollen forbyder blandt andet ISFS-kald, `ES_SetUID`, `ES_Identify`, ticket- og titelændringer, IOS-genindlæsning, `O_TRUNC`, `fopen(` og A-navigation. SD-montering bruger `__io_wiisd.startup()` før `fatMountSimple()` og afmonteres før `__io_wiisd.shutdown()`.

## Destinationsforberedelse

`scripts/tmdeksport_destination.py` er et selvstændigt script med SHA256:

```text
90a12b22703b4de35ab7f6b6211ea0aef4c1feef30496939c9b815e3923b08ea
```

Det er fastlåst til artefaktcommittet og begge artefakthashes ovenfor. Download bruger raw.githubusercontent.com med fuldt commit-SHA. Installationen sker som:

```text
apps/tmdeksport/boot.dol
apps/tmdeksport/meta.xml
```

En afvigende destination afvises uden udtrykkeligt `--opdater`. En godkendt opdatering flytter hele den gamle `tmdeksport`-mappe til en unik `kontrol-backup-*`-mappe før erstatningen. Apps-, destinations- og filsymlinks afvises. Scriptet starter ikke Wii.

Elleve destinationstests dækker ny installation, gentagelse, afvisning, backup af hele mappen, forkerte DOL- og metadatahashes, manglende sti, commit-pins, isoleret enkeltfilkørsel samt apps-, destinations- og filsymlinks.

## Offlineindsamling

Efter en fysisk eksport validerer og pakker ét script den nyeste eksportmappe uden at ændre originalerne:

```bash
python3 scripts/tmdeksport_indsamling.py --medie "/sti/til/SD" --output "/sti/til/ny-tmdeksport-pakke.zip"
```

Outputfilen skal være ny, og symlinks i outputfil og kilder afvises. Scriptet kontrollerer manifest, filstørrelser, title-ID'er, signaturstørrelser, op til 512 indholdsposter, præcis TMD-længde og bootindex. ZIP'en får præcist ni poster: seks TMD-filer, `RESULTAT.tsv`, `RESULTAT.md` og `SHA256SUMS`. Elleve indsamlingstests dækker blandt andet komplet pakke, nyeste mappe, trunkering, 513 poster, ufuldstændig eksport, eksisterende output og symlinks.

`RESULTAT.md` viser alle indholds-ID'er, indeks, typer, størrelser og SHA1-værdier. Den strukturelle validering og SHA256-beregningen beviser filernes integritet, men ikke deres cIOS-identitet. Sammenligningen med fastlåste referencer er et separat analysetrin.

## Bygning og verifikation

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_tmdeksport.py
./scripts/byg_tmdeksport.sh
(cd tmdeksport/artefakter && sha256sum -c SHA256SUMS)
```

Bygningen bruger den eksisterende fastlåste devkitPPC-værktøjskæde og libogc 3.0.4 med `-Wall -Wextra -Werror`. To på hinanden følgende bygninger gav byteidentiske DOL-, metadata- og `SHA256SUMS`-filer. Workflowen [.github/workflows/byg.yml](.github/workflows/byg.yml) kører testene, bygger artefakten og sammenligner den med de versionsstyrede kontrolsummer.

Næste fysiske handling kræver et separat udtrykkeligt installationsvalg. Den testede serviceblok ændrer kun den valgte SD-destination. Først efter en komplet rå eksport kan IOS 249s cIOS-base og USB-moduler vurderes offline. Coversporet holdes adskilt; fuld loaderbygning og fysisk gittervalidering er stadig ikke udført.
