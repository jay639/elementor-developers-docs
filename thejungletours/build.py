#!/usr/bin/env python3
"""Builds the static site into dist/. `python3 build.py --release` refuses placeholders."""
import json, re, shutil, sys, html, pathlib

R = pathlib.Path(__file__).parent
C = json.loads((R / "config.json").read_text())
OUT = R / "dist"
# photos: src/img/<key>.jpg plus an entry in src/img/credits.json
CREDITS_FILE = R / "src/img/credits.json"
PHOTOS = json.loads(CREDITS_FILE.read_text()) if CREDITS_FILE.exists() else {}

# slug, short name, full name, state, summary, facts
PARKS = [
 ("tadoba", "Tadoba", "Tadoba Andhari Tiger Reserve", "Maharashtra",
  "Maharashtra's oldest national park and one of the best known places in India to look for tigers.",
  [("Areas / gates", "Core: Moharli, Kolara, Navegaon, Khutwanda, Pangdi, Zari. Several buffer gates, including Agarzari, Devada and Junona."),
   ("Weekly closure", "Core gates: Tuesday. Buffer gates: Wednesday."),
   ("Season", "Core: usually 1 October to 30 June. Some buffer gates run in the monsoon, weather permitting."),
   ("Getting there", "Nagpur airport, roughly 140 km. Chandrapur is the nearest large railway town."),
   ("Wildlife", "Tiger, leopard, sloth bear, wild dog, gaur, sambar, marsh crocodile.")]),
 ("pench", "Pench", "Pench Tiger Reserve", "Madhya Pradesh & Maharashtra",
  "Teak forest and river country shared by two states, with an easy drive from Nagpur.",
  [("Areas / gates", "Madhya Pradesh: Turia, Karmajhiri, Jamtara and others. Maharashtra: Sillari, Khursapar, Chorbahuli and others."),
   ("Weekly closure", "Madhya Pradesh: Wednesday afternoon. Maharashtra: depends on the gate."),
   ("Season", "Core areas usually 1 October to 30 June."),
   ("Getting there", "Nagpur airport, roughly 100 km."),
   ("Wildlife", "Tiger, leopard, wild dog, gaur, chital, and a rich variety of birds.")]),
 ("kanha", "Kanha", "Kanha Tiger Reserve", "Madhya Pradesh",
  "Open meadows and tall sal forest, home of the hard-ground barasingha.",
  [("Areas / zones", "Kanha, Kisli, Mukki and Sarhi, plus buffer areas."),
   ("Weekly closure", "Wednesday afternoon."),
   ("Season", "Core zones usually 1 October to 30 June."),
   ("Getting there", "Jabalpur airport, roughly 160 to 180 km. Nagpur, roughly 270 km."),
   ("Wildlife", "Tiger, barasingha, leopard, wild dog, gaur, sloth bear.")]),
 ("bandhavgarh", "Bandhavgarh", "Bandhavgarh Tiger Reserve", "Madhya Pradesh",
  "Hills, grassland and an old fort, in a reserve well known for its tigers.",
  [("Areas / zones", "Tala, Magadhi and Khitauli, plus buffer areas."),
   ("Weekly closure", "Wednesday afternoon."),
   ("Season", "Core zones usually 1 October to 30 June."),
   ("Getting there", "Jabalpur airport, roughly 170 to 200 km. Umaria railway station, roughly 35 km."),
   ("Wildlife", "Tiger, leopard, sloth bear, gaur, sambar, many raptors.")]),
 ("nagzira", "Nagzira", "Nagzira (Navegaon-Nagzira Tiger Reserve)", "Maharashtra",
  "A quieter, densely wooded forest for travellers who prefer fewer vehicles.",
  [("Areas / gates", "Pitezari, Chorkhamara and other gates."),
   ("Weekly closure", "Depends on the gate. We confirm it for your date."),
   ("Season", "Usually October to June."),
   ("Getting there", "Nagpur airport, roughly 120 km. Gondia railway station, roughly 50 km."),
   ("Wildlife", "Tiger, leopard, gaur, wild dog, sloth bear, many birds.")]),
 ("karhandla", "Karhandla", "Umred-Karhandla Wildlife Sanctuary", "Maharashtra",
  "A compact sanctuary near Nagpur that suits a day trip or a weekend.",
  [("Areas / gates", "Karhandla, Gothangaon and Pauni."),
   ("Weekly closure", "Depends on the gate. We confirm it for your date."),
   ("Season", "Usually October to June."),
   ("Getting there", "Nagpur airport, roughly 70 km."),
   ("Wildlife", "Tiger, leopard, gaur, wild dog, sambar, chital.")]),
]
PORTALS = ('<a href="https://safaribooking.mahaforest.gov.in/" rel="noopener">Maharashtra Forest Department</a>',
           '<a href="https://forest.mponline.gov.in/" rel="noopener">MP Online (Madhya Pradesh Forest)</a>')
