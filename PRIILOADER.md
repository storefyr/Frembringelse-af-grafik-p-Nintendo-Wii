# Priiloader

## Aktuel status og afgrænsning

Priiloader er installeret på Wii’en og starter før den almindelige System Menu. Det er et separat systemspor, som ikke må forveksles med USB Loader GX, NANDkontrol, TMDeksport eller IOS249Kontrol.

Den nonstokastiske instans har bekræftet, at den første Priiloadermenu kom frem, fordi **RESET blev holdt inde under opstart**. Menuens opståen er dermed forklaret og er ikke i sig selv en fejl eller et bevis på en mursten.

Priiloader kan give adgang til System Menu, Homebrew Channel og BootMii IOS og kan derfor være en ekstra genoprettelsesvej. Det er ikke en garanti mod alle fejl. Menupunktet `BootMii IOS` beviser ikke, at en NAND-backup findes, og Priiloader gør ikke en efterfølgende IOS-genindlæsning risikofri.

Der er ikke registreret nogen bekræftet gemning af ændrede Priiloaderindstillinger. Billedet af indstillingssiden viser de daværende værdier, men kan ikke alene afgøre, om de var ændret før fotografiet. En tidligere retur med **B** er rapporteret, men menuidentiteten var dengang ikke afklaret. Den kan derfor ikke registreres som et entydigt gennemført `System Menu`-forløb eller bruges til at placere Priiloader i den senere GX-menuopdeling.

## Registrerede bilag

Fotografierne versionsstyres ikke i depotet. Deres identitet og aflæsninger bevares her efter depotets hidtidige dokumentationsmønster.

| Bilag | Størrelse | SHA256 | Registreret indhold |
| --- | ---: | --- | --- |
| `_DSF7444.JPG` | 1.676.531 byte | `0f517b9f356b4a995de5b39602268b2f0c7253ce326cd5a69d878071d5f0b534` | Priiloaders hovedmenu, `IOS v80`, `Systemmenu v514` og `Priiloader v0.9 (r0x03225439)` |
| `_DSF7447.JPG` | 213.699 byte | `1cb98365e74ab0ac97bf75e0ffea442758f7136dcd7e2c6c27ec64b9d3aea8ca` | Priiloaders indstillingsside med autoboot, returvalg og øvrige viste værdier |

## Hovedmenuen i `_DSF7444.JPG`

```text
System Menu
Homebrew Channel
BootMii IOS
Launch Title
Installed File
Load/Install File
System Menu Hacks
Check For Update
Set Password
Settings

IOS v80
Systemmenu v514     Priiloader v0.9 (r0x03225439)
Priiloader is a mod of Preloader 0.30
```

`IOS v80` og `Systemmenu v514` er rå skærmværdier. Der udledes ikke en region eller en yderligere versionsmapping alene fra fotografiet.

Menuen viser startmuligheder og administrationsfunktioner. Den viser ikke den præcise cIOS-base, d2x-modulernes fulde versionsidentitet, modifikationens dato eller en eksisterende NAND-backup.

## Indstillingerne i `_DSF7447.JPG`

| Indstilling | Vist værdi | Begrænset tolkning |
| --- | --- | --- |
| `Autoboot` | `Installed File` | Automatisk start er konfigureret til en installeret fil. Filens identitet og sti fremgår ikke af billedet og må ikke gættes. |
| `Return to` | `System Menu` | Returfunktionen er konfigureret til System Menu. |
| `Shutdown to` | `Power Off` | Lukkefunktionen er konfigureret til Power Off. |
| `Stop disc on startup` | `off` | Den viste discstopfunktion er slået fra. |
| `Light slot on error` | `off` | Den viste slotlysfunktion er slået fra. |
| `Ignore standby` | `off` | Standby ignoreres ikke efter den viste indstilling. |
| `Background Color` | `Black` | Baggrundsfarven er Black. |
| `Protect Priiloader` | `off` | Priiloaderbeskyttelsen er slået fra. |
| `Protect Autoboot` | `off` | Autobootbeskyttelsen er slået fra. |
| `Dump Gecko output` | `off` | Geckooutput dumpes ikke efter den viste indstilling. |
| `Show Beta Updates` | `off` | Betaopdateringer vises ikke efter den viste indstilling. |
| `Use System Menu IOS` | `on` | Priiloader er konfigureret til at bruge System Menu IOS. Det er foreneligt med den separate visning `IOS v80`, men oplyser intet om cIOS 249’s base. |

Nederst viser billedet `save settings` og `Exit Menu`. Ingen af delene skal vælges som en del af dokumentationsarbejdet.

## Forhold til de tidligere loaderobservationer

`Autoboot: Installed File` og `Return to: System Menu` kan være relevante for opstartsvejene og returvejene. Den nye menuidentifikation i [GXMENUER.md](GXMENUER.md) rapporterer imidlertid retur til GX-menu1 efter HDD-timeout, ikke entydigt til original Wii-menu. Priiloaders rolle i den retur er derfor stadig ikke bevist.

Det er ikke bevist, at USB Loader GX blev startet som Priiloaders `Installed File`. De rå observationer af timeout og B-respons bevares, men de tidligere menulabels og B-fortolkninger er ikke gældende som fysiske konklusioner. Den gennemførte offlineanalyse i [GXMENUER.md](GXMENUER.md) adskiller HDD-venten, intern WBFS-kanallisteovergang, `Sys_LoadMenu()`, `Sys_BackToLoader()`, HOME og spillets `Return To`. `returnTo = UNEO` bruges ved et senere startet spil eller kanal, ikke som loaderens HDD-timeout-handler. Priiloaders og UNEO-forwarderens præcise placering i den aktive startkæde er stadig uafklaret, og der bestilles ingen fysisk handling.

## Hvad Priiloader kan og ikke kan bruges til

Priiloader kan:

- starte System Menu, Homebrew Channel og BootMii IOS.
- give adgang til eksisterende skrivebeskyttede diagnoser gennem Homebrew Channel.
- vise konfigurationen for start og retur som den i `_DSF7447.JPG`.
- udgøre en ekstra genoprettelsesvej i nogle fejltilfælde.

Priiloader kan ikke alene fastslå:

- om cIOS-basen er IOS 56 v5661 eller v5662.
- hele cIOS’ets byteidentitet eller fysisk USB-funktion.
- hvornår Wii’en blev modificeret.
- hvilken fil `Installed File` præcist peger på ud fra det modtagne indstillingsbillede.
- om en brugbar NAND-backup findes.

## Nuværende handling

Den offline og skrivebeskyttede analyse er gennemført. Der bestilles ingen ændring af Priiloaderindstillinger og ingen brug af `Check For Update`, filinstallation, systemopdatering, cIOS-geninstallation eller fysisk kørsel af IOS249Kontrol.

Hvis Priiloader senere vises ved en helt normal opstart uden RESET, skal det registreres som en ny observation før nogen autobootindstilling ændres. Der bestilles ikke et nyt fysisk forsøg i dette checkpoint.
