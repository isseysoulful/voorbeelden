#!/usr/bin/env python3
"""Mastersjablonen: maakt ad1.html … adN.html (1080x1920) en mail.html, mail2.html (600 breed) uit één merk.json.

Gebruik: python3 tools/v7/sjablonen/maak.py <werkmap>/merk.json
  Schrijft de HTML-bestanden in dezelfde werkmap. Daarna: qc.py → render.py (zie tools/v7/README.md).
  Voorbeeld van merk.json: tools/v7/sjablonen/voorbeeld-merk.json. Regels: tools/v7/CREATIEF.md.

Lay-outfamilies (CREATIEF.md §4): A foto vol beeld + scrim, B foto boven + vlak onder, C uitgeknipt product op kleur,
D raster/vergelijking, E groot getal, F notitie (native). Alles valt binnen de Stories-veilige zone (y 250–1560).
De sjablonen zijn een startpunt: pas gerust per merk aan, maar laat qc.py daarna opnieuw draaien.
"""
import json, sys, html
from pathlib import Path

E = lambda s: html.escape(str(s or ""), quote=True)


def font_faces(spec):
    out = []
    for rol in ("kop", "tekst"):
        f = spec["fonts"][rol]
        for key, src in f["files"].items():
            w, _, style = key.partition("-")
            out.append(f"@font-face{{font-family:'{f['family']}';src:url('{src}') format('woff2');font-weight:{w};font-style:{style or 'normal'};font-display:block}}")
    return "\n".join(dict.fromkeys(out))


def base_css(spec, width, height=None):
    k, ks, kn = spec["kleuren"], spec.get("kop_stijl", {}), spec.get("knop", {})
    fk, ft = spec["fonts"]["kop"]["family"], spec["fonts"]["tekst"]["family"]
    h = f"height:{height}px;overflow:hidden;" if height else ""
    return f"""{font_faces(spec)}
:root{{--ink:{k['ink']};--bg:{k['bg']};--licht:{k.get('licht', '#f4f2ee')};--accent:{k['accent']};--accent2:{k.get('accent2', k['accent'])};
--kb:{k.get('knop_bg', k['accent'])};--kt:{k.get('knop_tekst', '#fff')};--kr:{kn.get('radius', '999px')};
--fk:'{fk}';--ft:'{ft}';--kw:{ks.get('gewicht', 700)};--ktr:{ks.get('tracking', '-0.02em')}}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{width}px;{h}background:var(--bg);color:var(--ink);font-family:var(--ft),sans-serif;-webkit-font-smoothing:antialiased}}
.kop{{font-family:var(--fk),sans-serif;font-weight:var(--kw);letter-spacing:var(--ktr);line-height:1.04;{'text-transform:uppercase;' if ks.get('hoofdletters') else ''}}}
.kop em{{font-style:{'italic' if ks.get('cursief_accent') else 'normal'};color:{ks.get('accent_kleur', 'inherit')}}}
.btn{{display:inline-block;background:var(--kb);color:var(--kt);border-radius:var(--kr);font-family:var(--ft),sans-serif;font-weight:600;text-decoration:none;
{'text-transform:uppercase;letter-spacing:.06em;' if kn.get('hoofdletters') else ''}{'border:2px solid var(--kt);' if kn.get('rand') else ''}}}
"""


def logo(spec, licht=False, h=None):
    h = h or spec.get("logo_h", 60)
    src = spec.get("logo_licht") if licht and spec.get("logo_licht") else spec["logo"]
    filt = "filter:brightness(0) invert(1);" if licht and not spec.get("logo_licht") else ""
    return f'<img class="logo" src="{E(src)}" alt="logo {E(spec["merk"])}" style="height:{h}px;width:auto;{filt}">'


def punten(items, kleur="var(--accent)", size=34):
    li = "".join(f'<li style="display:flex;gap:22px;align-items:flex-start;margin-top:22px"><span style="flex:none;width:16px;height:16px;border-radius:50%;background:{kleur};margin-top:{size*0.42:.0f}px"></span><span>{x}</span></li>' for x in items)
    return f'<ul style="list-style:none;font-size:{size}px;line-height:1.35">{li}</ul>'


