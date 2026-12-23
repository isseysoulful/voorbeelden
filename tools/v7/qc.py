#!/usr/bin/env python3
"""Automatische kwaliteitscontrole voor advertenties en nieuwsbrieven (HTML), vóór render.py.

Gebruik: python3 tools/v7/qc.py <werkmap> [--klant]
  Controleert <werkmap>/ad*.html (1080x1920) en mail*.html (600 breed).
  --klant: veilige zones voor Stories/Reels zijn verplicht (voor advertenties die live gaan).

Schrijft <werkmap>/_qc.md (rapport), _qc.json en _qc.jpg (advertenties met rode kaders op de fouten).
Exitcode 0 = alles door (waarschuwingen mogen), 1 = er is minstens één FOUT: niet renderen of publiceren
voordat die is opgelost, of de advertentie markeren als ongeschikt.

Feitencheck: zet in <werkmap>/feiten.txt elk feit dat je gebruikt, met de bron (URL) erachter, één per regel,
bv. "4,8 uit 334 beoordelingen | https://merk.nl/products/x". Elk getal, bedrag, percentage en elke quote
in een advertentie of nieuwsbrief moet letterlijk in feiten.txt staan; anders is het een FOUT.
Regels staan in tools/v7/CREATIEF.md.
"""
import json, re, sys, statistics
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw

AD_W, AD_H = 1080, 1920
SAFE_TOP, SAFE_BOTTOM = 230, 340          # Stories: geen tekst/knop/logo hier (klantadvertenties)
MIN_AD_PX, WARN_AD_PX = 26, 30            # kleinste tekst in een 1080-advertentie
MIN_HEAD_PX = 72                          # grootste tekst (kop) minstens
MAX_AD_WORDS, MAX_HEAD_WORDS = 45, 9
MIN_MAIL_PX = 12
MAIL_MIN_H, MAIL_MIN_MODULES, MAIL_MIN_PHOTOS, MAIL_MAX_WORDS = 1200, 6, 4, 190

SUPERLATIEF = r"\b(beste|allerbeste|ultieme|perfecte?|nummer ?1|nr\.? ?1|revolutionair\w*|ongelofelijk\w*|uniek in de wereld|wondermiddel|gegarandeerd resultaat|geneest|genezen)\b"
ENGELS = r"\b(the|and|your|shop now|buy now|before|after|discover|order now|free shipping|sale)\b"
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")

