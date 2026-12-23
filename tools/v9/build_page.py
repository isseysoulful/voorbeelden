#!/usr/bin/env python3
"""v9-voorbeeldpagina (concept, 22-12-2026): v8 plus modules per lane en een prijsblok.

Wat v9 toevoegt aan v8 (zelfde JSON, zelfde beelden, zelfde huisstijl):
- "In het kort" direct onder de hero: waarom dit merk, wat we maakten, de kans, de volgende stap.
- "Zo werken we samen": de drie stappen en de week in één sectie (v8 had twee secties en een dienstenblok).
- Prijsblok in twee varianten: prijzen zichtbaar (pakketten uit tools/v9/pakketten.json) of prijs op aanvraag.
- Rekenvoorbeeld met de aanname zichtbaar en instelbaar, duidelijk als rekenvoorbeeld gelabeld, geen garantie.
- Kort blok over Issey (alleen wat Issey zelf over zijn achtergrond aangaf, geen logo's of reviews).
- Lichtere beelden: webp naast de jpg's, advertenties 2+ lazy, kleine versie op mobiel.
- Modules per lane uit tools/v9/lanes.json (standaard = lane-neutraal).

Gebruik:
  python3 tools/v9/build_page.py <slug> [--prijzen=zichtbaar|aanvraag] [--lane=standaard] [--json=pad] [--out=bestandsnaam]
  Standaard: --prijzen=aanvraag, lane uit JSON-veld "lane" of "standaard", uitvoer <slug>/v9.html (niet committen).
  --out=index.html alleen voor een NIEUWE pagina, nooit voor een pagina die al verstuurd is.

Extra (optionele) JSON-velden bovenop v7/v8:
  "lane":          een sleutel uit lanes.json
  "waarom_jullie": één zin, waarom dit merk gekozen is (alleen controleerbare feiten, bv. uit de noot)
  "kans":          één zin, de commerciële kans die we zagen (geen beloftes, geen verzonnen cijfers)
  "prijzen":       "zichtbaar" of "aanvraag" (overschrijft de standaard, niet de vlag)
Ontbreekt waarom_jullie of kans, dan valt die regel weg (we verzinnen niets).
"""
import html, json, re, sys
from pathlib import Path
from urllib.parse import quote

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools" / "v7"))
sys.path.insert(0, str(ROOT / "tools" / "v8"))
from phone import compose  # noqa: E402

BASE = "https://" + (ROOT / "CNAME").read_text().strip()
WA = "31643003935"
MEET = "https://calendar.app.google/8tEMigygbhJpxmRa7"
MAIL = "issey@soulfulagency.com"
AGENCY = "Soulful Agency"
SITE = "https://soulfulagency.com"
FASE = {"TOF": "Kennismaken", "MOF": "Overtuigen", "BOF": "Kopen"}
TELWOORD = {1: "Eén", 2: "Twee", 3: "Drie", 4: "Vier", 5: "Vijf", 6: "Zes", 7: "Zeven", 8: "Acht"}
e = lambda s: html.escape(str(s or ""), quote=True)
SA = ROOT / "assets" / "sa"


def lane_cfg(name):
    lanes = json.loads((HERE / "lanes.json").read_text())
    name = next((k for k, v in lanes.items() if isinstance(v, dict) and v.get("id") == name), name)
    if name not in lanes or name.startswith("_"):
        raise SystemExit(f"onbekende lane {name!r}; kies uit: " + ", ".join(k for k in lanes if not k.startswith("_")))
    cfg = dict(lanes["standaard"])
    cfg.update({k: v for k, v in lanes[name].items()})
    return cfg


def images(slug):
    """Hand met telefoon (zoals v8) en webp-versies van alle jpg's. Bestaande bestanden blijven staan."""
    img = ROOT / slug / "img"
    if not (img / "hand.webp").exists():
        tmp = img / "_hand.png"
        compose(str(SA / "hand-light.png"), str(img / "ad1.jpg"), (249, 29, 718, 1030), 64, island=(410, 41, 556, 84), out=str(tmp))
        Image.open(tmp).save(img / "hand.webp", "WEBP", quality=84, method=6)
        tmp.unlink()
    for jpg in img.glob("*.jpg"):
        w = jpg.with_suffix(".webp")
        if not w.exists() or w.stat().st_mtime < jpg.stat().st_mtime:
            Image.open(jpg).convert("RGB").save(w, "WEBP", quality=80, method=6)


