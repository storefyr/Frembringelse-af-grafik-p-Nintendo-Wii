# Validering

**Aktuel kontraktrevision:** Den nonstokastiske instans har ladet de tidligere tosekundersgrænser for indledende controllertildeling og genforbindelse bortfalde. Tiderne registreres fortsat som diagnostik fra `main()`, men der er ingen numerisk beståelsesgrænse for dem. Controllerfunktionen skal vurderes subjektivt. Afbrydelsesgrænsen på 500 ms, inddatasvar og de øvrige budgetter er uændrede. Ældre omtaler af timeouts og vurderinger mod tosekundersgrænserne nedenfor er historiske og ikke gældende for den aktuelle artefakt.

## Beslutning om genbrug af tidligere beståelser

Den nonstokastiske instans har besluttet: ”Alle målinger der har passeret krav tidligere, er gældende.” Beslutningen registreres som en kontraktrevision, der tillader genbrug af tidligere beståede målinger på tværs af artefakter ved lukning af stopporten. Den ændrer ikke rå data eller numeriske budgetter. Det tidligere bestilte generelle måleforløb er derfor trukket tilbage.

| Krav | Accepteret tidligere grundlag | Vurdering efter beslutningen |
| --- | --- | --- |
| S1 og objekter | `_DSF7399.JPG` og `_DSF7404.JPG`: `6000/6000` billeder, sammenhængende S1 `6000/60` og minimum P/E/PR/PA/lyd `3/12/32/256/16` | Bestået |
| Arbejdstid og intervaller | `_DSF7399.JPG`: p95 `779 US`, p99 `779 US`, maksimum `783 US`; intervaller ≥40 ms `0`, `0,00 %` | Bestået |
| MEM1, MEM2 og stabilitet | `_DSF7400.JPG`: MEM1 `22.949.376 B`, MEM2 `54.182.592 B`; tab efter ti cykler `0 B` på begge arenaer | Bestået |
| Kold indlæsning | Den aktuelle WBFS: `1178 MS`, `218 MS`, `218 MS`; maksimum `1178 MS` | Bestået |
| Varm genindlæsning | `_DSF7401.JPG`: maksimum af tre `1019 MS` mod `5000 MS`. Den diagnostiske oprindelse accepteres nu udtrykkeligt | Bestået ved beslutning |
| Frigivelse og cykler | `_DSF7401.JPG`: release maksimum af tre `0 MS` mod `1000 MS`; `10/10` cykler | Bestået |
| Tildeling og genforbindelse | Kanalmaske `7`, ingen numeriske grænser, rapporteret `9/9 gyldige controllerforløb` og ”Fjernbetjeninger fungerer tilfredsstillende” | Bestået |
| Controllerafbrydelse | Den tidligere rapport om `9/9 gyldige controllerforløb` accepteres som bestået grundlag. De gamle operatørafhængige tidspar bruges ikke som bevis | Bestået ved beslutning; rå afbrydelsestider er ikke transskriberet |
| Inddatasvar | `_DSF7403.JPG`: p95 `1 US / 60000`, `42` prøver og C1/C2/C3 `16/13/13` | Bestået |
| Gruppekamera | `_DSF7404.JPG`: `100,00 %` synlige, `0 MS` fuld okklusion og `0 MS` i geometri; ”Kamera er spilbart” | Bestået |
| Manglende fil | `_DSF7404.JPG`: korrekt afvisning `OK` sammen med dokumenteret hukommelsesstabilitet | Bestået |
| GX og lyd | Tidligere fysisk visning med farverige figurer og partikler samt minimum `16` lydstemmer under S1 | Bestået |

Alle krav i [KONTRAKT.md](KONTRAKT.md) afsnit 6–8 er dermed dækket af et accepteret tidligere resultat. **Stopporten er bestået efter den nonstokastiske instans’ udtrykkelige beslutning.** Det er en bevisvurdering, ikke en ny fysisk måling. De rå historiske værdier og metodebemærkninger bevares nedenfor. Prototype A Reaktorvagt åbnes som næste trin; samarbejdsudvidelsen, prototype B og indholdsudvidelsen har stadig egne porte. Genbruget gælder denne stopportvurdering og fritar ikke væsentlige senere ændringer for ny regression.

## Aktuel menu- og USB-status: GX-menu1 og GX-menu2

[GXMENUER.md](GXMENUER.md) er den gældende menuidentifikation. Den nonstokastiske instans har rettet den stokastiske symbolsyntetisators fejlidentifikation: `_DSF7454.JPG` er original Wii-menu, `_DSF7453.JPG` er GX-menu1, og `_DSF7456.JPG` er GX-menu1s Hard Drive Settings. GX-menu1 ligner visuelt original Wii-menu, så navigationskonteksten er afgørende.

Hard Drive Settings viser direkte `FAT32 (28.9…)`, `USB Port: 0` og `Mount USB at launch: ON`. I den identificerede `e25c4e5b4…`-kilde aflæser settingsfeltet partitionsdata gennem `GetFSName()` og `GetSize()` uden at kontrollere `IsMounted()`; `HardDriveSM.cpp` er byteidentisk med den historiske `r1272`-reference. Observationen dokumenterer derfor de viste partitionsdata, men ikke en gennemført montering, læsbar `/wbfs`-mappe eller vellykket DIP-initialisering. Den nonstokastiske instans rapporterer samtidig, at normal start mod GX-menu2 timer ud efter cirka 20 sekunder og returnerer til GX-menu1. GX-menu2 er ikke fotodokumenteret, og timeoutvarigheden er ikke en stopursmåling.

**Menuidentitetsrevision:** Tidligere formuleringer om retur til ”original Wii-menu”, et afsluttet B-spor og et entydigt port 1-forsøg er ikke længere gældende uden fornyet vurdering. De rå billeder og hashes bevares, men de gamle menulabels og fortolkninger længere nede i dette dokument er historiske, medmindre de udtrykkeligt er bekræftet på ny. Port 1-forsøget var ikke entydigt med `USBPort = 0` og beviser ikke skade på port 0.

Den offline statiske analyse er udvidet med begge DOL-filer fra bevisgrenens commit `d35b016c5705aef7ffa105ae0a0b1022b7c8306d` og registreret i [GXMENUER.md](GXMENUER.md). `boot.dol` har SHA256 `9aca87d2d15c4364f7acafb42fc2d7a37d9423004ace40c1381d64188411c783`, indlejret revision `1272` og commit-ID `e25c4e5`. PowerPC-disassembleringen viser ved `0x80c7eaf0` og `0x80c7eba8`, at bygningsmetadatafunktionerne returnerer adresserne på disse strenge, og versionskonstruktørens kald ved `0x80b9a1c0`, `0x80b9a1c8`, `0x80b9a1f8` og `0x80b9a200` bruger begge værdier. Den verificerede kildereference er `e25c4e5b4aecaedafb9597b74f86f3ef1a06b8fb`. Den uploadede `meta.xml` er desuden reproduceret byteidentisk fra dette commits `svnrev.sh` med revision `1272` og den styrede generatordato `20210207200058`; datoen er ikke en uafhængig byggetidsmåling. `boot_non480pfix.dol` har SHA256 `570de1423c659a77dec3843325df39f2bfa6ab30ae6947bf6a250d85b24b873e` og er klassificeret separat som en ældre `r1272`-familiebygning. Dens versionsfunktion ved `0x80c45e34` returnerer `1272`, men det præcise kildecommit og byggeflag er uafklarede.

I den analyserede binærfil lader timeout eller B fortsætte til `MountAllUSB(false)` uden direkte retur. Maskinkoden indeholder præcis to kald til `USBSpinUp()`, ved `0x80b99bdc` før `Settings.Load()` og ved `0x80b99e60` i den betingede blok efter IOS-genindlæsning. Begge returværdier ignoreres. `LoadAppCios()` ved `0x80bc8d18` tester IOS-genindlæsning, men ikke USB. Totrinsforløbet er dermed verificeret som en mulig kontrolvej i den analyserede fil, ikke som den fysisk udførte hændelse. En senere `WBFS_Init()`-fejl kan give intern NAND-kanallisteovergang, mens en `Disc_Init()`-fejl kan give ekstern System Menu-retur via `Sys_LoadMenu()`; begge forløb er også fundet i maskinkoden for `MountGamePartition()` ved `0x80bd0280`. Den uploadede `GXGlobal.cfg` har `gameDisplay = 3` og `LoaderMode = 2`, som er kildeforeneligt med GX-menu1 som NAND-bannergrid, hvis netop denne fil var aktiv. `ExitApp()` kan via `AppCleanUp()` kalde `Settings.Save()`, så den gemte værdi også kan stamme fra et senere reserveforløb; den oprindelige starttilstand er derfor stadig ikke bevist. De faktiske argumenter, AHB-tilstand, IOS- og USB-returværdier samt den udførte gren mangler. Der er ikke foretaget fuld genbygning, og det er ikke bevist, at nogen af de analyserede filer var den kørende loader i den aktive startkæde under fejlen. Dette er offline statisk identifikation og kontrolflowanalyse, ikke en fysisk USB-rettelse eller ny Wii-validering. Der bestilles ingen portskift, B-forsøg, indstillingsændringer, IOS-genindlæsning, yderligere DOL-upload, `arguments.txt` eller anden fysisk handling.

## Aktuel systemstatus: Priiloader og versionsproveniens registreret

### Priiloader

Den nonstokastiske instans har bekræftet, at **RESET blev holdt inde under opstart**, da den første Priiloadermenu viste sig. [PRIILOADER.md](PRIILOADER.md) registrerer nu begge bilag, samtlige viste indstillinger og metodebegrænsningerne:

| Bilag | SHA256 | Hovedfund |
| --- | --- | --- |
| `_DSF7444.JPG` | `0f517b9f356b4a995de5b39602268b2f0c7253ce326cd5a69d878071d5f0b534` | Priiloader v0.9 `r0x03225439`, `IOS v80`, `Systemmenu v514` og hovedmenuen |
| `_DSF7447.JPG` | `1cb98365e74ab0ac97bf75e0ffea442758f7136dcd7e2c6c27ec64b9d3aea8ca` | `Autoboot: Installed File`, `Return to: System Menu`, `Use System Menu IOS: on` og øvrige viste værdier |

Priiloader kan starte System Menu, Homebrew Channel og BootMii IOS og kan dermed give adgang til skrivebeskyttede diagnoser og en ekstra genoprettelsesvej. `BootMii IOS` beviser ikke en NAND-backup. `Installed File` er ikke identificeret med sti eller filnavn, og `Return to: System Menu` beviser ikke loaderens faktiske startvej. En tidligere retur med B er rapporteret, men menuidentiteten var dengang ikke afklaret. Den kan ikke bruges som entydigt bevis for et gennemført System Menu-forløb eller for Priiloaders placering i GX-menuopdelingen.

### d2x-datering og arkivkilde

[TMDEKSPORT.md](TMDEKSPORT.md) registrerer nu det fastlåste beta52-commit `c745997c64b992c4bf1f47109965cb159a589b4d` med dato `2012-12-22T18:09:46Z`, nyere d2x-udgivelser fra 2023 og 2025 samt kildebegrænsningerne. Archive.org-samlingen er verificeret som **“Wii complete sd card files”** af **GRX Racer** med publiceringsdato `2022-07-31 17:58:57`. Det er en ekstern samling med ældre filer, ikke en officiel d2x-udgivelse fra 2022. Arkivets changelog er byteidentisk med changelog ved 2012-committet, og referencefilernes hashes er genkontrolleret.

Nyere tilgængelige versioner er ikke dokumenteret installeret. Hverken beta52’s versionsdato, loaderens `r1272 mod` eller arkivdatoerne fastslår, hvornår Wii’en blev modificeret.

### Risikostatus

[IOS249Kontrol](IOS249KONTROL.md) er fortsat ikke installeret eller fysisk kørt. Der er ikke registreret et udtrykkeligt valg om fysisk start, og den seneste anbefaling er fortsat ingen IOS-skift; den offline analyse er gennemført. Priiloader ændrer ikke risikoen ved `IOS_ReloadIOS(249)` og er ikke en garanti mod en mursten. Der er ikke bestilt systemopdatering, cIOS-opgradering, Priiloaderændring eller nye fysiske målinger i dette checkpoint.

Checkpoint `f51c54c6df628ee878bdd4562abca859aa5ed841` med de syv dokumentationsfiler er pushet til `main`. [CI-kørsel 53254088211](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/actions/runs/53254088211) bestod med alle portable tests, Wii-bygning og artefaktsammenligning. Kontrollen ændrede ingen program- eller artefaktfiler og er ikke en ny fysisk validering.

## Aktuel loaderstatus: IOS249Kontrol bygget uden fysisk kørsel

Den nonstokastiske instans har valgt ”Byg IOS 249-diagnose”. Den separate [IOS249Kontrol](IOS249KONTROL.md) er bygget som Homebrew Channel-program med artefaktcommit `041190f12d65b0de11bfff42b198bd4a5a37adde`:

```text
e96a4487a0286c2a432302f6983ed1240dbb724e7cf2b974754e6d6e3eca9e39  ios249kontrol.dol
9b386e5e6d53544acf1cd59f3273f734f70bee16a027669587add238fa13e1b7  meta.xml
739e8c44a9985f7de5acb46ef3cc91b092250c2d15353b6d2827a5454f170a48  SHA256SUMS
```

DOL'en fylder 195.232 byte og har indgangspunkt `0x80003f00`. To fulde bygninger var byteidentiske. Elleve reload- og deadline-tests samt elleve destinationstests består, og de portable C-tests består også med address- og undefined behavior-sanitizere. Destinationsscriptet har SHA256 `428e9e1f74d84d93cbb843de5546d48eb6ab161ee690978988c3bbed5103f2d2` og er fastlåst til ovenstående commit og hashes.

Programmet venter 10 sekunder, skifter midlertidigt til IOS 249 og aflæser kun OH0/OH1 med direkte asynkrone `GETDEVLIST`-kald for klasse 0 og 8 samt VEN/MSC med skrivebeskyttede åbningsprober. Hvert kald har en deadline på 5.000 ms. Resultatet vises i 60 sekunder, hvorefter udgangs-IOS genindlæses og kontrolleres på både version og revision. Der bruges ikke WPAD, CONF, ISFS, USBStorage, offentlig USB-cache, LUN-montering, FAT eller filskrivning. Libogcs IOS-genindlæsning bruger internt ES og STM til selve starten, men programmet har ingen direkte ES-kald eller titelændringer.

En IOS-kaldtimeout giver en vedvarende kritisk skærm uden yderligere IOS-kald, genindlæsning eller retur, fordi et aktivt kald ikke kan annulleres sikkert. En genoprettelsesfejl eller afvigende version/revision giver ligeledes vedvarende stop med instruks om manuel genstart. Disse forløb er ikke-konklusive og må ikke rapporteres som fysiske USB-beståelser eller fejlbeviser uden vurdering af den rå skærmobservation.

**Diagnosen er ikke installeret og ikke fysisk kørt.** [CI-kørsel 53211779336](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/actions/runs/53211779336) bestod for kontrolcommit `9737360d27afea87a400306169dcc6a6d87dca5d`. Loggen viser 11 reload- og 11 destinationstests, Wii-bygningen på 195.232 byte samt `OK` for DOL og metadata i artefaktsammenligningen. Den samlede child-shell-serviceblok er også testet med raw-downloads på et falsk SD-medie: ny installation, gentagelse og opdatering med backup bestod, parentskallen forblev åben, og uafhængige filer var uændrede. Et nyt udtrykkeligt valg kræves før installation og fysisk start. Standardartefakten `GRFP03`, diagnostikken `GRFP04`, loaderfiler, IOS/cIOS og USB-medier er ikke ændret.

## Aktuel Reaktorvagtstatus: kontrolpunkt og lyd fysisk accepteret

Efter installation af WBFS SHA256 `4036de9a5710f20e714e6609ecb803efbcdb8f58d21208d9d30b26adc0b414ef` rapporterede den nonstokastiske instans: ”Afprøvning: Al lyd OK”. Den foregående fysiske afprøvning havde bekræftet kontrolpunktsheling. Begge funktioner er dermed accepteret på destinationsmaskinellen. Den tidligere observation `LYD: KLAR  AKTIVE 4/12  BAGGRUND MIN 4` og konstant summen bevares som historik og svarede til fire `ASND_SetInfiniteVoice`-kald med loopede baggrundstoner. PLUS genstarter fortsat fint, og de blå flader er identificeret som spillebanen.

Artefaktcommit `1c053da9f2819b105550ce1f7b53a0e869a1fa9f` fjernede den kontinuerlige baggrundsafspilning. Stemme 0–3 startes ikke. Otte effektstemmer på stemme 4–11 afspilles kun gennem `ASND_SetVoice` ved angreb, træf, kontrolpunkt, sejr, tab, genstart og fjendeangreb. `AKTIVE 0/12` er normal hviletilstand. HUD’en viser `EFFEKTER 8`, og flere end otte aktive stemmer markeres som fejl. En statisk regression afviser `ASND_SetInfiniteVoice` i Reaktorvagt, mens stopportens separate 16-stemmersbelastning er uændret. Den efterfølgende fysiske rapport bekræftede al lyd.

