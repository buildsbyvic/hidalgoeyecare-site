#!/usr/bin/env python3
"""Stamp the shared header and footer onto each page and write the static site.

Run from anywhere:  python _src/build.py
Edit _src/pages/*, _src/partials/*, _src/reviews.json, assets/css, assets/js.
The repo root is the published site, so never hand-edit the generated HTML.
Jekyll on GitHub Pages skips folders starting with "_", so _src is not served.
"""
import datetime
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "_src"
SITE = "https://hidalgoeyecare.com"
NAME = "Hidalgo Eye Care & Optical"
PHONE = "+1-813-373-5873"
EMAIL = "hidalgoeyecare@gmail.com"
GEO = (27.9967843, -82.5279433)
GBP_URL = f"https://www.google.com/maps?cid={int('5d618ea846087693', 16)}"  # Google Business Profile listing
SOCIAL = ["https://www.facebook.com/hidalgoeyecare", "https://www.instagram.com/hidalgoeyecare",
          "https://www.tiktok.com/@hidalgoeyecare", GBP_URL]
AWARD = "2022 Success Stories Honoree, presented by Prospera, West Coast of Florida"
AWARD_SOURCE = "https://www.prnewswire.com/news-releases/hispanic-owned-small-businesses-recognized-in-the-tampa-bay-area-301656449.html"
# Areas named on the Contact page; the practice serves roughly 25 miles around the office.
AREAS = ["Tampa", "Town 'n' Country", "Westchase", "Carrollwood", "Egypt Lake-Leto", "Westshore", "Citrus Park",
         "Northdale", "Lutz", "Oldsmar", "Clearwater"]
# Site verification codes (content value only). Empty means the tag is left out.
# Search Console is already verified through a DNS record, so it does not need one.
GOOGLE_VERIFY = ""
BING_VERIFY = ""

# Online appointment requests (Weave). False hides every booking button and mention, in both languages,
# and tells patients to call. Set to True and rebuild to bring them all back.
ONLINE_BOOKING = False
BOOKING_URL = "https://book2.getweave.com/b4cab330-e533-4508-a4f8-9a32c5b73595/request-appointment?source=WEBSITE"

# The custom domain is live, so every build keeps the CNAME file.
WRITE_CNAME = True