def ad(spec, a):
    fam = a["familie"]; k = spec["kleuren"]
    ky = 260 + spec.get("logo_h", 60) + 56   # kop begint onder het logo
    knop = f'<a class="btn" style="font-size:34px;padding:26px 46px">{E(a["knop"])}</a>' if a.get("knop") else ""
    tekst = f'<p style="font-size:36px;line-height:1.36;margin-top:26px;max-width:880px">{a["tekst"]}</p>' if a.get("tekst") else ""
    klein = f'<p style="font-size:30px;line-height:1.3;margin-top:22px;opacity:.85">{a["klein"]}</p>' if a.get("klein") else ""
    kopsize = a.get("kopsize", 96)
    kop = f'<h1 class="kop" style="font-size:{kopsize}px">{a["kop"]}</h1>'
    if fam == "A":  # foto vol beeld, scrim
        pos = a.get("tekstpositie", "onder")
        grad = "linear-gradient(180deg,rgba(0,0,0,0) 30%,rgba(0,0,0,.72) 78%)" if pos == "onder" else "linear-gradient(0deg,rgba(0,0,0,0) 35%,rgba(0,0,0,.66) 80%)"
        blok_y = "bottom:380px" if pos == "onder" else "top:380px"
        body = f"""<img src="{E(a['foto'])}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:{a.get('focus','center')}">
<div style="position:absolute;inset:0;background:{grad}"></div>
<div style="position:absolute;left:72px;top:260px">{logo(spec, True)}</div>
<div style="position:absolute;left:72px;right:72px;{blok_y};color:#fff">{kop}{tekst}{klein}{f'<div style="margin-top:40px">{knop}</div>' if knop else ''}</div>"""
    elif fam == "B":  # foto boven, vlak onder
        vlak = a.get("vlak", "var(--licht)"); kl = a.get("vlak_tekst", "var(--ink)")
        body = f"""<div style="position:absolute;inset:0;background:{vlak}"></div>
<img src="{E(a['foto'])}" style="position:absolute;left:0;top:0;width:100%;height:{a.get('foto_h', 1180)}px;object-fit:cover;object-position:{a.get('focus','center')}">
<div style="position:absolute;left:72px;top:260px">{logo(spec, a.get('logo_licht', True))}</div>
<div style="position:absolute;left:72px;right:72px;top:{a.get('foto_h', 1180) + 70}px;color:{kl}">{kop}{tekst}{punten(a['punten']) if a.get('punten') else ''}{f'<div style="margin-top:40px">{knop}</div>' if knop else ''}</div>"""
    elif fam == "C":  # uitgeknipt product op kleur
        vlak = a.get("vlak", "var(--accent2)"); kl = a.get("vlak_tekst", "var(--ink)")
        body = f"""<div style="position:absolute;inset:0;background:{vlak}"></div>
<div style="position:absolute;left:72px;top:260px">{logo(spec, a.get('logo_licht', False))}</div>
<div style="position:absolute;left:72px;right:72px;top:{ky}px;color:{kl}">{kop}</div>
<img src="{E(a['foto'])}" style="position:absolute;left:{a.get('foto_x', 90)}px;top:{a.get('foto_y', 700)}px;width:{a.get('foto_b', 900)}px;height:{a.get('foto_h', 620)}px;object-fit:contain;{'mix-blend-mode:multiply;' if a.get('multiply') else ''}">
<div style="position:absolute;left:72px;right:72px;top:1340px;color:{kl}">{tekst}{f'<div style="margin-top:34px">{knop}</div>' if knop else ''}</div>"""
    elif fam == "D":  # raster / varianten
        items = a["items"]; n = len(items); cols = 2 if n == 4 else n
        w = (936 - (cols - 1) * 24) // cols; ih = 360 if n == 4 else 480
        cards = "".join(f"""<div style="width:{w}px;background:#fff;border-radius:{a.get('radius', 22)}px;overflow:hidden;color:#111">
<div style="height:{ih}px;background:{it.get('fotovlak', '#f3f3f3')};display:flex;align-items:center;justify-content:center"><img src="{E(it['foto'])}" style="width:100%;height:100%;object-fit:{it.get('fit', 'cover')}"></div>
<div style="padding:22px 24px 26px"><div style="font-size:32px;font-weight:600;line-height:1.15">{it['naam']}</div>
<div style="font-size:30px;margin-top:8px;opacity:.75;line-height:1.25">{it.get('regel', '')}</div><div style="font-size:30px;margin-top:12px;font-weight:600">{it.get('prijs', '')}</div></div></div>""" for it in items)
        vlak = a.get("vlak", "var(--accent)"); kl = a.get("vlak_tekst", "#fff")
        body = f"""<div style="position:absolute;inset:0;background:{vlak}"></div>
<div style="position:absolute;left:72px;top:260px">{logo(spec, a.get('logo_licht', True))}</div>
<div style="position:absolute;left:72px;right:72px;top:{ky}px;color:{kl}">{kop}</div>
<div style="position:absolute;left:72px;right:72px;top:{a.get('raster_y', ky + 300)}px;display:flex;flex-wrap:wrap;gap:24px">{cards}</div>
{f'<div style="position:absolute;left:72px;top:1440px">{knop}</div>' if knop else ''}"""
    elif fam == "E":  # groot getal
        vlak = a.get("vlak", "var(--bg)"); kl = a.get("vlak_tekst", "var(--ink)")
        quote = f'<blockquote style="font-size:36px;line-height:1.38;margin-top:44px;padding-left:30px;border-left:6px solid var(--accent)">{a["quote"]}<footer style="font-size:30px;margin-top:16px;opacity:.75">{a.get("quote_naam", "")}</footer></blockquote>' if a.get("quote") else ""
        body = f"""<div style="position:absolute;inset:0;background:{vlak}"></div>
<div style="position:absolute;left:72px;top:260px">{logo(spec, a.get('logo_licht', False))}</div>
<div style="position:absolute;left:72px;right:72px;top:{ky}px;color:{kl}"><div class="kop" style="font-size:{a.get('getalsize', 300)}px;line-height:.9;color:{a.get('getalkleur', 'var(--accent)')}">{a['getal']}</div>
<div class="kop" style="font-size:{kopsize}px;margin-top:20px">{a['kop']}</div>{quote}</div>
<img src="{E(a['foto'])}" style="position:absolute;left:0;top:{a.get('foto_y', 1160)}px;height:{1920 - a.get('foto_y', 1160)}px;width:1080px;object-fit:cover;object-position:{a.get('focus','center')}">"""
    elif fam == "F":  # notitie
        regels = "".join(f'<div style="display:flex;gap:22px;align-items:center;padding:26px 0;border-bottom:2px solid #eee;font-size:38px;line-height:1.3"><span style="width:40px;height:40px;border-radius:50%;background:#e9a21b;flex:none;position:relative"><span style="position:absolute;left:14px;top:8px;width:10px;height:18px;border:solid #fff;border-width:0 4px 4px 0;transform:rotate(45deg)"></span></span><span>{r}</span></div>' for r in a["regels"])
        body = f"""<img src="{E(a['foto'])}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:brightness(.8)">
<div style="position:absolute;left:72px;right:72px;top:300px;background:#fffdf7;border-radius:36px;padding:56px 56px 40px;box-shadow:0 30px 80px rgba(0,0,0,.35);font-family:-apple-system,'Helvetica Neue',Arial,sans-serif;color:#1c1c1e">
<div style="font-size:30px;color:#8a5a00;font-weight:600">{E(a.get('app', 'Notities'))}</div>
<div style="font-size:80px;font-weight:700;letter-spacing:-0.02em;margin-top:14px;line-height:1.05">{a['kop']}</div>{regels}
<div style="display:flex;align-items:center;justify-content:space-between;margin-top:36px">{logo(spec, False, 48)}{f'<span class="btn" style="font-size:30px;padding:20px 36px;font-family:var(--ft)">{E(a["knop"])}</span>' if a.get('knop') else ''}</div></div>"""
    else:
        raise ValueError(f"onbekende familie {fam}")
    return f"""<!doctype html><html lang="nl"><head><meta charset="utf-8"><style>{base_css(spec, 1080, 1920)}</style></head>
<body style="position:relative">{body}</body></html>"""