Lyddataene er uændrede og kontrolleret som `SPA1` version 1 med 48.000 Hz, 16 stemmer, 4.800 bigendian prøver på 16 bit pr. stemme og 153.632 byte i filen. Testscriptet kontrollerer header, størrelse og ikke-nulprøver for hver stemme. Følgende kontroller er bestået for kilden og den nye pakke:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_reaktorvagt.py
PYTHONDONTWRITEBYTECODE=1 CC='cc -fsanitize=address,undefined -fno-omit-frame-pointer' python3 scripts/test_reaktorvagt.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_stopport.py
GRAFIK_PACKAGE_ARCHIVE=1 ./scripts/byg_reaktorvagt.sh
```

DevkitPPC-kompilering og to fulde pakkebygninger var bestået og byteidentiske for DOL, WBFS, kernearkiv og `SHA256SUMS`. Begge artefaktmapper bestod `sha256sum -c SHA256SUMS`. De seks destinationstests bestod efter pinkopdateringen. Et reelt raw-download fra artefaktcommittet til en midlertidig USB-mappe sluttede med `Reaktorvagtdestination: KLAR`, `Destinationsfil: KLAR` og den forventede WBFS-hash. Sandkassen har ikke ændret den fysiske USB eller Wii.

```text
Artefaktcommit: 1c053da9f2819b105550ce1f7b53a0e869a1fa9f
3860ff6e42211b57abe4ce5804a5b6148aa9df9082944145929e8c75f6191c5f  reaktorvagt.dol
4036de9a5710f20e714e6609ecb803efbcdb8f58d21208d9d30b26adc0b414ef  reaktorvagt [GRFP03].wbfs
bc88c45d0a4cebecd8e089f3b9372a378a20afebb2eb6e22507bc0b0774c3e1f  libreaktorvagt_core.a
```

DOL fylder 384.384 byte, WBFS 8 MiB og kernearkivet 28.180 byte. Den foregående pakke fra commit `892a6e105c0693a3b91d7648b0a578491ba3045d` bevares som historik med DOL SHA256 `558653434d6616a1de76a59297213f74cd1ebbc3cc300194f819ce9ca32ee632`, WBFS SHA256 `0b3a5c74e644ce55e6ae4e26a62fdb7692bd2fe47017e7df5a5d0ea80f56796b` og samme kernearkivhash. Dens fysiske afprøvning bekræftede kontrolpunktsheling og registrerede den konstante summen.

Kontrolpunktsheling og lyd skal ikke gentestes. Standardartefakten `GRFP03` forbliver byteidentisk med den fysisk accepterede pakke. Prototype A er ikke fuldt bestået, før de gældende kontraktmålinger er fysisk dokumenteret.

## Aktuel Reaktorvagtstatus: IOS 53-rutekontrol bygget

Den nye separate diagnostik bruger artefaktcommit `5e4d559f8f6336eca958f79d817e534f158a7020`, build-ID `944F24498A156B32`, DiscID `GRFP04`, titlen `reaktorvagt-maaling` og IOS 53. Formålet er at aflæse den klassiske eksterne `OH0`-rute, som den første IOS 53-pilot ikke dokumenterede. IOS 53 er ikke på forhånd erklæret som løsning.

```text
3c110bbb58e7dd796d2cdd10e8b3661e7c1de54d234e133a17edc11c9ffa2f6b  reaktorvagt-maaling.dol
224e264315c66dd39ad937d1697a4938c4f13da50643bb177fe6f7b69f6578d4  reaktorvagt-maaling [GRFP04].wbfs
bc88c45d0a4cebecd8e089f3b9372a378a20afebb2eb6e22507bc0b0774c3e1f  libreaktorvagt_core.a
```

DOL fylder 482.144 byte, WBFS 8 MiB og kernearkivet 28.180 byte. To fulde diagnostiske bygninger var byteidentiske. Portable tests, sanitizere, destinationstests, WIT-validering og artefakthashkontroller bestod. Standardartefakten `GRFP03` blev genbygget byteidentisk med DOL SHA256 `3860ff6e42211b57abe4ce5804a5b6148aa9df9082944145929e8c75f6191c5f` og WBFS SHA256 `4036de9a5710f20e714e6609ecb803efbcdb8f58d21208d9d30b26adc0b414ef`. [CI-kørsel 53171495925](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/actions/runs/53171495925) bestod for kontrolcommit `f70f019d1a5988830d13e2cc98a78f9d0ccbaf75`. Den tidligere kørsel `53171220406` standsede ved destinationspins, som endnu pegede på den forrige WBFS; fejlen er reproducert og rettet i kontrolcommittet.

Den nonstokastiske instans har udtrykkeligt valgt ”Opdater med backup”. Det samlede serviceforløb er testet på en falsk USB-mappe med bevarelse af den gamle diagnostikfil, uændret standardfil og uændret uafhængig fil. Parentskallen forblev åben, og der blev ikke oprettet nogen måleindsamling. Serviceblokkens SHA256 er `82ac9a5a7789d4cf279cba61dc17e6b0f6136c88839facac11235fe7086f871c`. Serviceforløbet er efterfølgende eksekveret, men den nye diagnostik er stadig ikke fysisk afprøvet og har ikke skrevet en RVM1-fil. Fulde måleserier og controllerafbrydelser forbliver lukkede.

## Historisk: loaderens harddiskventen og senere menuidentitetsrevision

Dette afsnit bevarer de tidligere aflæsninger som historik. Menuidentiteten og B-fortolkningen er senere revideret i [GXMENUER.md](GXMENUER.md). De gamle menulabels nedenfor er derfor ikke gældende uden ny kontrol.

| Bilag | SHA256 | Registreret indhold |
| --- | --- | --- |
| `_DSF7427.JPG` | `66d61cb62497f07b6748f5913c432245e39cb8da766eb811c8fac17ae3cf1610` | `Hard Drive Settings`: `Game/Install Partition: FAT32 (28.9…)`, `Multiple Partitions: ON`, `USB Port: 0`, `Mount USB at launch: ON`, `Game Split Size: Split each 4GB`, `Install Partitions: Remove update`, `GC Install Compressed: OFF` og `GC Install 32K Aligned: OFF` |
| `_DSF7428.JPG` | `47977aa41873258953f8c4f2724ce24e07ac3825a6ff7618a01f16a2c4945f3c` | `Loader Settings`: `Loader's IOS: IOS 249`, `Game's IOS: IOS 249`, `Quick Boot: OFF`, `Block IOS Reload: Auto`, `Return To: USB Loader GX`, `Nand Saves Emulation: OFF` og `Nand Chan. Emulation: Full` |
| `_DSF7430.JPG` | `1b048ba3718f2582818da9665258f2688e1a25d0381d01aa132d183750f89d33` | `Loading…`, `Waiting for HDD: 6 sec left` og `Press B to cancel`. Nederst ses `Rev. 1272 mod`; den delvist afskårne versionslinje og parentesens tegn bruges ikke som entydig versionsidentitet |
| `_DSF7433.JPG` | `45fdef2c9a591d5e02d006fd2d4993a81e6b4dab2526f0163455373af8282644` | Kanalmenu med USB Loader GX-kanalen, Homebrew Channel og `Games: 13`; kildeforenelig med loaderens `GameBrowseMenu` og dermed mulig GX-menu1, men ikke entydig uden navigationskontekst |

De loaderspecifikke felter på `_DSF7427.JPG` og `_DSF7428.JPG` viser USB Loader GX. `_DSF7433.JPG` blev tidligere registreret som original Wii-menu. Den nye kildeobservation af `Games: %i` gør loaderens `GameBrowseMenu` forenelig med billedet, men navigationskonteksten mangler, så ingen endelig omdøbning foretages; se [GXMENUER.md](GXMENUER.md). De aflæste værdier dokumenterer tidligere viste indstillinger, men beviser ikke, at harddisken er monteret under den mislykkede opstart. `Loader's IOS` og `Game's IOS` ændres ikke, og `Mount USB at launch` forbliver `ON`.

Den tidligere kildepassage byggede på USB Loader GX commit `e25c4f3501ed957b7db73f79c51fdf00715ab2e2` (`r1283`) og bevares kun som versionshistorik. I `r1283` bryder B venteløkken, og `MountAllUSB(false)` springes over, hvis `USBSpinUp()` returnerer falsk. Det må ikke bruges som beskrivelse af den viste `Rev. 1272 mod`. Den præcise `r1272`-kilde fra commit `8172a19c42943add5479fe4ceed72190874d59e2` ignorerer derimod `USBSpinUp()`-returværdien og kalder `MountAllUSB(false)` alligevel; timeout eller B har ingen direkte returfunktion. Den tidligere B-fortolkning er derfor trukket tilbage som versionsbevis, mens de rå observationer bevares. Den fulde versionsafgrænsning står i [GXMENUER.md](GXMENUER.md).

Den tidligere rapport om **B** og retur til ”original Wii-menu” er ikke længere entydig efter den nonstokastiske instans’ nye menuopdeling. Den seneste rapportering er timeout efter cirka 20 sekunder og retur til GX-menu1. B-sporet er derfor ikke længere registreret som afsluttet på det gamle grundlag. Den offline kildeanalyse er nu gennemført i [GXMENUER.md](GXMENUER.md). Der bestilles ikke nye B-forsøg.

Den første aflæsning blev eksekveret fra commit `d3113c43d451243f2b29adb1dace53ac30b71f04` med bekræftet script-SHA256 `1491dceb9b55e73592a6fd0277c67f6128c25f2951fd3b26432fffbdb5df284f`. Den rapporterede `Loaderfiler: INGEN FUNDET` for både `/run/media/cric/3130-3833` og `/run/media/cric/WII` og sluttede uden ændrede filer. Resultatet er ikke bevis for, at loaderen mangler: Den daværende søgning omfattede kun fire snævre filnavne og viste ikke mappestrukturen. Den tidligere bekræftede coversti under `WII/apps/usbloader_gx` gør netop denne begrænsning relevant.

Den anden aflæsning blev eksekveret fra commit `41b4e5cd9a57d213f1e4d3af18247f8307390f58` med bekræftet script-SHA256 `cf4cf97b62135a7fa9f4c96b82ecc49ebac9f58bf766517633fb5c14e8163fdc`. `/run/media/cric/3130-3833` viste kun `.Trash-1000/`, `DCIM/` og `FFDB/` i rodindholdet samt ingen loaderkandidater. `/run/media/cric/WII` viste `apps/usbloader_gx` med mapperne `cache_bnr/` og `images/` og filerne `GameList.txt`, `GameTimestamps.txt` og `TitlesCache.bin`, men hverken `boot.dol` eller `GXGlobal.cfg`. Den eneste loaderspecifikke startkandidat var `wad/USB Loader GX-UNEO_Forwarder_5_1_AHBPROT.wad`, 3.005.824 byte med SHA256 `ee85207439047c7d279dc58a9410193714a8dfebf7693fad6f3982b3a6ee394a`. De øvrige DOL-kandidater tilhørte `kidspaint`, `konceptbevis`, `snes9xgx` og `YAWMM_EN`.

En reference hentet gennem raw.githubusercontent.com med fuldt commit-SHA `2e5fbcee6bfbe44fd6a6d542da59ab72635aa556` fra `jonwolski/homebrew-sd-card` var byteidentisk med denne WAD: samme størrelse og SHA256. Derfor er en upload ikke nødvendig. WAD-headeren og TMD'en blev aflæst uden ticketnøgler eller dekryptering. TMD'en viser title-ID `00010001554E454F` (`UNEO`) og tre indholdsposter, hvis størrelser stemmer med datafeltet efter 16 bytes justering. Den separate referencefil `ForwarderV5.1.dol` fylder 882.816 byte og har SHA1 `26bbe3a4bb59cb4ff641c8c4d15a48cfd8f87fdf`, som matcher indholdspost 2. Dens læsbare strenge omfatter `%s:/apps/usbloader_gx/boot.dol`, `%s:/apps/usbloadergx/boot.dol`, `%s:/apps/usbloader_gx/GXGlobal.cfg` og `%s:/apps/usbloadergx/GXGlobal.cfg`. Det dokumenterer forwarderens forventede stier, men ikke hvilken kanal der faktisk er installeret, eller at de manglende filer er den aktuelle fejlårsag.

Referencens fulde `apps/usbloader_gx/boot.dol` er en anden version: `meta.xml` angiver `3.0 r1180`, DOL'en fylder 4.829.984 byte og har SHA256 `726481f2b771d2f9434d00a94250db2fd5afe59714a1e3d4ab09c1941c0f7dac`. Den matcher ikke den fysisk viste `Rev. 1272 mod` og må ikke installeres som erstatning. Ingen filer er ændret på Wii eller USB under referenceanalysen.

Den tredje aflæsning blev eksekveret fra commit `5d108363aa11ae45b92aedec969c11de37d1e4b8` med bekræftet script-SHA256 `d527931bea8d6881cd7be2517a7cabcbd664550bd4d0d77d4d202539bc94e2aa`. Backupmapperne gav stadig ingen `GXGlobal.cfg` og ingen `boot.dol` i en loadermappe. Det eneste nye fund var `kontrol-backup-sN4SQK/boot.dol` på 315.008 byte med SHA256 `7b8390443f48255f09493263ee011c034f8646ec6222743f7ce37c0ff60dc596`. Filen kunne ikke matches med de fire relevante DOL-referencer i det fastlåste depot, og dens identitet er derfor ukendt. Den må ikke omdøbes, installeres eller bruges som USB Loader GX. De to monterede medier og deres backupmapper er dermed kontrolleret inden for scriptets dybde- og mappegrænser uden at finde den fulde loader eller konfigurationsfilen.

Den fjerde aflæsning brugte samme bekræftede script fra commit `5d108363aa11ae45b92aedec969c11de37d1e4b8`. Det nye medie `/run/media/cric/CHRISTIAN` viste `apps/usbloader_gx` med `cache_bnr/` og `GameTimestamps.txt`, men ingen `boot.dol`, `GXGlobal.cfg` eller startkandidater. Resultaterne for `3130-3833` og `WII` var uændrede. Den nonstokastiske instans har efterfølgende bekræftet, at én af de to andre tidligere nævnte USB-pinde stadig ikke er scannet.

Den femte aflæsning tilføjede `/run/media/cric/WII1` med samme script og hash. `WII1` viser `apps/usbloader_gx` med `cache_bnr/` samt `GameList.txt`, `GameTimestamps.txt` og `TitlesCache.bin`, men ingen `boot.dol` eller `GXGlobal.cfg`. Alle fem fælles startkandidater har samme størrelse og SHA256 som på `WII`: `kidspaint`, `konceptbevis`, `snes9xgx`, `YAWMM_EN` og UNEO-WAD'en. Det dokumenterer byteidentiske fælles filer, ikke identiske medier, fordi mappeindholdet er forskelligt. Backupfundet findes kun på `WII`. `CHRISTIAN` var ikke monteret i denne kørsel, men er allerede scannet tidligere. Der er herefter ingen bekræftet uskannet USB-pind.

Den sjette aflæsning fandt den fulde loaderkandidat på `/run/media/cric/disk`. `apps/usbloader_gx/boot.dol` fylder 4.887.840 byte, har SHA256 `9aca87d2d15c4364f7acafb42fc2d7a37d9423004ace40c1381d64188411c783`, indgangspunkt `0x80b00000`, og `meta.xml` angiver `3.0 r1272` med SHA256 `0d6820a8997bcb828b0d001e1c3cd67095279d00a57c03155c3e52d11421f528`. Mappen indeholder også `boot_non480pfix.dol` og `480p fix info.txt`. Den nonstokastiske instans har senere leveret begge DOL-filer på bevisgrenen `vibe/usbloadergx-dol-20270102-070740-249017`, commit `d35b016c5705aef7ffa105ae0a0b1022b7c8306d`. Den alternative fil fylder 4.667.936 byte og har SHA256 `570de1423c659a77dec3843325df39f2bfa6ab30ae6947bf6a250d85b24b873e`. Begge er analyseret offline som beskrevet øverst; ingen af dem skal omdøbes eller tages i brug uden separat vurdering, og bevisgrenen er ikke flettet ind i `main`.

`GXGlobal.cfg` fylder 3.869 byte og har SHA256 `daf7a1d8ed25b5f1aaaa750ef8f3369478a54728914e7094ff7ab5ff09a3c639`. Den viser `LoaderIOS = 249`, `cios = 249`, `quickboot = 0`, `partition = 0`, `returnTo = 554e454f`, `HomeMenu = 1`, `MultiplePartitions = 1`, `USBPort = 0`, `USBAutoMount = 1` og `BlockIOSReload = 2`. Det matcher de tidligere menuaflæsninger, men beviser ikke hvilken kopi der er aktiv, eller at IOS 249 er defekt. WAD-kandidaten i `.Trash-1000` skal ikke installeres.

Den efterfølgende skrivebeskyttede aflæsning brugte scriptet fra commit `06e7a9e53515900b360033cc761f25725440bd78` med SHA256 `e030aa701a5d2d1a9970c7ef861e9ceaa07d84acc5bb88c8f6b7afdf60a7f9d8`. Den viste den tidligere ikke viste værdi `update_path = usb1:/apps/usbloader_gx/` i den samme konfigurationsfil med uændret SHA256. Den viste også den samme `boot.dol` med SHA256 `9aca87d2d15c4364f7acafb42fc2d7a37d9423004ace40c1381d64188411c783`. I det modtagne uddata var kun `/run/media/cric/disk` vist. Scriptet afsluttede med `Loaderstartkontrol: FÆRDIG; ingen filer er oprettet, ændret eller slettet`.

Den nonstokastiske instans har efterfølgende præciseret, at `disk` er SD-kortet i Wii’ens front, mens `WII`, `WII1` og `CHRISTIAN` er USB-lagerpinde i port 0. Dermed er `disk` ikke `usb1` i den registrerede fysiske kobling. Den nonstokastiske instans har også bekræftet, at `WII`, `WII1` og `CHRISTIAN` allerede er kontrolleret for loader-`boot.dol` og `GXGlobal.cfg`, uden at filerne blev fundet. Der bestilles ikke en ny scanning for at gentage den kontrol. Hvis SD-konfigurationen læses først, og den afledte `usb1`-sti ikke kan åbnes, viser den offline model derfor, at `sd:/apps/usbloader_gx/boot.dol` kan åbnes gennem fallback. Dette er et betinget modelresultat, ikke bevis for alias-koblingen, den installerede forwarders identitet, konfigurationsprioriteten eller den aktive fysiske startfil.

Den efterfølgende offline maskinkodeanalyse præciserer aliasspørgsmålet. Referenceforwarderens `WUSB`-tabel ved `0x800d9950` svarer til libogcs `__io_usbstorage` ved commit `20d90e944b83c8991538e88b00b1e5f309428e85`. Den tilsvarende kilde og maskinkode vælger første brugbare masselagerenhed og LUN fra IOS’ enhedsliste; V5-stien bruger `/dev/usb/ven`, mens en ældre fallback bruger `/dev/usb/oh0`. Derefter læser funktionen ved `0x8000d268` sektor 0 og behandler de fire faste MBR-postpositioner. `usb1`–`usb4` er navnene for postpositionerne 1–4, ikke en kompakt liste over succesfuldt monterede partitioner og ikke i sig selv fysiske portnumre. Loaderens senere `DeviceHandler` har en separat partitionsnummerering over port 0 og port 1. Den registrerede placering af USB-pindene i port 0 beviser derfor hverken forwarderens valgte enhed eller at forwarderens og loaderens `usb1` er samme partition. Detaljer, adresser og den nye testmodel står i [FORWARDER.md](FORWARDER.md).

Den efterfølgende fastlåste kildekontrol viser også, at loaderens `FindConfig()` bruger `apps/` før `config/` og `stat()` før en eventuel anden løkke med `fopen(..., "wb")` og `CreateSubfolder()`. `Settings.Load()` kan derfor have et tidligt betinget skriveforsøg, før de tre sene skriveblokker i loaderobservationsudkastet. Dette er et statisk risikofund, ikke en fysisk observation af en skrivning. Den nye `scripts/start_chain_model.py` tester hændelsesrækkefølgen uden filadgang, og den fysiske procedure er stadig ikke godkendt.

Den efterfølgende PowerPC-kontrol har lokaliseret de faktiske kald i både original og diagnostik: `Settings.Load()` ved `0x80b99620` kalder `0x80beef0c`, som kalder `FindConfig()` ved `0x80beb828`. De to `"wb"`-kald ligger ved `0x80beba10` og `0x80beba74`, mens `CreateSubfolder()` kaldes ved `0x80beba50`. Hele `FindConfig()`-området `0x80beb828`–`0x80bebac4` er uændret i diagnostikken, og `scripts/loader_write_map.py` kontrollerer det ved devkitPPC-kørslen. En blokering med blot `nop` er ikke tilstrækkelig, fordi returværdien bruges til `found` og lukning, og mappekaldet er separat. Dette er statisk kodebevis, ikke fysisk udførelse eller en godkendt rettelse.

Den efterfølgende fulde scanning af direkte relative kald registrerer tre kald til `FindConfig()`, to til `Settings.Load()` og ni til `Settings.Save()`-indgangsfunktionen i originalen. Diagnostikken har otte direkte gemmekald, fordi kun `AppCleanUp()`-kaldet ved `0x80b90e10` er blokeret. Det tredje `FindConfig()`-kald ved `0x80becab8` ligger i et kildeassisteret `Reset()`-forløb. Den fælles gemmeimplementering ved `0x80bea3ac` indeholder uændrede `CreateSubfolder()`- og `fopen(..., "w")`-kald ved `0x80bea3ec` og `0x80bea428`. Kontrollen har syv portable tilfælde og afviser ekstra eller ændrede kaldsteder. Dette er en kaldstedsoversigt, ikke en nåbarhedsanalyse: Den beviser hverken fysisk udførelse eller at de ekstra veje nås før observationsstoppet eller under oprydning.

### Fysisk NANDkontrol med direkte ISFS-læsning

Den første NANDkontrol-version blev installeret på `/run/media/cric/disk` efter valget `Ny installation på disk` og blev startet fra Homebrew Channel. Artefaktcommit var `c9f62bbb9f99e951e1deffb17626d83481104932`, DOL SHA256 `5a9c47345932f3cff814fd138ef49731240f5bfe4051f113dd1d57b114de0732` og metadata-SHA256 `c424cd7964c184a1950c234e3627fe742fe37e1b7b0e14f901608b7efcff4235`. De fire modtagne sider er registreret her:

| Billede | SHA256 | Side og råt resultat |
|---|---|---|
| `_DSF7434.JPG` | `e83d4a822483c116ca38a546dc2b6786771566032fe6505f6c26be133ebdbdb0` | Side 1/4, `UNEO`: `KAN IKKE LAESES: -102` |
| `_DSF7435.JPG` | `8afc8cf76d59c0914eaad3978bc694281a2d8ce8cadb9853e6de9976e75898cf` | Side 2/4, IOS-oversigt som nedenfor |
| `_DSF7436.JPG` | `4476aa50eaf2e3e9b4a16d68aa7187d0216163de879bdad5cf12d126abc2563c` | Side 3/4, IOS 249: `KAN IKKE LAESES: -102` |
| `_DSF7437.JPG` | `e4434c182e7f5dff3154f2f5507ec15db806df9222bd7ae680f308bf564f2ae5` | Side 4/4, IOS 58: `KAN IKKE LAESES: -102` |

```text
IOS 58  FEJL -102    IOS 245 FEJL -106
IOS 222 FEJL -102    IOS 246 FEJL -106
IOS 223 FEJL -102    IOS 247 FEJL -106
IOS 224 FEJL -106    IOS 248 FEJL -106
IOS 249 FEJL -102    IOS 250 FEJL -102
IOS 258 FEJL -106
```

Den anvendte ISFS-fejlkonvention skelner normalt mellem `-102` som rettighedsafvisning og `-106` som manglende sti. Da version 1.0 ikke aflæste den aktive IOS, og rettighedsfejl også kan afhænge af overmapper, beviser mønstret ikke endeligt, hvilke titler der er installerede, eller deres versioner. Det er foreneligt med, at `UNEO`, IOS 58, 222, 223, 249 og 250 findes, men ikke kan læses direkte med den daværende IOS. De seks `-106`-resultater er ikke et endeligt fraværsbevis på tværs af alle IOS.

Version 1.0 brugte `ISFS_Open` direkte på `title.tmd`. Libogc commit `20d90e944b83c8991538e88b00b1e5f309428e85` viser, at funktionen returnerer det rå resultat fra `IOS_Open`. Resultatet dokumenterer derfor en afvisning i den direkte læsevej, ikke en defekt IOS 249 og ikke loaderfejlens endelige årsag.

### Fysisk samlet NANDkontrol med version 1.2

Version 1.2 blev installeret og aflæst som én samlet side. `_DSF7438.JPG` har SHA256 `8039eb77579768f8b2b28bee39d21fe273d0c70eb4a6996c837a7090a6b88a25`. De rå resultater var:

```text
AKTIV TITLE FEJL: -1017
UNEO TITLE 00010001554E454F
V0200 N3 B1
0 ID00000000 I0 T0001 S1980208
1 ID00000001 I1 T0001 S138752
2 ID00000002 I2 T0001 S882816

