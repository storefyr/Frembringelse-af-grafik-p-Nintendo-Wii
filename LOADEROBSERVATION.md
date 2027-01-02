# Loaderobservation for GX-menu2

## Status og beslutningsgrænse

Den stokastiske symbolsyntetisator har forberedt et minimalt observationspatch til den analyserede USB Loader GX-fil. Formålet var at registrere, om kaldstedet `0x80b99e60` nås, og hvilken IOS og revision der er aktiv på observationstidspunktet.

**Den efterfølgende offlineanalyse har vurderet erstatningsdiagnostikken uegnet til fysisk eksekvering. Den må ikke installeres eller køres.** De tre blokerede kaldsteder dækker ikke de separat identificerede `Playlog_Delete()`-, `NewTitles()`- og `GameStatistics.Save()`-skriveveje. Den betingede skrivevej i `Settings.Load()` består desuden før markørerne. Samtidig måler patch kun kontrolflow og øjebliksværdier for IOS, ikke om USB-lageret kan monteres eller læses. De nye fund er statiske og ikke fysisk observeret. Den tidligere fysiske procedure er derfor afvist som diagnostikdesign og ikke blot afventende en proceduregodkendelse.

Offlineanalysen i [FORWARDER.md](FORWARDER.md) præciserer UNEO-referenceforwarderens `update_path`- og enhedssøgning. Den nonstokastiske instans har oplyst, at `disk` er SD-kortet, mens `WII`, `WII1` og `CHRISTIAN` er USB-lagerpinde i port 0. Hvis SD-konfigurationen læses, og `usb1`-stien fejler, viser modellen, at den analyserede SD-fil kan nås gennem app-fallback. Det gjorde erstatningskandidaten relevant for det daværende udkast under disse forudsætninger, men beviser stadig ikke kandidatens fysiske tilhør eller den installerede forwarders identitet. Den senere konfigurations- og skrivevejsanalyse har ændret den tekniske vurdering som beskrevet ovenfor og under »IOS og skrivebeskyttelse«.

Der er **ikke** installeret noget på den nonstokastiske instans’ medier, og der er **ikke** udført nogen fysisk start. Den tidligere procedure beholdes nedenfor udelukkende som gennemsigtig dokumentation af det forkastede udkast. Den må ikke genbruges uden et nyt, separat design og en ny udtrykkelig risiko- og licensvurdering. Stopporten, prototype A, coversporet og IOS249Kontrol ændres ikke af dette forberedende arbejde.