# ---------------- nieuwsbrief-modules (600 breed) ----------------

def m_balk(spec, m):
    return f'<div style="background:var(--ink);color:#fff;font-size:12px;letter-spacing:.04em;text-align:center;padding:10px 16px">{m["tekst"]}</div>'


def m_header(spec, m):
    return f'<div style="padding:22px 0;text-align:center;background:var(--bg)">{logo(spec, False, m.get("h", 34))}</div>'


def m_hero(spec, m):
    knop = f'<a class="btn" style="font-size:14px;padding:13px 26px;margin-top:18px">{E(m["knop"])}</a>' if m.get("knop") else ""
    if m.get("over_foto"):
        return f"""<div style="position:relative;height:{m.get('h', 520)}px;overflow:hidden"><img src="{E(m['foto'])}" style="width:100%;height:100%;object-fit:cover;object-position:{m.get('focus','center')}">
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0) 40%,rgba(0,0,0,.6))"></div>
<div style="position:absolute;left:36px;right:36px;bottom:34px;color:#fff"><h1 class="kop" style="font-size:34px">{m['kop']}</h1><p style="font-size:15px;line-height:1.45;margin-top:10px">{m.get('zin', '')}</p>{knop}</div></div>"""
    return f"""<div style="text-align:center;padding:30px 44px 26px;background:{m.get('vlak', 'var(--bg)')}"><h1 class="kop" style="font-size:32px">{m['kop']}</h1>
<p style="font-size:15px;line-height:1.5;margin-top:10px">{m.get('zin', '')}</p>{knop}</div>
<div style="padding:0 24px"><img src="{E(m['foto'])}" style="width:100%;height:{m.get('h', 400)}px;object-fit:cover;border-radius:{m.get('radius', 14)}px;display:block;object-position:{m.get('focus','center')}"></div>"""


