# Validering

## Aktuelt automatisk resultat for stopporten

Den aktuelle stopportartefakt er bygget i den stokastiske symbolsyntetisators sandkasse med:

```bash
GRAFIK_PACKAGE_ARCHIVE=1 ./scripts/byg_grafik.sh
```

To på hinanden følgende fulde bygninger af den aktuelle kilde gav byteidentiske artefakter. Den afsluttende `sha256sum -c SHA256SUMS` meldte `OK` for begge stopportfiler og begge historiske grafikfiler. DOL SHA256 er `e74c91cb550a58e1a1f30151dd762a27418678ddd0a72e53ecf419a9d3cd2689`, og WBFS SHA256 er `83f3a4c88cf6def3e3614368ef48bc5933ad985483b12f5fe64d34738baba8d3`.

Følgende kontroller er bestået for den aktuelle artefakt:

| Kontrol | Resultat |
| --- | --- |
| Portable værtstests | FST, korrupte data og deterministisk generering bestået |
| Destinationsscript | Fem tests bestået; standarddownload fra den fastlåste commit-URL og USB-kopiering meldt `KLAR` med bekræftet SHA256 |
| Sanitizere | AddressSanitizer og UndefinedBehaviorSanitizer uden fund |
| PPC-kompilering | `-Wall -Wextra -Werror` bestået |
| DiscID og bootID | `GRFP02` |
| Disctitel | `stopport` |
| Region | `EUROPE` |
| WIT partitionsverifikation | `+OK` |
| WBFSmagi og sektorjustering | 512 byte |
| DOLafsnit | To gyldige afsnit |
| DOLstartpunkt | `0x80003f00` |
| FST | Fem poster med præcist de tre forventede stopportfiler |
| Udpakkede stopportdata | Byteidentiske med de genererede kilder |
| Dobbelt datagenerering | Byteidentisk |
| `level.bin` | 512 byte |
| `graphics.bin` | 80 byte |
| `audio.bin` | 153.632 byte og 32-byte-justeret |
| Udpakkede `main.dol` | Byteidentisk med kilden |
| Udpakkede `apploader.img` | Byteidentisk med skabelonen |
| Udpakkede `bi2.bin` | Byteidentisk med skabelonen |
| TMDsystemversion | IOS 53 |
| `common_key_index` | 0 |
| Title IDer | Konsistente på tværs af ticket, TMD og boot |
| Basiskontrol | Kun ticket, TMD og tilladte afledte felter ændret |

GitHub Actionskørsel `52788494489` på commit `6ebafe185d6dcbae6a1fdc7a86b9d0a88c06f66f` bestod værtstests, Docker-bygning og artefaktsammenligning for den aktuelle artefakt og det opdaterede destinationsscript. GitHub Actionskørsel `52773963136` på commit `4b632f7599ce2b8f177d5162ad71a89891313af1` bestod de tilsvarende kontroller for den foregående artefakt.

Den tidligere kørsel `52770979136` for checkpoint `0d5901f` fejlede, fordi de nye portable objektfiler ændrede det gamle `grafik`-link og dets hashes. Checkpoint `4b632f7` adskiller `stopport` som eget mål og bevarer de historiske filer uændrede. Den efterfølgende beståede kørsel kontrollerer netop denne adskillelse.

Destinationscriptets opdaterede standardkommando er kørt efter push mod den fastlåste raw-URL for commit `60da6b026b6b1521b4e3e50cc4e97275976c6731`. Download med `curl`, USB-kopiering og afsluttende SHA256-kontrol meldte `Stopportdestination: KLAR` og bekræftede WBFS SHA256 `83f3a4c88cf6def3e3614368ef48bc5933ad985483b12f5fe64d34738baba8d3`. Python-klienten `urllib` blev tidligere afvist af sandkassens forbindelse med `Remote end closed connection without response`; `curl` er derfor et eksplicit krav og ikke en skjult reservevej.

