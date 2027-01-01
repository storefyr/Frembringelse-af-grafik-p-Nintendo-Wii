# Frembringelse af grafik på Nintendo Wii

## Formål

Depotet følger den reviderede strategi i [STRATEGI.md](STRATEGI.md) og den foreløbige kontrakt i [KONTRAKT.md](KONTRAKT.md). Det langsigtede mål er en original motor til actioneventyr i tredjeperson på Wii med op til tre lokale spillere, ét fælles kamera og ét visningsområde.

Den aktuelle stopportkode er den minimale, belastede test for maskinellets og kameraets stopport. Den samlede stopportvurdering dokumenteres separat i [VALIDERING.md](VALIDERING.md). Prototype A Reaktorvagt bygges i et separat spor med en portabel kerne under `motor/` og spilmodul under `reaktorvagt/`; stopportkilden og dens artefakt ændres ikke af dette spor.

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

Den præcise betjening, målemetoderne og begrænsningerne står i [STOPPORT.md](STOPPORT.md). De tre kolde starter er registreret og bestået. Modtagne resultater og deres artefakttilhør er registreret i [VALIDERING.md](VALIDERING.md) og skal ikke sendes igen. Den nonstokastiske instans har rapporteret et fuldt forløb med 6.000 S1billeder og 9/9 controllerforløb samt positive vurderinger af kamera og fjernbetjeninger. De syv komplette resultatsider matcher imidlertid det historiske tosekundersformat og ikke det aktuelle maskeformat. Det gennemgåede materiale indeholder derfor ikke en entydigt artefakttilknyttet numerisk slutoversigt for den aktuelle WBFS. Rapporterne bevares med dette forbehold og omregnes ikke til målinger. Den nonstokastiske instans har senere besluttet, at alle tidligere beståede målinger er gældende. Stopporten er derfor bestået efter kravmatrixen i [VALIDERING.md](VALIDERING.md), og prototype A er åbnet. Det tidligere bestilte forløb er trukket tilbage. USB-forberedelsen automatiseres med ét script: `python3 scripts/stopport_destination.py forbered --usb-sti "/sti/til/USB"`.

Aktuelle artefakter:

```text
f3a00f4bd2d10fdad4882215574488eef7dcfd428300d29df2ed9739509cb935  stopport.dol
93129bce36e1a5ed405d30ad7fe13fc8a6cdd4d119bfc3de1b976c1ae2c34bcd  stopport [GRFP02].wbfs
d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b  GRFP02.png
```

Artefaktcommit for DOL og WBFS: `230041794e5929ab8c8b67ff6a7c924292f29d07`.
Covercommit: `93cfdf589ace4777c9564ac2eaf2fcf560985478`.

To på hinanden følgende standardbygninger gav byteidentiske artefakter. Det separate diagnostiske byg har DOL SHA256 `be7b6c566fd1498cd1ae585c71b1f290a927b51d06f1cbf0e6ae8057be379e5c`; standardartefakten blev derefter genbygget byteidentisk. Værtstests, sanitizere, PPC-kompilering, FST-validering, WIT-verifikation og artefaktkontrol er bestået. Den aktuelle artefakt har tre kolde starter på `1178 MS`, `218 MS` og `218 MS` samt tildeling på `9070 MS`. Koldstartgrænsen er bestået med maksimum `1178 MS`. Den efterfølgende genbrugsbeslutning og kravmatrixen i [VALIDERING.md](VALIDERING.md) er det gældende grundlag for den lukkede stopport.

Den nonstokastiske instans har ladet de tidligere tosekundersgrænser for indledende controllertildeling og genforbindelse bortfalde. Tiderne registreres fortsat fra `main()` og vises uden numerisk beståelsesgrænse. Programmet venter på kanalmaske `7` uden timeout, og HOME kan afbryde ventetiden manuelt. Den nonstokastiske instans har rapporteret ni gennemførte controllerforløb og positive subjektive vurderinger. De tilhørende numeriske afbrydelsestider er ikke transskriberet, men den senere beslutning accepterer det rapporterede grundlag. De tidligere målinger og deres daværende vurderinger bevares som historik i [VALIDERING.md](VALIDERING.md), mens modtagne bilag og rapporter er registreret øverst samme sted. Stopporten er lukket efter den udtrykkelige genbrugsbeslutning. De historiske råværdier og deres oprindelige begrænsninger bevares i [VALIDERING.md](VALIDERING.md).

## Reaktorvagt under opbygning