PAGES = [
    # title <= 60 and desc <= 155 characters (check.py enforces both). crumb is the page's own breadcrumb label;
    # parent "services" puts it under Services in the breadcrumb trail. kind drives the structured data.
    dict(src="home", slug="", nav="home", crumb=("Home", "Inicio"), kind="home",
         title=f"Eye Doctor in Tampa, FL | {NAME}",
         title_es=f"Optometrista en Tampa, FL | {NAME}",
         desc="Eye exams, contact lenses, Optomap and dry eye care, plus glasses made in our own lab. "
              "Bilingual eye doctor on W Hillsborough Ave. Call (813) 373-5873.",
         desc_es="Exámenes de la vista, lentes de contacto, Optomap y ojo seco, con espejuelos de nuestro laboratorio. "
                 "Doctora bilingüe en Tampa. Llame al (813) 373-5873."),
    dict(src="services", slug="services/", nav="services", crumb=("Services", "Servicios"),
         title=f"Eye Care Services in Tampa, FL | {NAME}",
         title_es="Servicios de la vista en Tampa, FL | Hidalgo Eye Care",
         desc="Eye exams, contact lenses, Ortho-K, Optomap and Eterna dry eye treatment with Dr. Janet Hidalgo, O.D., "
              "in Tampa, FL. Call (813) 373-5873.",
         desc_es="Exámenes, lentes de contacto, Orto-K, Optomap y tratamiento Eterna con la Dra. Janet Hidalgo, O.D., "
                 "en Tampa, FL. Llame al (813) 373-5873."),
    dict(src="eye-exams", slug="eye-exams/", nav="services", parent="services", crumb=("Eye Exams", "Exámenes de la vista"),
         kind="service", service=("Comprehensive eye exam", "Examen completo de la vista"),
         title=f"Eye Exams in Tampa, FL | {NAME}",
         title_es="Examen de la vista en Tampa, FL | Hidalgo Eye Care",
         desc="Comprehensive eye exams for adults and kids 3 and up in Tampa, FL. Self-pay exam $60. "
              "Se habla español. Call (813) 373-5873 to book.",
         desc_es="Exámenes completos de la vista para adultos y niños desde los 3 años en Tampa, FL. "
                 "Examen sin seguro: $60. Llame al (813) 373-5873."),
    dict(src="optomap", slug="optomap/", nav="services", parent="services", crumb=("Optomap", "Optomap"),
         kind="service", service=("Optomap retinal imaging", "Imagen de la retina con Optomap"),
         title=f"Optomap Imaging in Tampa, FL | {NAME}",
         title_es=f"Imagen Optomap en Tampa, FL | {NAME}",
         desc="Optomap wide-view retinal imaging in Tampa, often an alternative to dilating drops. "
              "$45 with insurance, $95 with a self-pay exam. Call (813) 373-5873.",
         desc_es="Imagen amplia de la retina con Optomap en Tampa, muchas veces sin gotas para dilatar. "
                 "$45 con seguro, $95 con examen. Llame al (813) 373-5873."),
    dict(src="dry-eye", slug="dry-eye/", nav="services", parent="services", crumb=("Dry Eye", "Ojo seco"),
         kind="service", service=("Eterna dry eye treatment", "Tratamiento Eterna para el ojo seco"),
         title=f"Dry Eye Treatment in Tampa, FL | {NAME}",
         title_es="Tratamiento del ojo seco en Tampa, FL | Hidalgo Eye Care",
         desc="Dry, burning or gritty eyes? In-office Eterna dry eye treatment with Dr. Janet Hidalgo in Tampa, FL. "
              "About $100 per session. Call (813) 373-5873.",
         desc_es="¿Ojos secos o con ardor? Tratamiento Eterna con la Dra. Janet Hidalgo en Tampa, FL. "
                 "Unos $100 por sesión. Llame al (813) 373-5873."),
    dict(src="contact-lenses", slug="contact-lenses/", nav="services", parent="services", crumb=("Contact Lenses", "Lentes de contacto"),
         kind="service", service=("Contact lens exam and fitting", "Examen y adaptación de lentes de contacto"),
         title=f"Contact Lens Exams in Tampa, FL | {NAME}",
         title_es=f"Lentes de contacto en Tampa, FL | {NAME}",
         desc="Contact lens exams and fittings in Tampa, FL, for new wearers and anyone switching lenses. "
              "We check your insurance first. Call (813) 373-5873.",
         desc_es="Examen y adaptación de lentes de contacto en Tampa, FL, para quienes empiezan o quieren cambiar. "
                 "Llame al (813) 373-5873."),
    dict(src="ortho-k", slug="ortho-k/", nav="services", parent="services", crumb=("Ortho-K", "Orto-K"),
         kind="service", service=("Ortho-K (orthokeratology)", "Orto-K (ortoqueratología)"),
         title=f"Ortho-K in Tampa, FL | {NAME}",
         title_es=f"Orto-K en Tampa, FL | {NAME}",
         desc="Ortho-K lenses worn overnight for clear daytime vision without glasses or contacts. "
              "Ask Dr. Janet Hidalgo in Tampa, FL. Call (813) 373-5873.",
         desc_es="Lentes de Orto-K que se usan al dormir para ver bien de día sin espejuelos ni lentes de contacto. "
                 "Llame al (813) 373-5873."),
    dict(src="eyewear", slug="eyewear/", nav="eyewear", crumb=("Glasses & Optical", "Espejuelos"),
         kind="service", service=("Eyeglasses and in-house lens lab", "Espejuelos y laboratorio de lentes"),
         title=f"Glasses & Optical in Tampa, FL | {NAME}",
         title_es="Espejuelos y óptica en Tampa, FL | Hidalgo Eye Care",
         desc="Designer and affordable glasses in Tampa, FL, with lenses cut and fit in our own lab. "
              "Usually about 2 weeks, often sooner. Call (813) 373-5873.",
         desc_es="Espejuelos de marca y económicos en Tampa, FL, con lentes cortados en nuestro laboratorio. "
                 "Llame al (813) 373-5873."),
    dict(src="insurance", slug="insurance/", nav="insurance", crumb=("Insurance", "Seguros"),
         title="Insurance & Payment in Tampa, FL | Hidalgo Eye Care",
         title_es=f"Seguros y pagos en Tampa, FL | {NAME}",
         desc="Most vision plans, plus Medicare and Medicaid. Self-pay exam $60, or $95 with Optomap. "
              "Cash, card or CareCredit. Call (813) 373-5873.",
         desc_es="La mayoría de los planes de visión, Medicare y Medicaid. Examen sin seguro: $60, o $95 con Optomap. "
                 "Llame al (813) 373-5873."),
    dict(src="faq", slug="faq/", nav=None, crumb=("FAQ", "Preguntas frecuentes"),
         title=f"Eye Care FAQ in Tampa, FL | {NAME}",
         title_es="Preguntas frecuentes, Tampa, FL | Hidalgo Eye Care",
         desc="Answers about eye exams, insurance, Optomap, glasses, contacts and visits at Hidalgo Eye Care & Optical. "
              "Call (813) 373-5873.",
         desc_es="Respuestas sobre exámenes, seguros, Optomap, espejuelos y lentes de contacto en Tampa. "
                 "Llame al (813) 373-5873."),
    dict(src="about", slug="about-us/", nav="about", crumb=("About Us", "Nosotros"), kind="about",
         title="About Our Practice in Tampa, FL | Hidalgo Eye Care",
         title_es="Sobre nuestra práctica en Tampa, FL | Hidalgo Eye Care",
         desc="Family-owned eye care in Tampa since 2019, led by Dr. Janet Hidalgo, O.D. Meet our bilingual team "
              "and see inside the office. Call (813) 373-5873.",
         desc_es="Cuidado de la vista familiar en Tampa desde 2019, con la Dra. Janet Hidalgo, O.D. "
                 "Conozca a nuestro equipo bilingüe. Llame al (813) 373-5873."),
    dict(src="contact", slug="contact-us/", nav="contact", crumb=("Contact", "Contacto"),
         title=f"Contact & Directions, Tampa, FL | {NAME}",
         title_es="Contacto y cómo llegar, Tampa, FL | Hidalgo Eye Care",
         desc="5011 W Hillsborough Ave, Suite F, Tampa, FL 33634. Open Mon–Fri 9 AM–5 PM, free parking, "
              "walk-ins welcome. Call (813) 373-5873.",
         desc_es="5011 W Hillsborough Ave, Suite F, Tampa, FL 33634. Lunes a viernes, 9 AM–5 PM. "
                 "Estacionamiento gratis. Llame al (813) 373-5873."),
    dict(src="accessibility", slug="accessibility/", nav=None, crumb=("Accessibility", "Accesibilidad"),
         title="Accessibility Statement, Tampa, FL | Hidalgo Eye Care",
         title_es=f"Accesibilidad, Tampa, FL | {NAME}",
         desc="How Hidalgo Eye Care & Optical in Tampa, FL keeps this website usable for everyone. "
              "Need help using the site? Call (813) 373-5873.",
         desc_es="Cómo Hidalgo Eye Care & Optical en Tampa, FL hace que este sitio sea fácil de usar para todos. "
                 "Llame al (813) 373-5873."),
]

