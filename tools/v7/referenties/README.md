# Referentiebibliotheek (advertenties en nieuwsbrieven)

Vervangt de oude referenties in Figma (bestand met de pagina "Referenties & templates": 3 referentie-ads, 2 sjablonen chat en tweedeling, en 4 losse refs). Sinds v7 (17-11-2026) maken de runs HTML en kijken ze daar niet meer naar; ze kozen uit een paar onthouden codes, waardoor sets op elkaar gingen lijken.

- `catalogus.json`: 35 advertentie-patronen (P01–P35) en 12 nieuwsbrief-structuren (M01–M12), elk met idee, bouwhint en 1–5 voorbeeldlinks (pinimg, 736px).
- `kies.py <slug>`: kiest 6 P-codes (één per advertentie, 2·2·2) en 2 M-codes die de laatste 12 merken niet hadden (veld `refs` in `brands/<slug>.json`), max. 2 schermpatronen per set. `--zonder-cijfers` slaat P13/P32 over.
- `pinterest.py <map> "zoekterm" ...`: verzamelt nieuwe pins met contactvellen voor de maandelijkse aanvulronde.

## Regels

1. Een P-code is de **vorm**; de invalshoek (N-code, `../CREATIEF.md` §3) kies je apart. Combineer vrij, bv. N13 Vergelijken in P15 Dit/dat of P14 Wij vs. zij.
2. Neem uit een voorbeeld nooit tekst, cijfers, reviews, kortingen, merknamen of beelden over. Alles komt van de site van het merk (`feiten.txt`); productfoto's echt en onveranderd.
3. Bekijk de voorbeeldlink voordat je bouwt (curl of browser); bouw de vorm na in HTML met de fonts, kleuren en foto's van het merk.
4. Zet de gekozen codes in `brands/<slug>.json` als `"refs": {"ads": [...], "mails": [...]}` (zelfde volgorde als ad1–ad6, mail, mail2). Zonder dat veld kan `kies.py` niet rouleren.
5. Nieuwsbrief: de M-code is de ruggengraat; de vaste modules uit `CREATIEF.md` §7 (≥ 6 modules, productraster, bewijs, tweede fotoblok, USP, volledige footer) blijven verplicht.

## Aanvullen (maandelijks)

`python3 tools/v7/referenties/pinterest.py /tmp/refs "skincare instagram story ad" "food brand email design" ...`, contactvellen bekijken, alleen pins met een vorm die nog niet in de lijst staat toevoegen (nieuwe code of extra voorbeeld). Patronen die er goedkoop of AI-gemaakt uitzien niet opnemen. Beelden blijven buiten deze publieke repo (projectbestanden: `sprint/ws5-creative/referenties/`).

## Advertentie-patronen