GitHub Actionskørsel `52782847408` på commit `a6d6ce7e2194974e7f3108b86a459b76f3dcacd7` bestod de fem destinationscripttests og artefaktsammenligningen for den daværende scriptversion med `OK` for alle fire filer.

De automatiske kontroller dokumenterer bygning og discformat, ikke korrekt gengivelse, lyd, controllertid eller kamera på Wii.

## Aktuel artefaktidentitet for stopporten

```text
e74c91cb550a58e1a1f30151dd762a27418678ddd0a72e53ecf419a9d3cd2689  stopport.dol
83f3a4c88cf6def3e3614368ef48bc5933ad985483b12f5fe64d34738baba8d3  stopport [GRFP02].wbfs
```

Artefaktcommit: `60da6b026b6b1521b4e3e50cc4e97275976c6731`.

WBFSfilen fylder 8 MiB som enkeltfil. DOLfilen fylder 385.632 byte. Begge filer er under FAT32s filstørrelsesgrænse.

## Destinationsresultat for stopporten

Der er endnu ikke registreret en kørsel af den aktuelle artefakt på den fysiske Wii. Stopporten er derfor ikke bestået. Den foregående artefakt har en registreret fejlobservation, som er dokumenteret nedenfor. Den nonstokastiske instans skal følge [STOPPORT.md](STOPPORT.md) og udfylde registreringsskabelonen dér samt arkivere alle syv resultatsider efter retest.

Særligt skal følgende restpunkter lukkes, før porten kan bestås:

- Tre reelle kolde starter med maksimum på højst 10.000 ms.
- 6.000 komplette S1-billeder med alle numeriske budgetter overholdt.
- Ni guidede controllerforløb og mindst tre inddataprøver pr. kanal.
- Objektive kameramålinger og en separat subjektiv vurdering af spilbarhed.
- Visuel og lydlig observation af den faktiske destinationskørsel.

### Registreret destinationsobservation for den foregående artefakt

Den foregående artefakt havde DOL SHA256 `383610aee3efa7b0a4d3470b7499a72a29e13d747cc0d1fff2c71f0ee575a837` og WBFS SHA256 `3d54025e6175be10673387a4940d46d09c25e912158fe51b3f18c1d14a44b502`. Følgende observationer blev registreret på den fysiske Wii:

- MS-tælleren fortsatte under controllertildelingen.
- Første controller viste `1/3`; anden controller viste `3/3`.
- PLUS gav ingen reaktion.
- Efterfølgende vist `FEJL - PROGRAMMET ER IKKE FROSSET`, `DI-INIT FEJLEDE: 0 FD -1` og `TRYK HOME FOR AT AFSLUTTE`.
- HOME returnerede til Homebrew Channel.

Diagnosen er todelt. Den gamle skærmtekst brugte `controller_mask` direkte som antal. Maske `1` er kanal 1 alene, maske `3` er kanal 1 og 2, og maske `7` er alle tre kanaler. PLUS behandles ikke, før masken er `7` og klarfasen er nået. Den nye artefakt viser derfor både faktisk antal og maske.

Libogc-kilden viser samtidig, at `DI_Init` returnerer `0` før `IOS_Open`, når `__di_check_ahbprot()` er `0`. Den observerede kombination `0 FD -1` betyder derfor, at `/dev/di` ikke blev åbnet på grund af manglende AHBPROT. Det er ikke dokumentation for en defekt WBFS eller FST. Retest skal starte WBFS som disc via USBLoader GX med AHBPROT og adgang til `/dev/di`, ikke som DOL fra Homebrew Channel. Ingen S1-måling eller load/release-måling blev gennemført, og stopporten er ikke bestået.

## Tekniske fund for stopporten

