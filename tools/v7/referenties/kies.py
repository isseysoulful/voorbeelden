#!/usr/bin/env python3
"""Kies per merk 6 advertentie-patronen (2 TOF, 2 MOF, 2 BOF) (P-codes) en 2 nieuwsbrief-structuren (M-codes)
uit tools/v7/referenties/catalogus.json, zodat opeenvolgende merken niet steeds
dezelfde referenties krijgen.

Gebruik:  python3 tools/v7/referenties/kies.py <slug> [--zonder-cijfers] [--json]

- Kijkt in brands/*.json naar het veld "refs" ({"ads": [...], "mails": [...]}) van de
  laatste 12 merken (op "gemaakt", anders bestandsdatum) en slaat die codes over waar
  dat kan; daarna wint wat het langst niet gebruikt is.
- Maximaal 2 schermpatronen (telefoon-/app-UI) per set.
- --zonder-cijfers: sla patronen over die een getal nodig hebben (P13, P32), voor
  merken zonder bruikbare cijfers in feiten.txt.
- Zelfde slug geeft dezelfde keuze (seed = slug), zodat een herhaalde run niet
  verspringt.
Schrijf de gekozen codes daarna als "refs" in brands/<slug>.json.
"""
import json, glob, os, random, sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HIER, '..', '..', '..'))
UI = {"P03", "P04", "P05", "P06", "P07", "P08", "P09", "P31"}
CIJFERS = {"P13", "P32"}
VENSTER = 12
AANTAL = 6  # Issey 23-12-2026: 2 per funnelstap


def geschiedenis(slug):
    rij = []
    for f in glob.glob(os.path.join(REPO, 'brands', '*.json')):
        if os.path.basename(f).startswith('_'):
            continue
        try:
            d = json.load(open(f))
        except Exception:
            continue
        if d.get('slug') == slug or not isinstance(d.get('refs'), dict):
            continue
        rij.append((str(d.get('gemaakt') or ''), os.path.getmtime(f), d['refs']))
    rij.sort(key=lambda x: (x[0], x[1]), reverse=True)
    return [r[2] for r in rij]


def rangorde(codes, hist, sleutel, rnd):
    laatst = {}
    for i, r in enumerate(hist):
        for c in r.get(sleutel, []):
            laatst.setdefault(c, i)
    nooit = len(hist) + 1
    # hoe langer geleden (of nooit), hoe eerder; toeval als tiebreak
    return sorted(codes, key=lambda c: (-laatst.get(c, nooit), rnd.random()))


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if not a:
        sys.exit(__doc__)
    slug = a[0]
    cat = json.load(open(os.path.join(HIER, 'catalogus.json')))
    rnd = random.Random(slug)
    hist = geschiedenis(slug)
    recent = hist[:VENSTER]
    ads = [g['code'] for g in cat['ads']]
    if '--zonder-cijfers' in sys.argv:
        ads = [c for c in ads if c not in CIJFERS]
    keuze, ui = [], 0
    for c in rangorde(ads, recent, 'ads', rnd):
        if c in UI and ui >= 2:
            continue
        keuze.append(c)
        ui += c in UI
        if len(keuze) == AANTAL:
            break
    mails = rangorde([g['code'] for g in cat['mails']], recent, 'mails', rnd)[:2]
    uit = {"ads": keuze, "mails": mails}
    if '--json' in sys.argv:
        print(json.dumps(uit))
        return
    per = {g['code']: g for g in cat['ads'] + cat['mails']}
    print(f'"refs": {json.dumps(uit)}\n')
    for c in keuze + mails:
        g = per[c]
        print(f"{c}  {g['naam']}: {g['idee']}")
        if g.get('bouwen'):
            print(f"     bouwen: {g['bouwen']}")
        if g.get('let_op'):
            print(f"     let op: {g['let_op']}")
        for v in g['voorbeelden'][:3]:
            print(f"     voorbeeld: {v['url']}")
    print('\nDe P-codes zijn de vorm; de invalshoek (N-code, CREATIEF.md §3) kies je apart.'
          ' Neem nooit tekst, cijfers of kortingen uit een voorbeeld over.')


if __name__ == '__main__':
    main()
