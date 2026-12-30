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
3c2b46fb33bb16a1104beb1e40f7200edd0764aef0666538a90a5786f1fe25d8  stopport.dol
34ed18b508de442465b59ea44629f85bd64563173fba8557b08275620c7ce35e  stopport [GRFP02].wbfs
```

Artefaktcommit: `6418bee6941ebbc2ba6bf3ac46853fa7aabd94f5`.

To på hinanden følgende lokale bygninger gav byteidentiske artefakter med værtstests, PPC-kompilering, dobbelt datagenerering, FST-validering, WIT-verifikation og artefaktkontrol. Destinationsresultatet for netop denne artefakt er endnu ikke registreret. Den foregående bootheaderversion frøs ved tilkobling af tredje controller uden en fejllinje. Den aktuelle diagnostiske version bruger asynkrone IOS-kald med trin, offset, ventetid og en timeout på 5.000 ms for at lokalisere stoppet. Det er ikke en destinationsbekræftet frysningsrettelse. Observationerne er registreret i [VALIDERING.md](VALIDERING.md).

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
| `3c2b46fb...` | Asynkrone IOS-kald med trinmarkører og timeout afventer destinationsresultat. |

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
- `artefakter/SHA256SUMS`

De tidligere `grafik`-artefakter bevares og medtages i kontrolsummerne som diagnostisk historik.

## Realiseret kæde

1. `scripts/test_stopport.py` kompilerer de portable FST- og dataparsere med strenge C99-advarsler og afprøver gyldige samt korrupte data.
2. `scripts/pak_stopport_data.py` genererer `level.bin`, `graphics.bin` og `audio.bin` to gange fra de redigerbare tekstkilder med byteidentisk resultat.
3. `program/source/main.c`, `fst.c` og `data.c` kompileres med devkitPPC og libogc 3.0.4 under `-Wall -Wextra -Werror`.
4. `elf2dol` frembringer `stopport.dol`.
5. DOLfilen lægges som `sys/main.dol`, og de tre datafiler lægges under `files/stopport/` i den åbne diskskabelon fra HackMii.
6. WIT genererer FST, ændrer DiscID til `GRFP02`, titel til `stopport` og region til `EUROPE`, og verificerer partitionen.
7. TMDsystemversion ændres fra IOS 21 til IOS 53, og `common_key_index` ændres fra 151 til 0.
8. `scripts/valider_stopport_fst.py` kontrollerer bootmetadata, den faktisk udpakkede FST og byteidentiteten for alle tre datafiler.
9. `scripts/valider_artefakter.py` kontrollerer DOLafsnit, startpunkt, discmetadata, IOS, nøgleindeks og de tilladte metadataændringer.

Kilder og licenser for den medfølgende apploader og HackMii ISO er beskrevet i [tredjepart/KILDE.md](tredjepart/KILDE.md). De faktiske valideringsresultater findes i [VALIDERING.md](VALIDERING.md).
