# Creatieve regels voor advertenties en nieuwsbrieven (vanaf 23-12-2026)

Dit bestand is de bron voor WAT er gemaakt wordt en waar het aan moet voldoen. Het staat in de repo zodat elke productierun het kan lezen (de oude privédocs `outreach-v7.md` en `refs-catalogus.md` zijn voor de runs niet bereikbaar). Werkwijze en bestanden: `tools/v7/README.md`. Automatische controle: `tools/v7/qc.py`.

<<<<<<< HEAD
Volgorde per merk: feiten verzamelen → 5 advertenties + 2 nieuwsbrieven in HTML → `qc.py` tot er 0 fouten zijn → `render.py` → zelf kijken met de checklist onderaan → pas dan de pagina.
=======
Volgorde per merk: feiten verzamelen → 6 advertenties + 2 nieuwsbrieven in HTML → `qc.py` tot er 0 fouten zijn → `render.py` → zelf kijken met de checklist onderaan → pas dan de pagina.
>>>>>>> origin/main

## 1. Eerlijkheid (harde regels, ook voor voorbeelden die niet live gaan)

- Alleen feiten van het merk zelf: hun site, productpagina, reviewplatform (Trustpilot, Kiyoh, WebwinkelKeur, Google), hun Instagram. Schrijf elk feit met de bron in `<werkmap>/feiten.txt`, één per regel: `4,8 uit 334 beoordelingen | https://merk.nl/products/x`.
- Elk getal, bedrag, percentage, elke kortingscode en elke quote in een advertentie of nieuwsbrief staat letterlijk in feiten.txt. `qc.py` keurt anders af.
- Nooit verzinnen: geen reviews, namen bij reviews, kortingen, codes, prijzen, levertijden, garanties, keurmerken, "X+ klanten", oprichtersverhalen of producteigenschappen. Is er geen actie, dan wordt de BOF-advertentie "zekerheid" (retour, levering, garantie die wel bestaat) in plaats van korting.
- Review-quotes: letterlijk overnemen (spelfouten mogen eruit, inhoud niet veranderen), met de naam zoals die op de bron staat. Engelstalige review alleen als het merk zelf Engels gebruikt; anders een Nederlandse kiezen.
- Geen gezondheids- of werkingsclaims (supplementen, cosmetica, slaap, huisdiervoeding) verder dan het merk zelf letterlijk zegt. Geen "geneest", "gegarandeerd resultaat", "de beste", "nummer 1".
- Productfoto's echt en onveranderd. Uitknippen (`cutout.py`) mag; kleur, vorm, label of verpakking aanpassen nooit. AI-beeld alleen voor een omgeving zonder product, max. 1 per merk, dan `"ai_sfeer": true` in de JSON. Twijfel je of een foto van het merk zelf AI is (te perfecte interieurs), gebruik dan liever een andere.
- Nooit doen alsof het merk klant is of opdracht gaf.

<<<<<<< HEAD
## 2. De set van vijf

- 2 TOF, 2 MOF, 1 BOF (in die volgorde), elk met een eigen invalshoek uit §3, elke code één keer per merk, niet dezelfde vijf codes als het vorige merk.
- Minstens 4 verschillende lay-outfamilies uit §4 per set. Niet vijf keer "foto boven, wit kaartje met vinkjes onder" (dat gebeurde in de december-sets het vaakst).
- Minstens 1 advertentie zonder kaartje of paneel: foto over het hele beeld met alleen kop en logo.
- Koppen beginnen niet allemaal met hetzelfde woord of dezelfde vorm (niet vijf vragen).
=======
## 2. De set van zes

- 6 advertenties: 2 TOF, 2 MOF, 2 BOF (in die volgorde; Issey 23-12-2026: twee per stap, zodat geen stap van één advertentie afhangt). Elk met een eigen invalshoek uit §3, elke code één keer per merk, niet dezelfde codes als het vorige merk. De twee van een stap verschillen in invalshoek én vorm (bv. BOF: N17 Zekerheid + N16 Cadeau of N18 Deal, alleen als die echt bestaan; anders N10 Alles-in-één of N07 Varianten met echte prijzen).
- Minstens 4 verschillende lay-outfamilies uit §4 per set. Niet zes keer "foto boven, wit kaartje met vinkjes onder" (dat gebeurde in de december-sets het vaakst).
- Minstens 1 advertentie zonder kaartje of paneel: foto over het hele beeld met alleen kop en logo.
- Koppen beginnen niet allemaal met hetzelfde woord of dezelfde vorm (niet zes vragen).
- Vorm per advertentie: draai `python3 tools/v7/referenties/kies.py <slug>` en bouw elke advertentie naar één van de zes gekozen patronen (P-codes, zie `referenties/README.md`). Zet ze als `refs` in `brands/<slug>.json`, zodat het volgende merk andere krijgt.
>>>>>>> origin/main