| Code | Patroon | Idee | Past bij | Let op |
|---|---|---|---|---|
| P01 | Aantekeningen met pijlen | Product of flatlay met handgeschreven labels en pijltjes naar details. | N09 N15 |  |
| P02 | Callout-lijntjes | Uitsnede of model met dunne lijnen naar 3-5 kenmerken. | N15 N09 |  |
| P03 | Schakelaar aan/uit | iOS-schakelaars: probleem uit, oplossing aan. | N02 N05 |  |
| P04 | Laadbalk of meter | Voortgangsbalk of brandstofmeter die naar vol gaat. | N02 |  |
| P05 | Telefoonmelding of oproep | Gemiste oproep, melding of inkomend gesprek van het product. | N02 N06 | Geen nep-afzender die echt lijkt (geen bank/overheid). |
| P06 | Focusmodus-lijst | Rij iOS-focusmodi of een dagschema met het product als moment. | N02 N01 |  |
| P07 | Story-sticker of poll | IG-vraagsticker of poll ('welke kies jij?'). | N13 N01 | Antwoorden in stickers alleen echt of als vraag, nooit als verzonnen klantquote. |
| P08 | IG-post kader | Het beeld zit in een Instagram-postkader dat over een foto zweeft. | N01 N12 | Aantallen likes niet verzinnen: weglaten. |
| P09 | Notities-app | Een Apple Notes-pagina: 'Waarom ik overstapte op...' | N01 N09 | Alleen echte voordelen uit feiten.txt. |
| P10 | Plakbriefjes | Handgeschreven briefjes of een lijstje op papier rond het product. | N15 N01 |  |
| P11 | Doorgestreept woord | Een woord doorgestreept en vervangen ('wil → heb dit nodig'). | N02 |  |
| P12 | Koop dit niet, tenzij... | Omgekeerde kop met voorwaarde. | N13 N16 |  |
| P13 | Grote stat | Eén groot getal met wat het betekent. | N12 | Getal MOET in feiten.txt staan met bron; anders dit patroon niet gebruiken. |
| P14 | Wij vs. zij tabel | Twee kolommen met vinkjes en kruisjes. | N13 | Alleen kenmerken die waar zijn voor het merk. |
| P15 | Dit / dat split | Twee helften met pijltjes: 'dit' en 'dat'. | N13 N02 |  |
| P16 | Probleem / oplossing | Links de problemen als lijst, rechts het product. | N05 N15 |  |
| P17 | Venn of stroomschema | Venn-diagram of 'als je X wilt → doe Y'. | N15 |  |
| P18 | Ontbrekend puzzelstuk | Het product als het ontbrekende stuk. | N02 |  |
| P19 | Groot woord achter het beeld | Een enorm woord achter model of product. | N02 N06 | Vraagt een vrijstaande foto (png zonder achtergrond). |
| P20 | Tekst door het beeld | Kopwoorden die om het model heen staan. | N02 |  |
| P21 | Foto in kader op textuur | Kleinere foto in een wit kader op een stof- of kleurvlak. | N06 N09 |  |
| P22 | Fotostrip of bogen | Drie stroken of boogvensters met één beeld erdoor. | N02 |  |
| P23 | Look met productrij | Sfeerfoto met de losse items eronder op rij. | N15 N07 |  |
| P24 | Hangtag of prijskaartje | Productinfo op een label of prijskaart-sticker. | N16 | Prijs van de site, nooit een verzonnen korting. |
| P25 | Product in de hand | Hand houdt product omhoog, korte kop. | N01 N12 |  |
| P26 | Emoji-som | Probleem-emoji + product = blije emoji. | N02 | Emoji als tekening (SVG), qc.py keurt emoji-tekens af. |
| P27 | Etiket als grap | Productinfo als voedingswaardetabel of label. | N09 |  |
| P28 | Variantkiezer | Varianten in verticale banen of een 'deze of die' keuze. | N13 N07 |  |
| P29 | Vier tegels | Product in het midden, ingrediënten/materialen in tegels eromheen. | N09 |  |
| P30 | Meme-zin | Herkenbare zin uit het dagelijks leven als kop. | N02 N01 | Geen bekende personen of filmbeelden gebruiken. |
| P31 | Muziekspeler | Het product als nummer in een muziekspeler. | N02 |  |
| P32 | Twee routines naast elkaar | Twee helften: oude manier vs. met het product, met een tijd of moeite-label. | N13 | Tijden/getallen alleen uit feiten.txt. |
| P33 | Woordgrap full-bleed | Een woordgrap in grote letters over de productfoto. | N02 |  |
| P34 | Kop met uitsnedes ertussen | Kopregels afgewisseld met vrijstaande producten. | N07 |  |
| P35 | Kijkje vanaf de rand | Product of dier piept van de zijkant het beeld in. | N02 |  |

## Nieuwsbrief-structuren

| Code | Structuur | Idee |
|---|---|---|
| M01 | Routine in stappen | Mail die de routine of het gebruik in 3 stappen laat zien (reinigen, verzorgen, beschermen / malen, zetten, drinken). |
| M02 | Redactionele lange mail | Magazine-achtig: per sectie een eigen kop, foto en korte tekst, wisselend links/rechts. |
| M03 | Favorieten van het team | Handgeschreven quotes of notities naast producten (alleen echte teamkeuzes of reviews met bron). |
| M04 | Ingrediënten of materialen | Grote cirkels met ingrediënt/materiaal en één zin waarom. |
| M05 | Looks of momenten | Raster per moment (ochtend/middag/weekend, netjes/casual, 1-2-3-4). |
| M06 | Recept- of gebruikskaarten | Kaarten met 'zo gebruik je het', elk met foto en knop. |
| M07 | Menulijst | Producten als menu: ronde foto + naam + één regel, afwisselend links/rechts. |
| M08 | Verhaal van de maker | Brief-achtige mail: foto van maker/atelier, persoonlijke tekst, één product. |
| M09 | Kleurblokken met stickers | Felle merkblokken met sticker-koppen, voor speelse merken. |
| M10 | Welkom met USP-rij | Hero, rij met 3-4 iconen (bezorging, materiaal, garantie), collectie-raster, over ons. |
| M11 | Grote kop als opening | Opent met grote typografie en één sterk beeld; daaronder nog steeds de vaste modules (producten, bewijs, tweede fotoblok, USP, footer). |
| M12 | Seizoenscollectie | Seizoenskop, raster van tegels per categorie met knoppen. |


## Sjablonen
Voor 18 advertentiepatronen en 6 mailstructuren staat een sjabloon klaar: `tools/v7/sjablonen/patronen.py` (ads, via `"patroon"` in merk.json) en de mailmodules in `tools/v7/sjablonen/maak.py`. Voorbeelden van ingevulde merk.json-bestanden (RØFF, KLOQ, Good Hair, 23-12-2026) staan buiten de repo in de projectbestanden (sprint/ws5-creative/test-renders-v2/).