PRIVACY_SRC = SRC / "pages" / "privacy.html"
if PRIVACY_SRC.exists():
    PAGES.append(dict(src="privacy", slug="privacy/", nav=None, crumb=("Notice of Privacy Practices", "Aviso de Privacidad"),
                      title="Notice of Privacy Practices | Hidalgo Eye Care, Tampa, FL",
                      title_es=f"Aviso de Privacidad | {NAME}, Tampa",
                      desc="Notice of Privacy Practices for Hidalgo Eye Care & Optical in Tampa, FL: how we use and "
                           "protect your health information. Call (813) 373-5873.",
                      desc_es="Aviso de Prácticas de Privacidad de Hidalgo Eye Care & Optical en Tampa, FL: cómo usamos "
                              "y protegemos su información. Llame al (813) 373-5873."))

# Old WordPress URLs and where each one lands now.
REDIRECTS = {
    "why-us/": "",
    "landing/": "",
    "google-reviews/": "",
    "hello-world/": "",
    "category/uncategorized/": "",
    "author/4dmin/": "",
    "gallery/": "about-us/",
}

def ld_practice(lang):
    """The practice itself. One @id across both languages, so search engines see one business."""
    return {
        "@type": "Optometrist", "@id": f"{SITE}/#practice", "name": NAME,
        "url": f"{SITE}/" + ("es/" if lang == "es" else ""),
        "image": [f"{SITE}/assets/img/og-image.jpg", f"{SITE}/assets/img/hero-slit-lamp.webp"],
        "logo": f"{SITE}/assets/img/logo.png",
        "telephone": PHONE, "faxNumber": "+1-813-303-0895", "email": EMAIL,
        "foundingDate": "2019", "priceRange": "$$", "currenciesAccepted": "USD",
        "paymentAccepted": "Cash, Credit Card, CareCredit", "medicalSpecialty": "Optometric",
        "knowsLanguage": ["en", "es"],
        "address": {"@type": "PostalAddress", "streetAddress": "5011 W Hillsborough Ave, Suite F",
                    "addressLocality": "Tampa", "addressRegion": "FL", "postalCode": "33634", "addressCountry": "US"},
        "geo": {"@type": "GeoCoordinates", "latitude": GEO[0], "longitude": GEO[1]},
        "hasMap": GBP_URL,
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
                                       "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                                       "opens": "09:00", "closes": "17:00"}],
        "contactPoint": {"@type": "ContactPoint", "telephone": PHONE, "contactType": "appointments",
                         "availableLanguage": ["English", "Spanish"]},
        "areaServed": [{"@type": "GeoCircle", "geoRadius": "40000",
                        "geoMidpoint": {"@type": "GeoCoordinates", "latitude": GEO[0], "longitude": GEO[1]}}]
                      + [{"@type": "Place", "name": f"{a}, FL"} for a in AREAS],
        "award": AWARD,
        "founder": [{"@id": f"{SITE}/#dr-hidalgo"}, {"@type": "Person", "name": "Carlos Hidalgo"}],
        "employee": {"@id": f"{SITE}/#dr-hidalgo"},
        "sameAs": SOCIAL,
        "subjectOf": {"@type": "NewsArticle", "url": AWARD_SOURCE,
                      "headline": "Hispanic-owned, small businesses recognized in the Tampa Bay area",
                      "datePublished": "2022-10-21", "publisher": {"@type": "Organization", "name": "PR Newswire"}},
    }


