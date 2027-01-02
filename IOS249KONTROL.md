# IOS249Kontrol

## Formål og aktuel status

IOS249Kontrol er et separat program til Homebrew Channel, som skal aflæse USB-ruterne direkte under et midlertidigt skift til IOS 249. Formålet er at skelne mellem det offline identificerede EHCI-modul fra d2x v10 beta52 og dens faktiske kørselstilstand. Resultatet skal bruges til at vælge mellem et IOS/USB-spor og et loader- eller konfigurationsspor. Det er ikke en cIOS-reparation og ikke en test af USB Loader GX.

Den nonstokastiske instans har valgt **”Byg IOS 249-diagnose”**. Denne version er bygget og portabletestet, men **ikke installeret og ikke fysisk kørt**. CI og serviceforløbet er bestået, men der er ikke registreret et udtrykkeligt valg om fysisk kørsel. Den seneste risikovurdering anbefaler at lade testen ligge og fortsætte offline uden IOS-skift. Der er ikke registreret nogen IOS-, cIOS-, NAND- eller loaderændring som følge af dette program. USB-medier og Reaktorvagtartefakter er ikke ændret af den stokastiske symbolsyntetisator.

## Fastlåst artefakt

Artefaktcommit:

```text
041190f12d65b0de11bfff42b198bd4a5a37adde
```

```text
e96a4487a0286c2a432302f6983ed1240dbb724e7cf2b974754e6d6e3eca9e39  ios249kontrol.dol
9b386e5e6d53544acf1cd59f3273f734f70bee16a027669587add238fa13e1b7  meta.xml
739e8c44a9985f7de5acb46ef3cc91b092250c2d15353b6d2827a5454f170a48  SHA256SUMS
```

DOL'en fylder 195.232 byte og har indgangspunkt `0x80003f00`. Metadata angiver version 1.0. To på hinanden følgende fulde bygninger var byteidentiske for DOL, metadata og `SHA256SUMS`. [CI-kørsel 53211779336](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/actions/runs/53211779336) bestod for kontrolcommit `9737360d27afea87a400306169dcc6a6d87dca5d`, inklusive de portable tests, Wii-bygningen og den afsluttende artefaktsammenligning.

## Automatisk forløb

Programmet bruger ingen controllere og kræver ingen knappetryk.

1. Det aflæser og gemmer udgangs-IOS'ens version og revision og viser derefter en startside i 10 sekunder.
2. Video blændes af, `IOS_ReloadIOS(249)` udføres, og video geninitialiseres. Den faktiske IOS-version skal være 249, før USB-diagnosen må starte.
3. Programmet åbner `/dev/usb/oh0` og `/dev/usb/oh1` direkte. På hver rute kaldes `GETDEVLIST` med klasse `0` for alle enheder og klasse `8` for masselager. Der aflæses højst otte enheder, og den første enheds USB-ID vises. `/dev/usb/ven` og `/dev/usb/msc` kontrolleres med separate skrivebeskyttede åbningsprober.
4. Alle USB-kald er asynkrone og har en deadline på 5.000 ms pr. åbning, ioctlv eller lukning. Resultatsiden vises i 60 sekunder efter seks gennemførte kaldsekvenser.
5. Under normale forhold genindlæses udgangs-IOS'ens version. Både version og revision skal matche udgangspunktet. Den gendannede side vises i 10 sekunder, før programmet returnerer.

Programkilden indeholder ingen direkte ES-kald. Libogcs `IOS_ReloadIOS()` bruger dog internt ES og STM til selve IOS-starten. Diagnosen udfører ingen titel-, ticket- eller indholdsændringer og har ingen ISFS- eller filskrivevej.

## Afgrænsning og fejlsikring

Diagnosen bruger ikke WPAD, CONF, ISFS, USBStorage, den offentlige USB-enhedscache, LUN-montering, FAT eller filskrivning. WPAD undgås også fordi libogcs `WPAD_Shutdown()` kan kalde `CONF_SaveChanges()`.

Der er to forskellige kritiske tilstande:

- **IOS-kaldtimeout:** Et asynkront kald har ikke svaret inden for 5.000 ms. Programmet viser kaldets navn, den aktive IOS og medgået tid. Det udfører ikke flere IOS-kald, forsøger ikke at annullere det aktive kald og genindlæser ikke IOS. Skærmen bliver stående med instruks om manuel Wii-genstart. Dette er et ikke-konklusivt diagnostikforløb, ikke i sig selv bevis for defekt USB-maskinel eller cIOS.
- **Genoprettelsesfejl:** IOS-kaldet fejler, eller version/revision matcher ikke udgangspunktet. Programmet returnerer ikke under en fremmed IOS. Skærmen bliver stående med instruks om manuel Wii-genstart.

Hvis selve skiftet til IOS 249 fejler, køres USB-diagnosen ikke. Resultatsiden viser fejlen, og genoprettelsen forsøges stadig, fordi der ikke er et aktivt USB-kald.

## Fortolkning af resultater

