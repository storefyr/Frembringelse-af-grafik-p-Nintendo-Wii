# UNEO-forwarderens startstier

## Status og bevisgrænse

Den stokastiske symbolsyntetisator har analyseret den fastlåste referenceforwarder offline. Arbejdet ændrer ikke Wii’en, installerede filer, IOS, Priiloader eller USB Loader GX. Den fysiske procedure i [LOADEROBSERVATION.md](LOADEROBSERVATION.md) er stadig ikke godkendt.

Referencen er:

```text
Repository: jonwolski/homebrew-sd-card
Commit: 2e5fbcee6bfbe44fd6a6d542da59ab72635aa556
DOL: wad/ForwarderDOL/ForwarderV5.1.dol
DOL-størrelse: 882816 byte
DOL SHA256: 534c9b35ee93f08f482c2e7011417fba44f06c5b57a02b035dbf2d936b52bed6
WAD: wad/USB Loader GX-UNEO_Forwarder_5_1_AHBPROT.wad
WAD SHA256: ee85207439047c7d279dc58a9410193714a8dfebf7693fad6f3982b3a6ee394a
```

Reference-WAD’ens TMD ved filoffset `0xd00` har title-ID `00010001554e454f`, version `0x0200`, tre indholdselementer og bootindex `1`. Indhold `2` har størrelse `882816` og SHA1 `26bbe3a4bb59cb4ff641c8c4d15a48cfd8f87fdf`, som matcher reference-DOL’ens SHA1. Den tidligere fysiske NANDkontrol aflæste samme title-ID, version, antal, bootindex og størrelser for den installerede kanal, men ikke indholdselementernes SHA1-værdier. Den installerede kanal er derfor **ikke bevist byteidentisk** med referencen.

## Verificerede maskinkodepunkter

| Adresse | Identificeret funktion og begrænsning |
| --- | --- |
| `0x8000dbac` | Forwarderens hovedforløb |
| `0x8000dad8` | Søger efter `GXGlobal.cfg` på én logisk enhed |
| `0x8000cfb4` | Åbner og læser konfigurationen; leder efter nøglen `update_path` |
| `0x8000d9f0` | Prøver app-mappernes `boot.dol`-stier og returnerer et filhandle eller nul |
| `0x8000da00` | Ligger **inde i** funktionen `0x8000d9f0`; det er ikke en selvstændig åbningsfunktion |
| `0x8007bef0` | Filåbningswrapper brugt med stier og tilstandene `r` og `rb`; efterfølgende kald læser og lukker filen |
| `0x8008310c` | `strlen`; bruges til at finde endelsen af `update_path`-bufferen |
| `0x8000d268` | Venter på USB-start og -indstik, læser sektor 0 og behandler fire MBR-poster før USB-enhedsløkken |
| `0x800d9950` | `WUSB`-interfacetabel med funktioner til start, indstik, sektorlæsning, sektorskrivning, status og lukning |
| `0x80073e7c` | Maskinkode, som svarer til libogcs `__usbstorage_IsInserted`; den vælger én lagerenhed og én LUN |
| `0x800718a0` | Maskinkode, som svarer til `USB_GetDeviceList`; den har både V5-lister og en ældre `/dev/usb/oh0`-fallback |

Den tidligere arbejdshypotese om, at `0x8000da00` var en selvstændig funktion, og at forwarderen deriverede en `boot.dol` ved siden af den fundne `GXGlobal.cfg`, er forkastet efter den samlede disassemblering.

### USB-lager og MBR-alias

Interfacetabellen ved `0x800d9950` begynder med bytes `57 55 53 42 00 00 02 03`, altså `WUSB` og featuremasken `0x203`. De efterfølgende funktionspegepinde er `0x800737d4`, `0x80073e7c`, `0x80074250`, `0x800743d8`, `0x80073008` og `0x800738b0`. Den fastlåste libogc-kilde ved commit `20d90e944b83c8991538e88b00b1e5f309428e85` definerer `DEVICE_TYPE_WII_USB` som `WUSB` og har samme `DISC_INTERFACE`-layout. Kilden bruges til at identificere de allerede aflæste kaldmønstre; den beviser ikke i sig selv, at reference-DOL’en er bygget fra netop dette commit.