def m_producten(spec, m):
    items = m["items"]; cols = 2 if len(items) in (2, 4) else 3
    w = (552 - (cols - 1) * 14) // cols
    cards = "".join(f"""<div style="width:{w}px;background:#fff;border-radius:12px;overflow:hidden;border:1px solid rgba(0,0,0,.07)">
<img src="{E(it['foto'])}" style="width:100%;height:{int(w*1.05)}px;object-fit:{it.get('fit', 'cover')};display:block;background:#f4f4f4">
<div style="padding:12px 14px 16px"><div style="font-size:14px;font-weight:600;line-height:1.25">{it['naam']}</div><div style="font-size:12.5px;opacity:.75;margin-top:4px;line-height:1.35">{it.get('regel', '')}</div>
<div style="display:flex;justify-content:space-between;align-items:center;margin-top:10px"><span style="font-size:14px;font-weight:600">{it.get('prijs', '')}</span><a class="btn" style="font-size:12px;padding:7px 12px">{E(m.get('knop', 'Bekijk'))}</a></div></div></div>""" for it in items)
    return f"""<div style="background:{m.get('vlak', 'var(--licht)')};padding:30px 24px"><h2 class="kop" style="font-size:24px;text-align:center">{m['kop']}</h2>
<div style="display:flex;flex-wrap:wrap;gap:14px;margin-top:18px">{cards}</div></div>"""


def m_tegels(spec, m):
    kop = f'<h2 class="kop" style="font-size:22px;text-align:center;margin-bottom:16px">{m["kop"]}</h2>' if m.get("kop") else ""
    t = "".join(f'<div style="flex:1;background:{m.get("tegel", "#fff")};border-radius:12px;padding:18px 14px;text-align:center"><div class="kop" style="font-size:{m.get("size", 24)}px;color:var(--accent)">{x["groot"]}</div><div style="font-size:12.5px;margin-top:6px;line-height:1.35">{x["klein"]}</div></div>' for x in m["items"])
    return f'<div style="padding:26px 24px;background:{m.get("vlak", "var(--bg)")}">{kop}<div style="display:flex;gap:12px">{t}</div></div>'


def m_stappen(spec, m):
    s = "".join(f'<div style="display:flex;gap:14px;align-items:flex-start;margin-top:14px"><span style="flex:none;width:30px;height:30px;border-radius:50%;background:var(--accent);color:#fff;font-size:14px;font-weight:600;display:flex;align-items:center;justify-content:center">{i+1}</span><div style="font-size:14px;line-height:1.45"><b>{x[0]}</b> {x[1]}</div></div>' for i, x in enumerate(m["items"]))
    return f'<div style="padding:28px 40px;background:{m.get("vlak", "var(--bg)")}"><h2 class="kop" style="font-size:24px">{m["kop"]}</h2>{s}</div>'