B = html.escape(C["brand"])
with open(R / "src/img/logo.png", "rb") as _f:  # PNG header holds width and height
    _w, _h = (int.from_bytes(x, "big") for x in (lambda d: (d[16:20], d[20:24]))(_f.read(24)))
LOGO_H, LOGO_W = 64, round(64 * _w / _h)
TEL = "tel:" + C["phone"].replace(" ", "")
WA = f'https://wa.me/{C["whatsapp"]}?text=Hello%2C%20I%20want%20to%20enquire%20about%20a%20jungle%20safari'
DISCLOSURE = (f"{B} is a private safari booking and travel assistance service. We are <strong>not a government website</strong> "
              "and are not affiliated with or authorised by any Forest Department.")

def art(i):
    sky = ["#f6c36b", "#a9d3c0", "#f3d9a0", "#e9a679", "#bcd7a5", "#c6cfe8"][i]
    trees = "".join(f'<path d="M{x} 130V{h+25}M{x} {h}l-22 45h44z"/>' for x, h in zip((20, 68, 125, 250, 305, 360), (52, 30, 66, 58, 24, 46)))
    return (f'<svg class="art" viewBox="0 0 380 130" preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
            f'<rect width="380" height="130" fill="{sky}"/><circle cx="{150+i*18}" cy="48" r="22" fill="#fff6dc"/>'
            f'<path d="M0 100q95-45 190-8t190-12v50H0z" fill="#4f8a58"/><g fill="#173f2a" stroke="#173f2a" stroke-width="4">{trees}</g>'
            f'<path d="M0 118q190-22 380 0v12H0z" fill="#123524"/></svg>')

HEROART = ('<svg viewBox="0 0 1200 150" preserveAspectRatio="none" aria-hidden="true"><path fill="#06180f" d="M0 150V80' +
           "".join(f"l20 -{30+(i*17)%45} 20 {30+(i*17)%45}" for i in range(30)) + 'V150z"/></svg>')

def form(park=""):
    opts = "".join(f'<option{" selected" if n == park else ""}>{n}</option>' for _, n, *_ in PARKS)
    return f'''<form id="enquire" action="/enquire.php" method="post" data-lead>
<h2>Check safari availability</h2>
<div><label for="park">Park</label><select id="park" name="park"><option value="">Choose a park</option>{opts}</select></div>
<div class="two"><div><label for="date">Safari date</label><input id="date" name="date" type="date"></div>
<div><label for="people">Travellers</label><input id="people" name="people" type="number" min="1" max="60" inputmode="numeric" placeholder="2"></div></div>
<div><label for="name">Your name</label><input id="name" name="name" required autocomplete="name"></div>
<div><label for="phone">Mobile / WhatsApp number</label><input id="phone" name="phone" type="tel" required autocomplete="tel" pattern="\\+?[0-9 \\(\\)\\-]{{10,18}}"></div>
<div class="hp" aria-hidden="true"><input name="website" tabindex="-1" autocomplete="off"></div>
<label class="consent small"><input type="checkbox" name="taxi_resort" value="yes"><span>Also interested in booking a taxi and resort</span></label>
<button class="btn" type="submit">Get my safari quote</button>
</form>'''