Den tilsvarende `__usbstorage_IsInserted()` har én statisk `__usbfd`, én `__lun` og én `__mounted`-tilstand. Den kalder `USB_GetDeviceList()` med plads til otte enheder og klassen `USB_CLASS_MASS_STORAGE` (`0x08`), og den stopper ved første enhed og LUN, som kan åbnes og monteres. I reference-DOL’en ses det tilsvarende kald ved `0x80073f1c` til `0x800718a0` med argumentværdierne `8`, `8` og en tælleradresse. Det understøtter én valgt lagerenhed ad gangen, ikke en fast fysisk portbetegnelse.

Funktionen ved `0x800718a0` indeholder desuden den ældre fallback til `/dev/usb/oh0`, når V5-værten ikke findes. For masselagerklassen kopieres V5-enhederne fra `/dev/usb/ven`; den ældre gren bruger `/dev/usb/oh0`. Begge grene efterlader den fysiske portkobling afhængig af IOS, enheds-ID og monteringsresultat. De gør ikke `usb1` til et generelt synonym for port 0.

Funktionen ved `0x8000d268` kalder interfacets start- og indstiksfunktioner i et retry-forløb og læser derefter sektor 0 med `readSectors(0, 1, buffer)`. Den behandler MBR-posterne på disse offsets:

| MBR-post | Postoffset | Typebyte | LBA-offset | Forwardernavn |
| --- | ---: | ---: | ---: | --- |
| 1 | 446 | 450 | 454 | `usb1` |
| 2 | 462 | 466 | 470 | `usb2` |
| 3 | 478 | 482 | 486 | `usb3` |
| 4 | 494 | 498 | 502 | `usb4` |

LBA læses som little-endian med `lwbrx`. Navnene kommer fra adressen `0x800c9838` med tilæg `6`, `12`, `18` og `24`. En tom MBR-post bliver derfor ikke kompaktet bort, så en senere post beholder sit eget nummer. Filsystem- og signaturgrenene samt monteringskaldens returværdier afgør, om en kandidat faktisk bliver tilgængelig. Den nye model `scripts/forwarder_usb_model.py` registrerer derfor kun MBR-kandidater og første succesfulde monteringsvalg, ikke en fysisk port eller en garanteret montering.

Loaderens senere `DeviceHandler` er en separat nummerering. Dens kilde ved commit `e25c4e5b4aecaedafb9597b74f86f3ef1a06b8fb` har `DeviceName`-værdierne `sd`, `usb1` gennem `usb8`, og `MountUSB(pos)` vælger `DeviceName[USB1 + pos]`. Partitionstællingen summerer port 0 og port 1. Forwarderens MBR-postnavn og loaderens senere partitionsnavn kan derfor have samme tekst uden at være bevist at pege på samme fysiske partition.

De registrerede USB-pinde i port 0 ændrer ikke denne bevisgrænse. Hvis flere lagerenheder eller LUNer er synlige, afhænger forwarderens valg af IOS’ liste og af hvilke enheder der kan monteres. Koblingen fra port 0 til `usb1` er stadig ikke bevist, og der bestilles ingen ny fysisk scanning.

## Konfiguration og afledt sti

For hver logisk enhed prøves konfigurationsstierne i denne rækkefølge:

```text
%s:/config/GXGlobal.cfg
%s:/apps/usbloader_gx/GXGlobal.cfg
%s:/apps/usbloadergx/GXGlobal.cfg
```

Den første fil, som kan åbnes til læsning, standser søgningen på den pågældende enhed. Læseren leder efter den første linje med nøglen `update_path` og kopierer dens værdi til den samme buffer, som oprindeligt indeholdt konfigurationsstien. Hvis nøglen ikke findes, beholdes konfigurationsstien i bufferen. Forwarderen lægger derefter teksten `boot.dol` direkte bag bufferens indhold og forsøger at åbne resultatet.

Det giver disse to forskellige tilfælde:

