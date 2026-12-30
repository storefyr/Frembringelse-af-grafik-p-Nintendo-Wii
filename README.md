# Frembringelse af grafik på Nintendo Wii

## Formål

Depotet følger den reviderede strategi i [STRATEGI.md](STRATEGI.md) og den foreløbige kontrakt i [KONTRAKT.md](KONTRAKT.md). Det langsigtede mål er en original motor til actioneventyr i tredjeperson på Wii med op til tre lokale spillere, ét fælles kamera og ét visningsområde.

Den aktuelle kode er den minimale, belastede test for maskinellets og kameraets stopport. Den er ikke prototype A og ikke et bevis for, at stopporten er bestået.

Programmet bygger på den bekræftede startkæde fra [Voxelibre-p-Nintendo-Wii](https://github.com/storefyr/Voxelibre-p-Nintendo-Wii) med IOS 53 og `common_key_index = 0`.

## Aktuel status

Stopportprogrammet indeholder:

- Tre WPAD-kanaler med tildeling, afbrydelsesdetektering og genforbindelse.
- En original bane med tre spillerfigurer, 12 fjender, 32 projektiler og 256 partikler.
- 16 samtidige ASND-stemmer med deterministisk genereret original lyd.
- Et fælles kamera med frustum-, okklusions- og geometrikontrol.
- Bootheader og FST læses direkte fra partitionen gennem `IOS_Open` og `IOS_Ioctl`, hvorefter banens filer findes via FST.
- Ti indlæsnings- og frigivelsescykler samt en test af en manglende fil.
- 6.000 målte S1-billeder og syv resultatsider.

Den præcise betjening, målemetoderne og begrænsningerne står i [STOPPORT.md](STOPPORT.md). Tre kolde starter og den subjektive kameravurdering kræver fortsat registrering på den fysiske Wii. USB-forberedelsen automatiseres med ét script: `python3 scripts/stopport_destination.py forbered --usb-sti "/sti/til/USB"`.

Aktuelle artefakter:

```text
fb10a21bea2e190dd3c59e75a70d779372f9cbf232eb0410dbd64e959dcbc0be  stopport.dol
e1127d2f20288ca4ca4c8ed2bfd972a7d204d5872bce01fd5a853fa7e24b560b  stopport [GRFP02].wbfs
d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b  GRFP02.png
```

Artefaktcommit for DOL og WBFS: `461a29a3944bb3c9d672c7ca11384a26dd665b6c`.
Covercommit: `93cfdf589ace4777c9564ac2eaf2fcf560985478`.

To på hinanden følgende lokale bygninger gav byteidentiske artefakter med værtstests, PPC-kompilering, dobbelt datagenerering, FST-validering, WIT-verifikation og artefaktkontrol. Den nyeste artefakt registrerer controllertildelingen før GX-initialiseringen og viser separate VIDEO-, WPAD- og GX-tider. Det første Wii-forsøg blev afbrudt ved `7/9`, da POWER på fjernbetjeningen slukkede konsollen. Et gyldigt komplet resultat afventer. Den foregående kameraartefakt blev afbrudt ved `1873/6000` og målte `100,00 %` synlighed, `0 MS` okklusion og `0 MS` inde i geometri, men `3769 MS` controllertildeling. Alle syv resultatsider er arkiveret. Stopporten er ikke bestået.

Den aktuelle version bevarer det gruppefølgende kamera i fast høj vinkel fra `program/source/camera.c` og registrerer controllertildelingen, før GX-initialiseringen begynder. RGB8-rettelsen og de diagnostiske markører er bevaret. Markørerne påvirker indlæsningstiderne, så artefakten må ikke bruges til at bestå tidsbudgetterne. Observationerne er registreret i [VALIDERING.md](VALIDERING.md).

## Cover til USB Loader GX

`artefakter/GRFP02.png` er et originalt 160×224 RGB-cover fremstillet deterministisk fra banens egne data med `scripts/pak_stopport_cover.py`. Det ligger uden for WBFS-filen og installeres i loaderens eksisterende 2D-covermappe med `--cover-mappe`. Filen er bekræftet på USB-lageret med korrekt SHA256, men `_DSF7389.JPG` viser stadig loaderens pladsholderikon. Den faktiske `covers2d_path` og DiscID skal derfor kontrolleres. Destinationsscriptet gætter ikke mappen og overskriver ikke et afvigende cover.

## Destinationshistorik

| SHA256 for DOL | Registreret resultat |
| --- | --- |
| `d4c8be17...` | Lodrette lilla og mørkegrønne striber samt frosset Wii. |
| `844db2bd...` | Tekstfasen vist korrekt; derefter et blåt geometrisk mønster med blokke og lodrette striber. |
| `8dfb9c6a...` | Den tidligere kubediagnosen er bygget, men destinationsresultatet er ikke registreret. |
| `383610ae...` | DI-init fejlede med `0 FD -1`; controllermasken blev vist som antal, og PLUS nåede ikke klarfasen. |
| `e74c91cb...` | Rettet controllervisning, men `DI_INIT FEJLEDE: 0 FD -1` gentoges på Wii. |
| `57a1d031...` | Direkte IOS-åbning lykkedes, og controllertallet var korrekt, men low-memory-FST gav `FST PARSING FEJLEDE`. |
| `cdbbbc6a...` | Wii frøs ved tredje controller under den direkte bootheader-FST-version; præcist IOS-trin blev ikke registreret. |
| `3c2b46fb...` | Nåede sidste lydblok `00084000 22560`; derefter blev HOME, FST-parserfejl og ny frysning observeret i en ikke fuldt afklaret rækkefølge. |
| `0235b394...` | Vedvarende `FIL READ stopport/audio.bin` og sidste `DI READ 00084000 22560: 0 MS`; det præcise stopsted var ikke synligt. |
| `10466682...` | Nåede `FIL OK stopport/audio.bin` og `GRAFIK START`; Wii frøs i gengivelsen efter gennemført indlæsning, ASND, simulation og kamera. |
| `5ffd0729...` | S1 blev afbrudt ved `4920/6000`. Delmålinger for billedtid, hukommelse, objekter og inddata holdt grænserne. Kameraet og controllertildelingen overskred deres grænser; alle syv resultatsider er arkiveret. |
| `2102371e...` | Delvis Wii-kørsel afbrudt ved `1873/6000`. Kameraet målte `100,00 %` synlighed og `0 MS` okklusion/geometri; controllertildelingen var `3769 MS`. |
| `fb10a21b...` | Controllertildeling flyttet før GX-initialisering med separate init-tider. Første Wii-forsøg afbrudt ved `7/9`, da POWER slukkede konsollen. |

Det oprindelige delmål med to procedurelt teksturerede kuber er ikke dokumenteret som bestået på destinationsmaskinellen. Den tidligere tekniske diagnose og billedhistorik er bevaret i [VALIDERING.md](VALIDERING.md).

## Næste port

Trin 1 er fastlagt i [KONTRAKT.md](KONTRAKT.md) med systemopdeling, prototyperne Reaktorvagt og Trykkammer, genbrugstest, Belastning S1 og numeriske budgetter.

Den aktuelle artefakt skal nu køres på den fysiske Wii efter [STOPPORT.md](STOPPORT.md). Først når alle objektive målinger, tre kolde starter og den subjektive kameravurdering er registreret som beståede, kan stopporten lukkes og prototype A åbnes.

En overskridelse skal registreres som ikke bestået. Budgetter må ikke hæves uden en separat, begrundet kontraktændring.

## Bygning og validering

Workflowen [.github/workflows/byg.yml](.github/workflows/byg.yml) kører ved PRændringer, push til `main` og manuel start. Først køres de portable værtstests, derefter bygges alle artefakter i det digestfastlåste `devkitpro/devkitppc:20260127`-image.

Workflowen sætter midlertidigt `GRAFIK_PACKAGE_ARCHIVE=1`, så devkitPropakker hentes fra de verificerede adresser i `scripts/pakkearkiv.tsv` på `wii.leseratte10.de`. Alle filer kontrolleres mod de oprindelige SHA256krav. Tredjepartsarkivet er en midlertidig løsning, som skal fjernes, når en officiel forsyningsvej igen er mulig.

Resultater:

- `artefakter/stopport.dol`
- `artefakter/stopport [GRFP02].wbfs`
- `artefakter/GRFP02.png`
- `artefakter/SHA256SUMS`

De tidligere `grafik`-artefakter bevares og medtages i kontrolsummerne som diagnostisk historik.

## Realiseret kæde

1. `scripts/test_stopport.py` kompilerer de portable FST- og dataparsere med strenge C99-advarsler og afprøver gyldige samt korrupte data.
2. `scripts/pak_stopport_data.py` genererer `level.bin`, `graphics.bin` og `audio.bin` to gange fra de redigerbare tekstkilder med byteidentisk resultat.
3. `scripts/pak_stopport_cover.py` genererer `GRFP02.png` to gange fra bane- og grafikdata med byteidentisk resultat.
4. `program/source/main.c`, `fst.c` og `data.c` kompileres med devkitPPC og libogc 3.0.4 under `-Wall -Wextra -Werror`.
5. `elf2dol` frembringer `stopport.dol`.
6. DOLfilen lægges som `sys/main.dol`, og de tre datafiler lægges under `files/stopport/` i den åbne diskskabelon fra HackMii.
7. WIT genererer FST, ændrer DiscID til `GRFP02`, titel til `stopport` og region til `EUROPE`, og verificerer partitionen.
8. TMDsystemversion ændres fra IOS 21 til IOS 53, og `common_key_index` ændres fra 151 til 0.
9. `scripts/valider_stopport_fst.py` kontrollerer bootmetadata, den faktisk udpakkede FST og byteidentiteten for alle tre datafiler.
10. `scripts/valider_artefakter.py` kontrollerer DOLafsnit, startpunkt, discmetadata, IOS, nøgleindeks og de tilladte metadataændringer.

Kilder og licenser for den medfølgende apploader og HackMii ISO er beskrevet i [tredjepart/KILDE.md](tredjepart/KILDE.md). De faktiske valideringsresultater findes i [VALIDERING.md](VALIDERING.md).