def hero(h1, sub, park="", photo="hero"):
    if photo in PHOTOS:
        cls, back = "hero has-photo", f'<img class="bg" src="/img/{photo}.jpg" alt="" fetchpriority="high">'
    else:
        cls, back = "hero", HEROART
    return f'''<div class="{cls}">{back}<div class="wrap"><div><h1>{h1}</h1><p>{sub}</p>
<ul class="ticks"><li>Help choosing the park, gate and date</li><li>Permit booking assistance, subject to availability</li>
<li>Resort booking and taxi from Nagpur</li></ul>
<a class="btn alt" href="{WA}">Chat on WhatsApp</a></div>{form(park)}</div></div>'''

def picture(key, i, alt):
    if key not in PHOTOS:
        return art(i)
    return f'<img class="art photo" src="/img/{key}.jpg" alt="{html.escape(PHOTOS[key].get("alt", alt))}" loading="lazy" width="800" height="500">'

def home_hero():
    return f'''<div class="banner"><img src="/img/home.jpg" alt="{PHOTOS["home"]["alt"]}" fetchpriority="high" width="1672" height="941">
<div class="wrap"><div class="head"><h1>Plan your jungle safari in Central India</h1><p>Booking assistance for Tadoba, Pench, Kanha, Bandhavgarh, Nagzira and Karhandla.</p></div></div></div>
<div class="wrap bookbar">{form()}<ul class="ticks"><li>Help choosing gate and date</li><li>Permit assistance, subject to availability</li><li>Resort booking and taxi from Nagpur</li></ul></div>'''

def slider():
    keys = ["card-bandhavgarh", "peacock", "elephant", "chital", "card-pench", "kangaroo", "card-kanha", "card-karhandla", "card-nagzira"]
    slides = "".join(f'<figure><img src="/img/{k}.jpg" alt="{PHOTOS[k]["alt"]}" loading="lazy" width="800" height="533"></figure>' for k in keys)
    return ('<section class="tint"><div class="wrap"><h2>Wildlife moments</h2><p class="small">A look at wildlife from India and beyond. Not all of these animals live in the parks we serve.</p>'
            f'<div class="slider"><div class="track" tabindex="0">{slides}</div><button type="button" class="prev" aria-label="Previous photo">&#8249;</button>'
            '<button type="button" class="next" aria-label="Next photo">&#8250;</button></div></div></section>')

# extra reading for each park page: paragraphs, then highlights
ABOUT = {
 "tadoba": (["Tadoba became Maharashtra's first national park in 1955. Together with the neighbouring Andhari Wildlife Sanctuary it forms the tiger reserve, in Chandrapur district.",
   "The forest is mostly teak and bamboo, with lakes and waterholes such as Tadoba Lake that draw animals in the dry months."],
   [("Good for", "Weekend trips from Nagpur and repeat safaris across core and buffer gates."), ("Best time", "October to March is pleasant. April to June is hot, when animals often stay close to water.")]),
 "pench": (["Pench takes its name from the Pench River, which runs through the reserve. The forest spreads across Seoni and Chhindwara in Madhya Pradesh and Nagpur district in Maharashtra.",
   "These hills are widely linked with the setting of Rudyard Kipling's The Jungle Book."],
   [("Good for", "Families and short breaks, thanks to the short drive from Nagpur."), ("Best time", "October to March for comfortable weather and birdlife. April to June for drier, more open forest.")]),
 "kanha": (["Kanha was declared a national park in 1955 and was among the first Project Tiger reserves in 1973. It lies in Mandla and Balaghat districts.",
   "Its wide meadows and sal forest are known for the recovery of the hard-ground barasingha, which was once close to disappearing."],
   [("Good for", "Travellers who want scenery and variety, ideally over two or three days."), ("Best time", "Winter mornings are misty and cold, so carry warm layers. Summer is hot with clearer views.")]),
 "bandhavgarh": (["Bandhavgarh, in Umaria district, became a national park in 1968 and a tiger reserve in 1993.",
   "The old Bandhavgarh Fort rises above the forest, and the reserve has ancient rock-cut remains, including a large reclining Vishnu known as Shesh Shaiya."],
   [("Good for", "Wildlife photographers and travellers planning several safaris."), ("Best time", "October to March is comfortable. April to June is hot, with more activity around waterholes.")]),
 "nagzira": (["Nagzira lies in Gondia and Bhandara districts and was notified as a wildlife sanctuary in 1970. It is now part of the Navegaon-Nagzira Tiger Reserve.",
   "Hilly, thickly wooded country with a lake at its heart makes it a calm place for a slower safari."],
   [("Good for", "Nature lovers who enjoy birds, birdwatching and quieter tracks."), ("Best time", "October to February for birds and cool weather. Summer for activity near water.")]),
 "karhandla": (["Umred-Karhandla is a sanctuary in Nagpur and Bhandara districts, close to the Wainganga River.",
   "It forms part of the forest corridor that links wildlife populations between nearby reserves, including Tadoba."],
   [("Good for", "A day safari or an overnight stay from Nagpur."), ("Best time", "October to June, with cooler weather up to February.")]),
}