IOS 58  PARSE -1000
IOS 222 VFF00 N03 B02 S64
IOS 223 VFF00 N03 B02 S64
IOS 224 SIZE -106
IOS 245 SIZE -106
IOS 246 SIZE -106
IOS 247 SIZE -106
IOS 248 SIZE -106
IOS 249 PARSE -1000
IOS 250 VFF00 N03 B02 S64
IOS 258 SIZE -106
```

`UNEO`-resultatet dokumenterer title-ID, version `0x0200`, tre indholdsposter og størrelser. Indholdspost 2 på 882.816 byte matcher referencens `ForwarderV5.1.dol`, men den installerede kanals indholds-SHA1 blev ikke vist, så fuld identitet er ikke bevist. IOS-værdierne fra version 1.2 accepteres ikke som gyldige metadata. Kildegennemgangen fandt en konkret ECDSA-offsetfejl: signaturblokken er 128 byte, mens parseren og testdata brugte 124 byte. Den gamle parser fejler på de nye testvektorer. Det beviser en programfejl, men ikke signaturtypen for hvert fysisk resultat. Aktiv title-ID returnerede `-1017`, så aktiv IOS var stadig ukendt.

### Fysisk samlet NANDkontrol med version 1.3

Version 1.3 blev installeret og aflæst som én samlet side. `_DSF7439.JPG` har SHA256 `1d29af0961663992d45fe2d99de53ccb6d4e5ba178cd4283d3de046bc0596e14`. De nye eller ændrede rå resultater var:

```text
AKTIV IOS 58 REV 6176
IOS 58  PARSE -1000 SIG00010001 H320
IOS 222 VFF00 N03 B02 S64
IOS 223 VFF00 N03 B02 S64
IOS 249 PARSE -1000 SIG00010001 H320
IOS 250 VFF00 N03 B02 S64
```

`UNEO`-resultatet var uændret fra version 1.2. IOS 224, 245, 246, 247, 248 og 258 gav stadig `SIZE -106`. Den aktive IOS ved Homebrew Channel-opstart er dokumenteret som IOS 58 med revision 6176, men det er ikke nødvendigvis loaderens spil-IOS. IOS 58 og 249 brugte RSA-2048 med header på 320 byte, så ECDSA-rettelsen forklarer ikke disse resterende fejl. Version 1.3 viste ikke indholdstallet, og resultaterne accepteres derfor stadig ikke som færdigvaliderede metadata.

Kildekontrollen fandt desuden, at NANDkontrol kun accepterede 16 indholdsposter, mens libogc definerer `MAX_NUM_TMD_CONTENTS` som 512. Det beviser en for snæver grænse, men ikke at indholdstallet var årsagen til de fysiske fejl.

### Fysisk samlet NANDkontrol med version 1.4

Version 1.4 blev installeret og aflæst som én samlet side. `_DSF7440.JPG` har SHA256 `8def349a0af97d7ae6500f71af310340ce271d5b5b1ca4af86dbc95b2d6ced1e`. Resultatet var:

```text
AKTIV IOS 58 REV 6176
UNEO TITLE 00010001554E454F
V0200 N3 B1
0 ID00000000 I0 T0001 S1980208
1 ID00000001 I1 T0001 S138752
2 ID00000002 I2 T0001 S882816

IOS 58  V1820 N19 B18 S64
IOS 222 VFF00 N03 B02 S64
IOS 223 VFF00 N03 B02 S64
IOS 224 SIZE -106
IOS 245 SIZE -106
IOS 246 SIZE -106
IOS 247 SIZE -106
IOS 248 SIZE -106
IOS 249 VFFFF N26 B18 S64
IOS 250 VFF00 N03 B02 S64
IOS 258 SIZE -106
```

IOS 58 og 249 har henholdsvis 19 og 26 indholdsposter. Begge lå over den tidligere grænse på 16, som dermed er bekræftet som årsagen til deres tidligere parserfejl. IOS 58's TMD-version `1820` er 6176 decimalt og matcher den aktivt aflæste revision. Parseren og versionsaflæsningen er indbyrdes konsistente.

IOS 249 er installeret og læsbart med version `FFFF` (65.535), 26 indholdsposter, bootindex 18 og første indholdsstørrelse 64 byte. Det modbeviser en simpel hypotese om en manglende eller ulæselig IOS 249-TMD, men beviser ikke cIOS-basversion, USB-modulernes funktion eller loaderfejlens årsag. IOS 222, 223 og 250 er læsbare med version `FF00`, tre poster, bootindex 2 og første størrelse 64 byte. Deres funktion er heller ikke dokumenteret. `SIZE -106` for de øvrige slots gælder kun den anvendte ES-læsevej og er ikke et universelt fraværsbevis.

**Videre analyse:** [TMDeksport](TMDEKSPORT.md) er efterfølgende gennemført fysisk og analyseret som dokumenteret nedenfor. NANDkontrol-opsummeringen alene kunne ikke udføre identifikationen. Artefaktcommit for den fysisk validerede NANDkontrol-opsummering er `519e602ba8b6fbe585a65076ffc40fe60741be9f`, DOL SHA256 `5884c3a22ba600a65709b8cb719de781a710d00991ba0d2b3ca1ec215716058f` og metadata-SHA256 `8630d6b09485e7864fd520c4c7cd2697fd2e7c99a6b75fc588cee01aea5315f5`. Der bestilles ingen IOS-ændring, formatering, systemopdatering eller måleserie.

## Aktuel TMDeksportstatus: fysisk eksport analyseret og title-ID rettet

Version 1.0 gennemførte en fysisk eksport til `sd:/tmdeksport-0001`. Fotografiet `_DSF7441.JPG` har SHA256 `ea8f2f51c84f4274447c45eb116a4f8461f0359b658cec3e31c5f6b69c6c6ecb` og viser aktiv IOS 58/revision 6176, `RESULTAT 6/6`, `MANIFEST OK` og størrelserne `592`, `1024`, `592`, `592`, `1420` og `592` byte for de seks titler. De modtagne tekstfiler har SHA256 `6e9775700feeae28cf95511b75590cf748db8f69065a27ef02438e65116e490d` for `RESULTAT.tsv` og `23c410e64b67afd2c04e5cfa80421a9ef6ff922278559d285492396c205abb34` for `RESULTAT.md`.

Analysen afslørede en reel fejl i version 1.0: `0000000100000038` er IOS 56, ikke IOS 58. Posten mærket `IOS58` skal derfor læses som **IOS 56 v5662** med 15 poster og bootindex 14. NANDkontrols separate IOS 58-resultat med version `1820`, 19 poster og bootindex 18 er korrekt og uændret. De uploadede originaler omskrives ikke.

Version 1.1 retter title-ID til `000000010000003A` og filnavnet til `ios-0000003a.tmd`. Nye manifester bruger `tmdeksport-2`, mens historisk `tmdeksport-1` bevares med korrekt IOS 56-tolkning. Artefaktcommit er `6fb4e24a3a48365fb010ee457e8e324e7eb938d8`:

```text
6ed8f9ecc4cd12de12d3afd5c8ebfb75f3ffa80d375e582b1b4cacfed9a0a25f  tmdeksport.dol
c6f9e279de99bc7e82993b4d7ecfaf9c5a3169c96c3c62c03495ca98fa4faa84  meta.xml
119d61b180a8f5daaa9723c0aff2dbd26f31f4d83463f9e71571c935d13f65ea  SHA256SUMS
```

To bygninger var byteidentiske. Den integrerede test bestod med:

```text
TMDeksporttests: kildeafgrænsning, 13 indsamlings- og 11 destinationstilfælde OK
```

Version 1.1 er ikke fysisk installeret, og der bestilles ikke en ny eksport. [CI-kørsel 53210158900](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/actions/runs/53210158900) bestod for kontrolcommit `6021c55995a6bcd8ce1dfc85ee2f70e0e91ecdc0` med begge testserier og artefaktsammenligning. [CI-kørsel 53207420980](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/actions/runs/53207420980) og de tidligere raw-servicetests gjaldt version 1.0 og er historik.

### Offlinefund for IOS 249

IOS 249-post `ID 00000020`, index 22, type `0001`, størrelse `15776` byte og SHA1 `636379c316fc91cd4a5d279d02a026a04ea7ca56` matcher præcist [EHCI.app fra d2x v10 beta52](https://archive.org/download/sdxc_20220731/apps/d2x-cIOS-Installer-Wii/v10/beta52/d2x-v10-beta52/EHCI.app). Referencefilens SHA256 er `383bf7ce1ef72d17bae29ee56d0381af386d7ab1196fe3db2357770bba43fa9f`. Dette identificerer EHCI/USB 2.0-modulet som v10 beta52. De undersøgte v10 beta53- og v11-beta3-moduler har andre hashes.

Syv poster har samme SHA1 og størrelse i den fysiske IOS 56-eksport og IOS 249. Det understøtter IOS 56-basefamilien, men beviser ikke om cIOS'et brugte v5661 eller v5662. Referencens `ciosmaps.xml` angiver v5661, mens NUS-endpoints returnerede `502` under referenceforsøget. Kun afledte tekstfiler er uploadet, ikke rå TMD-filer, så hele cIOS'ets byteidentitet og rapportens filhashes kan ikke genberegnes uafhængigt her.

**Konklusion:** IOS 249 er foreneligt med d2x v10 beta52 på IOS 56-basefamilien, og EHCI-modulet er direkte identificeret som v10 beta52. Præcis baseversion, øvrige modulers versionsidentitet og fysisk USB-funktion er ikke bevist. Der bestilles ingen cIOS-geninstallation, systemopdatering, formatering eller loaderindstilling. Et kontrolleret skrivebeskyttet USB-forsøg under IOS 249 kræver separat udtrykkeligt valg, fordi aktiv IOS skiftes midlertidigt. Flere detaljer og referencehashes står i [TMDEKSPORT.md](TMDEKSPORT.md).

## Historisk: Computerkontrol efter loaderfejl på begge porte

Den nonstokastiske instans rapporterede først, at USB Loader GX kunne se pinden i den anden port, og derefter at loaderen ikke kunne se den i nogen af Wiiens USB-porte. En efterfølgende skrivebeskyttet computerkontrol viste `sda` som en 28,9 GB `DataTraveler 3.0` med partitionen `sda1` som `vfat`, etiketten `WII` og UUID `E655-6D81`, monteret skrivbart på `/run/media/cric/WII`. Computeren kunne dermed læse både enhed, partition og filsystem.

Standardfilen havde fortsat SHA256 `4036de9a5710f20e714e6609ecb803efbcdb8f58d21208d9d30b26adc0b414ef`, og den installerede IOS 53-diagnostik havde SHA256 `224e264315c66dd39ad937d1697a4938c4f13da50643bb177fe6f7b69f6578d4`. Den nyeste diagnostikbackup lå i `kontrol-backup-c40h69i8` med den forventede forrige hash `1bea08a41a0728841bb4b8afbee2252e9848faec15168c9184fd2256a0a3f69a`. Serviceforløbets filudskiftning og backup er dermed bekræftet uden at ændre standardfilen.

Der er ikke dokumenteret grundlag for at formatere pinden, oprette den fra bunden eller opdatere Wiiens systemmenu, IOS eller USB Loader GX. Søgningen efter `GXGlobal.cfg` på pinden gav intet output; det beviser ikke, at den aktive konfigurationsfil ikke findes på et andet medie.

Den nonstokastiske instans har derefter rapporteret, at **to andre USB-lagerpinde**, som tidligere har startet fint og ikke tidligere var ændret i dette forløb, heller ikke kan findes eller startes af USB Loader GX. Det daværende spor tolkede rapporterne som et fælles USB- eller loaderproblem. Den senere menurevision viser, at rapporterne ikke entydigt dokumenterer samme fejltrin, og de udelukker derfor ikke den aktuelle pind som medvirkende årsag. Se [GXMENUER.md](GXMENUER.md). Alle fysiske pindforsøg pauses fortsat.

Det daværende menuspor var baseret på USB Loader GX commit `e25c4f3501ed957b7db73f79c51fdf00715ab2e2`. Kildens menuer og etiketter afviger fra den installerede `mod`-bygning: De efterfølgende fotografier viser udtrykkeligt `Mount USB at launch`, `Loader's IOS` og `Game's IOS`. Kilden bruges derfor ikke længere til at benægte disse felters forekomst. Den daværende menuaflæsning blev afsluttet med `_DSF7427.JPG` og `_DSF7428.JPG`. Den senere menuidentitetsrevision i [GXMENUER.md](GXMENUER.md) gør ikke de rå aflæsninger ugyldige, men deres menutolkning skal vurderes på ny.

## Historisk: USB-fejl og direkte portdiagnose

Den første fysiske pilot brugte artefaktcommit `05043d8475cd63627841280960311eeda843ddfb`, build-ID `2A4D45535FE645B6` og IOS 53. Efter 6.000 billeder gav ét tryk på 2 `EKSPORT FEJL: USB MONTERING`. DOL SHA256 var `9418d46fa12a636c6e852272b0e6080c04f3fe3234f9702b2240d54190a6b068`, og WBFS SHA256 var `317bb96a17bfccfd0f87dc98d5b2a7daf4128fbd26af990642733acbb91fe9a5`.

Den anden fysiske pilot brugte artefaktcommit `5300d1e36ff4447f52edc6f420a03d1baa9f1a5e`, build-ID `FF2B96CFC90D21AF` og IOS 58. USB-systemet startede, men enhedskontrollen gav `USB ENHED`. DOL SHA256 var `a4da41f15b66858dcc7401fb3a296d85eb55dd590b9441411d63b4bab164ac82`, og WBFS SHA256 var `f4a742d5479692f2a6a18133a86030d4b93467c17083a3d66c48708476aaed1c`. Ingen af piloterne skrev en RVM1-fil. Begge resultater er registrerede fysiske fejl, ikke beståede eksporter. IOS 58 løste derfor ikke enhedsåbningen alene.

Den efterfølgende tidlige diagnose med artefaktcommit `61e5299358e201de4a22176efc2f558b5bc40db3` og build-ID `C2260058D7D31BF7` returnerede `USB DIAG INGEN 0`. Dens DOL SHA256 var `bef120125985ed5a87c3287e0acff396bc4557c208422c189972a51cd2e6c1f3`, og WBFS SHA256 var `a5ec48ab2aa22bddbdad6625b68398fdd2fd125154cdf22bce6b6c2281354489`. Listekaldet lykkedes med en tom liste, og der blev ikke indsamlet måledata.

Retry-pakken fra artefaktcommit `42878b1c86efb1256c818d825a29987387a39964` og build-ID `43DF2E36AB8BBF97` gav samme `USB DIAG INGEN 0` efter højest 5 sekunders ventetid. Dens DOL SHA256 var `afac4a4bdd72b194202a0ff29ae7b6484e4ad3ebfd0de5cb60d6028d7caa3801`, og WBFS SHA256 var `0daff07958e6233da03eb63e4d189a77c8412c02cbe2c1b0e960221452276c06`. Den enkle initialiseringsrace er derfor ikke en tilstrækkelig forklaring.

### Historisk direkte portdiagnose under IOS 58

Artefaktcommit `d78d418cb00527f78a5ae4c1a75addc61786abe1` har build-ID `84641605E826EC2F` og beholder IOS 58. Standardartefakten `GRFP03` beholder IOS 53 og er genbygget byteidentisk.

```text
94fcaa66ccea99ceee0c68e989efbfc52ce91b8afcb7cc896f8a295c10eba4bd  reaktorvagt-maaling.dol
1bea08a41a0728841bb4b8afbee2252e9848faec15168c9184fd2256a0a3f69a  reaktorvagt-maaling [GRFP04].wbfs
bc88c45d0a4cebecd8e089f3b9372a378a20afebb2eb6e22507bc0b0774c3e1f  libreaktorvagt_core.a
```

DOL fylder 482.144 byte, WBFS 8 MiB og kernearkivet 28.180 byte. To diagnostiske bygninger var byteidentiske. Portable tests, sanitizers, stopporttests, otte destinationstests og artefakthashkontroller bestod. [CI-kørsel 53167937897](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/actions/runs/53167937897) bestod, og et reelt raw-download bekræftede WBFS-hashen.

Retry ændrede ikke den tomme liste. Den nye diagnose kalder derfor synkront `GETDEVLIST` direkte på OH0 og OH1 med klasse `0` og `8`, kontrollerer VEN og MSC med separat åbningstilstand og aflæser den offentlige liste uden klassefilter. To HUD-linjer viser resultaterne, hvor `A` betyder alle klasser og `M` masselager. Diagnosen bruger statiske 32-bytejusterede IOS-buffere og ingen heap. Den påvirker hukommelsen og spærrer eksport i samme opstart og skal efterfølges af HOME og en ren genstart før enhver måling. `RVM1`-formatet og validatoren er uændrede.

### Fysisk aflæsning af den direkte portdiagnose

Det uploadede billede `_DSF7425.JPG` fylder 1.735.493 byte og har SHA256 `550e237b89aba63258977f0a9d3e72148305d70c97dbd35eed149964bc5dfda1`. De to diagnoselinjer er transskriberet således:

```text
USB DIAG INGEN 0 OH0 A-1/0 M-1/0 0000:0000 OH1 A0/1 M0/0 057E:0305
USB DIAG VEN 1 MSC -1 ALL 0/0 0000:0000
```

`OH0 A-1/0` og `OH0 M-1/0` betyder, at selve `IOS_Open` af `/dev/usb/oh0` returnerede `-1`. Det er hverken en tom enhedsliste eller en målt fejl fra `GETDEVLIST`. `OH1 A0/1` er et vellykket direkte listekald med én enhed, mens `OH1 M0/0` er et vellykket kald med nul masselagringsenheder. Enheden `057E:0305` er Wiiens interne Broadcom Bluetooth-radio på den interne OH1-bus, ikke det eksterne USB-lager; se [WiiBrew om OH1](https://wiibrew.org/wiki//dev/usb/oh1) og [USB-ID-registret](https://usb-ids.gowdy.us/read/UD/057e/0305). `VEN 1` betyder, at den separate åbningsprobe lykkedes, `MSC -1` at MSC-åbningen fejlede, og `ALL 0/0` at den offentlige liste returnerede succes med nul enheder.

Kildekontrollen mod libogc commit `20d90e944b83c8991538e88b00b1e5f309428e85` viser, at den offentlige liste bruger VEN-cachen når VEN findes og ellers OH0. OH1 indgår ikke som erstatning for den eksterne liste. Billedet beviser derfor ikke, at det eksterne USB-lager er synligt for spillets IOS-route, og Bluetooth-ID'et må ikke fejltolkes som lagerets identitet. Der blev ikke indsamlet måledata i diagnoseopstarten.

Det efterfølgende port 1-forsøg kunne ikke bruges som planlagt, og der fremkom ingen ny `USB DIAG`. Med den senere kendte værdi `USBPort = 0` og den uafklarede menuidentitet er forsøget metodisk ikke entydigt: Loaderens logiske portvalg og den fysiske placering blev ikke kontrolleret samtidig. Det beviser hverken skade på port 0 eller at pinden er usynlig i alle sammenhænge. Den senere Hard Drive Settings aflæser tværtimod FAT32-partitionen i port 0. Der bestilles ingen flere portskift; se [GXMENUER.md](GXMENUER.md).

Den efterfølgende IOS 53-rutekontrol er nu bygget og registreret i den aktuelle status øverst. Artefakten fra commit `d78d418cb00527f78a5ae4c1a75addc61786abe1` bevares udelukkende som IOS 58 historik. Den nye diagnostik har fået et udtrykkeligt opdateringsvalg med backup og er ikke fysisk afprøvet. Standard-`GRFP03` forbliver uændret, og fulde måleserier samt controllerafbrydelser forbliver lukkede.

## Historisk: Reaktorvagt sejrsobservation og terminalrettelse

Den nonstokastiske instans rapporterede frysning og blink efter fjendens nederlag og uploadede `_DSF7419.JPG`. Bilaget fylder 1.601.811 byte og har SHA256 `4e2fba3566605ad1ae179d4a8810112437e0cfabc7d152d3e49b7d3690e8f328`. De synlige værdier er `HELBRED 4`, `FJENDE 0`, `TICK 3049`, `BILLEDER 3106`, `KOLD 239 MS`, `MEM1 MIN/START 22888384 B`, `MEM2 MIN/START 54302592 B`, `MAALING 3106/6000 BILLEDER` og `REAKTOREN ER SIKRET - PLUS: GENSTART`. Billedet viser også blå flader og `FJENDE: FORFOELGER`; fladerne er senere identificeret som spillebanen. Det er ét fotografi og ikke et identitetsbevis for den kørende WBFS eller en komplet måleserie.

Den senest distribuerede foregående pakke havde artefaktcommit `f83b2628550e6eead4a7c0be6742c3ae69f9e1c7` og WBFS SHA256 `c55c8832f5ed54080b3f409988ef8332189afb0b84b86b275db836a4db9495f0`. En portabel reproduktion af den daværende kode viste efter sejr fem yderligere ticks og en fastholdt angrebsstyrke på `0.833333`. Rettelsen fryser klokken i sejr- og tabtilstand, nulstiller angrebstimeren, ignorerer andre impulser end PLUS og udelader den døde fjende fra HUD og GX-vertexstrømmen. Regressionen viser nu nul tickændring og nul angrebsstyrke. Det beviser rettelsen af tilstandsfejlen, men ikke en fysisk årsag til den oprindelige rapport. Den senere bekræftelse af PLUS-genstart og identifikationen af spillebanen står i den aktuelle status øverst.

## Historisk: Reaktorvagt kernecheckpoint og Wiiartefaktpakke

Dette afsnit bevarer den foregående pakke fra artefaktcommit `7b655ff5d2b266475e1a2bfbf3a8bb9386c28aef` som historik. Dens hashes og daværende afventende status er ikke gældende for den aktuelle pakke, som er registreret øverst.

Den stokastiske symbolsyntetisator har udvidet det separate prototypespor uden ændringer under `program/` eller i stopportartefakterne. `motor/` indeholder nu også cachede rutefinding, siglinje med kropsradius, ikke-destruktiv percentileberegning, FNV-1a-identiteter og faste treserier. Spilmodulet nulstiller lagrede impulser ved genforbindelse, kræver fri siglinje for både træf og kontrolpunkt og fryser klokke samt angrebstimer i sejr- og tabtilstand. Den døde fjende udelades fra HUD og GX-vertexstrømmen. Numeriske sikkerhedsgrænser afviser ekstreme koordinater, hastigheder, radier og afstande samt obstacles uden for banen. Den separate `main.c` måler kold indlæsning fra controllertildelingen og varm genindlæsning fra MINUS før frigivelse. `scripts/pak_reaktorvagt_data.py` frembringer fortsat deterministiske bane-, grafik- og lyddata.

Følgende kommandoer er kørt med bestået resultat efter rettelserne:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_reaktorvagt.py
PYTHONDONTWRITEBYTECODE=1 CC='cc -fsanitize=address,undefined -fno-omit-frame-pointer' python3 scripts/test_reaktorvagt.py
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_stopport.py
GRAFIK_PACKAGE_ARCHIVE=1 ./scripts/byg_reaktorvagt.sh
```

