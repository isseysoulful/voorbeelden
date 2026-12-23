#!/usr/bin/env python3
"""Kies per merk 6 advertentie-patronen (2 TOF, 2 MOF, 2 BOF) (P-codes) en 2 nieuwsbrief-structuren (M-codes)
uit tools/v7/referenties/catalogus.json, zodat opeenvolgende merken niet steeds
dezelfde referenties krijgen.

Gebruik:  python3 tools/v7/referenties/kies.py <slug> [--zonder-cijfers] [--alle] [--plaatjes <map>] [--json]

- Kijkt in brands/*.json naar het veld "refs" ({"ads": [...], "mails": [...]}) van de
  laatste 12 merken (op "gemaakt", anders bestandsdatum) en slaat die codes over waar
  dat kan; daarna wint wat het langst niet gebruikt is.
- Maximaal 2 schermpatronen (telefoon-/app-UI) per set.
- --zonder-cijfers: sla patronen over die een getal nodig hebben (P13, P32), voor
  merken zonder bruikbare cijfers in feiten.txt.
- Standaard heeft hooguit 1 van de 6 patronen nog geen sjabloon in
  tools/v7/sjablonen/patronen.py (die bouw je zelf in HTML). --alle haalt die grens weg.
- --plaatjes <map>: downloadt per gekozen code 2 voorbeeldbeelden (Pinterest, 736px) naar
  <map>/<code>-1.jpg ... BEKIJK die beelden voordat je bouwt (Read-tool): de vorm komt
  uit het beeld, niet alleen uit de beschrijving. Niet committen (auteursrecht).
- Zelfde slug geeft dezelfde keuze (seed = slug), zodat een herhaalde run niet
  verspringt.
Schrijf de gekozen codes daarna als "refs" in brands/<slug>.json.
"""
import json, glob, os, random, sys, urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HIER, '..', '..', '..'))
UI = {"P03", "P04", "P05", "P06", "P07", "P08", "P09", "P31"}
CIJFERS = {"P13", "P32"}
VENSTER = 12
AANTAL = 6  # Issey 23-12-2026: 2 per funnelstap
MAX_ZONDER_SJABLOON = 1


def met_sjabloon():
    sys.path.insert(0, os.path.join(HIER, '..', 'sjablonen'))
    try:
        from patronen import PATRONEN
        return set(PATRONEN)
    except Exception:
        return None


def download(cat, codes, map_):
    os.makedirs(map_, exist_ok=True)
    per = {g['code']: g for g in cat['ads'] + cat['mails']}
    paden = []
    for c in codes:
        for i, v in enumerate(per[c].get('voorbeelden', [])[:2], 1):
            doel = os.path.join(map_, f'{c}-{i}.jpg')
            try:
                req = urllib.request.Request(v['url'], headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req, timeout=20) as r, open(doel, 'wb') as f:
                    f.write(r.read())
                paden.append(doel)
            except Exception as e:
                print(f'# kon {c}-{i} niet downloaden ({e}); bouw dan op de beschrijving', file=sys.stderr)
    return paden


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
    sj = None if '--alle' in sys.argv else met_sjabloon()
    keuze, ui, vrij = [], 0, 0
    for c in rangorde(ads, recent, 'ads', rnd):
        if c in UI and ui >= 2:
            continue
        zonder = sj is not None and c not in sj
        if zonder and vrij >= MAX_ZONDER_SJABLOON:
            continue
        keuze.append(c)
        ui += c in UI
        vrij += zonder
        if len(keuze) == AANTAL:
            break
    mails = rangorde([g['code'] for g in cat['mails']], recent, 'mails', rnd)[:2]
    uit = {"ads": keuze, "mails": mails}
    paden = []
    if '--plaatjes' in sys.argv:
        i = sys.argv.index('--plaatjes')
        if i + 1 < len(sys.argv):
            paden = download(cat, keuze + mails, sys.argv[i + 1])
    if '--json' in sys.argv:
        if paden:
            uit = dict(uit, plaatjes=paden)
        print(json.dumps(uit))
        return
    per = {g['code']: g for g in cat['ads'] + cat['mails']}
    print(f'"refs": {json.dumps(uit)}\n')
    for c in keuze + mails:
        g = per[c]
        tag = '' if sj is None or c in sj or c.startswith('M') else '  (geen sjabloon: zelf HTML schrijven)'
        print(f"{c}  {g['naam']}: {g['idee']}{tag}")
        if g.get('bouwen'):
            print(f"     bouwen: {g['bouwen']}")
        if g.get('let_op'):
            print(f"     let op: {g['let_op']}")
        for v in g['voorbeelden'][:3]:
            print(f"     voorbeeld: {v['url']}")
    if paden:
        print('\nBekijk deze voorbeeldbeelden voordat je bouwt:\n  ' + '\n  '.join(paden))
    print('\nDe P-codes zijn de vorm; de invalshoek (N-code, CREATIEF.md §3) kies je apart.'
          ' Neem nooit tekst, cijfers of kortingen uit een voorbeeld over.')


if __name__ == '__main__':
    main()