def about_park(slug, n):
    paras, points = ABOUT[slug]
    return (f'<section class="tint"><div class="wrap prose"><h2>About {n}</h2>' + "".join(f"<p>{p}</p>" for p in paras)
            + "".join(f"<h3>{h}</h3><p>{t}</p>" for h, t in points) + "</div></section>")

def services(park=None):
    stay = f"We book resorts near {park}" if park else "We book resorts near all six parks"
    trip = f"Taxi service from Nagpur to {park}" if park else "Taxi service from Nagpur to all national parks"
    dist = "" if park else "<p class=\"dist\">Tadoba &middot; Pench &middot; Kanha &middot; Bandhavgarh &middot; Nagzira &middot; Karhandla</p>"
    return (f'<section class="services"><div class="wrap"><h2>Stay and travel, sorted from Nagpur</h2><div class="grid">'
            f'<div class="card"><div class="in">{icon("bed")}<h3>Resort booking</h3><p>{stay}. Tell us your budget and dates, and we share the options.</p></div></div>'
            f'<div class="card"><div class="in">{icon("car")}<h3>{trip}</h3><p>Travel from Nagpur to the park and back with our taxi service. Ask for your fare with your safari quote.</p>{dist}</div></div>'
            f'</div><p><a class="btn" href="#enquire">Get safari + resort + taxi quote</a></p></div></section>')

def cards():
    return '<div class="grid">' + "".join(
        f'<article class="card">{picture("card-" + slug, i, full)}<div class="in"><h3>{full}</h3><p class="small">{state}</p><p>{s}</p>'
        f'<a class="btn" href="/{slug}-safari.html">{n} safari details</a></div></article>'
        for i, (slug, n, full, state, s, _) in enumerate(PARKS)) + "</div>"

def faq(items):
    return "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in items)

FAQ = [
 (f"Is {B} a government website?", "No. We are a private company that helps you plan and book. You can also book permits yourself on the official portals: " + " and ".join(PORTALS) + "."),
 ("What do I pay you for?", "Our quote lists the permit, vehicle and guide charges and our own service charge separately, so you can see what we add for our help."),
 ("Is my booking confirmed when I send the form?", "No. The form is an enquiry. A booking is confirmed only after you accept the quote, pay, and we share the permit issued by the Forest Department."),
 ("Will I definitely see a tiger?", "No one can promise that. These are wild animals in a natural forest, and sightings differ on every drive."),
 ("How early should I book?", "As early as you can, especially for weekends, holidays and popular core gates. Official booking opens months ahead."),
 ("What ID is needed?", "Each traveller's photo ID details are needed for the permit. Carry the same original ID on the safari. Foreign nationals need their passport."),
]
ICONS = {
    "pin": '<path d="M12 21s7-6.2 7-11.5a7 7 0 1 0-14 0C5 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "compass": '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
    "receipt": '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6"/>',
    "bed": '<path d="M3 19V6M3 15h18v4M21 15v-3a3 3 0 0 0-3-3h-7v6"/><circle cx="7" cy="11" r="2"/>',
    "shield": '<path d="M12 3l8 3v6c0 4.5-3.4 7.8-8 9-4.6-1.2-8-4.5-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
}

