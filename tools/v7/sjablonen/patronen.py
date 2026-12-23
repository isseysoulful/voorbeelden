"""Sjablonen voor de referentiepatronen (tools/v7/referenties/, P-codes).

Gebruikt door maak.py: een advertentie in merk.json met "patroon": "P05" (in plaats van of naast "familie")
wordt hier gebouwd. Elke functie krijgt (spec, a) en geeft de <body>-inhoud voor 1080x1920 terug.
Velden per patroon staan bij de functie. Alle tekst is HTML (mag <em> en <br> bevatten); elk getal of
elke quote moet in feiten.txt staan (qc.py controleert dat).

Handschrift: zet "hand": "caveat-latin-600-normal.woff2" in merk.json (font in de werkmap; npm pack
@fontsource/caveat). Zonder dat veld valt het terug op de tekstfont.
"""
import html

E = lambda s: html.escape(str(s or ""), quote=True)


def _logo(spec, licht=False, h=None):
    h = h or spec.get("logo_h", 60)
    src = spec.get("logo_licht") if licht and spec.get("logo_licht") else spec["logo"]
    filt = "filter:brightness(0) invert(1);" if licht and not spec.get("logo_licht") else ""
    return f'<img class="logo" src="{E(src)}" alt="logo {E(spec["merk"])}" style="height:{h}px;width:auto;{filt}">'


def hand_css(spec):
    if spec.get("hand"):
        return f"@font-face{{font-family:'Hand';src:url('{spec['hand']}') format('woff2');font-weight:600;font-display:block}}\n.hand{{font-family:'Hand',var(--ft),sans-serif;font-weight:600;letter-spacing:0}}"
    return ".hand{font-family:var(--ft),sans-serif;font-style:italic}"


def _btn(a, size=34):
    return f'<a class="btn" style="font-size:{size}px;padding:{int(size*.76)}px {int(size*1.35)}px">{E(a["knop"])}</a>' if a.get("knop") else ""


def _img(src, style):
    return f'<img src="{E(src)}" style="position:absolute;{style}">'


def _ky(spec):
    return 260 + spec.get("logo_h", 60) + 56


CHECK = '<span style="flex:none;width:{s}px;height:{s}px;border-radius:50%;background:{c};position:relative;display:inline-block"><span style="position:absolute;left:{l}px;top:{t}px;width:{w}px;height:{h}px;border:solid {k};border-width:0 {b}px {b}px 0;transform:rotate(45deg)"></span></span>'