Testresultatet dækker klokke og indhentningsloft, kollision og platformhøjde, interpolation, gyldige og korrupte data, blokerede startpositioner, ekstreme regelværdier, kamp og angrebscooldown, frontsektor, siglinje, inddata ved nul og to skridt, impulsnulstilling, forsinket A-registrering, kontrolpunkt bag væg, navigation rundt om en væg og på den aktuelle bane, fjendeadfærd samt determinisme. Sejrsregressionen kontrollerer frosset klokke, nul angrebsstyrke, ignorerede angrebsimpulser og PLUS-genstart. Måletests kontrollerer uændret rå rækkefølge, en kendt FNV-1a-vektor, intervalgrænsen 60/5.999 og at en fjerde værdi ikke ændrer en treserie. Statiske kontroller beskytter placeringen af tidspunkterne for kold og varm indlæsning samt at den døde fjende udelades konsekvent fra vertexantal og kubeudsendelse. To datagenereringer var byteidentiske, og ugyldige regler, startpositioner og ekstreme værdier blev afvist.

Den automatiske pakkevalidering bekræftede DiscID `GRFP03`, titlen `reaktorvagt`, region `EUROPE`, IOS 53, `common_key_index = 0`, DOL-startpunkt `0x80003f00` og præcist tre FST-datafiler. DevkitPPC-kompilering og to fulde bygninger efter rettelserne var bestået og byteidentiske for DOL, WBFS og kernearkiv. Kontrol på tværs af absolutte byggestier er ikke gentaget for denne pakke.

```text
0b65a2491fe9a6abb0ed268ebd26e5a7dd87a62cbecd5de7a0ebce2558418395  reaktorvagt.dol
c555bc70b0cec736846f36537f51c73e41712cff5857f3bcdd8dc502bb43d71c  reaktorvagt [GRFP03].wbfs
81e8411667a66d3ff99da09f68bd3490b5d3fc178ccb8dbfc8b62efc31581dbd  libreaktorvagt_core.a
```

Artefaktcommit var `7b655ff5d2b266475e1a2bfbf3a8bb9386c28aef`. `scripts/reaktorvagt_destination.py` var på det tidspunkt fastlåst til dette commit og de daværende hashes. De seks destinationstests kontrollerer lokal kopiering, gentagelse, hashafvisning, backup og commit-pin. Den fastlåste rawURL er downloadkontrolleret efter publicering til en midlertidig mappe med bekræftet WBFS SHA256 `c555bc70b0cec736846f36537f51c73e41712cff5857f3bcdd8dc502bb43d71c`. Scriptet starter ikke Wii eller manuelle tests. Sandkassen har ikke ændret den fysiske USB eller Wii.

Den foregående pakke fra commit `f83b2628550e6eead4a7c0be6742c3ae69f9e1c7` bevares som historik med DOL SHA256 `d1dfba32f8f5641b18a3d9f4a71276353b064bc20f8c42d52062ed71c97dbead`, WBFS SHA256 `c55c8832f5ed54080b3f409988ef8332189afb0b84b86b275db836a4db9495f0` og kernearkiv SHA256 `52c8e96ec050c148306a9c6b53bd6011ba4790d5a25530557dd4537c1f122a01`. [CI-kørsel 53130557850](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/actions/runs/53130557850) bestod for den efterfølgende pinkommit `3fbdef569bb95840f79ddd7ac87e131d4be8e53a` og er ikke kontrol af den nye pakke.