```text
update_path = usb1:/apps/usbloader_gx/
  → usb1:/apps/usbloader_gx/boot.dol

Ingen update_path i sd:/config/GXGlobal.cfg
  → sd:/config/GXGlobal.cfgboot.dol
```

Det sidste er en usædvanlig, men direkte aflæst konsekvens af bufferbrugen. Den er ikke en påstand om, at en sådan fil findes på destinationen. Hvis den afledte åbning fejler, fortsætter hovedforløbet til app-mappefallback på samme enhed.

App-fallback i funktionen `0x8000d9f0` viser denne faktiske kaldrækkefølge:

```text
%s:/apps/usbloader_gx/boot.dol
%s:/apps/usbloader_gx/boot.dol
%s:/apps/usbloadergx/boot.dol
```

Den første sti forekommer to gange i maskinkoden. Modellen gengiver dette i stedet for at "rette" det til en antaget tredje sti.

## Enhedsrækkefølge og USB-løkkens detalje

Hovedforløbet begynder på `sd`. Hvis hverken den afledte sti eller app-fallback giver et filhandle, kaldes USB-initialiseringsforløbet, og derefter behandles de logiske navne:

```text
usb1 → usb2 → usb3 → usb4
```

Disse navne er forwarderens strengværdier. De må ikke uden videre oversættes til loaderens `USBPort`-felt, fysisk portnummer eller Fedoras monteringspunkt.

For hver USB-enhed gælder den disassemblerede logik:

1. Søg efter en læsbar konfiguration efter den ovenstående rækkefølge.
2. Hvis en konfiguration findes, prøv `update_path`-buffer + `boot.dol` og overskriv det aktuelle handle med resultatet.
3. Hvis det aktuelle handle er nul, prøv app-mappernes stier.
4. Hvis der ikke findes en ny konfiguration, og et tidligere handle stadig er forskelligt fra nul, bevares det tidligere handle uden et nyt app-forsøg.

En senere læsbar konfiguration kan derfor overskrive et tidligere fundet handle, også når dens afledte åbning og efterfølgende fallback fejler. Dette er en kontrolflowobservation i referencebinærfilen, ikke en bevist fysisk fejl eller grundårsag. Den præcise betydning af alle fejlveje efter en tom slutstilling er ikke fuldt afklaret og bruges ikke som diagnostisk konklusion.

## Betydning for de registrerede medier

Den fundne kombination på `/run/media/cric/disk`:

```text
apps/usbloader_gx/boot.dol
apps/usbloader_gx/GXGlobal.cfg
```

er stadig kun en kandidat. Forwarderanalysen viser, hvorfor både konfigurationsfilens `update_path` og de logiske enhedsnavne er nødvendige for at vurdere kandidaten. Andre mediers manglende loaderfiler beviser ikke, at de ikke blev søgt, og filplaceringen alene beviser ikke, hvilken binærfil den fysiske Wii startede.

### Registreret værdi og betingede modelresultater

Den seneste skrivebeskyttede aflæsning viste i `/run/media/cric/disk/apps/usbloader_gx/GXGlobal.cfg`:

```text
update_path = usb1:/apps/usbloader_gx/
```

Konfigurationsfilens SHA256 var uændret `daf7a1d8ed25b5f1aaaa750ef8f3369478a54728914e7094ff7ab5ff09a3c639`, og den tilhørende `boot.dol` havde uændret SHA256 `9aca87d2d15c4364f7acafb42fc2d7a37d9423004ace40c1381d64188411c783`. Hvis forwarderen læser netop denne konfigurationsfil, bliver den første afledte sti derfor:

```text
usb1:/apps/usbloader_gx/boot.dol
```

Det er et direkte sti-resultat. Den nonstokastiske instans har efterfølgende oplyst, at `/run/media/cric/disk` er SD-kortet i Wii’ens front, mens `WII`, `WII1` og `CHRISTIAN` er USB-lagerpinde i port 0. Dermed er `disk` ikke `usb1` i den registrerede fysiske kobling. I det modtagne uddata var kun `disk` vist, og de øvrige logiske enheder og eventuelle konkurrerende konfigurationer er ikke kortlagt.

