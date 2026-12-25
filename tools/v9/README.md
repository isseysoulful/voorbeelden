# v9-voorbeeldpagina's (standaard voor nieuwe pagina's vanaf 23-12-2026)

Issey gaf 23-12 akkoord om met v9 te produceren. Al verstuurde pagina's nooit opnieuw bouwen.

v9 = v8 (zelfde JSON, beelden, huisstijl, hero, advertenties, WhatsApp-noot, Gmail-inbox, afsluiter) plus:

| Wat | Waarom |
|---|---|
| "In het kort" direct onder de hero: waarom dit merk, wat we maakten, de kans, de volgende stap | De lezer moet binnen één scherm snappen waarom hij de mail kreeg en wat de vervolgstap is |
| "Zo werken we samen": drie stappen + de week als één regel | v8 had stappen, week en diensten in drie secties die hetzelfde vertelden |
| Prijsblok met alleen vanafprijzen: nieuwsbrieven vanaf €250, advertenties vanaf €250 per maand (Issey, 23-12) | Een merk ziet meteen of het haalbaar is, zonder te schrikken van de grotere pakketten. De varianten `zichtbaar` en `aanvraag` zijn vervallen |
| Rekenvoorbeeld met instelbare, zichtbare aanname (1,5 / 2 / 3 euro omzet per euro budget), budget + vergoeding = investering, en "omzet is geen winst" | v8 noemde "2 tot 3 keer het budget" als gemiddelde zonder bron |
| "Waarom vijf verschillende advertenties?" (23-12, terug uit v7 op verzoek van Issey): tijdlijn Kennismaken → Overtuigen → Kopen met per stap de eigen advertenties, hun invalshoek en de klantvraag; tik op een advertentie opent hem groot | Laat zien dat er een plan achter zit, voor kleinere merken die zelf weinig van marketing weten |
| "Wie maakt dit?": Issey's achtergrond (alleen wat Issey zelf aangaf), geen logo's of reviews | Vertrouwen: wie zit erachter |
| Webp naast jpg, advertenties 3+ lazy | Mobiel ±55% minder data (Tokkenspel: 1,9 MB → 0,86 MB) |
| Modules per lane (`lanes.json`) | Andere stappen, pakketten en rekenvoorbeeld per branche |
| Dienstenpillen weg | Niet nodig naast het prijsblok |

## Gebruik
```
python3 tools/v9/build_page.py <slug> [--lane=standaard] [--json=pad] [--out=v9.html]
```
- Standaard schrijft hij `<slug>/v9.html` (staat in .gitignore). `--out=index.html` alleen voor een nieuwe pagina.
- Maakt `img/*.webp` naast de bestaande jpg's (die horen bij een nieuwe pagina in de commit).
- Laadt `assets/v8.css` + `assets/v9.css` en `assets/v8.js` + `assets/v9.js`. v8-bestanden niet aanpassen: dat verandert ook alle live v8-pagina's.

## Nieuwe JSON-velden (optioneel)
- `lane`: sleutel uit `lanes.json` (standaard, mode, beauty, wonen, niche, retail, diensten, b2b).
- `waarom_jullie`: één zin, alleen controleerbare feiten (reviews, herkomst, wat ze uniek maakt), zoals in de noot.
- `kans`: één zin over wat we zagen (bv. wat ontbreekt in hun huidige advertenties). Geen beloftes, geen verzonnen cijfers.
- `prijzen`: vervallen, niet meer invullen. Oude waarden worden genegeerd met een melding.
Ontbreekt `waarom_jullie` of `kans`, dan valt die regel weg en waarschuwt het script.

## Pakketten
`pakketten.json` is een kopie van het concept in `/mnt/project-files/sprint/ws8-pricing/PACKAGES.md` (de pakketten zelf zijn nog niet goedgekeurd). Prijzen veranderen alleen daar en dan hier. Op de pagina staan alleen de vanafprijzen van `email` en `meta`; `pakketten` en `aanbevolen` in `lanes.json` worden niet meer getoond. Noem nergens op de pagina hoeveel advertenties we per maand maken (Issey, 24-12).

## Zes advertenties (vanaf 23-12, Issey)
Standaard zijn er zes advertenties: twee per stap (TOF, MOF, BOF). De pagina past zich aan elk aantal aan (koppen, tijdlijn, lightbox), maar het script waarschuwt als de verdeling niet 2/2/2 is, of als `kop_kort` een ander aantal noemt dan er advertenties zijn (bv. "Vijf redenen…" bij zes advertenties).