def chunks(text, maxlen=150):
    out, cur = [], ""
    for zin in re.split(r"(?<=[.!?])\s+", text.strip()):
        if cur and len(cur) + len(zin) + 1 > maxlen:
            out.append(cur)
            cur = zin
        else:
            cur = f"{cur} {zin}".strip()
    return out + ([cur] if cur else [])


def build(slug, prijzen=None, lane=None, jsonpath=None, outname="v9.html"):
    d = json.loads(Path(jsonpath or ROOT / "brands" / f"{slug}.json").read_text())
    assert d.get("v") in (7, 8, 9), "geen v7/v8/v9-json"
    ads = d["advertenties"]
    assert all(a["fase"] in FASE for a in ads), "fase moet TOF/MOF/BOF zijn"
    if (ROOT / slug / "src" / "ad1.png").exists():
        # tools/v7/build_page.py op bestandspad laden: op naam zou Python tools/v8/build_page.py pakken (geen imgs)
        import importlib.util
        spec = importlib.util.spec_from_file_location("v7_build_page", ROOT / "tools" / "v7" / "build_page.py")
        v7 = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(v7)
        v7.imgs(slug, d)
    assert (ROOT / slug / "img" / "ad1.jpg").exists(), f"geen beelden in {slug}/img/"
    images(slug)

    L = lane_cfg(lane or d.get("lane") or "standaard")
    prijzen = prijzen or d.get("prijzen") or "aanvraag"
    assert prijzen in ("zichtbaar", "aanvraag"), "prijzen: zichtbaar of aanvraag"
    P = json.loads((HERE / "pakketten.json").read_text())

    merk, url, accent = d["merk"], f"{BASE}/{slug}/", d.get("accent", "#0B0B0C")
    n = len(ads)
    tw = TELWOORD.get(n, str(n))
    wa = f"https://wa.me/{WA}?text=" + quote(f"Hoi Issey, ik heb de voorbeelden voor {merk} gezien.")
    mailto = f"mailto:{MAIL}?subject=" + quote(f"Voorbeelden voor {merk}")
    kop = d.get("kop_kort") or f"{tw} advertenties voor {merk}, klaar om te testen."
    # Standaard vanaf 23-12 (Issey): zes advertenties, twee per stap van de funnel
    verdeling = {f: sum(a["fase"] == f for a in ads) for f in FASE}
    if list(verdeling.values()) != [2, 2, 2]:
        print(f"let op {slug}: verdeling {verdeling}, standaard is 2 per stap (6 advertenties)", file=sys.stderr)
    for w_, getal in TELWOORD.items():
        if w_ != n and re.search(rf"\b{getal}\b", kop, re.I):
            print(f"let op {slug}: kop_kort noemt '{getal}' maar er zijn {n} advertenties", file=sys.stderr)
    img = ROOT / slug / "img"
    mails = [m for k, m in enumerate(d.get("nieuwsbrieven", [])[:2]) if (img / ("mail.jpg" if k == 0 else "mail2.jpg")).exists()] if L["nieuwsbrieven"] else []
    n_mail = len(mails)
    extra = (" en " + TELWOORD.get(n_mail, str(n_mail)).lower() + (" nieuwsbrief" if n_mail == 1 else " nieuwsbrieven")) if n_mail else ""
    gemaakt = f"{tw} advertenties{extra}, gemaakt met " + L.get("bron", "jullie eigen foto's en productinformatie") + "."
    intro = gemaakt + " Niets hiervan is gepubliceerd."
    ini = e(merk[:1].upper())
    fill = lambda s: s.replace("{merk}", merk)

    # In het kort: alleen regels waar we bewijs voor hebben
    kort = []
    if d.get("waarom_jullie"):
        kort.append(("Waarom " + merk, d["waarom_jullie"]))
    kort.append(("Wat we maakten", gemaakt + " Niets is gepubliceerd."))
    if d.get("kans"):
        kort.append(("De kans", d["kans"]))
    kort.append(("De volgende stap", "30 minuten bellen. Daarna weten jullie wat het kost en wat we als eerste zouden doen."))
    kort_html = "".join(f'<div><dt>{e(t)}</dt><dd>{e(v)}</dd></div>' for t, v in kort)
    if not d.get("waarom_jullie") or not d.get("kans"):
        print(f"let op {slug}: waarom_jullie/kans ontbreekt, regel weggelaten", file=sys.stderr)

    cards = ""
    for i, a in enumerate(ads, 1):
        eager = i <= 2
        cards += (
            f'<li class="ph"><button class="ph-btn" data-i="{i-1}" aria-label="Bekijk advertentie {i} groot">'
            f'<span class="ph-bar"><span class="ph-av">{ini}</span><span class="ph-name">{e(merk)}<small>Gesponsord</small></span></span>'
            f'<picture><source type="image/webp" srcset="img/ad{i}-s.webp 540w, img/ad{i}.webp 1080w" sizes="(min-width: 420px) 300px, 72vw">'
            f'<img src="img/ad{i}-s.jpg" srcset="img/ad{i}-s.jpg 540w, img/ad{i}.jpg 1080w" sizes="(min-width: 420px) 300px, 72vw" '
            f'width="540" height="960" alt="Advertentie {i} voor {e(merk)}: {e(a.get("alt") or a["titel"])}" loading="{"eager" if eager else "lazy"}" decoding="async"></picture></button>'
            f'<p class="ph-cap"><span>{FASE[a["fase"]]}</span>{e(a["titel"])}</p></li>'
        )
    slides = "".join(
        f'<figure class="lb-slide"><picture><source type="image/webp" srcset="img/ad{i}.webp"><img src="img/ad{i}.jpg" width="1080" height="1920" alt="Advertentie {i}: {e(a["titel"])}" loading="lazy" decoding="async"></picture>'
        f'<figcaption><span>{i} van {n} · {FASE[a["fase"]]} · {e(a["titel"])}</span>{e(a.get("waarom", ""))}</figcaption></figure>'
        for i, a in enumerate(ads, 1)
    )

    # Invalshoeken op een tijdlijn (terug uit v7, Issey 23-12): per stap van de funnel de advertenties met hun invalshoek en klantvraag
    FASE_UITLEG = {
        "TOF": ("Mensen die {merk} nog niet kennen.", "Doel: stoppen met scrollen en nieuwsgierig worden."),
        "MOF": ("Mensen die jullie al eens zagen, maar twijfelen.", "Doel: hun vragen beantwoorden."),
        "BOF": ("Mensen die bijna bestellen.", "Doel: het laatste duwtje, zonder risico."),
    }
    FASE_UITLEG.update({f: tuple(v) for f, v in (L.get("fase_uitleg") or {}).items()})  # dienstenlanes: boeken/aanvragen i.p.v. bestellen
    stappen_fl, idx = "", 0
    for k, f in enumerate(("TOF", "MOF", "BOF"), 1):
        ga = [(i, a) for i, a in enumerate(ads, 1) if a["fase"] == f]
        if not ga:
            continue
        items = "".join(
            f'<li><button class="ph-btn fl-thumb" type="button" data-i="{i-1}" aria-label="Bekijk advertentie {i} groot">'
            f'<picture><source type="image/webp" srcset="img/ad{i}-s.webp"><img src="img/ad{i}-s.jpg" width="540" height="960" alt="" loading="lazy" decoding="async"></picture></button>'
            f'<div><b>{e((a.get("invalshoek") or a["titel"])[:1].upper() + (a.get("invalshoek") or a["titel"])[1:])}</b>'
            + (f'<span>&ldquo;{e(a["vraag"])}&rdquo;</span>' if a.get("vraag") else "") + '</div></li>'
            for i, a in ga)
        wie, doel = FASE_UITLEG[f]
        stappen_fl += (f'<li class="fl-step"><span class="fl-n">Stap {k}</span><h3>{FASE[f]}</h3>'
                       f'<p class="fl-wie">{e(fill(wie))}</p><p class="fl-doel">{e(doel)}</p><ul class="fl-ads" role="list">{items}</ul></li>')
    funnel_html = f'''<section class="sec fl-sec" id="invalshoeken"><div class="wrap">
<div class="center"><h2>Waarom vijf verschillende advertenties?</h2>
<p class="lead">{e(L.get("invalshoek_lead") or "Niet iedereen koopt om dezelfde reden, en niet iedereen is meteen klaar om te kopen. Elke advertentie heeft daarom een eigen invalshoek: de reden waarom iemand koopt. En elke stap, van eerste blik tot bestelling, krijgt zijn eigen advertenties.")}</p></div>
<ol class="fl" role="list">{stappen_fl}</ol>
<p class="fl-end">We testen de invalshoeken naast elkaar. Na een paar dagen zie je welke het meest oplevert. Daar maken we er meer van, en wat niet werkt, gaat eruit.</p>
</div></section>'''.replace("Waarom vijf", "Waarom " + tw.lower())

    gm_rows, gm_msgs = "", ""
    tijden = ["09:41", "08:12"]
    for k, m in enumerate(mails):
        f = "mail" if k == 0 else "mail2"
        wh = Image.open(img / f"{f}.jpg").size
        snip = " · ".join(m.get("punten", [])[:2]) or m.get("kop", "")
        av = f'<span class="gm-av" style="background:{e(accent)}">{ini}</span>'
        gm_rows += (f'<li><button class="gm-row" type="button" data-m="{k}">{av}<span class="gm-from">{e(merk)}</span>'
                    f'<span class="gm-line"><b>{e(m["onderwerp"])}</b><span> – {e(snip)}</span></span><span class="gm-time">{tijden[k % 2]}</span></button></li>')
        gm_msgs += (f'<article class="gm-msg" data-m="{k}" hidden><div class="gm-msg-head"><button class="gm-back" type="button" aria-label="Terug naar inbox">'
                    f'<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M20 11H7.8l5.6-5.6L12 4l-8 8 8 8 1.4-1.4L7.8 13H20z"/></svg></button>'
                    f'<h3>{e(m["onderwerp"])}</h3></div>'
                    f'<div class="gm-sender">{av}<div><b>{e(merk)}</b><span>aan mij</span></div><span class="gm-time">{tijden[k % 2]}</span></div>'
                    f'<div class="gm-mail"><picture><source type="image/webp" srcset="img/{f}.webp"><img src="img/{f}.jpg" width="{wh[0]}" height="{wh[1]}" alt="Voorbeeldnieuwsbrief voor {e(merk)}: {e(m["onderwerp"])}" loading="lazy" decoding="async"></picture></div></article>')
    gm_side = "".join(f'<li class="{c}"><span>{t}</span>{f"<b>{n_mail}</b>" if c == "on" else ""}</li>'
                      for c, t in (("on", "Inbox"), ("", "Met ster"), ("", "Gesnoozed"), ("", "Verzonden"), ("", "Concepten")))
    mails_html = "" if not gm_rows else f'''<section class="sec mails-sec" id="nieuwsbrief"><div class="wrap center">
<img class="envelopes" src="../assets/sa/envelopes.webp" width="900" height="531" alt="" loading="lazy" decoding="async">
<h2>En dit komt binnen bij jullie klanten.</h2>
<p class="lead">{TELWOORD.get(n_mail, str(n_mail))} {"nieuwsbrief" if n_mail == 1 else "nieuwsbrieven"} in de stijl van {e(merk)}. Tik op een mail om hem te openen.</p>
</div>
<div class="wrap"><div class="gm" aria-label="Voorbeeld van een inbox">
<div class="gm-top"><span class="gm-burger" aria-hidden="true"></span><div class="gm-search"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M15.5 14h-.8l-.3-.3A6.5 6.5 0 1 0 14 15.5l.3.3v.8l5 5 1.5-1.5-5-5Zm-6 0a4.5 4.5 0 1 1 0-9 4.5 4.5 0 0 1 0 9Z"/></svg>Zoeken in e-mail</div><span class="gm-me" aria-hidden="true">{ini}</span></div>
<div class="gm-body"><ul class="gm-side" role="list"><li class="gm-compose">Opstellen</li>{gm_side}</ul>
<div class="gm-main"><div class="gm-inbox"><div class="gm-tabs"><span class="on">Primair</span><span>Promoties</span><span>Sociaal</span></div><ul class="gm-list" role="list">{gm_rows}</ul></div>{gm_msgs}</div></div>
</div></div></section>'''

    obs = d.get("funnel_obs", "")
    if obs.lower().startswith("wat ik zag:"):
        obs = obs[11:].strip()
    berichten = chunks(d["noot"]) + (chunks("Wat me opviel: " + obs[:1].lower() + obs[1:]) if obs else [])
    tijden_wa = ["09:38", "09:38", "09:39", "09:39", "09:40", "09:40", "09:41", "09:41"]
    wa_bubbles = "".join(f'<p class="wa-msg{" wa-first" if k == 0 else ""}">{e(t)}<time>{tijden_wa[min(k, 7)]}</time></p>' for k, t in enumerate(berichten))

    # Samenwerking: drie stappen + (optioneel) de week als één regel eronder
    steps = "".join(f'<li><span>{k}</span><strong>{e(fill(t))}</strong><p>{e(fill(p))}</p></li>' for k, (t, p) in enumerate(L["stappen"], 1))
    week = ""
    if L.get("week"):
        week = ('<div class="wk9"><p class="wk9-kop">' + e(L.get("ritme_kop") or "Zo kan een week eruitzien") + f'</p><ol role="list" style="--k:{len(L["week"])}">'
                + "".join(f'<li><span>{e(dg)}</span>{e(t)}</li>' for dg, t in L["week"])
                + '</ol><p class="wk9-noot">Een voorbeeld, geen vast pakket. Wat werkt, doen we vaker.</p></div>')

    if L.get("extra"):
        week += f'<div class="extra9"><strong>{e(fill(L["extra"][0]))}</strong><p>{e(fill(L["extra"][1]))}</p></div>'

    # Prijsblok
    pk = P["pakketten"]
    if prijzen == "zichtbaar":
        cards_p = ""
        for key in L["pakketten"]:
            p = pk[key]
            rec = key == L.get("aanbevolen")
            pts = "".join(f"<li>{e(x)}</li>" for x in p["punten"])
            per = "" if p["fee"] is None else '<small> per maand</small>'
            cards_p += (f'<li class="pk{" pk-rec" if rec else ""}"><p class="pk-naam">{e(p["naam"])}{"<em>Past vaak goed bij een start</em>" if rec else ""}</p>'
                        f'<p class="pk-prijs">{e(p["prijs"])}{per}</p><p class="pk-tekst">{e(p["tekst"])}</p><ul role="list">{pts}</ul></li>')
        prijs_html = f'''<section class="sec prijs-sec" id="prijzen" data-variant="zichtbaar"><div class="wrap center">
<h2>Wat het kost.</h2>
<p class="lead">Vaste maandprijzen, maandelijks opzegbaar bij de kleinere pakketten. In het gesprek kiezen we samen wat past bij {e(merk)}.</p>
<ul class="pks" role="list">{cards_p}</ul>
<p class="pk-voet">{e(P["voetnoot"])} Losse projecten, zoals het opzetten van automatische mails, apart en vooraf afgesproken.</p>
</div></section>'''
    else:
        prijs_html = f'''<section class="sec prijs-sec" id="prijzen" data-variant="aanvraag"><div class="wrap">
<div class="pk-aanvraag"><div><h2>Wat het kost.</h2>
<p class="lead">Een vaste maandprijs, afgestemd op wat {e(merk)} nodig heeft. Na het gesprek krijgen jullie een voorstel op papier, met precies wat we doen en wat het kost.</p>
<div class="cta-row"><a class="btn btn-ink" href="{MEET}">Vraag een voorstel aan</a></div></div>
<ul class="pk-lijst" role="list"><li><b>Vaste prijs per maand</b>Geen uurtje-factuurtje, geen verrassingen achteraf.</li>
<li><b>Advertentiebudget apart</b>Dat betalen jullie zelf rechtstreeks aan Meta. Wij zitten er nooit tussen.</li>
<li><b>Klein beginnen kan</b>Eerst advertenties of eerst e-mail, en uitbreiden als het werkt.</li></ul></div>
</div></section>'''

    # Rekenvoorbeeld (alleen e-commerce-lanes)
    calc_html = ""
    if L.get("rekenvoorbeeld") == "omzet":
        fee = next((pk[k]["fee"] for k in L["pakketten"] if k in ("meta", "essential", "growth", "scale")), None) if prijzen == "zichtbaar" else None
        calc_html = f'''<section class="calc-sec"><div class="wrap"><div class="calc9" id="rekenvoorbeeld" data-fee="{fee or ""}">
<div><h3>Rekenvoorbeeld</h3><p class="calc9-sub">Schuif met het budget en kies een aanname. Geen belofte: wat het echt oplevert, verschilt per merk en zien we pas na een paar weken testen.</p>
<label for="c9-budget">Advertentiebudget per dag <output id="c9-budget-v">€50</output></label>
<input type="range" id="c9-budget" min="10" max="300" step="5" value="50">
<fieldset class="c9-roas"><legend>Aanname: omzet per euro advertentiebudget</legend>
<label><input type="radio" name="c9r" value="1.5"><span>€1,50</span></label><label><input type="radio" name="c9r" value="2" checked><span>€2</span></label><label><input type="radio" name="c9r" value="3"><span>€3</span></label>
</fieldset></div>
<div class="calc9-out"><span>Omzet per maand in dit voorbeeld</span><strong id="c9-omzet">€3.000</strong>
<dl><div><dt>Advertentiebudget per maand</dt><dd id="c9-budget-m">€1.500</dd></div>{"<div><dt>Onze vergoeding, vanaf</dt><dd id='c9-fee'></dd></div><div><dt>Totale investering</dt><dd id='c9-tot'></dd></div>" if fee else ""}</dl>
<em>Omzet is geen winst: daar gaan inkoop, verzending en btw nog af.</em></div>
</div></div></section>'''

    over_html = f'''<section class="sec over-sec" id="over"><div class="wrap"><div class="over">
<span class="me-photo me-mono over-av" aria-hidden="true">IK</span>
<div><h2>Wie maakt dit?</h2>
<p>Ik ben Issey Kooijmans. Op mijn zestiende bouwde ik mijn eerste webshops, daarna liep ik stage bij e-commercebedrijven, werkte ik bij een gevestigd Europees bureau en direct voor merken, begon ik een eigen merk en werkte ik als freelancer.</p>
<p>Nu bouw ik {AGENCY} in Utrecht: een klein bureau dat met een paar merken tegelijk werkt, als partner en niet als leverancier. Jullie hebben direct contact met mij.</p></div>
</div></div></section>'''

    ai = (" Sommige sfeerbeelden zijn deels met AI gemaakt; de producten zijn jullie eigen productfoto's." if d.get("ai_sfeer") else "")
    page = f'''<!doctype html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow, noarchive">
<title>Voorbeelden voor {e(merk)} · {AGENCY}</title>
<meta name="description" content="{e(intro)}">
<meta property="og:type" content="website">
<meta property="og:title" content="Voorbeelden voor {e(merk)}">
<meta property="og:description" content="{e(intro)}">
<meta property="og:image" content="{url}img/ad1-s.jpg">
<meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0A0E17">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="preload" as="image" href="img/hand.webp" fetchpriority="high">
<link rel="stylesheet" href="../assets/v8.css?v=8">
<link rel="stylesheet" href="../assets/v9.css?v=9">
<link rel="icon" href="../assets/favicon.svg" type="image/svg+xml">
</head>
<body data-lane="{e(lane or d.get("lane") or "standaard")}" data-prijzen="{prijzen}">
<header class="top"><div class="wrap top-in"><a class="logo" href="{SITE}">Soulful</a>
<a class="btn btn-sm btn-ink" href="{MEET}">Plan een gesprek</a></div></header>
<main>

<section class="hero-sec"><div class="zm zm-hero" data-full="1"><div class="zm-stick">
<p class="zm-word zm-top" aria-hidden="true">{tw} advertenties</p>
<div class="end hero-card">
<div class="end-copy">
<p class="for">Voor {e(merk)}, van Issey Kooijmans</p>
<h1>{e(kop)}</h1>
<p class="lead">{e(intro)}</p>
</div>
<img class="end-hand" src="img/hand.webp" width="850" height="1236" alt="Advertentie 1 voor {e(merk)} op een telefoon" decoding="async" fetchpriority="high">
</div>
<p class="zm-word zm-bot" aria-hidden="true">voor {e(merk)}.</p>
</div></div></section>

<section class="kort-sec" id="kort"><div class="wrap"><h2 class="kort-kop">In het kort</h2><dl class="kort">{kort_html}</dl></div></section>

<section class="sec" id="advertenties"><div class="wrap center">
<h2>{tw} advertenties, elk met een eigen reden om {e(L["reden"])}.</h2>
<p class="lead">Swipe door de advertenties. Tik op een advertentie om hem groot te bekijken, met waarom we hem zo maakten.</p>
</div>
<ul class="phones" role="list" style="--n:{n}">{cards}</ul>
<div class="ph-nav"><button class="ph-prev" type="button" aria-label="Vorige advertentie"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="m15 6-6 6 6 6 1.4-1.4-4.6-4.6 4.6-4.6z"/></svg></button><button class="ph-next" type="button" aria-label="Volgende advertentie"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="m9 6 6 6-6 6-1.4-1.4 4.6-4.6-4.6-4.6z"/></svg></button></div>
</section>

{funnel_html}

<section class="sec wa-sec" id="bericht"><div class="wrap center">
<p class="sv-kicker">Een berichtje van Issey</p>
<div class="wa" aria-label="Bericht van Issey Kooijmans">
<div class="wa-top"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M20 11H7.8l5.6-5.6L12 4l-8 8 8 8 1.4-1.4L7.8 13H20z"/></svg><span class="me-photo me-mono wa-av" aria-hidden="true">IK</span><div><b>Issey Kooijmans</b><span class="wa-status">online</span></div></div>
<div class="wa-body"><p class="wa-day">Vandaag</p>{wa_bubbles}<div class="wa-typing" aria-hidden="true"><i></i><i></i><i></i></div></div>
<a class="wa-input" href="{wa}"><span>Stuur Issey een bericht</span><span class="wa-send"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M3.4 20.4 21 12 3.4 3.6 3.4 10l12.6 2-12.6 2z"/></svg></span></a>
</div>
</div></section>

{mails_html}

<section class="sec start-sec" id="samenwerken"><div class="wrap">
<h2 class="center">Zo werken we samen.</h2>
<ol class="steps" role="list">{steps}</ol>
{week}
</div></section>

{prijs_html}

{calc_html}

{over_html}

<section class="end-sec" id="contact"><div class="zm"><div class="zm-stick">
<p class="zm-word zm-top" aria-hidden="true">Zullen we</p>
<div class="end end-close">
<div class="end-copy">
<p class="for">Voor {e(merk)}, van Issey Kooijmans</p>
<h2>Zullen we 30 minuten bellen over {e(merk)}?</h2>
<p class="lead">Kies zelf een moment. Liever eerst appen of mailen kan ook.</p>
<div class="cta-row" data-zm-target><a class="btn btn-white" href="{MEET}">Plan een gesprek</a><a class="btn btn-glass" href="{wa}">WhatsApp</a></div>
<p class="small"><a href="{mailto}">{MAIL}</a> · <a href="tel:+31643003935">+31 6 43003935</a></p>
</div>
</div>
<p class="zm-word zm-bot" aria-hidden="true">30 minuten bellen?</p>
</div></div>
<footer class="foot"><p>Deze voorbeelden zijn gemaakt door {AGENCY}, niet door of in opdracht van {e(merk)}. Foto's, namen, reviews en productinformatie zijn van {e(merk)} ({e(d["domein"])}) en alleen gebruikt om te laten zien wat er kan.{ai} Liever dat deze pagina verdwijnt? Mail <a href="mailto:{MAIL}">{MAIL}</a>, dan haal ik hem dezelfde dag offline.</p>
<p>{AGENCY}. Onderdeel van Digital Essence · KVK 86724363</p></footer>
</section>
</main>

<dialog class="lb" aria-label="Advertenties groot"><div class="lb-track">{slides}</div>
<div class="lb-bar"><button class="lb-prev" aria-label="Vorige">‹</button><span class="lb-count"></span><button class="lb-next" aria-label="Volgende">›</button></div>
<button class="lb-close" aria-label="Sluiten">✕</button></dialog>
<script src="../assets/v8.js?v=8" defer></script>
<script src="../assets/v9.js?v=9" defer></script>
</body>
</html>
'''
    out = ROOT / slug / outname
    out.write_text(page)
    print("ok", url + outname, f"(lane {lane or d.get('lane') or 'standaard'}, prijzen {prijzen})")
    return out


if __name__ == "__main__":
    opts = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    for s in [a for a in sys.argv[1:] if not a.startswith("--")]:
        build(s, prijzen=opts.get("prijzen"), lane=opts.get("lane"), jsonpath=opts.get("json"), outname=opts.get("out", "v9.html"))
