# Validering af grafikprogrammet

## Aktuelt automatisk resultat

GitHub Actionskørsel `52644258252` på commit `be35549` gennemførte bygning og validering. Lokal bygning i den stokastiske symbolsyntetisators sandkasse gav byteidentiske artefakter. Den afsluttende sammenligning meldte `OK` for både DOL og WBFS.

Følgende kontroller er bestået for den aktuelle artefakt:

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

Kompilering med `-Wall -Wextra -Werror` er bestået. De automatiske kontroller dokumenterer bygning og diskformat, ikke korrekt gengivelse på Wii.

## Aktuel artefaktidentitet

```text
8dfb9c6aade6d8635c2ce78cbd9d98798f47d85338c4f86f7a5e62c008167d82  grafik.dol
5a8f1c3414433e4a32580fd236fe7fd7be3c3f56bf88fce95c063a17189c43d9  grafik [GRFP01].wbfs
```

WBFSfilen fylder 6 MiB som enkeltfil og skal ikke opdeles ved FAT32.

## Byggeomgivelse

Bygningen køres i det officielle og digestfastlåste image `devkitpro/devkitppc:20260127@sha256:f6e17cfed21368913d289d42b7ad1897ca4f699ca4e53ae4b4715cddadec2c7a`. Den anvendte oversætter er `powerpc-eabi-gcc (devkitPPC) 15.2.0`.

De ni devkitPropakker hentes midlertidigt fra `wii.leseratte10.de` via `scripts/pakkearkiv.tsv` med `GRAFIK_PACKAGE_ARCHIVE=1`. Alle pakker kontrolleres mod fastlåste SHA256værdier. WIT 3.05a r8638 og `composing-template.zip` hentes fra `wit.wiimm.de` med fastlåste kontrolsummer. Arkivløsningen skal fjernes, når en officiel forsyningsvej igen er mulig.

## Afvigelse fra konceptbasis

Validatoren `scripts/valider_artefakter.py` tillader afvigende værdier for ticketens afledte maskebyte ved `0x24c` og `0x24d`. Maskebytene afledes af ticketindholdet herunder title ID, som afviger med DiscID `GRFP01` fra konceptbasisens `KBPP01`.

De væsentlige kontroller bevares: Kun byte `0x1f1`, `0x24c` og `0x24d` må ændres, nøgleindekset skal gå fra `151` til `0`, og title key skal være uændret.

## Destinationsprøver

### Første teksturerede version

SHA256 for DOL `d4c8be173fa047a889121106dc8e855c8973c95f3da40395c0b49d09849f69bd` blev startet via USBLoader GX. Resultatet var lodrette lilla og mørkegrønne striber med en vandret forskydning samt en frosset Wii.

### Anden teksturerede version

SHA256 for DOL `844db2bd25d1c464c5f466c3b6e647736204e17b5fd39ed436d66d9e3e6b6a08` viste tekstfasen korrekt. Efter tekstfasen viste destinationsmaskinellen et blåt geometrisk mønster med store blokke og lodrette striber. Det medfølgende billede har filnavnet `_DSF7342.JPG` i den første fremsendelse og `_DSF7345.JPG` i den korrigerede fremsendelse; det korrigerede billede er det gældende observationsgrundlag.

Resultatet beviser ikke en bestemt rodårsag. Det viser heller ikke, at den efterfølgende diagnostiske version er rettet på destinationsmaskinellen.

### Aktuel diagnostisk version

SHA256 for DOL `8dfb9c6aade6d8635c2ce78cbd9d98798f47d85338c4f86f7a5e62c008167d82` er bygget og automatisk valideret. Destinationsresultatet er endnu ikke registreret.

Programmet udskriver `fbWidth`, `efbHeight`, `xfbHeight`, `viWidth`, `viHeight`, `xfbMode`, `aa`, `field_rendering` og `yscale`. Efter en forsinkelse på 200 VSync skulle gengivelsen vise en grøn fjern kube til højre og en rød nær kube til venstre på mørkeblå baggrund. Den røde kube skal delvist skjule den grønne i overlapfeltet.

## Rettet teknisk diagnose

Den tidligere dokumentation hævdede fejlagtigt, at `GX_Color3f32` afsendte tre floatværdier på 12 byte. Den faktiske inlinefunktion i den anvendte headerfil fra libogc konverterer hvert argument til U8 og afsender tre byte gennem `wgPipe->U8`.

Følgende sammenhæng er verificeret direkte i headerne:

| Funktion | Faktisk afsendelse | Anvendt format i aktuelle kilde |
| --- | --- | --- |
| `GX_Position3f32` | Tre F32værdier, 12 byte | `GX_POS_XYZ`, `GX_F32` |
| `GX_Color3f32` | Tre U8værdier, 3 byte | `GX_CLR_RGB`, `GX_RGBA8` |
| `GX_TexCoord2f32` | To F32værdier, 8 byte | `GX_TEX_ST`, `GX_F32` |

Den aktuelle kilde bruger `GX_PASSCLR`, `GX_COLOR0A0` og vertexfarver uden teksturer. `GX_SetCopyFilter` kaldes med `rmode->aa`, `rmode->sample_pattern`, `GX_TRUE` og `rmode->vfilter`.

Tidligere ændringer omfattede fjernelse af vertexfarver, flisebaseret teksturkonvertering og ændringer af displaykopiens opsætning. Ingen af disse ændringer er dokumenteret som en isoleret og destinationsbekræftet rettelse. Den aktuelle test er derfor diagnostisk og ikke et lukket fejlspor.

## Forhold til den reviderede strategi

[STRATEGI.md](STRATEGI.md) er det gældende arbejdsgrundlag. Den aktuelle prototype dækker ikke kravene til maskinellets og kameraets stopport:

- Kun HOME aflæses; tre controllere med tildeling, afbrydelse og genforbindelse er ikke testet.
- To enkle kuber er ikke repræsentativ grafik med figurer, fjender og effekter.
- Fast perspektiv er ikke en gruppekameratest i realistisk banegeometri.
- Indlæsning og frigivelse af baner, lyd og filadgang er ikke implementeret.
- MEM1, MEM2, billedtid, indlæsningstid og objekttal er ikke målt.

Stopporten er derfor ikke bestået. Prototype A, samarbejdsudvidelsen, prototype B og indholdsudvidelsen må ikke registreres som påbegyndte eller beståede på grundlag af de automatiske byggeresultater.