## 3. Invalshoeken (catalogus, gereconstrueerd uit 164 sets van december 2026)

| Code | Invalshoek | Fase | Wat het beeld doet |
|---|---|---|---|
| N01 | Iemand zoals ik | TOF | Echte klant- of lifestylefoto; kop in de woorden van de klant |
| N02 | Het gevoel | TOF | Het moment van gebruik, niet het product; korte kop |
| N03 | Probleem → oplossing | TOF | Herkenbaar probleem in de kop, product als antwoord |
| N04 | Humor / herkenning | TOF | Knipoog in de kop; alleen als het merk zelf zo praat |
| N05 | Zoekvraag → antwoord | TOF/MOF | De vraag die mensen googelen als kop, antwoord eronder (geen nagetekende zoekbalk meer) |
| N06 | De maker | TOF | Foto van de maker of het atelier, met wat zij zelf zeggen |
| N07 | Varianten | MOF | 2–4 echte varianten met naam en prijs naast elkaar |
| N08 | Nieuw / lancering | TOF | Alleen als het product echt nieuw is volgens de site |
| N09 | Transparantie | MOF | Waar het van gemaakt is, waar, door wie; feiten van de site |
| N10 | Alles-in-één | MOF | Wat er in de doos of set zit |
| N12 | Bewijs | MOF | Echte score + aantal reviews + één echte quote |
| N13 | Vergelijken | MOF | Dit vs. het gangbare alternatief, eerlijk, zonder concurrent bij naam |
| N14 | Kenmerken | MOF | 3 kenmerken met korte uitleg, rond een uitgeknipt product |
| N15 | Hoe het werkt | MOF | 3 stappen |
| N16 | Seizoen / cadeau | BOF | Cadeau-moment; alleen echte cadeaubon, verpakking of deadline |
| N17 | Zekerheid | BOF | Retour, proefperiode, levering, garantie die bestaan |
| N18 | Een goede deal | BOF | Alleen een actie, bundel of staffel die nu op de site staat |

## 4. Lay-outfamilies

A. Foto over het hele beeld, kop op een verloop (scrim) van ≥ 45% dekking achter de tekst.
B. Foto boven (55–65% van de hoogte), tekstvlak onder in merkkleur of licht vlak.
C. Uitgeknipt product groot in het midden op merkkleur, kop boven, 2–3 korte regels.
D. Raster of vergelijking: 2–4 varianten of "dit vs. dat" in kaarten.
E. Typografisch: één groot getal of korte zin (bewijs, prijs, aantal), kleine foto erbij.
<<<<<<< HEAD
=======
De families zijn de basis; de patronen P01–P35 in `referenties/` zijn concrete uitwerkingen ervan en gaan voor.

>>>>>>> origin/main
F. Native formaat: notitie, chatbericht, handgeschreven lijstje, review-kaart of Instagram-story-sticker. Max. 1 per set en alleen met echte inhoud.

## 5. Maatvoering advertentie (1080×1920)