| Visning | Korrekt tolkning |
| --- | --- |
| `OH0 ALL -1/0 0000:0000` | Selve åbningen af OH0 returnerede `-1`. Det er ikke en tom enhedsliste. |
| `OH0 ALL 0/0 0000:0000` | Listekaldet lykkedes med nul enheder i den valgte klasse. |
| `OH1 ALL 0/1 057E:0305` | Én enhed blev aflæst på OH1. `057E:0305` er Wiiens interne Bluetooth-radio, ikke eksternt USB-lager. |
| `OH0 MSC 0/1 vid:pid` | Én masselagringsenhed blev aflæst direkte under IOS 249. Det beviser ikke FAT-montering, filadgang eller loaderfunktion. |
| `VEN 1` | Den separate skrivebeskyttede åbningsprobe lykkedes. |
| `MSC -1` | Den separate åbning af MSC returnerede `-1`. |
| `RELOAD -3102` | Den faktiske IOS-version matchede ikke den forventede version. |
| `KRITISK IOS-KALD TIMEOUT` | Et kald nåede deadline. Resultatet er ikke-konklusivt, og manuel genstart er påkrævet. |

En vellykket direkte aflæsning kan derfor pege mod loaderens sti eller konfiguration som næste spor. En fejlet åbning eller timeout kan pege mod IOS/USB-sporet, men kræver vurdering af den rå fejl og forløbet. Ingen af delene berettiger alene en blind cIOS-geninstallation.

## Tests og bygning

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_ios249kontrol.py
CC='cc -fsanitize=address,undefined -fno-omit-frame-pointer' PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_ios249kontrol.py
./scripts/byg_ios249kontrol.sh
(cd ios249kontrol/artefakter && sha256sum -c SHA256SUMS)
```

De 11 reload- og deadline-tests dækker versionsmatch, fejlbevarelse, genoprettelsesbehov og grænserne 4.999/5.000/5.001 ms. De 11 destinationstests dækker ny installation, gentagelse, afvisning, backup, forkerte hashes, manglende sti, commit-pins, isoleret enkeltfilkørsel og symlinks. Kildekontrollen forbyder synkrone USB-kald, WPAD, CONF, ISFS, direkte ES-kald, USBStorage, FAT-montering, filskrivning og retur via `SYS_MainLoop` efter kritisk fejl. Den kontrollerer også ASCII-HUD, faste tidsgrænser, asynkrone kald og versions- samt revisionskontrol.

Workflowen [.github/workflows/byg.yml](.github/workflows/byg.yml) kører testene, bygger med den fastlåste devkitPPC-værktøjskæde og sammenligner artefakterne. Kompilering og CI er ikke fysisk validering.

## Destinationsforberedelse efter separat valg

`scripts/ios249kontrol_destination.py` har SHA256 `428e9e1f74d84d93cbb843de5546d48eb6ab161ee690978988c3bbed5103f2d2` og er fastlåst til artefaktcommittet og hashene ovenfor. Download bruger raw.githubusercontent.com med fuldt commit-SHA.

Efter et separat udtrykkeligt installationsvalg er kommandoformen:

```bash
python3 scripts/ios249kontrol_destination.py forbered --sd-sti "/sti/til/SD"
```

Filerne installeres som `apps/ios249kontrol/boot.dol` og `apps/ios249kontrol/meta.xml`. En afvigende destination kræver udtrykkeligt `--opdater`; hele den gamle mappe bevares da i en unik `kontrol-backup-*`-mappe. Apps-, destinations- og filsymlinks afvises. Scriptet starter hverken Wii eller diagnosen.

## Næste handling

CI og det samlede child-shell-serviceforløb er bestået. Serviceblokken er kørt tre gange mod et falsk SD-medie med rigtige raw-downloads og hashkontroller: ny installation, gentagelse og opdatering med backup. Parentskallen forblev åben, og uafhængige filer var uændrede. Disse resultater er kun programmel og destinationskontroller, ikke fysisk validering.

Der er ikke registreret et udtrykkeligt valg om installation eller fysisk start. Efterfølgende drøftelse af risikoen for frysning, manuel genstart og i værste fald alvorligere IOS-fejl har ført til anbefalingen om ikke at køre programmet. [Priiloader](PRIILOADER.md) er senere dokumenteret som en mulig ekstra genoprettelsesvej, men der er ikke bevist en NAND-backup, og Priiloader fjerner ikke risikoen ved `IOS_ReloadIOS(249)`.

Programmet installerer ikke systemtitler og har ingen tilsigtet NAND-skrivning. En permanent mursten er derfor ikke det forventede resultat ud fra det tilsigtede skriveomfang, men en sådan fejl kan ikke garanteres udelukket. Risikoen for en midlertidig ubrugelig tilstand og manuel genstart er reel. En fuld genstart afbryder normalt et midlertidigt IOS-skift, men det er ikke en garanti mod fejl i det eksisterende cIOS eller andre lavniveautilstande.

Den offline og skrivebeskyttede analyse er gennemført uden IOS-genindlæsning. Artefaktet bevares som et ubrugt diagnostikforslag. Den gennemførte kildeanalyse i [GXMENUER.md](GXMENUER.md) ændrer ikke risikovurderingen: GX-menu1 viser partitionsdata uden at bevise montering, og den rapporterede timeout mod GX-menu2 beviser hverken en cIOS-defekt eller et behov for dette program. Kilden viser desuden, at timeout ikke direkte returnerer i `r1272`; en senere fejl skal være mellemliggende. Der bestilles ikke installation, fysisk start, systemopdatering eller cIOS-ændring i dette checkpoint.