def m_quote(spec, m):
    return f'<div style="padding:28px 40px;background:{m.get("vlak", "var(--licht)")};text-align:center"><div style="font-size:18px;color:var(--accent);letter-spacing:4px">{m.get("sterren", "")}</div><p class="kop" style="font-size:21px;line-height:1.35;margin-top:10px;font-weight:500">“{m["tekst"]}”</p><p style="font-size:13px;margin-top:10px;opacity:.75">{m["naam"]}</p></div>'


def m_fotoblok(spec, m):
    return f"""<div style="padding:{m.get('pad', '0 24px 28px')};background:{m.get('vlak', 'var(--bg)')}"><div style="position:relative;border-radius:14px;overflow:hidden;height:{m.get('h', 340)}px">
<img src="{E(m['foto'])}" style="width:100%;height:100%;object-fit:cover;object-position:{m.get('focus','center')}"><div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0) 45%,rgba(0,0,0,.6))"></div>
<p class="kop" style="position:absolute;left:24px;right:24px;bottom:20px;color:#fff;font-size:22px;line-height:1.25">{m['tekst']}</p></div></div>"""


def m_split(spec, m):
    knop = f'<a class="btn" style="font-size:13px;padding:11px 20px;margin-top:14px">{E(m["knop"])}</a>' if m.get("knop") else ""
    img = f'<img src="{E(m["foto"])}" style="width:260px;height:300px;object-fit:cover;border-radius:12px;flex:none;object-position:{m.get("focus","center")}">'
    txt = f'<div style="flex:1"><h2 class="kop" style="font-size:24px">{m["kop"]}</h2><p style="font-size:14px;line-height:1.5;margin-top:10px">{m["tekst"]}</p>{knop}</div>'
    return f'<div style="display:flex;gap:24px;align-items:center;padding:28px 24px;background:{m.get("vlak", "var(--bg)")}">{img + txt if not m.get("rechts") else txt + img}</div>'


def m_usp(spec, m):
    t = "".join(f'<div style="flex:1;text-align:center;font-size:12.5px;line-height:1.35;padding:0 6px"><div style="width:10px;height:10px;border-radius:50%;background:var(--accent);margin:0 auto 8px"></div>{x}</div>' for x in m["items"])
    return f'<div style="display:flex;padding:22px 18px;background:{m.get("vlak", "var(--licht)")};border-top:1px solid rgba(0,0,0,.06)">{t}</div>'


def m_footer(spec, m):
    cats = "".join(f'<a style="display:block;border:1px solid rgba(0,0,0,.25);border-radius:var(--kr);padding:9px;margin:8px auto 0;width:240px;font-size:12.5px;color:var(--ink);text-decoration:none">{E(c)}</a>' for c in m.get("categorieen", []))
    return f"""<div style="padding:30px 30px 34px;text-align:center;background:var(--bg);border-top:1px solid rgba(0,0,0,.08)">{logo(spec, False, 30)}<div style="margin-top:14px">{cats}</div>
<p style="font-size:13px;margin-top:18px">{m.get('social', '')}</p><p style="font-size:12px;opacity:.7;margin-top:10px;line-height:1.5">{m.get('adres', '')}<br>Je ontvangt deze mail omdat je je hebt aangemeld via {E(spec.get('domein', ''))}. <u>Afmelden</u></p></div>"""


MODULES = {"balk": m_balk, "header": m_header, "hero": m_hero, "producten": m_producten, "tegels": m_tegels, "stappen": m_stappen,
           "quote": m_quote, "fotoblok": m_fotoblok, "split": m_split, "usp": m_usp, "footer": m_footer}


def mail(spec, m):
    body = "\n".join(MODULES[x["type"]](spec, x) for x in m["modules"])
    return f"""<!doctype html><html lang="nl"><head><meta charset="utf-8"><style>{base_css(spec, 600)}</style></head><body>{body}</body></html>"""


def main(path):
    p = Path(path); spec = json.loads(p.read_text(encoding="utf-8")); work = p.parent
    for i, a in enumerate(spec["advertenties"], 1):
        (work / f"ad{i}.html").write_text(ad(spec, a), encoding="utf-8")
    for i, m in enumerate(spec.get("nieuwsbrieven", []), 1):
        (work / ("mail.html" if i == 1 else f"mail{i}.html")).write_text(mail(spec, m), encoding="utf-8")
    print("ok", len(spec["advertenties"]), "advertenties,", len(spec.get("nieuwsbrieven", [])), "nieuwsbrieven in", work)


if __name__ == "__main__":
    main(sys.argv[1])
