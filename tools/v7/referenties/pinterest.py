#!/usr/bin/env python3
"""Verzamel nieuwe referentie-ads van Pinterest voor een handmatige selectieronde.

Gebruik:  python3 tools/v7/referenties/pinterest.py <uitmap> "zoekterm 1" "zoekterm 2" ...

Haalt per zoekterm de eerste ~25 pins op (nl.pinterest.com, geen login, gratis),
downloadt de 736px-beelden naar <uitmap>/img/ en maakt contactvellen
<uitmap>/vel_NN.jpg met een nummer per pin. Kies daarna met het oog welke pins
een NIEUW patroon laten zien en voeg ze toe aan catalogus.json (nieuwe P- of M-code,
of extra voorbeeld bij een bestaande). Zet de beelden zelf nooit in deze publieke
repo; alleen de pinimg-links gaan in catalogus.json.

Vereist: pip install playwright pillow; Chrome/Chromium (zoekt /usr/bin/google-chrome,
/opt/pw-browsers/chromium*, anders de standaard van Playwright).
"""
import asyncio, glob, json, os, re, sys, urllib.parse, urllib.request


def browser_pad():
    for p in ['/usr/bin/google-chrome', *sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux/chrome'))]:
        if os.path.exists(p):
            return p
    return None


async def zoek(b, q):
    pg = await b.new_page(viewport={'width': 1400, 'height': 1800}, locale='nl-NL')
    try:
        await pg.goto('https://nl.pinterest.com/search/pins/?q=' + urllib.parse.quote(q),
                      wait_until='domcontentloaded', timeout=45000)
        await pg.wait_for_timeout(5000)
        for _ in range(4):
            await pg.mouse.wheel(0, 2500)
            await pg.wait_for_timeout(1200)
        srcs = await pg.evaluate("""() => [...document.querySelectorAll('div[data-grid-item] img')]
                                    .map(i => i.srcset || i.src)""")
    finally:
        await pg.close()
    out = []
    for s in srcs:
        m = re.search(r'(https://i\.pinimg\.com/736x/\S+)', s or '')
        if m:
            out.append(m.group(1))
    return out


async def verzamel(termen):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        pad = browser_pad()
        b = await p.chromium.launch(executable_path=pad, args=['--no-sandbox']) if pad else await p.chromium.launch()
        res = []
        for q in termen:
            try:
                urls = await zoek(b, q)
            except Exception as e:
                print('mislukt:', q, e, file=sys.stderr)
                continue
            print(f'{q}: {len(urls)}', file=sys.stderr)
            res += [{'zoekterm': q, 'url': u} for u in urls]
        await b.close()
    return res


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    uit, termen = sys.argv[1], sys.argv[2:]
    os.makedirs(os.path.join(uit, 'img'), exist_ok=True)
    gezien, items = set(), []
    for x in asyncio.run(verzamel(termen)):
        if x['url'] not in gezien:
            gezien.add(x['url'])
            items.append(x)
    for i, x in enumerate(items):
        fn = os.path.join(uit, 'img', f'{i:03d}.jpg')
        try:
            req = urllib.request.Request(x['url'], headers={'User-Agent': 'Mozilla/5.0'})
            open(fn, 'wb').write(urllib.request.urlopen(req, timeout=30).read())
            x['nr'], x['bestand'] = i, fn
        except Exception:
            pass
    items = [x for x in items if 'bestand' in x]
    json.dump(items, open(os.path.join(uit, 'pins.json'), 'w'), indent=1)
    from PIL import Image, ImageDraw
    T = 220
    for s in range(0, len(items), 30):
        tegels = []
        for x in items[s:s + 30]:
            im = Image.open(x['bestand']).convert('RGB')
            im.thumbnail((T, 360))
            tegels.append((x, im))
        rijen = [tegels[r:r + 6] for r in range(0, len(tegels), 6)]
        H = sum(max(t[1].height for t in r) + 24 for r in rijen)
        vel = Image.new('RGB', (6 * (T + 8), H), 'white')
        d = ImageDraw.Draw(vel)
        y = 0
        for r in rijen:
            for k, (x, im) in enumerate(r):
                vel.paste(im, (k * (T + 8), y + 20))
                d.text((k * (T + 8) + 2, y + 4), f"{x['nr']} {x['zoekterm'][:26]}", fill='red')
            y += max(t[1].height for t in r) + 24
        vel.save(os.path.join(uit, f'vel_{s // 30:02d}.jpg'), quality=80)
    print(f'{len(items)} pins in {uit}')


if __name__ == '__main__':
    main()
