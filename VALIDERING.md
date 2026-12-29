# Validering af grafikprogrammet

## Automatisk resultat

GitHub Actionskørsel `52639257245` på commit `97cd6cb` gennemførte den fulde bygning den `2026-12-29T23:43:44Z`. Lokal bygning i den stokastiske symbolsyntetisators sandkasse gav byteidentiske resultater.

Følgende kontroller er bestået:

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

Kompilering med `-Wall -Wextra -Werror` er bestået.

## Artefaktidentitet

```text
d4c8be173fa047a889121106dc8e855c8973c95f3da40395c0b49d09849f69bd  grafik.dol
2a8d88eb4b2756ad5fcfa09235e3830ce59b7b47ceca8974971be74abc2aed42  grafik [GRFP01].wbfs
```

WBFSfilen fylder 6 MiB som enkeltfil og skal ikke opdeles ved FAT32.

## Byggeomgivelse

Bygningen køres i det officielle og digestfastlåste image `devkitpro/devkitppc:20260127@sha256:f6e17cfed21368913d289d42b7ad1897ca4f699ca4e53ae4b4715cddadec2c7a`. Den anvendte oversætter er `powerpc-eabi-gcc (devkitPPC) 15.2.0`.

De ni devkitPropakker hentes midlertidigt fra `wii.leseratte10.de` via `scripts/pakkearkiv.tsv` med `GRAFIK_PACKAGE_ARCHIVE=1`. Alle pakker kontrolleres mod fastlåste SHA256værdier. WIT 3.05a r8638 og `composing-template.zip` hentes fra `wit.wiimm.de` med fastlåste kontrolsummer. Arkivløsningen skal fjernes, når en officiel forsyningsvej igen er mulig.

## Afvigelser fra konceptbasis

Validatoren `scripts/valider_artefakter.py` er tilpasset på ét punkt i forhold til konceptbasis: Kontrollen af ticketens afledte maskebyte ved `0x24c` og `0x24d` er lempet fra faste værdier til at tillade enhver værdi. Årsagen er, at maskebytene afledes af ticketindholdet herunder title ID, som afviger med DiscID `GRFP01` fra konceptbasisens `KBPP01`. De væsentlige kontroller bevares: Kun byte `0x1f1`, `0x24c` og `0x24d` må ændres, nøgleindekset skal gå fra `151` til `0`, og title key skal være uændret.

## Gengivelsesmilepæl

Programmet er kompileret og pakket som WBFS med den bekræftede startkæde fra konceptbasis (IOS 53, `common_key_index = 0`, egen apploader og egen BI2). Den faktiske gengivelse på destinationsmaskinellen afventer afprøvning af den nonstokastiske instans.

Det forventede syn på skærmen er:

- Baggrund: Mørkeblå (`RGB 20, 20, 40`).
- Fjerneste kube: Placeret til højre og længst væk, med blågrøn diagonal gradient.
- Nærmeste kube: Placeret til venstre og tættest på, med rødt og hvidt ternet mønster.
- Overlapfelt: Den nærmeste kube skjuler den fjerneste på grund af dybdetest med `GX_LEQUAL`.
- Perspektiv: Fast 60 graders synsfelt, kamera i origo rettet langs −Zaksen.
