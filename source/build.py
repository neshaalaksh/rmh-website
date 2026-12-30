#!/usr/bin/env python3
"""Builds the RMH website. Run: python3 build.py   Output: ../site   (needs only Python 3)"""
import datetime, hashlib, html, json, re, shutil
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).parent
OUT = HERE.parent
load = lambda n: json.loads((HERE / "data" / n).read_text("utf-8"))
SITE, CATS, NEEDS, STARTS, PRODUCTS = load("site.json"), load("categories.json"), load("needs.json"), load("starts.json"), load("products.json")
e = lambda s: html.escape(str(s))
TEL, SHOWN = "tel:+91" + SITE["phone"], SITE["phone_shown"]
MAP = e(SITE["map_link"])
PHOTO = {p["image"] for p in PRODUCTS.values() if p["category"] == "industrial-engines"}
for h, p in PRODUCTS.items():
    assert p["category"] in CATS and p["group"] in CATS[p["category"]]["groups"], f"{h}: unknown category or group"
    assert set(p["jobs"]) <= set(NEEDS), f"{h}: unknown job"
MAIL = f'<a href="mailto:{e(SITE["email"])}">{e(SITE["email"])}</a>' if SITE["email"] else ""
if not MAIL:
    print("REMINDER: no email in data/site.json, so the site shows none.")

_size = {}
def dims(name):
    """Width and height from a WebP header, so pages do not jump while loading."""
    if name not in _size:
        b = (HERE / "static/img" / name).read_bytes()[:40]
        if b[12:16] == b"VP8 ":
            wh = int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF
        elif b[12:16] == b"VP8L":
            n = int.from_bytes(b[21:25], "little"); wh = (n & 0x3FFF) + 1, (n >> 14 & 0x3FFF) + 1
        else:
            wh = int.from_bytes(b[24:27], "little") + 1, int.from_bytes(b[27:30], "little") + 1
        _size[name] = wh
    return _size[name]

def img(root, name, alt="", eager=False):
    w, h = dims(name)
    return f'<img src="{root}img/{name}" alt="{e(alt)}" width="{w}" height="{h}"{"" if eager else " loading=lazy"}>'

def pic(root, name, alt="", eager=False):
    """Product photo on its tile. Photos with their own backdrop fill the tile; cutouts stand on it."""
    return f'<span class="pic{" full" if name in PHOTO else ""}">{img(root, name, alt, eager)}</span>'

def fit(name):
    """Give every cutout the same visual size on its square tile, whatever its shape."""
    w, h = dims(name)
    ww, hh = (.40 * w / h) ** .5, (.40 * h / w) ** .5
    k = min(1, .84 / ww, .76 / hh)
    return f"width:{ww * k * 100:.1f}%;height:{hh * k * 100:.1f}%"

def stand(name):
    """Home page picture: the cutout stands on its tile at an even size. A few products have a separate cutout for this page."""
    name = {"submersible-pumps.webp": "home-submersibles.webp", "agro-engine-323-es.webp": "home-eicher.webp"}.get(name, name)
    return f'<span class="stand">{img("", name).replace("<img", f'<img style="{fit(name)}"', 1)}</span>'

WA_ICON = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></svg>'

def whatsapp(product=""):
    if not SITE["whatsapp"]: return ""
    text = "?text=" + quote(f"Hello, I would like to know more about: {product}") if product else ""
    return f'<a class="btn wa" href="https://wa.me/91{SITE["whatsapp"]}{text}" target="_blank" rel="noopener">{WA_ICON}WhatsApp us</a>'