Modelkørsler med netop denne værdi og uden konkurrerende konfigurationer eller handles giver følgende syntetiske resultater:

| Modelscenario | Valgt sti i modellen | Forklaring |
| --- | --- | --- |
| Konfiguration og eneste `boot.dol` på `sd` | `sd:/apps/usbloader_gx/boot.dol` | `usb1`-stien fejler, hvorefter lokal app-fallback bruges |
| Konfiguration og eneste `boot.dol` på `usb2` | `usb2:/apps/usbloader_gx/boot.dol` | `usb1`-stien fejler, hvorefter lokal app-fallback bruges |
| Konfiguration på `sd`, men både lokal fil og `usb1`-fil findes | `usb1:/apps/usbloader_gx/boot.dol` | `update_path` har prioritet over den lokale fallback |
| Konfiguration på `usb2`, men både lokal fil og `usb1`-fil findes | `usb1:/apps/usbloader_gx/boot.dol` | `usb1` kan allerede være fundet gennem app-fallback før `usb2`-konfigurationen læses; dette er ikke et entydigt `update_path`-resultat |

Scenarierne er modelresultater, ikke observationer fra Wii’en. De viser, hvordan stivalget afhænger af enhedskortlægning og filindhold. For den registrerede SD-/USB-kobling er den relevante gren dokumenteret nedenfor.

### SD-kortet og den relevante fallbackgren

Med den nye medieoplysning skal `disk` modelleres som `sd`. Hvis den aflæste app-konfiguration er den første læsbare konfiguration på `sd`, og den afledte `usb1`-sti ikke kan åbnes, giver modellen dette forløb:

```text
usb1:/apps/usbloader_gx/boot.dol  FEJL
sd:/apps/usbloader_gx/boot.dol    ÅBNET
valgt: sd:/apps/usbloader_gx/boot.dol
```

SD-kandidaten er dermed en reel **fallback-kandidat** i referenceforwarderens model, ikke den direkte `update_path`-kandidat. Hvis `usb1:/apps/usbloader_gx/boot.dol` findes, vælger modellen i stedet den sti. De tidligere scanninger af `WII`, `WII1` og `CHRISTIAN` fandt ingen loader-`boot.dol` eller `GXGlobal.cfg`. Den nonstokastiske instans har præciseret, at disse kontroller allerede er udført; der bestilles ikke en ny scanning. USB-fil-manglen er dermed et registreret input til modellen. Den nye MBR-analyse fjerner ikke fallbackgrenen, men den fjerner grundlaget for at antage, at port 0 automatisk er `usb1`. Den fysiske alias-kobling, den installerede forwarders identitet og den faktiske startgren er stadig ikke bevist.

Det eksisterende skrivebeskyttede script `scripts/loader_start_kontrol.py` medtager nu `update_path` i sin filtrerede konfigurationsvisning. Tidligere versioner viste ikke dette afgørende felt.

## Loaderens separate konfigurationssøgning

Den fastlåste loaderkilde ved commit `e25c4e5b4aecaedafb9597b74f86f3ef1a06b8fb` viser en anden søgning end forwarderen. `source/settings/CSettings.cpp` har SHA256 `f4fb59d330ed1eccbf4165fd754fe237cd72582b563306edde12d8d0988dac3f`, og `source/FileOperations/fileops.cpp` har SHA256 `a85f667c0a844aa02768b3b2ffbc59518dcd1e30f98fa6542956d22e98a7593c`.

`CSettings::FindConfig()` gennemløber `sd`, `usb1` gennem `usb8`. For hver enhed kontrolleres først:

```text
%s:/apps/usbloader_gx/GXGlobal.cfg
%s:/config/GXGlobal.cfg
```

`CheckFile()` bruger `stat()` og er dermed et eksistenstjek af stien, ikke en kontrol af læsbarhed, filtype eller konfigurationsindhold. Forwarderen bruger derimod filåbning til læsning og søger `config/` før `apps/`. De to komponenter kan derfor vælge forskellige konfigurationer, selv når begge finder filer på samme logiske enhed.