Prototypecheckpoint’et indeholder faste simuleringsskridt med højest to indhentningsskridt, interpolation, kollision, spillerbevægelse, nærkamp med frontsektor og siglinje, helbred, cachede fjendenavigation, kontrolpunkt med siglinje, genstart samt sejr- og tabtilstande. Sejr og tab fryser klokken og angrebstimeren, og den døde fjende udelades fra HUD og GX-vertexstrømmen. Controllervalg og genforbindelse, numeriske datagrænser og diagnostik for arbejdstid, intervaller, MEM1 og MEM2 er også udvidet. Kold og varm indlæsning måles fra deres faktiske signaler, og rå prøver bevares kronologisk. Den seneste fysiske rapport er OK bortset fra helbred ved kontrolpunktet og manglende hørbar lyd. PLUS genstarter fint, og de blå flader er spillebanen, så den tidligere frysnings- og grafikmistanke er ikke længere åben. Det nye checkpoint genopfylder helbred ved ny indgang i kontrolpunktet, viser instruksen i HUD’en, hæver de meget lave lydstyrker til 255 og viser ASND-status samt aktive stemmer. Lydårsagen er ikke fysisk bevist endnu. `python3 scripts/test_reaktorvagt.py`, sanitizers, stopporttests og to byteidentiske bygninger er bestået. Destinationsscriptet er fastlåst til artefaktcommit `892a6e105c0693a3b91d7648b0a578491ba3045d` og WBFS SHA256 `0b3a5c74e644ce55e6ae4e26a62fdb7692bd2fe47017e7df5a5d0ea80f56796b`; rawdownload er bekræftet. Den nye artefakt afventer fysisk gentest, og ekstern eksport af rå måleprøver mangler stadig. Den præcise afgrænsning og artefakthashes står i [REAKTORVAGT.md](REAKTORVAGT.md).

## Cover til USB Loader GX

`artefakter/GRFP02.png` er et originalt 160×224 RGBbillede fremstillet deterministisk fra banens egne data med `scripts/pak_stopport_cover.py`. Det ligger uden for WBFSfilen og installeres i loaderens eksisterende 2Dcovermappe med `--cover-mappe`. Loaderens aktive sti er bekræftet som `usb1:/apps/usbloader_gx/images/2D/`, og DiscID er `GRFP02`. Coveret vises korrekt i listevisning og carouselvisning (`_DSF7410.JPG` og `_DSF7411.JPG`), mens gittervisningen `_DSF7413.JPG` stadig viser pladsholderen. Kildegennemgangen har lokaliseret en mulig tabt opvågning og ulåste køaflæsninger i den fælles asynkrone billedkø. Den deterministiske værtsmodel i `tests/test_loader_queue_model.py` bevares som historisk designmodel. En konkret rettelse ligger i `tredjepart/usbloadergx-gui-image-async.patch`: Den bruger en betingelsesvariabel, beskytter kø og `InUse` med `ListLock` og lader callback køre uden for låsen. `scripts/kontroller_loaderrettelse.py` kontrollerer fastlåste originaler, patchanvendelse, rettede filhashes og C++syntaks med attrapper, mens `scripts/kontroller_loaderrettelse_ppc.py` efter standardbygningen kontrollerer samme kilde med devkitPPC og faktiske headere fra libogc 3.0.4. Fuld loaderbygning og fysisk gittervisning er ikke kontrolleret. Intet er overført til loaderens eget depot, og coverfil, WBFS og fysiske systemer er uændrede. Destinationsscriptet gætter ikke mappen og overskriver ikke et afvigende cover.

## Destinationshistorik

Historiske råværdier bevares, mens vurderingerne præciseres mod den daværende kontrakt. Tosekundersgrænserne for controllertildeling og genforbindelse er senere bortfaldet og er ikke gældende for den aktuelle artefakt.

