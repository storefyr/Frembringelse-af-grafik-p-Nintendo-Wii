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
176db28ff8d0d8cb5467f3082f5e7cf7277c050994c528bea511aed5503bbc87  stopport.dol
aa014d46c969e9e9f95faae71286cfe4d69122d0eb53fc0f794804acb1c14173  stopport [GRFP02].wbfs
d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b  GRFP02.png
```

Artefaktcommit for DOL og WBFS: `9ee153822a18717be96ff618784d127fbd582606`.
Covercommit: `93cfdf589ace4777c9564ac2eaf2fcf560985478`.

To på hinanden følgende lokale bygninger gav byteidentiske artefakter med værtstests, PPC-kompilering, dobbelt datagenerering, FST-validering, WIT-verifikation og artefaktkontrol. Standardartefakten er en ren måleversion uden diagnostiske frame-markører. Den separat byggede diagnostiske DOL har SHA256 `9e81c2025604acc81075c658d582dbc5379a0a319bed8f4bc4a8ab66a8b749ad`. Controllerresponser måles gennem WPADs radiotilstande uden den gamle operatørmarkering. Den aktuelle artefakt har intet destinationsresultat. Den foregående diagnostiske artefakt gennemførte `6000/6000` S1-billeder og `9/9` controllerforløb med beståede billed-, hukommelses-, objekt- og objektive kameramålinger, men controllertildelingen tog `14649 MS`. Dens responstider inkluderede ventetid før A og er ikke gyldige fysiske responstmålinger. Stopporten er ikke bestået.

Den aktuelle version bevarer det gruppefølgende kamera i fast høj vinkel fra `program/source/camera.c` og registrerer controllertildelingen, før GX-initialiseringen begynder. `WPAD_Init()` kaldes efter det uændrede `boot_start` og før `VIDEO_Init()`. Den foregående artefakt med denne startrækkefølge blev installeret på det fysiske USB-lager; fire modtagne resultatsider viste timeout ved `2010 MS` og kanaltider efter grænsen. Den aktuelle version fryser `assignment_mask` ved både klar tildeling og timeout, viser den fastlagte maske på resultatside 5 og markerer, at kanaltider kan ligge efter timeout. Det retter den misvisende præsentation, men ikke start- eller inputarkitekturen. RGB8-rettelsen er bevaret, og standardbygget udelader diagnostiske markører. Den aktuelle maskefiksering har intet destinationsresultat. Observationerne er registreret i [VALIDERING.md](VALIDERING.md).

## Cover til USB Loader GX

`artefakter/GRFP02.png` er et originalt 160×224 RGBbillede fremstillet deterministisk fra banens egne data med `scripts/pak_stopport_cover.py`. Det ligger uden for WBFSfilen og installeres i loaderens eksisterende 2Dcovermappe med `--cover-mappe`. Loaderens aktive sti er bekræftet som `usb1:/apps/usbloader_gx/images/2D/`, og DiscID er `GRFP02`. Coveret vises korrekt i listevisning og carouselvisning (`_DSF7410.JPG` og `_DSF7411.JPG`), mens gittervisningen `_DSF7413.JPG` stadig viser pladsholderen. Kildegennemgangen har lokaliseret en mulig tabt opvågning i den fælles asynkrone billedkø: genoptagelse kan komme før suspendering og derfor gå tabt. Den deterministiske værtsmodel i `tests/test_loader_queue_model.py` består, men er ikke et bevis på den fysiske Wii. Coverfilen ændres ikke; en senere kontrol kræver en konkret loaderrettelse. Destinationsscriptet gætter ikke mappen og overskriver ikke et afvigende cover.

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
| `fb10a21b...` | Komplet kørsel med `6000/6000` billeder og `9/9` controllerforløb. Billed-, hukommelses-, objekt- og objektive kamerabudgetter bestået; tildeling `14649 MS` ikke bestået. Responstiderne inkluderede operatørventetid og er metodeugyldige. |
| `00e546c9...` | Diagnostisk radiotilstandsartefakt med separate WPAD-/kanaltider. Bygning, værtstests, sanitizere og to byteidentiske bygninger bestået; destinationsresultat afventer. |
| `01312697...` | Ren standardartefakt uden diagnostiske frame-markører og diagnostiske IOS-framepræsentationer. To fulde bygninger er byteidentiske; diagnostikvarianten bevares via `GRAFIK_DIAGNOSTIC=1`. Destinationsresultat afventer. |
| `f996c0c4...` | Ren artefakt med straksafbrydelse ved controllertildeling. Raw-download og destinationsscript var verificeret; intet fysisk destinationsresultat. |
| `6904e9ea...` | Installeret artefakt med tidlig WPAD. Fire modtagne sider viste timeout ved `2010 MS`; WPAD var klar efter `230–250 MS`, men kanaltider overskred grænsen. Den levende maske kunne vises efter timeout. |
| `176db28f...` | Fryser `assignment_mask` ved tildeling og timeout og markerer sene kanaltider. Lokale tests, sanitizere og to byteidentiske bygninger bestået; destinationsresultat afventer. |

Det oprindelige delmål med to procedurelt teksturerede kuber er ikke dokumenteret som bestået på destinationsmaskinellen. Den tidligere tekniske diagnose og billedhistorik er bevaret i [VALIDERING.md](VALIDERING.md).

## Næste port

Trin 1 er fastlagt i [KONTRAKT.md](KONTRAKT.md) med systemopdeling, prototyperne Reaktorvagt og Trykkammer, genbrugstest, Belastning S1 og numeriske budgetter.

Destinationsarbejdet er parkeret, og den nonstokastiske instans har valgt `Uafklaret — pause` for målestarten. Der gennemføres ingen nye målinger eller manuelle tests, før det er afklaret, om de 2 sekunder skal regnes fra loaderens START eller fra `main()`. Regressionstesten bevarer det nuværende målepunkt uden at godkende det som kontraktens endelige startpunkt. Først når alle objektive målinger, tre kolde starter og den subjektive kameravurdering senere er registreret som beståede, kan stopporten lukkes og prototype A åbnes.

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