Hvis første løkke ikke finder nogen sti, fortsætter `FindConfig()` med en anden løkke over samme enheder. Den prøver først `apps/usbloader_gx/GXGlobal.cfg` med `fopen(..., "wb")`. Hvis det fejler, kaldes `CreateSubfolder()` for `config/` og derefter `fopen(..., "wb")` for `config/GXGlobal.cfg`. `"wb"` kan oprette eller afkorte en fil. Dermed kan både mappe og fil ændres på mediet, før loaderen har læst en gyldig konfiguration. Returværdien fra `CreateSubfolder()` bruges ikke til at stoppe det efterfølgende filkald.

`CSettings::Load()` ignorerer returværdien fra `FindConfig()`, kalder `SetDefault()` og forsøger derefter at åbne den sti, som `FindConfig()` efterlader i `ConfigPath`, til læsning. `ValidVersion()` kræver revision mindst `1031`. En nyoprettet tom fil kan derfor være resultatet af et skriveforsøg, mens `Load()` samtidig returnerer `false`. `StartUpProcess::Execute()` kalder desuden `MountSD()`, `USBSpinUp()` og `MountAllUSB(false)` før `Settings.Load()`; en senere IOS-genindlæsning kan følge efter konfigurationsindlæsningen.

`scripts/start_chain_model.py` kører forwarder- og loadermodellerne på samme syntetiske scenarie med separate hændelseslogge for `stat`, `mkdir`, `write` og læsning. Feltet `loader_path_in_forwarder_reads` er kun en tekstsammenligning af stier, ikke et bevis for fysisk filidentitet. Modellen udfører ingen filadgang og beviser ikke, at en skrivevej er nået på Wii’en. Den viser derimod, hvorfor de tre sene skriveblokker i loaderobservationsudkastet ikke er en fuldstændig skrivebeskyttelse. Den separate binærkontrol `scripts/loader_write_map.py` verificerer de faktiske DOL-kald og hele `FindConfig()`-området; adresserne og begrænsningerne for en eventuel blokering står i [LOADEROBSERVATION.md](LOADEROBSERVATION.md).

## Reproducerbar offlinekontrol

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_forwarder_start.py
PYTHONDONTWRITEBYTECODE=1 python3 tests/test_forwarder_usb_model.py
PYTHONDONTWRITEBYTECODE=1 python3 tests/test_start_chain_model.py
PYTHONDONTWRITEBYTECODE=1 python3 tests/test_loader_start_kontrol.py
```

`scripts/forwarder_start_model.py` indeholder den deterministiske model og en valgfri skrivebeskyttet medieadgang. `scripts/forwarder_usb_model.py` indeholder den separate MBR-kandidatmodel og udvælgeren for første succesfulde lagerenhed. Dens fem tests kontrollerer faste MBR-postnumre, little-endian LBA, afvisning af korte sektorer og stop ved første succes. Den aflæser ingen medier og tildeler ingen fysisk port. `scripts/start_chain_model.py` tilføjer seks testtilfælde for loaderens konfigurationsprioritet, versionskontrol og betingede skriveforsøg. Et medie kortlægges med forwarderens logiske enhedsnavn:

```bash
python3 scripts/forwarder_start_model.py \
  --medie sd=/sti/til/sd \
  --medie usb1=/sti/til/usb1
```

Kortlægningen er kun en analyseangivelse. En ikke kortlagt enhed markeres som ikke aflæst, og resultatet markeres som betinget. Scriptet åbner kun filer til læsning, følger ikke symbolske links og opretter, ændrer eller sletter ingen filer.

Forwardermodellen dækker de identificerede stivalg og filåbningsforsøg. Startkædemodellen dækker desuden loaderens konfigurationssøgning, versionskontrol og synlige skriveforsøg med testdobler. Ingen af modellerne gengiver alle parsergrænser, tegnkodning, sjældne fejlveje, IOS-genindlæsning, USB-montering, startargumenter, Priiloader eller den fysiske startkæde. Et modelresultat må derfor ikke rapporteres som en fysisk loaderbeståelse, som identifikation af den aktive `boot.dol` eller som bevis for en udført skrivning.