def ld_graph(page, lang, url, doc):
    """JSON-LD for one built page. Built from the page's own visible text, never ratings or reviews."""
    es = lang == "es"
    home = f"{SITE}/" + ("es/" if es else "")
    graph = [
        ld_practice(lang),
        {"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": NAME,
         "inLanguage": ["en", "es"], "publisher": {"@id": f"{SITE}/#practice"}},
        {"@type": "Person", "@id": f"{SITE}/#dr-hidalgo", "name": "Janet Hidalgo", "honorificPrefix": "Dr.",
         "honorificSuffix": "O.D.", "jobTitle": "Optometrista" if es else "Optometrist",
         "worksFor": {"@id": f"{SITE}/#practice"}, "knowsLanguage": ["en", "es"],
         "image": f"{SITE}/assets/img/dr-hidalgo.webp", "url": home + "about-us/",
         "alumniOf": [{"@type": "CollegeOrUniversity", "name": "University of South Florida"},
                      {"@type": "CollegeOrUniversity", "name": "Inter American University of Puerto Rico"}]},
    ]
    kinds = {"about": "AboutPage", "contact": "ContactPage"}
    types = [kinds.get(page.get("kind") or page["src"], "WebPage")]
    webpage = {"@id": url + "#webpage", "url": url, "name": page["title_es" if es else "title"],
               "description": page["desc_es" if es else "desc"], "inLanguage": lang,
               "isPartOf": {"@id": f"{SITE}/#website"}, "about": {"@id": f"{SITE}/#practice"}}
    faqs = faq_pairs(doc)
    if faqs:
        types.append("FAQPage")
        webpage["mainEntity"] = [{"@type": "Question", "name": q,
                                  "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]
    if page["slug"]:
        trail = [(home, "Inicio" if es else "Home")]
        if page.get("parent"):
            parent = next(p for p in PAGES if p["src"] == page["parent"])
            trail.append((home + parent["slug"], parent["crumb"][1 if es else 0]))
        trail.append((url, page["crumb"][1 if es else 0]))
        graph.append({"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (u, n) in enumerate(trail)]})
        webpage["breadcrumb"] = {"@id": url + "#breadcrumb"}
    webpage["@type"] = types if len(types) > 1 else types[0]
    graph.append(webpage)
    if page.get("kind") == "service":
        name = page["service"][1 if es else 0]
        graph.append({"@type": "Service", "@id": url + "#service", "name": name, "serviceType": name,
                      "url": url, "provider": {"@id": f"{SITE}/#practice"},
                      "areaServed": {"@type": "City", "name": "Tampa, FL"},
                      "availableChannel": {"@type": "ServiceChannel", "servicePhone": PHONE,
                                           "serviceUrl": url, "availableLanguage": ["English", "Spanish"]}})
    return {"@context": "https://schema.org", "@graph": graph}


def text_of(fragment):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", fragment))).strip().replace(" ,", ",").replace(" .", ".")


def faq_pairs(doc):
    """Question and answer text from the FAQ items visible on a built, single-language page."""
    return [(text_of(q), text_of(a)) for q, a in
            re.findall(r'<details class="faq-item">\s*<summary>(.*?)</summary>(.*?)</details>', doc, re.S)]


UMAMI_ID = "3671e0c4-16dc-490d-964d-3c58b85f0c14"

# English lives at /page/, Spanish at /es/page/. Each built page holds only its own language.
# 404.html is the one page that holds both and switches in place, because GitHub serves the
# same file for every missing address. This runs before first paint on it.
LANG_BOOT = (
    "<script>(function(){var h=document.documentElement,l;"
    "try{l=localStorage.getItem('lang')}catch(e){}"
    "if(l!=='en'&&l!=='es')l=(navigator.language||'').toLowerCase().indexOf('es')===0?'es':'en';"
    "h.setAttribute('data-lang',l);h.lang=l;"
    "document.title=h.getAttribute('data-title-'+l)})()</script>"
)

# Someone who picked a language with the button keeps it: if they land on the other
# language's page (say from a search result), send them to the matching page.
# Only an explicit choice counts, never the browser's language, so search engines see both.
PREF_BOOT = (
    "<script>(function(){var l;try{l=localStorage.getItem('lang')}catch(e){}"
    "var h=document.documentElement;if((l==='en'||l==='es')&&l!==h.lang){"
    "var a=document.querySelector('link[rel=alternate][hreflang='+l+']');"
    "if(a)location.replace(new URL(a.href).pathname+location.search+location.hash)}})()</script>"
)

DROP_TAG = re.compile(r'<(\w+)\b[^>]*?\bclass="(en|es)"[^>]*>')
LANG_ATTR = re.compile(r'\sdata-(aria|alt|title)-es="([^"]*)"')
ATTR_FOR = {"aria": "aria-label", "alt": "alt", "title": "title"}


def keep_language(doc, lang):
    """Remove every element tagged with the other language, and fill in Spanish attributes."""
    drop = "es" if lang == "en" else "en"
    out, pos = [], 0
    while True:
        m = DROP_TAG.search(doc, pos)
        if not m:
            out.append(doc[pos:])
            break
        if m.group(2) != drop:
            out.append(doc[pos:m.end()])
            pos = m.end()
            continue
        tag, depth, i = m.group(1), 1, m.end()
        pair = re.compile(rf'<(/?){tag}\b[^>]*>')
        while depth:
            n = pair.search(doc, i)
            depth += -1 if n.group(1) else 1
            i = n.end()
        out.append(doc[pos:m.start()])
        pos = i
    doc = "".join(out)

    def attrs(m):
        tag = m.group(0)
        if lang == "es":
            for kind, value in LANG_ATTR.findall(tag):
                name = ATTR_FOR[kind]
                tag = re.sub(rf'\s{name}="[^"]*"', f' {name}="{value}"', tag, count=1)
        return LANG_ATTR.sub("", tag)
    return re.sub(r'<[a-zA-Z][^>]*\sdata-(?:aria|alt|title)-es="[^"]*"[^>]*>', attrs, doc)


def page_links_to_spanish(text):
    """Point links to other pages at their /es/ copies. Assets stay shared."""
    return re.sub(r'href="\{\{root\}\}(?!assets/)', 'href="{{root}}es/', text)

ARROW_L = '<path d="m15 18-6-6 6-6"/>'
ARROW_R = '<path d="m9 18 6-6-6-6"/>'


def read(p):
    return Path(p).read_text(encoding="utf-8")


# Cards for the "Related" block on service pages: slug -> (title en, es, line en, es)
CARDS = {
    "eye-exams/": ("Eye Exams", "Exámenes de la vista",
                   "Vision and eye health checks for ages 3 and up.", "Revisión de la visión y la salud de los ojos desde los 3 años."),
    "optomap/": ("Optomap", "Optomap",
                 "Wide-view retinal imaging, often without dilating drops.", "Imagen amplia de la retina, muchas veces sin gotas para dilatar."),
    "contact-lenses/": ("Contact Lenses", "Lentes de contacto",
                        "Exams and fittings for new and current wearers.", "Examen y adaptación para quienes empiezan o ya los usan."),
    "ortho-k/": ("Ortho-K", "Orto-K",
                 "Lenses worn overnight for clear vision during the day.", "Lentes que se usan al dormir para ver bien de día."),
    "dry-eye/": ("Dry Eye Treatment", "Tratamiento del ojo seco",
                 "In-office Eterna treatment for dry, irritated eyes.", "Tratamiento Eterna en la oficina para ojos secos e irritados."),
    "eyewear/": ("Glasses &amp; Optical", "Espejuelos y óptica",
                 "Designer and affordable frames, lenses from our own lab.", "Monturas de marca y económicas, lentes de nuestro laboratorio."),
    "insurance/": ("Insurance &amp; Payment", "Seguros y pagos",
                   "Most vision plans, plus Medicare and Medicaid. Self-pay prices.", "La mayoría de los planes, Medicare y Medicaid. Precios sin seguro."),
    "contact-us/": ("Contact &amp; Directions", "Contacto y cómo llegar",
                    "5011 W Hillsborough Ave, Suite F. Monday to Friday, 9 to 5.", "5011 W Hillsborough Ave, Suite F. Lunes a viernes, de 9 a 5."),
}
RELATED = {
    "eye-exams": ["optomap/", "eyewear/", "insurance/", "contact-us/"],
    "optomap": ["eye-exams/", "dry-eye/", "insurance/", "contact-us/"],
    "dry-eye": ["eye-exams/", "optomap/", "insurance/", "contact-us/"],
    "contact-lenses": ["ortho-k/", "eye-exams/", "insurance/", "contact-us/"],
    "ortho-k": ["contact-lenses/", "eye-exams/", "insurance/", "contact-us/"],
    "eyewear": ["eye-exams/", "contact-lenses/", "insurance/", "contact-us/"],
}
# The FAQ page gathers every service page's questions. A question on several pages is listed once,
# under the first topic in this order.
FAQ_ORDER = ["eye-exams", "optomap", "eyewear", "contact-lenses", "ortho-k", "dry-eye", "insurance"]


def bi(en, es):
    return f'<span class="en">{en}</span><span class="es" lang="es">{es}</span>'


def related(src, tint):
    cards = "".join(
        f'<a class="card" href="{{{{root}}}}{slug}"><h3>{bi(t, te)}</h3>'
        f'<div class="pair"><p class="en">{d}</p><p class="es" lang="es">{de}</p></div>'
        f'<span class="more">{bi("Learn more →", "Más información →")}</span></a>'
        for slug in RELATED[src] for t, te, d, de in [CARDS[slug]])
    return (f'<section class="related{" tint" if tint else ""}">\n<div class="wrap">\n<div class="head center">\n'
            f'<span class="eyebrow">{bi("Keep reading", "Siga leyendo")}</span>\n'
            f'<h2>{bi("Related services", "Servicios relacionados")}</h2>\n</div>\n'
            f'<div class="cards c4">{cards}</div>\n</div>\n</section>')


def faq_items():
    seen, out = set(), {}
    for src in FAQ_ORDER:
        out[src] = []
        for block in re.findall(r'<details class="faq-item">.*?</details>', read(SRC / "pages" / f"{src}.html"), re.S):
            q = text_of(re.search(r'<b class="en">(.*?)</b>', block).group(1))
            if q not in seen:
                seen.add(q)
                out[src].append(block)
    return out


def expand(body, page):
    """Fill the shared blocks a page source asks for."""
    why = re.sub(r"<!--.*?-->\n", "", read(SRC / "partials" / "why.html"), flags=re.S)
    body = body.replace("{{why}}", why.replace("{{tint}}", "")).replace("{{why:tint}}", why.replace("{{tint}}", ' class="tint"'))
    body = body.replace("{{related}}", related(page["src"], True) if "{{related}}" in body else "")
    body = body.replace("{{related:plain}}", related(page["src"], False) if "{{related:plain}}" in body else "")
    if "{{faq:" in body:
        items = faq_items()
        body = re.sub(r"\{\{faq:([\w-]+)\}\}", lambda m: "\n".join(items[m.group(1)]), body)
    return body


def responsive(doc, root):
    """Let phones download the 640px copy of large photos."""
    def add(m):
        tag, name, width = m.group(0), m.group(1), m.group(2)
        if "srcset" in tag or not (ROOT / "assets" / "img" / f"{name}-640.webp").exists():
            return tag
        return tag.replace(" width=", f' srcset="{root}assets/img/{name}-640.webp 640w, {root}assets/img/{name}.webp {width}w"'
                                       f' sizes="(min-width: 1240px) 570px, (min-width: 920px) 46vw, calc(100vw - 48px)" width=', 1)
    return re.sub(r'<img src="[^"]*assets/img/([\w-]+)\.webp"[^>]*?width="(\d+)"[^>]*>', add, doc)


def write(rel, text):
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def e(s):
    return html.escape(s, quote=True)


def carousel():
    cards = []
    stars = '<span class="stars" role="img" aria-label="5 stars" data-aria-es="5 estrellas">★★★★★</span>'
    for r in json.loads(read(SRC / "reviews.json")):
        if "en" in r:  # written in Spanish: original in Spanish mode, translation in English mode
            body = (f'<blockquote class="en">{e(r["en"])}</blockquote>'
                    f'<blockquote class="es" lang="es">{e(r["text"])}</blockquote>')
            small = ('<span class="en">Google review, translated from Spanish</span>'
                     '<span class="es" lang="es">Reseña de Google</span>')
        else:  # written in English: shown as written in both modes, never machine-translated
            body = f'<blockquote lang="en">{e(r["text"])}</blockquote>'
            small = ('<span class="en">Google review</span>'
                     '<span class="es" lang="es">Reseña de Google, escrita en inglés</span>')
        cards.append(
            f'<figure class="review{" rv-es" if "en" in r else ""}">{stars}<div class="rv-body">{body}</div>'
            f'<figcaption>{e(r["name"])}<small>{small}</small></figcaption></figure>')
    svg = ('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" '
           'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>')
    return (
        '<div class="rv" data-carousel>\n'
        '      <div class="rv-track" tabindex="0" role="group" aria-label="Patient reviews. Use the arrow keys to scroll." data-aria-es="Reseñas de pacientes. Use las flechas del teclado para desplazarse.">'
        + "".join(cards) + '</div>\n'
        '      <div class="rv-nav">\n'
        f'        <button class="rv-btn" type="button" data-dir="-1" aria-label="Previous reviews" data-aria-es="Reseñas anteriores">{svg % ARROW_L}</button>\n'
        '        <div class="rv-dots" aria-hidden="true"></div>\n'
        f'        <button class="rv-btn" type="button" data-dir="1" aria-label="Next reviews" data-aria-es="Reseñas siguientes">{svg % ARROW_R}</button>\n'
        '      </div>\n'
        '    </div>')


def conditionals(text, flags):
    pattern = re.compile(r"<!--if:(\w+)-->(.*?)(?:<!--else-->(.*?))?<!--end-->", re.S)

    def pick(m):
        return m.group(2) if flags[m.group(1)] else (m.group(3) or "")
    return pattern.sub(pick, text)


def layout(page, body, root, flags, year, lang="en", canonical=True):
    """lang is "en" or "es" for a single-language page, or "both" for the 404 page."""
    nav = page.get("nav")
    header = read(SRC / "partials" / "header.html")
    header = re.sub(r'data-page="(\w+)"',
                    lambda m: 'aria-current="page"' if m.group(1) == nav else "", header)
    header = header.replace('<a href', '<a href').replace(' >', '>')
    footer = read(SRC / "partials" / "footer.html")
    es = lang == "es"
    title, desc = (page["title_es"], page["desc_es"]) if es else (page["title"], page["desc"])
    url_en, url_es = f"{SITE}/{page['slug']}", f"{SITE}/es/{page['slug']}"
    url = url_es if es else url_en
    head = ['<meta charset="utf-8">']
    if lang == "both":
        head.append(LANG_BOOT)
    head += [
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
        f'<title>{e(title)}</title>',
        f'<meta name="description" content="{e(desc)}">',
    ]
    if canonical:
        head += [
            f'<link rel="canonical" href="{url}">',
            f'<link rel="alternate" hreflang="en" href="{url_en}">',
            f'<link rel="alternate" hreflang="es" href="{url_es}">',
            f'<link rel="alternate" hreflang="x-default" href="{url_en}">',
            PREF_BOOT,
        ]
    else:
        head.append('<meta name="robots" content="noindex">')
    head += [
        '<meta name="color-scheme" content="light only">',
        '<meta name="theme-color" content="#0E76BC">',
        f'<link rel="icon" href="{root}favicon.ico" sizes="any">',
        f'<link rel="icon" type="image/png" sizes="32x32" href="{root}assets/img/icon-32.png">',
        f'<link rel="icon" type="image/png" sizes="16x16" href="{root}assets/img/icon-16.png">',
        f'<link rel="apple-touch-icon" href="{root}assets/img/apple-touch-180.png">',
        f'<link rel="manifest" href="{root}site.webmanifest">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="{e(NAME)}">',
        f'<meta property="og:title" content="{e(title)}">',
        f'<meta property="og:description" content="{e(desc)}">',
        f'<meta property="og:locale" content="{"es_US" if es else "en_US"}">',
        f'<meta property="og:locale:alternate" content="{"en_US" if es else "es_US"}">',
        f'<meta property="og:image" content="{SITE}/assets/img/og-image.jpg">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{e(NAME)}">',
        f'<meta property="og:url" content="{url}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<link rel="preload" href="{root}assets/fonts/montserrat-latin.woff2" as="font" type="font/woff2" crossorigin>',
        f'<link rel="preload" href="{root}assets/fonts/open-sans-latin.woff2" as="font" type="font/woff2" crossorigin>',
        f'<link rel="stylesheet" href="{root}assets/css/site.css">',
    ]
    if page.get("src") == "home":
        head.append(f'<link rel="preload" as="image" href="{root}assets/img/hero-slit-lamp.webp" '
                    f'imagesrcset="{root}assets/img/hero-slit-lamp-640.webp 640w, {root}assets/img/hero-slit-lamp.webp 1200w" '
                    'imagesizes="(min-width: 1240px) 570px, (min-width: 920px) 46vw, calc(100vw - 48px)" fetchpriority="high">')
    for name, code in (("google-site-verification", GOOGLE_VERIFY), ("msvalidate.01", BING_VERIFY)):
        if code and canonical and not es:
            head.append(f'<meta name="{name}" content="{e(code)}">')
    if canonical:
        head.append("{{ld}}")
    head.append(f'<script src="{root}assets/js/site.js" defer></script>')
    # Privacy-friendly visit and click counts (no cookies). Only counts on the real domain, not previews.
    head.append(f'<script defer src="https://cloud.umami.is/script.js" data-website-id="{UMAMI_ID}" data-domains="hidalgoeyecare.com"></script>')

    if lang == "both":
        html_tag = f'<html lang="en" data-both data-title-en="{e(page["title"])}" data-title-es="{e(page["title_es"])}">'
        alt, alt_lang = "#", "es"
    else:
        html_tag = f'<html lang="{lang}" data-lang="{lang}">'
        alt, alt_lang = (root + page["slug"], "en") if es else (root + "es/" + page["slug"], "es")
    doc = (
        f'<!DOCTYPE html>\n{html_tag}\n<head>\n' + "\n".join(head) + '\n</head>\n<body>\n'
        '<a class="skip" href="#main"><span class="en">Skip to content</span><span class="es" lang="es">Ir al contenido</span></a>\n'
        + header + '\n<main id="main" tabindex="-1">\n' + body + '\n</main>\n\n' + footer + '</body>\n</html>\n'
    )
    doc = conditionals(doc, flags)
    if es:
        doc = page_links_to_spanish(doc)
    doc = (doc.replace("{{alt}}", alt or "./").replace("{{altlang}}", alt_lang)
           .replace("{{root}}", root).replace("{{carousel}}", carousel())
           .replace("{{year}}", str(year)))
    if lang == "both":
        # On 404.html the language control switches in place, so it is a button, not a link
        doc = re.sub(r'<a class="(lang-btn[^"]*)" id="(langBtn\w*)"[^>]*>(.*?)</a>',
                     r'<button class="\1" id="\2" type="button" data-lang-switch>\3</button>', doc, flags=re.S)
        return responsive(doc, root)
    doc = keep_language(doc, lang)
    doc = re.sub(r'<div class="crumb">(.*?)</div>', r'<nav class="crumb" aria-label="Breadcrumb">\1</nav>', doc)
    if es:
        doc = doc.replace('aria-label="Breadcrumb"', 'aria-label="Ruta de navegación"')
    doc = responsive(doc, root)
    ld = json.dumps(ld_graph(page, lang, url, doc), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return doc.replace("{{ld}}", f'<script type="application/ld+json">{ld}</script>')


def llms_txt():
    """Plain summary for AI assistants (llmstxt.org format): facts that are already on the site."""
    pages = "\n".join(f"- [{p['title'].split(' | ')[0]}]({SITE}/{p['slug']}): {p['desc']}" for p in PAGES)
    pages_es = "\n".join(f"- [{p['title_es'].split(' | ')[0]}]({SITE}/es/{p['slug']})" for p in PAGES)
    booking = (BOOKING_URL if ONLINE_BOOKING else "closed until further notice; call (813) 373-5873 to book")
    return f"""# {NAME}

> Family-owned optometry practice in Tampa, Florida, since 2019. Dr. Janet Hidalgo, O.D., sees patients ages 3 and up
> in English or Spanish. Eye exams, contact lens exams, Ortho-K, Optomap retinal imaging, Eterna dry eye treatment,
> and a full optical with an in-house lens lab.

- Address: 5011 W Hillsborough Ave, Suite F, Tampa, FL 33634
- Phone: (813) 373-5873 (call to book; we verify insurance before the visit). Fax: (813) 303-0895
- Hours: Monday to Friday, 9 AM to 5 PM. Closed weekends, New Year's Day, Memorial Day, July 4, Labor Day and Christmas Day. Walk-ins welcome; appointments have priority.
- Insurance: most vision plans, plus Medicare and Medicaid. Call to confirm a specific plan.
- Self-pay: eye exam $60, or $95 with Optomap. With insurance, Optomap is $45 out of pocket. Cash, card or CareCredit.
- Glasses: quoted at about 2 weeks, often ready sooner.
- Recognition: {AWARD} (September 28, 2022).
- Online appointment requests: {booking}

## Pages

{pages}

## Páginas en español

{pages_es}
"""


def stub(path, target):
    depth = path.count("/")
    rel = "../" * depth + target
    label_en, label_es = ("About Us", "Nosotros") if target == "about-us/" else ("our home page", "la página principal")
    return (
        '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        f'<title>Page moved | {e(NAME)}</title>\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f'<link rel="canonical" href="{SITE}/{target}">\n'
        f'<meta http-equiv="refresh" content="0; url={rel}">\n</head>\n<body>\n'
        f'<p>This page has moved. <a href="{rel}">Go to {label_en}</a>.</p>\n'
        f'<p lang="es">Esta página se ha movido. <a href="{rel}">Ir a {label_es}</a>.</p>\n'
        '</body>\n</html>\n'
    )


def main():
    today = datetime.date.today()
    flags = {"privacy": PRIVACY_SRC.exists(), "booking": ONLINE_BOOKING}

    for page in PAGES:
        body = expand(read(SRC / "pages" / f"{page['src']}.html"), page)
        depth = page["slug"].count("/")
        write(page["slug"] + "index.html", layout(page, body, "../" * depth or "./", flags, today.year, "en"))
        write("es/" + page["slug"] + "index.html", layout(page, body, "../" * (depth + 1), flags, today.year, "es"))

    notfound = dict(src="404", slug="404.html", nav=None,
                    title=f"Page not found | {NAME}",
         title_es=f"Página no encontrada | {NAME}",
                    desc="This page could not be found. Call Hidalgo Eye Care & Optical at (813) 373-5873.")
    # 404.html is served from any depth, so it alone uses root-absolute paths.
    write("404.html", layout(notfound, read(SRC / "pages" / "404.html"), "/", flags, today.year, "both", canonical=False))

    for path, target in REDIRECTS.items():
        write(path + "index.html", stub(path, target))

    urls = []
    for p in PAGES:
        pair = {"en": f"{SITE}/{p['slug']}", "es": f"{SITE}/es/{p['slug']}"}
        links = "".join(f'<xhtml:link rel="alternate" hreflang="{k}" href="{v}"/>' for k, v in pair.items())
        for loc in pair.values():
            urls.append(f"  <url><loc>{loc}</loc><lastmod>{today}</lastmod>{links}</url>\n")
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
          + "".join(urls) + '</urlset>\n')
    # Search and AI assistants are welcome to read the whole site (it holds no private pages).
    bots = ["Googlebot", "Bingbot", "Applebot", "DuckDuckBot", "GPTBot", "OAI-SearchBot", "ChatGPT-User",
            "PerplexityBot", "Perplexity-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
            "Google-Extended", "Applebot-Extended"]
    write("robots.txt", "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots)
          + f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    write("site.webmanifest", json.dumps({
        "name": NAME, "short_name": "Hidalgo Eye Care", "start_url": "/", "display": "browser",
        "theme_color": "#0E76BC", "background_color": "#ffffff",
        "icons": [{"src": "/assets/img/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "/assets/img/icon-512.png", "sizes": "512x512", "type": "image/png"}]}, indent=2) + "\n")
    write("llms.txt", llms_txt())

    cname = ROOT / "CNAME"
    if WRITE_CNAME:
        write("CNAME", "hidalgoeyecare.com\n")
    elif cname.exists():
        cname.unlink()

    print(f"Built {len(PAGES)} pages in English and Spanish, 404, {len(REDIRECTS)} redirect stubs.")
    print("  privacy page: ", "ON" if flags["privacy"] else "MISSING (launch gate still open, footer link hidden)")
    print("  CNAME:        ", "written" if WRITE_CNAME else "not written (test URL stays reachable)")


if __name__ == "__main__":
    main()