- Op de voorbeeldpagina is een advertentie ~280 px breed (factor 0,26), in Stories ~390 px (0,36). Ontwerp voor die grootte.
- Kop: ≥ 80 px (min. 72), max. 7 woorden (max. 9), max. 3 regels.
- Lopende tekst ≥ 32 px (min. 26), kleine regels zoals bron of prijs ≥ 28 px. Totaal ≤ 45 woorden, liever ≤ 30.
- Marge ≥ 64 px links en rechts (min. 40). Tekst nooit afgeknipt of over elkaar.
- Contrast: kleine tekst ≥ 4,5:1, kop ≥ 3:1, gemeten op de slechtste plek van de foto eronder (`qc.py` meet dit).
- Foto ≥ 55% van het beeld (familie E uitgezonderd). Geen lege banden of vlakken zonder functie onderin.
- Eén knop of geen; de knop staat op een rustig vlak, niet half over het product.
- Logo: het echte logo uit de header van de site (svg/png, `class="logo"`), niet nagetypt. Kijk of de merknaam erop staat: sites hebben vaak logo's van partners of verkooppunten (in de test van 23-12 pakte de scan zo het logo van een andere winkel). Transparante achtergrond (anders wordt het op donker een wit blok). Minstens ~200 px breed of 70 px hoog; `qc.py` waarschuwt bij kleiner.
- Veilige zone: de bovenste 230 px en onderste 340 px vrij van kop, knop en logo. Voor voorbeelden aanbevolen, voor klantadvertenties verplicht (`qc.py --klant`).
- Echte lettertypen van het merk (via `npm pack @fontsource/<font>` of het bestand van de site). Laadt een letter niet, dan keurt `qc.py` af.
- Merkkleuren uit de CSS-variabelen van het thema; knopvorm (radius, hoofdletters, vulling) zoals op de site.

## 6. Taal

- Natuurlijk Nederlands in de aanspreekvorm van het merk (je/jij of u, kijk op de site) en consequent.
- Geen uitroeptekens, gedachtestreepjes, emoji of hoofdlettertekst over meer dan een paar woorden (tenzij het merk dat zelf doet).
- Geen Engelse woorden tenzij het merk ze zelf gebruikt (productnamen wel).
- Koppen concreet: liever "Na 200 km is hij van jou." dan "Comfort dat blijft."

## 7. Nieuwsbrieven (600 px breed)

Benchmark: `sevensocks-msrs6/img/mail.webp`, `antskingdom-9jgeb/img/mail.jpg`, `sausmetpit-3yxft/img/mail.jpg`. De december-mails (één foto, tekst, knop) zijn het voorbeeld van hoe het niet moet.

<<<<<<< HEAD
=======
- Kies per mail een structuur uit `referenties/` (M01–M12, via `kies.py`); de twee mails van een merk hebben elk een andere.
>>>>>>> origin/main
- Twee verschillende types per merk, bv. (1) welkom / merkverhaal met stappen en USP's en (2) product of collectie of cadeau met een productraster.
- ≥ 6 modules: aankondigingsbalk (alleen echte feiten), logo-header, hero met kop ≤ 8 woorden + één zin + knop, productmodule (2–4 echte producten met foto, naam, één regel, echte prijs, knopje), bewijsmodule (3 tegels, echte quote of 1-2-3), tweede fotoblok, USP-strook, volledige footer (logo, 3–4 categorieknoppen, socials, adres, "Je ontvangt deze mail omdat…", Afmelden).
- ≥ 4 verschillende echte foto's; afwisselende achtergronden (merkkleur, lichte tint, witte kaarten).
- ≤ 190 woorden lopende tekst, geen alinea langer dan 3 regels. Tekst ≥ 12 px (liever 14–16).
- Hoogte meestal 1300–2600 px. Onder 1200 px is niet af.

## 8. Zelf kijken (na qc.py, vóór de pagina)

Open `_controle.jpg`, `_qc.jpg` en beide mails en loop dit langs. Faalt iets en is het niet op te lossen, gebruik die advertentie dan niet (andere invalshoek) en noteer dat.

1. Merk: zou de eigenaar dit voor een eigen advertentie aanzien? Logo, kleuren, letter en knop kloppen.
2. Product: echt, onveranderd, scherp, helemaal in beeld.
3. Kop: in één oogopslag te lezen op telefoonformaat; zegt iets concreets.
4. Hiërarchie: één blikvanger, dan kop, dan de rest. Niets concurreert.
5. Uitlijning en ruimte: alles op dezelfde marges, gelijke tussenruimtes, geen weeskinderen (één woord op een regel).
6. Elk feit staat in feiten.txt met bron. Geen claim die het merk zelf niet maakt.
<<<<<<< HEAD
7. Set: vijf echt verschillende ideeën en minstens vier lay-outs.
=======
7. Set: zes echt verschillende ideeën (twee per fase) en minstens vier lay-outs.
>>>>>>> origin/main
8. Nieuwsbrieven: naast de benchmark gelegd, net zo rijk.