- Den faktiske WIT-genererede FST giver rod og øverste mappe samme navn-offset. Rodnavnet indgår ikke i stisøgningen. Den portable parser og den uafhængige Pythonvalidator er rettet og testet mod dette format.
- FST-filoffsets er partitionsrelative. Dolphin commit `eb282819b2cf1a1fe8dcfa58a36354a777b3c0d0` viser i `VolumeWii::PartitionOffsetToRawOffset`, at den åbnede partitions base lægges til ved decrypting reads. Den anvendte `DI_Read`-adressering med FSTens `offset >> 2` er derfor konsistent med IOS-kæden.
- Den fastlåste libogc-kilde commit `20d90e944b83c8991538e88b00b1e5f309428e85` viser, at `GX_Init` bruger `VIDEO_GetPreferredMode(NULL)`. Den tidligere diagnose konfigurerede `TVPal576IntDfScale` direkte. Stopporten gentager derfor pixelformat, feltmode, viewport, scissor og displaykopi eksplicit efter `GX_Init`. Dette er en kildebaseret hypotese til de tidligere billedfejl, ikke en destinationsbekræftet rodårsag.
- Disc-læseren bruger 32-byte-justerede buffere og offsets samt mellemlager for delvise blokke. `DI_Mount` kaldes ikke.
- WITs `files/`-mappe er roden for de reelle filer. `files/stopport/level.bin` svarer derfor til programmets FST-sti `stopport/level.bin`.

## Byggeomgivelse

Bygningen køres i det officielle og digestfastlåste image `devkitpro/devkitppc:20260127@sha256:f6e17cfed21368913d289d42b7ad1897ca4f699ca4e53ae4b4715cddadec2c7a`. Den anvendte oversætter er `powerpc-eabi-gcc (devkitPPC) 15.2.0`.

De ni devkitPropakker hentes midlertidigt fra `wii.leseratte10.de` via `scripts/pakkearkiv.tsv` med `GRAFIK_PACKAGE_ARCHIVE=1`. Alle pakker kontrolleres mod fastlåste SHA256værdier. WIT 3.05a r8638 og `composing-template.zip` hentes fra `wit.wiimm.de` med fastlåste kontrolsummer. Arkivløsningen skal fjernes, når en officiel forsyningsvej igen er mulig.

## Afvigelse fra konceptbasis

Validatoren `scripts/valider_artefakter.py` tillader afvigende værdier for ticketens afledte maskebyte ved `0x24c` og `0x24d`. Maskebytene afledes af ticketindholdet herunder title ID, som afviger med DiscID `GRFP02` fra konceptbasisens `KBPP01`.

De væsentlige kontroller bevares: Kun byte `0x1f1`, `0x24c` og `0x24d` må ændres, nøgleindekset skal gå fra 151 til 0, og title key skal være uændret.

## Historik for kubediagnosen

Følgende afsnit beskriver den tidligere kubediagnose og ikke den aktuelle stopportartefakt.

### Automatisk resultat for den diagnostiske artefakt

GitHub Actionskørsel `52644258252` på commit `be35549` gennemførte bygning og validering. Lokal bygning i den stokastiske symbolsyntetisators sandkasse gav byteidentiske artefakter. Den afsluttende sammenligning meldte `OK` for både DOL og WBFS.

| Kontrol | Resultat |
| --- | --- |
| DiscID og bootID | `GRFP01` |
| Disctitel | `grafik` |
| Region | `EUROPE` |
| WIT partitionsverifikation | `+OK` |
| WBFSmagi og sektorjustering | 512 byte |
| DOLafsnit | To gyldige afsnit |
| DOLstartpunkt | `0x80003f00` |
| Udpakkede `main.dol` | Byteidentisk med kilden |
| Udpakkede `apploader.img` | Byteidentisk med skabelonen |
| Udpakkede `bi2.bin` | Byteidentisk med skabelonen |
| TMDsystemversion | IOS 53 |
| `common_key_index` | 0 |
| Title IDer | Konsistente på tværs af ticket, TMD og boot |
| DATAoffset | `0xf800000` |
| Basiskontrol | Kun ticket, TMD og tilladte afledte felter ændret |

### Artefaktidentitet for den diagnostiske artefakt

```text
8dfb9c6aade6d8635c2ce78cbd9d98798f47d85338c4f86f7a5e62c008167d82  grafik.dol
5a8f1c3414433e4a32580fd236fe7fd7be3c3f56bf88fce95c063a17189c43d9  grafik [GRFP01].wbfs
```

