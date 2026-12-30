# Frembringelse af grafik på Nintendo Wii

## Formål

Dette depot frembringer et minimalt C-program med libogc, der viser to skærmoverlappende kuber med hver sin procedurelt genererede tekstur, fast perspektiv og korrekt dybdetest på en Nintendo Wii PAL med 50 Hz.

Programmet bygger på den bekræftede konceptbasis fra [Voxelibre-p-Nintendo-Wii](https://github.com/storefyr/Voxelibre-p-Nintendo-Wii), som dokumenterede, at en egenudviklet WBFSfil kan startes på destinationsmaskinellen gennem USBLoader GX med IOS 53 og `common_key_index = 0`.

## Gengivelsesmilepæl

Den afsluttede gengivelsesmilepæl er:

- Videotilstand `TVPal576IntDfScale` ved PAL 50 Hz.
- To kuber, der overlapper hinanden på skærmen.
- Hver kube har sin egen procedurelt genererede tekstur:
  - Den nærmeste kube har et rødt ternede mønster.
  - Den fjerneste kube har en blågrøn gradient.
- Fast perspektiv med `guPerspective` (60 graders synsfelt).
- Korrekt dybdetest med `GX_SetZMode(GX_TRUE, GX_LEQUAL, GX_TRUE)`, så den nærmeste kube skjuler den fjerneste i overlapfeltet.

## Status

Den fulde bygning er gennemført på GitHub Actions med byteidentiske artefakter mellem GitHub Actions og lokal sandkassebygning. Alle automatiske valideringer er bestået. Artefakterne er versionsstyrede og kan hentes direkte fra depotet.

- DOL SHA256: `844db2bd25d1c464c5f466c3b6e647736204e17b5fd39ed436d66d9e3e6b6a08`
- WBFS SHA256: `1d57204e509489c492646170d402e005f6995c861b0ae76fefd439cd6dcaada4`

Den faktiske gengivelse på destinationsmaskinellen afventer afprøvning af den nonstokastiske instans. Se [VALIDERING.md](VALIDERING.md) for de fulde resultater.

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

## Programmets opbygning

Programmet initialiserer video med `TVPal576IntDfScale` og derefter GX med en FIFO på 256 KiB. To teksturer på 128×128 pixel i RGBA8format genereres procedurelt ved programstart:

- `texture_near`: Rødt og hvidt ternede mønster med 16×16 pixel tern.
- `texture_far`: Diagonal gradient fra rød gennem grøn til blå.

Begge teksturer indlæses som GXtektobjekter. I gengivelsesløkken tegnes først den fjerneste kube ved Z = −4,0 og derefter den nærmeste kube ved Z = −2,0. Dybdetesten med `GX_LEQUAL` sikrer, at den nærmeste kube korrekt skjuler den fjerneste i overlapfeltet. Perspektivet er fast med kameraet i origo rettet langs −Zaksen.

Kilder og licenser for den medfølgende apploader og HackMii ISO er beskrevet i [tredjepart/KILDE.md](tredjepart/KILDE.md).
