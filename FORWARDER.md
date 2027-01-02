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
| `0x8000d268` | USB-initialiserings-/venteforløb før USB-enhedsløkken; det præcise symbolnavn er ikke bevist |

Den tidligere arbejdshypotese om, at `0x8000da00` var en selvstændig funktion, og at forwarderen deriverede en `boot.dol` ved siden af den fundne `GXGlobal.cfg`, er forkastet efter den samlede disassemblering.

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

Med den nye medieoplysning skal `disk` modelleres som `sd`. Hvis port 0 svarer til forwarderens `usb1`, den aflæste app-konfiguration er den første læsbare konfiguration på `sd`, og USB-pinden ikke har en `boot.dol` på den afledte sti, giver modellen dette forløb:

```text
usb1:/apps/usbloader_gx/boot.dol  FEJL
sd:/apps/usbloader_gx/boot.dol    ÅBNET
valgt: sd:/apps/usbloader_gx/boot.dol
```

SD-kandidaten er dermed en reel **fallback-kandidat** i referenceforwarderens model, ikke den direkte `update_path`-kandidat. Hvis `usb1:/apps/usbloader_gx/boot.dol` findes, vælger modellen i stedet den sti. De tidligere scanninger af `WII`, `WII1` og `CHRISTIAN` fandt ingen loader-`boot.dol` eller `GXGlobal.cfg`. Den nonstokastiske instans har præciseret, at disse kontroller allerede er udført; der bestilles ikke en ny scanning. USB-fil-manglen er dermed et registreret input til modellen. Den fysiske alias-kobling fra port 0 til `usb1`, den installerede forwarders identitet og den faktiske startgren er stadig ikke bevist.

Det eksisterende skrivebeskyttede script `scripts/loader_start_kontrol.py` medtager nu `update_path` i sin filtrerede konfigurationsvisning. Tidligere versioner viste ikke dette afgørende felt.

## Reproducerbar offlinekontrol

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_forwarder_start.py
PYTHONDONTWRITEBYTECODE=1 python3 tests/test_loader_start_kontrol.py
```

`scripts/forwarder_start_model.py` indeholder den deterministiske model og en valgfri skrivebeskyttet medieadgang. Et medie kortlægges med forwarderens logiske enhedsnavn:

```bash
python3 scripts/forwarder_start_model.py \
  --medie sd=/sti/til/sd \
  --medie usb1=/sti/til/usb1
```

Kortlægningen er kun en analyseangivelse. En ikke kortlagt enhed markeres som ikke aflæst, og resultatet markeres som betinget. Scriptet åbner kun filer til læsning, følger ikke symbolske links og opretter, ændrer eller sletter ingen filer.

Modellen dækker de identificerede stivalg og filåbningsforsøg. Den gengiver ikke alle konfigurationsparserens længdegrænser, tegnkodning eller sjældne fejlveje. Den modellerer heller ikke IOS-genindlæsning, USB-montering, startargumenter, Priiloader, loaderens senere `Settings.Load()` eller den fysiske startkæde. Et modelresultat må derfor ikke rapporteres som en fysisk loaderbeståelse eller som identifikation af den aktive `boot.dol`.