WBFSfilen fyldte 6 MiB som enkeltfil.

### Første teksturerede version

SHA256 for DOL `d4c8be173fa047a889121106dc8e855c8973c95f3da40395c0b49d09849f69bd` blev startet via USBLoader GX. Resultatet var lodrette lilla og mørkegrønne striber med en vandret forskydning samt en frosset Wii.

### Anden teksturerede version

SHA256 for DOL `844db2bd25d1c464c5f466c3b6e647736204e17b5fd39ed436d66d9e3e6b6a08` viste tekstfasen korrekt. Efter tekstfasen viste destinationsmaskinellen et blåt geometrisk mønster med store blokke og lodrette striber. Det medfølgende billede havde filnavnet `_DSF7342.JPG` i den første fremsendelse og `_DSF7345.JPG` i den korrigerede fremsendelse. Det korrigerede billede er det gældende observationsgrundlag.

Resultatet beviser ikke en bestemt rodårsag. Det viser heller ikke, at den efterfølgende diagnostiske version er rettet på destinationsmaskinellen.

### Diagnostisk version med to kuber

SHA256 for DOL `8dfb9c6aade6d8635c2ce78cbd9d98798f47d85338c4f86f7a5e62c008167d82` er bygget og automatisk valideret. Destinationsresultatet er endnu ikke registreret.

Programmet udskrev `fbWidth`, `efbHeight`, `xfbHeight`, `viWidth`, `viHeight`, `xfbMode`, `aa`, `field_rendering` og `yscale`. Efter en forsinkelse på 200 VSync skulle gengivelsen vise en grøn fjern kube til højre og en rød nær kube til venstre på mørkeblå baggrund. Den røde kube skulle delvist skjule den grønne i overlapfeltet.

### Rettet teknisk diagnose for kubediagnosen

Den tidligere dokumentation hævdede fejlagtigt, at `GX_Color3f32` afsendte tre floatværdier på 12 byte. Den faktiske inlinefunktion i den anvendte headerfil fra libogc konverterer hvert argument til U8 og afsender tre byte gennem `wgPipe->U8`.

| Funktion | Faktisk afsendelse | Anvendt format i kubediagnosen |
| --- | --- | --- |
| `GX_Position3f32` | Tre F32værdier, 12 byte | `GX_POS_XYZ`, `GX_F32` |
| `GX_Color3f32` | Tre U8værdier, 3 byte | `GX_CLR_RGB`, `GX_RGBA8` |
| `GX_TexCoord2f32` | To F32værdier, 8 byte | `GX_TEX_ST`, `GX_F32` |

Kubediagnosen brugte `GX_PASSCLR`, `GX_COLOR0A0` og vertexfarver uden teksturer. `GX_SetCopyFilter` blev kaldt med `rmode->aa`, `rmode->sample_pattern`, `GX_TRUE` og `rmode->vfilter`.

Tidligere ændringer omfattede fjernelse af vertexfarver, flisebaseret teksturkonvertering og ændringer af displaykopiens opsætning. Ingen af disse ændringer er dokumenteret som en isoleret og destinationsbekræftet rettelse.

### Kubediagnosens forhold til strategien

Den tidligere prototype dækkede ikke kravene til maskinellets og kameraets stopport:

- Kun HOME blev aflæst; tre controllere med tildeling, afbrydelse og genforbindelse var ikke testet.
- To enkle kuber var ikke repræsentativ grafik med figurer, fjender og effekter.
- Fast perspektiv var ikke en gruppekameratest i realistisk banegeometri.
- Indlæsning og frigivelse af baner, lyd og filadgang var ikke implementeret.
- MEM1, MEM2, billedtid, indlæsningstid og objekttal blev ikke målt.

Den aktuelle status for stopporten står øverst i dette dokument. Prototype A, samarbejdsudvidelsen, prototype B og indholdsudvidelsen må ikke registreres som påbegyndte eller beståede på grundlag af automatiske byggeresultater.