Artefakten ligger kun på opgavegrenen `vibe/loaderobservation-8e3fdb` til gennemsyn i [udkast til pull request #1](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/pull/1). Den er ikke flettet til `main` og er ikke en frigivelse.

## Fastlåste identiteter

| Emne | Værdi |
| --- | --- |
| Original `boot.dol` | 4.887.840 byte |
| SHA256 for originalen | `9aca87d2d15c4364f7acafb42fc2d7a37d9423004ace40c1381d64188411c783` |
| Commit for originalens bevisgren | `d35b016c5705aef7ffa105ae0a0b1022b7c8306d` |
| Identificeret upstreamkilde | `e25c4e5b4aecaedafb9597b74f86f3ef1a06b8fb` |
| Diagnostisk DOL | 4.887.840 byte |
| SHA256 for diagnostikken | `763c5d9dc7dd26f93eb4a8ef2c147144c54be83337bc6aca317aa070b065478e` |
| Artefaktcommit | `5179fb0661f111dd8f1906a49779fad2cfd5222c` |
| Destinationsscriptcommit | `b5fa2cba20741b300e328f4e691c16a5250ce0dc` |
| SHA256 for destinationsscriptet | `80a30c6d43d81a8f1be83f7cad549b74f6143776ed6d972514e8eb7d124500ea` |

Originalen hentes kun gennem en `raw.githubusercontent.com`-adresse med fuld commit-SHA. Generatorens manifest indeholder 29 instruktionsændringer og to strengændringer. Hver originalbyte kontrolleres før patch, og enhver ændring uden for manifestet afvises.

## Hvad det forberedte patch ville gøre

1. Det første `USBSpinUp()`-kald ved `0x80b99bdc` bevares.
2. Det andet kaldsted ved `0x80b99e60` ændres til `DIAG2`-stopkoden. Selve det andet `USBSpinUp()` og den efterfølgende `MountAllUSB(false)` udføres ikke på denne vej.
3. Den alternative samling ved `0x80b997a4` ændres til `DIAG1`-stopkoden.
4. Begge stopveje kalder `IOS_GetVersion()` og `IOS_GetRevision()` på selve observationstidspunktet. Resultatet vises gennem loaderens eksisterende `SetTextf()` og er derfor ikke afhængigt af registre, som tilfældigvis har overlevet tidligere kald.
5. Markøren vises i 60 sekunder. Derefter kaldes loaderens normale `Sys_BackToLoader()` med oprydning. En uendelig løkke beholdes kun som fejlreserve, hvis returfunktionen uventet returnerer.
6. Uventede returer fra `StartUpProcess::Run()`, hurtigstart og `Sys_LoadMenu()` føres til samme oprydningsvej i stedet for `MainMenu()` eller normal hurtigstart.
7. Følgende tre skrivekald på den planlagte returvej er erstattet med `nop`:

| Kaldsted | Blokeret funktion |
| ---: | --- |
| `0x80b90e10` | `Settings.Save()` gennem `AppCleanUp()` |
| `0x80b91114` | `GameTitles.WriteCachedTitles()` |
| `0x80b9154c` | `Playlog_Delete()` på `Sys_BackToLoader()`’s vej |

De tre funktioner er ikke blokeret globalt. Kun de identificerede kaldsteder er ændret.

## Sådan skal resultaterne læses

| Observation | Hvad den betyder | Hvad den ikke beviser |
| --- | --- | --- |
| `DIAG2 IOS <version> R<revision>` | Kaldstedet `0x80b99e60` blev nået. Den viste IOS og revision blev aflæst umiddelbart før det andet USB-kald skulle have udført. | At `LoadAppCios()` lykkedes, at USB kunne monteres, eller at det andet `USBSpinUp()` ville have lykkedes. Kaldstedet kan nås også efter en fejlet IOS-genindlæsning. |
| `DIAG1 IOS <version> R<revision>` | Samlingen `0x80b997a4` blev nået uden forudgående `DIAG2`. Det andet kaldsted blev ikke observeret på denne kørsel. | At ingen IOS-genindlæsning fandt sted, eller præcis hvilken betingelse der sprang det andet kald over. |
| Anden tekst, ingen markør eller retur uden markør | Observationen er ikke entydig. En anden binærfil, en anden startkæde eller en tidligere fejlvej kan være brugt. | At originalen er fejlfri, at IOS 249 er defekt, eller at USB-maskinellen er defekt. |

Den viste IOS er øjebliksværdien ved stoppet, ikke nødvendigvis IOS under det første USB-forsøg. En markør er derfor et kontrolflowresultat, ikke en komplet USB-diagnose.

## IOS og skrivebeskyttelse

Det forberedte udkast ville kunne udføre loaderens normale midlertidige IOS-genindlæsning og USB-montering før stoppet. Det ville ikke installere eller opgradere nogen IOSversion med vilje. Aktiv IOS kunne derfor ændre sig under kørslen.

**Filskrivebeskyttelse er hverken statisk eller fysisk bevist.** De tre statiske skriveblokker dækker kun tre ud af flere identificerede skrivekaldsteder. Tidlige loaderkald, separate returvarianter, betingede destruktorer og bibliotheksinterne skrivninger er ikke fuldt blokeret eller bevist fraværende. En montering kan også opdatere filsystemmetadata. Derfor er den tekniske konklusion ikke blot manglende fysisk verifikation, men at det aktuelle erstatningsdesign er uegnet til det tiltænkte fysiske forsøg.

Den fastlåste kilde ved commit `e25c4e5b4aecaedafb9597b74f86f3ef1a06b8fb` præciserer en yderligere tidlig og betinget skrivevej. Hvis `CheckFile()` ikke finder en konfigurationssti i første løkke, prøver `FindConfig()`s anden løkke `fopen(..., "wb")` i `apps/usbloader_gx/` og derefter `CreateSubfolder()` plus `fopen(..., "wb")` i `config/`. Dette sker i `Settings.Load()` før de tre blokerede returskrivninger. Om grenen nås afhænger af de faktiske monteringsforsøg og `stat()`-resultater, og den er ikke fysisk observeret. De tre `nop`-ændringer dækker derfor ikke hele opstarten, og udkastet må ikke beskrives som skrivebeskyttet. Den fysiske procedure er efterfølgende afvist; se [FORWARDER.md](FORWARDER.md) og `scripts/start_chain_model.py`.

### Statisk skrivevej i den analyserede DOL

Den uafhængige PowerPC-kontrol har verificeret følgende direkte kald i både den hashfastlåste original og den nuværende diagnostik:

| Formål | Kaldsted | Kaldmål |
| --- | ---: | ---: |
| `Settings.Load()` ved start | `0x80b99620` | `0x80beef0c` |
| Andet direkte kald til `Settings.Load()` | `0x80c62bb0` | `0x80beef0c` |
| `FindConfig()` fra `Settings.Load()` | `0x80beef24` | `0x80beb828` |
| `SetDefault()` fra `Settings.Load()` | `0x80beef2c` | `0x80bec254` |
| `SetDefault()` fra kildeassisteret `Reset()` | `0x80becab0` | `0x80bec254` |
| `FindConfig()` fra kildeassisteret `Reset()` | `0x80becab8` | `0x80beb828` |
| `FindConfig()` fra `Settings.Save()` | `0x80bebadc` | `0x80beb828` |
| `CheckFile()` for apps-stien | `0x80beb8f0` | `0x80c6bc08` |
| `CheckFile()` for config-stien | `0x80beb980` | `0x80c6bc08` |
| `fopen(..., "wb")` for apps-stien | `0x80beba10` | `0x80d81dbc` |
| `CreateSubfolder()` for config-stien | `0x80beba50` | `0x80c6bf3c` |
| `fopen(..., "wb")` for config-stien | `0x80beba74` | `0x80d81dbc` |
| `CreateSubfolder()` i den fælles gemmeimplementering | `0x80bea3ec` | `0x80c6bf3c` |
| `fopen(..., "w")` i den fælles gemmeimplementering | `0x80bea428` | `0x80d81dbc` |

Strengene ved `0x80dc0d18` og `0x80f379d4` er henholdsvis `wb` og `w`. Hele instruktionsområdet `0x80beb828`–`0x80bebac4` i `FindConfig()` er uændret i diagnostikken. `scripts/loader_write_map.py` kontrollerer kaldkæden, begge skrivetilstande, alle registrerede direkte kaldsteder og hele `FindConfig()`-området ved hver devkitPPC-kontrol. Det er et statisk bevis for kodens mulige veje, ikke for at de er udført på Wii’en.

Den udvidede scanning finder tre direkte kald til `FindConfig()`, to til `Settings.Load()` og ni til `Settings.Save()`-indgangsfunktionen ved `0x80bebac8` i originalen. Diagnostikken har otte direkte kald til indgangsfunktionen, fordi kun `AppCleanUp()`-kaldet ved `0x80b90e10` er blokeret. De øvrige otte kaldsteder er nu funktionsidentificeret med den fastlåste kildecommit `e25c4e5b4aecaedafb9597b74f86f3ef1a06b8fb` og kontrollerede maskinkodesekvenser:

| Kaldsted | Identificeret funktion og udløsende vej |
| --- | --- |
| `0x80bd0750` | `PartitionChoice()` indlejret i `MountGamePartition()` efter et partitionsvalg. `WBFS_OpenPart()` kaldes ved `0x80bd0744`, `Settings.partition` tildeles ved `0x80bd074c`, og kilden har `Settings.Save()` på `source/usbloader/MountGamePartition.cpp:102`. |
| `0x80bf9738` | `MenuLanguageSelect()` efter valg af standardsprog. `LoadLanguage(NULL, CONSOLE_DEFAULT)` kaldes ved `0x80bf9730`; kilden er `source/settings/SettingsPrompts.cpp:233-240`. |
| `0x80bf9948` | `MenuLanguageSelect()`s fælles gemmevej efter filfejl eller valgt sprogfil. De alternative `LoadLanguage()`-kald ligger ved `0x80bf9940` og `0x80bf9960`; kilden er `source/settings/SettingsPrompts.cpp:288-308`. |
| `0x80c025e4` | `FlyingButtonsMenu::MainLoop()` ved HOME-knappen, kilde `source/settings/menus/FlyingButtonsMenu.cpp:429-435`. Funktionsindgangen er `0x80c02258`. Basisklassen bruges af `GlobalSettings`, `ThemeMenu` og `HomebrewBrowser`; to direkte basiskald og `GlobalSettings()`-vtable’en er kontrolleret. |
| `0x80c076b8` | Første `GlobalSettings::~GlobalSettings()`-destruktorvariant, kilde `source/settings/menus/GlobalSettings.cpp:45-50`. |
| `0x80c07e28` | Anden slettedestruktorvariant med samme to billedpekere og samme kildedestruktor. |
| `0x80c07f68` | Indlejret `delete Menu` i `GlobalSettings::Execute()`, kilde `source/settings/menus/GlobalSettings.cpp:53-66`. |
| `0x80c62b70` | `GameBrowseMenu::MainLoop()` ved udtrykkelig SD-genmontering, kilde `source/menu/GameBrowseMenu.cpp:979-1003`. Sekvensen fortsætter med SD-afmontering og -montering, `Settings.Load()` ved `0x80c62bb0` og `LoadLanguage()` ved `0x80c62be4`. |

Deres fælles gemmeimplementering ved `0x80bea3ac` og dens to skrivekald er uændrede. `scripts/loader_write_map.py` kontrollerer nu også funktionskanterne og fire pegere i `GlobalSettings()`-vtable’en ved `0x80dca9e8`. Vtable’en peger på begge destruktorvarianter, på `FlyingButtonsMenu::MainLoop()` ved offset `0x34` og på `ShowMenu()` ved offset `0x3c`.

De direkte kaldkanter afgrænser den planlagte hovedvej:

- `MainMenu()` ved `0x80b98794` har kun én direkte kalder, `main` ved `0x80b98c38`. Efter `StartUpProcess::Run()` leder diagnostikkens instruktion ved `0x80b98c2c` til `CLEANUP`, før dette kald kan udføres.
- `GlobalSettings::Execute()` og `GameBrowseMenu::Execute()` har hver kun `MainMenu()` som direkte kalder. `MenuLanguageSelect()` har kun kaldstedet `0x80c049e0` i `GuiSettingsMenu::GetMenuInternal()` som direkte kalder.
- Originalens tre direkte kald til `MountGamePartition()` kommer fra `MainMenu()` ved `0x80b98a5c`, hurtigstart ved `0x80b99eec` og `GameBooter::BootGame()` ved `0x80bce89c`. Den sidste sekvens kalder først `IOS_GetVersion()` og `LoadGameCios()` og svarer til `source/usbloader/GameBooter.cpp:302-308`. Diagnostikken har kun kaldstederne fra `MainMenu()` og `GameBooter::BootGame()` tilbage, fordi hurtigstartsområdet er erstattet af observationskoden.
- Originalens `QuickGameBoot()` har kun kaldstedet `0x80b9a3b4` som direkte kalder. Diagnostikken leder netop dette kald til `CLEANUP` og har derfor ingen direkte kalder til den gamle hurtigstartindgang.

De registrerede direkte menu- og spilstartskaldkanter til de otte gemmesteder er dermed ikke en del af den planlagte observationsvej før `DIAG1`/`DIAG2` eller efter markørens planlagte retur. Det er en statisk afgrænsning af de kontrollerede kaldkanter, ikke et bevis for hele den indirekte kaldgraf.

Oprydningen er kontrolleret separat. `Sys_BackToLoader()` ved `0x80b914d8` kalder `AppCleanUp()` ved `0x80b90dc0` fra `0x80b914f4` og fortsætter med den indlejrede `ExitApp()`-sekvens, herunder `WBFS_CloseAll()`, `DeviceHandler::DestroyInstance()` og `USB_Deinitialize()`. De tre eksisterende `nop`-ændringer blokerer kun de identificerede kaldsteder til `Settings.Save()`, `GameTitles.WriteCachedTitles()` og én `Playlog_Delete()`-variant. Øvrige destruktorer, virtuelle kald og bibliotheksinterne skrivninger er ikke fuldt auditeret.

### Separate returveje til `Sys_BackToLoader()`

Den reproducerbare scanning af relative direkte `bl`-kald finder syv kaldsteder i originalen. Diagnostikken har desuden det nye kald fra `CLEANUP` ved `0x80b99f14`:

| Kaldsted | Kildeassisteret eller maskinkodeidentificeret vej |
| ---: | --- |
| `0x80b999f8` | `StartUpProcess::Execute()` efter fejlet `LoadAppCios()`, kilde `source/StartUpProcess.cpp:249-253`. |
| `0x80b99d8c` | `StartUpProcess::Execute()` efter manglende AHB-adgang, kilde `source/StartUpProcess.cpp:255-259`. |
| `0x80bcd220` | Kildeassisteret `GameBooter::BootNeek()`-fejlvej, kilde `source/usbloader/GameBooter.cpp:1882-1883`. |
| `0x80bceec4` | `GameBooter::BootGame()` når applikationsindgangspunktet er nul, kilde `source/usbloader/GameBooter.cpp:423-427`. |
| `0x80bcf04c` | `GameBooter::BootGame()` efter `SetupDisc()`-fejl, kilde `source/usbloader/GameBooter.cpp:359-361`. |
| `0x80c0bc64` | Neek-vejen i `FeatureSettingsMenu::GetMenuInternal()`, kilde `source/settings/menus/FeatureSettingsMenu.cpp:737-757`. |
| `0x80c5a18c` | `BootHomebrew()` efter `fread()`-fejl, kilde `source/homebrewboot/BootHomebrew.cpp:170-175`. |

De to startfejlveje kan omgå begge markører. Menu-, spilstart- og homebrewvejene er ikke en del af den planlagte markørvej, men deres eksistens viser, at `Sys_BackToLoader()` ikke er en entydig observationshændelse. Scanningen er ikke et bevis for fuld indirekte nåbarhed.

### Otte `Playlog_Delete()`-kaldsteder

`Playlog_Delete()` ved `0x80c8d254` har otte direkte kaldsteder, fordi `ExitApp()` er indlejret i flere funktioner:

| Kaldsted | Indeholdende vej |
| ---: | --- |
| `0x80b911ec` | Den selvstændige `ExitApp()`-indgang ved `0x80b9119c`. |
| `0x80b91258` | `Sys_Reboot()` ved `0x80b91204`. |
| `0x80b912f0`, `0x80b91370`, `0x80b913f8` | Tre compilergenererede nedlukningsvarianter i området `0x80b91274`–`0x80b91417`, svarende til `_Sys_Shutdown()` og dens offentlige varianter. |
| `0x80b914d0` | `Sys_LoadMenu()` ved `0x80b91418`. Diagnostikken omdirigerer denne direkte indgang til `CLEANUP`. |
| `0x80b9154c` | `Sys_BackToLoader()` ved `0x80b914d8`. Dette er det eneste af de otte kaldsteder, som er erstattet med `nop`. |
| `0x80b9161c` | `Sys_LoadHBC()` ved `0x80b91554`. |

Diagnostikken har derfor syv direkte `Playlog_Delete()`-kaldsteder tilbage. `Playlog_Delete()` bruger en separat IOS-skrivevej, og de syv resterende steder kan ikke dækkes af blokeringen ved `0x80b9154c`.

### Betingede `NewTitles()`-skrivninger

`AppCleanUp()` kalder `NewTitles::~NewTitles()` ved `0x80bf82fc` fra `0x80b90f64`. Destruktoren læser `isDirty` ved objekt-offset 8. Hvis feltet er forskelligt fra nul, formateres stien med `GameTimestamps.txt` ved `0x80dc8afc`, og `fopen(..., "wb")` kaldes ved `0x80bf8394`. Der skrives med formatstrengen `%.6s:%lld\n` ved `0x80dc8b10`. Dette er en reel betinget skrivevej, som ikke blokkeres af de tre ændringer.

Den selvstændige `NewTitles::Save()` ved `0x80bf8934` har samme `isDirty`-betingelse og et `fopen(..., "wb")`-kald ved `0x80bf898c`. `NewTitles::Reload()` ved `0x80bf840c` indeholder både en betinget skriveåbning ved `0x80bf8664` og en senere læseåbning med `rb` ved `0x80bf84c0`. Konstruktøren ved `0x80bf8700` initialiserer `isDirty` til falsk og bruger et halékald ved `0x80bf8710` til `Reload()`. Det beviser ikke en skrivning ved selve den første konstruktion, men en senere `Reload()` kan skrive, hvis objektet er blevet dirty.

Konstruktøren har syv registrerede direkte kaldsteder. Det kan derfor ikke konkluderes, at objektet altid oprettes først under spilistefiltrering, og dets tilstand på den planlagte observationsvej er ikke bevist. `GameList::LoadUnfiltered()` ved `0x80bd4d1c` kalder `NewTitles::Save()` ved `0x80bd4dd0`; `GameList::FilterList()` har de to øvrige direkte gemmekald ved `0x80bd4910` og `0x80bd4a5c`. Kildestedernes `CheckGame()` kan sætte `isDirty`, når en titel ikke findes i den tidligere liste.

### Hurtigstartens direkte skrivekæde

Originalens hurtigstart har følgende kontrollerede direkte kæde:

```text
QuickGameBoot()
  0x80b99eec -> MountGamePartition()
  0x80bd0458 -> GameList::LoadUnfiltered()
  0x80bd4dd0 -> NewTitles::Save()       betinget af isDirty
  0x80b99f60 -> GameStatistics.GetPlayCount()
  0x80b99f70 -> GameStatistics.SetPlayCount()
  0x80b99f78 -> GameStatistics.Save()
  0x80bfb46c -> CreateSubfolder()
  0x80bfb4a8 -> fopen(..., "w")
  0x80b99fa0 -> GameBooter::BootGame()  halékald
```

`GameStatistics.Save()` udføres, når det søgte spilheader er fundet. `NewTitles::Save()` er betinget af `isDirty`. Diagnostikken omdirigerer den direkte hurtigstartindgang fra `0x80b9a3b4` til `CLEANUP`, men den efterladte hale og alle ni direkte kaldsteder til `GameStatistics.Save()` findes stadig. Indirekte indgange er ikke bevist fraværende. `scripts/loader_write_map.py` kontrollerer nu både almindelige kald og halékald, så `0x80b99fa0` ikke længere overses.

`Reset()`-identiteten ved `0x80beca9c` er kildeassisteret: funktionen kalder `SetDefault()`, derefter `FindConfig()` og deler til sidst gemmeimplementationen med `Settings.Save()`-indgangsfunktionen. Den fulde nåbarhed af `Reset()` og alle indirekte kald er stadig ikke bevist.

En sikker blokering kan ikke bestå af blot `nop` ved de to tidlige filkald. Returværdien i `r3` bruges til `found` og den efterfølgende lukning, så en fjernet instruktion kan efterlade en vildfaren værdi. `CreateSubfolder()` er et separat skrivekald, og `FindConfig()` bruges også af `Settings.Save()` og `Reset()`. At springe `Settings.Load()` over ville desuden kunne ændre den senere IOS-genindlæsning og dermed `DIAG2`-grenens betydning. Kaldkantskontrollen afgrænser bestemte direkte veje, men fjerner hverken den tidlige skrivevej, de separate returvarianter eller usikkerheden om indirekte oprydningskald. Der er derfor ikke genereret en ny diagnostisk DOL. Det eksisterende artefakt beholdes kun til offline gennemsyn, og den fysiske erstatningsprocedure er fagligt afvist.

Destinationsscriptet sikkerhedskopierer og sammenligner alle almindelige filer øverst i `apps/usbloader_gx`. Det hasher ikke rekursivt alle undermapper og ikke andre medier. En forskel i de overvågede filer vil blive rapporteret, men fravær af forskelle beviser ikke, at der ikke er skrevet andre steder.

## Det forkastede installationsdesign

En separat diagnostikappmappe blev ikke valgt, fordi loaderens `Resources`- og konfigurationsstier ikke var fuldt afklaret. Det forberedte udkast brugte derfor en midlertidig erstatning af:

```text
/run/media/cric/disk/apps/usbloader_gx/boot.dol
```

**Denne erstatning må ikke foretages.** Det genbrugte den eksisterende loadermappes ressourcer og konfiguration. Den nye medieoplysning gør filen til en mulig SD-fallback i referenceforwarderens model, når `usb1`-stien fejler. Det er stadig ikke bevist, at denne fil tilhører den fysiske startkæde, som fejler mod GX-menu2, eller at den anvendte forwarder følger referencemodellen. En manglende markør kan derfor være uden bevisværdi om den oprindelige fejl.

Før en erstatning ville scriptet kræve den præcise originalhash og diagnostikhash. Det ville oprette en unik `loaderobservation-backup-…`-mappe og kopiere alle almindelige filer øverst i loadermappen. Symbolske links afvises. Den planlagte gendannelse ville:

- tilbageføres ændrede eller manglende sikkerhedskopierede filer atomart;
- flyttes nye almindelige filer til backupmappens `nye-filer` i stedet for at blive slettet;
- bevares backupmappen og en `efter-gendannelse.json`-rapport;
- afvises en ukendt nuværende `boot.dol`-hash uden ændringer.

Gendannelse overskriver ændringer i de sikkerhedskopierede topniveaufiler. Derfor må loaderen ikke bruges, og filer må ikke redigeres mellem installation og gendannelse.

## Licens og proveniens

Upstreamdepotet har ingen licensfil i roden på den fastlåste kildecommit og ingen registreret samlet licens i depotsmetadata. De undersøgte kildefiler har forskellige licenshoveder, herunder en udtrykkelig tilladelse til videredistribution i `fileops.cpp` og separate licenser for andre komponenter. Det er ikke tilstrækkeligt til at erklære hele den afledte DOL klareret til videredistribution.

Depotet er offentligt. Den afledte DOL medtages derfor kun i et udkast til pull request, så den kan gennemses teknisk og licensmæssigt, herunder retten til videredistribution. Udkastet er ikke en vurdering af, at rettighederne er klareret. Artefakten må ikke flettes til `main`, frigives som en erstatning for originalen eller videredistribueres som upstream USB Loader GX. Der er ikke pushet noget til `wiidev/usbloadergx`.

## Udførte kontroller

Følgende kontroller er kørt uden fysisk Wii-eksekvering:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_loaderobservation.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/kontroller_loaderobservation_ppc.py
(cd loaderobservation/artefakter && sha256sum -c SHA256SUMS)
```

Den seneste lokale kontrol omfatter 18 eksisterende portable tilfælde plus 17 skrivevejstilfælde, byteidentisk gengenerering fra den fastlåste original og uafhængig PowerPC-disassemblering. Testløberen melder `LoaderSkrivevejtests: 17 tilfælde OK`. Kontrollen har bestået mod begge fastlåste DOL-filer med 51 kaldkanter, 19 kaldmængder, tre halékald, fire vtable-pegere og fire identifikationsinstruktioner. Den bekræfter blandt andet syv/otte direkte `Sys_BackToLoader()`-kald, otte/syv `Playlog_Delete()`-kald, ni/ni `GameStatistics.Save()`-kald, tre/tre `NewTitles::Save()`-kald og syv/syv `NewTitles()`-konstruktørkald i original/diagnostik. Begge PowerPC-kontroller og alle syv artefaktnøglesæt er kørt lokalt uden fysisk Wii-eksekvering. Loggen markerer udtrykkeligt yderligere ublokerede skriveveje, manglende fuld indirekte nåbarhed og `Erstatningsdiagnostikken: UEGNET TIL FYSISK EKSEKVERING`.

[CI-kørsel 53300840874](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/actions/runs/53300840874) har bekræftet checkpoint `1b719dae3abe512a00a534d4b626ee189a3a0a90` med 17 skrivevejstests, de nye kaldmængder, de ublokerede skriveveje og markeringen `Erstatningsdiagnostikken: UEGNET TIL FYSISK EKSEKVERING`. Det er en statisk bygge- og testbekræftelse, ikke en fysisk proceduregodkendelse. Den ældre [CI-kørsel 53295029366](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/actions/runs/53295029366) bekræftede checkpoint `e1487d2ad3390ec3e24e4cd8dc8d4ae1ede18a0d` med elleve skrivevejstests og dækker ikke de nye fund. De fastlåste rå adresser for destinationsscriptet og den diagnostiske DOL blev efter det ældre push hentet igen og bestod de dokumenterede SHA256-kontroller.

Kompilering, tests og disassemblering beviser ikke fysisk start, normal retur, filskrivebeskyttelse eller at den analyserede fil er den aktivt anvendte loader.

## Tidligere fysisk procedure — afvist og må ikke udføres

**Hele dette afsnit er historisk dokumentation af det forkastede design og er ikke en handlingsanvisning. Trin og kommandoblokke må ikke udføres.** En ny vurdering ville kræve et separat design samt udtrykkelig risiko- og licensgodkendelse. Det aktuelle udkast har utilstrækkelig skriveafgrænsning, midlertidig IOS-genindlæsning, mulig hård strømafbrydelse som fejlreserve og uafklaret videredistributionsret.

### Trin 1: Forbered mediet på Fedora

1. Sluk Wii-konsollen helt.
2. Tilslut mediet med `apps/usbloader_gx` til Fedora-computeren. Det forventede monteringspunkt er `/run/media/cric/disk`.
3. Åbn en terminal på Fedora-computeren.
4. Kør hele denne blok for at hente det fastlåste script, kontrollere dets SHA256 og lave en skrivebeskyttet statuskontrol:

```bash
script_commit=b5fa2cba20741b300e328f4e691c16a5250ce0dc &&
script_sha=80a30c6d43d81a8f1be83f7cad549b74f6143776ed6d972514e8eb7d124500ea &&
script="/tmp/loaderobservation_destination-$script_commit.py" &&
curl -fsSL "https://raw.githubusercontent.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/$script_commit/scripts/loaderobservation_destination.py" -o "$script" &&
printf '%s  %s\n' "$script_sha" "$script" | sha256sum -c - &&
python3 "$script" kontrol --medie /run/media/cric/disk
```

5. Kontrollér, at uddata viser `Status: ORIGINAL`, `Backupmapper: 0` og `Ingen filer er oprettet, ændret eller slettet`. Hvis noget andet vises, eller kommandoen fejler, må de næste trin ikke udføres. Bevar fejlteksten til den stokastiske symbolsyntetisator.

### Trin 2: Lav backup og midlertidig erstatning

6. Kør kun efter et godkendt procedurvalg:

```bash
python3 /tmp/loaderobservation_destination-b5fa2cba20741b300e328f4e691c16a5250ce0dc.py installer --medie /run/media/cric/disk --godkend
```

7. Scriptet henter selv den diagnostiske DOL fra artefaktcommit `5179fb0661f111dd8f1906a49779fad2cfd5222c` og kontrollerer begge hashes. Notér den viste backupmappe og kontrollér `MIDLERTIDIG ERSTATNING KLAR`.
8. Hvis kommandoen fejler, må Wii ikke startes. Hvis en backupmappe blev vist, køres gendannelse med kommandoen i trin 18. Hvis ingen backupmappe blev oprettet, stoppes forløbet, og fejlteksten sendes til den stokastiske symbolsyntetisator.

### Trin 3: Afmonter og start observationen

9. Kør denne blok for at afmontere mediet, før det flyttes:

```bash
media=/run/media/cric/disk &&
source=$(findmnt -T "$media" -n -o SOURCE) &&
test -n "$source" &&
printf 'Afmonter %s fra %s\n' "$source" "$media" &&
udisksctl unmount -b "$source"
```

10. Hvis blokken fejler, må mediet ikke fjernes. Bevar fejlteksten og stop forløbet.
11. Flyt mediet tilbage til Wii. Tilslut alle de lagermedier, som normalt bruges ved den fejlfuld start, i deres sædvanlige porte. Foretag ingen portskift.
12. Tænd Wii og start på **præcis samme måde**, som normalt fører til GX-menu2. Vælg ikke GX-menu1. Ændr ingen indstillinger, og tryk ikke på **B** eller **RESET**.
13. Vent op til 90 sekunder. Hvis `DIAG1` eller `DIAG2` vises, tages ét fotografi med hele markørteksten og både IOSversion og revision synlige.
14. Lad markøren stå i 60 sekunder. Loaderen skal derefter selv rydde op og returnere. Tryk ikke på nogen knapper under visningen.
15. Hvis der ikke kommer en markør inden 90 sekunder, eller skærmen fryser, er den normale retur ikke observeret. Fejlreserven er at holde **Wii-konsollens POWER-knap** inde, indtil konsollen slukker. Brug ikke **RESET** og ikke fjernbetjeningens POWER. En hård afbrydelse kan beskadige FAT-filsystemet og er en væsentlig grund til, at hele proceduren kræver særskilt godkendelse.
16. Hvis loaderen returnerer til en menu, navigeres der ikke videre. Sluk Wii normalt med et kort tryk på konsollens POWER-knap. Brug ikke loaderen efter observationen.

### Trin 4: Gendan og kontrollér

17. Tilslut mediet med loadermappen til Fedora igen, og vent til det er monteret som `/run/media/cric/disk`. Hvis stien ikke findes, må intet andet medie vælges. Stop og rapportér den viste fejl.
18. Kør gendannelse og derefter skrivebeskyttet kontrol:

```bash
script=/tmp/loaderobservation_destination-b5fa2cba20741b300e328f4e691c16a5250ce0dc.py &&
python3 "$script" gendan --medie /run/media/cric/disk &&
python3 "$script" kontrol --medie /run/media/cric/disk
```

19. Kontrollér `GENDANNELSE KLAR`, den viste originalhash for `boot.dol` og efterfølgende `Status: ORIGINAL`. Backupmappen skal bevares og må ikke slettes.
20. Afmonter mediet med blokken fra trin 9, før det fjernes.
21. Send ét fotografi af markøren, eller skriv `INGEN MARKØR`, samt uddata fra installation, gendannelse og kontrol. Medtag især listen over gendannede og nye filer. Der skal ikke uploades DOL-filer eller ziparkiver.

## Næste afgrænsning

Den statiske kontrol har nu registreret ni direkte `Settings.Save()`-kaldsteder, syv originale direkte kald til `Sys_BackToLoader()`, otte `Playlog_Delete()`-kaldsteder, ni `GameStatistics.Save()`-kaldsteder, tre direkte `NewTitles::Save()`-kaldsteder og syv `NewTitles()`-konstruktørkaldsteder. Det afgør det aktuelle designspørgsmål: Erstatningsdiagnostikken kan ikke beskrives som tilstrækkeligt skriveafgrænset og skal ikke bruges på Wii’en. Den planlagte markørvej er heller ikke bevist fri for `NewTitles()`-tilstand eller indirekte oprydningsskrivninger.

Næste nyttige arbejde er en offline kravspecifikation for et separat og væsentligt mindre diagnostikdesign, som ikke erstatter loaderens `boot.dol`, ikke genbruger loaderens oprydning og ikke forudsætter IOS-genindlæsning eller filskrivning. Et sådant design er hverken bygget, licensvurderet eller godkendt til fysisk eksekvering. Eventuelle USB-læsninger og monteringseffekter skal vurderes separat. Fulde indirekte kaldgrafer og bibliotheksinterne skrivninger er stadig ikke bevist. Der bestilles ingen fysisk handling i dette checkpoint. Prototype A’s senere tekniske port er stadig en vellykket eksisterende `GRFP04` RVM1-eksportpilot efterfulgt af de relevante kontraktmålinger, men den må ikke forveksles med en loaderobservation. Coversporet holdes adskilt, og samarbejdsudvidelse, prototype B og indholdsudvidelse forbliver lukkede bag deres egne porte.