ICONS.update({
    "car": '<path d="M5 16V11l2-5h10l2 5v5M3 16h18M6 16v3M18 16v3M5 11h14"/><circle cx="8" cy="13.500" r=".8"/><circle cx="16" cy="13.500" r=".8"/>',
    "home": '<path d="M3 11l9-8 9 8M5 10v10h14V10"/>',
    "paw": '<circle cx="6" cy="10" r="2"/><circle cx="10" cy="6" r="2"/><circle cx="15" cy="6" r="2"/><circle cx="18.5" cy="10.500" r="2"/><path d="M8 18c0-3 2-5.5 4.2-5.500S16.500 15 16.500 18s-2.500 1.500-4.300 1.500S8 21 8 18z"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.500v.1"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    "doc": '<path d="M6 3h9l4 4v14H6zM15 3v4h4M9 12h7M9 16h7"/>',
    "refund": '<path d="M4 9a8 8 0 1 1 0 6M4 4v5h5"/>',
    "camera": '<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.500"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
})

def mini(n):
    return f'<svg class="fi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[n]}</svg>'

def icon(n):
    return f'<span class="ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[n]}</svg></span>'

WHY = '''<section class="tint"><div class="wrap"><h2>Why choose us</h2><div class="grid">''' + "".join(
    f'<div class="card"><div class="in">{icon(ic)}<h3>{h}</h3><p>{t}</p></div></div>' for ic, h, t in [
    ("pin", "Six parks, one enquiry", "Compare Tadoba, Pench, Kanha, Bandhavgarh, Nagzira and Karhandla without searching park by park."),
    ("compass", "Help picking the right gate", "Tell us your dates and starting city, and we suggest gates that suit your plan, subject to availability."),
    ("receipt", "Clear, itemised pricing", "Government charges and our service charge are shown separately before you pay."),
    ("bed", "Trip planning in one place", "Book your safari, resort and taxi from Nagpur together."),
    ("shield", "Honest advice", "We tell you when a gate is full or closed. We never promise a tiger sighting."),
    ("phone", "Easy to reach", "Call, WhatsApp or send the form, whichever suits you.")]) + "</div></div></section>"
STEPS = '''<section class="tint"><div class="wrap"><h2>How booking works</h2><div class="grid">
<div class="card"><div class="in"><h3>1. Send your dates</h3><p>Tell us the park, date and number of travellers.</p></div></div>
<div class="card"><div class="in"><h3>2. Get an itemised quote</h3><p>We check availability and share the gate options, total price and terms.</p></div></div>
<div class="card"><div class="in"><h3>3. Pay and receive your permit</h3><p>After you approve, we book and send you the permit details.</p></div></div>
</div></div></section>'''

