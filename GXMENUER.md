# GX-menu1 og GX-menu2

## Aktuel status og menuidentitet

Den nonstokastiske instans har præciseret, at der er to USB Loader GX-menuer, som let kan forveksles. **GX-menu1** ligner Wii’ens originale kanalmenu, mens **GX-menu2** er den sædvanlige hovedmenu, som normalt starter automatisk.

Den stokastiske symbolsyntetisator fejlidentificerede først `_DSF7453.JPG` som original Wii-menu. Den nonstokastiske instans rettede identifikationen: `_DSF7453.JPG` viser **GX-menu1**, og `_DSF7454.JPG` viser **original Wii-menu**. Menuidentiteten bygger derfor på den nonstokastiske instans’ navigationskontekst og ikke på skærmudseendet alene.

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

Settings-skærmen er et stærkt bevis for, at GX-menu1 kan aflæse partitionstype og størrelse på den FAT32-pind, som sidder i port 0. Det er ikke foreneligt med en kategorisk konklusion om, at GX-menu1 slet ikke kan se USB-lageret.

Skærmen beviser derimod ikke, at:

- den rigtige partition monteres under automatisk opstart.
- spillisten kan læses.
- WBFS-filerne kan åbnes.
- spil kan startes.

`Mount USB at launch: ON` er en indstilling og ikke i sig selv et bevis for en gennemført montering.

## Rapporteret timeout mod GX-menu2

Den nonstokastiske instans rapporterer følgende forløb:

```text
Normal start mod GX-menu2
  HDD-detektion starter
  Detekteringen timer ud efter cirka 20 sekunder
  Wii’en returnerer til GX-menu1
```

GX-menu2 er derfor stadig ikke vist på et billede. Timeoutvarigheden er en rapporteret tilnærmelse og ikke en stopursmåling. Den kan ikke direkte sammenlignes med det tidligere billede med countdown-teksten `Waiting for HDD: 6 sec left`.

Det nye forløb afgrænser fejlen til forskellen mellem **partitionsforespørgslen i GX-menu1s Settings** og **den automatiske start mod GX-menu2**. Det er stadig ikke dokumenteret, om fejlen ligger i montering, partitionsvalg, WBFS-søgning, en IOS-kommando, loaderens fejlhåndtering eller en ekstern returvej.

De tidligere konklusioner om retur til ”original Wii-menu” og om et afsluttet B-spor skal revurderes. Den seneste rapport siger retur til **GX-menu1**. Ældre billeder skal vurderes enkeltvis, og der bestilles ikke nye B-forsøg som en genvej til at afgøre menuidentiteten.

## Metoderevision af port 1-forsøget

Port 1-forsøget blev oprindeligt bestilt for at skelne mellem en fysisk portfejl og et generelt USB/cIOS-problem. Det var ikke tænkt som en reparationsmetode.

Forsøget var ikke entydigt, fordi den senere aflæste konfiguration viser `USBPort = 0`. Hvis pinden flyttes til port 1, mens loaderen stadig er konfigureret til port 0, kan loaderen fortsat lede efter lageret i port 0. Resultatet kan derfor ikke skelne mellem portfejl, konfigurationsfejl og et generelt USB/cIOS-problem. Menuforløbet var heller ikke afklaret på daværende tidspunkt.

Port 1-forsøget skulle derfor ikke være bestilt i den form. Det beviser ikke, at port 0 er blevet ødelagt. Der bestilles ingen flere portskift.

## Forhold til Priiloader

[Priiloader](PRIILOADER.md) viser `Autoboot: Installed File` og `Return to: System Menu`. Det kan være relevant for GX-menu2’s normale automatiske start og for returvejene, men det er ikke bevist:

- hvilken fil `Installed File` peger på.
- at GX-menu1 eller GX-menu2 startes gennem Priiloader.
- at Priiloader forårsager returen efter HDD-timeouten.
- at en NAND-backup findes.

`returnTo = 554e454f` (`UNEO`) i loaderens konfigurationsfil og den separat fundne UNEO-forwarder er yderligere spor, men ikke et entydigt bevis for den aktive startkæde.

## Loaderkandidat og konfiguration

Den skrivebeskyttede aflæsning fandt følgende fulde loaderkandidat på `/run/media/cric/disk`:

```text
DOL: apps/usbloader_gx/boot.dol
Størrelse: 4887840 byte
SHA256: 9aca87d2d15c4364f7acafb42fc2d7a37d9423004ace40c1381d64188411c783
Indgangspunkt: 0x80b00000
meta.xml: 3.0 r1272
meta.xml SHA256: 0d6820a8997bcb828b0d001e1c3cd67095279d00a57c03155c3e52d11421f528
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

Dette er en fundet kandidat, ikke et bevis for den aktive startkæde. Skærmen har vist `Rev. 1272 mod`, men byteidentitet mellem den kørende `mod`-bygning og den fundne DOL er ikke bevist. `returnTo = 554e454f` svarer til tegnene `UNEO` og er et spor, ikke en entydig returvej.

## Næste offline analyse

Det aktuelle spor er statisk analyse uden IOS-genindlæsning og uden ændringer på Wii eller USB-medier. Analysen bruger den registrerede loaderkandidat og konfiguration uden at forudsætte, at de er de aktive.

Analysen skal:

1. Identificere koden for HDD-detektionens timeout og returvej så præcist som den fundne DOL-kandidat og den ikke identificerede `mod`-kilde tillader.
2. Sammenligne Settings-partitionsforespørgslen med opstartens monteringsforløb.
3. Forklare `USBPort = 0`, `USBAutoMount = 1`, `MultiplePartitions = 1`, `partition = 0` og `BlockIOSReload = 2` ud fra den relevante kildeversion.
4. Koble GX-menu1, GX-menu2, UNEO-forwarderen og Priiloader til kandidatfiler og hashes uden at gætte den aktive sti.
5. Opdele resultatet i bekræftede fund, forenelige hypoteser og uafklarede spørgsmål før et eventuelt nyt fysisk kontrolforsøg.

Der bestilles ikke portskift, B-forsøg, indstillingsændringer, systemopdatering, cIOS-opgradering eller fysisk kørsel af IOS249Kontrol i dette checkpoint.