Den umiddelbart forrige pakke fra commit `05d10092e5a2a2596870fc1feb0b063e38cef86c` bevares som historik med DOL SHA256 `7d23e1db19af4c978eabfbf4fb5d89f63d5a3f7ae151e18a5530e2903864fd5c`, WBFS SHA256 `c0e5fe33fb62f8c7300e2aa7ccae694fc9514fb81596fb98ae45320dc7e287db` og kernearkiv SHA256 `2b15aa54cc19f9d129be52d499edba91b03673d92309ec91c9f987809be2316d`. Dens rawdownload og [CI-kørsel 53127877811](https://github.com/storefyr/Frembringelse-af-grafik-p-Nintendo-Wii/actions/runs/53127877811) er ikke kontrol af den nye pakke.

Den ældre pakke fra commit `981857092de5083e9502f4818ea6ae4fe2e139bb` bevares også som historik med DOL SHA256 `d0e8d263a2bb4a201efdc1139aa4ea782f4e4c00954868ebe5eec8b29f1cfb50`, WBFS SHA256 `c40baa64c544894c84535a278982a794d01a59a03334fd09af7acc7fc29742f9` og kernearkiv SHA256 `fb53814a384ebecca4e88a743954f1782b34cdd86b3bc5b2076e987686cdf1fc`.

Dette var et kompilerings- og pakkeresultat for den historiske pakke, ikke en fysisk beståelse. Den efterfølgende fysiske rapport og den aktuelle pakkes hashes, tests og resterende kontrolpunkts- og lydarbejde er registreret øverst. Prototype A er ikke registreret som bestået. De viste målinger er diagnostik og erstatter ikke fysiske målinger i tre serier, ti frigivelsescykler eller ekstern eksport af rå arbejdstids- og intervalprøver. FNV-identiteterne er ikke et rådataarkiv.

## Aktuelt automatisk resultat for stopporten

Den aktuelle stopportartefakt er bygget i den stokastiske symbolsyntetisators sandkasse med:

```bash
GRAFIK_PACKAGE_ARCHIVE=1 GRAFIK_DIAGNOSTIC=0 ./scripts/byg_grafik.sh
```

To på hinanden følgende standardbygninger gav byteidentiske filer for DOL, WBFS, cover og SHA256SUMS. Et separat diagnostisk byg blev derefter kontrolleret, og standardartefakten blev genbygget byteidentisk for tredje gang. AddressSanitizer og UndefinedBehaviorSanitizer er bestået efter de aktuelle ændringer.

| Kontrol | Resultat |
| --- | --- |
| Portable værtstests | FST, korrupte data og deterministisk generering bestået |
| Kameratests | Fem forløb på 6.000 billeder; mindst `99,07 %` synlige, højst `80 MS` okklusion og `0 MS` inde i geometri |
| GX-formatkontrol | `GX_CLR_RGB` og 24 bit `GX_RGB8` kontrolleret mod `GX_Color3u8` |
| Controllerrækkefølge | `boot_start` i `main()` efterfølges af `WPAD_Init()` og derefter `VIDEO_Init()`. Tildeling registreres før GX. HOME kan afbryde ventetiden manuelt før GX |
| Målestartsregression | `validate_measurement_start_documented()` kontrollerer ét `boot_start` i begyndelsen af `main()` og DOL-indgangspunkt `0x80003f00`. Det diagnostiske målepunkt må ikke flyttes udokumenteret |
| Controllergrænser | Indledende tildeling venter på maske `7` uden numerisk timeout. Genforbindelse har ingen numerisk maksimumgrænse. Afbrydelse højst 500 ms og de uændrede inddatakrav bevares |
| Controllertiming | Otte portable tilfælde bestået for tildelingsmasker, radiotilstande, operatørforsinkelse, mislykkede forsøg, ugyldige overgange, prøvefejl og nulstilling |
| Controllerprøveudtagning | Fire deterministiske modelstilfælde bestået for observeret og oversprunget håndtryk, vedvarende afbrydelse og ugyldig tidsrækkefølge. Modellen beviser en prøveudtagningsbegrænsning, ikke et bestemt Wii-forløb |
| Resultatformat | Seks tilfælde bestået for historisk tosekundersformat, aktuelt maskeformat uden numeriske controllergrænser, ufuldstændige formater, mellemformater og modstridende markører. Et formatmatch er ikke et SHA256bevis |
| Covergenerering | To byteidentiske 160×224 RGB PNG-filer på 2.753 byte; signatur, CRC, dimensioner og rå data kontrolleret |
| Loaderrettelse | Fastlåst patch anvendt rent mod begge originalfiler; originale og rettede filhashes, C++syntaks med attrapper og devkitPPC mod faktiske headere fra libogc 3.0.4 bestået. Fuld loaderbygning og fysisk gittervisning er ikke kontrolleret |
| Destinationsscript | Ni tests bestået; WBFS og cover kopieres med bekræftet SHA256, og `--opdater` bevarer den foregående WBFS i en unik backupmappe. Scriptet starter ikke Wii eller manuelle tests |
| Sanitizere | AddressSanitizer og UndefinedBehaviorSanitizer uden fund |
| PPC-kompilering | `-Wall -Wextra -Werror` bestået |
| Ren standardbygning | To standardbygninger og en genbygning efter diagnostik er byteidentiske. StandardDOL indeholder ingen diagnostiske billedmarkører eller tildelingstimeout |
| Diagnostisk bygvalg | `GRAFIK_DIAGNOSTIC=1` kompileret separat med DOL SHA256 `be7b6c566fd1498cd1ae585c71b1f290a927b51d06f1cbf0e6ae8057be379e5c` |
| libdiportvagt | `DI_Init`, `DI_Read`, `DI_Close` og `__di_check_ahbprot` er fraværende i ELF-filen |
| DiscID, titel og region | `GRFP02`, `stopport`, `EUROPE` |
| WIT og diskformat | Partitionsverifikation `+OK`; WBFSektorjustering 512 byte; to DOLafsnit; startpunkt `0x80003f00` |
| Startmetadata | IOS 53, `common_key_index = 0` og konsistente title IDer |
| FST og data | Fem poster med de tre forventede stopportfiler; udpakkede data er byteidentiske med kilderne |

De automatiske kontroller dokumenterer bygning og discformat, ikke korrekt gengivelse, lyd, controllerfunktion eller kamera på Wii.

## Aktuel artefaktidentitet for stopporten

```text
f3a00f4bd2d10fdad4882215574488eef7dcfd428300d29df2ed9739509cb935  stopport.dol
93129bce36e1a5ed405d30ad7fe13fc8a6cdd4d119bfc3de1b976c1ae2c34bcd  stopport [GRFP02].wbfs
d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b  GRFP02.png
```

Artefaktcommit for DOL og WBFS: `230041794e5929ab8c8b67ff6a7c924292f29d07`.
Covercommit: `93cfdf589ace4777c9564ac2eaf2fcf560985478`.

## Modtagne resultater og artefakttilhør

Følgende bilag er modtaget og aflæst. De skal ikke sendes igen.

| Bilag | Artefakt og registrering | Hvad bilagene dokumenterer |
| --- | --- | --- |
| Aktuelle tekstobservationer | WBFS `93129bce36e1a5ed405d30ad7fe13fc8a6cdd4d119bfc3de1b976c1ae2c34bcd`, DOL `f3a00f4bd2d10fdad4882215574488eef7dcfd428300d29df2ed9739509cb935` | Kolde målinger `1178/218/218 MS`, tildeling `9070 MS`, WPADtider og kanaltider, S1 ved `3000/6000`, `CONTROLLERTEST 1/9` og senere genforbindelsessignaler for C1/C2/C3. Registreret under ”Aktuelle minimale destinationskørsler” og ”Seneste rapporterede forløb for den aktuelle WBFS” |
| `_DSF7398.JPG`, `_DSF7399.JPG`, `_DSF7400.JPG`, `_DSF7401.JPG`, `_DSF7403.JPG`, `_DSF7404.JPG`, `_DSF7405.JPG` | Historisk WBFS `e1127d2f20288ca4ca4c8ed2bfd972a7d204d5872bce01fd5a853fa7e24b560b`, DOL `fb10a21bea2e190dd3c59e75a70d779372f9cbf232eb0410dbd64e959dcbc0be` | Komplet kørsel med 6.000 billeder, ti cykler og `9/9` controllerforløb. Alle syv sider og råværdier er registreret under ”Historisk komplet destinationskørsel”. Kørslen var ikke bestået efter daværende vurdering; den senere genbrugsbeslutning accepterer udvalgte beståelser som dokumenteret øverst |
| `_DSF7414.JPG`, `_DSF7415.JPG`, `_DSF7417.JPG`, `_DSF7418.JPG` | Ældre timeoutartefakt med WBFS `00c006ac48f12b92dce51784e7f70189181a1f05747af5308a67041625e46b1b` | Fire resultatsider med den daværende `2010 MS / 2000`-timeout og `0/9` controllerforløb. Registreret under ”Historiske minimale startresultater” |
| `_DSF7407.JPG`, `_DSF7409.JPG`, `_DSF7410.JPG`, `_DSF7411.JPG`, `_DSF7413.JPG` | USB Loader GX og cover | Loaderstier, DiscID `GRFP02`, cover i liste og carousel samt pladsholder i gittervisning. Dette er loaderdokumentation, ikke stopportens måleresultater |

Den nonstokastiske instans har desuden oplyst, at batterier er taget ud og sat i igen gentagne gange i alle tre fjernbetjeninger. Det anerkendes som gennemført manuelt arbejde, men er ikke i sig selv bevis for ni gyldige målinger eller for, hvilken WBFS de tilhører. Registreringen bestiller ingen nye fysiske handlinger.

## Rapporteret slutforløb og subjektive vurderinger

Den nonstokastiske instans svarede `2. Ja` på spørgsmålet om, hvorvidt kørslen nåede den automatiske slutoversigt efter 6.000 S1billeder og 9/9 gyldige controllerforløb. Svaret indeholdt også `Kamera er spilbart. Fjernbetjeninger fungerer tilfredsstillende.` Disse udsagn bevares som rapporteret gennemførelse og positive subjektive vurderinger.

De syv komplette billedsider `_DSF7398.JPG`–`_DSF7405.JPG` kan ikke bruges som numerisk dokumentation for WBFS `93129bce36e1a5ed405d30ad7fe13fc8a6cdd4d119bfc3de1b976c1ae2c34bcd`. Side 5 viser `TILDELING: 14649 MS / 2000` og har hverken den aktuelle `MASKE`-markør eller den aktuelle sidefod uden numeriske grænser. De rapporterede udsagn omregnes derfor ikke til transskriberede målinger, og deres entydige SHA256tilknytning er ikke dokumenteret i det gennemgåede materiale.

### Direkte kildekontrol og formatkontrol

- Historisk kilde `461a29a3944bb3c9d672c7ca11384a26dd665b6c` bruger `hud_format(3, "TILDELING: %u MS / 2000", assignment_ms);`. De versionsstyrede binærer har DOL SHA256 `fb10a21bea2e190dd3c59e75a70d779372f9cbf232eb0410dbd64e959dcbc0be` og WBFS SHA256 `e1127d2f20288ca4ca4c8ed2bfd972a7d204d5872bce01fd5a853fa7e24b560b`.
- Aktuel kilde `230041794e5929ab8c8b67ff6a7c924292f29d07` bruger `hud_format(3, "TILDELING: %u MS  MASKE %u", assignment_ms, assignment_mask);` og sidefod `TILDELING OG GEN UDEN GRANSE - SUBJEKTIV VURDERING`. De versionsstyrede binærer har DOL SHA256 `f3a00f4bd2d10fdad4882215574488eef7dcfd428300d29df2ed9739509cb935` og WBFS SHA256 `93129bce36e1a5ed405d30ad7fe13fc8a6cdd4d119bfc3de1b976c1ae2c34bcd`.
- `_DSF7403.JPG` matcher det historiske `/ 2000`-format og ikke det aktuelle maskeformat. Binærhashes er kontrolleret direkte mod Gitobjekterne med `git show <commit>:<sti> | sha256sum`.

`scripts/resultat_artefakt.py` og `tests/test_resultat_artefakt.py` kontrollerer seks tilfælde af historiske, aktuelle, ufuldstændige, mellemliggende og modstridende formater samt den aktuelle kildemarkør. Kontrollen klassificerer kun tekstformat. Et formatmatch er ikke et SHA256bevis og skelner ikke mellem artefakter, der deler samme format. Den historiske registrering bygger på det daværende destinationsforløb og de versionsstyrede hashes, ikke på billedformatet alene.

### Aktuelt aflæst resultatformat

Den nonstokastiske instans har aflæst følgende linjer fra den resultatoversigt, der stadig vises på Wii:

```text
TILDELING: 2210 MS  MASKE 7
TILDELING OG GEN UDEN GRANSE - SUBJEKTIV VURDERING
```

`scripts/resultat_artefakt.py` klassificerer teksten som `uden_controllergraenser`. Sammen med den seneste registrerede installation og fraværet af senere ændringer i programmet og artefakterne er WBFS `93129bce36e1a5ed405d30ad7fe13fc8a6cdd4d119bfc3de1b976c1ae2c34bcd` den bedst underbyggede identifikation for oversigten. Formatmatchet er ikke et selvstændigt SHA256bevis, fordi flere artefakter kan dele formatet. De to linjer dokumenterer heller ikke de øvrige numeriske felter. Den efterfølgende genbrugsbeslutning og matrixen øverst er det gældende grundlag for den lukkede stopport. Det tidligere bestilte forløb er trukket tilbage.

### Duplikatkontrol af syv modtagne bilag

Syv efterfølgende modtagne filer med navnene `_DSF7398.JPG`–`_DSF7405.JPG` blev sammenlignet byte for byte med de tidligere registrerede bilag. Alle syv er identiske:

| Bilag | SHA256 |
| --- | --- |
| `_DSF7398.JPG` | `73b8bfcd404b9df3a96c0ffd8365d9acb8acf36e3a4bbfbad5c0cb8240374b00` |
| `_DSF7399.JPG` | `2d942b4bb219e838f6f79d920bef1902bfe51fbe7335d3b29da89f9361a48343` |
| `_DSF7400.JPG` | `5286e11d1d1a2ab3e34588c0a1633cabe159fcbf79ecca2d8053270722d9d93a` |
| `_DSF7401.JPG` | `418984157edb6f216f7efcf70e81b079b7b0865ee5f62ff890656fac363bf652` |
| `_DSF7403.JPG` | `857df65d5b181f89afad12c0e957514d542744488e22ac282ad4159f9e3d94e5` |
| `_DSF7404.JPG` | `ec55aadac67c382f03c562ec43059191dbd9160c01511d2c74364beddb12178e` |
| `_DSF7405.JPG` | `7e30ebcc105b504187533de356f0ee9d4f6fadf6f3392037b5aa6e783771772d` |

De viser det historiske `14649 MS / 2000` og kan ikke dokumentere den aktuelt aflæste `2210 MS MASKE 7`. Duplikaterne ændrer hverken de historiske råværdier eller den aktuelle evidensstatus. De bestilles ikke igen. Den efterfølgende genbrugsbeslutning og matrixen øverst er det gældende grundlag for den lukkede stopport.

DOLfilen fylder 388.352 byte, WBFSfilen 8 MiB og coveret 2.753 byte. Den aktuelle artefakt venter på kanalmaske `7` uden numerisk timeout. HOME under ventetiden registrerer en manuel afbrydelse og åbner resultatside 5. Tiderne for tildeling og genforbindelse vises uden numeriske grænser. For den aktuelle WBFS er gennemførelse og subjektiv funktion rapporteret, men den komplette numeriske resultatoversigt er ikke transskriberet. Komplette resultater for ældre versioner er arkiveret nedenfor med deres oprindelige begrænsninger. Den efterfølgende genbrugsbeslutning og matrixen øverst er det gældende grundlag for den lukkede stopport. De tidligere bilag skal ikke gensendes, og det tidligere bestilte forløb er trukket tilbage.

DOL, WBFS og cover er hentet direkte fra raw-URL’er med fuldt commit-SHA for binarycheckpoint `230041794e5929ab8c8b67ff6a7c924292f29d07` og covercommit `93cfdf589ace4777c9564ac2eaf2fcf560985478`. Alle tre downloads var byteidentiske med de versionsstyrede filer. Det aktuelle destinationsscript kopierede dem til en tom, unik simuleret USB-mappe og meldte `Stopportdestination: KLAR` samt `Destinationsfiler: KLAR`. Uafhængig SHA256-kontrol bekræftede WBFS `93129bce36e1a5ed405d30ad7fe13fc8a6cdd4d119bfc3de1b976c1ae2c34bcd` og cover `d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b`. Den fysiske Wii og det fysiske USB-lager var ikke ændret under denne simulering.

Den nonstokastiske instans har derefter kørt det publicerede destinationsscript fra commit `64e633d75d3dbbea01f9c9f0e18db0f0b6445c22` mod det fysiske USB-lager. Scriptet bevarede den foregående WBFS som `/run/media/cric/WII/kontrol-backup-t9zkmp_z/stopport [GRFP02].wbfs` og installerede den aktuelle fil som `/run/media/cric/WII/wbfs/stopport [GRFP02].wbfs`. Outputtet bekræftede binarycommit `230041794e5929ab8c8b67ff6a7c924292f29d07`, WBFS SHA256 `93129bce36e1a5ed405d30ad7fe13fc8a6cdd4d119bfc3de1b976c1ae2c34bcd` og uændret cover SHA256 `d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b` samt `Stopportdestination: KLAR` og `Destinationsfiler: KLAR`. Coveret var allerede kontrolleret og blev ikke ændret. Installationen var ikke i sig selv en destinationsmåling.

## Aktuelle minimale destinationskørsler

Den nonstokastiske instans rapporterede, at alle tre controllere blev registreret, og at skærmbilledet automatisk gik videre til 3Dbanevisningen. Det bekræfter kanalmaske `7` og en gennemført indledende tildeling for den installerede standardartefakt med WBFS SHA256 `93129bce36e1a5ed405d30ad7fe13fc8a6cdd4d119bfc3de1b976c1ae2c34bcd`. Følgende værdier blev derefter aflæst fra resultatsiderne:

| Måling | Registreret værdi | Vurdering |
| --- | ---: | --- |
| Kold start 1 | `1178 MS` | Under 10.000 ms-grænsen. Første interaktive 3Dbanevisning blev nået, så dette er den første af tre registrerede kolde målinger for den aktuelle WBFS |
| Kold start 2 | `218 MS` | Under 10.000 ms-grænsen. Den nonstokastiske instans rapporterede værdien fra resultatside 4 ved samme uændrede WBFS |
| Kold start 3 | `218 MS` | Under 10.000 ms-grænsen. Den nonstokastiske instans rapporterede værdien fra resultatside 4 ved samme uændrede WBFS |
| Indledende tildeling | `9070 MS` fra `main()` til maske `7` | Registreret uden numerisk grænse og derfor ikke et ikke bestået resultat efter kontraktrevisionen |
| WPAD-initialisering | `2 MS` | Diagnostisk init-tid |
| WPAD klar | `230 MS` | Første registrerede WPAD-klar-tid fra `main()` |
| C1 / C2 / C3 | `2670 / 7050 / 9070 MS` | Første klare tid for hver kanal fra `main()` |

Tre kolde starter er registreret for den aktuelle WBFS med tiderne `1178 MS`, `218 MS` og `218 MS`. Deres maksimum er `1178 MS`, så det numeriske koldstartkrav på højst 10.000 ms er bestået for denne artefakt. Dette kolde resultat indgår i matrixen øverst, som også dokumenterer de øvrige accepterede krav og subjektive vurderinger.

Kanaltiderne og den samlede tildelingstid inkluderer ventetiden frem til det synlige A-signal og den nonstokastiske instans’ efterfølgende enkelttryk på de tre controllere. De er derfor ikke rene radiomålinger af forbindelsestiden. Den tidligere minimale kørsel blev stoppet manuelt med HOME før PLUS, så ti indlæsningscykler, S1 og de ni controllerforløb ikke blev gennemført i netop det forløb. Det senere rapporterede fulde forløb og dets dokumentationsforbehold er registreret nedenfor.

## Seneste rapporterede forløb for den aktuelle WBFS

For den samme uændrede WBFS rapporterede den nonstokastiske instans først `S1 BILLEDE 3000/6000` og derefter `CONTROLLERTEST 1/9: KANAL 1 CYKLUS 1`. Den aktuelle kilde åbner kun controllerfasen, når `work_count == S1_FRAME_COUNT`. Det rapporterede handlingssignal viser derfor, at programmet havde registreret 6.000 S1-billeder og forud havde gennemført ti indlæsningscykler og testen af den manglende fil. Det er ikke i sig selv bevis for, at percentiler, hukommelse, inddatasvar, kamera eller de øvrige budgetter er bestået.

Der er senere rapporteret genforbindelsessignaler for C1, C2 og C3, og den nonstokastiske instans har oplyst, at batterier er taget ud og sat i igen gentagne gange i alle tre fjernbetjeninger. Den nonstokastiske instans har desuden svaret `2. Ja` på spørgsmålet om den automatiske slutoversigt efter 6.000 S1billeder og 9/9 gyldige controllerforløb samt rapporteret kameraet som spilbart og fjernbetjeningerne som tilfredsstillende. Disse rapporter bevares uden at blive omregnet til numeriske målinger. De modtagne komplette sider `_DSF7398.JPG`–`_DSF7405.JPG` er registreret som historisk materiale for WBFS `e1127d2f20288ca4ca4c8ed2bfd972a7d204d5872bce01fd5a853fa7e24b560b` og har ikke den aktuelle artefakts resultatformat. De kan ikke udfylde de numeriske felter for WBFS `93129bce36e1a5ed405d30ad7fe13fc8a6cdd4d119bfc3de1b976c1ae2c34bcd`. Den tidligere åbne vurdering er lukket efter den efterfølgende genbrugsbeslutning og matrixen øverst.

Den nonstokastiske instans har udtrykkeligt fastlagt, at koldstartkravets ”maksimum af tre kørsler” betyder den største værdi af tre målinger og ikke et loft over antallet af programstarter. De tre registrerede målinger på `1178 MS`, `218 MS` og `218 MS` har maksimum `1178 MS`, og koldstartkravet er bestået. En eventuel yderligere koldtid registreres separat for netop det forløb og erstatter eller udglatter ikke de tre målinger. Arbejdsdelingen er samtidig præciseret: Den stokastiske symbolsyntetisator arkiverer resultater, opretter checkpoints og overvåger CI. Den nonstokastiske instans skal kun udføre fysiske handlinger, når de er strengt nødvendige for en konkret og begrundet validering, samt foretage de subjektive vurderinger. Allerede modtagne slutresultater genbruges og skal ikke stilles til rådighed igen.

## Kildebaseret prøveudtagningsbegrænsning for controllermåling

Libogc commit `20d90e944b83c8991538e88b00b1e5f309428e85` sætter `WIIMOTE_STATE_CONNECTED` og `WIIMOTE_STATE_HANDSHAKE` i `__wiiuse_connected()` og starter derefter `wiiuse_handshake()`. Funktionen i `wiiuse/io.c` gennemfører flere asynkrone trin for status og kalibrering, før `WIIMOTE_STATE_HANDSHAKE_COMPLETE` sættes. `WPAD_Probe()` returnerer `WPAD_ERR_NOT_READY`, når radioflaget er sat uden det afsluttende håndtryksflag, og `WPAD_ERR_NONE`, når begge flag er sat.

Stopporten kalder `update_controller_test()` én gang efter hvert `run_frame()` i controllerfasen. `WPAD_Probe()` er et øjebliksbillede og gemmer ikke en mellemliggende tilstand til senere aflæsning. En overgang fra `WPAD_ERR_NO_CONTROLLER` til `WPAD_ERR_NONE` mellem to aflæsninger kan derfor opstå, selv om `WPAD_ERR_NOT_READY` har eksisteret i intervallet. Den deterministiske model i `tests/test_controller_sampling_model.py` har fire beståede tilfælde for observeret håndtryk, oversprunget håndtryk, vedvarende afbrydelse og ugyldig tidsrækkefølge. Modellen er ikke et bevis for, at den aktuelle Wii-kørsel har haft en oversprunget tilstand eller for håndtrykkets faktiske varighed.

Den aktuelle regel markerer en direkte klar-overgang som `UGYLDIG MAALING`, fordi håndtrykstiden ikke kan opløses med den anvendte prøveudtagning. Det er ikke i sig selv bevis for en controllerfejl. Hverken artefakten eller gyldighedsreglen er ændret under det senest rapporterede destinationsforløb; en ændret målemetode kræver et separat teknisk og kontraktmæssigt grundlag samt ny destinationsvalidering.

## Historiske artefakt- og destinationsresultater

GitHub Actionskørsler `52788494489` og `52788789624` bestod for de foregående artefakter. Kørsel `52790806142` på commit `ec86749af9451230addb1e21d13b4132f2ef1e79` stoppede i de portable tests, fordi destinationsscriptet endnu forventede den foregående WBFS-hash. Kørsel `52791135292` på commit `0bff0ad0539d4b6eec8098e4351d2394e6f1fc0a` bestod derefter værtstests, Docker-bygning og artefaktsammenligning med den opdaterede pin og den daværende artefakt. Kørsel `52791400886` på commit `64ae044dc0b98319ab2cb8dd8a69d2ace3747b24` bestod den efterfølgende dokumentationsopdatering. Kørsel `52793958705` på commit `7f4ad27756989789783f1e87b96b157f38bca153` bestod værtstests, Docker-bygning og artefaktsammenligning for den daværende bootheader-FST-artefakt og dens pin. Kørsel `52794245072` på commit `53a7859cdfcdc42eb6e1acf6c0a8ac44cc1d10d3` bestod den efterfølgende dokumentationsopdatering. Kørsel `52795868281` på commit `a4d03e03c19dc7342d02b0094a4a06537e4b579b` bestod værtstests, Docker-bygning og artefaktsammenligning for den daværende timeoutartefakt og dens pin. Kørsel `52796117366` på commit `8558901988996b1ec9592f0b3a171ed87e704eec` bestod den efterfølgende dokumentationsopdatering. Kørsel `52817046259` på commit `474d9731073b958bec03bdff68150af2f4746732` bestod værtstests, Docker-bygning og artefaktsammenligning for den daværende status- og close-artefakt og dens pin. Kørsel `52817237604` på commit `781f0d652039f2e1603ec39fb964c4af6c2b5b0f` bestod den efterfølgende dokumentationsopdatering. Kørsel `52819988773` på commit `96f6f9a66f5cb3c133f3a97cd7a00cd141a71490` bestod værtstests, Docker-bygning og artefaktsammenligning for den daværende trinmarkørartefakt og dens pin. Kørsel `52820288371` på commit `bcdd82c5e18bcac05c2b116cc4e95a6e0d1a60d0` bestod den efterfølgende dokumentationsopdatering. Kørsel `52821857332` på commit `ce7fd14573f909386eed840dba9de0de4ce76fcf` bestod værtstests, GX-formatkontrol, Docker-bygning og artefaktsammenligning for den daværende RGB8-artefakt og dens pin. Kørsel `52822053495` på commit `2f083dc40942033051f2b6784d1d462e8ed99199` bestod den efterfølgende dokumentationsopdatering. Kørsel `52824618150` på commit `7135b8dc8569133cd23d8de8beedbf5c8cb858d8` bestod værtstests, covertests, Docker-bygning og artefaktsammenligning inklusive `GRFP02.png`.

GitHub Actionskørsel `52833066563` på artefaktcommit `6f9cb087ae22c46a9545f24ddb5bc407c5279911` stoppede i destinationscripttests, fordi det commit endnu havde den foregående pin. Den efterfølgende kørsel `52833500563` på pin- og dokumentationscommit `4405da5c8fccbc24ca849e581da472c74124721a` bestod værtstests, kameratests, Docker-bygning og artefaktsammenligning.

Den daværende kamera-download er kørt fra raw-URL for commit `4405da5c8fccbc24ca849e581da472c74124721a` med en tom, unik midlertidig USB-mappe. Scriptet hentede WBFS fra artefaktcommit `6f9cb087ae22c46a9545f24ddb5bc407c5279911` og coveret fra `93cfdf589ace4777c9564ac2eaf2fcf560985478`. Begge filer blev kopieret med `Stopportdestination: KLAR`. Uafhængig `sha256sum` bekræftede WBFS `3f79f2b29b36fe0bd477b00f4b2a8ecb7ce43141c22bf8e5cffc57486df2629e` og cover `d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b`.

Opdatering med `--opdater` er kørt fra raw-URL for commit `c98c1e45f1d0173c4296cadca7da2fb372da8fe9` mod en simuleret USB-mappe med den rigtige foregående WBFS. Scriptet bevarede den gamle fil i en unik `kontrol-backup-`-mappe og installerede den nye WBFS og coveret med `Stopportdestination: KLAR`. Uafhængig `sha256sum` bekræftede ny WBFS `3f79f2b29b36fe0bd477b00f4b2a8ecb7ce43141c22bf8e5cffc57486df2629e`, uændret backup `72d42d059b6dcbb093ffcb138b431c848eda80eb42466625a544c28011944437` og cover `d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b`. GitHub Actionskørsel `52833896488` på samme commit bestod værtstests, ni destinationscripttests, kameratests, Docker-bygning og artefaktsammenligning.

Controllerartefaktens opdatering er kørt fra raw-URL for commit `71d2e2f3cd335adc0dcd95f982f29ad95f50fd9d` mod en simuleret USB-mappe med kameraartefakten som foregående fil. Scriptet bevarede backup med SHA256 `3f79f2b29b36fe0bd477b00f4b2a8ecb7ce43141c22bf8e5cffc57486df2629e` og installerede WBFS `e1127d2f20288ca4ca4c8ed2bfd972a7d204d5872bce01fd5a853fa7e24b560b` samt cover `d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b` med `Stopportdestination: KLAR`. GitHub Actionskørsel `52836917156` på samme commit bestod værtstests, controllerrækkefølge, kameratests, ni destinationscripttests, Docker-bygning og artefaktsammenligning.

Den tidligere kørsel `52770979136` for checkpoint `0d5901f` fejlede, fordi de nye portable objektfiler ændrede det gamle `grafik`-link og dets hashes. Checkpoint `4b632f7` adskiller `stopport` som eget mål og bevarer de historiske filer uændrede. Den efterfølgende beståede kørsel kontrollerer netop denne adskillelse.

Destinationscriptets opdaterede standardkommando er kørt efter push mod den fastlåste raw-URL for commit `e53bc2407a6a13714ff21ada2f4ab8eb09ec6bc7`. Download med `curl`, USB-kopiering og afsluttende SHA256-kontrol meldte `Stopportdestination: KLAR` og bekræftede WBFS SHA256 `31e7be2f6b482ea8c92a4a4ef1ee85c1b91c20749720ce1f860a2be92f286038`. Python-klienten `urllib` blev tidligere afvist af sandkassens forbindelse med `Remote end closed connection without response`; `curl` er derfor et eksplicit krav og ikke en skjult reservevej.

Den daværende standardkommando er også kørt fra raw-URL for dokumentationscommit `96f6f9a66f5cb3c133f3a97cd7a00cd141a71490` med en tom, unik midlertidig USB-mappe. Scriptet hentede artefaktcommit `673a98802052b16951084b896a470c83cfb7a92f`, meldte `Stopportdestination: KLAR` og bekræftede WBFS SHA256 `843741f050b19a9917c479c2f6dd9af95a0f75ac66f25af89a8cd06413feedc8` både i scriptet og med en efterfølgende uafhængig `sha256sum`. AddressSanitizer og UndefinedBehaviorSanitizer er desuden kørt igen efter den daværende pinopdatering uden fund.

Den daværende opdateringskommando er kørt fra raw-URL for dokumentationscommit `ce7fd14573f909386eed840dba9de0de4ce76fcf` mod en simuleret USB-fil med den foregående SHA256 `843741f050b19a9917c479c2f6dd9af95a0f75ac66f25af89a8cd06413feedc8`. Den gamle fil blev flyttet uændret til en unik midlertidig mappe. Scriptet hentede artefaktcommit `bf012cec78d2c34178eb4ba402a61a03c5b4e7b9`, meldte `Stopportdestination: KLAR` og bekræftede den nye WBFS SHA256 `72d42d059b6dcbb093ffcb138b431c848eda80eb42466625a544c28011944437`. En efterfølgende uafhængig `sha256sum` bekræftede både den nye destinationsfil og den bevarede gamle fil.

Den daværende coverkommando er kørt fra raw-URL for dokumentationscommit `7135b8dc8569133cd23d8de8beedbf5c8cb858d8` uden lokale kildefiler. Scriptet hentede WBFS fra `bf012cec78d2c34178eb4ba402a61a03c5b4e7b9` og coveret fra `93cfdf589ace4777c9564ac2eaf2fcf560985478`. Begge filer blev kopieret til separate midlertidige destinationsmapper med `Stopportdestination: KLAR`. Uafhængig `sha256sum` bekræftede WBFS `72d42d059b6dcbb093ffcb138b431c848eda80eb42466625a544c28011944437` og cover `d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b`. Den faktiske visning i USB Loader GX afventer den nonstokastiske instans’ covermappe og destinationskørsel.

GitHub Actionskørsel `52782847408` på commit `a6d6ce7e2194974e7f3108b86a459b76f3dcacd7` bestod de fem destinationscripttests og artefaktsammenligningen for den daværende scriptversion med `OK` for alle fire filer.

De automatiske kontroller dokumenterer bygning og discformat, ikke korrekt gengivelse, lyd, controllertid eller kamera på Wii.

## Historisk artefaktidentitet for stopporten

```text
176db28ff8d0d8cb5467f3082f5e7cf7277c050994c528bea511aed5503bbc87  stopport.dol
aa014d46c969e9e9f95faae71286cfe4d69122d0eb53fc0f794804acb1c14173  stopport [GRFP02].wbfs
d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b  GRFP02.png
```

Artefaktcommit for DOL og WBFS: `9ee153822a18717be96ff618784d127fbd582606`.
Covercommit: `93cfdf589ace4777c9564ac2eaf2fcf560985478`.

Den aktuelle artefakt er en ren standardbygning uden diagnostiske frame-markører og har endnu intet destinationsresultat. Artefaktcommit `9ee153822a18717be96ff618784d127fbd582606` indeholder maskefikseringen og de byteidentiske artefakter fra to fulde bygninger. `assignment_mask` fastlægges sammen med `assignment_ms` ved både klar tildeling og timeout. Resultatside 5 viser denne fastlagte maske i stedet for den levende `controller_mask` og markerer `KANALTIDER KAN LIGGE EFTER TIMEOUT`, fordi første klare kanaltider fortsat må registreres efter timeout. Rettelsen ændrer ikke `boot_start`, 2.000 ms-grænsen, WPAD-rækkefølgen eller startarkitekturen og er ikke et maskinelt resultat. Den foregående artefakt `09855153f0c5a1a7d7708fd466f217b2266e3c37` indeholdt startrækkefølgen, A-opfordringen og timeouthåndteringen og blev installeret på det fysiske USB-lager; dens resultater er arkiveret nedenfor. Kildegennemgangen af libogc commit `20d90e944b83c8991538e88b00b1e5f309428e85` fandt ingen VIDEO- eller GX-afhængighed i `WPAD_Init()`. Den foregående diagnostiske artefakt `def1611db5f7f2dfd4dcd7cd4a8dcc5b05e5e110` bestod de lokale værtstests, AddressSanitizer, UndefinedBehaviorSanitizer og to byteidentiske fulde bygninger. Dens GitHub Actionskørsel `52843900531` stoppede i destinationsscripttests, fordi det commit endnu havde den foregående pin. Pin- og dokumentationscommit `2e856c7b404629dc0d4083070b88bc191f2c3e6e` bestod kørsel `52845419275`. Den efterfølgende uddataændring `07f1c5f8622be60aa28de20a12eb676df7003583` bestod kørsel `52845554979`.

Den aktuelle maskefiksering er verificeret direkte fra raw-URL'er med fuldt artefaktcommit `9ee153822a18717be96ff618784d127fbd582606`. DOL `176db28ff8d0d8cb5467f3082f5e7cf7277c050994c528bea511aed5503bbc87` og WBFS `aa014d46c969e9e9f95faae71286cfe4d69122d0eb53fc0f794804acb1c14173` var byteidentiske med de versionsstyrede filer. Det publicerede script fra pin- og dokumentationscommit `4ba0df9621e235caad8aaaef2e787919085d7337` blev eksekveret fra en raw-URL med fuldt commit-SHA mod en tom, unik simuleret USB-mappe med covermappe. Det meldte `Stopportdestination: KLAR` og `Destinationsarbejde: PARKERET`; uafhængig SHA256-kontrol bekræftede WBFS og coveret `d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b`. GitHub Actionskørsel `52967982955` på `4ba0df9621e235caad8aaaef2e787919085d7337` bestod værtstests, PPC-bygning og artefaktsammenligning. Den fysiske Wii og det fysiske USB-lager er ikke ændret under denne verifikation.

Den foregående artefakt med tidlig WPAD er verificeret direkte fra raw-URL'er med fuldt artefaktcommit `09855153f0c5a1a7d7708fd466f217b2266e3c37`. DOL `6904e9eadc162ce973bd4a7ebc343e652f597c0db9b1c8f4aaddae04bb3c39b5` og WBFS `00c006ac48f12b92dce51784e7f70189181a1f05747af5308a67041625e46b1b` var byteidentiske med de versionsstyrede filer. Det publicerede script fra commit `958b731c18e694fdf60589a137a34f6dd7368a6b` blev først eksekveret fra en raw-URL med fuldt commit-SHA mod en tom, unik simuleret USB-mappe med `Stopportdestination: KLAR`. Samme scriptcommit blev derefter anvendt på Fedora-instansen mod `/run/media/cric/WII` med `--opdater` og afsluttede med status `0`. Den foregående fil blev bevaret som `/run/media/cric/WII/kontrol-backup-eohql_k0/stopport [GRFP02].wbfs`, og den installerede fil `/run/media/cric/WII/wbfs/stopport [GRFP02].wbfs` fik bekræftet SHA256 `00c006ac48f12b92dce51784e7f70189181a1f05747af5308a67041625e46b1b`. Coveret blev ikke ændret. Den aktuelle maskefiksering med WBFS `aa014d46c969e9e9f95faae71286cfe4d69122d0eb53fc0f794804acb1c14173` er ikke installeret på det fysiske lager.

GitHub Actionskørsel `52959942685` på WPAD-pincommit `958b731c18e694fdf60589a137a34f6dd7368a6b` stoppede under download af `composing-template.zip` med `curl: (35) Recv failure: Connection reset by peer`; det var ikke en kompileringsfejl. En omkørsel blev afvist med `Resource not accessible by integration`. Ved den efterfølgende statuskontrol svarede begge WIT-downloads med HTTP `502`, mens den officielle devkitPro-kilde gav HTTP `403` i de kontrollerede tilfælde. Den midlertidige pakkekilde svarede `200` i stickprøver, og dens reglerpakke havde forventet SHA256. Den lokale pakkecache bevarede de forventede hashes.

Den foregående timeoutartefakt er verificeret direkte fra raw-URL'er med fuldt artefaktcommit `ce4810ae122a17f13be29656cbfc942050be3d1b`. DOL `f996c0c46a04caa84f7ea69a25965a102175567e9c034a856ec243e72d65feb0` og WBFS `322d8e06f89c98ff29fb3ec2b1f5361eabd0c3c683f8448c9994ed613eaededd` var byteidentiske med de versionsstyrede filer. Det publicerede script fra pin- og dokumentationscommit `e55bad3fd1bfd2c061f5e9df71db5f237966b8b8` blev derefter eksekveret fra en raw-URL med fuldt commit-SHA mod en tom, unik simuleret USB-mappe med covermappe. Det meldte `Stopportdestination: KLAR` og `Destinationsarbejde: PARKERET`; uafhængig SHA256-kontrol bekræftede WBFS og coveret `d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b`. GitHub Actionskørsel `52957566563` på `e55bad3fd1bfd2c061f5e9df71db5f237966b8b8` bestod værtstests, PPC-bygning og artefaktsammenligning. Den fysiske Wii og det fysiske USB-lager er ikke ændret.

Det foregående raw-script fra `07f1c5f8622be60aa28de20a12eb676df7003583` er eksekveret mod en tom, unik simuleret USB-mappe med covermappe. Scriptet meldte `Stopportdestination: KLAR` og `Destinationsarbejde: PARKERET`. Uafhængig SHA256-kontrol bekræftede den daværende WBFS `43441b1e2c2d73d2a250d4d685fe6e454658f51db161d09d11fb694e61e2a753` og cover `d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b`. Den fysiske Wii og det fysiske USB-lager er ikke ændret under denne verifikation.

Den foregående rene artefakt er verificeret direkte fra raw-URL'er med fuldt artefaktcommit `05214ec33e46341ec1657b94d5671e6bc7e9c24a`. DOL `01312697a0171e376fe67bc92f459778234c0eaf07a31f076f571eba99e7eddd` og WBFS `e5d6a8847798c29f949c893e1718f978553768b16c31ff0888cd4e65c452b814` var byteidentiske med de versionsstyrede filer. Det publicerede script fra pin-commit `d19fa36b8418ad41d6948cc31ab1a48f1d09c580` blev derefter eksekveret mod en tom, unik simuleret USB-mappe med covermappe. Det meldte `Stopportdestination: KLAR` og `Destinationsarbejde: PARKERET`; uafhængig SHA256-kontrol bekræftede den nye WBFS og coveret `d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b`. GitHub Actionskørsel `52953626854` på `d19fa36b8418ad41d6948cc31ab1a48f1d09c580` bestod værtstests, PPC-bygning og artefaktsammenligning. Den fysiske Wii og det fysiske USB-lager er ikke ændret.

WBFSfilen fylder 8 MiB som enkeltfil. DOLfilen fylder 388.224 byte, og coveret fylder 2.753 byte. Alle filer er under FAT32s filstørrelsesgrænse.

## Kildebaseret startkæde

Det diagnostiske målepunkt er fastlagt som `main()` efter kontraktrevisionen. Tosekundersgrænsen er bortfaldet, så startpunktet er ikke længere en numerisk beståelsesblokering. Følgende er en kildegennemgang af USB Loader GX commit `e25c4f3501ed957b7db73f79c51fdf00715ab2e2`, libogc commit `20d90e944b83c8991538e88b00b1e5f309428e85` og den aktuelle stopportkilde. Det er ikke en ny tidmåling.

| Trin | Dokumenteret rækkefølge |
| --- | --- |
| 1. Loaderens oprydning | `GameBooter.cpp` kalder `AppCleanUp()` før `BootPartition()`. `sys.cpp` kalder `Wpad_Disconnect()` ved shutdown og ellers `WPAD_Shutdown()` |
| 2. Partition og apploader | `BootPartition()` finder og åbner partitionen, opsætter low memory og video og kalder `Apploader_Run()`. `apploader.c` læser apploaderheader og kode fra `APPLDR_OFFSET 0x2440`, kalder initialisering og hovedløkken, læser DOL-data med `WDVD_Read()` og henter det endelige indgangspunkt |
| 3. Patches og entrypoint | `GameBooter.cpp` anvender spillets patches og kalder derefter `Disc_JumpToEntrypoint()`. `disc.c` opsætter video og tid, kalder `__IOS_ShutdownSubsystems()` og `__exception_closeall()`, rydder et segment og springer til `AppEntrypoint` |
| 4. Libogcs CRT0 | `common_crt0.S` starter ved `__app_start`, udfører tidlig PPC- og stackinitialisering, rydder BSS og kalder `PPCExcptInit`, `KThreadInit`, `KIrqInit`, `SYS_Init()` og `SYS_PreMain()` før springet til `main`. `SYS_PreMain()` lukker IOS-deskriptorer, indlæser startup-IOS, initialiserer subsystemer, `CONF_Init()`, `WII_Initialize()` og `__SYS_SetBootTime()` |
| 5. Stopportens egen målestart | `main.c` sætter derefter `boot_start = gettime()`, aflæser hukommelsen og kalder `WPAD_Init()` før `VIDEO_Init()`. Den første HUD-tekst kommer senere |

Den lokale symbolkontrol med `powerpc-eabi-nm -n program/stopport.elf` for den aktuelle artefakt viste `__app_start` på `0x80003f00`, `main` på `0x8000403c`, `SYS_PreMain` på `0x800264b4` og `SYS_Init` på `0x80026e10`. DOL-headerens indgangspunkt ved offset `0xe0` er `0x80003f00`. Adresserne dokumenterer den aktuelle binære placering, ikke trinnenes varighed.

Den observerede sorte pause kan derfor omfatte trin 1–4 før stopportens eget `boot_start`. Kilderne fastlægger rækkefølgen, men kan ikke fordele pausens varighed mellem trinnene. `validate_measurement_start_documented()` fastlåser det diagnostiske målepunkt i `main()` og DOL-indgangspunktet mod udokumenterede ændringer. Loaderpausen og CRT0-initialiseringen før `main()` er ikke inkluderet i den viste tildelingstid og må ikke præsenteres som en samlet måling fra programmets indgangspunkt. Den bortfaldne tosekundersgrænse er ikke genindført som en anden timeout.

## Historiske minimale startresultater

Den installerede artefakt med tidlig WPAD havde DOL `6904e9eadc162ce973bd4a7ebc343e652f597c0db9b1c8f4aaddae04bb3c39b5` og WBFS `00c006ac48f12b92dce51784e7f70189181a1f05747af5308a67041625e46b1b`. Følgende fire modtagne resultatsider blev registreret. Alle viser `INIT VIDEO 27 MS WPAD 2 MS GX 1 MS` og `TILDELING TIMEOUT: 2010 MS / 2000`:

| Billede | WPAD klar | Vist maske | C1 / C2 / C3, første klare tid i ms | Vurdering |
| --- | ---: | ---: | --- | --- |
| `_DSF7414.JPG` | `250 MS` | `4` | `4294967295 / 4294967295 / 2250` | Ingen kanal var klar før grænsen ud fra de viste tider. Maske `4` kan være registreret efter timeout |
| `_DSF7415.JPG` | `250 MS` | `3` | `2290 / 1550 / 4294967295` | Kun C2 var klar før grænsen. Maske `3` opstod først, da C1 også blev klar efter timeout |
| `_DSF7417.JPG` | `230 MS` | `5` | `1310 / 2230 / 1850` | C1 og C3 var klar før grænsen, men C2 kom efter. Maske `5` er forenelig med timeout-tidspunktet |
| `_DSF7418.JPG` | `230 MS` | `7` | `1670 / 2650 / 2230` | Kun C1 var klar før grænsen. Maske `7` opstod først, da C2 og C3 også blev klar efter timeout |

`4294967295` betyder, at ingen klar tid var registreret. Den gamle resultatside brugte den levende `controller_mask`, mens `assignment_ms` var fastlagt. Den viste maske kunne derfor ændre sig efter timeout og må ikke tolkes som masken på måletidspunktet. Den daværende kilde frøs `assignment_mask` og markerede, at kanaltider kunne ligge efter timeout; denne præsentationsrettelse var ikke maskinelt verificeret.

Den nonstokastiske instans rapporterede desuden sort skærm i cirka et par sekunder før terminalteksten. Da `boot_start` sættes i `main()`, er den observerede pause ikke inkluderet i artefaktens nuværende tildelingsmåling. Det er en yderligere måleafgrænsning, som skal med i vurderingen. Ingen af disse resultater er en bestået kontraktmåling, og der skal ikke gennemføres gentagne manuelle forsøg blot for at få vist maske `7`. Fremtidige tests kræver et entydigt handlingssignal og en konkret teknisk ændring før ny destinationsvalidering.

## Historisk komplet destinationskørsel

Den foregående artefakt med DOL SHA256 `fb10a21bea2e190dd3c59e75a70d779372f9cbf232eb0410dbd64e959dcbc0be` og WBFS SHA256 `e1127d2f20288ca4ca4c8ed2bfd972a7d204d5872bce01fd5a853fa7e24b560b` gennemførte 6.000 S1-billeder, ti indlæsningscykler og alle ni guidede controllerforløb. Alle syv resultatsider er modtaget som `_DSF7398.JPG`–`_DSF7401.JPG` og `_DSF7403.JPG`–`_DSF7405.JPG`:

| Side og billede | Registrerede råværdier | Vurdering |
| --- | --- | --- |
| Side 1, `_DSF7398.JPG` | `KOMPLET: OK`, `BILLEDER: OK`, `HUK: OK`, `INDLAESNING: OK`, `OBJEKTER: OK`, `CONTROLLERE: FEJL`, `KAMERA: OK`, `MANGLENDE FIL: OK`, `TEKNISK SAMLET: FEJL` | Komplett forløb; controllerdelen er ikke godkendt, og de manuelle restpunkter er åbne |
| Side 2, `_DSF7399.JPG` | `6000/6000` billeder og `5999` intervaller; arbejde p95 `779 US`, p99 `779 US`, maksimum `783 US`; intervaller ≥40 ms `0`, `0,00 %` | Alle numeriske billedbudgetter bestået i den komplette kørsel |
| Side 3, `_DSF7400.JPG` | MEM1 min fri `22.949.376 B`; MEM2 min fri `54.182.592 B`; tab efter 10 cykler `0 B` på begge arenaer; topforbrug MEM1 `1.195.488 B`, MEM2 `204.096 B`; newlib maksimum `1.195.488 B`, fri ved minimum `15.872 B` | Hukommelsesbudgetter og stabilitet bestået |
| Side 4, `_DSF7401.JPG` | Kold denne start `1338 MS`; varm maksimum `1019 MS`; release maksimum `0 MS`; `10/10` cykler | Under de viste grænser, men diagnostiske markører udelukker endelig kontraktgodkendelse; to kolde starter mangler |
| Side 5, `_DSF7403.JPG` | Tildeling `14649 MS / 2000`; afbryd/genforbind `9/9`; inddata p95 `1 US / 60000`, `42` prøver; C1/C2/C3 `16/13/13`; VIDEO `29 MS`, WPAD `2 MS`, GX `1 MS` | Den daværende tildelingsgrænse var overskredet; efter den nuværende kontrakt er der ingen numerisk grænse for tildeling. Inddatasvar og prøveantal bestået; afbrydelses- og genforbindelsestiderne er operatørafhængige og ikke gyldige fysiske responstmålinger |
| Side 6, `_DSF7404.JPG` | Kamera alle synlige `100,00 %`; fuld okklusion maksimum `0 MS`; kamera i geometri maksimum `0 MS`; sammenhængende S1 `6000/60`; minimum P/E/PR/PA/lyd `3/12/32/256/16`; manglende fil `OK` | Objektive kamera-, objekt- og filkrav bestået i den komplette kørsel; subjektiv spilbarhed mangler |
| Side 7, `_DSF7405.JPG` | Kræver notering af kold tid, to yderligere genstarter, subjektiv kameravurdering og arkivering | Manuelle restpunkter er ikke lukket |

Controllerresultaterne på side 5 er:

| Forløb | Afbrydelse | Genforbindelse |
| --- | ---: | ---: |
| C1 #1 | `6840 MS` | `1420 MS` |
| C2 #1 | `5900 MS` | `2960 MS` |
| C3 #1 | `5060 MS` | `1880 MS` |
| C1 #2 | `4660 MS` | `1460 MS` |
| C2 #2 | `4660 MS` | `2100 MS` |
| C3 #2 | `4120 MS` | `1740 MS` |
| C1 #3 | `4820 MS` | `1520 MS` |
| C2 #3 | `4480 MS` | `1940 MS` |
| C3 #3 | `4840 MS` | `3420 MS` |

Tidsmarkeringen ligger før batteriudtagningen eller genindsættelsen. Tallene inkluderer derfor operatørens reaktionstid og måler ikke intervallet fra den fysiske afbrydelse eller genforbindelse, som kontrakten kræver. Den nonstokastiske instans har efterfølgende oplyst, at controllere forbinder øjeblikkeligt, når A trykkes. De lange genforbindelsestider kan derfor primært beskrive ventetiden frem til A og ikke selve radioforbindelsen. Programmets samlede `CONTROLLERE: FEJL` tilhører den daværende artefakt og vurdering. Den daværende visning indeholdt både 500 ms-grænsen for afbrydelse og den senere bortfaldne 2.000 ms-grænse for genforbindelse; de operatørafhængige tidspar kan ikke bruges til at afgøre nogen af dem. Den aktuelle artefakt adskiller operatørhandling fra systemdetektering gennem radiotilstande, men det ændrer ikke den historiske kørsels metodebegrænsning eller artefakttilhør.

Tildelingen på `14649 MS` er målt fra programstart til kanalmaske `7` og overskred den grænse, der gjaldt for denne historiske kørsel. Den grænse er senere bortfaldet og er ikke et aktuelt ikke bestået resultat. De separate initialiseringstider på `29 MS` for VIDEO, `2 MS` for WPAD og `1 MS` for GX viser, at den lange tid ikke skyldes GX-initialisering. USB Loader GX' `WPAD_Shutdown()` under startoverdragelsen er efterfølgende kildebekræftet. Den nonstokastiske instans har destinationsbekræftet, at A vækker controlleren med øjeblikkelig forbindelse. Der er derfor ingen aktuel anvisning om A-tryk straks efter START eller under sort skærm. En eventuel fremtidig validering skal have et separat teknisk og kontraktmæssigt grundlag og bruge synlige handlingssignaler.

Kørslen opfylder det numeriske krav om 6.000 S1-billeder og gennemfører ni guidede forløb. Den er ikke en bestået stopport for den aktuelle artefakt: dens controllerresponstider er metodeugyldige, kun én kold start er registreret for den foregående artefakt, den subjektive kameravurdering er ikke registreret, og dens diagnostiske markører udelukker endelig kontraktgodkendelse af indlæsningstiderne. Resultaterne kan desuden ikke overføres til den aktuelle WBFS. De syv billeder viser stopportens resultatsider, ikke USB Loader GX' menuer. Fem efterfølgende loaderbilleder `_DSF7407.JPG`–`_DSF7411.JPG` og `_DSF7413.JPG` dokumenterer derimod DiscID `GRFP02`, 2D-stien `usb1:/apps/usbloader_gx/images/2D/`, 3D-stien `usb1:/apps/usbloader_gx/images/`, korrekt cover i liste og carousel samt vedvarende pladsholder i gittervisningen.

## Historiske destinationsresultater for stopporten

Den foregående WBFS-artefakt med DOL SHA256 `5ffd0729ac0905bdeeb4e42263c9abd3c3110190340c12bce0a672f4baffbcb6` har en registreret kørsel på den fysiske Wii med synlige farverige kasser og partikler. RGB8-rettelsen har dermed passeret det tidligere stop ved `GRAFIK START`. Den tiende kørsel blev afbrudt med HOME ved `4920/6000` S1-billeder og `0/9` controllerforløb. De målte billedtider, intervaller, hukommelsesværdier, objektantal og inddatasvar holder deres grænser for den delvise kørsel. Kameraet og controllertildelingen overskrider derimod deres grænser. Stopporten er derfor ikke bestået. Alle syv resultatsider er nu arkiveret med følgende råværdier:

| Side og billede | Registrerede råværdier | Vurdering |
| --- | --- | --- |
| Side 1, `_DSF7361.JPG` | `KOMPLET: FEJL`, `BILLEDDER: FEJL`, `HUK: OK`, `INDLAESNING: OK`, `OBJEKTER: OK`, `CONTROLLERE: FEJL`, `KAMERA: FEJL`, `MANGLENDE FIL: OK`, `TEKNISK SAMLET: FEJL` | Afbrudt forløb samt reelle controller- og kamerafejl |
| Side 2, `_DSF7374.JPG` | `4920/6000` billeder, `4919` intervaller; arbejde p95 `1803 US`, p99 `2040 US`, maksimum `2196 US`; intervaller ≥40 ms `0`, `0,00 %` | Numeriske grænser overholdt for de 4.920 prøver, men ikke et komplet S1-forløb |
| Side 3, `_DSF7375.JPG` | MEM1 min fri `22.947.712 B`; MEM2 min fri `54.182.592 B`; tab efter 10 cykler `0 B` på begge arenaer; topforbrug MEM1 `1.195.488 B`, MEM2 `204.096 B`; newlib maksimum `1.195.488 B`, fri ved minimum `14.208 B` | Bestået |
| Side 4, `_DSF7376.JPG` | Kold denne start `2039 MS`; varm maksimum `1019 MS`; release maksimum `0 MS`; `10/10` cykler | Under grænserne, men diagnostiske markører gør tiderne uegnede til kontraktens endelige godkendelse |
| Side 5, `_DSF7377.JPG` | Tildeling `10009 MS / 2000`; afbryd/genforbind `0/9`; inddata p95 `1 US / 60000`, `96` prøver; C1/C2/C3 `32/30/34` | Tildeling ikke bestået; ni forløb mangler; inddatasvar og prøveantal bestået |
| Side 6, `_DSF7378.JPG` | Kamera alle synlige `22,68 % / 95 %`; fuld okklusion maksimum `6560 MS / 1000`; kamera i geometri maksimum `3300 MS / 100`; sammenhængende S1 `4920/60`; minimum P/E/PR/PA/lyd `3/12/32/256/16`; manglende fil `OK` | Kamera ikke bestået; objektkrav og manglende fil bestået |
| Side 7, `_DSF7379.JPG` | Kræver notering af kold tid, to yderligere genstarter, subjektiv kameravurdering og arkivering | Manuelle restpunkter er ikke lukket |

Kamerartefakten med DOL SHA256 `2102371e10e5e011be0b629401f7756bb60cdc4f5d6f67a16cd43c39e7794846` har et destinationsresultat fra en delvis kørsel. Den blev afbrudt med HOME ved `1873/6000` S1-billeder og `0/9` controllerforløb. Kameraet er destinationsbekræftet som OK i denne delvise kørsel, mens controllertildelingen på `3769 MS` stadig overskrider grænsen. Alle syv resultatsider er arkiveret:

| Side og billede | Registrerede råværdier | Vurdering |
| --- | --- | --- |
| Side 1, `_DSF7381.JPG` | `KOMPLET: FEJL`, `BILLEDDER: FEJL`, `HUK: OK`, `INDLAESNING: OK`, `OBJEKTER: OK`, `CONTROLLERE: FEJL`, `KAMERA: OK`, `MANGLENDE FIL: OK`, `TEKNISK SAMLET: FEJL` | Kamerafremskridt; afbrudt forløb og controllerfejl |
| Side 2, `_DSF7382.JPG` | `1873/6000` billeder, `1872` intervaller; arbejde p95 `778 US`, p99 `779 US`, maksimum `784 US`; intervaller ≥40 ms `0`, `0,00 %` | Numeriske grænser overholdt for den delvise måling |
| Side 3, `_DSF7383.JPG` | MEM1 min fri `22.950.016 B`; MEM2 min fri `54.182.592 B`; tab efter 10 cykler `0 B` på begge arenaer; topforbrug MEM1 `1.195.488 B`, MEM2 `204.096 B`; newlib maksimum `1.195.488 B`, fri ved minimum `16.512 B` | Bestået |
| Side 4, `_DSF7384.JPG` | Kold denne start `1339 MS`; varm maksimum `3679 MS`; release maksimum `0 MS`; `10/10` cykler | Under grænserne, men diagnostiske markører gør tiderne uegnede til endelig kontraktgodkendelse |
| Side 5, `_DSF7385.JPG` | Tildeling `3769 MS / 2000`; afbryd/genforbind `0/9`; inddata p95 `1 US / 60000`, `19` prøver; C1/C2/C3 `9/5/5` | Tildeling ikke bestået; ni forløb mangler; inddata bestået |
| Side 6, `_DSF7386.JPG` | Kamera alle synlige `100,00 %`; fuld okklusion maksimum `0 MS`; kamera i geometri maksimum `0 MS`; sammenhængende S1 `1873/60`; minimum P/E/PR/PA/lyd `3/12/32/256/16`; manglende fil `OK` | Objektive kamerakrav og objektkrav bestået i den delvise kørsel |
| Side 7, `_DSF7387.JPG` | Kræver tre kolde starter, subjektiv kameravurdering og arkivering | Manuelle restpunkter er ikke lukket |

Disse målinger erstatter ikke den foregående artefakts historik ovenfor. Det første forsøg med den daværende nyeste artefakt nåede controllertest `7/9`, før C1 mistede forbindelsen efter en genforbindelse og blinkede i alle fire dioder. Batterikontakten blev kontrolleret og fundet fin. POWER på fjernbetjeningen slukkede Wii-konsollen under testen, så det forsøg er afbrudt og ikke kan bruges som en komplet måling. Den efterfølgende kompletterede kørsel er registreret separat øverst med sine råværdier og metodebegrænsninger. På det daværende tidspunkt manglede tre kolde starter, en gyldig controllerresponsmåling og den subjektive kameravurdering; de senere rapporterede udsagn og deres artefaktforbehold er registreret øverst.

Den tidligere S1-observation `_DSF7360.JPG` viste samme forløb ved `4472/6000` med kanalmaske `7`, `E12 PR32 PA256 LYD16`, S1-serie `4471`, arbejde `1454 US`, interval `20000 US` og inddata `32/30/34`. Resultatside 2 præciserer den endelige afbrudte tælling til `4920/6000`.

Den aktuelle artefakt er kun til fejllokalisering. Den præsenterer `DI SUBMIT` umiddelbart efter IOS-submission og `DI CALLBACK` efter ventetiden, derefter `FIL OK` for hver fil. Efter lydfilen registreres parse, sceneinitialisering, `ASND_Init`, cacheflush, hver stemmes start, `ASND_Pause` og `SCENE KLAR`. Første interaktive billede opdeles i simulation, kamera, grafik og billedkopi. Den sidst viste markør på linje 16 skal noteres sammen med linje 15 og 17. Den aktuelle version retter desuden farveformatet til 24 bit `GX_RGB8`, så det svarer til de tre bytes, som `GX_Color3u8` sender. De ekstra præsentationer påvirker indlæsningstiderne, så denne artefakt kan ikke bestå kontraktens tidsbudgetter.

Coveret `GRFP02.png` er et separat 160×224 RGB-billede fremstillet fra de samme bane-, grafik- og startobjektdata. Det indeholder ikke fotografiets resultattekst og ændrer hverken WBFS-filen eller måleforløbet. Destinationsscriptet bekræftede filen `/run/media/cric/WII/apps/usbloader_gx/images/2D/GRFP02.png` med SHA256 `d39194ea692903cfa7e5acc2a8b782dbf156210b898daa1bdd861e0430e41d2b`. Loaderbilledet `_DSF7389.JPG` viser alligevel et pladsholderikon for `stopport`, ikke coveret. Den aktive `covers2d_path`, loaderens viste DiscID og en eventuel mellemlagring er derfor stadig uafklarede. Filens eksistens og hash alene beviser ikke den sti, som den kørende loader bruger. Den efterfølgende controlleropdatering blev bekræftet på destinationen med ny WBFS `e1127d2f20288ca4ca4c8ed2bfd972a7d204d5872bce01fd5a853fa7e24b560b`. Den foregående fil blev bevaret som `/run/media/cric/WII/kontrol-backup-nfmuotoo/stopport [GRFP02].wbfs`. Coverkontrollen meldte `Cover: OK` med uændret SHA256, men fandt ingen `GXGlobal.cfg` eller andre `GRFP02.png`-filer under `/run/media/cric`. Loaderens aktive coversti er derfor stadig ikke dokumenteret. Kildecommit `e25c4f3501ed957b7db73f79c51fdf00715ab2e2` viser, at `LoadCoverImage` først prøver `covers2d_path` og derefter `covers_path`, med både fuldt seks tegns DiscID og kort tres tegns ID. `GuiImageAsync` beholder `nocoverFlat.png`, medmindre det indlæste billede kan dekodes. Pladsholderen kan derfor skyldes forkert sti, afvigende DiscID eller PNG-dekodningsfejl. `Global Settings → Custom Paths` viser de aktive stier, og `GUI Settings → Display` kan vise DiscID. Ingen af disse værdier er ændret under diagnosen.

De fem nye loaderbilleder præciserer coverresultatet. `_DSF7410.JPG` viser `GRFP02` og det genererede cover i listevisning. `_DSF7411.JPG` viser samme cover i carouselvisning. `_DSF7409.JPG` viser 2Dstien `usb1:/apps/usbloader_gx/images/2D/`, og `_DSF7407.JPG` viser 3Dstien `usb1:/apps/usbloader_gx/images/`. `_DSF7413.JPG` viser fortsat gittervisningens pladsholder for `stopport`. DiscID, 2Dstien og PNGdekodning er derfor bekræftet fungerende i mindst to visninger; en generel fejl i coverfil eller sti er afkræftet.

Loadercommit `e25c4f3501ed957b7db73f79c51fdf00715ab2e2` viser, at både `GuiGameGrid` og `GuiGameCarousel` opretter `GuiImageAsync`, mens listevisningens `LoadCover` er synkron. Gitteret bruger `nocoverFlat.png` som startbillede og kalder `LoadCoverImage(..., false, false)`; carousel kalder `LoadCoverImage(..., true, false)`. `GuiImageAsync::ThreadAddImage()` lægger billedet i `List` under `ListLock`, men sætter derefter `ThreadSleep = false` og kalder `LWP_ResumeThread()` uden for låsen. Billedtråden læser `ThreadSleep`, kalder ved værdien `true` `LWP_SuspendThread()`, behandler derefter `List` og sætter til sidst `ThreadSleep = true`. Pladsholderen udskiftes først, når callback returnerer et billede med `GetImage()`.

Libogc commit `20d90e944b83c8991538e88b00b1e5f309428e85` bekræfter den relevante trådsemantik. `KThreadResume()` returnerer uden virkning, når suspensionstælleren er `0`. Et efterfølgende `KThreadSuspend()` øger tælleren fra `0` til `1` og sætter tråden på vent. Dermed er følgende tabte opvågning mulig: Billedtråden læser `ThreadSleep == true`, mens den stadig kører; grafiktråden tilføjer et billede, sætter `ThreadSleep = false` og kalder genoptagelse uden virkning; billedtråden udfører derefter suspendering på grundlag af den tidligere aflæsning. Køen forbliver da ubehandlet, og startbilledet forbliver synligt, indtil en senere genoptagelse vækker tråden. Dette er en kildebekræftet mulig synkroniseringsfejl, ikke en destinationsbekræftet rodårsag. At carousel deler samme asynkrone kø og alligevel har vist coveret, udelukker ikke en tidsafhængig fejl i gitteret.

Den deterministiske værtsmodel `tests/test_loader_queue_model.py` gengiver kun de relevante køtilstande og suspensionstilstande. Fem tilfælde er bestået: genoptagelse før suspendering efterlader det nye cover i køen med `nocoverFlat.png` vist, indtil en senere genoptagelse behandler det; genoptagelse af en allerede suspenderet tråd behandler køen normalt; og tre semaforbaserede tilfælde viser bevaret vækning før vent, behandling af flere billeder og vækning efter en tom vent. Modellen eksekverer hverken loaderens eller libogcs faktiske kode og beviser ikke, at netop dette forløb er hændt på den fysiske Wii. Semaformodellen er derfor kun et historisk designbevis og ikke et bevis for den nye patch. En ekstra genoptagelse eller en ændret PNG er ikke en rettelse.

En konkret rettelse ligger i `tredjepart/usbloadergx-gui-image-async.patch` med SHA256 `d2acb6bcd0116a706a1d5d37963877d5a21fa55590d91a088672d3afe95b9a4a`. Den erstatter `ThreadSleep` og suspension med `QueueCondition`, `LWP_CondWait()` og `LWP_CondSignal()`. Alle køoperationer er samlet under `ListLock`. Udpegningen og frigivelsen af `InUse` samt destruktionens ventetilstand bruger samme lås, mens callback og billeddekodning kører uden for låsen. Libogc commit `20d90e944b83c8991538e88b00b1e5f309428e85` er kontrolleret i `gc/ogc/cond.h` og `libogc/lwpcompat/lwpc_sync.c` for `LWP_CondInit`, `LWP_CondWait`, `LWP_CondSignal` og `LWP_CondBroadcast`.

`python3 scripts/kontroller_loaderrettelse.py` henter begge originalfiler gennem rawadresser med fuldt commitSHA og kontrollerer patchens samt originalfilernes SHA256. Den anvender rettelsen med `git apply --check` og `git apply`, kontrollerer de rettede filhashes og fraværet af aktiv suspensionskode og kompilerer derefter den faktisk rettede C++kilde med `-Wall -Wextra -Werror` mod små attrapper for LWP og GUI. Den eksisterende ubrugte trådparameter er den eneste undtagne advarsel. Kontrollen meldte `Loaderpatch: KLAR`. Den eksekverer ikke trådene og er hverken en fuld loaderbygning eller en fysisk covervalidering.

`python3 scripts/kontroller_loaderrettelse_ppc.py` genbruger den samme kontrol i `prepare_sources()` og kompilerer den rettede kilde med `powerpc-eabi-g++`, `-mcpu=750 -meabi -mhard-float -DHW_RVL` og de faktiske headere fra libogc 3.0.4. Den lokale kontrol meldte `Loaderpatch devkitPPC: KLAR`. Workflowen kalder scriptet efter `byg_grafik.sh`, så kontrollen også køres i CI med den digestfastlåste byggeværktøjskæde. Heller ikke denne kontrol eksekverer trådene eller bygger hele loaderen.

Den minimale videre validering er at anvende patchen på samme commit i et separat loaderbyg og registrere loaderens DOL SHA256. Ved et senere udtrykkeligt destinationsvalg kan netop det byg installeres med backup, hvorefter gitteret skal vise `GRFP02` uden ændrede stier eller PNG, mens liste og carousel samt skift væk fra og tilbage til gitteret kontrolleres for regression. Hvis pladsholderen består, skal loaderhash og resultat registreres som ikke bekræftet uden en blind PNGændring. Fuld loaderbygning og fysisk test er ikke udført, og dette checkpoint bestiller ingen installation eller manuelle handlinger. Intet er overført til `wiidev/usbloadergx`. Coverfil, WBFS og fysiske systemer er uændrede.

## Resultat efter genbrugsbeslutningen

Der er ingen åbne kontraktkrav i den aktuelle stopportvurdering efter den nonstokastiske instans’ beslutning. Matrixen øverst dokumenterer det accepterede grundlag for hvert krav. De tidligere evidenshuller og metodebemærkninger bevares som historik og er ikke slettet.

Stopporten er bestået, og prototype A Reaktorvagt er åbnet. Det tidligere bestilte generelle måleforløb er trukket tilbage. Samarbejdsudvidelsen, prototype B og indholdsudvidelsen har stadig egne porte. Væsentlige senere ændringer kræver ny regression.

Coverdiagnosen er et separat spor og ikke et yderligere kontraktkrav for stopporten. Den konkrete loaderpatch og den minimale valideringsplan er dokumenteret ovenfor. Fuld loaderbygning og en separat destinationsvalidering afventer stadig; coverarbejdet ændrer ikke den lukkede stopportvurdering.

## Historiske registrerede destinationsobservationer

Den første stopportartefakt havde DOL SHA256 `383610aee3efa7b0a4d3470b7499a72a29e13d747cc0d1fff2c71f0ee575a837` og WBFS SHA256 `3d54025e6175be10673387a4940d46d09c25e912158fe51b3f18c1d14a44b502`. Følgende observationer blev registreret på den fysiske Wii:

- MS-tælleren fortsatte under controllertildelingen.
- Første controller viste `1/3`; anden controller viste `3/3`.
- PLUS gav ingen reaktion.
- Efterfølgende vist `FEJL - PROGRAMMET ER IKKE FROSSET`, `DI-INIT FEJLEDE: 0 FD -1` og `TRYK HOME FOR AT AFSLUTTE`.
- HOME returnerede til Homebrew Channel.

Diagnosen er todelt. Den gamle skærmtekst brugte `controller_mask` direkte som antal. Maske `1` er kanal 1 alene, maske `3` er kanal 1 og 2, og maske `7` er alle tre kanaler. PLUS behandles ikke, før masken er `7` og klarfasen er nået. Den nye artefakt viser derfor både faktisk antal og maske.

Den efterfølgende artefakt havde DOL SHA256 `e74c91cb550a58e1a1f30151dd762a27418678ddd0a72e53ecf419a9d3cd2689` og WBFS SHA256 `83f3a4c88cf6def3e3614368ef48bc5933ad985483b12f5fe64d34738baba8d3`. Controllervisningen var rettet, men retest gennem USBLoader GX gav igen `DI_INIT FEJLEDE: 0 FD -1 - KRAEVER AHBPROT OG USBLOADER GX`. Den hidtidige AHBPROT-instruks løste derfor ikke discadgangen.

Den tredje artefakt havde DOL SHA256 `57a1d0315dcb06bbcc4f4ea1ec74ef3d7a05a9fbd6698b60ee43acd658b44958` og WBFS SHA256 `7f8faf81016cec75817943f8d3609fe681048c9a5e524b0415ee7f5972c55482`. Ved start gennem USBLoader GX frakobledes de tilknyttede controllere. Efter genforbindelse viste skærmen `1/3` og derefter `2/3`, mens MS-tælleren fortsatte. Efter tredje controller blev `FST PARSING FEJLEDE` vist. Da programmet ikke stoppede med `DI_OPEN FEJLEDE`, er direkte `IOS_Open` destinationsbekræftet for denne startkæde. Controllertællingen var rettet, men low-memory-FST-dataene kunne ikke parses.

Den fjerde artefakt havde DOL SHA256 `cdbbbc6a633c8f1cd6a28c058cd2a8d50c2c95307a505b71b5f99c6dcec022cb` og WBFS SHA256 `88ecf91b71fced2eba024040e6b740304008c40f874788f85bd904ffa8907a02`. Wii frøs ved tilkobling af tredje fjernbetjening. Der blev ikke registreret en fejllinje eller et præcist IOS-trin, så frysningspunktet er endnu ikke lokaliseret.

Den femte artefakt havde DOL SHA256 `3c2b46fb33bb16a1104beb1e40f7200edd0764aef0666538a90a5786f1fe25d8` og WBFS SHA256 `34ed18b508de442465b59ea44629f85bd64563173fba8557b08275620c7ce35e`. Første og anden controller viste `1/3` og `2/3`. Efter tredje controller viste skærmen kold indlæsning og `DI READ 00084000 22560`. Dette er sidste lydblok, fordi `153632 − 4 × 32768 = 22560`, og offsettet svarer til den femte læseblok. HOME returnerede til Homebrew Channel. Derefter blev `FST PARSING FEJLEDE` registreret, og næste HOME gav ingen reaktion, mens Wii var frosset. Det er ikke dokumenteret, om parserfejlen tilhører samme start eller en efterfølgende start.

Den sjette artefakt havde DOL SHA256 `0235b3948cb4eed1f304bfbbd81f9464efa9646a40b006c659f2ae0dacec5bb3` og WBFS SHA256 `31e7be2f6b482ea8c92a4a4ef1ee85c1b91c20749720ce1f860a2be92f286038`. Efter kold indlæsning viste den vedvarende:

```text
FIL READ stopport/audio.bin
DI READ 00084000 22560: 0 MS
HOME BLOKERET UNDER IOS-KALD
```

Dette er stadig sidste lydblok. `0 MS` beviser ikke et hængt disc-kald, fordi visningen oprettes før asynkron submission og ventetiden først måles derefter. Da `FIL OK` ikke præsenteres umiddelbart i denne version, kan billedet også være forældet efter et fuldført kald. Det præcise stopsted er derfor ikke lokaliseret.

Den syvende artefakt havde DOL SHA256 `1046668258eb6fbf8d104ea690e588ef3f85acf6e513b36c7dfc1d9edf7bde5f` og WBFS SHA256 `843741f050b19a9917c479c2f6dd9af95a0f75ac66f25af89a8cd06413feedc8`. Den nonstokastiske instans registrerede følgende vedvarende skærmbillede og en frosset Wii:

```text
KOLD INDLAESNING OG FOERSTE INTERAKTIVE BILLEDE
FIL OK stopport/audio.bin
GRAFIK START
HOME: AFSLUT OG VIS RESULTATER
```

`FIL OK` præsenteres først efter det sidste IOS-svar. `GRAFIK START` præsenteres først efter lydparsning, sceneinitialisering, `ASND_Init`, alle 16 stemmer, `ASND_Pause`, simulation og kamera. Disse trin er derfor destinationsbekræftet gennemført. `GRAFIK OK` præsenteres først efter `render_geometry()`, så observationen lokaliserer stoppet til gengivelsen eller kommandostrømmen til GX. HOME-linjen viser samtidig, at intet IOS-kald var aktivt.

Den ottende artefakt havde samme DOL og WBFS som den aktuelle RGB8-version. Den nonstokastiske instans leverede billedet `_DSF7349.JPG`, som viser farverige kasser og partikler bag resultatoversigten. Det destinationsbekræfter, at RGB8-rettelsen har fjernet den tidligere frysning ved første geometri. Billedet viser samtidig `KOMPLET: FEJL`, `BILLEDDER: FEJL`, `HUK: FEJL`, `INDLAESNING: FEJL`, `OBJEKTER: FEJL`, `CONTROLLERE: FEJL`, `KAMERA: FEJL`, `MANGLENDE FIL: FEJL` og `TEKNISK SAMLET: FEJL`. Disse markeringer viser, at den diagnostiske kørsel ikke har gennemført de krævede målinger. De er ikke en ny grafikfejl, og stopporten er ikke bestået.

Den niende registrerede observation bruger samme uændrede DOL og WBFS. Billedet `_DSF7352.JPG` er nyere end `_DSF7349.JPG` og viser stopportens egen resultatoversigt, ikke USB Loader GX. `HUK`, `INDLAESNING`, `OBJEKTER` og `MANGLENDE FIL` er ændret til `OK`, mens `KOMPLET`, `BILLEDDER`, `CONTROLLERE`, `KAMERA` og `TEKNISK SAMLET` fortsat er `FEJL`. Oversigten alene oplyser ikke de underliggende råværdier eller om en FEJL skyldes en overskredet grænse eller en ufuldstændig måling. Alle syv resultatsider skal derfor arkiveres, før de enkelte restpunkter kan diagnosticeres.

Den tiende registrerede observation bruger også samme uændrede artefakt. `_DSF7360.JPG` viser et igangværende S1-forløb ved billede `4472/6000` med `KANALMASKE 7`, `E12 PR32 PA256 LYD16`, `S1 SERIE 4471`, `ARBEJDE 1454 US`, `INTERVAL 20000 US` og `INDDATA 32/30/34`. De efterfølgende syv resultatsider `_DSF7361.JPG` og `_DSF7374.JPG`–`_DSF7379.JPG` viser, at kørslen blev afbrudt ved `4920/6000`. Kildens hovedløkke sætter `aborted` og åbner resultaterne, når HOME trykkes under S1. Det forklarer `KOMPLET: FEJL`, billedtællingens manglende 6.000 prøver og de manglende ni controllerforløb. Det forklarer ikke controllertildelingen på `10009 MS` eller kameraets målte overskridelser. De fulde råværdier og deres vurdering står i tabellen ovenfor.

Libogc-kilden commit `20d90e944b83c8991538e88b00b1e5f309428e85` viser, at `DI_Init` returnerer `0` før `IOS_Open`, når `__di_check_ahbprot()` er `0`. Det forklarer fejlen i de to første artefakter. Den sjette diagnostiske artefakt viste varige `BOOT`-, `FST`- og `FIL`-statusser, rapporterede parserens kilde-linje og rodmetadata, blokerede HOME under aktive kald og brugte asynkron `DI CLOSE` med samme timeoutbeskyttelse. Den syvende artefakt bevarede disse kontroller og tilføjede de præcise trinmarkører beskrevet ovenfor. Markørernes virkning er destinationsbekræftet gennem `GRAFIK START`. Den ottende artefakt bevarede markørerne og rettede den fundne RGB-formatfejl. Rettelsens virkning er destinationsbekræftet med synlig grafik. Formålet med markørerne var at adskille læse-, parser-, lyd- og førstebilledforløb uden at lade et sent IOS-svar skrive til en genbrugt buffer. Den tiende observations råværdier er arkiveret ovenfor. En komplet S1-måling og de ni controllerforløb er ikke dokumenteret, kameraet og controllertildelingen har målte overskridelser, og stopporten er ikke bestået.

## Tekniske fund for stopporten

- Den faktiske WIT-genererede FST giver rod og øverste mappe samme navn-offset. Rodnavnet indgår ikke i stisøgningen. Den portable parser og den uafhængige Pythonvalidator er rettet og testet mod dette format.
- Bootheaderen læses på partitionsdataoffset `0`. Felterne ved `0x424`, `0x428` og `0x42c` angiver FST-offset, størrelse og maksimum som big-endian-værdier, der multipliceres med fire. Validatoren kontrollerer størrelsen mod den udpakkede FST og at `main.dol` ikke overlapper FST.
- FST-filoffsets er relative til partitionsdataene. Dolphin commit `eb282819b2cf1a1fe8dcfa58a36354a777b3c0d0` viser i `VolumeWii::PartitionOffsetToRawOffset`, at den åbnede partitions data-base lægges til ved decrypting reads. Den anvendte `DVD_LOW_READ`-adressering med FSTens `offset >> 2` er derfor konsistent med IOS-kæden.
- To midlertidige byggehypoteser blev afprøvet og forkastet. For artefakt `57a1d031...` er `0x5460 + 0x5df60 = 0x633c0`, så DOL slutter præcist ved FST-start uden overlap. Ekstra generering af `sys/fst.bin` før WIT-komponering ændrede ikke bootmetadata. Disc-layoutet er derfor ikke den påviste årsag til low-memory-parserfejlen.
- Den fastlåste libogc-kilde commit `20d90e944b83c8991538e88b00b1e5f309428e85` viser, at `GX_Init` bruger `VIDEO_GetPreferredMode(NULL)`. Den tidligere diagnose konfigurerede `TVPal576IntDfScale` direkte. Stopporten gentager derfor pixelformat, feltmode, viewport, scissor og displaykopi eksplicit efter `GX_Init`. Dette er en kildebaseret hypotese til de tidligere billedfejl, ikke en destinationsbekræftet rodårsag.
- Disc-læseren bruger 32-byte-justerede buffere, kommandofelter og offsets samt mellemlager for delvise blokke. `DI_Mount` og low-memory-FST-pegeren bruges ikke. IOS-kaldene er asynkrone og sekventielle og bruger ikke libdis statiske mutex. Timeout annullerer ikke kalden; bufferen og filreferencen forbliver aktive, indtil callback er modtaget. HOME blokeres under aktive kald, og `DI CLOSE` følger samme regel. Parserens fejlsted og varige filstatusser registreres separat.
- Den fastlåste libogc-header commit `20d90e944b83c8991538e88b00b1e5f309428e85` definerer `GX_RGB8` som 24 bit RGB og `GX_RGBA8` som 32 bit RGBA. `emit_vertex()` bruger `GX_Color3u8`, som sender præcist tre U8-værdier. Den tidligere kombination `GX_CLR_RGB` og `GX_RGBA8` lod derfor GX forvente fire farvebytes, mens CPUen sendte tre. Det forskød vertexstrømmen ved første geometri og passer med den destinationslokaliserede frysning ved `GRAFIK START`. Formatet er rettet til `GX_CLR_RGB` og `GX_RGB8`; den efterfølgende destinationskørsel viste farverige kasser og partikler uden den tidligere frysning.
- Den foregående kamerakollision afprøvede ni afstande langs samme stråle. Hvis alle var blokerede, blev den sidste kandidat alligevel brugt, og målet kunne også ligge inde i geometri. Den nye portable modul bruger et fast højt offset, gruppetilpasset afstand og tvungen placering over geometriens toppe. Direkte tests af den faktiske modul giver mindst `99,07 %` synlighed, højst `80 MS` okklusion og `0 MS` inde i geometri over fem gange 6.000 billeder. Dette er et værtsresultat, ikke en Wii-validering.
- Den Wii-målte controllertildeling på `3769 MS` omfattede ventetid efter, at controllere kunne være klar, fordi GX og sampleallokering blev initialiseret før hovedløkkens tildelingskontrol. Den efterfølgende artefakt registrerede maske `7` efter VIDEO og WPAD, men før GX. Den daværende tosekundersgrænse er senere bortfaldet og er ikke gældende for den aktuelle artefakt.
- USB Loader GX commit `e25c4f3501ed957b7db73f79c51fdf00715ab2e2` kalder `WPAD_Shutdown()` i `AppCleanUp()` før `Disc_JumpToEntrypoint`. Loaderens afbrydelse under startoverdragelsen er dermed kildebekræftet. Den aktuelle artefakt registrerer WPAD-klar-tid og første klare tid for hver kanal uden numerisk tildelingsgrænse. Den nonstokastiske instans har oplyst, at A giver øjeblikkelig forbindelse. A skal trykkes efter det synlige handlingssignal og ikke under sort skærm. HOME kan afbryde ventetiden manuelt.
- Libogc commit `20d90e944b83c8991538e88b00b1e5f309428e85` skelner `WPAD_ERR_NOT_READY` under håndtrykket fra `WPAD_ERR_NONE`, når probing er klar. Det portable modul `controller_timing.c` måler afbrydelse fra sidste klare prøve og genforbindelse fra første `WPAD_ERR_NOT_READY` uden numerisk maksimumgrænse. Otte værtstests og sanitizere er bestået; direkte overgang til klar uden observeret håndtryk markeres ugyldig. Destinationsresultatet afventer.
- `scripts/pak_stopport_cover.py` fremstiller coveret med Python standardbibliotek fra `level.txt` og `graphics.txt`. Startobjekterne og den deterministiske partikelrækkefølge stammer fra programmets initialisering. Projektile- og partikelstørrelser har et minimalt coverformat på 0,10 for at forblive synlige ved 160×224. Coveret er illustrativt og ikke en måling af gengivelseshastighed eller billedkvalitet.
- En dokumentationsnote om `ASND_SetInfiniteVoice` blev efterprøvet mod den fastlåste implementering i libogc commit `20d90e944b83c8991538e88b00b1e5f309428e85`. Implementeringen initialiserer selv stemmens adresser, løkke, lydstyrke og flag og returnerer `SND_OK` for gyldige argumenter. Den kræver ikke et forudgående `ASND_SetVoice`-kald i denne kildeversion. Lyd-API'et er derfor ikke ændret på grundlag af den afvigende dokumentationsnote, og hypotesen er ikke destinationsbekræftet som rodårsag.
- WITs `files/`-mappe er roden for de reelle filer. `files/stopport/level.bin` svarer derfor til programmets FST-sti `stopport/level.bin`.

## Byggeomgivelse

Bygningen køres i det officielle og digestfastlåste image `devkitpro/devkitppc:20260127@sha256:f6e17cfed21368913d289d42b7ad1897ca4f699ca4e53ae4b4715cddadec2c7a`. Den anvendte oversætter er `powerpc-eabi-gcc (devkitPPC) 15.2.0`.

De ni devkitPropakker hentes midlertidigt fra `wii.leseratte10.de` via `scripts/pakkearkiv.tsv` med `GRAFIK_PACKAGE_ARCHIVE=1`. Alle pakker kontrolleres mod fastlåste SHA256værdier. WIT 3.05a r8638 og `composing-template.zip` hentes fra `wit.wiimm.de` med fastlåste kontrolsummer. Arkivløsningen skal fjernes, når en officiel forsyningsvej igen er mulig.

## Afvigelse fra konceptbasis

Validatoren `scripts/valider_artefakter.py` tillader afvigende værdier for ticketens afledte maskebyte ved `0x24c` og `0x24d`. Maskebytene afledes af ticketindholdet herunder title ID, som afviger med DiscID `GRFP02` fra konceptbasisens `KBPP01`.

De væsentlige kontroller bevares: Kun byte `0x1f1`, `0x24c` og `0x24d` må ændres, nøgleindekset skal gå fra 151 til 0, og title key skal være uændret.

## Historik for kubediagnosen

Følgende afsnit beskriver den tidligere kubediagnose og ikke den aktuelle stopportartefakt.

### Automatisk resultat for den diagnostiske artefakt

GitHub Actionskørsel `52644258252` på commit `be35549` gennemførte bygning og validering. Lokal bygning i den stokastiske symbolsyntetisators sandkasse gav byteidentiske artefakter. Den afsluttende sammenligning meldte `OK` for både DOL og WBFS.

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

### Artefaktidentitet for den diagnostiske artefakt

```text
8dfb9c6aade6d8635c2ce78cbd9d98798f47d85338c4f86f7a5e62c008167d82  grafik.dol
5a8f1c3414433e4a32580fd236fe7fd7be3c3f56bf88fce95c063a17189c43d9  grafik [GRFP01].wbfs
```

WBFSfilen fyldte 6 MiB som enkeltfil.

### Første teksturerede version

SHA256 for DOL `d4c8be173fa047a889121106dc8e855c8973c95f3da40395c0b49d09849f69bd` blev startet via USBLoader GX. Resultatet var lodrette lilla og mørkegrønne striber med en vandret forskydning samt en frosset Wii.

### Anden teksturerede version

SHA256 for DOL `844db2bd25d1c464c5f466c3b6e647736204e17b5fd39ed436d66d9e3e6b6a08` viste tekstfasen korrekt. Efter tekstfasen viste destinationsmaskinellen et blåt geometrisk mønster med store blokke og lodrette striber. Det medfølgende billede havde filnavnet `_DSF7342.JPG` i den første fremsendelse og `_DSF7345.JPG` i den korrigerede fremsendelse. Det korrigerede billede er det gældende observationsgrundlag.

Resultatet beviser ikke en bestemt rodårsag. Det viser heller ikke, at den efterfølgende diagnostiske version er rettet på destinationsmaskinellen.

### Diagnostisk version med to kuber

SHA256 for DOL `8dfb9c6aade6d8635c2ce78cbd9d98798f47d85338c4f86f7a5e62c008167d82` er bygget og automatisk valideret. Destinationsresultatet er endnu ikke registreret.

Programmet udskrev `fbWidth`, `efbHeight`, `xfbHeight`, `viWidth`, `viHeight`, `xfbMode`, `aa`, `field_rendering` og `yscale`. Efter en forsinkelse på 200 VSync skulle gengivelsen vise en grøn fjern kube til højre og en rød nær kube til venstre på mørkeblå baggrund. Den røde kube skulle delvist skjule den grønne i overlapfeltet.

### Rettet teknisk diagnose for kubediagnosen

Den tidligere dokumentation hævdede fejlagtigt, at `GX_Color3f32` afsendte tre floatværdier på 12 byte. Den faktiske inlinefunktion i den anvendte headerfil fra libogc konverterer hvert argument til U8 og afsender tre byte gennem `wgPipe->U8`.

| Funktion | Faktisk afsendelse | Anvendt format i kubediagnosen |
| --- | --- | --- |
| `GX_Position3f32` | Tre F32værdier, 12 byte | `GX_POS_XYZ`, `GX_F32` |
| `GX_Color3f32` | Tre U8værdier, 3 byte | `GX_CLR_RGB`, `GX_RGBA8` |
| `GX_TexCoord2f32` | To F32værdier, 8 byte | `GX_TEX_ST`, `GX_F32` |

Kubediagnosen brugte `GX_PASSCLR`, `GX_COLOR0A0` og vertexfarver uden teksturer. `GX_SetCopyFilter` blev kaldt med `rmode->aa`, `rmode->sample_pattern`, `GX_TRUE` og `rmode->vfilter`.

Tidligere ændringer omfattede fjernelse af vertexfarver, flisebaseret teksturkonvertering og ændringer af displaykopiens opsætning. Ingen af disse ændringer er dokumenteret som en isoleret og destinationsbekræftet rettelse.

### Kubediagnosens forhold til strategien

Den tidligere prototype dækkede ikke kravene til maskinellets og kameraets stopport:

- Kun HOME blev aflæst; tre controllere med tildeling, afbrydelse og genforbindelse var ikke testet.
- To enkle kuber var ikke repræsentativ grafik med figurer, fjender og effekter.
- Fast perspektiv var ikke en gruppekameratest i realistisk banegeometri.
- Indlæsning og frigivelse af baner, lyd og filadgang var ikke implementeret.
- MEM1, MEM2, billedtid, indlæsningstid og objekttal blev ikke målt.

Den aktuelle status for stopporten står øverst i dette dokument. Prototype A, samarbejdsudvidelsen, prototype B og indholdsudvidelsen må ikke registreres som påbegyndte eller beståede på grundlag af automatiske byggeresultater.