def page(file, title, desc, main, lead=True, noindex=False, body=""):
    links = "".join(f'<li><a href="/{s}-safari.html">{mini("paw")}{n} safari</a></li>' for s, n, *_ in PARKS)
    tags = ""
    if C["gtm_id"]:
        tags += f"<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s);j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i;f.parentNode.insertBefore(j,f)}})(window,document,'script','dataLayer','{C['gtm_id']}');</script>"
    if C["google_ads_id"]:
        tags += f'<script async src="https://www.googletagmanager.com/gtag/js?id={C["google_ads_id"]}"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","{C["google_ads_id"]}")</script>'
    site = json.dumps({"ads": C["google_ads_id"], "lead": C["ads_lead_label"], "call": C["ads_call_label"], "wa": C["ads_whatsapp_label"]})
    call = f'<a class="fab" href="{TEL}" aria-label="Call {C["phone"]}">{mini("phone")}</a>'
    cta = ('<a class="btn tab" href="#enquire">Enquire Now</a>' if lead else "") + call
    robots = '<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{C["domain"]}/{"" if file == "index.html" else file}">'
    (OUT / file).write_text(f'''<!DOCTYPE html>
<html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}">{robots}<link rel="stylesheet" href="/style.css">{tags}</head>
<body{body}>
<div class="note">{B} is a private safari booking and travel assistance service. We are <strong>not a government website</strong>.</div>
<header><div class="wrap"><a class="logo" href="/"><img src="/img/logo.png" alt="{B}" width="{LOGO_W}" height="{LOGO_H}"></a>
<nav><a href="/#parks">Safari parks</a><a href="/about.html">About</a><a href="/contact.html">Contact</a></nav>
<a class="btn" href="{TEL}">Call {C["phone"]}</a>
<details class="menu"><summary aria-label="Menu"><span></span></summary><div onclick="this.parentNode.open=false"><a href="/">Home</a><a href="/#parks">Safari parks</a>{"".join(f'<a class="sub" href="/{s}-safari.html">{n} safari</a>' for s, n, *_ in PARKS)}<a href="/about.html">About us</a><a href="/contact.html">Contact</a></div></details></div></header>
<main>{main}</main>
<footer><div class="wrap"><div class="grid">
<div><span class="flogo"><img src="/img/logo.png" alt="" width="{LOGO_W}" height="{LOGO_H}"></span><strong>{B}</strong><ul>
<li>{mini("pin")}{C["address"]}</li><li><a href="{TEL}">{mini("phone")}{C["phone"]}</a></li><li><a href="mailto:{C["email"]}">{mini("mail")}{C["email"]}</a></li><li>{mini("clock")}{C["hours"]}</li></ul></div>
<div><strong>Safari parks</strong><ul>{links}</ul></div>
<div><strong>Company</strong><ul><li><a href="/">{mini("home")}Home</a></li><li><a href="/about.html">{mini("info")}About us</a></li><li><a href="/contact.html">{mini("mail")}Contact</a></li><li><a href="/privacy.html">{mini("lock")}Privacy Policy</a></li><li><a href="/terms.html">{mini("doc")}Terms</a></li><li><a href="/refunds.html">{mini("refund")}Cancellation &amp; Refunds</a></li></ul></div>
</div><p class="legal">&copy; {B} &middot; Designed by <a href="https://digitalprayas.co/" target="_blank" rel="noopener">Digital Prayas</a></p></div></footer>
{cta}<script>window.SITE={site}</script><script src="/site.js"></script><script src="/slider.js"></script>
</body></html>''')

def prose(h, inner):
    return f'<section><div class="wrap prose"><h1>{h}</h1>{inner}</div></section>'