JS_COLLECT = r"""
(() => {
  const out = [];
  const W = document.documentElement.clientWidth;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const byEl = new Map();
  while (walker.nextNode()) {
    const n = walker.currentNode;
    if (!n.textContent.trim()) continue;
    const el = n.parentElement;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none' || parseFloat(cs.opacity) === 0) continue;
    const r = document.createRange(); r.selectNodeContents(n);
    const rects = [...r.getClientRects()].filter(q => q.width > 0 && q.height > 0);
    if (!rects.length) continue;
    if (!byEl.has(el)) byEl.set(el, {text: '', rects: []});
    const o = byEl.get(el);
    o.text += n.textContent; o.rects.push(...rects.map(q => [q.left, q.top + scrollY, q.right, q.bottom + scrollY]));
  }
  let i = 0;
  for (const [el, o] of byEl) {
    const cs = getComputedStyle(el);
    el.setAttribute('data-qc', i);
    // afgeknipt: een tekstregel valt (deels) buiten een voorouder met overflow hidden
    let clipped = false;
    for (let a = el; a && a !== document.documentElement && !clipped; a = a.parentElement) {
      const s = getComputedStyle(a);
      if ((s.overflow + s.overflowX + s.overflowY).includes('hidden') || s.textOverflow === 'ellipsis') {
        const b = a.getBoundingClientRect();
        for (const q of o.rects) {
          if (q[0] < b.left - 1 || q[2] > b.right + 1 || q[1] - scrollY < b.top - 1 || q[3] - scrollY > b.bottom + 1) { clipped = true; break; }
        }
      }
      if (s.webkitLineClamp && s.webkitLineClamp !== 'none' && a.scrollHeight > a.clientHeight + 2) clipped = true;
    }
    const fam = cs.fontFamily.split(',')[0].replace(/["']/g, '').trim();
    out.push({id: i++, tag: el.tagName.toLowerCase(), text: o.text.replace(/\s+/g, ' ').trim(),
      rects: o.rects, size: parseFloat(cs.fontSize), weight: cs.fontWeight, color: cs.color,
      family: fam, famOk: document.fonts.check(`${cs.fontStyle} ${cs.fontWeight} 16px "${fam}"`),
      famDeclared: ['-apple-system','system-ui','sans-serif','serif','Arial','Helvetica','Helvetica Neue'].includes(fam) || [...document.fonts].some(f => f.family.replace(/["']/g, '') === fam), clipped,
      transform: cs.textTransform, shadow: cs.textShadow !== 'none'});
  }
  const imgs = [...document.images].map(im => {
    const b = im.getBoundingClientRect();
    return {src: im.currentSrc || im.src, nw: im.naturalWidth, nh: im.naturalHeight, w: b.width, h: b.height,
            fit: getComputedStyle(im).objectFit, alt: im.alt || '', cls: im.className || ''};
  });
  const bgs = [];
  for (const el of document.querySelectorAll('*')) {
    const bi = getComputedStyle(el).backgroundImage;
    const m = bi && bi.match(/url\(["']?([^"')]+)["']?\)/);
    if (m) { const b = el.getBoundingClientRect(); bgs.push({src: m[1], w: b.width, h: b.height}); }
  }
  const failedFonts = [...document.fonts].filter(f => f.status === 'error').map(f => f.family);
  return {texts: out, imgs, bgs, failedFonts, sw: document.documentElement.scrollWidth, W,
          H: document.documentElement.scrollHeight};
})()
"""

HIDE_TEXT = "*{color:transparent!important;text-shadow:none!important;-webkit-text-stroke:0!important;caret-color:transparent!important}"


