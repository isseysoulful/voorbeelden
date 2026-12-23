# v7-voorbeeldpagina's (vanaf 17-11-2026)

<<<<<<< HEAD
> Vanaf 15-12-2026 bouw je nieuwe pagina's met `tools/v8/build_page.py` (zie tools/v8/README.md). Stap 1 t/m 4 hieronder blijven hetzelfde; alleen stap 5 gebruikt nu v8.
> Vanaf 23-12-2026: WAT je maakt en waar het aan moet voldoen staat in `tools/v7/CREATIEF.md` (invalshoeken, lay-outs, maten, eerlijkheid, nieuwsbrieven). Elke set gaat door `tools/v7/qc.py` voordat hij gerenderd wordt.

Vijf advertenties verdeeld over de funnel (standaard 2 TOF, 2 MOF, 1 BOF), elk met een eigen invalshoek, plus twee nieuwsbrieven.

1. Werkmap buiten de repo, bv. /home/claude/work/<slug>/: de echte foto's van het merk, het echte logo (uit de header van de site; controleer dat er de merknaam op staat), de lettertypen van het merk (@fontsource via `npm pack`) en `feiten.txt` (elk feit met bron, zie CREATIEF.md §1).
2. HTML maken: per advertentie ad1.html … ad5.html (1080x1920) en mail.html, mail2.html (600 breed). Snelste weg: vul `merk.json` in (voorbeeld: `tools/v7/sjablonen/voorbeeld-merk.json`) en draai `python3 tools/v7/sjablonen/maak.py <werkmap>/merk.json`. Daarna mag je de HTML per merk bijwerken. Zelf HTML schrijven mag ook.
3. `python3 tools/v7/cutout.py` voor uitgeknipte producten (origineel product, alleen achtergrond weg).
4. `python3 tools/v7/qc.py <werkmap>` → `_qc.md`, `_qc.jpg`. Herhaal stap 2 tot er 0 FOUT staat (waarschuwingen nalopen). Lukt dat voor een advertentie niet, kies een andere invalshoek. Klantadvertenties die live gaan: `--klant`.
5. `python3 tools/v7/render.py <werkmap> <slug>` → `<slug>/src/*.png` en `<werkmap>/_controle.jpg`; bekijk die en beide mails met de checklist in CREATIEF.md §8.
6. `brands/<slug>.json` met `"v":7` (zie brands/sanvri-kfzfp.json); advertenties op volgorde TOF → MOF → BOF; optioneel `<slug>/src/product.png`.
7. `python3 tools/v7/build_page.py <slug>` (of v8) → `<slug>/index.html` en `<slug>/img/`.
8. Committen en pushen naar main (eerst `git fetch --depth=1 origin main && git rebase origin/main`). Nooit `src/` committen.
=======
> Vanaf 15-12-2026 bouw je nieuwe pagina's met `tools/v8/build_page.py` (zie tools/v8/README.md). Alleen de bouwstap van de pagina gebruikt nu v8.
> Vanaf 23-12-2026: WAT je maakt en waar het aan moet voldoen staat in `tools/v7/CREATIEF.md` (invalshoeken, lay-outs, maten, eerlijkheid, nieuwsbrieven). Elke set gaat door `tools/v7/qc.py` voordat hij gerenderd wordt.

Zes advertenties verdeeld over de funnel (2 TOF, 2 MOF, 2 BOF; vanaf 23-12-2026, daarvoor 2·2·1), elk met een eigen invalshoek, plus twee nieuwsbrieven.

1. Werkmap buiten de repo, bv. /home/claude/work/<slug>/: de echte foto's van het merk, het echte logo (uit de header van de site; controleer dat er de merknaam op staat), de lettertypen van het merk (@fontsource via `npm pack`) en `feiten.txt` (elk feit met bron, zie CREATIEF.md §1).
2. Vorm kiezen: `python3 tools/v7/referenties/kies.py <slug>` geeft 6 advertentie-patronen en 2 nieuwsbrief-structuren die de vorige merken niet hadden, met voorbeeldlinks (zie `tools/v7/referenties/README.md`).
3. HTML maken: per advertentie ad1.html … ad6.html (1080x1920) en mail.html, mail2.html (600 breed). Snelste weg: vul `merk.json` in (voorbeeld: `tools/v7/sjablonen/voorbeeld-merk.json`) en draai `python3 tools/v7/sjablonen/maak.py <werkmap>/merk.json`. Zet per advertentie `"patroon": "P.."` (de codes uit stap 2) om het sjabloon uit `tools/v7/sjablonen/patronen.py` te gebruiken (18 patronen: P01, P02, P05, P06, P08-P12, P16, P17, P19, P22-P24, P27, P33, P34); `"band"` zet een fotostrook onderaan elk patroon. Mails hebben naast de vaste modules ook `notities` (M03), `cirkels` (M04), `momenten` (M05), `menu` (M07), `iconen` (M10) en `grotekop` (M11). Daarna mag je de HTML per merk bijwerken. Zelf HTML schrijven mag ook (verplicht voor patronen zonder sjabloon).
4. `python3 tools/v7/cutout.py` voor uitgeknipte producten (origineel product, alleen achtergrond weg).
5. `python3 tools/v7/qc.py <werkmap>` → `_qc.md`, `_qc.jpg`. Herhaal stap 3 tot er 0 FOUT staat (waarschuwingen nalopen). Lukt dat voor een advertentie niet, kies een andere invalshoek. Klantadvertenties die live gaan: `--klant`.
6. `python3 tools/v7/render.py <werkmap> <slug>` → `<slug>/src/*.png` en `<werkmap>/_controle.jpg`; bekijk die en beide mails met de checklist in CREATIEF.md §8.
7. `brands/<slug>.json` met `"v":7` (zie brands/sanvri-kfzfp.json) en `"refs"` uit stap 2; advertenties op volgorde TOF → MOF → BOF; optioneel `<slug>/src/product.png`.
8. `python3 tools/v7/build_page.py <slug>` (of v8) → `<slug>/index.html` en `<slug>/img/`.
9. Committen en pushen naar main (eerst `git fetch --depth=1 origin main && git rebase origin/main`). Nooit `src/` committen.
>>>>>>> origin/main

`qc.py` en `render.py` gebruiken Playwright voor Python (`pip install playwright`); is de meegeleverde browser er niet, dan pakken ze /usr/bin/google-chrome of chromium.

v7-pagina's laden `assets/site.css` + `assets/v7.css`. Oudere pagina's blijven ongewijzigd.