def page(path, title, desc, body, image=None, ld=None, cls=""):
    root = "../" * path.count("/")
    url = SITE["domain"] + "/" + ("" if path == "index.html" else path[:-5])
    here = lambda p: ' aria-current="page"' if path == p else ""
    within = ' class="in"' if path.startswith("products/") or path[6:-5] in CATS else ""
    drop = "".join(f'<a href="{root}pages/{s}.html"{here(f"pages/{s}.html")}>{c["title"]}</a>' for s, c in CATS.items())
    nav = (f'<a href="{root}index.html"{here("index.html")}>Home</a>'
           f'<div class="has"><a href="{root}pages/products.html"{here("pages/products.html")}{within}>Products</a><div class="drop">{drop}</div></div>'
           f'<a href="{root}pages/about.html"{here("pages/about.html")}>About</a>'
           f'<a href="{root}pages/contact.html"{here("pages/contact.html")}>Contact</a>')
    og = f'<meta property="og:image" content="{SITE["domain"]}/img/{image}">\n' if image else ""
    ld = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script>\n' if ld else ""
    out = f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:site_name" content="{e(SITE['name'])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
{og}<meta name="theme-color" content="#40372f">
<link rel="icon" href="{root}img/favicon.png">
<link rel="preload" href="{root}fonts/hanken.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}styles.css">
{ld}</head>
<body{f' class="{cls}"' if cls else ""} data-root="{root}">
<a class="skip" href="#main">Skip to content</a>
<header class="top">
<a class="logo" href="{root}index.html">{img(root, "logo.webp", "RMH, since 1942: home", True)}</a>
<nav id="menu" aria-label="Main">{nav}</nav>
<div class="find" role="search"><label class="vh" for="find">Search products</label><input id="find" type="search" placeholder="Search a model" autocomplete="off"><div class="hits" hidden></div></div>
<button class="menu" type="button" aria-expanded="false" aria-controls="menu">Menu</button>
</header>
<main id="main">
{body}
</main>
<footer><div><p>{e(SITE['name'])}<br>{"<br>".join(map(e, SITE['address']))}</p><p><a href="{MAP}" target="_blank" rel="noopener">Directions</a></p></div>
<div>{"".join(f'<a href="{root}pages/{s}.html">{c["title"]}</a>' for s, c in CATS.items())}</div>
<div><a href="{TEL}">{SHOWN}</a>{MAIL}<a href="{root}pages/contact.html">Contact us</a></div>
<p class="copy">© <span data-year>2026</span> {e(SITE['name'])}. GST number {SITE["gstin"]}. Brand names and logos belong to their owners.</p></footer>
<script src="{root}search.js" defer></script>
<script src="{root}site.js" defer></script>
</body>
</html>
"""
    f = OUT / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(out, "utf-8")

def card(root, h, level="h3"):
    p = PRODUCTS[h]
    words = " ".join([p["name"], p["type"], p["brand"], p["group"], p.get("old") or "", " ".join(p["uses"]), *(f'{r["size"]} {r["model"]}' for g in GENSETS.get(h, []) for r in g["rows"])]).lower()
    hp = f' data-hp="{p["hp"][0]:g},{p["hp"][1]:g}"' if p["hp"] else ""
    return (f'<a class="card" href="{root}products/{h}.html" data-cat="{p["category"]}" data-brand="{p["brand"]}" data-jobs="{" ".join(p["jobs"])}"{hp} data-words="{e(words)}">'
            f'{pic(root, p["image"])}<{level}>{e(p["name"])}</{level}><p>{e(p["type"])}</p></a>')

def ready(c):
    return f'<aside><h2>Before you ask us</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in c["ask"])}</ul></aside>'

slug = lambda s: re.sub(r"[^a-z]+", "-", s.lower()).strip("-")
STORE = {"@context": "https://schema.org", "@type": "Store", "name": SITE["name"], "url": SITE["domain"], "telephone": "+91" + SITE["phone"], "email": SITE["email"], "vatID": SITE["gstin"], "foundingDate": "1942", "openingHours": SITE["hours_schema"],
         "address": {"@type": "PostalAddress", "streetAddress": SITE["address"][0], "addressLocality": "Tiruchirappalli", "addressRegion": "Tamil Nadu", "postalCode": "620002", "addressCountry": "IN"}}

# Our standard terms for Kirloskar stationary sets, 7.5 to 750 kVA. They do not cover portable sets, or other brands
TERMS = [("24 months", "Warranty on the engine and alternator, or 5,000 running hours, whichever comes first."),
         ("5 years", "Kirloskar's 5C warranty on five critical components, with regular authorised service. Conditions apply."),
         ("1 to 2 weeks", "Usual delivery after your order and advance. We confirm the date when you order."),
         ("CPCB IV+", "Built to meet the CPCB IV+ emission norms for generators.")]
terms_list = '<ul class="facts">' + "".join(f"<li><b>{t}</b><p>{d}</p></li>" for t, d in TERMS) + '</ul><p class="fine">For Kirloskar stationary generators from 7.5 to 750 kVA. Once the set is installed, a service engineer comes to start it up and check it.</p>'

# The Kirloskar certificate covers generators only.
LAPSED = datetime.date.today().isoformat() > SITE["certificate_until"]
if LAPSED:
    print("REMINDER: the Kirloskar certificate has expired and is left out. Add the new picture and date (certificate_until in data/site.json).")
def certificate(root):
    if LAPSED: return f'<section class="sec"><h2>Buying a Kirloskar generator</h2>{terms_list}</section>'
    until = datetime.date.fromisoformat(SITE["certificate_until"])
    return f"""<section class="sec"><div class="cert"><figure>{img(root, "kirloskar-certificate.webp", "Kirloskar Powergen certificate naming R. M. H. Corporation Agencies as an Authorized Sales Dealer")}</figure>
<div><h2>Certified by Kirloskar for generators</h2><p>Kirloskar Oil Engines names us as its Authorized Sales Dealer for generators from 2.8 kW to 1500 kVA. The certificate is valid up to {until.day} {until:%B %Y}.</p>{'<a class="more" href="pages/diesel-generators.html">See Kirloskar generators</a>' if not root else ""}</div></div>{terms_list}</section>"""

NOTE = "<p class=\"note\">Manufacturer's figures, which can change without notice. We will confirm them before you order.</p>"
# Every Kirloskar generator size, from the maker's catalogues (data/gensets.json)
GENSETS = json.loads((HERE / "data/gensets.json").read_text("utf-8"))
def sizes(h):
    if h not in GENSETS: return ""
    small = "fuel" in GENSETS[h][0]["rows"][0]
    cols = [("model", "Model"), *([] if small else [("phase", "Supply")]), ("engine", "Engine"), ("tank", "Fuel tank"), *([("fuel", "Fuel used an hour")] if small else []), ("weight", "Weight"), ("dims", "Length x width x height")]
    def cell(k, r):
        v = r[k]
        if k == "tank": return f"{v} litres"
        if k == "weight": return f"{int(v):,} kg"
        if k == "dims": return f"{v} mm"
        if k == "fuel": return f"{v[0]} litres at full load<br>{v[2]} litre{'' if v[2] == '1' else 's'} at half load"
        return e(v)
    kw = lambda r: f"<small>{e(r['kw'])} kW</small>" if "kw" in r else ""
    out = ""
    for g in GENSETS[h]:
        rows = "".join(f'<tr><th scope="row">{e(r["size"])}{kw(r)}</th>' + "".join(f'<td data-k="{t}">{cell(k, r)}</td>' for k, t in cols) + "</tr>" for r in g["rows"])
        table = f'<table><thead><tr><th scope="col">Size</th>{"".join(f"<th scope=col>{t}</th>" for _, t in cols)}</tr></thead><tbody>{rows}</tbody></table>'
        out += f'<details open><summary><h3>{g["title"]}</h3></summary>{table}</details>' if g["title"] else table
    note = "Weights are approximate." if small else "Weights are approximate, with canopy, oil and coolant but without fuel. Sizes are prime ratings." + (" The compact 250 kVA set has no overload capacity, and overload on the 35 and 45 kVA sets is limited." if h == "water-cooled-genset" else "")
    return f'<section class="sizes"><h2>Every size, in detail</h2>{out}<p class="note">{note} From Kirloskar\'s catalogues, which can change. We will confirm the figures before you order.</p></section>'

# ---------- Home ----------
# Order: who we are, the brands, why choose us, reviews, every range with its groups, common jobs with a first choice, how buying works, then the shop.
MAKERS = [("Kirloskar", "Pumps, diesel engines, generators and K-Oil, for farms, buildings and factories."),
          ("Honda", "Light, quiet petrol machines you can carry, for homes, shops and small farms."),
          ("Eicher", "Air-cooled diesel engines from 12 to 32 HP, for long hours in high heat.")]
def tile(s, c):
    n = sum(p["category"] == s for p in PRODUCTS.values())
    groups = "".join(f'<li><a href="pages/{s}.html#{slug(g)}">{g}</a></li>' for g in c["groups"]) if len(c["groups"]) > 1 else f'<li>{HOME_LINE[s]}</li>'
    return f'<li><a class="face" href="pages/{s}.html">{stand(HOME_PICTURE.get(s, c["image"]))}<h3>{c["title"]}</h3></a><ul>{groups}</ul></li>'
HOME_PICTURE = {"honda-products": "fj500.webp"}  # the quiet generator already appears under common jobs
HOME_LINE = {"industrial-engines": "Air-cooled diesel, 12 to 32 HP", "diesel-generators": "Portable and stationary, 3 kW to 750 kVA", "oil": "Engine, gear, axle and hydraulic oils"}
ranges = "".join(tile(s, c) for s, c in CATS.items())
starts = "".join(f'<li><a href="products/{h}.html">{stand(PRODUCTS[h]["image"])}<span><h3>{t}</h3><p>{d}</p><b>{"Honda " if PRODUCTS[h]["brand"] == "Honda" else ""}{e(PRODUCTS[h]["name"])}</b></span></a></li>' for t, h, d in STARTS)
ICON = lambda d: f'<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
WHY = [('<path d="M12 3l7.5 2.8v5.4c0 4.6-3 7.9-7.5 9.8-4.5-1.9-7.5-5.2-7.5-9.8V5.8z"/><path d="M8.7 12l2.3 2.3 4.4-4.6"/>', "Authorised dealer", "Buy Kirloskar, Honda and Eicher from their authorised dealer in Tiruchirappalli."),
       ('<path d="M4 10v10h16V10M3 9.5L5 4h14l2 5.5a3 3 0 0 1-6 0 3 3 0 0 1-6 0 3 3 0 0 1-6 0zM10 20v-5h4v5"/>', "In business since 1942", "More than 80 years of supplying farms, homes, builders, factories and other dealers."),
       ('<path d="M12 3l8 4.3v9.4L12 21l-8-4.3V7.300zM4 7.300l8 4.4 8-4.400M12 11.700V21M8 5.200l8 4.3"/>', "Genuine machines", "Every machine comes through its manufacturer, built to their approved specifications."),
       ('<path d="M14.5 6.500a4.5 4.5 0 0 1 5.6-1.100L17 8.500l.6 2 2 .6 3-3a4.5 4.5 0 0 1-6.2 5.500L8.5 21a2.1 2.1 0 0 1-3-3l7.6-7.700a4.5 4.5 0 0 1 1.4-3.800z" transform="translate(-1.5)"/>', "Help after you buy", "Come back to us for service, paperwork or any technical question.")]
why = "".join(f'<li><i>{ICON(d)}</i><h3>{t}</h3><p>{x}</p></li>' for d, t, x in WHY)
# Google reviews: only real ones, copied word for word. Update the rating and count in data/reviews.json now and then.
REV = json.loads((HERE / "data/reviews.json").read_text("utf-8"))
STAR = '<path d="M{x} 1.5l3.1 6.300 6.900 1-5 4.900 1.200 6.900-6.200-3.300-6.200 3.300 1.200-6.900-5-4.900 6.900-1z"/>'
stars = "".join(STAR.format(x=12 + 26 * i) for i in range(5))
quotes = "".join(f'<blockquote><p>“{e(q["text"])}”</p><cite>{e(q["name"])}, on Google</cite></blockquote>' for q in REV["quotes"])
reviews = f"""<section class="sec"><div class="said"><div class="score"><h2>What our customers say</h2><p><b>{REV["rating"]}</b><span><svg viewBox="0 0 128 22" width="128" height="22" aria-hidden="true"><defs><clipPath id="lit"><rect width="{128 * REV["rating"] / 5:.1f}" height="22"/></clipPath></defs><g fill="#ffffff38">{stars}</g><g fill="#e2b45f" clip-path="url(#lit)">{stars}</g></svg>out of 5, from {REV["count"]} Google reviews</span></p><p class="happy">{REV["happy"]} of those {REV["count"]} give us four or five stars.</p></div>
<div>{quotes}<p class="tags"><span>Mentioned in our reviews</span>{"".join(f"<b>{e(m)}</b>" for m in REV["mentions"])}</p><a class="more" href="{MAP}" target="_blank" rel="noopener">Read all reviews on Google</a></div></div></section>"""
STEPS = [("Tell us the job", "The size of the farm, the depth of the well, or what has to keep running in a power cut."),
         ("We suggest the right model", "You get a machine that fits the work, with its details explained before you decide."),
         ("Delivery, planned with you", "Your order is timed so the machine is there when work starts."),
         ("We stay in touch", "For service, paperwork or a question years later, you know which shop to come to.")]
steps = "".join(f"<li><h3>{t}</h3><p>{d}</p></li>" for t, d in STEPS)
makers = "".join(f'<li>{img("", f"brand-{b.lower()}.webp", b)}<p>{t}</p></li>' for b, t in MAKERS)
page("index.html", "RMH Corporation Agencies | Pumps, engines and generators in Tiruchirappalli",
     "Authorised dealer for Kirloskar, Honda and Eicher in Tiruchirappalli since 1942. Pumps, diesel engines, generators, tillers and engine oil.",
f"""<section class="hero">{img("", "steel.webp", "Close view of a diesel engine", True)}<div><h1>Pumps, engines and generators, since 1942.</h1>
<p>Genuine Kirloskar, Honda and Eicher machines, from their authorised dealer in Tiruchirappalli.</p>
<span class="act"><a class="btn" href="pages/products.html">See all products</a><a class="rated" href="{MAP}" target="_blank" rel="noopener"><svg viewBox="0 0 24 22" width="22" height="20" fill="#e2b45f" aria-hidden="true">{STAR.format(x=12)}</svg><span><b>{REV["rating"]}</b> out of 5 on Google</span></a></span></div></section>
<section class="brands"><p>Authorised dealer for</p><ul>{"".join(f'<li>{img("", f"brand-{b.lower()}.webp", b, True)}</li>' for b, _ in MAKERS)}</ul></section>
<section class="sec"><h2>Why choose us</h2><ul class="why">{why}</ul></section>
{reviews}
{certificate("")}
<section class="sec"><div class="top-line"><h2>What we supply</h2><a class="more" href="pages/products.html">See all products</a></div><ul class="ranges">{ranges}</ul></section>
<section class="sec"><h2>Common jobs, and where to start</h2><ul class="starts">{starts}</ul></section>
<section class="sec"><h2>How buying from us works</h2><ol class="steps">{steps}</ol></section>
<section class="close visit"><div><h2>Not sure which one you need?</h2><p>Tell us the job. We will help you choose.</p><a class="btn" href="pages/contact.html">Ask us</a></div>
<dl><div><dt>Visit the shop</dt><dd>{"<br>".join(map(e, SITE["address"]))}<br><a class="more" href="{MAP}" target="_blank" rel="noopener">Get directions</a></dd></div><div><dt>Open</dt><dd>{"<br>".join(map(e, SITE["hours"]))}</dd></div></dl></section>""", "steel.webp", STORE, "home")

# ---------- All products ----------
R = "../"
opt = lambda pairs: "".join(f'<option value="{v}">{t}</option>' for v, t in pairs)
page("pages/products.html", f"All products | {SITE['name']}", f"Pumps, engines, generators, tillers, brush cutters and oils from {SITE['name']}, Tiruchirappalli.",
f"""<section class="shop"><h1>All products</h1>
<form class="filters" role="search"><div><label for="s-text">Search</label><input id="s-text" type="search" placeholder="Model, brand or use" autocomplete="off"></div>
<div><label for="s-job">Job</label><select id="s-job"><option value="">Any job</option>{opt((j, n[0]) for j, n in NEEDS.items())}</select></div>
<div><label for="s-cat">Range</label><select id="s-cat"><option value="">All ranges</option>{opt((s, c["title"]) for s, c in CATS.items())}</select></div>
<div><label for="s-brand">Brand</label><select id="s-brand"><option value="">All brands</option>{opt((b, b) for b in ["Kirloskar", "Honda", "Eicher"])}</select></div>
<div><label for="s-hp">Engine or motor power</label><select id="s-hp"><option value="">Any power</option>{opt([("0,2", "Up to 2 HP"), ("2,5", "2 to 5 HP"), ("5,10", "5 to 10 HP"), ("10,20", "10 to 20 HP"), ("20,999", "20 HP and above")])}</select></div></form>
<p class="status"><span role="status"></span><button type="button" id="s-clear" hidden>Clear filters</button></p>
<div class="grid">{"".join(card(R, h, "h2") for s in CATS for g in CATS[s]["groups"] for h, p in PRODUCTS.items() if p["group"] == g and p["category"] == s)}</div>
<div class="empty" hidden><h2>Nothing matches those filters</h2><p>We may still be able to get it.</p><a class="more" href="contact.html">Tell us what you need</a></div></section>""")

# ---------- Ranges ----------
def big(name, alt=""):
    """The large picture at the top of a range or product page. Old small photos are not blown up."""
    w, h = dims(name)
    return f'<div class="stage{" full" if name in PHOTO else ""}">{img(R, name, alt, True)}</div>'

for s, c in CATS.items():
    many = len(c["groups"]) > 1
    jump = '<nav class="jump" aria-label="In this range">' + "".join(f'<a href="#{slug(g)}">{g}</a>' for g in c["groups"]) + "</nav>" if many else ""
    groups = "".join(f'<section class="group" id="{slug(g)}"><h2{"" if many else " class=vh"}>{g}</h2><div class="grid">' + "".join(card(R, h) for h, p in PRODUCTS.items() if p["category"] == s and p["group"] == g) + "</div></section>" for g in c["groups"])
    terms = "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in c["terms"])
    also = f'<p class="also">{e(c["also"])}</p>' if c.get("also") else ""
    if s == "diesel-generators":
        also = '<p class="also">Need something small and quiet? See the <a href="honda-products.html#honda-generators">Honda petrol generators</a>, from 750 VA to 5.5 kVA.</p><p class="also">Need a bigger set? We are authorised for Kirloskar generators up to 1500 kVA. <a href="contact.html">Tell us your load</a>.</p>'
    page(f"pages/{s}.html", f"{c['title']} | {SITE['name']}", f"{c['intro']}",
f"""<section class="head"><div><h1>{c["title"]}</h1><p class="lead">{e(c["intro"])}</p>{jump}</div>{big(c["image"])}</section>
{groups}{also}{certificate(R) if s == "diesel-generators" else ""}
<section class="spec"><div><h2>Words worth knowing</h2><dl class="words">{terms}</dl></div>{ready(c)}</section>""", c["image"], cls="page")

# ---------- Product pages ----------
for h, p in PRODUCTS.items():
    c, s = CATS[p["category"]], p["category"]
    key = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in p["key"])
    tables = "".join((f"<h3>{e(g)}</h3>" if len(p["specs"]) > 1 else "") + "<table><tbody>" + "".join(f'<tr><th scope="row">{e(k)}</th><td>{e(v)}</td></tr>' for k, v in rows) + "</tbody></table>" for g, rows in p["specs"] if rows)
    li = lambda t, xs: f'<section><h2>{t}</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in xs)}</ul></section>' if xs else ""
    side = li("Where it is used", p["uses"]) + li("Features", p["features"])
    others = [x for x, q in PRODUCTS.items() if q["group"] == p["group"] and x != h]
    i = list(PRODUCTS).index(h)
    others = sorted(others, key=lambda x: abs(list(PRODUCTS).index(x) - i))[:4]
    more = f'<section class="group"><h2>Compare with</h2><div class="grid">{"".join(card(R, x) for x in others)}</div></section>' if others else ""
    page(f"products/{h}.html", f"{p['name']} | {p['brand']} | {SITE['name']}", p["description"],
f"""<section class="ph1">{big(p["image"], p["name"])}
<div><nav class="crumbs" aria-label="Breadcrumb"><a href="{R}pages/{s}.html">{c["title"]}</a></nav><h1>{e(p["name"])}</h1><p class="k">{p["brand"]}. {e(p["type"])}.</p><p class="lead">{e(p["description"])}</p>
<div class="row"><a class="btn" href="{R}pages/contact.html">Ask about this</a>{whatsapp(p["name"])}</div></div></section>
<dl class="bar">{key}</dl>
{sizes(h)}
<section class="spec"><div><h2>Specifications</h2>{tables}{"" if h in GENSETS else NOTE}</div><div class="side">{side}{ready(c)}</div></section>
{f'<section class="group"><h2>What comes with it</h2>{terms_list}</section>' if h in ("air-cooled-genset", "water-cooled-genset") else ""}{more}""", p["image"], cls="page product", ld=
        {"@context": "https://schema.org", "@type": "Product", "name": p["name"], "brand": {"@type": "Brand", "name": p["brand"]}, "description": p["description"], "image": f'{SITE["domain"]}/img/{p["image"]}', "url": f'{SITE["domain"]}/products/{h}'})

# ---------- About ----------
page("pages/about.html", f"About | {SITE['name']}", "Supplying Tiruchirappalli's farms, homes, builders and factories since 1942. Authorised dealer for Kirloskar, Honda and Eicher.",
f"""<section class="story"><h1>Supplying Tiruchirappalli since 1942</h1>
<p class="lead">{e(SITE["name"])} sells pumps, engines, generators, farm machines and engine oil to farmers, homes, builders, factories and other dealers.</p>{img(R, "steel.webp", "Close view of a diesel engine", True)}</section>
<section class="sec"><h2>An authorised dealer for every brand we carry</h2><ul class="makers">{makers.replace('src="img/', 'src="../img/')}</ul></section>
<section class="sec"><h2>What you can expect from us</h2><dl class="words expect"><div><dt>Genuine equipment</dt><dd>Sourced through the manufacturers, to their approved specifications.</dd></div>
<div><dt>Planned delivery</dt><dd>Each order is coordinated so the machine is there when work starts.</dd></div><div><dt>Help after the sale</dt><dd>We follow through on service, paperwork and technical questions.</dd></div></dl></section>
<section class="close"><h2>Visit the shop</h2><p>{", ".join(map(e, SITE["address"]))}</p><a class="btn" href="{MAP}" target="_blank" rel="noopener">Get directions</a></section>""", "steel.webp", cls="page")

# ---------- Contact, not found ----------
page("pages/contact.html", f"Contact | {SITE['name']}", f"Call {SHOWN} or visit {', '.join(SITE['address'])}.",
f"""<section class="reach"><div><h1>Tell us the job. We will help you choose.</h1><p class="lead">Call, message or come to the shop. Say what you need it for, and the model if you know it.</p>{whatsapp()}</div>
<dl><div><dt>Phone</dt><dd><a href="{TEL}">{SHOWN}</a><br><a href="tel:+91{SITE["landline"][1:].replace(" ", "")}">{SITE["landline"]}</a></dd></div>{f"<div><dt>Email</dt><dd>{MAIL}</dd></div>" if MAIL else ""}
<div><dt>Shop</dt><dd>{"<br>".join(map(e, SITE["address"]))}<br><a class="more" href="{MAP}" target="_blank" rel="noopener">Get directions</a></dd></div><div><dt>Open</dt><dd>{"<br>".join(map(e, SITE["hours"]))}</dd></div><div><dt>GST number</dt><dd>{SITE["gstin"]}</dd></div></dl></section>""", cls="page")
page("404.html", f"Page not found | {SITE['name']}", "This page could not be found.",
     '<section class="empty"><h1>That page has moved or never existed</h1><p class="lead">Look through all products, or ask us.</p><a class="btn" href="pages/products.html">See all products</a></section>', cls="page")
f = OUT / "404.html"  # served from any address, so its links must start at the top
f.write_text(re.sub(r'(href|src)="(?!/|#|http|tel|mailto)', r'\1="/', f.read_text("utf-8")).replace('data-root=""', 'data-root="/"'), "utf-8")

# ---------- Assets, sitemap, redirects from the old addresses ----------
shutil.copytree(HERE / "static", OUT, dirs_exist_ok=True)
find = [[h, p["name"], f'{p["brand"]}. {p["type"]}', " ".join([p["name"], p["type"], p["brand"], p["group"], p.get("old") or "", " ".join(p["uses"]), *(f'{r["size"]} {r["model"]}' for g in GENSETS.get(h, []) for r in g["rows"])]).lower()] for h, p in PRODUCTS.items()]
(OUT / "search.js").write_text(f"window.RMH_WHATSAPP = '{SITE['whatsapp']}';\n" + "window.RMH_SEARCH = " + json.dumps(find, ensure_ascii=False, separators=(",", ":")) + ";\n", "utf-8")
paths = [""] + [f"pages/{s}" for s in ["products", *CATS, "about", "contact"]] + [f"products/{h}" for h in PRODUCTS]
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f'<url><loc>{SITE["domain"]}/{p}</loc></url>\n' for p in paths) + "</urlset>\n")
(OUT / "robots.txt").write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE["domain"]}/sitemap.xml\n')
(OUT / ".nojekyll").write_text("")
# Addresses the old site used. GitHub Pages has no redirect rules, so each one is a small page that forwards
old = {**{f"collections/{s}": f"/pages/{s}" for s in CATS}, "collections/index": "/pages/products", "collections/all": "/pages/products", "cart": "/pages/contact"}
for path, to in old.items():
    f = OUT / f"{path}.html"
    f.parent.mkdir(exist_ok=True)
    f.write_text(f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{SITE["domain"]}{to}"><meta http-equiv="refresh" content="0;url={to}"><a href="{to}">This page has moved</a></html>\n', "utf-8")
# Longer old addresses, such as /collections/pumps/products/name, are caught on the not found page
f = OUT / "404.html"
go = """<script>
const [a, b, c, d] = location.pathname.split('/').slice(1);
if (a === 'collections') location.replace(c === 'products' && d ? '/products/' + d : '/pages/products');
else if (a === 'pages' && c) location.replace('/pages/' + b);
else if (a === 'blogs') location.replace('/');
</script>
"""
f.write_text(f.read_text("utf-8").replace("</head>", go + "</head>", 1), "utf-8")
# Browsers keep files for ten minutes. Each link carries a mark made from the file's contents, so a changed file is always fetched afresh with its page
def mark(m):
    name = m[2].replace("../", "").lstrip("/")
    return f'{m[1]}="{m[2]}?v={hashlib.sha256((OUT / name).read_bytes()).hexdigest()[:8]}"'
for f in [OUT / "index.html", OUT / "404.html", *(OUT / "pages").glob("*.html"), *(OUT / "products").glob("*.html")]:
    f.write_text(re.sub(r'\b(src|href)="((?:\.\./|/)*(?:styles\.css|site\.js|search\.js|img/[^"?]+))"', mark, f.read_text("utf-8")), "utf-8")
print(f"Built {len(list(OUT.rglob('*.html')))} pages in {OUT}")