def lum(rgb):
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb[:3]
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def ratio(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def parse_rgb(s):
    v = [float(x) for x in re.findall(r"[\d.]+", s)[:4]]
    return v if len(v) >= 3 else [0, 0, 0]


def contrast(bg_img, t, scale):
    """Slechtste 10% contrast tussen tekstkleur en de achtergrondpixels onder de tekst (tekst verborgen)."""
    col = parse_rgb(t["color"])
    if len(col) == 4 and col[3] < 0.5:
        return None
    vals = []
    for x0, y0, x1, y1 in t["rects"]:
        box = [int(x0 * scale), int(y0 * scale), int(x1 * scale), int(y1 * scale)]
        box = [max(0, box[0]), max(0, box[1]), min(bg_img.width, box[2]), min(bg_img.height, box[3])]
        if box[2] - box[0] < 2 or box[3] - box[1] < 2:
            continue
        crop = bg_img.crop(box).resize((16, 8))
        px = crop.get_flattened_data() if hasattr(crop, "get_flattened_data") else crop.getdata()
        vals += [ratio(col, p) for p in px]
    if not vals:
        return None
    vals.sort()
    return vals[max(0, len(vals) // 10 - 1)]


def numbers(text):
    """Getallen, bedragen en percentages die een bron nodig hebben (geen stapnummers of jaartallen van 1 teken)."""
    out = []
    for m in re.finditer(r"€\s?\d[\d.,]*(?:,-)?|\d[\d.,]*\s?(?:%|procent|uit \d+|sterren|reviews|beoordelingen|klanten|\+)|\d{2,}[\d.,]*", text):
        s = m.group(0).strip().rstrip(".,")
        if re.fullmatch(r"\d", s):
            continue
        out.append(s)
    return out


def quotes(text):
    return [q.strip() for q in re.findall(r"[“\"„]([^”\"“]{12,})[”\"]", text)]


def norm(s):
    return re.sub(r"\s+", " ", s.replace("\u00a0", " ")).strip().lower()


def copy_lint(text, issues, where, is_ad):
    text = re.sub(r"\s+", " ", text)
    if "!" in text:
        issues.append(("WAARSCHUWING", where, "uitroepteken in de tekst"))
    if re.search(r"\s[—–]\s|—", text):
        issues.append(("WAARSCHUWING", where, "gedachtestreepje; liever een punt of komma"))
    if EMOJI.search(text):
        issues.append(("FOUT", where, "emoji in de tekst"))
    m = re.search(SUPERLATIEF, text, re.I)
    if m:
        issues.append(("FOUT", where, f"overdreven of medische claim: '{m.group(0)}'"))
    m = re.search(ENGELS, text, re.I)
    if m:
        issues.append(("WAARSCHUWING", where, f"Engels woord '{m.group(0)}' (alleen als het merk het zelf zo schrijft)"))
    m = re.search(r".{0,15}(  |\s[,.:;]|[,.;:][A-Za-zÀ-ÿ]).{0,15}", re.sub(r"\d[,.]\d|www\.\S+|@\S+|\S+\.(nl|com|be|eu)\b", "X", text))
    if m:
        issues.append(("WAARSCHUWING", where, f"spatie of leesteken klopt niet: '{m.group(0)}'"))


def fact_check(text, facts, issues, where):
    if facts is None:
        if numbers(text) or quotes(text):
            issues.append(("FOUT", where, "geen feiten.txt in de werkmap: getallen/quotes zijn niet te controleren"))
        return
    f = norm(facts)
    fnum = re.sub(r"\s", "", f)
    for n in numbers(text):
        if re.sub(r"\s", "", n.lower()) not in fnum:
            issues.append(("FOUT", where, f"'{n}' staat niet in feiten.txt (bron?)"))
    for q in quotes(text):
        if norm(q)[:40] not in f:
            issues.append(("FOUT", where, f"quote '{q[:50]}…' staat niet in feiten.txt; nooit zelf reviews verzinnen"))
    if re.search(r"\b[A-Z]{3,}\d{1,3}\b", text):
        for code in re.findall(r"\b[A-Z]{3,}\d{1,3}\b", text):
            if code.lower() not in f:
                issues.append(("FOUT", where, f"kortingscode '{code}' staat niet in feiten.txt"))


def check_ad(page, f, facts, klant):
    issues = []
    page.goto(f.resolve().as_uri()); page.evaluate("document.fonts.ready"); page.wait_for_timeout(400)
    d = page.evaluate(JS_COLLECT)
    shot = f.parent / f"_qc_{f.stem}.png"
    page.screenshot(path=str(shot))
    page.add_style_tag(content=HIDE_TEXT); page.wait_for_timeout(100)
    bg = Image.open(__import__("io").BytesIO(page.screenshot())).convert("RGB")
    texts = d["texts"]; name = f.name
    if not texts:
        issues.append(("FOUT", name, "geen tekst gevonden")); return issues, d, shot
    for fam in set(d["failedFonts"]):
        issues.append(("FOUT", name, f"lettertype '{fam}' laadt niet (fallback-letter)"))
    for fam in {t["family"] for t in texts if not t["famOk"] or not t["famDeclared"]}:
        issues.append(("FOUT", name, f"lettertype '{fam}' is niet geladen (geen @font-face of laadfout); tekst staat in een vervangende letter"))
    head = max(texts, key=lambda t: t["size"])
    if head["size"] < MIN_HEAD_PX:
        issues.append(("FOUT", name, f"kop is maar {head['size']:.0f}px (min {MIN_HEAD_PX}px); onleesbaar in de feed"))
    hw = len(head["text"].split())
    if hw > MAX_HEAD_WORDS:
        issues.append(("WAARSCHUWING", name, f"kop heeft {hw} woorden (max {MAX_HEAD_WORDS}): '{head['text'][:60]}'"))
    allw = sum(len(t["text"].split()) for t in texts)
    if allw > MAX_AD_WORDS:
        issues.append(("WAARSCHUWING", name, f"{allw} woorden in de advertentie (max ~{MAX_AD_WORDS}); schrappen"))
    for t in texts:
        w = f"{name} '{t['text'][:40]}'"
        if t["size"] < MIN_AD_PX:
            issues.append(("FOUT", w, f"tekst {t['size']:.0f}px, minimum {MIN_AD_PX}px"))
        elif t["size"] < WARN_AD_PX:
            issues.append(("WAARSCHUWING", w, f"tekst {t['size']:.0f}px is klein (liever ≥{WARN_AD_PX}px)"))
        if t["clipped"]:
            issues.append(("FOUT", w, "tekst wordt afgeknipt (overflow)"))
        for x0, y0, x1, y1 in t["rects"]:
            if x0 < 40 - 1 or x1 > AD_W - 40 + 1 or y0 < 0 or y1 > AD_H:
                issues.append(("FOUT", w, "tekst te dicht op de rand of buiten beeld (min 40px marge)")); break
        if True:
            top = min(r[1] for r in t["rects"]); bot = max(r[3] for r in t["rects"])
            if top < SAFE_TOP or bot > AD_H - SAFE_BOTTOM:
                lvl = "FOUT" if klant else "INFO"
                issues.append((lvl, w, f"in de Stories-zone (boven {SAFE_TOP}px of onder {AD_H - SAFE_BOTTOM}px)"))
        c = contrast(bg, t, 1)
        big = t["size"] >= 48 or (t["size"] >= 38 and int(re.sub(r"\D", "", str(t["weight"])) or 400) >= 600)
        need = 3.0 if big else 4.5
        if c is not None and c < need:
            lvl = "FOUT" if c < need - 0.8 else "WAARSCHUWING"
            issues.append((lvl, w, f"contrast {c:.1f}:1 op de slechtste plek (min {need}:1); scrim, vlak of andere kleur"))
        if t["transform"] == "uppercase" and len(t["text"]) > 28:
            issues.append(("WAARSCHUWING", w, "lange tekst in hoofdletters leest slecht (alleen als het merk dit zo doet)"))
    # overlap van tekstregels (per regel, zodat een <em> in een kop niet telt)
    seen = set()
    for i, ti in enumerate(texts):
        for tj in texts[i + 1:]:
            hit = False
            for a in ti["rects"]:
                for b in tj["rects"]:
                    # tekstregels zonder de lege ruimte boven/onder de letters (ca. 18% per kant)
                    sa = 0.18 * (a[3] - a[1]); sb = 0.18 * (b[3] - b[1])
                    ix = min(a[2], b[2]) - max(a[0], b[0]); iy = min(a[3] - sa, b[3] - sb) - max(a[1] + sa, b[1] + sb)
                    if ix > 6 and iy > 4:
                        hit = True; break
                if hit: break
            if hit and (ti["id"], tj["id"]) not in seen:
                seen.add((ti["id"], tj["id"]))
                issues.append(("FOUT", name, f"tekst overlapt: '{ti['text'][:25]}' en '{tj['text'][:25]}'"))
    # tekst te dicht op het logo
    for lg in page.evaluate("[...document.querySelectorAll('img.logo,[class*=logo] img,img[alt*=logo]')].map(e=>{const b=e.getBoundingClientRect();return [b.left,b.top,b.right,b.bottom]})"):
        for t in texts:
            for r in t["rects"]:
                sh = 0.18 * (r[3] - r[1])
                if min(r[2], lg[2]) - max(r[0], lg[0]) > 0 and min(r[3] - sh, lg[3] + 24) - max(r[1] + sh, lg[1] - 24) > 0:
                    issues.append(("FOUT", f"{name} '{t['text'][:30]}'", "tekst raakt het logo (min 24px ruimte)")); break
            else:
                continue
            break
    for lg in page.evaluate("[...document.querySelectorAll('img.logo')].map(e=>{const b=e.getBoundingClientRect();return [b.width,b.height]})"):
        if lg[0] < 200 and lg[1] < 70 or lg[1] < 36:
            issues.append(("WAARSCHUWING", name, f"logo is klein ({lg[0]:.0f}x{lg[1]:.0f}px); minstens ~200px breed of 70px hoog"))
    # lege banden: aaneengesloten rijen zonder enige variatie (geen foto, geen tekst)
    small = Image.open(shot).convert("L").resize((108, 192))
    run = best = 0; start = bstart = 0
    for y in range(192):
        row = [small.getpixel((x, y)) for x in range(108)]
        flat = max(row) - min(row) < 6
        if flat:
            if run == 0: start = y
            run += 1
            if run > best: best, bstart = run, start
        else:
            run = 0
    if best * 10 >= 300:
        lvl = "FOUT" if best * 10 >= 450 else "WAARSCHUWING"
        issues.append((lvl, name, f"leeg vlak van {best * 10}px hoog (vanaf y={bstart * 10}); foto groter of tekst verplaatsen"))
    # beelden
    photos = 0
    for im in d["imgs"]:
        if im["nw"] == 0:
            issues.append(("FOUT", name, f"beeld laadt niet: {im['src'][-60:]}")); continue
        if im["w"] * im["h"] > 40000:
            photos += 1
        if im["w"] > 0 and im["fit"] != "contain":
            up = max(im["w"] / im["nw"], im["h"] / im["nh"]) if im["fit"] == "cover" else min(im["w"] / im["nw"], im["h"] / im["nh"])
            if up > 1.8:
                issues.append(("FOUT", name, f"beeld {up:.1f}x opgeblazen (wazig): {Path(im['src']).name[:50]}"))
            elif up > 1.3:
                issues.append(("WAARSCHUWING", name, f"beeld {up:.1f}x vergroot, mogelijk zacht: {Path(im['src']).name[:50]}"))
    photos += sum(1 for b in d["bgs"] if b["w"] * b["h"] > 40000)
    if photos == 0:
        issues.append(("FOUT", name, "geen echte foto van het merk in de advertentie"))
    if not any("logo" in (im["src"] + im["alt"] + im["cls"]).lower() for im in d["imgs"]) and not page.query_selector("[class*=logo],[id*=logo]"):
        issues.append(("WAARSCHUWING", name, "geen logo gevonden (img/class met 'logo')"))
    text = " ".join(t["text"] for t in texts)
    copy_lint(text, issues, name, True)
    fact_check(text, facts, issues, name)
    d["head"] = head["text"]; d["words"] = allw
    return issues, d, shot


def check_mail(page, f, facts):
    issues = []; name = f.name
    page.goto(f.resolve().as_uri()); page.evaluate("document.fonts.ready"); page.wait_for_timeout(500)
    d = page.evaluate(JS_COLLECT)
    if d["sw"] > 602:
        issues.append(("FOUT", name, f"mail is {d['sw']}px breed; moet 600 zijn (horizontaal scrollen)"))
    if d["H"] < MAIL_MIN_H:
        issues.append(("FOUT", name, f"mail is maar {d['H']}px hoog (min {MAIL_MIN_H}); te kaal, modules toevoegen"))
    mods = page.evaluate("""(() => {
      // modules = blokken van volle breedte (≥ 80% van de mail) en ≥ 40px hoog, niet in elkaar genest
      const all = [...document.body.querySelectorAll('table,section,div,tr,header,footer')].filter(e => {
        const b = e.getBoundingClientRect(); return b.width >= 480 && b.height >= 40; });
      const leaf = all.filter(e => !all.some(o => o !== e && e.contains(o) && o.getBoundingClientRect().height >= 40 &&
        o.getBoundingClientRect().height < e.getBoundingClientRect().height - 4));
      const ys = new Set(leaf.map(e => Math.round(e.getBoundingClientRect().top / 30)));
      return ys.size; })()""")
    if mods < MAIL_MIN_MODULES:
        issues.append(("FOUT", name, f"ongeveer {mods} modules (min {MAIL_MIN_MODULES}): aankondigingsbalk, hero, productgrid, bewijs, tweede fotoblok, USP's, footer"))
    srcs = {im["src"] for im in d["imgs"] if im["nw"] and im["w"] * im["h"] > 9000 and "logo" not in (im["src"] + im["alt"] + im["cls"]).lower()}
    srcs |= {b["src"] for b in d["bgs"] if b["w"] * b["h"] > 9000}
    if len(srcs) < MAIL_MIN_PHOTOS:
        issues.append(("FOUT", name, f"{len(srcs)} verschillende foto's (min {MAIL_MIN_PHOTOS})"))
    for im in d["imgs"]:
        if im["nw"] == 0:
            issues.append(("FOUT", name, f"beeld laadt niet: {im['src'][-60:]}"))
        elif im["w"] and im["fit"] != "contain" and max(im["w"] * 2 / im["nw"], im["h"] * 2 / im["nh"]) > 1.8:
            issues.append(("WAARSCHUWING", name, f"beeld te klein voor 2x-weergave: {Path(im['src']).name[:50]}"))
    texts = d["texts"]
    for t in texts:
        if t["size"] < MIN_MAIL_PX and len(t["text"]) > 3:
            issues.append(("WAARSCHUWING" if t["size"] >= 11 else "FOUT", f"{name} '{t['text'][:40]}'", f"tekst {t['size']:.0f}px (min {MIN_MAIL_PX}px)"))
        if t["clipped"]:
            issues.append(("FOUT", f"{name} '{t['text'][:40]}'", "tekst wordt afgeknipt"))
    for fam in {t["family"] for t in texts if not t["famOk"] or not t["famDeclared"]} | set(d["failedFonts"]):
        issues.append(("FOUT", name, f"lettertype '{fam}' niet geladen"))
    body = [t for t in texts if t["size"] < 20 and t["tag"] not in ("a", "button")]
    words = sum(len(t["text"].split()) for t in body)
    if words > MAIL_MAX_WORDS:
        issues.append(("WAARSCHUWING", name, f"{words} woorden lopende tekst (max ~{MAIL_MAX_WORDS}); het ontwerp moet het werk doen"))
    full = " ".join(t["text"] for t in texts)
    if not re.search(r"afmelden|uitschrijven", full, re.I):
        issues.append(("FOUT", name, "footer mist 'Afmelden' en de regel waarom je de mail krijgt"))
    if not page.query_selector("a"):
        issues.append(("FOUT", name, "geen knop of link"))
    copy_lint(full, issues, name, False)
    fact_check(full, facts, issues, name)
    d["modules"] = mods; d["photos"] = len(srcs); d["words"] = words
    return issues, d


def main(work: Path, klant: bool):
    facts_f = work / "feiten.txt"
    facts = facts_f.read_text(encoding="utf-8") if facts_f.exists() else None
    ads = sorted(work.glob("ad*.html")); mails = sorted(work.glob("mail*.html"))
    report, summary, marked = [], {}, []
    with sync_playwright() as p:
        exe = next((x for x in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser", "/opt/pw-browsers/chromium/chrome-linux/chrome") if Path(x).exists()), None)
        try:
            b = p.chromium.launch(args=["--allow-file-access-from-files"])
        except Exception:
            b = p.chromium.launch(executable_path=exe, args=["--allow-file-access-from-files"])
        ap = b.new_page(viewport={"width": AD_W, "height": AD_H})
        mp = b.new_page(viewport={"width": 600, "height": 900})
        heads = []
        for f in ads:
            iss, d, shot = check_ad(ap, f, facts, klant)
            report += iss; summary[f.name] = {"kop": d.get("head"), "woorden": d.get("words")}
            heads.append(d.get("head", ""))
            marked.append((shot, d, iss))
        for f in mails:
            iss, d = check_mail(mp, f, facts)
            report += iss; summary[f.name] = {"hoogte": d["H"], "modules": d["modules"], "fotos": d["photos"], "woorden": d["words"]}
        b.close()
    # set-niveau: verschillende invalshoeken en lay-outs
    if len(ads) >= 2:
        firsts = [h.split()[0].lower() if h else "" for h in heads]
        if len(set(firsts)) < len(firsts) - 1:
            report.append(("WAARSCHUWING", "set", "koppen beginnen vaak met hetzelfde woord; maak de invalshoeken verschillender"))
<<<<<<< HEAD
=======
    if ads and len(ads) != 6:
        report.append(("WAARSCHUWING", "set", f"{len(ads)} advertenties; de standaard is 6 (2 TOF, 2 MOF, 2 BOF, Issey 23-12-2026)"))
>>>>>>> origin/main
    if len(mails) == 1:
        report.append(("FOUT", "set", "maar één nieuwsbrief; er horen er twee van verschillend type"))
    # overzichtsbeeld met kaders
    tiles = []
    for shot, d, iss in marked:
        im = Image.open(shot).convert("RGB"); dr = ImageDraw.Draw(im)
        bad = {s for lvl, w, s in iss if lvl == "FOUT"}
        for t in d["texts"]:
            if any(t["text"][:40] in w for lvl, w, s in iss if lvl == "FOUT"):
                x0 = min(r[0] for r in t["rects"]); y0 = min(r[1] for r in t["rects"]); x1 = max(r[2] for r in t["rects"]); y1 = max(r[3] for r in t["rects"])
                dr.rectangle([x0 - 6, y0 - 6, x1 + 6, y1 + 6], outline=(230, 0, 0), width=8)
        dr.rectangle([0, 0, AD_W - 1, SAFE_TOP], outline=(0, 120, 255), width=3)
        dr.rectangle([0, AD_H - SAFE_BOTTOM, AD_W - 1, AD_H - 1], outline=(0, 120, 255), width=3)
        tiles.append(im.resize((432, 768))); shot.unlink()
    if tiles:
        sheet = Image.new("RGB", (len(tiles) * 444, 780), "white")
        for k, t in enumerate(tiles):
            sheet.paste(t, (k * 444 + 6, 6))
        sheet.save(work / "_qc.jpg", quality=82)
    fouten = [r for r in report if r[0] == "FOUT"]; warn = [r for r in report if r[0] == "WAARSCHUWING"]
    lines = [f"# Kwaliteitscontrole {work.name}", "", f"**{'AFGEKEURD' if fouten else 'DOOR'}**: {len(fouten)} fouten, {len(warn)} waarschuwingen.", ""]
    for lvl in ("FOUT", "WAARSCHUWING", "INFO"):
        rows = [r for r in report if r[0] == lvl]
        if rows:
            lines += [f"## {lvl}", ""] + [f"- {w}: {s}" for _, w, s in rows] + [""]
    lines += ["## Samenvatting", "", "```", json.dumps(summary, ensure_ascii=False, indent=1), "```"]
    (work / "_qc.md").write_text("\n".join(lines), encoding="utf-8")
    (work / "_qc.json").write_text(json.dumps({"door": not fouten, "issues": report, "samenvatting": summary}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(lines[:3 + min(len(report), 60) + 6]))
    return 1 if fouten else 0


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sys.exit(main(Path(args[0]), "--klant" in sys.argv))
