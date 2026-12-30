# Frembringelse af grafik på Nintendo Wii

## Formål

Depotet følger den reviderede strategi i [STRATEGI.md](STRATEGI.md) og den foreløbige kontrakt i [KONTRAKT.md](KONTRAKT.md). Det langsigtede mål er en original motor til actioneventyr i tredjeperson på Wii med op til tre lokale spillere, ét fælles kamera og ét visningsområde.

Den aktuelle kode er kun en minimal diagnose af GX. Den er hverken en færdig grafikmilepæl eller et bevis for strategiens stopport for maskinel og kamera.

Programmet bygger på den bekræftede startkæde fra [Voxelibre-p-Nintendo-Wii](https://github.com/storefyr/Voxelibre-p-Nintendo-Wii) med IOS 53 og `common_key_index = 0`.

## Aktuel status

Den aktuelle kilde ved commit `be35549` udskriver videoparametre og gengiver derefter to kuber uden teksturer:

- Fjerneste kube: grøn vertexfarve, højre side, Z = −4,0.
- Nærmeste kube: rød vertexfarve, venstre side, Z = −2,0.
- Baggrund: mørkeblå.
- Fast perspektiv med `guPerspective` og dybdetest med `GX_SetZMode(GX_TRUE, GX_LEQUAL, GX_TRUE)`.
- HOME afslutter programmet.

Aktuelle artefakter:

```text
8dfb9c6aade6d8635c2ce78cbd9d98798f47d85338c4f86f7a5e62c008167d82  grafik.dol
5a8f1c3414433e4a32580fd236fe7fd7be3c3f56bf88fce95c063a17189c43d9  grafik [GRFP01].wbfs
```

GitHub Actionskørsel `52644258252` bestod bygning, validering og sammenligning med de versionsstyrede artefakter. Destinationsresultatet for netop denne artefakt er endnu ikke registreret.

## Destinationshistorik

| SHA256 for DOL | Registreret resultat |
| --- | --- |
| `d4c8be17...` | Lodrette lilla og mørkegrønne striber samt frosset Wii. |
| `844db2bd...` | Tekstfasen vist korrekt; efterfølgende vist et blåt geometrisk mønster med blokke og lodrette striber. |
| `8dfb9c6a...` | Afventer registreret destinationsresultat. |

Det oprindelige delmål med to procedurelt teksturerede kuber er derfor ikke dokumenteret som bestået på destinationsmaskinellen.

## Teknisk diagnose

Analysen af de anvendte headerfiler fra libogc har verificeret disse dataformater:

| Funktion | Faktisk afsendelse | Passende vertexformat |
| --- | --- | --- |
| `GX_Position3f32` | Tre F32værdier, 12 byte | `GX_POS_XYZ`, `GX_F32` |
| `GX_TexCoord2f32` | To F32værdier, 8 byte | `GX_TEX_ST`, `GX_F32` |
| `GX_Color3f32` | Tre U8værdier, 3 byte | `GX_CLR_RGB`, `GX_RGBA8` |

Den tidligere beskrivelse af `GX_Color3f32` som afsendelse af tre floatværdier på 12 byte var forkert. Funktionen konverterer argumenterne til U8 og afsender tre byte.

Den aktuelle diagnose bruger det rettede farveformat og `GX_SetCopyFilter` med værdierne fra `TVPal576IntDfScale`. Teksturer er midlertidigt fjernet for at adskille fejl i geometri, projektion og dybdetest fra teksturhåndtering. Denne adskillelse er endnu ikke bekræftet på destinationsmaskinellen.

## Næste port

Trin 1 er fastlagt i [KONTRAKT.md](KONTRAKT.md). Kontrakten opdeler motorkerne, spilmoduler og indhold, definerer prototype A som Reaktorvagt og prototype B som Trykkammer, og fastlægger genbrugstesten, Belastning S1 samt foreløbige numeriske budgetter.

Næste artefakt er den minimale, belastede test for stopporten. Den skal på den fysiske Wii måle tre controllere, repræsentativ grafik, gruppekamera, indlæsning, frigivelse, billedtid, objekttal samt MEM1 og MEM2 efter kontraktens afsnit 7 og 8.

Den aktuelle kubeprototype opfylder ikke disse krav. Stopporten er ikke bestået, og prototype A er ikke åbnet.

## Bygning på GitHub Actions

Alle bygninger køres på GitHub Actions med [.github/workflows/byg.yml](.github/workflows/byg.yml). Workflowen startes ved PRændringer, push til `main` og manuel start. Der skal ikke køres en bygning på den nonstokastiske instans’ maskinel.

Workflowen kører `./scripts/byg_grafik.sh` i det officielle og digestfastlåste image `devkitpro/devkitppc:20260127`. Workflowen sætter midlertidigt `GRAFIK_PACKAGE_ARCHIVE=1`, så de ni devkitPropakker hentes fra de verificerede adresser i `scripts/pakkearkiv.tsv` på `wii.leseratte10.de`. Alle filer kontrolleres mod de oprindelige SHA256krav. Tredjepartsarkivet er en midlertidig løsning, som skal fjernes, når en officiel forsyningsvej igen er mulig.

Resultater:

- `artefakter/grafik.dol`
- `artefakter/grafik [GRFP01].wbfs`
- `artefakter/SHA256SUMS`

Artefakterne versionsstyres, så færdige filer kan hentes fra GitHub uden en lokal bygning.

## Realiseret kæde

1. `program/source/main.c` kompileres med devkitPPC og libogc 3.0.4.
2. `elf2dol` frembringer det selvstændige program til Wii som DOL.
3. Programmets DOL lægges som `sys/main.dol` i den åbne diskskabelon fra HackMii.
4. WIT ændrer DiscID til `GRFP01`, titel til `grafik` og region til `EUROPE`.
5. TMDsystemversion ændres fra IOS 21 til IOS 53.
6. `common_key_index` ændres fra `151` til `0`.
7. WIT skriver WBFSfilen og verificerer partitionskontrolsummer.
8. `scripts/valider_artefakter.py` kontrollerer DOLafsnit, startpunkter, diskmetadata, IOS, nøgleindeks og byteidentitet efter udpakning.

Kilder og licenser for den medfølgende apploader og HackMii ISO er beskrevet i [tredjepart/KILDE.md](tredjepart/KILDE.md). De faktiske valideringsresultater findes i [VALIDERING.md](VALIDERING.md).