def check(size=40, kleur="var(--accent)", vink="#fff"):
    return CHECK.format(s=size, c=kleur, l=int(size*.35), t=int(size*.2), w=int(size*.25), h=int(size*.45), k=vink, b=max(3, size//10))


def kruis(size=40, kleur="#bbb"):
    b = max(3, size // 10)
    return (f'<span style="flex:none;width:{size}px;height:{size}px;border-radius:50%;border:{b}px solid {kleur};position:relative;display:inline-block">'
            f'<span style="position:absolute;left:50%;top:50%;width:{size*.5:.0f}px;height:{b}px;background:{kleur};transform:translate(-50%,-50%) rotate(45deg)"></span>'
            f'<span style="position:absolute;left:50%;top:50%;width:{size*.5:.0f}px;height:{b}px;background:{kleur};transform:translate(-50%,-50%) rotate(-45deg)"></span></span>')


# ---------------------------------------------------------------- P01 aantekeningen met pijlen
def p01(spec, a):
    """foto (vol beeld) of product+vlak; labels: [{tekst, x, y, naar:[x,y], b(reedte)}]; kop (optioneel, boven); kleur (labelkleur)."""
    kl = a.get("kleur", "var(--ink)")
    bg = (_img(a["foto"], f"inset:0;width:100%;height:100%;object-fit:cover;object-position:{a.get('focus','center')}") if a.get("vol")
          else f'<div style="position:absolute;inset:0;background:{a.get("vlak","var(--licht)")}"></div>' +
          _img(a["foto"], f"left:{a.get('foto_x',190)}px;top:{a.get('foto_y',620)}px;width:{a.get('foto_b',700)}px;height:{a.get('foto_h',760)}px;object-fit:contain"))
    labels, paden = "", ""
    for L in a["labels"]:
        b = L.get("b", 300)
        labels += f'<div class="hand" style="position:absolute;left:{L["x"]}px;top:{L["y"]}px;width:{b}px;font-size:{L.get("size",46)}px;line-height:1.05;color:{kl};text-align:{L.get("align","left")}">{L["tekst"]}</div>'
        x0 = L["x"] + (b if L["naar"][0] > L["x"] + b / 2 else 0)
        y0 = L["y"] + L.get("size", 46) * 1.2
        x1, y1 = L["naar"]
        cx, cy = (x0 + x1) / 2, min(y0, y1) - 40
        paden += f'<path d="M{x0},{y0} Q{cx:.0f},{cy:.0f} {x1},{y1}" fill="none" stroke="{kl}" stroke-width="4" stroke-linecap="round" marker-end="url(#pijl)"/>'
    svg = f'<svg width="1080" height="1920" style="position:absolute;inset:0"><defs><marker id="pijl" markerWidth="12" markerHeight="12" refX="8" refY="6" orient="auto"><path d="M0,0 L10,6 L0,12" fill="none" stroke="{kl}" stroke-width="2.5"/></marker></defs>{paden}</svg>'
    kop = f'<div style="position:absolute;left:72px;right:72px;top:{_ky(spec)}px;color:{a.get("kopkleur", kl)}"><h1 class="kop" style="font-size:{a.get("kopsize",92)}px">{a["kop"]}</h1></div>' if a.get("kop") else ""
    voet = f'<div style="position:absolute;left:72px;right:72px;top:{a.get("voet_y",1420)}px;font-size:34px;line-height:1.35;color:{a.get("kopkleur", kl)}">{a.get("tekst","")}{("<div style=margin-top:30px>" + _btn(a) + "</div>") if a.get("knop") else ""}</div>' if a.get("tekst") or a.get("knop") else ""
    return f'{bg}{svg}{labels}<div style="position:absolute;left:72px;top:260px">{_logo(spec, a.get("vol", False) and a.get("logo_licht", True))}</div>{kop}{voet}'


# ---------------------------------------------------------------- P02 callout-lijntjes
def p02(spec, a):
    """foto (uitgeknipt), foto_x/y/b/h; kop; labels: [{tekst, kant:'l'|'r', y, naar:[x,y]}]; vlak."""
    vlak = a.get("vlak", "var(--licht)")
    out = f'<div style="position:absolute;inset:0;background:{vlak}"></div>'
    out += _img(a["foto"], f"left:{a.get('foto_x',290)}px;top:{a.get('foto_y',640)}px;width:{a.get('foto_b',500)}px;height:{a.get('foto_h',820)}px;object-fit:contain")
    lines, labels = "", ""
    for L in a["labels"]:
        links = L["kant"] == "l"
        lx = 72 if links else 1080 - 72 - 270
        labels += f'<div style="position:absolute;left:{lx}px;top:{L["y"]}px;width:270px;font-size:32px;line-height:1.2;font-weight:600;text-align:{"left" if links else "right"}">{L["tekst"]}</div>'
        x0 = lx + (270 if links else 0); y0 = L["y"] + 22
        x1, y1 = L["naar"]
        mx = x0 + (40 if links else -40)
        lines += f'<polyline points="{x0},{y0} {mx},{y0} {x1},{y1}" fill="none" stroke="var(--ink)" stroke-width="2.5"/><circle cx="{x1}" cy="{y1}" r="9" fill="var(--accent)" stroke="#fff" stroke-width="3"/>'
    out += f'<svg width="1080" height="1920" style="position:absolute;inset:0">{lines}</svg>{labels}'
    out += f'<div style="position:absolute;left:72px;top:260px">{_logo(spec)}</div>'
    out += f'<div style="position:absolute;left:72px;right:72px;top:{_ky(spec)}px"><h1 class="kop" style="font-size:{a.get("kopsize",88)}px">{a["kop"]}</h1></div>'
    if a.get("tekst") or a.get("knop"):
        out += f'<div style="position:absolute;left:72px;right:72px;top:{a.get("voet_y",1500)}px;display:flex;justify-content:space-between;align-items:center;gap:30px"><p style="font-size:32px;line-height:1.3;max-width:560px">{a.get("tekst","")}</p>{_btn(a, 30)}</div>'
    return out


# ---------------------------------------------------------------- P05 telefoonmelding
def p05(spec, a):
    """foto (achtergrond), tijd ('9:41'), datum, meldingen: [{app, titel, tekst, wanneer}], kop (onder, optioneel)."""
    out = _img(a["foto"], f"inset:0;width:100%;height:100%;object-fit:cover;object-position:{a.get('focus','center')};filter:brightness({a.get('donker',.72)}) blur({a.get('blur',0)}px)")
    out += f'<div style="position:absolute;left:0;right:0;top:250px;text-align:center;color:#fff;font-family:-apple-system,\'Helvetica Neue\',Arial,sans-serif"><div style="font-size:34px;font-weight:600;opacity:.9">{E(a.get("datum",""))}</div><div style="font-size:190px;font-weight:700;letter-spacing:-0.03em;line-height:1">{E(a.get("tijd","9:41"))}</div></div>'
    y = a.get("meldingen_y", 720)
    kaarten = ""
    for m in a["meldingen"]:
        kaarten += f"""<div style="background:rgba(250,250,250,.86);backdrop-filter:blur(30px);border-radius:44px;padding:30px 34px;display:flex;gap:26px;align-items:flex-start;margin-bottom:22px;font-family:-apple-system,'Helvetica Neue',Arial,sans-serif;color:#111">
<div style="flex:none;width:92px;height:92px;border-radius:22px;background:{m.get('icoon_vlak','#fff')};display:flex;align-items:center;justify-content:center;overflow:hidden">{_logo(spec, m.get('icoon_licht', False), 30)}</div>
<div style="flex:1"><div style="display:flex;justify-content:space-between;font-size:30px;color:#555"><span style="font-weight:600;color:#111">{E(m['app'])}</span><span>{E(m.get('wanneer','nu'))}</span></div>
<div style="font-size:36px;font-weight:600;margin-top:6px;line-height:1.2">{m['titel']}</div><div style="font-size:34px;line-height:1.3;margin-top:4px">{m['tekst']}</div></div></div>"""
    out += f'<div style="position:absolute;left:56px;right:56px;top:{y}px">{kaarten}</div>'
    if a.get("kop"):
        out += f'<div style="position:absolute;left:72px;right:72px;top:{a.get("kop_y",1380)}px;color:#fff;text-align:center"><h1 class="kop" style="font-size:{a.get("kopsize",72)}px">{a["kop"]}</h1>{("<div style=margin-top:34px>" + _btn(a, 32) + "</div>") if a.get("knop") else ""}</div>'
    return out


# ---------------------------------------------------------------- P06 focusmodus-lijst
def p06(spec, a):
    """foto (achtergrond), kop (boven), modi: [{tekst, sub, actief}], klein (onder)."""
    licht = a.get("licht", False); tk = "var(--ink)" if licht else "#fff"
    if licht:  # product los op wit, onder de lijst
        out = '<div style="position:absolute;inset:0;background:#fff"></div>' + _img(a["foto"], f"left:0;width:1080px;top:{a.get('foto_y',980)}px;height:{a.get('foto_h',420)}px;object-fit:contain")
    else:
        out = _img(a["foto"], f"inset:0;width:100%;height:100%;object-fit:cover;object-position:{a.get('focus','center')}")
    if not licht:
        out += '<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.66),rgba(0,0,0,.2) 45%,rgba(0,0,0,.72))"></div>'
    out += f'<div style="position:absolute;left:72px;top:260px">{_logo(spec, not licht)}</div>'
    out += f'<div style="position:absolute;left:72px;right:72px;top:{_ky(spec)}px;color:{tk}"><h1 class="kop" style="font-size:{a.get("kopsize",88)}px">{a["kop"]}</h1></div>'
    rij = ""
    for m in a["modi"]:
        act = m.get("actief")
        if licht:
            bg, kl = ("var(--ink)", "#fff") if act else ("#efefef", "#111")
        else:
            bg, kl = ("rgba(255,255,255,.94)", "#111") if act else ("rgba(30,30,30,.62)", "#fff")
        dot = f'<span style="flex:none;width:54px;height:54px;border-radius:50%;background:{"var(--accent)" if act else "rgba(255,255,255,.22)"}"></span>'
        rij += f"""<div style="display:flex;align-items:center;gap:28px;background:{bg};backdrop-filter:blur(20px);border-radius:999px;padding:24px 40px 24px 28px;margin-bottom:20px;color:{kl};font-family:-apple-system,'Helvetica Neue',Arial,sans-serif">{dot}
<div style="flex:1"><div style="font-size:38px;font-weight:600">{m['tekst']}</div>{f'<div style="font-size:30px;opacity:.8;margin-top:2px">{m["sub"]}</div>' if m.get('sub') else ''}</div>
<span style="font-size:40px;letter-spacing:4px;opacity:.6">···</span></div>"""
    out += f'<div style="position:absolute;left:90px;right:90px;top:{a.get("lijst_y",820)}px">{rij}</div>'
    if a.get("klein") or a.get("knop"):
        out += f'<div style="position:absolute;left:72px;right:72px;top:{a.get("voet_y",1440)}px;color:{tk};font-size:34px;line-height:1.35">{a.get("klein","")}{("<div style=margin-top:30px>" + _btn(a, 32) + "</div>") if a.get("knop") else ""}</div>'
    return out


# ---------------------------------------------------------------- P08 Instagram-post kader
def p08(spec, a):
    """achtergrond (foto, wazig), foto (in de post), handle, onderschrift, kop (boven, optioneel)."""
    out = _img(a.get("achtergrond", a["foto"]), "inset:-40px;width:1160px;height:2000px;object-fit:cover;filter:blur(26px) brightness(.85)")
    if a.get("kop"):
        out += f'<div style="position:absolute;left:72px;right:72px;top:250px;color:{a.get("kopkleur","#fff")}"><h1 class="kop" style="font-size:{a.get("kopsize",80)}px">{a["kop"]}</h1></div>'
    ico = lambda d: f'<svg width="56" height="56" viewBox="0 0 24 24" fill="none" stroke="#111" stroke-width="1.8" stroke-linejoin="round">{d}</svg>'
    hart = ico('<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10Z"/>')
    praat = ico('<path d="M20 12a8 8 0 1 1-3.2-6.4L20 4l-.8 4A8 8 0 0 1 20 12Z"/>')
    stuur = ico('<path d="M21 3 10 14M21 3l-7 18-4-7-7-4 18-7Z"/>')
    bew = ico('<path d="M6 3h12v18l-6-4-6 4V3Z"/>')
    y = a.get("post_y", 560)
    fh = a.get("foto_h", 820)
    out += f"""<div style="position:absolute;left:84px;right:84px;top:{y}px;background:#fff;border-radius:34px;overflow:hidden;box-shadow:0 40px 90px rgba(0,0,0,.35);font-family:-apple-system,'Helvetica Neue',Arial,sans-serif;color:#111">
<div style="display:flex;align-items:center;gap:20px;padding:24px 28px"><span style="width:76px;height:76px;border-radius:50%;border:3px solid var(--accent);display:flex;align-items:center;justify-content:center;overflow:hidden;background:#fff">{_logo(spec, False, 22)}</span><b style="font-size:32px">{E(a['handle'])}</b><span style="margin-left:auto;font-size:40px;letter-spacing:3px">···</span></div>
<img src="{E(a['foto'])}" style="display:block;width:100%;height:{fh}px;object-fit:cover;object-position:{a.get('focus','center')}">
<div style="display:flex;gap:26px;padding:22px 28px 6px">{hart}{praat}{stuur}<span style="margin-left:auto">{bew}</span></div>
<div style="padding:6px 28px 30px;font-size:31px;line-height:1.35"><b>{E(a['handle'])}</b> {a['onderschrift']}</div></div>"""
    return out


# ---------------------------------------------------------------- P09 notities-app
def p09(spec, a):
    """datum, titel, regels: [tekst], foto (onder in de notitie), achtergrond (optioneel)."""
    bg = (_img(a["achtergrond"], "inset:0;width:100%;height:100%;object-fit:cover;filter:brightness(.75)") if a.get("achtergrond")
          else '<div style="position:absolute;inset:0;background:#f2f2f7"></div>')
    regels = "".join(f'<div style="display:flex;gap:22px;align-items:flex-start;margin-top:24px;font-size:38px;line-height:1.3">{check(42, "#e9a21b")}<span>{r}</span></div>' for r in a["regels"])
    foto = f'<img src="{E(a["foto"])}" style="display:block;width:100%;height:{a.get("foto_h",520)}px;object-fit:cover;border-radius:24px;margin-top:40px;object-position:{a.get("focus","center")}">' if a.get("foto") else ""
    return bg + f"""<div style="position:absolute;left:60px;right:60px;top:250px;bottom:{a.get('onder',300)}px;background:#fff;border-radius:44px;padding:46px 52px;box-shadow:0 30px 80px rgba(0,0,0,.25);font-family:-apple-system,'Helvetica Neue',Arial,sans-serif;color:#1c1c1e;overflow:hidden">
<div style="display:flex;justify-content:space-between;align-items:center;color:#9a6700;font-size:34px;font-weight:600"><span>‹ Notities</span><span style="width:46px;height:46px;border:4px solid #9a6700;border-radius:50%"></span></div>
<div style="text-align:center;font-size:30px;color:#5f5f64;margin-top:26px">{E(a.get('datum',''))}</div>
<div style="font-size:72px;font-weight:700;letter-spacing:-0.02em;line-height:1.08;margin-top:22px">{a['titel']}</div>{regels}{foto}
<div style="margin-top:34px">{_logo(spec, False, a.get("logo_h", 64))}</div></div>"""


# ---------------------------------------------------------------- P10 plakbriefjes
def p10(spec, a):
    """foto (midden), kop (boven), briefjes: [{tekst, x, y, rot, kleur}], vlak."""
    out = f'<div style="position:absolute;inset:0;background:{a.get("vlak","var(--licht)")}"></div>'
    out += f'<div style="position:absolute;inset:0;background-image:linear-gradient(rgba(0,0,0,.05) 2px,transparent 2px),linear-gradient(90deg,rgba(0,0,0,.05) 2px,transparent 2px);background-size:54px 54px"></div>' if a.get("ruitjes", True) else ""
    out += _img(a["foto"], f"left:{a.get('foto_x',240)}px;top:{a.get('foto_y',640)}px;width:{a.get('foto_b',600)}px;height:{a.get('foto_h',760)}px;object-fit:contain;{'border-radius:28px;object-fit:cover;' if a.get('foto_kaart') else ''}")
    out += f'<div style="position:absolute;left:72px;top:260px">{_logo(spec)}</div>'
    out += f'<div style="position:absolute;left:72px;right:72px;top:{_ky(spec)}px"><h1 class="kop" style="font-size:{a.get("kopsize",90)}px">{a["kop"]}</h1></div>'
    for b in a["briefjes"]:
        out += f'<div class="hand" style="position:absolute;left:{b["x"]}px;top:{b["y"]}px;width:{b.get("b",330)}px;padding:30px 30px 34px;background:{b.get("kleur","#fde68a")};transform:rotate({b.get("rot",-3)}deg);box-shadow:0 14px 30px rgba(0,0,0,.18);font-size:{b.get("size",48)}px;line-height:1.05;color:#1a1a1a">{b["tekst"]}</div>'
    if a.get("knop"):
        out += f'<div style="position:absolute;left:72px;top:{a.get("knop_y",1460)}px">{_btn(a, 32)}</div>'
    return out


# ---------------------------------------------------------------- P11 doorgestreept woord
def p11(spec, a):
    """regels: [{tekst, door:bool, hand:bool}], foto (rechtsonder of onder), vlak, tekst (klein)."""
    vlak = a.get("vlak", "var(--accent)"); kl = a.get("vlak_tekst", "#fff")
    out = f'<div style="position:absolute;inset:0;background:{vlak}"></div>'
    if a.get("foto"):
        out += _img(a["foto"], f"left:{a.get('foto_x',0)}px;top:{a.get('foto_y',1080)}px;width:{a.get('foto_b',1080)}px;height:{a.get('foto_h',840)}px;object-fit:{a.get('fit','cover')};object-position:{a.get('focus','center')}")
    out += f'<div style="position:absolute;left:72px;top:260px">{_logo(spec, a.get("logo_licht", True))}</div>'
    s = a.get("kopsize", 128)
    rg = ""
    for r in a["regels"]:
        if r.get("hand"):
            rg += f'<div class="hand" style="font-size:{int(s*1.05)}px;line-height:.95;color:{a.get("handkleur","var(--ink)")};transform:rotate(-3deg);margin:-6px 0 6px 40px">{r["tekst"]}</div>'
        else:
            door = f'text-decoration:line-through;text-decoration-thickness:{max(6, s//14)}px;text-decoration-color:{a.get("doorkleur","var(--ink)")};' if r.get("door") else ""
            rg += f'<div class="kop" style="font-size:{s}px;line-height:1.02"><span style="{door}">{r["tekst"]}</span></div>'
    out += f'<div style="position:absolute;left:72px;right:72px;top:{_ky(spec)}px;color:{kl}">{rg}{f"<p style=font-size:34px;line-height:1.35;margin-top:34px;max-width:820px>{a["tekst"]}</p>" if a.get("tekst") else ""}</div>'
    return out


# ---------------------------------------------------------------- P12 koop dit niet, tenzij
def p12(spec, a):
    """kop (groot, links), foto (uitgeknipt, rechts), tenzij (zin), punten: [tekst], vlak."""
    vlak = a.get("vlak", "var(--licht)")
    out = f'<div style="position:absolute;inset:0;background:{vlak}"></div>'
    out += _img(a["foto"], f"left:{a.get('foto_x',600)}px;top:{a.get('foto_y',560)}px;width:{a.get('foto_b',420)}px;height:{a.get('foto_h',800)}px;object-fit:contain")
    out += f'<div style="position:absolute;left:72px;top:260px">{_logo(spec)}</div>'
    out += f'<div style="position:absolute;left:72px;width:{a.get("kop_b",620)}px;top:{_ky(spec)}px"><h1 class="kop" style="font-size:{a.get("kopsize",150)}px;line-height:.92">{a["kop"]}</h1></div>'
    pt = "".join(f'<div style="display:flex;gap:18px;align-items:center;font-size:32px;margin-right:34px">{check(36)}<span>{p}</span></div>' for p in a.get("punten", []))
    out += f'<div style="position:absolute;left:72px;right:72px;top:{a.get("voet_y",1390)}px"><p style="font-size:40px;line-height:1.3">{a["tenzij"]}</p><div style="display:flex;flex-wrap:wrap;gap:18px 0;margin-top:30px">{pt}</div></div>'
    return out


# ---------------------------------------------------------------- P16 probleem / oplossing
def p16(spec, a):
    """links_titel, problemen: [tekst], rechts_titel, foto (uitgeknipt), onder (naam/inhoud), vlak."""
    vlak = a.get("vlak", "var(--licht)")
    out = f'<div style="position:absolute;inset:0;background:{vlak}"></div>'
    out += f'<div style="position:absolute;left:72px;top:260px">{_logo(spec)}</div>'
    y = _ky(spec)
    out += f'<div style="position:absolute;left:72px;width:440px;top:{y}px"><div class="kop" style="font-size:76px;color:var(--ink)">{a["links_titel"]}</div>'
    out += "".join(f'<div style="margin-top:28px;border:3px solid var(--ink);border-radius:999px;padding:16px 28px;font-size:32px;line-height:1.2;display:inline-block">{p}</div><br>' for p in a["problemen"])
    out += "</div>"
    out += f'<div style="position:absolute;left:540px;top:{y}px;width:4px;height:{a.get("lijn_h",1060)}px;background:var(--ink);opacity:.25"></div>'
    out += f'<div style="position:absolute;left:584px;right:72px;top:{y}px"><div class="kop" style="font-size:76px;color:var(--accent)">{a["rechts_titel"]}</div></div>'
    out += _img(a["foto"], f"left:{a.get('foto_x',580)}px;top:{a.get('foto_y',y+170)}px;width:{a.get('foto_b',430)}px;height:{a.get('foto_h',700)}px;object-fit:contain")
    out += f'<div style="position:absolute;left:584px;right:72px;top:{a.get("onder_y",y+900)}px;font-size:32px;line-height:1.3">{a.get("onder","")}</div>'
    if a.get("knop"):
        out += f'<div style="position:absolute;left:584px;top:{a.get("knop_y",y+1060)}px">{_btn(a, 30)}</div>'
    return out


# ---------------------------------------------------------------- P17 venn-diagram
def p17(spec, a):
    """kop, links (tekst in cirkel 1), rechts (tekst in cirkel 2), foto (uitgeknipt, in het midden), onder."""
    out = f'<div style="position:absolute;inset:0;background:{a.get("vlak","#fff")}"></div>'
    out += f'<div style="position:absolute;left:72px;top:260px">{_logo(spec)}</div>'
    out += f'<div style="position:absolute;left:72px;right:72px;top:{_ky(spec)}px"><h1 class="kop" style="font-size:{a.get("kopsize",84)}px">{a["kop"]}</h1></div>'
    cy = a.get("cirkel_y", 1010); r = 330
    out += f'<svg width="1080" height="1920" style="position:absolute;inset:0"><circle cx="{540-210}" cy="{cy}" r="{r}" fill="{a.get("kleur1","var(--accent)")}" fill-opacity=".18" stroke="var(--ink)" stroke-width="4"/><circle cx="{540+210}" cy="{cy}" r="{r}" fill="{a.get("kleur2","var(--accent2)")}" fill-opacity=".25" stroke="var(--ink)" stroke-width="4"/></svg>'
    out += f'<div class="hand" style="position:absolute;left:{540-210-r+50}px;top:{cy-60}px;width:240px;font-size:52px;line-height:1;text-align:center">{a["links"]}</div>'
    out += f'<div class="hand" style="position:absolute;left:{540+210+r-50-240}px;top:{cy-60}px;width:240px;font-size:52px;line-height:1;text-align:center">{a["rechts"]}</div>'
    out += _img(a["foto"], f"left:{540-a.get('foto_b',220)//2}px;top:{cy-a.get('foto_h',380)//2}px;width:{a.get('foto_b',220)}px;height:{a.get('foto_h',380)}px;object-fit:contain")
    out += f'<div style="position:absolute;left:72px;right:72px;top:{cy+r+60}px;text-align:center;font-size:36px;line-height:1.35">{a.get("onder","")}{("<div style=margin-top:30px>" + _btn(a, 32) + "</div>") if a.get("knop") else ""}</div>'
    return out


# ---------------------------------------------------------------- P19 groot woord achter het beeld
def p19(spec, a):
    """woord (groot), foto (uitgeknipt, staat ervoor), kop (klein, onder), tekst, vlak, woordkleur."""
    vlak = a.get("vlak", "var(--accent)")
    out = f'<div style="position:absolute;inset:0;background:{vlak}"></div>'
    out += f'<div class="kop" style="position:absolute;left:0;right:0;top:{a.get("woord_y",560)}px;text-align:center;font-size:{a.get("woordsize",360)}px;line-height:.85;color:{a.get("woordkleur","#fff")};letter-spacing:-0.04em">{a["woord"]}</div>'
    out += _img(a["foto"], f"left:{a.get('foto_x',240)}px;top:{a.get('foto_y',420)}px;width:{a.get('foto_b',600)}px;height:{a.get('foto_h',1000)}px;object-fit:contain;filter:drop-shadow(0 30px 40px rgba(0,0,0,.25))")
    out += f'<div style="position:absolute;left:72px;top:260px">{_logo(spec, a.get("logo_licht", False))}</div>'
    out += f'<div style="position:absolute;left:72px;right:72px;top:{a.get("kop_y",1450)}px;color:{a.get("vlak_tekst","var(--ink)")}"><h1 class="kop" style="font-size:{a.get("kopsize",64)}px">{a["kop"]}</h1>{f"<p style=font-size:34px;line-height:1.35;margin-top:16px>{a["tekst"]}</p>" if a.get("tekst") else ""}</div>'
    return out


# ---------------------------------------------------------------- P22 bogen / fotostrip
def p22(spec, a):
    """kop, fotos: [3 bestanden], boog (True) of strip, onder, vlak."""
    vlak = a.get("vlak", "var(--licht)")
    out = f'<div style="position:absolute;inset:0;background:{vlak}"></div>'
    out += f'<div style="position:absolute;left:72px;top:260px">{_logo(spec)}</div>'
    out += f'<div style="position:absolute;left:72px;right:72px;top:{_ky(spec)}px"><h1 class="kop" style="font-size:{a.get("kopsize",92)}px">{a["kop"]}</h1></div>'
    y = a.get("bogen_y", 760); h = a.get("bogen_h", 680); w = 296; gap = 24
    for i, f in enumerate(a["fotos"]):
        x = 72 + i * (w + gap)
        rad = "999px 999px 24px 24px" if a.get("boog", True) else "24px"
        foc = (a.get("focus") or ["center"] * 3)[i]
        out += f'<img src="{E(f)}" style="position:absolute;left:{x}px;top:{y + (40 if i == 1 and a.get("verspring", True) else 0)}px;width:{w}px;height:{h}px;object-fit:cover;object-position:{foc};border-radius:{rad}">'
    out += f'<div style="position:absolute;left:72px;right:72px;top:{y+h+90}px;font-size:36px;line-height:1.35">{a.get("onder","")}{("<div style=margin-top:30px>" + _btn(a, 32) + "</div>") if a.get("knop") else ""}</div>'
    return out


# ---------------------------------------------------------------- P23 look met productrij
def p23(spec, a):
    """foto (sfeer), kop, items: [{foto (uitgeknipt), naam, prijs}], vlak."""
    vlak = a.get("vlak", "#fff")
    out = f'<div style="position:absolute;inset:0;background:{vlak}"></div>'
    out += f'<div style="position:absolute;left:72px;top:260px">{_logo(spec)}</div>'
    out += f'<div style="position:absolute;left:72px;right:72px;top:{_ky(spec)}px"><h1 class="kop" style="font-size:{a.get("kopsize",80)}px">{a["kop"]}</h1></div>'
    fy = a.get("foto_y", 620); fh = a.get("foto_h", 600)
    out += _img(a["foto"], f"left:72px;top:{fy}px;width:936px;height:{fh}px;object-fit:cover;border-radius:28px;object-position:{a.get('focus','center')}")
    n = len(a["items"]); w = (936 - (n - 1) * 30) // n; iy = fy + fh + 50
    for i, it in enumerate(a["items"]):
        x = 72 + i * (w + 30)
        out += f'<img src="{E(it["foto"])}" style="position:absolute;left:{x}px;top:{iy}px;width:{w}px;height:{a.get("item_h",230)}px;object-fit:contain">'
        out += f'<div style="position:absolute;left:{x}px;width:{w}px;top:{iy + a.get("item_h",230) + 18}px;text-align:center;font-size:30px;line-height:1.25"><b>{it["naam"]}</b><br>{it.get("prijs","")}</div>'
    if a.get("onder") or a.get("knop"):
        out += f'<div style="position:absolute;left:72px;right:72px;top:{iy + a.get("item_h",230) + 140}px;text-align:center;font-size:34px;line-height:1.35">{a.get("onder","")}{("<div style=margin-top:28px>" + _btn(a, 32) + "</div>") if a.get("knop") else ""}</div>'
    return out


# ---------------------------------------------------------------- P24 hangtag
def p24(spec, a):
    """foto (achtergrond), naam, prijs, regels: [tekst], kop (boven, optioneel)."""
    out = _img(a["foto"], f"inset:0;width:100%;height:100%;object-fit:cover;object-position:{a.get('focus','center')}")
    out += '<div style="position:absolute;left:0;right:0;top:0;height:900px;background:linear-gradient(180deg,rgba(0,0,0,.62),rgba(0,0,0,0))"></div>'
    out += f'<div style="position:absolute;left:72px;top:260px">{_logo(spec, a.get("logo_licht", True))}</div>'
    if a.get("kop"):
        out += f'<div style="position:absolute;left:72px;right:72px;top:{_ky(spec)}px;color:{a.get("kopkleur","#fff")};text-shadow:0 2px 24px rgba(0,0,0,.35)"><h1 class="kop" style="font-size:{a.get("kopsize",84)}px">{a["kop"]}</h1></div>'
    tx, ty = a.get("tag_x", 470), a.get("tag_y", 760)
    regels = "".join(f'<div style="display:flex;gap:16px;align-items:flex-start;margin-top:16px;font-size:30px;line-height:1.25">{check(32)}<span>{r}</span></div>' for r in a.get("regels", []))
    out += f'<svg width="1080" height="1920" style="position:absolute;inset:0"><path d="M{tx+220},{ty-260} C{tx+120},{ty-150} {tx+260},{ty-80} {tx+240},{ty+40}" fill="none" stroke="#c8b79a" stroke-width="5"/></svg>'
    out += f"""<div style="position:absolute;left:{tx}px;top:{ty}px;width:500px;background:#fbf8f2;border-radius:28px 28px 28px 28px;padding:90px 44px 44px;transform:rotate({a.get('rot',4)}deg);box-shadow:0 30px 60px rgba(0,0,0,.35);color:#1a1a1a">
<span style="position:absolute;left:226px;top:30px;width:40px;height:40px;border-radius:50%;background:rgba(0,0,0,.18);box-shadow:inset 0 2px 4px rgba(0,0,0,.3)"></span>
<div style="font-size:30px;letter-spacing:.08em;opacity:.7">{E(spec['merk'])}</div>
<div class="kop" style="font-size:58px;margin-top:10px;line-height:1.05">{a['naam']}</div>
<div class="kop" style="font-size:72px;margin-top:20px;color:{a.get('prijskleur','#1a1a1a')}">{a.get('prijs','')}</div>{regels}
{('<div style="margin-top:34px">' + _btn(a, 30) + '</div>') if a.get('knop') else ''}</div>"""
    return out


# ---------------------------------------------------------------- P27 etiket als grap
def p27(spec, a):
    """titel ('Ingrediëntenlijst'), sub, rijen: [[links, rechts]], foto (uitgeknipt, rechts boven), voet, vlak."""
    vlak = a.get("vlak", "var(--licht)")
    out = f'<div style="position:absolute;inset:0;background:{vlak}"></div>'
    out += f'<div style="position:absolute;left:72px;top:260px">{_logo(spec)}</div>'
    if a.get("foto"):
        out += _img(a["foto"], f"left:{a.get('foto_x',700)}px;top:{a.get('foto_y',250)}px;width:{a.get('foto_b',300)}px;height:{a.get('foto_h',520)}px;object-fit:contain")
    if a.get("kop"):
        out += f'<div style="position:absolute;left:72px;width:600px;top:{_ky(spec)}px"><h1 class="kop" style="font-size:{a.get("kopsize",80)}px">{a["kop"]}</h1></div>'
    rijen = "".join(f'<div style="display:flex;justify-content:space-between;gap:20px;border-top:{"8px" if i == 0 else "2px"} solid #111;padding:14px 0;font-size:32px;line-height:1.25"><span>{l}</span><b style="text-align:right">{r}</b></div>' for i, (l, r) in enumerate(a["rijen"]))
    out += f"""<div style="position:absolute;left:72px;right:72px;top:{a.get('label_y',800)}px;background:#fff;border:6px solid #111;padding:26px 34px 20px;font-family:'Helvetica Neue',Arial,sans-serif;color:#111">
<div style="font-size:84px;font-weight:900;letter-spacing:-0.02em;line-height:1">{a['titel']}</div>
<div style="font-size:30px;margin:10px 0 16px">{a.get('sub','')}</div>{rijen}
<div style="border-top:8px solid #111;padding-top:12px;font-size:28px">{a.get('voet','')}</div></div>"""
    return out


# ---------------------------------------------------------------- P33 woordgrap vol beeld
def p33(spec, a):
    """foto (vol beeld), kop (groot, linksonder), klein."""
    out = _img(a["foto"], f"inset:0;width:100%;height:100%;object-fit:cover;object-position:{a.get('focus','center')}")
    out += '<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0) 40%,rgba(0,0,0,.62) 82%)"></div>'
    out += f'<div style="position:absolute;left:72px;top:260px">{_logo(spec, True)}</div>'
    out += f'<div style="position:absolute;left:72px;right:72px;bottom:{a.get("onder",380)}px;color:#fff"><h1 class="kop" style="font-size:{a.get("kopsize",150)}px;line-height:.92">{a["kop"]}</h1>{f"<p style=font-size:34px;line-height:1.35;margin-top:26px>{a["klein"]}</p>" if a.get("klein") else ""}</div>'
    return out


# ---------------------------------------------------------------- P34 kop met uitsnedes ertussen
def p34(spec, a):
    """regels: [[stuk, ...]] waarbij stuk tekst is of {"foto": bestand, "b": breedte}; onder; vlak."""
    vlak = a.get("vlak", "var(--licht)")
    out = f'<div style="position:absolute;inset:0;background:{vlak}"></div>'
    out += f'<div style="position:absolute;left:72px;top:260px">{_logo(spec)}</div>'
    s = a.get("kopsize", 118)
    rg = ""
    for r in a["regels"]:
        stukken = "".join(f'<img src="{E(x["foto"])}" style="height:{x.get("h", int(s*1.5))}px;width:auto;max-width:{x.get("b",360)}px;object-fit:contain;margin:0 14px;vertical-align:middle">' if isinstance(x, dict) else f'<span>{x}</span>' for x in r)
        rg += f'<div class="kop" style="font-size:{s}px;line-height:1;display:flex;align-items:center;justify-content:{a.get("uitlijnen","flex-start")};margin-bottom:22px;white-space:nowrap">{stukken}</div>'
    out += f'<div style="position:absolute;left:72px;right:72px;top:{_ky(spec)+20}px">{rg}</div>'
    if a.get("foto"):
        out += _img(a["foto"], f"left:0;right:0;top:{a.get('foto_y',1440)}px;width:1080px;height:{1920-a.get('foto_y',1440)}px;object-fit:cover;object-position:{a.get('focus','center')}")
    out += f'<div style="position:absolute;left:72px;right:72px;top:{a.get("onder_y",1380)}px;font-size:36px;line-height:1.35">{a.get("onder","")}{("<div style=margin-top:30px>" + _btn(a, 32) + "</div>") if a.get("knop") else ""}</div>'
    return out


PATRONEN = {"P01": p01, "P02": p02, "P05": p05, "P06": p06, "P08": p08, "P09": p09, "P10": p10, "P11": p11,
            "P12": p12, "P16": p16, "P17": p17, "P19": p19, "P22": p22, "P23": p23, "P24": p24, "P27": p27,
            "P33": p33, "P34": p34}