def build():
    shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir()
    for f in ("style.css", "site.js", "slider.js"):
        shutil.copy(R / "src" / f, OUT / f)
    (OUT / "enquire.php").write_text((R / "src/enquire.php").read_text().replace("__EMAIL__", C.get("lead_email") or C["email"]).replace("__DOMAIN__", C["domain"]))
    page("index.html", f"Jungle Safari Booking Assistance: Tadoba, Pench, Kanha | {B}",
         "Private jungle safari booking assistance with resort booking and taxi from Nagpur to Tadoba, Pench, Kanha, Bandhavgarh, Nagzira and Karhandla.",
         home_hero()
         + services() + f'<section id="parks"><div class="wrap"><h2>Choose your safari destination</h2>{cards()}</div></section>' + WHY + STEPS.replace('class="tint"', '') + slider()
         + f'<section><div class="wrap prose"><h2>Common questions</h2>{faq(FAQ)}<p><a class="btn" href="#enquire">Get my safari quote</a></p></div></section>')
    for slug, n, full, state, s, facts in PARKS:
        rows = "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in facts)
        portal = PORTALS[1] if slug in ("kanha", "bandhavgarh") else (" or ".join(PORTALS) if slug == "pench" else PORTALS[0])
        page(f"{slug}-safari.html", f"{n} Safari Booking Assistance | {B}",
             f"Enquire about a {n} jungle safari: gates, season, weekly closures and permit help from a private booking service.",
             hero(f"{n} jungle safari booking assistance", s, n, slug)
             + f'<section><div class="wrap prose"><h2>{full}: plan your visit</h2><table>{rows}</table>'
             f'<p class="small">Gates, closures and seasons are set by the Forest Department and can change. We confirm them for your date. Official portal: {portal}.</p></div></section>'
             + about_park(slug, n) + services(n) + STEPS.replace('class="tint"', '') + f'<section><div class="wrap prose"><h2>{n} safari questions</h2>{faq(FAQ)}<p><a class="btn" href="#enquire">Check {n} availability</a></p></div></section>')
    why = "".join(f'<li>{icon(i)}<div><h3>{h}</h3><p>{t}</p></div></li>' for i, h, t in [
        ("compass", "Gate and date guidance", "We help you choose a park, gate and slot that fit your travel plan, subject to availability."),
        ("receipt", "Itemised quotes", "Government charges and our service charge are listed separately before you pay."),
        ("bed", "One place for your trip", "Ask for a stay and transport along with your safari permit."),
        ("shield", "Straight answers", "We tell you when a gate is full or closed, and we never promise a sighting.")])
    parks = "".join(f'<div class="card"><div class="in"><h3>{n}</h3><p class="small">{state}</p><p>{text}</p><a href="/{slug}-safari.html">{n} safari details</a></div></div>' for slug, n, full, state, text, _ in PARKS)
    page("about.html", f"About | {B}", f"Who runs {B}, what we do and why travellers can book through us.",
         prose("About us", f"<p>{B} is a private safari booking and travel assistance service based at {C['address']}. We help travellers plan jungle safaris in Maharashtra and Madhya Pradesh and arrange permits, stays and transport.</p>"
               f"<h2>What we do</h2><p>Safari planning can mean comparing several parks, two state booking systems, different gates and different weekly closures. You tell us your dates and group size, and we come back with the options and an itemised quote.</p>"
               f"<ul><li>Safari permit booking assistance</li><li>Help choosing parks, gates and timings</li><li>Resort booking near all the parks</li><li>Taxi service from Nagpur to all national parks</li></ul>"
               f"<p>{DISCLOSURE} Permits are issued by the respective Forest Departments under their own rules.</p>")
         + f'<section class="tint"><div class="wrap split"><div><h2>Why us</h2><ul class="why">{why}</ul><a class="btn" href="/contact.html">Plan my safari</a></div>'
           f'<img src="/img/bandhavgarh.jpg" alt="{PHOTOS["bandhavgarh"]["alt"]}" loading="lazy" width="960" height="640"></div></section>'
         + f'<section><div class="wrap"><h2>Parks we cover</h2><div class="grid">{parks}</div></div></section>'
         + STEPS, lead=False)
    page("contact.html", f"Contact | {B}", f"Contact {B}.",
         hero("Talk to us", f'Call <a style="color:#fff" href="{TEL}">{C["phone"]}</a> or email {C["email"]}. {C["hours"]}. {C["address"]}.'))
    page("thank-you.html", f"Thank you | {B}", "Enquiry received.", prose("Thank you, we have your enquiry",
         f'<p>Our team will contact you during {C["hours"]}. This is not yet a confirmed booking.</p><p><a class="btn alt" href="{WA}">Message us on WhatsApp</a></p><p><a href="/">Back to home</a></p>'), lead=False, noindex=True, body=' data-thanks="1"')
    d = f"<p class='small'>Effective: {C['policy_date']}</p>"
    page("privacy.html", f"Privacy Policy | {B}", "How we handle your information.", prose("Privacy Policy", d + f"""
<p>{C['legal_name']} ("we") runs this website.</p><h2>What we collect</h2><ul><li>Details you give us: name, phone, email, park, date and number of travellers.</li><li>For confirmed bookings, the traveller details and ID information the Forest Department requires.</li><li>Technical and advertising data: page visited, ad click identifiers and campaign tags, and cookies or similar storage.</li></ul>
<h2>Why we use it</h2><p>To answer your enquiry, make bookings you ask for, keep records required by law, and measure how our advertising performs.</p>
<h2>Who we share it with</h2><p>Forest Department booking systems, hotels and transport operators needed for your trip, our hosting and communication providers, and Google for ad measurement. We do not sell your personal information.</p>
<h2>Cookies and Google Ads</h2><p>We may use Google Ads and Google Analytics tags, which set cookies. You can control ad personalisation at <a href="https://adssettings.google.com">adssettings.google.com</a> and block cookies in your browser.</p>
<h2>Retention and your choices</h2><p>We keep data only as long as needed for the purposes above or as law requires. To access, correct or delete your data, or withdraw consent, write to <a href="mailto:{C['email']}">{C['email']}</a>. The same address handles complaints.</p>
<h2>Photo credits</h2><p>Some photos on this website are used under free licences. See the <a href="/credits.html">photo credits</a> for the authors and licences.</p>"""), lead=False)
    page("terms.html", f"Terms | {B}", "Terms of service.", prose("Terms of Service", d + f"""
<p>{B} provides private booking assistance.</p><h2>Who we are</h2><p>{DISCLOSURE} Official permit portals: {" · ".join(PORTALS)}. Park names are used only to describe the destinations.</p><h2>Enquiries and bookings</h2><p>An enquiry is not a booking. A booking is confirmed only after you accept our quote, pay, and receive the permit details.</p>
<h2>Prices</h2><p>Each quote lists government charges and our service charge before you pay. Changes in government fees before the permit is issued are passed on only with your approval.</p>
<h2>Forest rules</h2><p>Permits, gates, vehicles, guides, timings and closures are controlled by the Forest Department. Travellers must give accurate details, carry the original ID used for booking and follow park rules. Sightings are not guaranteed.</p>
<h2>Disruption</h2><p>If the authorities cancel or restrict a safari, we will pass on any refund or alternative they offer, as set out in our Cancellation and Refund Policy.</p>"""), lead=False)
    page("refunds.html", f"Cancellation & Refunds | {B}", "Cancellation and refund policy.", prose("Cancellation and Refund Policy", d + f"""
<h2>Government permit charges</h2><p>Cancellation, rescheduling and refunds of permit charges follow the rules of the Forest Department that issued the permit. Many permits are partly or fully non-refundable.</p>
<h2>Our service charge</h2><p>Non-refundable once the permit has been booked. If we cannot obtain the permit, you receive a full refund of what you paid for it, including our service charge.</p>
<h2>Stay and transport</h2><p>The supplier's cancellation terms are shared with your quote.</p>
<h2>How to request</h2><p>Write to <a href="mailto:{C['email']}">{C['email']}</a> with your booking details. Approved refunds go to the original payment method, normally within 7 to 10 working days.</p>"""), lead=False)
    if PHOTOS:
        shutil.copytree(R / "src/img", OUT / "img", ignore=shutil.ignore_patterns("*.json"))
        items = "".join(f'<li>{html.escape(c.get("label") or k.title())}: <a href="{c["page"]}">{html.escape(c["title"])}</a> by {html.escape(c["author"])}, '
                        f'<a href="{c.get("licurl") or c["page"]}">{html.escape(c["lic"])}</a>. Resized; cropped to fit the layout.</li>' for k, c in PHOTOS.items() if not c.get("own"))
        page("credits.html", f"Photo credits | {B}", "Photo credits.", prose("Photo credits", f"<ul>{items}</ul>"), lead=False)
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {C['domain']}/sitemap.xml\n")
    urls = "".join(f"<url><loc>{C['domain']}/{'' if p.name == 'index.html' else p.name}</loc></url>" for p in sorted(OUT.glob('*.html')) if p.name != "thank-you.html")
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')

def make_relative():
    """All pages sit in one folder, so relative links work in any folder, not only the domain root."""
    for p in OUT.glob("*.html"):
        h = p.read_text()
        h = h.replace('href="/#parks"', 'href="index.html#parks"').replace('href="/"', 'href="index.html"')
        h = re.sub(r'(href|src|action)="/(?!/)', r'\1="', h)
        p.write_text(h)

left = [k for k, v in C.items() if str(v).startswith("[") or "00000" in str(v)]
if left and "--release" in sys.argv:
    sys.exit("Fill these in config.json first: " + ", ".join(left))
build()
make_relative()
print("built", len(list(OUT.glob('*.html'))), "pages; placeholders:", left)