| SHA256 for DOL | Registreret resultat |
| --- | --- |
| `f3a00f4b...` | Fjerner de numeriske grænser for tildeling og genforbindelse og giver HOME en manuel afbrydelsesvej. Tre kolde starter er bestået med maksimum `1178 MS`. Et fuldt forløb og positive subjektive vurderinger er rapporteret. Den efterfølgende genbrugsbeslutning accepterer tidligere beståelser, og stopporten er lukket efter matrixen i [VALIDERING.md](VALIDERING.md). |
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
| `fb10a21b...` | Komplet kørsel med `6000/6000` billeder og `9/9` controllerforløb. Billed-, hukommelses-, objekt- og objektive kamerabudgetter bestået; tildeling `14649 MS` overskred den daværende grænse. Responstiderne inkluderede operatørventetid og er metodeugyldige. Kørslen kunne ikke overføres efter daværende vurdering; den senere genbrugsbeslutning accepterer udvalgte beståelser som dokumenteret øverst i [VALIDERING.md](VALIDERING.md). |
| `00e546c9...` | Diagnostisk radiotilstandsartefakt med separate WPAD-/kanaltider. Bygning, værtstests, sanitizere og to byteidentiske bygninger bestået; destinationsresultat afventer. |
| `01312697...` | Ren standardartefakt uden diagnostiske frame-markører og diagnostiske IOS-framepræsentationer. To fulde bygninger er byteidentiske; diagnostikvarianten bevares via `GRAFIK_DIAGNOSTIC=1`. Destinationsresultat afventer. |
| `f996c0c4...` | Ren artefakt med straksafbrydelse ved controllertildeling. Raw-download og destinationsscript var verificeret; intet fysisk destinationsresultat. |
| `6904e9ea...` | Installeret artefakt med tidlig WPAD. Fire modtagne sider viste timeout ved `2010 MS`; WPAD var klar efter `230–250 MS`, men kanaltider overskred grænsen. Den levende maske kunne vises efter timeout. |
| `176db28f...` | Fryser `assignment_mask` ved tildeling og timeout og markerer sene kanaltider. Lokale tests, sanitizere og to byteidentiske bygninger bestået; destinationsresultat afventer. |

Det oprindelige delmål med to procedurelt teksturerede kuber er ikke dokumenteret som bestået på destinationsmaskinellen. Den tidligere tekniske diagnose og billedhistorik er bevaret i [VALIDERING.md](VALIDERING.md).

## Næste port

Trin 1 er fastlagt i [KONTRAKT.md](KONTRAKT.md) med systemopdeling, prototyperne Reaktorvagt og Trykkammer, genbrugstest, Belastning S1 og numeriske budgetter.

Stopporten er lukket efter den nonstokastiske instans’ beslutning om at genbruge alle tidligere beståede målinger. Kravmatrixen i [VALIDERING.md](VALIDERING.md) dokumenterer grundlaget, herunder de udtrykkeligt accepterede diagnostiske og rapporterede resultater. Prototype A Reaktorvagt er åbnet og har en automatisk valideret Wiiartefaktpakke med rettet kontrolpunktsheling og udvidet lydstatus. Næste trin er installation af den nye WBFS gennem det opdaterede destinationsscript og en afgrænset fysisk gentest af netop helbred ved ny kontrolpunktsindgang samt `LYD`-status og hørbar lyd. Sejr og PLUS-genstart er allerede observeret og skal ikke genbestilles som fejl. Først derefter genoptages de fulde måleserier og eksporten af rå prøver. Samarbejdsudvidelsen, prototype B og indholdsudvidelsen åbnes først gennem deres egne porte. Væsentlige senere kerneændringer kræver ny regression.

En overskridelse af et gældende budget skal registreres som ikke bestået. Budgetter må ikke hæves uden en separat, begrundet kontraktændring. De bortfaldne controllergrænser må ikke genindføres som skjulte timeouts.

## Bygning og validering

Workflowen [.github/workflows/byg.yml](.github/workflows/byg.yml) kører ved PRændringer, push til `main` og manuel start. Først køres de portable værtstests, derefter bygges alle artefakter i det digestfastlåste `devkitpro/devkitppc:20260127`-image.

Workflowen sætter midlertidigt `GRAFIK_PACKAGE_ARCHIVE=1`, så devkitPropakker hentes fra de verificerede adresser i `scripts/pakkearkiv.tsv` på `wii.leseratte10.de`. Alle filer kontrolleres mod de oprindelige SHA256krav. Tredjepartsarkivet er en midlertidig løsning, som skal fjernes, når en officiel forsyningsvej igen er mulig.

Resultater:

- `artefakter/stopport.dol`
- `artefakter/stopport [GRFP02].wbfs`
- `artefakter/GRFP02.png`
- `artefakter/SHA256SUMS`
- `reaktorvagt/artefakter/reaktorvagt.dol`
- `reaktorvagt/artefakter/reaktorvagt [GRFP03].wbfs`
- `reaktorvagt/artefakter/libreaktorvagt_core.a`
- `reaktorvagt/artefakter/SHA256SUMS`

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
11. `scripts/byg_reaktorvagt.sh` bygger den separate `GRFP03`-pakke med samme startkæde, tre Reaktorvagtdatafiler og et debugstrippet deterministisk PPCkernearkiv. `scripts/valider_reaktorvagt_fst.py` kontrollerer pakkens egne stier og data.

Kilder og licenser for den medfølgende apploader og HackMii ISO er beskrevet i [tredjepart/KILDE.md](tredjepart/KILDE.md). De faktiske valideringsresultater findes i [VALIDERING.md](VALIDERING.md).
